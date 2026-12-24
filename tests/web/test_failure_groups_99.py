"""9.9.3 (AP 07): failures grouped by service, mailbox, stage and stable cause, with count, last time and list."""
from __future__ import annotations

import re
import time
from datetime import UTC, datetime, timedelta

import pytest

from mailhelp.config import Topic
from mailhelp.domain.mail import MailState
from mailhelp.domain.processing import ProcessingError, ProcessingStage, ValidationIssue
from mailhelp.i18n import Locale, use_locale
from mailhelp.llm.adapter import PermanentError
from mailhelp.mailbox.imap import FetchedMail
from mailhelp.persistence.storage import JsonStore
from mailhelp.processing.orchestrator import Orchestrator
from mailhelp.review.error_reporting import error_report, failure_cause
from mailhelp.review.failure_groups import failure_groups, group_id, service
from mailhelp.review.queries import ArchiveQuery
from mailhelp.web.failure_batch import cause_label, group_panel
from tests.fakes.llm_refusals import refused
from tests.fakes.shared_services import Notify
from tests.fakes.shared_web_actions import web as web
from tests.scenarios.web_scenario import ACCOUNT, mail_id, save_mail

T0 = datetime(2026, 12, 18, 8, 0, tzinfo=UTC)
FIRST = 300  # synthetic mails beyond the scenario's own


def failing(web, number, *, code="schema_validation_failed", stage="event_extraction", minutes=0,
            account=ACCOUNT, issues=()):
    """A synthetic mail that failed at *stage* with *code*, *minutes* after T0."""
    save_mail(web.store, number, "absender@example.test", f"Synthetische Mail {number}")
    state = web.store.load_model("mail-" + mail_id(number), MailState)
    state.imap = state.imap.model_copy(update={"account_id": account})
    state.error = ProcessingError(code=code, stage=stage, occurred_at=T0 + timedelta(minutes=minutes),
                                  retryable=True)
    state.validation_errors = list(issues)
    web.store.save("mail-" + mail_id(number), state.model_dump(mode="json"))


def repair(web, number, *, filed=False):
    state = web.store.load_model("mail-" + mail_id(number), MailState)
    if filed:
        state.processing_filed = True
    else:
        state.error = None
    web.store.save("mail-" + mail_id(number), state.model_dump(mode="json"))


def queries(web):
    return web.site.archive.queries


def listed(web, group):
    """The single list of one group: (total, ids on the page)."""
    items, total = queries(web).search(ArchiveQuery(state="failed", gruppe=group, size=100))
    return total, {item["id"] for item in items}


def test_twenty_five_equal_event_detection_errors_form_one_group_of_twenty_five(web):
    for index in range(25):
        failing(web, FIRST + index, minutes=index)
    [group] = queries(web).failure_groups()
    assert (group["count"], group["stage"], group["cause"]) == (25, "event_extraction", "schema_validation_failed")
    assert group["last"] == (T0 + timedelta(minutes=24)).isoformat() and group["service"] == "KI-Dienst"
    assert listed(web, group["id"]) == (25, {mail_id(FIRST + index) for index in range(25)})
    page = web.browser.request("GET", "/mails?state=failed").body.decode()
    assert "Fehler nach Ursache" in page and "25 Mails" in page
    assert "Stufe: Terminerkennung · Dienst: KI-Dienst · zuletzt 18.12.2026, 09:24 Uhr" in page
    assert f'href="/mails?state=failed&amp;gruppe={group["id"]}"' in page
    shown = web.browser.request("GET", f"/mails?state=failed&gruppe={group['id']}").body.decode()
    assert "25 gespeicherte Mails" in shown and ">angezeigt<" in shown and "Alle Fehler anzeigen" in shown
    assert f'href="/mails/fehler/alle?aktion=retry&amp;gruppe={group["id"]}"' in shown \
        or f'href="/mails/fehler/alle?aktion=retry&gruppe={group["id"]}"' in shown


