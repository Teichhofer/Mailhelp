"""9.10.4 (Planung 9.10, AP 20): a profile without a task service.

The analysis extracts no tasks for such a profile (``pipeline_proposals``); a task proposal that still
reaches this writer, for example the manual check of an oversized attachment, is refused before any
provider is called. There is nothing to sign in to and nothing to check.
"""
from __future__ import annotations

from typing import NoReturn

from ..domain.proposal import Proposal
from .contracts import ExternalRefused, TargetWriter

NO_TASKS = "none"
REFUSAL = "Kein Aufgabendienst eingerichtet – Aufgaben werden nicht eingetragen"


class NoTaskService(ExternalRefused):
    """A task was to be written to a profile that has no task service."""


class NoTasks(TargetWriter):
    service = NO_TASKS
    role = "tasks"
    target = ""
    label = "Kein Aufgabendienst"

    def __init__(self, profile: int = 1) -> None:
        self.target_profile = profile

    @property
    def supports_remove(self) -> bool:
        return False

    def check_access(self) -> None:
        """Nothing to reach: no account, no list."""

    def reconcile(self, key: str) -> None:
        return None

    def prepare(self, proposal: Proposal, key: str) -> NoReturn:
        raise NoTaskService(REFUSAL)

    def close(self) -> None:
        pass


__all__ = ["NO_TASKS", "REFUSAL", "NoTaskService", "NoTasks"]
