"""9.9.7 (AP 10): stalled workers are found, resumed from a safe state and reported.

Synthetic clocks, threads and writers only; no restart replaces the test process and nothing is written
to an external service.
"""
from __future__ import annotations

import threading
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace as NS

import pytest

from mailhelp import cli
from mailhelp.app import run_loop
from mailhelp.app.application import Application
from mailhelp.app.composition import _attach_metrics
from mailhelp.domain.proposal_models import ProposalStatus
from mailhelp.external.confirmed import execute_confirmed
from mailhelp.i18n import Locale, use_locale
from mailhelp.persistence.storage import JsonStore
from mailhelp.runtime import watchdog as watchdog_module
from mailhelp.runtime.watchdog import STATE, Watchdog, load, recent, restart_from_safe_state
from mailhelp.support.metrics import MetricsRecorder, MetricsSettings
from mailhelp.support.worker_watch import MINIMUM_SECONDS, WorkerWatch, allowances, budget
from mailhelp.web.banners import render_banners
from mailhelp.web.problem_banners import ProblemFacts, problem_banners
from tests.fakes.factories import build_proposal
from tests.fakes.log_fakes import RecordingLogger
from tests.fakes.shared_application import settings as app_settings
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture

START = datetime(2026, 12, 18, 9, tzinfo=UTC)


class Clock:
    """A monotonic and a wall clock that move together."""

    def __init__(self):
        self.seconds = 1000.0

    def __call__(self):
        return self.seconds

    def wall(self):
        return START + timedelta(seconds=self.seconds - 1000.0)

    def advance(self, seconds):
        self.seconds += seconds


class Blocked:
    """A worker thread that starts an activity and then hangs until released."""

    def __init__(self, watch, worker="commands", activity="commands", before=None):
        self.started, self.release = threading.Event(), threading.Event()
        self.thread = threading.Thread(target=self.run, args=(watch, worker, activity, before), daemon=True)
        self.thread.start()
        assert self.started.wait(5)

    def run(self, watch, worker, activity, before):
        watch.busy(worker, activity)
        if before is not None:
            before()
        self.started.set()
        self.release.wait(10)

    def stop(self):
        self.release.set()
        self.thread.join(5)


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def watch(clock):
    watch = WorkerWatch(clock)
    watch.allow({"commands": 700, "fetch": 5, "analysis": 650})
    return watch


def watchdog(store, watch, clock, restart=None):
    logger = RecordingLogger()
    return Watchdog(watch, store, lambda: logger, restart, clock.wall), logger


# --- finding a stall -------------------------------------------------------------------------------------


def test_a_deliberately_blocked_worker_is_found_after_its_allowed_silence(watch, clock):
    blocked = Blocked(watch)
    try:
        clock.advance(700)
        assert watch.stalled() == ()  # exactly the allowance is still allowed
        clock.advance(1)
        (stall,) = watch.stalled()
        assert (stall.worker, stall.activity, stall.allowed) == ("commands", "commands", 700)
    finally:
        blocked.stop()
    assert watch.allowed("fetch") == MINIMUM_SECONDS  # never below the minimum
    assert watch.allowed("unknown") == MINIMUM_SECONDS


def test_events_of_the_worker_thread_are_its_progress_and_other_threads_are_ignored(tmp_path, watch, clock):
    metrics = MetricsRecorder(tmp_path / "metrics.jsonl", MetricsSettings(enabled=False))
    metrics.workers = watch
    blocked = Blocked(watch, before=lambda: (clock.advance(500), metrics.observe("stage_started", {})))
    try:
        clock.advance(500)
        metrics.observe("stage_started", {})  # the test thread is no worker: no progress for anyone
        assert watch.stalled() == ()  # the worker's own event at 500 s counts
        clock.advance(201)
        assert [stall.worker for stall in watch.stalled()] == ["commands"]
    finally:
        blocked.stop()


def test_planned_pauses_a_slow_provider_and_a_rate_limit_are_no_stall(tmp_path, watch, clock):
    """Acceptance: none of them is a stall, so none of them starts a second worker."""
    metrics = MetricsRecorder(tmp_path / "metrics.jsonl", MetricsSettings(enabled=False))
    metrics.workers = watch
    watch.busy("mail", "analysis")
    # A slow provider answers within its timeout: an event every 640 s keeps the worker alive for hours.
    for _ in range(20):
        clock.advance(640)
        metrics.observe("llm_call_completed", {"call_id": "synthetic"})
        assert watch.stalled() == ()
    # A rate limit defers the mail; the loop then waits until the deferral ends.
    with watch.paused(3600, "idle"):
        clock.advance(3600 + 650)
        assert watch.stalled() == ()
        metrics.observe("idle_started", {"delay_seconds": 60})  # an event during a pause does not end it
        clock.advance(1)
        assert [stall.activity for stall in watch.stalled()] == ["analysis"]  # the pause ended long ago
    assert watch.current().paused_until is None and watch.stalled() == ()  # the activity goes on
    # Waiting for a person's decision has no limit.
    with watch.paused(None, "decision"):
        clock.advance(7 * 86400)
        assert watch.stalled() == ()
    watch.leave()
    assert watch.current() is None
    watch.pause(10, "idle")  # a thread without a record has nothing to pause
    with watch.paused(10, "idle"):
        assert watch.current() is None
    assert watch.current() is None