def test_the_mime_limit_and_a_calendar_error_stay_separate(web):
    for index in range(3):
        failing(web, FIRST + index)
    failing(web, FIRST + 10, code="mime_limit_exceeded", stage="preparation", minutes=5)
    failing(web, FIRST + 11, code="permanent_adapter_error", stage="duplicate_precheck", minutes=9)
    groups = queries(web).failure_groups()
    assert [(g["count"], g["cause"], g["service"]) for g in groups] == [
        (3, "schema_validation_failed", "KI-Dienst"),
        (1, "permanent_adapter_error", "Kalender und Aufgabenlisten"),  # the more recent one first
        (1, "mime_limit_exceeded", "Postfach")]
    assert all(listed(web, g["id"])[0] == g["count"] for g in groups)
    assert listed(web, groups[2]["id"])[1] == {mail_id(FIRST + 10)}


def test_after_a_repair_single_and_group_counts_agree(web):
    for index in range(25):
        failing(web, FIRST + index, minutes=index)
    group = queries(web).failure_groups()[0]["id"]
    for index in range(10):
        repair(web, FIRST + index)  # processed successfully on retry
    repair(web, FIRST + 20, filed=True)  # ignored: no longer an open failure
    [after] = queries(web).failure_groups()
    total, ids = listed(web, group)
    assert after["count"] == total == len(ids) == 14
    _items, all_failed = queries(web).search(ArchiveQuery(state="failed", size=100))
    assert all_failed == sum(g["count"] for g in queries(web).failure_groups())
    for index in range(10, 25):
        repair(web, FIRST + index)
    assert queries(web).failure_groups() == [] and listed(web, group) == (0, set())
    page = web.browser.request("GET", f"/mails?state=failed&gruppe={group}").body.decode()
    assert "Alle Fehler anzeigen" in page and "Keine gespeicherte Mail passt" in page


def test_an_unfound_cause_is_never_attached_to_a_known_one(web):
    cause = ValidationIssue(stage=ProcessingStage.EVENT_EXTRACTION, code="llm_request_invalid", occurred_at=T0)
    elsewhere = ValidationIssue(stage=ProcessingStage.RELEVANCE, code="llm_credit_exhausted", occurred_at=T0)
    failing(web, FIRST, code="permanent_adapter_error", issues=[cause])
    failing(web, FIRST + 1, code="permanent_adapter_error")  # no status: cause unknown
    failing(web, FIRST + 2, code="permanent_adapter_error", issues=[elsewhere])  # another stage's cause
    failing(web, FIRST + 3, code="internal_error")
    groups = {g["cause"]: g["count"] for g in queries(web).failure_groups()}
    assert groups == {"llm_request_invalid": 1, "permanent_adapter_error": 2, "internal_error": 1}
    page = web.browser.request("GET", "/mails?state=failed").body.decode()
    assert "KI-Anfrage ungültig" in page and "Dienst lehnt dauerhaft ab" in page and "Interner Fehler" in page
    assert cause_label("unknown") == "Ursache nicht zugeordnet"


def manual_retry(store, name):
    """The state change of „Erneut versuchen“ (review.processing_actions), without the command queue."""
    state = MailState.model_validate(store.load(name))
    state.processing_operation, state.processing_retry, state.deferred_until = "retry", None, None
    state.analysis_round += 1
    store.save(name, state.model_dump(mode="json"))


def test_regression_an_earlier_ai_cause_does_not_explain_a_later_refusal_without_status(tmp_path):
    """Before 9.9.3 the cause of an earlier 400 stayed and named a later, different refusal of the same step."""
    answers = [refused(400), PermanentError("ohne Status")]

    class Failing:
        def relevance(self, mail, topics):
            raise answers.pop(0)
    topic = Topic(id="x", name="x", enabled=True, description="x")
    mail = FetchedMail("INBOX", 1, 41, b"From: sender@example.test\nSubject: Elternabend\n\nPrivat")
    with JsonStore(tmp_path / "data") as store:
        first = Orchestrator(Failing(), store, Notify(), 1, [topic], 1000).process(mail)
        name = f"mail-{first['id']}"
        assert failure_cause(MailState.model_validate(store.load(name))) == "llm_request_invalid"
        manual_retry(store, name)
        Orchestrator(Failing(), store, Notify(), 1, [topic], 1000, clock=lambda: time.time() + 9000).process(mail)
        state = MailState.model_validate(store.load(name))
    assert answers == []  # the retry really asked the AI again
    assert state.validation_errors == [] and failure_cause(state) == "permanent_adapter_error"
    assert error_report(state, "Elternabend", "UTC").diagnosis == "permanent_adapter_error"


