"""Proposal decision state transitions, separate from update routing."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from ..domain.processing import TelegramDialogState
from ..domain.proposal import (
    MATCHING_QUESTION,
    ActionLedgerEntry,
    DuplicateMatchInfo,
    Proposal,
    ProposalKind,
    ProposalStatus,
    invalidate_creation_permissions,
)
from ..i18n import de
from ..persistence.ledger import ActionLedgerPort
from ..persistence.proposals import ProposalRepository
from ..persistence.storage import JsonStore
from ..proposals import similar_events
from ..proposals.proposal_reconciliation import ProposalReconciliationService
from ..review.errors import AnswerRequired, StaleCommand
from ..review.results import ResultStatus
from ..review.verification_texts import VERIFYING_MESSAGE
from .callbacks import Decision, DecisionAction, apply_decision
from .client import TelegramTransport
from .formatting import clarification_prompt
from .writes import ProposalPersistence, WriteExecution

if TYPE_CHECKING:
    from ..proposals.precheck import DuplicatePreCheckService


class ProposalDecisionService:
    """Validate version-bound decisions and perform their state transitions."""

    def __init__(
        self,
        store: JsonStore,
        repository: ProposalRepository,
        persistence: ProposalPersistence,
        ledger: ActionLedgerPort,
        writes: WriteExecution,
        telegram: TelegramTransport,
        allowed_user: int,
        allowed_chat: int,
        configured_timezone: str = "UTC",
    ) -> None:
        self.store, self.repository, self.persistence = store, repository, persistence
        self.ledger, self.writes, self.telegram = ledger, writes, telegram
        self.allowed_user, self.allowed_chat = allowed_user, allowed_chat
        self.configured_timezone = configured_timezone
        self.precheck: DuplicatePreCheckService | None = None
        self.profile_available: Callable[[Proposal], bool] = lambda proposal: True

    def decide(self, decision: Decision, user_id: int, chat_id: int) -> str:
        """Apply the decision and return the confirmation text ("" if none)."""
        return self.decide_with_status(decision, user_id, chat_id)[1]

    def decide_with_status(self, decision: Decision, user_id: int, chat_id: int,
                           write_authorizer: Callable[[], bool] | None = None,
                           web_actor: str | None = None) -> tuple[ResultStatus, str]:
        """Apply the decision; stale or premature decisions raise a ReviewError."""
        if (user_id, chat_id) != (self.allowed_user, self.allowed_chat):
            raise PermissionError(de("Nicht autorisierte Telegram-Anfrage"))
        ProposalReconciliationService(self.store).recover()
        proposal = self._open_proposal(decision)
        if decision.action == DecisionAction.EDIT:
            return self._start_edit(proposal)
        if (
            decision.action
            in {DecisionAction.CONFIRM, DecisionAction.CONFIRM_DUPLICATE}
            and proposal.status != ProposalStatus.PENDING_CONFIRMATION
        ):
            raise AnswerRequired(de("Zuerst müssen die offenen Fragen beantwortet werden"))
        confirming = decision.action in {
            DecisionAction.CONFIRM,
            DecisionAction.CONFIRM_DUPLICATE,
        }
        if confirming and not self.profile_available(proposal):
            raise AnswerRequired(de("Zielprofil nicht mehr konfiguriert oder nicht verfügbar"))
        if confirming:
            candidates = ProposalReconciliationService(self.store).confirmation_candidates(proposal)
            if candidates:
                revised = proposal.model_copy(update={"version": proposal.version + 1,
                    "status": ProposalStatus.NEEDS_CLARIFICATION, "matching_candidates": candidates,
                    "explicit_duplicate_create_confirmed_version": None,
                    "open_questions": [MATCHING_QUESTION]})
                revised = invalidate_creation_permissions(revised)
                self._commit(proposal, revised)
                raise StaleCommand(de("Offene Entscheidungen haben sich geändert; neue Version prüfen"))
        possible = similar_events.is_possible(proposal)
        if confirming and self.precheck is not None:
            checked = self.precheck.check_proposal(proposal)
            fields = ("status", "duplicate_check_failed", "target_event_id", "time_changes", "is_cancellation",
                      "calendar_supplement")
            # 9.12.1: a possible match found only now is shown before anything is created; one found with
            # the mail's sender or thread is kept even if the check without the mail no longer sees it.
            newly_possible = similar_events.is_possible(checked) and not possible
            if newly_possible or any(getattr(checked, field) != getattr(proposal, field) for field in fields):
                checked = checked.model_copy(update={"version": proposal.version + 1,
                    "explicit_duplicate_create_confirmed_version": None})
                checked = invalidate_creation_permissions(checked)
                self._commit(proposal, checked)
                raise StaleCommand(de("Dublettenprüfung hat den Vorschlag geändert; neue Version prüfen"))
        if confirming and self._asked_about_duplicate(decision, proposal, possible):
            return (ResultStatus.NEEDS_DUPLICATE_CONFIRMATION,
                    de("✅ Doppelanlage-Prüfung wurde entgegengenommen."))
        if confirming and write_authorizer is not None and not write_authorizer():
            raise StaleCommand(de("Websitzung vor Ausführung ungültig geworden"))
        changed = (
            proposal.model_copy(update={"status": ProposalStatus.REJECTED,
                "resolution": "already_done" if decision.action == DecisionAction.ALREADY_DONE else None})
            if decision.action in {DecisionAction.REJECT, DecisionAction.ALREADY_DONE}
            else apply_decision(
                proposal,
                decision.model_copy(update={"action": DecisionAction.CONFIRM}),
                user_id,
                chat_id,
                self.allowed_user,
                self.allowed_chat,
            )
        )
        if decision.action == DecisionAction.CONFIRM_DUPLICATE:
            changed = changed.model_copy(update={
                "explicit_duplicate_create_confirmed_version": changed.version,
            })
        if confirming:
            changed = changed.model_copy(update={"confirmed_web_actor": web_actor})
        self._commit(proposal, changed)
        if changed.status == ProposalStatus.CONFIRMED:
            return self._write(changed)
        return ResultStatus.DONE, (
            de("✅ Als schon erledigt erfasst (Aufgabe bleibt als relevant vermerkt)")
            if changed.resolution == "already_done" else de("✅ Vorschlag wurde verworfen."))

    def _commit(self, previous: Proposal, changed: Proposal) -> None:
        """Claim the unchanged open version atomically, after all external reads."""
        with self.store.locked():
            if self.repository.load_current(previous.source_mail_id, previous.id) != previous:
                raise StaleCommand(de("Vorschlag inzwischen geändert oder entschieden"))
            self.persistence.persist(changed)

    def _open_proposal(self, decision: Decision) -> Proposal:
        """The exact proposal version the button belongs to, while it still awaits a decision."""
        proposal = self.repository.load_current(decision.mail_id, decision.proposal_id)
        if proposal is None:
            raise StaleCommand(de("Vorschlag wurde nicht gefunden"))
        if (proposal.source_mail_id, proposal.id, proposal.version) != (
            decision.mail_id,
            decision.proposal_id,
            decision.version,
        ) or proposal.status not in {
            ProposalStatus.PENDING_CONFIRMATION,
            ProposalStatus.NEEDS_CLARIFICATION,
        }:
            raise StaleCommand(de("Diese Schaltfläche ist veraltet"))
        return proposal

    def _start_edit(self, proposal: Proposal) -> tuple[ResultStatus, str]:
        """Open the clarification dialog; repeating it while it waits sends nothing new."""
        active = TelegramDialogState.model_validate(
            self.store.load("telegram-dialog", TelegramDialogState().model_dump()))
        if (
            (active.mail_id, active.proposal_id, active.version)
            == (proposal.source_mail_id, proposal.id, proposal.version)
            and proposal.status == ProposalStatus.NEEDS_CLARIFICATION
            and active.question is None
            and not active.retry_required
        ):
            return (ResultStatus.DONE,
                    de("✏️ Änderungsmodus läuft bereits – bitte die Rückfrage oben beantworten."))
        changed = proposal.model_copy(
            update={"status": ProposalStatus.NEEDS_CLARIFICATION}
        )
        self._commit(proposal, changed)
        self.store.save(
            "telegram-dialog",
            TelegramDialogState(
                mail_id=proposal.source_mail_id,
                proposal_id=proposal.id,
                version=proposal.version,
            ).model_dump(),
        )
        prompt = clarification_prompt(proposal, self.configured_timezone)
        self.telegram.send(self.allowed_chat, prompt)
        # The question itself is the confirmation; no second message.
        return ResultStatus.DONE, ""

    def _asked_about_duplicate(self, decision: Decision, proposal: Proposal, possible: bool) -> bool:
        """Before creating what was created before or (9.12.1) may be in the calendar, ask once."""
        duplicates = self.ledger.prior_actions(proposal)
        if decision.action == DecisionAction.CONFIRM_DUPLICATE:
            if not duplicates and not possible:
                raise StaleCommand(de("Die Doppelanlage-Bestätigung ist veraltet"))
            return False
        if duplicates:
            self._ask_about_duplicate(decision, duplicates[-1])
            return True
        if possible:
            assert proposal.duplicate_match is not None
            self._ask_about_possible(decision, proposal.duplicate_match)
            return True
        return False

    def _ask_about_possible(self, decision: Decision, match: DuplicateMatchInfo) -> None:
        """9.12.1: an entry of the same day looks like this event: create it anyway or record it as there."""
        reasons = match.details.splitlines()[1:]
        create = decision.model_copy(update={"action": DecisionAction.CONFIRM_DUPLICATE})
        there = decision.model_copy(update={"action": DecisionAction.ALREADY_DONE})
        self.telegram.send(self.allowed_chat, "\n".join([
            de("Möglicherweise schon im Kalender: „{title}“.", title=match.matched_title),
            *(f"– {reason}" for reason in reasons),
            de("Soll der Termin trotzdem neu angelegt werden?")]),
            {"inline_keyboard": [[
                {"text": de("Trotzdem anlegen"), "callback_data": create.encode(self.store)},
                {"text": de("Schon im Kalender"), "callback_data": there.encode(self.store)}]]})

    def _ask_about_duplicate(self, decision: Decision, previous: ActionLedgerEntry) -> None:
        """An action like this was created before: ask before doing it twice."""
        source = self.repository.load_mail(previous.mail_id)
        headers = source.display_headers if source is not None else None
        source_text = (de("Absender: {sender}\nBetreff: {subject}", sender=headers.sender, subject=headers.subject)
                       if headers is not None else de("Quellangaben nicht mehr verfügbar."))
        duplicate = decision.model_copy(
            update={"action": DecisionAction.CONFIRM_DUPLICATE}
        )
        reject = decision.model_copy(update={"action": DecisionAction.REJECT})
        self.telegram.send(
            self.allowed_chat,
            "\n".join(
                [
                    de("Bereits angelegt: {value} „{title}“.",
                       value="Aufgabe" if previous.kind == ProposalKind.TASK else "Termin", title=previous.title),
                    de("Frühere Quelle (Version {proposal_version}):\n{source_text}",
                       proposal_version=previous.proposal_version, source_text=source_text),
                    de("Soll die Aktion wirklich ein zweites Mal angelegt bzw. versendet werden?"),
                ]
            ),
            {
                "inline_keyboard": [
                    [
                        {
                            "text": de("Erneut anlegen"),
                            "callback_data": duplicate.encode(self.store),
                        },
                        {
                            "text": de("Nicht erneut"),
                            "callback_data": reject.encode(self.store),
                        },
                    ]
                ]
            },
        )

    def _write(self, changed: Proposal) -> tuple[ResultStatus, str]:
        """Execute the confirmed write and translate its outcome."""
        result = self.writes.execute(changed)
        if result.status == ProposalStatus.VERIFYING:
            # 5.2: written, but not yet proven by a fresh read; the check reports its own outcome.
            return ResultStatus.WRITTEN, VERIFYING_MESSAGE
        if result.status in {ProposalStatus.CREATED, ProposalStatus.SIMULATED}:
            # The write result message already reports the outcome.
            return ResultStatus.WRITTEN, ""
        if result.status == ProposalStatus.UNCERTAIN:
            return (ResultStatus.WRITE_UNCERTAIN,
                    de("⚠️ Vorschlag bestätigt; externe Anlage ist noch unklar."))
        if result.status == ProposalStatus.FAILED:
            return (ResultStatus.WRITE_FAILED,
                    de("❌ Vorschlag bestätigt; externe Anlage fehlgeschlagen."))
        return (ResultStatus.NOT_WRITTEN,
                de("⚠️ Vorschlag intern bestätigt; keine externe Anlage ausgeführt."))

__all__ = ["ProposalDecisionService"]
