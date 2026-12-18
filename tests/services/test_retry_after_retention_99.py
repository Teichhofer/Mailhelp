"""9.9.4 (AP 08): retries within the retention periods – what may continue, what is removed, safe refetch."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest

from mailhelp.config import RetentionSettings
from mailhelp.domain.mail import MailState
from mailhelp.domain.processing import ProcessingError, ProcessingErrorCode, ProcessingStage
from mailhelp.domain.relevance import RelevanceDialog
from mailhelp.domain.retry import ProcessingRetry
from mailhelp.llm.adapter import PermanentError
from mailhelp.mailbox.imap import FetchedMail, MessageNotFound, UIDValidityChanged
from mailhelp.persistence.storage import JsonStore
from mailhelp.processing.orchestrator import Orchestrator, ProcessingOutcome
from mailhelp.review.commands import ReviewCommand
from mailhelp.review.error_reporting import error_report
from mailhelp.review.errors import StaleCommand
from mailhelp.review.processing_actions import apply
from mailhelp.runtime.retention import RetentionService
from tests.fakes.factories import build_mail_state
from tests.fakes.log_fakes import RecordingLogger as Log
from tests.fakes.shared_application import Imap, Orch, Store, Telegram, app
from tests.fakes.shared_services import AnalyzerStub, Notify

NOW = datetime(2026, 12, 18, 6, 0, tzinfo=UTC)
RAW = b"Message-ID: <elternabend-1@schule.example.test>\nFrom: schule@example.test\nSubject: Elternabend\n\nAm Dienstag."
OTHER = b"Message-ID: <werbung-9@shop.example.test>\nFrom: shop@example.test\nSubject: Angebot\n\nRabatt."
DAYS = RetentionSettings(full_mail_days=30, debug_llm_days=30)
ALL_EXPIRED = RetentionSettings(full_mail_days="disabled", debug_llm_days="disabled")


def failed_state(age_days=31, **changes) -> MailState:
    """A mail that failed at the relevance step; its five automatic attempts are over."""
    state = MailState(
        id="e" * 24, config_fingerprint="0" * 64,
        imap={"account_id": "0" * 24, "folder": "INBOX", "uidvalidity": 7, "uid": 12},
        created_at=NOW - timedelta(days=age_days + 1), updated_at=NOW - timedelta(days=age_days),
        mail={"text": "Am Dienstag ist Elternabend."}, display_headers={"sender": "Schule", "subject": "Elternabend"},
        llm_call_ids=["call-1"], user_note="Bitte vormerken", list_signals={},
        error=ProcessingError(code=ProcessingErrorCode.PROVIDER_RESPONSE_INVALID, stage=ProcessingStage.RELEVANCE,
                              occurred_at=NOW - timedelta(days=age_days), retryable=True),
        processing_retry=ProcessingRetry(fingerprint="f", attempts=5, first_failed_at=NOW - timedelta(days=age_days),
                                         last_failed_at=NOW - timedelta(days=age_days), abandoned=True))
    state.steps.preparation = "completed"
    steps = {key: changes.pop(key) for key in list(changes) if key in type(state.steps).model_fields}
    for key, value in steps.items():
        setattr(state.steps, key, value)
    return MailState.model_validate({**state.model_dump(), **changes})


def cleaned(tmp_path, state, settings=DAYS):
    with JsonStore(tmp_path) as store:
        store.save("mail-" + state.id, state.model_dump(mode="json"))
        result = RetentionService(store, settings, Log(), lambda: NOW).run()
        return result, store.load_model("mail-" + state.id, MailState)


@pytest.mark.parametrize(("age", "removed"), [(29, False), (30, True), (31, True)])
def test_before_on_and_after_the_deadline(tmp_path, age, removed):
    result, state = cleaned(tmp_path, failed_state(age))
    assert result.protected == 0 and result.mail_scrubbed == int(removed) and result.debug_scrubbed == int(removed)
    if not removed:
        assert state.mail is not None and state.llm_call_ids == ["call-1"] and state.user_note == "Bitte vormerken"
        assert not state.missing_analysis_steps
        return
    assert state.mail is None and state.llm_call_ids == [] and state.user_note is None and state.list_signals is None
    # Identity, steps and error stay: the mail is listed, explained and can be fetched again.
    assert state.imap.uid == 12 and state.error.code == "provider_response_invalid"
    assert state.display_headers.subject == "Elternabend" and state.missing_analysis_steps == ("preparation",)
    assert state.can_retry_processing
    assert "Originalmail neu abrufen" in error_report(state, "Elternabend", "UTC").advice


@pytest.mark.parametrize("change", [
    {"processing_retry": None},  # an automatic retry is still due
    {"processing_retry": ProcessingRetry(fingerprint="f", attempts=2, first_failed_at=NOW, last_failed_at=NOW)},
    {"write_attempts": [{"mail_id": "e" * 24, "proposal_id": "p1", "proposal_version": 1, "service": "todoist",
                         "idempotency_key": "earlier-write"}]},
    {"summary_notification": "sending"},  # unclear whether the summary went out
    {"auto_draft": "completed"},
    {"awaiting_relevance": True, "relevance_dialog": RelevanceDialog(mail_id="e" * 24)},
])
def test_a_failed_mail_that_may_not_restart_keeps_what_it_needs(tmp_path, change):
    result, state = cleaned(tmp_path, failed_state(**change), ALL_EXPIRED)
    assert result.protected == 1 and state.mail is not None and state.llm_call_ids == ["call-1"]


def test_an_earlier_write_attempt_prevents_a_restart(tmp_path):
    state = failed_state(write_attempts=[{"mail_id": "e" * 24, "proposal_id": "p1", "proposal_version": 1,
                                          "service": "todoist", "idempotency_key": "earlier-write"}])
    state.mail = None
    assert state.missing_analysis_steps and not state.can_retry_processing
    with JsonStore(tmp_path) as store:
        store.save("mail-" + state.id, state.model_dump(mode="json"))
        with pytest.raises(StaleCommand):
            apply(store, retry(state), object())


def test_filed_or_pending_states_without_an_error_are_never_restarted_from_a_fetch():
    assert not failed_state(error=None, mail=None).can_retry_processing
    completed = failed_state(mail=None, completion="completed", summary_notification="pending")
    assert not completed.can_retry_processing  # 9.8.13 keeps its own, stricter rule for completed mails


def retry(state, key="retry-after-retention"):
    return ReviewCommand(kind="retry_mail", source="web", actor="web:test", mail_id=state.id,
                         version=state.analysis_round, idempotency_key=key)


class FirstRefused(AnalyzerStub):
    """Refuses the first relevance request for good, then answers; counts every request."""

    def __init__(self):
        super().__init__("relevant")
        self.calls = 0

    def relevance(self, mail, topics):
        self.calls += 1
        if self.calls == 1:
            raise PermanentError("abgelehnt")
        return super().relevance(mail, topics)


def failed_then_cleaned(store, analyzer, notify, raw=RAW, uid=12):
    """Process *raw* until it fails for good, let its retention expire and request „Erneut versuchen“."""
    worker = Orchestrator(analyzer, store, notify, 1, [], 1000)
    first = worker.process(FetchedMail("INBOX", 7, uid, raw))
    assert first.outcome is ProcessingOutcome.FAILED and first["steps"]["summary_notification"] == "pending"
    RetentionService(store, ALL_EXPIRED, Log(), lambda: NOW).run()
    state = store.load_model("mail-" + first["id"], MailState)
    assert state.mail is None and state.can_retry_processing
    apply(store, retry(state), worker)
    apply(store, retry(state), worker)  # a repeated request changes nothing
    return worker, first["id"]


def test_after_the_deadline_the_same_mail_is_fetched_again_and_processed_once(tmp_path):
    analyzer, notify = FirstRefused(), Notify()
    with JsonStore(tmp_path) as store:
        worker, ident = failed_then_cleaned(store, analyzer, notify)
        rebuilt = store.load_model("mail-" + ident, MailState)
        assert rebuilt.retry_requested and rebuilt.analysis_round == 2
        assert rebuilt.steps.summary_notification == "pending"  # never sent, so it still follows
        result = worker.process(FetchedMail("INBOX", 7, 12, RAW))
        again = worker.process(FetchedMail("INBOX", 7, 12, RAW))
    assert result.outcome is ProcessingOutcome.COMPLETED and result["error"] is None
    summaries = [text for text in notify.messages if "• eins" in text]
    assert analyzer.calls == 2 and len(summaries) == 1 and again["analysis_round"] == 2


@pytest.mark.parametrize("raw", [OTHER, b"From: schule@example.test\nSubject: Elternabend\n\nAm Dienstag."])
def test_a_reused_uid_does_not_restart_the_mail(tmp_path, raw):
    """The UID now holds another message (other or missing Message-ID): no analysis, content not taken."""
    analyzer, notify = FirstRefused(), Notify()
    with JsonStore(tmp_path) as store:
        worker, ident = failed_then_cleaned(store, analyzer, notify)
        result = worker.process(FetchedMail("INBOX", 7, 12, raw))
        state = store.load_model("mail-" + ident, MailState)
    assert result.outcome is ProcessingOutcome.FAILED and analyzer.calls == 1
    assert state.error.code == "message_not_found" and state.error.retryable is False
    assert [issue.code for issue in state.validation_errors] == ["source_replaced"]
    assert state.mail is None and state.display_headers.subject == "Elternabend"


class ActionRefused(AnalyzerStub):
    """Answers relevance and summary, refuses the action detection once; counts relevance requests."""

    def __init__(self):
        super().__init__("relevant")
        self.calls = self.routes = 0

    def relevance(self, mail, topics):
        self.calls += 1
        return super().relevance(mail, topics)

    def action_route(self, mail):
        self.routes += 1
        if self.routes == 1:
            raise PermanentError("abgelehnt")
        return super().action_route(mail)


def test_regression_the_refetch_of_9_8_13_checks_that_the_uid_still_holds_the_same_mail(tmp_path):
    """Until 9.9.3 „Erneut versuchen“ after retention analysed whatever message the stored UID held."""
    analyzer, notify = ActionRefused(), Notify()
    with JsonStore(tmp_path) as store:
        worker = Orchestrator(analyzer, store, notify, 1, [], 1000)
        first = worker.process(FetchedMail("INBOX", 7, 14, RAW))
        assert first.outcome is ProcessingOutcome.COMPLETED_WITH_ACTION_ERROR
        RetentionService(store, ALL_EXPIRED, Log(), lambda: NOW).run()
        state = store.load_model("mail-" + first["id"], MailState)
        assert state.steps.completion == "completed" and state.mail is None and state.can_retry_processing
        apply(store, retry(state), worker)
        result = worker.process(FetchedMail("INBOX", 7, 14, OTHER))
        state = store.load_model("mail-" + first["id"], MailState)
    assert result.outcome is ProcessingOutcome.FAILED and analyzer.calls == 1
    assert state.error.code == "message_not_found" and state.mail is None
    assert state.steps.summary_notification == "completed"  # the sent summary is not sent again


def test_without_message_ids_the_content_decides(tmp_path):
    plain = b"From: verein@example.test\nSubject: Training\n\nMontag 18 Uhr."
    analyzer, notify = FirstRefused(), Notify()
    with JsonStore(tmp_path) as store:
        worker, ident = failed_then_cleaned(store, analyzer, notify, plain, 13)
        changed = worker.process(FetchedMail("INBOX", 7, 13, plain.replace(b"18", b"19")))
        assert changed["error"]["code"] == "message_not_found"
        state = store.load_model("mail-" + ident, MailState)
        apply(store, retry(state, "second-retry"), worker)
        same = worker.process(FetchedMail("INBOX", 7, 13, plain))
    assert same["error"] is None and analyzer.calls == 2


def test_without_an_index_entry_the_mailbox_generation_is_the_evidence(tmp_path):
    analyzer, notify = FirstRefused(), Notify()
    with JsonStore(tmp_path) as store:
        worker, _ident = failed_then_cleaned(store, analyzer, notify)
        store.save("duplicate-index", {"schema_version": 1, "entries": []})
        result = worker.process(FetchedMail("INBOX", 7, 12, RAW))
    assert result["error"] is None and analyzer.calls == 2


def pending_refetch(**changes):
    state = build_mail_state("a" * 24, uid=4, sender=None, config_fingerprint="0" * 64,
                             imap={"account_id": "0" * 24, "uidvalidity": 7})
    for key, value in changes.items():
        setattr(state, key, value)
    return state


@pytest.mark.parametrize(("failure", "reason"), [(UIDValidityChanged("INBOX", 7, 8), "uidvalidity_changed"),
                                                 (MessageNotFound(), "message_not_found")])
def test_a_new_mailbox_generation_or_a_missing_mail_ends_the_retry_without_restart(tmp_path, failure, reason):
    class Gone(Imap):
        def fetch_uid(self, *args):
            self.uid_calls.append(args)
            raise failure
    orch, store = Orch(), Store({"mail-a": pending_refetch(processing_operation="retry").model_dump(mode="json")})
    service = app(tmp_path, Gone([]), Telegram([]), orch, store=store)
    assert service.mailbox.resume_pending() == []
    state = MailState.model_validate(store.values["mail-a"])
    assert orch.seen == [] and state.error.code == "message_not_found" and state.error.retryable is False
    assert state.processing_retry.abandoned
    assert any(event[1].get("reason") == reason for event in service.logger.events
               if event[0][2] == "resume_abandoned")


def test_a_cleaned_failed_mail_waits_for_a_manual_retry(tmp_path):
    state = pending_refetch(mail=None, error=ProcessingError(code="internal_error", stage="relevance",
                                                             occurred_at=NOW))
    state.steps.preparation = "completed"
    imap, orch = Imap([]), Orch()
    service = app(tmp_path, imap, Telegram([]), orch, store=Store({"mail-a": state.model_dump(mode="json")}))
    assert service.mailbox.resume_pending() == [] and imap.uid_calls == [] and orch.seen == []
