"""9.8.9: what the read-only access check found that only the user can repair.

``confirm_access`` checks every used service at start and every 15 minutes and logs
``access_check_failed`` with a typed ``cause`` (9.4). Only causes that need a choice or a new sign-in
count: a target still to be chosen, a disabled interface, a missing target or permission, a grant that
is no longer valid and a refused sign-in. Network trouble and timeouts pass by themselves and never
count. A later success of the same service and profile removes the entry; a finished check round
also drops entries it no longer found, such as those of a deactivated profile.

Until 9.8.8 a signed-in Google access without a chosen calendar was only named on the status page,
so calendar entries stayed impossible for days without a visible hint.

The entries live in memory only: the check after every start finds them again within seconds, and
the stored state files keep their format, so returning to an older version needs no migration.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

ACTIONABLE = frozenset({"target_pending", "api_disabled", "permission", "target_missing", "auth_reconnect",
                        "login_rejected", "scope_missing"})
# Contacts that prove the service and profile work again (binding_activated: a new target was installed).
SUCCESS = frozenset({"access_confirmed", "binding_activated", "create_completed", "duplicate_updated",
                     "letters_listed", "request_completed"})
ROUND_STARTED = "access_round_started"
ROUND_FINISHED = "access_round_finished"


@dataclass(frozen=True)
class AccessProblem:
    service: str
    number: int
    cause: str
    seen: datetime


def _number(context: dict[str, Any]) -> int:
    """Target profile, or the IServ account; a service without either counts as profile 1."""
    for name in ("profile", "account"):
        value = context.get(name)
        if isinstance(value, int) and not isinstance(value, bool) and 1 <= value <= 99:
            return value
    return 1


class AccessProblems:
    """Not thread-safe on its own: the metrics recorder calls it under its lock."""

    def __init__(self, clock: Callable[[], datetime] = lambda: datetime.now(UTC)) -> None:
        self.clock = clock
        self._items: dict[tuple[str, int], AccessProblem] = {}
        self._round: set[tuple[str, int]] | None = None

    def observe(self, event: str, context: dict[str, Any]) -> bool:
        """Apply one event; True when the shown problems changed."""
        if event == ROUND_STARTED:
            self._round = set()
            return False
        if event == ROUND_FINISHED:
            checked, self._round = self._round, None
            if checked is None:
                return False
            stale = set(self._items) - checked
            for key in stale:
                del self._items[key]
            return bool(stale)
        service = context.get("service")
        if not isinstance(service, str) or not service:
            return False
        key = (service, _number(context))
        if event == "access_check_failed":
            if self._round is not None:
                self._round.add(key)
            cause = context.get("cause")
            if cause not in ACTIONABLE:
                return False  # transient: neither a new problem nor proof of a repair
            previous = self._items.get(key)
            self._items[key] = AccessProblem(service, key[1], str(cause), self.clock())
            return previous is None or previous.cause != cause
        if event in SUCCESS:
            return self._items.pop(key, None) is not None
        return False

    def current(self) -> tuple[AccessProblem, ...]:
        return tuple(sorted(self._items.values(), key=lambda item: (item.service, item.number)))


__all__ = ["ACTIONABLE", "ROUND_FINISHED", "ROUND_STARTED", "SUCCESS", "AccessProblem", "AccessProblems"]