def test_the_allowance_follows_the_configured_timeouts(tmp_path):
    timeouts = app_settings(tmp_path).timeouts
    llm = budget(timeouts.openrouter) + 60
    assert budget(timeouts.openrouter) == (timeouts.openrouter.timeout_seconds * (timeouts.openrouter.retries + 1)
                                           + timeouts.openrouter.max_backoff_seconds * timeouts.openrouter.retries)
    assert allowances(timeouts, False)["analysis"] == llm
    assert allowances(timeouts, True)["analysis"] == budget(timeouts.ollama) + 60 > 3600
    assert allowances(timeouts, False)["commands"] >= max(llm, budget(timeouts.google_calendar))
    assert allowances(timeouts, False)["fetch"] == max(budget(timeouts.imap), llm)


def test_the_composition_shares_one_watch_across_reloads(tmp_path):
    settings = app_settings(tmp_path)
    logger, shared = NS(metrics=None), WorkerWatch()
    store = JsonStore(tmp_path / "state")
    first = _attach_metrics(logger, settings, tmp_path, tmp_path / "state", store, None, None)
    assert isinstance(first, WorkerWatch) and logger.metrics.workers is first
    assert _attach_metrics(logger, settings, tmp_path, tmp_path / "state", store, None, shared) is shared
    assert shared.allowed("analysis") == max(MINIMUM_SECONDS, allowances(settings.timeouts, False)["analysis"])


# --- resuming from a safe state ----------------------------------------------------------------------------


def test_a_stall_is_resumed_once_and_kept_for_the_next_process(tmp_path, watch, clock):
    store = JsonStore(tmp_path)
    restarts = []
    dog, logger = watchdog(store, watch, clock, lambda: restarts.append(1) or True)
    blocked = Blocked(watch)
    try:
        clock.advance(701)
        dog.check()
        dog.check()  # the same stall is one incident
    finally:
        blocked.stop()
    assert restarts == [1]
    (incident,) = load(store).incidents
    assert (incident.worker, incident.activity, incident.outcome) == ("commands", "commands", "resumed")
    assert incident.silent_seconds == 701 and incident.allowed_seconds == 700
    assert load(store).resumes == [clock.wall()]
    assert [event for (_, _, event), _ in logger.events] == ["worker_stalled"]


def test_resumptions_are_limited_per_hour_and_per_day(tmp_path, watch, clock):
    store = JsonStore(tmp_path)
    restarts = []
    dog, _ = watchdog(store, watch, clock, lambda: restarts.append(clock.wall()) or True)
    outcomes = []
    for wait in (0, 1800, 1801, 3601, 3601, 86400):
        clock.advance(wait)
        blocked = Blocked(watch)
        try:
            clock.advance(701)
            dog.check()
        finally:
            blocked.stop()
        outcomes.append(load(store).incidents[-1].outcome)
    # Once an hour, three times a day; a day later again.
    assert outcomes == ["resumed", "limit", "resumed", "resumed", "limit", "resumed"]
    assert len(restarts) == 4


def test_without_a_supervisor_or_with_a_locked_store_the_stall_is_only_reported(tmp_path, watch, clock):
    store = JsonStore(tmp_path)
    dog, _ = watchdog(store, watch, clock)
    blocked = Blocked(watch)
    try:
        clock.advance(701)
        dog.check()
        assert load(store).incidents[-1].outcome == "unsupervised"
        dog.restart = lambda: False  # the store stayed locked or the replacement failed
        dog._seen.clear()
        dog.check()
    finally:
        blocked.stop()
    assert load(store).incidents[-1].outcome == "blocked" and load(store).resumes == []


