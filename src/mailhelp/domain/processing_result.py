"""Outcome shared by mail sources and the processing pipeline."""
from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class ProcessingOutcome(StrEnum):
    """Extern sichtbares Ergebnis eines Verarbeitungsversuchs."""

    COMPLETED = "completed"
    COMPLETED_WITH_ACTION_ERROR = "completed_with_action_error"
    WAITING = "waiting"
    FAILED = "failed"


@dataclass(frozen=True)
class ProcessingResult:
    outcome: ProcessingOutcome
    state: dict[str, Any]

    @property
    def user_action_open(self) -> bool:
        return self.outcome is ProcessingOutcome.WAITING or any(
            item["status"] in {"pending_confirmation", "needs_clarification"}
            for item in self.state.get("proposals", [])
        )

    @property
    def abandoned(self) -> bool:
        """8.5.3: a failure that is not retried automatically; only a manual retry resumes it,
        and that retry starts from the durable mail state, not from the IMAP checkpoint."""
        retry = self.state.get("processing_retry") or {}
        return self.outcome is ProcessingOutcome.FAILED and bool(retry.get("abandoned"))

    def __getitem__(self, key: str) -> Any:
        """Keep state inspection concise while making the outcome explicit."""
        return self.state[key]

    def __contains__(self, key: object) -> bool:
        return key in self.state
