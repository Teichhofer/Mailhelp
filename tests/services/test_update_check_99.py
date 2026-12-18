"""9.9.8 (AP 05): the self-test of a new version reads everything, writes nothing outside its result.

Synthetic stores, sites and workers only; no AI call, no message and no external entry is possible,
because the checked application offers none of them before the self-test ends.
"""
from __future__ import annotations

import threading
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace as NS

from mailhelp import __version__, cli, state_names
from mailhelp.app import run_loop, self_test
from mailhelp.domain.mail import MailState
from mailhelp.i18n import Locale, use_locale
from mailhelp.persistence.storage import JsonStore
from mailhelp.runtime import update_check
from mailhelp.runtime.update_check import STATE, CheckResult, VersionResult, WorkerProbe
from mailhelp.support.worker_watch import WorkerWatch
from mailhelp.web.banners import render_banners
from mailhelp.web.http import Response
from mailhelp.web.problem_banners import ProblemFacts, problem_banners
from tests.fakes.factories import build_mail_state, build_proposal
from tests.fakes.log_fakes import RecordingLogger
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture

NOW = datetime(2026, 12, 18, 9, tzinfo=UTC)
MAIL = "b" * 24


def jobs(store: JsonStore) -> None:
    """A pending mail with a proposal: the work a repeated start must not lose."""
    proposal = build_proposal()
    store.save(state_names.mail(MAIL), build_mail_state(MAIL, proposals=[proposal]).model_dump(mode="json"))
    store.save(state_names.proposal(MAIL, proposal.id), proposal.model_dump(mode="json"))


def files(directory: Path) -> dict[str, bytes]:
    return {path.name: path.read_bytes() for path in sorted(directory.iterdir()) if path.name != f"{STATE}.json"}


def application(store, **changes):
    values = {"store": store, "web_site": None, "logger": RecordingLogger(), "dialog": None,
              "workers": WorkerWatch(), "self_test": True}
    return NS(**{**values, **changes})


def passed(version="9.9.7"):
    return VersionResult(version=version, checked_at=NOW, checks=[CheckResult(name="config", status="passed")])


# --- acceptance -----------------------------------------------------------------------------------------


def test_a_damaged_store_stops_the_start_with_its_cause_and_the_way_back(tmp_path):
    store = JsonStore(tmp_path)
    update_check.save(store, passed())
    jobs(store)
    (tmp_path / "proposal-damaged.json").write_text("{damaged", encoding="utf-8")
    (tmp_path / "mail-unexpected.json").write_text('{"unexpected": 1}', encoding="utf-8")
    before = files(tmp_path)
    app = application(store)
    # The application offers nothing else: any message, worker or provider call would fail here.
    error = run_loop.run(app)
    assert "Selbsttest nach dem Update auf " + __version__ + " fehlgeschlagen." in error
    assert "Gespeicherte Zustände: 2 gespeicherte Zustände sind nicht lesbar: mail-unexpected.json, " \
           "proposal-damaged.json" in error
    assert "Rückkehr: Mailhelp 9.9.7 wieder installieren" in error
    assert files(tmp_path) == before  # named, never moved or rewritten
    result = update_check.latest(store)
    assert result.status == "failed" and result.previous == "9.9.7"
    assert {check.name: check.status for check in result.checks} == {
        "config": "passed", "states": "failed", "help": "passed", "status": "skipped", "workers": "skipped"}
    ((level, module, event), fields), = app.logger.events
    assert (level, module, event, fields["status"]) == ("ERROR", "update_check", "update_check_completed", "failed")