def test_a_new_process_ends_the_open_incidents_and_checks_beside_the_workers(tmp_path, watch, clock):
    store = JsonStore(tmp_path)
    dog, logger = watchdog(store, watch, clock)
    blocked = Blocked(watch)
    try:
        clock.advance(701)
        dog.check()
    finally:
        blocked.stop()
    assert load(store).incidents[-1].outcome == "unsupervised"
    failing = WorkerWatch(clock)
    failing.stalled = lambda: (_ for _ in ()).throw(RuntimeError("synthetic"))
    again = Watchdog(failing, store, lambda: logger, None, clock.wall, check_seconds=0.01)
    again.stop()  # stopping before the start is harmless
    again.stopped.clear()
    again.start()
    try:
        assert load(store).incidents[-1].outcome == "ended"
        for _ in range(500):
            if any(event == "watchdog_failed" for (_, _, event), _ in logger.events):
                break
            threading.Event().wait(0.01)
    finally:
        again.stop()
    assert any(event == "watchdog_failed" for (_, _, event), _ in logger.events)
    calm = Watchdog(watch, store, lambda: logger, None, clock.wall)
    calm.start()  # nothing open: nothing to rewrite
    calm.stop()
    store.save(STATE, {"schema_version": 9})
    assert load(store).incidents == [] and recent(store, clock.wall()) == ()


def test_regression_a_damaged_health_file_does_not_break_every_page(tmp_path, clock):
    """Unreadable JSON raised ``CorruptState`` from every page with notices until 9.9.7 caught it."""
    store = JsonStore(tmp_path)
    (tmp_path / f"{STATE}.json").write_text("{damaged", encoding="utf-8")
    assert recent(store, clock.wall()) == () and (tmp_path / f"{STATE}.corrupt").exists()
    dog = Watchdog(WorkerWatch(clock), store, RecordingLogger, None, clock.wall)
    dog.start()  # the next start is not hindered
    dog.stop()


def test_the_restart_waits_for_the_store_lock(tmp_path):
    store = JsonStore(tmp_path)
    replaced = []
    assert restart_from_safe_state(store, lambda: replaced.append(1)) is False  # the replacement returned
    assert replaced == [1]
    held, release = threading.Event(), threading.Event()

    def hold():
        with store.locked():
            held.set()
            release.wait(5)

    thread = threading.Thread(target=hold, daemon=True)
    thread.start()
    assert held.wait(5)
    try:
        assert restart_from_safe_state(store, lambda: replaced.append(2), seconds=0.05) is False
    finally:
        release.set()
        thread.join(5)
    assert replaced == [1]  # a transaction of another thread was never cut


def test_an_unclear_write_stays_locked_until_it_is_reconciled(tmp_path, watch, clock):
    """Acceptance: a command stalls inside an external write; after the restart nothing writes again."""
    saved = {}
    created, entered, release = [], threading.Event(), threading.Event()

    class Hanging:
        def reconcile(self, key):
            return None

        def create(self, proposal, key):
            created.append(key)
            entered.set()
            release.wait(5)
            raise TimeoutError("synthetic: the answer never arrived")

    item = build_proposal(version=2, status="confirmed")

    def command():
        watch.busy("commands", "commands")
        try:
            execute_confirmed(item, Hanging(), lambda proposal: saved.__setitem__("p", proposal),
                              authorize=lambda: True)
        except TimeoutError:
            pass

    thread = threading.Thread(target=command, daemon=True)
    thread.start()
    assert entered.wait(5)
    store, restarts = JsonStore(tmp_path), []
    dog, _ = watchdog(store, watch, clock, lambda: restarts.append(1) or True)
    clock.advance(701)
    dog.check()
    assert restarts == [1] and saved["p"].status == ProposalStatus.WRITING
    # The next process resumes the stored write: the key finds nothing, so it stays unclear.
    resumed, _ = execute_confirmed(saved["p"], Hanging(), lambda proposal: saved.__setitem__("p", proposal),
                                   authorize=lambda: True)
    assert resumed.status == ProposalStatus.UNCERTAIN and len(created) == 1

    class Found(Hanging):
        def reconcile(self, key):
            return {"id": "synthetic-entry", "url": "https://synthetic.test/entry"}

    reconciled, _ = execute_confirmed(resumed, Found(), lambda proposal: saved.__setitem__("p", proposal),
                                      authorize=lambda: True)
    assert reconciled.status == ProposalStatus.CREATED and len(created) == 1
    release.set()
    thread.join(5)


# --- the loop reports its activities --------------------------------------------------------------------


def test_the_mail_loop_and_the_command_thread_report_their_activities(watch):
    seen = []
    app = NS(workers=watch, services=NS(receiver=None, operator=None), _wait_for_user=False, dialog=None,
             orchestrator=NS(process=lambda mail: seen.append(watch.current().activity) or "done"))
    watch.busy("mail", "fetch")
    assert run_loop._process_mail(app, object()) == "done"
    assert seen == ["analysis"] and watch.current().activity == "fetch"
    served = []
    commands = NS(workers=watch, _poll_telegram=lambda timeout: served.append(watch.current().activity) or True)
    assert Application._serve_commands(commands) is True
    assert served == ["commands"] and watch.current().paused_until == float("inf")
    asked = iter([True, True, False])
    waiting = []
    decision = NS(workers=watch, stop_event=threading.Event(),
                  dialog=NS(awaiting_relevance_decision=lambda: next(asked)),
                  services=NS(operator=NS(served=NS(clear=lambda: waiting.append(watch.current().paused_until),
                                                    wait=lambda seconds: None))),
                  settings=NS(poll_interval_seconds=1))
    watch.busy("mail", "analysis")
    assert run_loop._wait_for_telegram_decision(decision) is True
    assert waiting == [float("inf")] * 2 and watch.current().paused_until is None


