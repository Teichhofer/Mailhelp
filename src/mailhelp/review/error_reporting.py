"""7.3: understandable reports of failed mails – stage, cause, advice and retries, never content.

The report names only the processing stage, the typed error code, times, the number of attempts,
validation paths and model call ids. Mail text, addresses, tokens and provider answers are never
part of it, also not of the copyable text.

9.9.2: every report carries a diagnosis from ``support.diagnosis`` – affected function, effect and next
step. A permanently refused AI request is told apart by its HTTP status (invalid request, refused key,
missing credit); the operator additionally sees where it is repaired, customers do not.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo

from ..domain.mail import MailState
from ..domain.processing import ProcessingErrorCode
from ..support.diagnosis import DIAGNOSES, LLM_CAUSES, diagnose
from .explanation import ERROR_TEXTS
from .views import ERROR_LABELS, STAGE_LABELS

MAX_ATTEMPTS = 5
ADVICE = {code: DIAGNOSES[code.value].remedy for code in ProcessingErrorCode}


def retry_pending(state: MailState) -> bool:
    """A failed mail whose next attempt is already due: retried by hand, or waiting for the rate limit."""
    return state.retry_requested


def retry_text(state: MailState) -> str:
    retry = state.processing_retry
    if retry_pending(state):
        return "Erneuter Versuch angefordert; die Mail wird beim nächsten Abruf verarbeitet."
    if retry is None:
        return "Keine automatischen Versuche."
    if retry.abandoned:
        return f"{retry.attempts} von {MAX_ATTEMPTS} automatischen Versuchen durchgeführt. Automatische " \
               "Wiederholung pausiert."
    return f"{retry.attempts} von {MAX_ATTEMPTS} automatischen Versuchen durchgeführt; Mailhelp versucht es " \
           "weiter."


def error_summary(code: str, stage: str, attempts: int | None) -> str:
    """One line for the mail list, e.g. ``Fehler: KI-Antwort wiederholt ungültig (Stufe: …, 5 Fehlversuche)``."""
    tried = "" if not attempts else f", {attempts} Fehlversuch{'e' if attempts != 1 else ''}"
    return f"Fehler: {ERROR_LABELS.get(code, code)} (Stufe: {STAGE_LABELS.get(stage, stage)}{tried})"


def _local(value: datetime | None, zone: ZoneInfo) -> str:
    return "–" if value is None else value.astimezone(zone).strftime("%d.%m.%Y, %H:%M:%S Uhr")


@dataclass(frozen=True)
class ErrorReport:
    mail_id: str
    subject: str
    stage: str
    stage_label: str
    code: str
    label: str
    explanation: str
    advice: str
    diagnosis: str
    function: str
    effect: str
    retry: str
    occurred: str
    first_failed: str
    last_failed: str
    occurred_utc: str
    attempts: str
    paths: tuple[str, ...]
    call_ids: tuple[str, ...]

    def text(self) -> str:
        """The copyable report: only identifiers, codes and times."""
        lines = ["=== Mailhelp Fehlerbericht ===", f"Mail-ID: {self.mail_id}", f"Betreff: {self.subject[:80]}",
                 f"Fehlercode: {self.code}", f"Diagnose: {self.diagnosis}", f"Verarbeitungsstufe: {self.stage}",
                 f"Zeitpunkt: {self.occurred_utc}",
                 f"Versuche: {self.attempts}"]
        lines += [f"Feldpfad: {path}" for path in self.paths]
        lines += [f"LLM-Calls: {', '.join(self.call_ids)}"] if self.call_ids else []
        return "\n".join([*lines, "=============================="])


def failure_cause(state: MailState) -> str:
    """9.9.3: the stable cause of a failed mail – its diagnosis code; only called with an error.

    A refused AI request counts by the typed cause of its own stage; anything else keeps its error
    code, so a cause that was not found is never borrowed from another stage or failure.
    """
    error = state.error
    assert error is not None
    causes = [issue.code for issue in state.validation_errors
              if issue.stage == error.stage and issue.code in LLM_CAUSES.values()]
    return diagnose(causes[-1] if causes and error.code == ProcessingErrorCode.PERMANENT_ADAPTER_ERROR
                    else error.code.value).code


def error_report(state: MailState, subject: str, timezone: str, *, operator: bool = False) -> ErrorReport | None:
    """The report of a failed mail that is not filed; ``None`` otherwise."""
    error = state.error
    if error is None or state.processing_filed:
        return None
    found = diagnose(failure_cause(state))
    zone, retry = ZoneInfo(timezone), state.processing_retry
    if retry is None:
        attempts = "angefordert" if retry_pending(state) else "–"
    else:
        attempts = f"{retry.attempts}/{MAX_ATTEMPTS}" + (" (pausiert)" if retry.abandoned else "")
    return ErrorReport(
        mail_id=state.id, subject=subject, stage=error.stage.value,
        stage_label=STAGE_LABELS.get(error.stage.value, error.stage.value), code=error.code.value,
        label=ERROR_LABELS.get(error.code.value, error.code.value), explanation=ERROR_TEXTS[error.code],
        advice=("Mit „Erneut versuchen“ die Originalmail neu abrufen und analysieren."
                if state.missing_analysis_steps and state.can_retry_processing else found.steps(operator=operator)),
        diagnosis=found.code, function=found.function, effect=found.effect,
        retry=retry_text(state), occurred=_local(error.occurred_at, zone),
        first_failed=_local(retry.first_failed_at if retry else None, zone),
        last_failed=_local(retry.last_failed_at if retry else None, zone),
        occurred_utc=error.occurred_at.astimezone(ZoneInfo("UTC")).strftime("%Y-%m-%dT%H:%M:%SZ"),
        attempts=attempts,
        paths=tuple(".".join(str(part) for part in issue.path) for issue in state.validation_errors if issue.path),
        call_ids=tuple(state.llm_call_ids[-5:]))
