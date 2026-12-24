"""Execute review commands without knowledge of the channel they came from.

The state transitions themselves stay in the existing services
(``ProposalDecisionService``, ``ProposalRevisionProcessor`` and the relevance
dialog).  The review service checks authorization and the referenced version,
translates the command for those services and returns a typed result.  It runs
in the serialized operator thread; commits also compare the authoritative state.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from typing import TYPE_CHECKING, Any, Protocol
from zoneinfo import ZoneInfo

from pydantic import ValidationError

from .. import state_names
from ..config.configuration import AdminCommand, ConfigurationService
from ..domain.mail import MailState
from ..domain.processing import AnswerStatus, ProposalClarificationState, TelegramDialogState
from ..domain.proposal import (
    RECONCILIATION_HINT,
    ActionLedger,
    Proposal,
    ProposalKind,
    ProposalStatus,
    invalidate_creation_permissions,
    reconciliation_only,
    required_revision_questions,
)
from ..domain.verification import OPERATIONS, WriteVerification, operation_id
from ..i18n import de
from ..notifications.notification_context import web_reply
from ..persistence.archive import record_event, record_recheck, record_relevance
from ..persistence.revision_origin import ORIGIN
from ..persistence.storage import JsonStore
from ..processing.mail_recheck import RecheckOutcome
from ..proposals.conflicts import ConflictChoiceError, button_text, choose, label
from ..proposals.profile_binding import retarget
from ..proposals.proposal_reconciliation import ProposalReconciliationService
from . import command_reconciliation, correction, removal
from .commands import CommandKind, CommandSource, ReviewCommand
from .editing import edit_proposal
from .errors import AnswerRequired, ReviewBusy, ReviewError, StaleCommand
from .processing_actions import apply
from .reject_reasons import REJECT_REASONS
from .results import ResultStatus, ReviewResult
from .series import SeriesService
from .verification_texts import VERIFYING_MESSAGE

if TYPE_CHECKING:
    from ..external.contracts import TargetWriter

_OPEN = {ProposalStatus.PENDING_CONFIRMATION, ProposalStatus.NEEDS_CLARIFICATION}
_DIALOG = "telegram-dialog"
_RECHECK_REFUSED = {
    RecheckOutcome.NOT_FOUND: de("Diese Mail ist nicht (mehr) vorhanden."),
    RecheckOutcome.NOT_IRRELEVANT: de("Diese Mail ist nicht als irrelevant aussortiert."),
    RecheckOutcome.STALE: de("Diese Mail wird bereits erneut geprüft oder wurde inzwischen geändert."),
    RecheckOutcome.ALREADY_PENDING: de("Diese Mail wird noch verarbeitet."),
}

# Shown in the web; Telegram keeps its own confirmation texts.
_DONE_MESSAGES = {
    CommandKind.REJECT: de("Vorschlag verworfen."),
    CommandKind.REMOVE_CREATED: de("Eintrag entfernt und geprüft."),
    CommandKind.ALREADY_DONE: de("Als schon erledigt erfasst (Aufgabe bleibt als relevant vermerkt)"),
    CommandKind.START_CLARIFICATION: de("Bearbeitung gestartet – bitte die Rückfrage beantworten."),
    CommandKind.ANSWER: de("Antwort übernommen – der Vorschlag wird aktualisiert."),
    CommandKind.CANCEL_CLARIFICATION: de("Bearbeitung beendet; der Vorschlag ist unverändert."),
}
_STATUS_MESSAGES = {
    ResultStatus.WRITTEN: "Angelegt.",
    ResultStatus.NEEDS_DUPLICATE_CONFIRMATION:
        de("Diese Aktion wurde bereits früher angelegt. Wirklich erneut anlegen?"),
    ResultStatus.WRITE_UNCERTAIN: de("Bestätigt; die externe Anlage ist noch unklar und wird abgeglichen."),
    ResultStatus.WRITE_FAILED: de("Bestätigt; die externe Anlage ist fehlgeschlagen."),
    ResultStatus.NOT_WRITTEN: de("Bestätigt; keine externe Anlage ausgeführt."),
}


class ReviewActions(Protocol):
    """Apply validated decisions through the active dialog, preserving late authorization."""

    def decide(self, command: ReviewCommand, authorize: Callable[[], bool]) -> tuple[ResultStatus, str]: ...
    def relevance(self, command: ReviewCommand, offset: int) -> str | None: ...
    def cancel(self) -> None: ...


class ReviewService:
    """Authorize, check and apply one review command at a time."""

    def __init__(self, controller: Any, actions: ReviewActions,
                 web_authorizer: Callable[[str], bool] | None = None) -> None:
        self.controller, self.actions = controller, actions
        # Confirms that a web session is still valid when the command runs,
        # so a session revoked after submitting cannot act any more.
        self.web_authorizer = web_authorizer
        self.configuration: ConfigurationService | None = None
        self.completed: Callable[[ReviewCommand | AdminCommand, ReviewResult], None] | None = None
        # Resets a mail filed as irrelevant for a fresh analysis: (mail id, analysis round).
        self.recheck: Callable[[str, int], RecheckOutcome] | None = None

    def execute(self, command: ReviewCommand | AdminCommand, *, raise_errors: bool = False) -> ReviewResult:
        origin = ORIGIN.set(command.source.value)
        token = web_reply.set(command.source == CommandSource.WEB)
        try:
            result = self._execute_command(command, raise_errors=raise_errors)
            if self.completed is not None:
                self.completed(command, result)
            return result
        finally:
            ORIGIN.reset(origin)
            web_reply.reset(token)

    def _execute_command(self, command: ReviewCommand | AdminCommand, *, raise_errors: bool = False) -> ReviewResult:
        """Apply *command*; with *raise_errors*, a rejected command raises instead."""
        if isinstance(command, AdminCommand):
            if self.configuration is None:
                return ReviewResult(status=ResultStatus.INVALID, message=de("Konfigurationsdienst nicht verfügbar."))
            return self.configuration.execute(command)
        if not self._authorized(command):
            return ReviewResult(status=ResultStatus.UNAUTHORIZED, message=de("Nicht autorisiert."))
        try:
            result = self._execute(command)
            self._record(command)
            return result
        except (ReviewError, ValidationError, ValueError) as exc:
            if raise_errors:
                raise
            status = _error_status(exc)
            # Field names and error types only; values may contain mail content.
            self.controller.logger.event(
                "WARNING", "review", "command_refused", kind=command.kind.value,
                source=command.source.value, status=status.value, error_class=type(exc).__name__,
                fields=_invalid_fields(exc))
            return ReviewResult(status=status, message=_error_message(exc))

    def _record(self, command: ReviewCommand) -> None:
        if command.kind == CommandKind.UNDO_CHANGE:
            return
        if command.kind in {CommandKind.RETRY_MAIL, CommandKind.FILE_MAIL}:
            apply(self.controller.store, command)
            return
        if command.kind in {CommandKind.SERIES_ANSWER, CommandKind.SERIES_CONFIRM}:
            return
        learning = getattr(self.controller, "learning", None)
        if command.kind == CommandKind.RECHECK_MAIL:
            record_recheck(self.controller.store, command.mail_id, command.version, command.source.value,
                           command.idempotency_key)
            return
        if command.kind == CommandKind.REJECT_REASON:
            if learning is not None and command.reason is not None and command.proposal_id is not None:
                learning.reject_reason(command.mail_id, command.proposal_id, command.version, command.reason)
            return
        if command.kind == CommandKind.REMOVE_CREATED:
            if learning is not None and command.proposal_id is not None:
                learning.proposal_decision(command.mail_id, command.proposal_id, command.version, "remove",
                                           command.source.value, command.idempotency_key)
            return
        if command.proposal_id is None:
            state = self.controller.store.load_model(state_names.mail(command.mail_id), MailState)
            if state is not None:
                record_relevance(self.controller.store, state, command.source.value, command.idempotency_key)
            if learning is not None:
                learning.relevance_decision(command.mail_id, command.source.value, command.idempotency_key)
            return
        current = self.controller.repository.load_current(command.mail_id, command.proposal_id)
        if current is not None:
            record_event(self.controller.store, current, command.kind.value, command.source.value,
                         command.idempotency_key)
        if learning is not None:
            learning.proposal_decision(command.mail_id, command.proposal_id, command.version, command.kind.value,
                                       command.source.value, command.idempotency_key, command.text)

    def reconcile(self, command: ReviewCommand | AdminCommand) -> ReviewResult:
        return command_reconciliation.reconcile(self, command)

    def resume_admitted(self, command: ReviewCommand | AdminCommand) -> ReviewResult:
        return command_reconciliation.resume_admitted(self, command)

    def _took_effect(self, command: ReviewCommand) -> bool:
        return command_reconciliation._took_effect(self, command)

    def _authorized(self, command: ReviewCommand) -> bool:
        if command.source == CommandSource.TELEGRAM:
            return command.actor == (
                f"telegram:{self.controller.user_id}:{self.controller.chat_id}")
        return (command.actor.startswith("web:") and self.web_authorizer is not None
                and self.web_authorizer(command.actor))

    def _execute(self, command: ReviewCommand) -> ReviewResult:
        if command.kind in {CommandKind.SERIES_ANSWER, CommandKind.SERIES_CONFIRM}:
            return SeriesService(self).execute(command)
        ProposalReconciliationService(self.controller.store).recover()
        if command.kind == CommandKind.VERIFY_ENTRY:
            return self._verify_entry(command)
        if command.kind == CommandKind.RECHECK:
            previous = self._recheck_target(command)
            precheck = self.controller.decision_service.precheck
            if precheck is None:
                raise ValueError("Dublettenprüfung nicht verfügbar")
            # 9.12.1: with the mail, so its sender and thread count for a possible match again.
            source = self.controller.repository.load_mail(previous.source_mail_id)
            result = precheck.check_proposal(previous.model_copy(update={"duplicate_check_failed": False,
                "open_questions": [q for q in previous.open_questions
                    if q != "Dublettenprüfung nicht verfügbar; vor einer Anlage erneut prüfen."]}),
                mail_context=source.mail if source is not None else None)
            with self.controller.store.locked():
                if self._recheck_target(command) != previous:
                    raise StaleCommand(de("Vorschlag inzwischen geändert"))
                questions = required_revision_questions(result)
                status = (result.status if result.status == ProposalStatus.ALREADY_EXISTS else
                          ProposalStatus.NEEDS_CLARIFICATION if questions else ProposalStatus.PENDING_CONFIRMATION)
                result = result.model_copy(update={"version": previous.version + 1,
                    "open_questions": list(dict.fromkeys([*result.open_questions, *questions])), "status": status})
                result = invalidate_creation_permissions(result)
                self.controller.persist(result)
            return ReviewResult(status=ResultStatus.DONE, message=de("Erneut geprüft; separat bestätigen."))
        if command.kind == CommandKind.RETARGET:
            previous = self._target(command)
            cfg = getattr(self.controller.relevance_handler, "mailbox_settings", None)
            if cfg is None:
                raise ValueError("Zielprofile nicht verfügbar")
            # The command validator requires both values for a retarget.
            assert command.target_profile is not None and command.proposal_hash is not None
            changed = retarget(cfg, previous, command.target_profile, command.proposal_hash)
            self._commit(previous, changed)
            self.controller.send_proposal(changed)
            return ReviewResult(status=ResultStatus.DONE, message=de("Ziel umgestellt; neue Version separat "
                                                                     "bestätigen."))
        if command.kind in {CommandKind.MERGE, CommandKind.SEPARATE, CommandKind.RESTORE, CommandKind.DEFAULTS}:
            return self._reconcile_proposal(command)
        if command.kind == CommandKind.EDIT:
            assert command.patch is not None  # ReviewCommand requires a patch for EDIT
            previous = self._target(command)
            targets = {previous.target}
            handler = self.controller.relevance_handler
            configured = getattr(handler, "targets", None)
            if configured is not None:
                targets.add(configured.task_target if previous.kind.value == "task" else configured.calendar_target)
            base = previous
            if command.target_profile is not None:
                # 9.10.9: the list editor changes target profile and fields together, as one new version.
                cfg = getattr(handler, "mailbox_settings", None)
                if cfg is None:
                    raise ValueError("Zielprofile nicht verfügbar")
                assert command.proposal_hash is not None  # the command validator requires both values
                base = retarget(cfg, previous, command.target_profile, command.proposal_hash)
                targets.add(base.target)
            revised = edit_proposal(base, command.patch, self.controller.configured_timezone, targets)
            if revised.version > previous.version + 1:
                revised = revised.model_copy(update={"version": previous.version + 1})
            self._commit(previous, revised)
            record_event(self.controller.store, revised, "edit", command.source.value, command.idempotency_key)
            if revised.version != previous.version:
                self.controller.send_proposal(revised)
            return ReviewResult(status=ResultStatus.DONE, message=de("Neue Version gespeichert; bitte separat "
                                                                     "bestätigen."))
        handlers = {CommandKind.RETRY_MAIL: self._processing, CommandKind.FILE_MAIL: self._processing,
                    CommandKind.RELEVANCE: self._relevance, CommandKind.RECHECK_MAIL: self._recheck,
                    CommandKind.ANSWER: self._answer, CommandKind.CANCEL_CLARIFICATION: self._cancel,
                    CommandKind.CHOOSE_EVENT: self._choose_event, CommandKind.CHOOSE_VARIANT: self._choose_variant,
                    CommandKind.REJECT_REASON: self._reject_reason,
                    CommandKind.UNDO_CHANGE: self._undo_change, CommandKind.REMOVE_CREATED: self._remove_created}
        return handlers.get(command.kind, self._decide)(command)

    def _writer_for(self, proposal: Proposal) -> TargetWriter | None:
        return removal._writer_for(self, proposal)

    def _removal_window_minutes(self) -> int:
        return removal._removal_window_minutes(self)

    def _is_within_removal_window(self, proposal: Proposal) -> bool:
        return removal._is_within_removal_window(self, proposal)

    def _undo_change(self, command: ReviewCommand) -> ReviewResult:
        return correction.execute(self, command)

    def _remove_created(self, command: ReviewCommand) -> ReviewResult:

        return removal._remove_created(self, command)

    def _reject_reason(self, command: ReviewCommand) -> ReviewResult:
        assert command.proposal_id is not None
        assert command.reason is not None
        if command.reason not in REJECT_REASONS:
            raise ValueError(f"Unbekannter Ablehnungsgrund: {command.reason}")
        with self.controller.store.locked():
            current = self.controller.repository.load_current(command.mail_id, command.proposal_id)
            if current is None or current.version != command.version:
                raise StaleCommand(de("Vorschlag inzwischen geändert oder nicht gefunden"))
            if current.status != ProposalStatus.REJECTED:
                raise ValueError("Grund kann nur für verworfene Vorschläge angegeben werden.")
            updated = current.model_copy(update={"reject_reason": command.reason})
            self.controller.persist(updated)
        label = REJECT_REASONS[command.reason]
        return ReviewResult(status=ResultStatus.DONE, message=de("Grund gespeichert: {label}.", label=label))

    def _choose_variant(self, command: ReviewCommand) -> ReviewResult:
        """5.9.3: one value of a field conflict becomes a new version; it is not a confirmation."""

        previous = self._target(command)
        assert command.conflict_id is not None and command.variant is not None  # required by ReviewCommand
        try:
            chosen = choose(previous, command.conflict_id, command.variant)
        except ConflictChoiceError as exc:
            raise StaleCommand(str(exc)) from exc
        # choose() succeeded, so conflict and variant exist in the previous version.
        conflict = next(item for item in previous.field_conflicts if item.id == command.conflict_id)
        variant = next(item for item in conflict.variants if item.id == command.variant)
        self._commit(previous, chosen)
        self.controller.send_proposal(chosen)
        # 5.9.4: the receipt names the field and the value (plan 2.1.5), e.g. "Endzeit 20:30 Uhr übernommen".
        value = button_text(conflict, variant, ZoneInfo(self.controller.configured_timezone))
        source = variant.origin == "source"
        return ReviewResult(status=ResultStatus.DONE,
                            message=de("{label} {value} übernommen; neue Version bitte separat bestätigen." if source
                                       else "{label} {value} behalten; neue Version bitte separat bestätigen.",
                                       label=label(conflict), value=value))

    def _choose_event(self, command: ReviewCommand) -> ReviewResult:
        """Bind a change or cancellation to the calendar entry the user picked (4.6, 17.4)."""
        previous = self._target(command)
        precheck = self.controller.decision_service.precheck
        if precheck is None:
            raise ValueError("Kalenderabgleich nicht verfügbar")
        assert command.candidate is not None  # ReviewCommand requires it for CHOOSE_EVENT
        # The calendar is read outside the store lock; _commit checks the version again.
        chosen = precheck.choose_calendar_event(previous, command.candidate)
        chosen = invalidate_creation_permissions(chosen.model_copy(update={"version": previous.version + 1}))
        self._commit(previous, chosen)
        self.controller.send_proposal(chosen)
        return ReviewResult(status=ResultStatus.DONE, message=de("Kalendertermin zugeordnet; separat bestätigen."))

    def _commit(self, previous: Proposal, changed: Proposal) -> None:
        with self.controller.store.locked():
            current = self.controller.repository.load_current(previous.source_mail_id, previous.id)
            if current != previous:
                raise StaleCommand(de("Vorschlag inzwischen geändert oder entschieden"))
            self.controller.persist(changed)

    def _reconcile_proposal(self, command: ReviewCommand) -> ReviewResult:

        return command_reconciliation._reconcile_proposal(self, command)

    def _decide(self, command: ReviewCommand) -> ReviewResult:
        if command.source == CommandSource.WEB:
            # Named in web terms; Telegram's own check speaks of buttons.
            self._target(command)
        status, text = self.actions.decide(command, lambda: self._authorized(command))
        if command.source == CommandSource.TELEGRAM:
            return ReviewResult(status=status, message=text)
        # 5.2: a written but not yet verified entry is not reported as created.
        message = (text if text == VERIFYING_MESSAGE else _STATUS_MESSAGES.get(status)) or _DONE_MESSAGES[command.kind]
        return ReviewResult(status=status, message=message)

    def _relevance(self, command: ReviewCommand) -> ReviewResult:
        assert command.decision is not None
        offset = command.replay_offset or max(self.controller.receive_offset(), 1)
        try:
            text = self.actions.relevance(command, offset)
        except ReviewError:
            raise
        except ValueError as exc:
            # The relevance dialog reports a stale or answered question this way.
            raise StaleCommand(str(exc)[:500]) from exc
        if command.source == CommandSource.TELEGRAM:
            return ReviewResult(status=ResultStatus.DONE, message=text or "")
        label = "relevant" if command.decision == "relevant" else "irrelevant"
        return ReviewResult(status=ResultStatus.DONE, message=de("Mail als {label} eingestuft.", label=label))

    def _processing(self, command: ReviewCommand) -> ReviewResult:
        apply(self.controller.store, command, self.controller.relevance_handler)
        return ReviewResult(status=ResultStatus.DONE, message=(
            de("Erneuter Versuch beim nächsten Abruf.") if command.kind == CommandKind.RETRY_MAIL else
            de("Mail als nicht verarbeitet abgelegt; sie bleibt im Archiv.")))

    def _recheck(self, command: ReviewCommand) -> ReviewResult:
        if self.recheck is None:
            raise ReviewError(de("Erneute Prüfung ist in diesem Betrieb nicht verfügbar."))
        outcome = self.recheck(command.mail_id, command.version)
        if outcome is not RecheckOutcome.QUEUED:
            raise StaleCommand(_RECHECK_REFUSED[outcome])
        return ReviewResult(status=ResultStatus.DONE,
                            message=de("Die Mail wird beim nächsten Abruf mit den aktuellen Themen erneut geprüft."))

    def _target(self, command: ReviewCommand) -> Proposal:
        assert command.proposal_id is not None
        proposal: Proposal | None = self.controller.repository.load_current(command.mail_id, command.proposal_id)
        if proposal is None:
            raise StaleCommand(de("Vorschlag wurde nicht gefunden"))
        if proposal.version != command.version or proposal.status not in _OPEN:
            raise StaleCommand(de("Der Vorschlag wurde inzwischen geändert oder entschieden"))
        return proposal

    def _recheck_target(self, command: ReviewCommand) -> Proposal:
        """An open proposal, or (7.9) a closed duplicate event whose received link is compared again."""
        assert command.proposal_id is not None
        proposal: Proposal | None = self.controller.repository.load_current(command.mail_id, command.proposal_id)
        if (proposal is not None and proposal.version == command.version
                and proposal.status == ProposalStatus.ALREADY_EXISTS and proposal.kind == ProposalKind.EVENT
                and proposal.video_link is not None):
            return proposal
        return self._target(command)

    def _verify_entry(self, command: ReviewCommand) -> ReviewResult:
        """5.2: only a written, not verified entry of exactly this version is read again."""
        assert command.proposal_id is not None
        current = self.controller.repository.load_current(command.mail_id, command.proposal_id)
        if current is None or current.version != command.version or current.status != ProposalStatus.VERIFYING:
            raise StaleCommand(de("Der Vorschlag wurde inzwischen geändert oder entschieden"))
        checks = getattr(self.controller.write_executor, "verification", None)
        if checks is None or not checks.restart(current):
            raise StaleCommand(de("Für diesen Eintrag läuft bereits eine Prüfung oder sie ist abgeschlossen"))
        return ReviewResult(status=ResultStatus.DONE,
                            message=de("Erneute Prüfung gestartet – Mailhelp liest den Eintrag nur erneut."))

    def _pointer(self) -> TelegramDialogState:
        state = self.controller.store.load_model(_DIALOG, TelegramDialogState, TelegramDialogState())
        assert isinstance(state, TelegramDialogState)
        return state

    def _answer(self, command: ReviewCommand) -> ReviewResult:
        """Point the clarification at this version, then answer like Telegram free text."""
        proposal = self._target(command)
        if reconciliation_only(proposal):
            # 5.0.3: only the Vorschlagsabgleich resolves this; no text answer or LLM call.
            raise AnswerRequired(RECONCILIATION_HINT)
        pointer = self._pointer()
        target = (proposal.source_mail_id, proposal.id, proposal.version)
        if (pointer.mail_id, pointer.proposal_id, pointer.version) != target:
            if pointer.retry_required:
                raise ReviewBusy(de("Eine andere Antwort wird gerade verarbeitet; bitte gleich erneut senden."))
            if proposal.status == ProposalStatus.PENDING_CONFIRMATION:
                self._commit(proposal, proposal.model_copy(
                    update={"status": ProposalStatus.NEEDS_CLARIFICATION}))
            self.controller.store.save(_DIALOG, TelegramDialogState(
                mail_id=proposal.source_mail_id, proposal_id=proposal.id,
                version=proposal.version).model_dump(mode="json"))
        assert command.text is not None
        follow_up = self.controller.revisions.answer(command.text)
        # 5.0.3: report what the interpretation did instead of always "übernommen".
        state = self.controller.store.load_model(
            state_names.clarification(proposal.source_mail_id, proposal.id, proposal.version),
            ProposalClarificationState)
        if follow_up is not None:
            return ReviewResult(status=ResultStatus.NEEDS_ANSWER,
                                message=f"Antwort nicht übernommen – Rückfrage: {follow_up}"[:500])
        if not isinstance(state, ProposalClarificationState) or state.answer_status == AnswerStatus.INVALID:
            return ReviewResult(status=ResultStatus.NEEDS_ANSWER,
                                message=de("Antwort nicht übernommen; der Vorschlag ist unverändert."))
        if state.answer_status == AnswerStatus.PENDING:
            return ReviewResult(status=ResultStatus.DONE,
                                message=de("Antwort gespeichert – die Auswertung wird automatisch wiederholt."))
        return ReviewResult(status=ResultStatus.DONE, message=_DONE_MESSAGES[command.kind])

    def _cancel(self, command: ReviewCommand) -> ReviewResult:
        proposal = self._target(command)
        pointer = self._pointer()
        if (pointer.mail_id, pointer.proposal_id, pointer.version) != (
                proposal.source_mail_id, proposal.id, proposal.version):
            raise StaleCommand(de("Für diesen Vorschlag läuft keine Bearbeitung"))
        self.actions.cancel()
        return ReviewResult(status=ResultStatus.DONE, message=_DONE_MESSAGES[command.kind])


def _error_status(exc: Exception) -> ResultStatus:
    if isinstance(exc, StaleCommand):
        return ResultStatus.STALE
    if isinstance(exc, AnswerRequired):
        return ResultStatus.NEEDS_ANSWER
    if isinstance(exc, ReviewBusy):
        return ResultStatus.BUSY
    return ResultStatus.INVALID


def _invalid_fields(exc: Exception) -> list[str]:
    """Names and error types of the fields a validation error names, without values."""
    if not isinstance(exc, ValidationError):
        return []
    return [f"{'.'.join(map(str, error['loc'])) or 'model'}:{error['type']}"
            for error in exc.errors(include_input=False, include_url=False)][:10]


def _error_message(exc: Exception) -> str:
    if isinstance(exc, ReviewError):
        return str(exc)
    return de("Die Eingabe ist ungültig.")


def proposal_creation_time(store: JsonStore, proposal: Proposal) -> datetime | None:
    if proposal.created_at is not None:
        return proposal.created_at
    ledger = store.load_model("action-ledger", ActionLedger)
    if isinstance(ledger, ActionLedger):
        for entry in ledger.entries:
            if (entry.mail_id, entry.proposal_id, entry.proposal_version) == (
                proposal.source_mail_id, proposal.id, proposal.version
            ):
                return entry.created_at
    for operation in OPERATIONS:
        rec = store.load_model(
            state_names.write_verification(
                operation_id(proposal.source_mail_id, proposal.id, proposal.version, operation)
            ),
            WriteVerification,
        )
        if rec is not None:
            if rec.receipt is not None:
                return rec.receipt.written_at
            return rec.created_at
    return None


__all__ = ["ReviewService", "proposal_creation_time"]