def test_an_intact_store_starts_and_its_workers_are_confirmed(web):
    events = []
    watch = WorkerWatch()
    app = application(web.store, web_site=web.site, dialog=object(), workers=watch, replace_process=None,
                      reload=None, stop_event=threading.Event(), _fatal_error=None,
                      _announce_start=lambda: events.append(("announce", update_check.latest(web.store).status)),
                      _start_receiver=lambda: events.append("receiver"), _start_web=lambda: events.append("web"),
                      _start_operator=lambda: events.append("operator"),
                      _cycle=lambda *args: events.append("cycle") or False,
                      _finish=lambda max_mails: events.append("finish"))
    assert run_loop.run(app) is None
    # Checked before the greeting; nothing but the result was written.
    assert events == [("announce", "pending"), "receiver", "web", "operator", "cycle", "finish"]
    result = update_check.latest(web.store)
    assert {check.name: check.status for check in result.checks} == {
        "config": "passed", "states": "passed", "help": "passed", "status": "passed", "workers": "pending"}
    assert update_check.due(web.store)  # the workers were not confirmed yet: the next start checks again
    probe = WorkerProbe(web.store, watch, {"mail", "commands"}, interval=0.01)
    workers = [threading.Thread(target=watch.busy, args=(name, activity)) for name, activity in
               (("mail", "fetch"), ("commands", "commands"))]
    for worker in workers:
        worker.start()
        worker.join()
    probe.start()
    probe.thread.join(5)
    assert update_check.latest(web.store).status == "passed" and not update_check.due(web.store)
    assert self_test.run(app) is None  # a checked version is not checked again


def test_a_repeated_start_loses_no_jobs(tmp_path):
    store = JsonStore(tmp_path)
    jobs(store)
    damaged = tmp_path / "telegram-outbox.json"
    damaged.write_text("[", encoding="utf-8")
    before = files(tmp_path)
    for _ in range(2):
        assert self_test.run(application(store)).status == "failed"
        assert files(tmp_path) == before
    damaged.unlink()  # the operator restores the file from the backup
    result = self_test.run(application(store))
    assert result.status == "pending" and update_check.previous(update_check.load(store), __version__) is None
    mail = store.load_model(state_names.mail(MAIL), MailState)
    assert mail is not None and len(mail.proposals) == 1
    assert files(tmp_path) == {name: data for name, data in before.items() if name != damaged.name}


def test_the_self_test_starts_no_worker_when_nothing_is_due_or_it_failed(tmp_path):
    store = JsonStore(tmp_path)
    app = application(store)
    assert self_test.start_probe(app, None) is None
    failed = VersionResult(version=__version__, checked_at=NOW,
                           checks=[CheckResult(name="states", status="failed", cause="synthetic")])
    assert self_test.start_probe(app, failed) is None
    pending = failed.model_copy(update={"checks": [CheckResult(name="workers", status="pending")]})
    WorkerProbe(store, WorkerWatch(), {"mail"}).stop()  # stopping before the start is harmless
    probe = self_test.start_probe(app, pending)
    probe.stop()  # Mailhelp stops before the workers reported: no result, the next start checks again
    assert probe.expected == {"mail"} and not probe.thread.is_alive()


# --- single checks ---------------------------------------------------------------------------------------


def test_a_missing_help_index_and_a_failing_status_page_only_limit_the_version(tmp_path):
    assert self_test.check_help(tmp_path) == CheckResult(name="help", status="limited",
                                                         cause="Hilfechat nicht verfügbar (de, en)")
    assert self_test.check_status(None, NOW).status == "skipped"

    class Broken:
        def status(self, request, session):
            assert (request.path, session.role) == ("/status", "operator")
            raise KeyError("synthetic")

    assert self_test.check_status(Broken(), NOW).cause == "Statusseite nicht darstellbar (KeyError)"
    failing = NS(status=lambda request, session: Response(500))
    assert self_test.check_status(failing, NOW).cause == "Statusseite antwortet mit 500"
    store = JsonStore(tmp_path)
    logger = RecordingLogger()
    result = self_test.run(application(store, logger=logger), clock=lambda: NOW, help_directory=tmp_path)
    assert result.status == "pending" and result.checked_at == NOW
    ((level, _, _), fields), = logger.events
    assert level == "WARNING" and fields["checks"]["help"] == "limited"