def test_each_mailbox_is_its_own_group_and_is_named_with_several(web):
    failing(web, FIRST)
    failing(web, FIRST + 1, account="b" * 24)
    groups = queries(web).failure_groups()
    assert len(groups) == 2 and {g["account"] for g in groups} == {ACCOUNT, "b" * 24}
    mailboxes = {ACCOUNT: (1, "Familie"), "b" * 24: (2, "Verein")}
    panel = group_panel(groups, mailboxes, "Europe/Berlin")
    assert "Postfach: Familie" in panel and "Postfach: Verein" in panel
    assert "Postfach: Entferntes Postfach" in group_panel(groups, {ACCOUNT: (1, "Familie")}, "Europe/Berlin")
    assert "Postfach:" not in group_panel(groups, {}, "Europe/Berlin")


def test_groups_without_failures_show_nothing_and_ids_carry_no_content():
    assert group_panel([], {}, "UTC") == "" and failure_groups([{"failed": False}]) == []
    identifier = group_id("event_extraction", "schema_validation_failed", "konto@example.test")
    assert re.fullmatch(r"[a-f0-9]{12}", identifier) and "example" not in identifier
    assert service("normalization") == "Mailhelp" and service("summary_notification") == "Benachrichtigung"


def test_the_batch_action_of_a_group_applies_to_that_group_only(web):
    for index in range(3):
        failing(web, FIRST + index)
    failing(web, FIRST + 10, code="mime_limit_exceeded", stage="preparation")
    group = queries(web).failure_groups()[0]["id"]
    page = web.browser.request("GET", f"/mails/fehler/alle?aktion=ignore&gruppe={group}").body.decode()
    assert "alle 3 fehlgeschlagenen Mails" in page and "Synthetische Mail 310" not in page
    assert f'href="/mails?state=failed&amp;gruppe={group}"' in page
    form = dict(re.findall(r'<input type="hidden" name="([^"]+)" value="([^"]*)">',
                           re.search(r'<form method="post" action="/mails/fehler/alle"[^>]*>(.*?)</form>',
                                     page, re.S).group(1)))
    assert web.browser.request("POST", "/mails/fehler/alle", form).headers["Location"].endswith(
        "eingereiht=3&von=3")
    web.run()
    assert [g["cause"] for g in queries(web).failure_groups()] == ["mime_limit_exceeded"]
    everything = web.browser.request("GET", "/mails/fehler/alle?aktion=ignore").body.decode()
    assert "alle 1 fehlgeschlagenen Mails" in everything and 'href="/mails?state=failed"' in everything


@pytest.mark.parametrize("path", ["/mails/fehler/alle?aktion=ignore&gruppe=xyz",
                                  "/mails/fehler/alle?aktion=ignore&gruppe=ABCDEF123456"])
def test_a_forged_group_of_a_batch_is_refused(web, path):
    assert web.browser.request("GET", path).status == 422


@pytest.mark.parametrize("group", ["xyz", "a" * 13, "../etc"])
def test_a_forged_group_filter_is_refused(web, group):
    assert web.browser.request("GET", f"/mails?state=failed&gruppe={group}").status == 422


def test_the_groups_are_shown_in_english(web):
    failing(web, FIRST, code="permanent_adapter_error",
            issues=[ValidationIssue(stage=ProcessingStage.EVENT_EXTRACTION, code="llm_credit_exhausted",
                                    occurred_at=T0)])
    failing(web, FIRST + 1, code="permanent_adapter_error", stage="duplicate_precheck")
    groups = queries(web).failure_groups()
    with use_locale(Locale.EN):
        panel = group_panel(groups, {ACCOUNT: (1, "Familie")}, "UTC", groups[0]["id"])
    assert "Errors by cause" in panel and "AI credit used up" in panel and "Service: AI service" in panel
    assert "Calendars and task lists" in panel and "Service refuses permanently" in panel
    assert "Stage: Appointment detection" in panel and "Mailbox: Familie" in panel and ">shown<" in panel
    assert "Show all errors" in panel and "1 email" in panel and "Fehler" not in panel


