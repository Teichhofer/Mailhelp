"""9.8.9: what the read-only access check found that only the user can repair.

``confirm_access`` checks every used service at start and every 15 minutes and logs
``access_check_failed`` with a typed ``cause`` (9.4). Only causes that need a choice or a new sign-in
count: a target still to be chosen, a disabled interface, a missing target or permission, a grant that
is no longer valid and a refused sign-in. Network trouble and timeouts pass by themselves and never
count. A later success of the same service and profile removes the entry; a finished check round
also drops entries it no longer found, such as those of a deactivated profile.

Until 9.8.8 a signed-in Google access without a chosen calendar was only named on the status page,
so calendar entries stayed impossible for days without a visible hint.

9.9.1: the sign-in and the target of a connection are kept apart. A refused sign-in hides, but keeps,
the last finding about the target (which cannot be checked without it); an answer about the target proves
that the sign-in works again.

9.9.6: a binding names the version of an OAuth connection (``binding_generation``). Once a new version is
selected or activated, results tagged with an older one are late answers of the replaced client: they
neither clear nor bring back a notice. Results without a version (connections without OAuth binding) count.

The entries live in memory only: the check after every start finds them again within seconds, and
the stored state files keep their format, so returning to an older version needs no migration.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any

ACTIONABLE = frozenset({"target_pending", "api_disabled", "permission", "target_missing", "auth_reconnect",
                        "login_rejected", "scope_missing", "read_only"})
# 9.9.1: causes of the sign-in; every other actionable cause is about the chosen target.
SIGN_IN = frozenset({"login_rejected", "auth_reconnect", "scope_missing"})
# Contacts that prove the service and profile work again (binding_activated: a new target was installed).
SUCCESS = frozenset({"access_confirmed", "binding_activated", "create_completed", "duplicate_updated",
                     "letters_listed", "request_completed"})
ROUND_STARTED = "access_round_started"
ROUND_FINISHED = "access_round_finished"
# 9.9.6: events that name the connection version in use.
BINDINGS = frozenset({"binding_activated", "binding_selected"})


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
        # (service, number, "sign_in" | "target") -> the latest finding of that kind.
        self._items: dict[tuple[str, int, str], AccessProblem] = {}
        self._round: set[tuple[str, int]] | None = None
        # (service, number) -> the connection version in use, from the latest binding event.
        self._bindings: dict[tuple[str, int], str] = {}

    def observe(self, event: str, context: dict[str, Any]) -> bool:
        """Apply one event; True when the shown problems changed."""
        if event == ROUND_STARTED:
            self._round = set()
            return False
        if event == ROUND_FINISHED:
            checked, self._round = self._round, None
            if checked is None:
                return False
            before = self._shown()
            for key in [key for key in self._items if key[:2] not in checked]:
                del self._items[key]
            return self._shown() != before
        service = context.get("service")
        if not isinstance(service, str) or not service:
            return False
        connection = (service, _number(context))
        generation = context.get("binding_generation")
        if event in BINDINGS and isinstance(generation, str) and generation:
            self._bindings[connection] = generation
        elif generation and self._bindings.get(connection, generation) != generation:
            return False  # 9.9.6: a late result of a replaced connection version
        before = self._shown()
        if event == "access_check_failed":
            if self._round is not None:
                self._round.add(connection)
            cause = context.get("cause")
            if cause not in ACTIONABLE:
                return False  # transient: neither a new problem nor proof of a repair
            kind = "sign_in" if cause in SIGN_IN else "target"
            if kind == "target":
                self._items.pop((*connection, "sign_in"), None)  # the provider answered: the sign-in works
            self._items[(*connection, kind)] = AccessProblem(service, connection[1], str(cause), self.clock())
        elif event in SUCCESS:
            for kind in ("sign_in", "target"):
                self._items.pop((*connection, kind), None)
        return self._shown() != before

    def _shown(self) -> tuple[tuple[str, int, str], ...]:
        return tuple((item.service, item.number, item.cause) for item in self.current())

    def current(self) -> tuple[AccessProblem, ...]:
        """The problems to show: a refused sign-in instead of the target finding it makes unverifiable."""
        shown = [item for (service, number, kind), item in self._items.items()
                 if kind == "sign_in" or (service, number, "sign_in") not in self._items]
        return tuple(sorted(shown, key=lambda item: (item.service, item.number)))


__all__ = ["ACTIONABLE", "BINDINGS", "ROUND_FINISHED", "ROUND_STARTED", "SIGN_IN", "SUCCESS", "AccessProblem",
           "AccessProblems"]