def test_the_run_starts_one_watchdog_that_follows_the_latest_reload(tmp_path, watch):
    store = JsonStore(tmp_path)
    replaced, first, second = [], RecordingLogger(), RecordingLogger()
    app = NS(workers=watch, store=store, replace_process=lambda: replaced.append(1), reload=None, logger=first)
    dog = run_loop._start_watchdog(app)
    try:
        assert dog.logger() is first and dog.restart() is False and replaced == [1]
        app.reload = NS(current=NS(logger=second))
        assert dog.logger() is second
    finally:
        dog.stop()
    app.replace_process = None
    dog = run_loop._start_watchdog(app)
    dog.stop()
    assert dog.restart is None


def test_the_command_line_names_how_mailhelp_is_restarted(monkeypatch, capsys):
    monkeypatch.setattr(cli, "_WINDOWS", True)
    monkeypatch.delenv(cli.RESTART_CHILD, raising=False)
    assert cli._replace_process() is None  # a first process in the terminal has no supervisor
    monkeypatch.setenv(cli.RESTART_CHILD, "1")
    exits = []
    monkeypatch.setattr(cli.os, "_exit", exits.append)
    cli._replace_process()()
    assert exits == [cli.RESTART_EXIT_CODE]
    monkeypatch.setattr(cli, "_WINDOWS", False)
    commands = []
    monkeypatch.setattr(cli.os, "execv", lambda executable, command: commands.append(command))
    cli._replace_process()()
    assert commands[0][:2] == [cli.sys.executable, "-c"]

    def refused(executable, command):
        raise OSError("synthetic")

    monkeypatch.setattr(cli.os, "execv", refused)
    cli._replace_process()()
    assert "synthetic" in capsys.readouterr().err


# --- reporting ------------------------------------------------------------------------------------------


def incident(outcome, activity="analysis", at=START):
    return watchdog_module.Incident(worker="mail", activity=activity, detected_at=at, silent_seconds=900,
                                    allowed_seconds=600, outcome=outcome)


def banner(*stalls):
    (item,) = problem_banners(ProblemFacts(stalls=stalls), "Europe/Berlin", operator=True)
    return item, render_banners((item,))


def test_a_resumed_stall_is_named_and_repeated_stalls_ask_for_the_logs():
    item, html = banner(incident("resumed"))
    assert (item.id, item.severity) == ("stall:resumed:0", "info")
    assert "<strong>Die Mailanalyse kam nicht weiter.</strong>" in html
    assert "Mailhelp hat sich am 18.12.2026, 10:00 Uhr neu gestartet und setzt beim gespeicherten Stand fort." in html
    item, html = banner(incident("resumed", "fetch"), incident("resumed", "commands"))
    assert (item.id, item.severity) == ("stall:resumed:1", "warn")
    assert "Die Befehlsverarbeitung kam nicht weiter." in html and "2-mal in 24 Stunden" in html
    item, html = banner(incident("ended", "fetch"))
    assert (item.id, item.severity) == ("stall:ended:0", "info") and "Der Mailabruf kam nicht weiter." in html
    assert "Seit dem 18.12.2026, 10:00 Uhr ohne Fortschritt; Mailhelp wurde danach neu gestartet." in html
    assert banner(incident("ended"), incident("ended"))[0].severity == "warn"


@pytest.mark.parametrize("outcome", ["limit", "unsupervised", "blocked"])
def test_a_stall_without_resumption_asks_for_a_restart(outcome):
    item, html = banner(incident(outcome))
    assert (item.id, item.severity) == ("stall:open:0", "error")
    assert "Mailhelp konnte sich nicht selbst neu starten." in html
    assert 'href="/einstellungen/neustarten">Mailhelp neu starten</a>' in html
    with use_locale(Locale.EN):
        assert "Email analysis made no progress." in banner(incident(outcome))[1]


def test_every_page_names_the_stalls_of_the_last_day(web):
    web.site.clock = lambda: START + timedelta(hours=2)
    health = {"incidents": [incident("resumed", at=START - timedelta(days=2)).model_dump(mode="json"),
                            incident("unsupervised", at=START).model_dump(mode="json")]}
    web.store.save(STATE, health)
    page = web.browser.request("GET", "/einstellungen").body.decode()
    assert 'data-banner="stall:open:0"' in page  # the one of two days ago is over