def test_workers_without_activity_limit_the_version(tmp_path):
    store = JsonStore(tmp_path)
    update_check.save(store, VersionResult(version="9.9.8-synthetic", checked_at=NOW,
                                           checks=[CheckResult(name="workers", status="pending")]))
    watch = WorkerWatch()
    watch.busy("mail", "fetch")
    clock = iter([0.0, 0.0, 1.0])
    probe = WorkerProbe(store, watch, {"mail", "commands"}, "9.9.8-synthetic", seconds=1, interval=0.001,
                        clock=lambda: next(clock))
    probe.run()
    (check,) = update_check.latest(store, "9.9.8-synthetic").checks
    assert (check.status, check.cause) == ("limited", "Ohne Aktivität nach dem Start: Befehlsverarbeitung")
    assert watch.workers() == {"mail"}


def test_the_stored_results_are_kept_per_version(tmp_path):
    store = JsonStore(tmp_path)
    for number in range(update_check.KEEP + 3):
        update_check.save(store, passed(f"9.{number}.0"))
    update_check.save(store, passed("9.1.0"))  # the same version is replaced, not repeated
    versions = [item.version for item in update_check.load(store).results]
    assert len(versions) == update_check.KEEP and versions[-1] == "9.1.0" and versions.count("9.1.0") == 1
    update_check.record(store, "9.1.0", CheckResult(name="config", status="limited", cause="synthetic"))
    assert update_check.latest(store, "9.1.0").status == "limited"
    assert update_check.latest(store, "9.10.0").status == "passed" and update_check.latest(store, "9.2.0") is None
    (tmp_path / f"{STATE}.json").write_text("{", encoding="utf-8")
    assert update_check.load(store).results == [] and update_check.due(store)
    assert update_check.model_for("mail-run-synthetic").__name__ == "MailRunState"
    assert update_check.model_for("command-inbox").__name__ == "CommandInboxState"
    assert update_check.model_for("connection-health") is None
    failed = VersionResult(version="9.9.8", checked_at=NOW,
                           checks=[CheckResult(name="states", status="failed", cause="synthetic")])
    assert "Rückkehr: die zuvor installierte Version wieder installieren" in update_check.report(failed)
    with use_locale(Locale.EN):
        assert "Return: reinstall the previously installed version" in update_check.report(failed)


# --- reporting -------------------------------------------------------------------------------------------


def limited():
    return VersionResult(version="9.9.8", checked_at=NOW, checks=[
        CheckResult(name="help", status="limited", cause="Hilfechat nicht verfügbar (en)"),
        CheckResult(name="workers", status="pending")])


def test_a_limited_version_is_shown_to_the_operator_only():
    (item,) = problem_banners(ProblemFacts(update_check=limited()), "Europe/Berlin", operator=True)
    html = render_banners((item,))
    assert (item.id, item.severity) == ("update-check:limited", "warn")
    assert "<strong>Selbsttest nach dem Update auf 9.9.8 eingeschränkt.</strong>" in html
    assert "Hilfeindex: Hilfechat nicht verfügbar (en)" in html
    assert problem_banners(ProblemFacts(update_check=limited()), "Europe/Berlin", operator=False) == ()
    assert problem_banners(ProblemFacts(update_check=passed()), "Europe/Berlin", operator=True) == ()


def test_every_operator_page_names_a_limited_self_test(web):
    update_check.save(web.store, limited().model_copy(update={"version": __version__}))
    page = web.browser.request("GET", "/einstellungen").body.decode()
    assert 'data-banner="update-check:limited"' in page


def test_the_command_line_asks_for_the_self_test(monkeypatch):
    class App:
        lifecycle = None

        def stop(self):
            pass

        def confirm_access_in_background(self):
            pass

        def run(self, **kwargs):
            seen.append(self.self_test)

    seen = []

    @contextmanager
    def build(*args, **kwargs):
        yield App()

    monkeypatch.setattr(cli, "build_application", build)
    args = NS(config_directory=Path("synthetic-config"), check_access=False, learn=None,
              ignore_historical_start=False, max_mails=None)
    assert cli._run(args, (None, None, [], [], None, "fingerprint"), None, None, cli._SignalShutdown()) == 0
    assert seen == [True]


def test_skipped_checks_do_not_limit_the_version():
    result = VersionResult(version="9.9.8", checked_at=NOW, checks=[
        CheckResult(name="config", status="passed"), CheckResult(name="status", status="skipped")])
    assert result.status == "passed"
