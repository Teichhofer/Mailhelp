"""9.9.5 (AP 02): after a recovered connection the affected mails are rechecked – safely and at most once."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from mailhelp.domain.mail import MailState
from mailhelp.domain.processing import ProcessingError, ProcessingStage
from mailhelp.domain.retry import ProcessingRetry
from mailhelp.i18n import Locale, use_locale
from mailhelp.mailbox.imap import FetchedMail
from mailhelp.persistence.storage import JsonStore
from mailhelp.processing.orchestrator import Orchestrator, ProcessingOutcome
from mailhelp.processing.recovery import OUTCOMES, RecoveryOutcome, RecoveryOutcomes, RecoveryService, load_outcomes
from mailhelp.proposals.precheck import DuplicatePreCheckService
from mailhelp.review.commands import ReviewCommand
from mailhelp.review.errors import StaleCommand
from mailhelp.review.processing_actions import apply
from mailhelp.support.connection_health import (
    RECOVERY_STATE,
    ConnectionHealthRecorder,
    Recovery,
    load_recoveries,
)
from mailhelp.web.recovery_notice import recovery_notices
from tests.fakes.factories import build_mail_state
from tests.fakes.log_fakes import RecordingLogger as Log
from tests.fakes.shared_services import AnalyzerStub, Notify
from tests.scenarios.web_scenario import proposal

T0 = datetime(2026, 12, 18, 10, 0, tzinfo=UTC)
CALENDAR = {"service": "google_calendar", "profile": 1}
RAW = b"Message-ID: <fest-1@verein.example.test>\nFrom: verein@example.test\nSubject: Sommerfest\n\nSamstag 15 Uhr."


def refused_then_confirmed(health, clock, successes=2, target=None):
    """The target refuses access (403), then the access check confirms it *successes* times."""
    target = target or CALENDAR
    health.observe("target_access_failed", {**target, "status": 403})
    for _ in range(successes):
        clock[0] += timedelta(minutes=1)
        health.observe("access_confirmed", target)


def test_two_successes_and_a_restart_record_one_recovery(tmp_path):
    clock = [T0]
    with JsonStore(tmp_path) as store:
        refused_then_confirmed(ConnectionHealthRecorder(store, lambda: clock[0]), clock)
        clock[0] += timedelta(minutes=1)
        ConnectionHealthRecorder(store, lambda: clock[0]).observe("access_confirmed", CALENDAR)  # after a restart
        [recovery] = load_recoveries(store).pending
    assert (recovery.key, recovery.service, recovery.number, recovery.code) == (
        "google_calendar", "google_calendar", 1, "permission_denied")


def failed(number, *, stage=ProcessingStage.DUPLICATE_PRECHECK, abandoned=False, profile=1, account="0" * 24,
           provider="google_calendar", **changes) -> MailState:
    state = build_mail_state(f"{number:024x}", uid=number, imap={"account_id": account, "uidvalidity": 7},
                             proposal_policy={"target_profile": profile},
                             proposals=[proposal(number, f"p{number}", kind="event", target_provider=provider,
                                                 target_profile=profile, start="2026-12-20T15:00:00+01:00",
                                                 end="2026-12-20T17:00:00+01:00")],
                             error=ProcessingError(code="internal_error", stage=stage, occurred_at=T0),
                             processing_retry=ProcessingRetry(
                                 fingerprint="f", attempts=5 if abandoned else 1, first_failed_at=T0,
                                 last_failed_at=T0, abandoned=abandoned),
                             deferred_until=None if abandoned else T0 + timedelta(minutes=5),
                             **{"mail": {"text": "Samstag 15 Uhr"}, "relevance": {
                                 "decision": "relevant", "topic_ids": [], "reason": "Termin"},
                                 "summary": {"sentences": ["Sommerfest am Samstag."]}, **changes})
    for step in ("preparation", "relevance", "summary", "completion"):
        setattr(state.steps, step, "completed")
    state.steps.action_detection = state.steps.duplicate_precheck = "failed"
    return state


def save(store, *states):
    for state in states:
        store.save("mail-" + state.id, state.model_dump(mode="json"))


def recover(store, *, service="google_calendar", number=1, key=None, sequence=1):
    store.save(RECOVERY_STATE, {"schema_version": 1, "pending": [Recovery(
        key=key or service, service=service, number=number, code="permission_denied", at=T0,
        sequence=sequence).model_dump(mode="json")]})


def load(store, number):
    return store.load_model(f"mail-{number:024x}", MailState)


def test_only_safe_due_mails_of_the_repaired_connection_are_queued_and_the_rest_is_listed(tmp_path):
    with JsonStore(tmp_path) as store:
        refetch = failed(5, mail=None)
        refetch.relevance = refetch.summary = None
        filed = failed(10, processing_filed=True)
        healthy = failed(11)
        healthy.error = healthy.processing_retry = healthy.deferred_until = None
        save(store, failed(1), failed(2, abandoned=True), failed(3, stage=ProcessingStage.RELEVANCE),
             failed(4, profile=2), refetch, failed(6, provider="todoist"), filed, healthy)
        questioned = proposal(7, "offen", kind="event", target_provider="google_calendar", target_profile=1,
                              duplicate_check_failed=True, status="needs_clarification",
                              open_questions=["Dublettenprüfung nicht verfügbar; vor einer Anlage erneut prüfen."],
                              start="2026-12-21T09:00:00+01:00",
                              end="2026-12-21T10:00:00+01:00")
        unclear = proposal(8, "unklar", kind="event", target_provider="google_calendar", target_profile=1,
                           status="uncertain", start="2026-12-22T09:00:00+01:00", end="2026-12-22T10:00:00+01:00")
        elsewhere = proposal(9, "anderswo", kind="task", target_provider="todoist", status="uncertain")
        ordinary = proposal(12, "normal", kind="event", target_provider="google_calendar", target_profile=1,
                            start="2026-12-23T09:00:00+01:00", end="2026-12-23T10:00:00+01:00")
        for item in (questioned, unclear, elsewhere, ordinary):
            store.save(f"proposal-{item.source_mail_id}-{item.id}", item.model_dump(mode="json"))
            store.save(f"proposal-{item.source_mail_id}-{item.id}-v1", item.model_dump(mode="json"))
        recover(store)
        log = Log()
        assert RecoveryService(store, log, lambda: T0).run() == 1
        queued = load(store, 1)
        assert queued.retry_requested and queued.analysis_round == 2 and queued.deferred_until is None
        assert queued.processing_operation == "recovery-1-" + f"{1:024x}"
        assert all(not load(store, n).retry_requested for n in (2, 3, 4, 5, 6))
        [outcome] = load_outcomes(store).items
        assert outcome.queued == [f"{1:024x}"]
        assert outcome.review == {f"{2:024x}": "abandoned", f"{5:024x}": "reanalysis"}
        assert outcome.proposals == {f"proposal-{7:024x}-offen": "recheck", f"proposal-{8:024x}-unklar": "uncertain"}
        assert load_recoveries(store).pending == []
        assert RecoveryService(store, log, lambda: T0).run() == 0  # nothing pending: nothing twice
        history = store.load(f"history-{1:024x}")["events"]
        assert [(event["source"], event["status"]) for event in history] == [("system", "retrying")]
    assert log.events[-1][0][2] == "recovery_checked" and log.events[-1][1]["queued_count"] == 1


def test_a_repeated_recovery_after_a_restart_queues_no_mail_twice(tmp_path):
    with JsonStore(tmp_path) as store:
        save(store, failed(1))
        recover(store)
        RecoveryService(store, Log(), lambda: T0).run()
        recover(store, sequence=2)  # a second recovery of the same connection, after a restart
        assert RecoveryService(store, Log(), lambda: T0).run() == 0
        assert load(store, 1).analysis_round == 2 and len(store.load(f"history-{1:024x}")["events"]) == 1


def test_a_mail_changed_while_the_recovery_runs_is_left_alone(tmp_path, monkeypatch):
    with JsonStore(tmp_path) as store:
        save(store, failed(1))
        recover(store)
        service = RecoveryService(store, Log(), lambda: T0)
        original = service._queue

        def changed_first(name, seen, recovery):
            state = load(store, 1)
            state.analysis_round += 1  # a manual action got there first
            save(store, state)
            return original(name, seen, recovery)
        monkeypatch.setattr(service, "_queue", changed_first)
        assert service.run() == 0 and not load(store, 1).retry_requested


def test_manual_and_automatic_requests_collide_without_double_work(tmp_path):
    with JsonStore(tmp_path) as store:
        save(store, failed(1), failed(2))
        manual = ReviewCommand(kind="retry_mail", source="web", actor="web:test", mail_id=f"{2:024x}", version=1,
                               idempotency_key="manual-first")
        apply(store, manual)
        recover(store)
        RecoveryService(store, Log(), lambda: T0).run()
        automatic, by_hand = load(store, 1), load(store, 2)
        assert automatic.retry_requested and by_hand.processing_operation == "manual-first"
        assert by_hand.analysis_round == 2  # the recovery did not touch it again
        [outcome] = load_outcomes(store).items
        assert outcome.queued == [f"{1:024x}"] and outcome.review == {}
        late = ReviewCommand(kind="retry_mail", source="web", actor="web:test", mail_id=f"{1:024x}", version=2,
                             idempotency_key="manual-late")
        with pytest.raises(StaleCommand, match="bereits angefordert"):
            apply(store, late)


def test_a_mailbox_recovery_queues_preparation_failures_of_that_account_only(tmp_path):
    with JsonStore(tmp_path) as store:
        own, other = "a" * 24, "b" * 24
        save(store, failed(1, stage=ProcessingStage.PREPARATION, account=own),
             failed(2, stage=ProcessingStage.PREPARATION, account=other),
             failed(3, account=own))
        recover(store, service="imap", key=f"imap:{own}")
        assert RecoveryService(store, Log(), lambda: T0).run() == 1 and load(store, 1).retry_requested
        recover(store, service="iserv", key="iserv:1", sequence=2)
        recover(store, service="google_oauth", key="google_oauth:mailbox-1", sequence=3)
        assert RecoveryService(store, Log(), lambda: T0).run() == 0


def test_a_sign_in_recovery_covers_the_calendars_and_task_lists_it_serves(tmp_path):
    with JsonStore(tmp_path) as store:
        save(store, failed(1), failed(2, provider="google_tasks"), failed(3, provider="microsoft_todo"))
        recover(store, service="google_oauth", key="google_oauth:profile-1")
        assert RecoveryService(store, Log(), lambda: T0).run() == 2
        assert not load(store, 3).retry_requested


class Counting(AnalyzerStub):
    def __init__(self):
        super().__init__("relevant")
        self.analyses = 0

    def relevance(self, mail, topics):
        self.analyses += 1
        return super().relevance(mail, topics)

    def summary(self, mail):
        self.analyses += 1
        return super().summary(mail)

    def action_route(self, mail):
        self.analyses += 1
        return super().action_route(mail)


class CalendarDown(DuplicatePreCheckService):
    """The calendar is unreachable for the first duplicate check of the mail."""

    def __init__(self):
        super().__init__()
        self.calls = 0

    def check_proposal(self, proposal, mail_context=None):
        self.calls += 1
        if self.calls == 1:
            raise RuntimeError("Kalender nicht erreichbar")
        return super().check_proposal(proposal, mail_context)


def test_a_repaired_target_resumes_the_duplicate_check_without_a_new_ai_analysis(tmp_path):
    """The task of the synthetic mail goes to Todoist; its repaired access continues the mail where it failed."""
    analyzer, precheck, clock = Counting(), CalendarDown(), [T0]
    with JsonStore(tmp_path) as store:
        worker = Orchestrator(analyzer, store, Notify(), 1, [], 1000, precheck=precheck)
        first = worker.process(FetchedMail("INBOX", 7, 21, RAW))
        assert first.outcome is ProcessingOutcome.COMPLETED_WITH_ACTION_ERROR
        assert first["error"]["stage"] == "duplicate_precheck" and analyzer.analyses == 3
        assert first["proposals"][0]["target_provider"] == "todoist"
        refused_then_confirmed(ConnectionHealthRecorder(store, lambda: clock[0]), clock,
                               target={"service": "todoist", "profile": 1})
        assert RecoveryService(store, Log(), lambda: clock[0]).run() == 1
        result = worker.process(FetchedMail("INBOX", 7, 21, RAW))
    assert result["error"] is None and result["steps"]["duplicate_precheck"] == "completed"
    assert analyzer.analyses == 3 and precheck.calls == 2  # the check ran again, the AI did not


def outcome(**changes):
    values = {"key": "google_calendar", "service": "google_calendar", "number": 1, "at": T0,
              "queued": [f"{1:024x}"], "review": {f"{2:024x}": "abandoned"},
              "proposals": {f"proposal-{7:024x}-offen": "recheck"}}
    return RecoveryOutcome.model_validate({**values, **changes})


def test_the_failure_list_tells_what_was_queued_and_what_waits_for_review(tmp_path):
    with JsonStore(tmp_path) as store:
        questioned = proposal(7, "offen", kind="event", target_provider="google_calendar", target_profile=1,
                              duplicate_check_failed=True, status="needs_clarification",
                              open_questions=["Dublettenprüfung nicht verfügbar; vor einer Anlage erneut prüfen."],
                              start="2026-12-21T09:00:00+01:00",
                              end="2026-12-21T10:00:00+01:00")
        store.save(f"proposal-{7:024x}-offen", questioned.model_dump(mode="json"))
        save(store, failed(2, abandoned=True))
        store.save(OUTCOMES, RecoveryOutcomes(items=[outcome()]).model_dump(mode="json"))
        text = recovery_notices(store, T0 + timedelta(hours=2), "Europe/Berlin")
        assert "Google Kalender (Profil 1) ist wieder erreichbar (18.12.2026, 11:00 Uhr)." in text
        assert "1 Mail erneut eingereiht." in text and "Zur Prüfung: 1 Mail, 1 Vorschlag." in text
        assert 'href="/abgleich"' in text
        with use_locale(Locale.EN):
            english = recovery_notices(store, T0 + timedelta(hours=2), "Europe/Berlin")
        assert "Google Calendar (profile 1) is reachable again" in english and "For review:" in english
        later = T0 + timedelta(days=2)
        assert "Zur Prüfung" in recovery_notices(store, later, "UTC")  # still open: still shown
        state = load(store, 2)
        state.processing_filed = True
        save(store, state)
        store.save(f"proposal-{7:024x}-offen", questioned.model_copy(
            update={"duplicate_check_failed": False}).model_dump(mode="json"))
        assert recovery_notices(store, later, "UTC") == ""  # handled and old: gone
        assert "Zur Prüfung" not in recovery_notices(store, T0 + timedelta(hours=1), "UTC")


def test_a_mailbox_recovery_and_damaged_records_are_told_safely(tmp_path):
    with JsonStore(tmp_path) as store:
        items = [outcome(service="imap", key="imap:" + "a" * 24, number=1, queued=[], review={}, proposals={}),
                 outcome(review={"f" * 24: "reanalysis"}, proposals={"proposal-x": "uncertain"}),
                 *[outcome(queued=[], review={}, proposals={}) for _ in range(3)]]
        store.save(OUTCOMES, RecoveryOutcomes(items=items).model_dump(mode="json"))
        text = recovery_notices(store, T0, "UTC")
        assert text.count("notice-info") == 3 and "Postfach ist wieder erreichbar" not in text  # three newest
        store.save(OUTCOMES, RecoveryOutcomes(items=items[:2]).model_dump(mode="json"))
        text = recovery_notices(store, T0, "UTC")
        assert "Postfach ist wieder erreichbar" in text and "Zur Prüfung" not in text  # unknown mail, no proposal
        store.save(OUTCOMES, {"schema_version": 1, "items": "kaputt"})
        store.save(RECOVERY_STATE, {"schema_version": 1, "pending": "kaputt"})
        assert recovery_notices(store, T0, "UTC") == "" and RecoveryService(store, Log()).run() == 0


def test_damaged_mail_and_proposal_states_are_never_acted_on(tmp_path, monkeypatch):
    from mailhelp.persistence.storage import CorruptState
    with JsonStore(tmp_path) as store:
        save(store, failed(1), failed(2, abandoned=True))
        store.save(f"proposal-{7:024x}-offen", proposal(7, "offen").model_dump(mode="json"))
        recover(store)
        real = store.peek_model

        def damaged(name, model):
            if name.endswith(f"{1:024x}") or name.startswith("proposal-"):
                raise CorruptState(name)
            return real(name, model)
        monkeypatch.setattr(store, "peek_model", damaged)
        assert RecoveryService(store, Log(), lambda: T0).run() == 0
        [result] = load_outcomes(store).items
        assert result.review == {f"{2:024x}": "abandoned"} and result.proposals == {}
        assert "Zur Prüfung: 1 Mail, 0 Vorschläge." in recovery_notices(store, T0, "UTC")
        damaged_items = outcome(review={f"{1:024x}": "abandoned"}, proposals={f"proposal-{7:024x}-offen": "recheck"})
        store.save(OUTCOMES, RecoveryOutcomes(items=[damaged_items]).model_dump(mode="json"))
        assert "Zur Prüfung" not in recovery_notices(store, T0, "UTC")  # damaged records are never counted


def test_the_main_loop_never_stops_on_a_failed_recovery(monkeypatch):
    from types import SimpleNamespace

    from mailhelp.app.application import Application

    def broken(self):
        raise OSError("Datenträger voll")
    monkeypatch.setattr(RecoveryService, "run", broken)
    log = Log()
    Application._recover(SimpleNamespace(store=None, logger=log))
    assert log.events[-1][0][2] == "recovery_failed"