def test_problem_overview_groups_27_once_and_expires_after_repair(web):
    from mailhelp.web.banners import digest
    for index in range(27):
        failing(web, FIRST + index)
    web.site.refresh_overview()
    banner = next(b for b in web.site.banners() if b.id.startswith("failed-mails:"))
    url = "/probleme?fall=" + digest((banner,))
    page = web.browser.request("GET", url).body.decode()
    assert "27 Mails" in page and "Alle Probleme anzeigen" in page
    assert queries(web).failure_groups()[0]["id"] in page
    for index in range(27):
        repair(web, FIRST + index)
    web.site.refresh_overview()
    assert "Keine aktuellen Probleme" in web.browser.request("GET", url).body.decode()
    assert web.browser.request("GET", "/probleme").status == 200


def test_overview_keeps_unresolved_writes_separate(web, monkeypatch):
    from mailhelp.domain.proposal import ProposalStatus
    from mailhelp.web.banners import SystemBanner, digest
    banners = (SystemBanner("calendar", "warn", "Offline", "/status", "Status"),
               SystemBanner("detached", "warn", "Nur Hinweis"))
    monkeypatch.setattr(web.site, "banners", lambda *args, **kwargs: banners)
    target = web.dialog.repository.load_current(mail_id(1), "elternabend")
    web.dialog.persist(target.model_copy(update={"status": ProposalStatus.UNCERTAIN}))
    body = web.browser.request("GET", "/probleme").body.decode()
    assert "Offline" in body and "Nur Hinweis" in body and "Eintragung prüfen" in body
    filtered = web.browser.request("GET", "/probleme?fall=" + digest(banners[:1])).body.decode()
    assert "Alle Probleme anzeigen" in filtered and "Eintragung prüfen" not in filtered
    web.store.save("notification-queue", {"entries": {"x": {"reference": "outage:x", "status": "failed"}}})
    assert "Ausfallwarnungen mit Zustellproblemen: 1" in web.browser.request("GET", "/status").body.decode()


def test_two_mailboxes_and_calendar_recover_independently(profiled):
    from datetime import timedelta
    from types import SimpleNamespace

    from mailhelp.domain.proposal import ProposalStatus
    from mailhelp.notifications.outages import due
    from mailhelp.support.connection_health import ConnectionHealthRecorder

    web = profiled.web
    now = T0
    recorder = ConnectionHealthRecorder(web.store, lambda: now)
    service = SimpleNamespace(app=SimpleNamespace(store=web.store, settings=profiled.cfg),
                              site=web.site, queue=SimpleNamespace(clock=lambda: now))
    a = dict(service="imap", account_id=ACCOUNT, mailbox=1)
    b = dict(service="imap", account_id="c"*24, mailbox=2)
    calendar = dict(service="google_calendar", profile=1)
    recorder.observe("poll_failed", dict(b, error="IMAP-Anmeldung vom Server abgelehnt"))
    recorder.observe("authentication_failed", calendar)
    recorder.observe("messages_discovered", a)
    for i in range(27):
        failing(web, FIRST+i, account=b["account_id"])
    item = web.dialog.repository.load_current(mail_id(1), "elternabend")
    web.dialog.persist(item.model_copy(update={"status": ProposalStatus.UNCERTAIN}))
    web.site.refresh_overview()
    now += timedelta(minutes=31)
    assert sorted(due(service).values()) == [1, 2]
    page = web.browser.request("GET", "/probleme").body.decode()
    assert "27 Mails" in page and "Google Kalender" in page and "Eintragung prüfen" in page
    assert len(queries(web).failure_groups()) == 1
    recorder.observe("messages_discovered", b)
    for i in range(27):
        repair(web, FIRST+i)
    web.site.refresh_overview()
    assert list(due(service).values()) == [1]
    recorder.observe("access_confirmed", calendar)
    assert not due(service)
    page = web.browser.request("GET", "/probleme").body.decode()
    assert "27 Mails" not in page and "Eintragung prüfen" in page and web.writer.created == 0
