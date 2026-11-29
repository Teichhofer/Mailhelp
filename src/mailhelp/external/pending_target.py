"""An authenticated access with a missing target must never fall back to an old target."""
from typing import NoReturn

from ..domain.proposal import Proposal
from .contracts import ExternalUnavailable, TargetWriter


class PendingTarget(TargetWriter):
    calendar_reminder_enabled = False
    calendar_reminder_minutes = 0
    def __init__(self, role: str, target: str, profile: int) -> None:
        self.role, self.target, self.target_profile = role, target, profile
        self.service, self.label = "unavailable", "Angemeldet – Ziel auswählen"

    def check_access(self) -> NoReturn:
        raise ExternalUnavailable("Angemeldet – Ziel auswählen")

    def reconcile(self, key: str) -> NoReturn:
        self.check_access()

    def prepare(self, proposal: Proposal, key: str) -> NoReturn:
        self.check_access()

    def close(self) -> None:
        pass

    def fetch_events_in_window(self, start: object, end: object, *, strict: bool = False) -> NoReturn:
        self.check_access()

    def fetch_active_tasks(self, *, strict: bool = False) -> NoReturn:
        self.check_access()
