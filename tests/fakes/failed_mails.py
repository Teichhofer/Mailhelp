"""Synthetic failed mails for the failure list (9.10.7); no mail content beyond a subject."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta

from mailhelp.domain.mail import MailState
from mailhelp.domain.processing import ProcessingError
from mailhelp.domain.retry import ProcessingRetry
from mailhelp.persistence.storage import JsonStore
from tests.scenarios.web_scenario import mail_id, save_mail

FAILED_AT = datetime(2026, 11, 9, 15, 15, 20, tzinfo=UTC)


def failed_mail(store: JsonStore, number: int, *, requested: bool = False) -> str:
    """A failed mail whose automatic retries ended; *requested*: a retry was already asked for."""
    save_mail(store, number, "Verein <verein@example.test>", f"Fehler {number}")
    state = store.load_model("mail-" + mail_id(number), MailState)
    state.error = ProcessingError(code="llm_schema_validation_exhausted", stage="action_router",
                                  occurred_at=FAILED_AT, retryable=True)
    state.processing_retry = None if requested else ProcessingRetry(
        fingerprint="f", attempts=5, first_failed_at=FAILED_AT, last_failed_at=FAILED_AT + timedelta(hours=2),
        abandoned=True)
    state.processing_operation = "manual-retry-key" if requested else None
    store.save("mail-" + state.id, state.model_dump(mode="json"))
    return state.id


def change(store: JsonStore, mail: str) -> None:
    """Another analysis round started for *mail*, as after a reanalysis."""
    state = store.load_model("mail-" + mail, MailState)
    state.analysis_round += 1
    store.save("mail-" + mail, state.model_dump(mode="json"))
