"""Translate review commands to the existing Telegram dialog operations."""
from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from ..review.commands import CommandKind, CommandSource, ReviewCommand
from ..review.results import ResultStatus
from .callbacks import Decision, DecisionAction, RelevanceDecision
from .commands import TelegramCommands

if TYPE_CHECKING:
    from .dialog import TelegramDialogController


_DECISION_ACTIONS = {
    CommandKind.CONFIRM: "confirm",
    CommandKind.CONFIRM_DUPLICATE: "confirm_duplicate",
    CommandKind.REJECT: "reject",
    CommandKind.ALREADY_DONE: "already_done",
    CommandKind.START_CLARIFICATION: "edit",
}


class DialogActions:
    def __init__(self, controller: TelegramDialogController) -> None:
        self.controller = controller

    def decide(self, command: ReviewCommand, authorize: Callable[[], bool]) -> tuple[ResultStatus, str]:
        assert command.proposal_id is not None
        decision = Decision(
            mail_id=command.mail_id, proposal_id=command.proposal_id, version=command.version,
            action=DecisionAction(_DECISION_ACTIONS[command.kind]),
        )
        controller = self.controller
        return controller.decision_service.decide_with_status(
            decision, controller.user_id, controller.chat_id, write_authorizer=authorize,
            web_actor=command.actor if command.source == CommandSource.WEB else None)

    def relevance(self, command: ReviewCommand, offset: int) -> str | None:
        assert command.decision is not None
        return self.controller.decide_relevance(
            RelevanceDecision(mail_id=command.mail_id, version=command.version, decision=command.decision), offset)

    def cancel(self) -> None:
        controller = self.controller
        TelegramCommands(controller.store, controller.repository, controller.presenter,
                         controller.telegram, controller.chat_id, controller.relevance, controller.outbox).cancel()
