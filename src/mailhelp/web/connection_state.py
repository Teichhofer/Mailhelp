"""9.10.0 (Planung 9.10, AP 14): one status per connection, the same on every page.

A connection is in one of four states: working (green), limited (yellow), action needed (red) and not
checked (neutral). Every state carries a symbol and a text besides its colour, so it reads without colour
perception and with a screen reader.

All pages derive the state from the same evidence, without a provider call:

* an open sign-in problem (``support.connection_health``) or an actionable finding of the access check
  (``support.access_problems``) always means action needed; the notice at the top names the same;
* otherwise the newest of the observed contact since the start (metrics) and the last read-only check
  (``runtime.diagnostics``) decides. A check of an older configuration counts as not checked.

A temporary failure (network, timeout, service) is limited: it passes by itself and demands no sign-in.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Literal

from ..i18n import msg, tr
from ..runtime.diagnostics import DiagnosticResult
from ..runtime.failure_reasons import ACCESS_CAUSES
from ..support.access_problems import ACTIONABLE, AccessProblem
from ..support.connection_health import SIGN_IN, ConnectionProblem
from .pages import e

CALENDAR_SERVICES = {"google": "google_calendar", "caldav": "caldav_calendar", "outlook": "outlook_calendar"}
TASK_SERVICES = {"todoist": "todoist", "caldav": "caldav_tasks", "microsoft_todo": "microsoft_todo",
                 "apple_reminders": "apple_reminders", "google_tasks": "google_tasks", "notion": "notion"}
# 9.10.0: moved here from ``status_accounts``, which renders with this module.
Level = Literal["ok", "limited", "action", "unchecked"]
# Symbol, badge class and the always visible text of each state.
LEVELS: dict[Level, tuple[str, str, str]] = {
    "ok": ("✓", "ok", msg("Funktionsfähig")),
    "limited": ("!", "warn", msg("Eingeschränkt")),
    "action": ("✕", "danger", msg("Handlung nötig")),
    "unchecked": ("?", "neutral", msg("Ungeprüft")),
}
# The worst state of several connections, for one line about all mailboxes.
_SEVERITY: dict[Level, int] = {"ok": 0, "unchecked": 1, "limited": 2, "action": 3}
PROBLEMS = {"refresh_denied": msg("Anmeldung fehlgeschlagen."), "login_rejected": msg("Anmeldung abgelehnt."),
            "permission_denied": msg("Zugriff verweigert – eine nötige Berechtigung fehlt.")}
_RENEW = {"auth": msg("Anmeldung erneuern."), "permission": msg("Berechtigung und Ziel prüfen."),
          "unauthorized": msg("Anmeldung erneuern."), "configuration": msg("Einstellung prüfen.")}
_LATER = msg("Vorübergehend nicht erreichbar; später erneut prüfen.")
_FOLDER = msg("Ein Ordner war beim letzten Abruf nicht lesbar.")
_RIGHTS = {"writable": msg("Schreibrecht geprüft"), "unchecked": msg("Schreibrecht ungeprüft")}
_CALENDARS, _TASKS = frozenset(CALENDAR_SERVICES.values()), frozenset(TASK_SERVICES.values())


@dataclass(frozen=True)
class ConnectionState:
    level: Level
    detail: str = ""
    at: datetime | None = None


def from_check(result: DiagnosticResult) -> ConnectionState:
    """The state a read-only check proved; running and disabled checks prove nothing yet."""
    at = result.checked_at
    if result.status == "ready":
        return ConnectionState("ok", "", at)
    if result.status == "limited":
        return ConnectionState("limited", tr(_LATER), at)
    if result.status == "failed":
        if result.code in _RENEW:
            return ConnectionState("action", tr(_RENEW[result.code]), at)
        return ConnectionState("limited", tr(_LATER), at)
    detail = {"running": msg("wird geprüft"), "disabled": msg("nicht eingerichtet")}.get(result.status,
                                                                                        msg("noch nicht geprüft"))
    return ConnectionState("unchecked", tr(detail), None)


def from_observed(observed: Mapping[str, Any]) -> ConnectionState:
    """The latest contact since the start: success, a cause only the user repairs, or a passing failure."""
    raw = observed.get("checked_at")
    at = datetime.fromisoformat(raw) if isinstance(raw, str) else None
    if observed.get("status") == "ready":
        return ConnectionState("ok", tr(_RIGHTS[observed["rights"]]) if observed.get("rights") in _RIGHTS else "",
                               at)
    if observed.get("status") == "failed":
        cause = observed.get("cause")
        if cause in ACTIONABLE:
            return ConnectionState("action", tr(ACCESS_CAUSES[cause]), at)
        return ConnectionState("limited", tr(_LATER), at)
    return ConnectionState("unchecked", tr(msg("noch nicht geprüft")), None)


def _covers(problem: ConnectionProblem, service: str, number: int | None) -> bool:
    """A sign-in of a mailbox (``…:mailbox-N``) serves that mailbox only; another sign-in serves its writers."""
    mailbox = ":mailbox-" in problem.key
    if service == "imap":
        return (problem.service == "imap" or mailbox) and problem.number == number
    if mailbox or problem.service not in {service, SIGN_IN.get(service)}:
        return False
    return problem.number is None or problem.number == number


def worst(states: Iterable[ConnectionState]) -> ConnectionState:
    return max(states, key=lambda state: _SEVERITY[state.level])


def checks_of(key: str) -> tuple[str, ...]:
    """The names of the read-only checks that cover the connection *key* (``service:number``)."""
    service, _, number = key.partition(":")
    if service == "imap":
        return (key, "imap")
    names = []
    if service in _CALENDARS:
        names = [f"calendar:{number}"] + (["calendar"] if number == "1" else [])
    elif service in _TASKS:
        names = [f"tasks:{number}"] + (["todoist"] if number == "1" and service == "todoist" else [])
    return tuple(names)


@dataclass(frozen=True)
class ConnectionStates:
    """The evidence of all connections at one moment; read-only and without a provider call."""

    observed: Mapping[str, Mapping[str, Any]] = field(default_factory=dict)
    failed_mailboxes: frozenset[str] = frozenset()
    problems: tuple[ConnectionProblem, ...] = ()
    access: tuple[AccessProblem, ...] = ()
    checks: Mapping[str, DiagnosticResult] = field(default_factory=dict)
    keys: tuple[str, ...] = ()

    def _problem(self, key: str) -> ConnectionState | None:
        """An open sign-in problem or an actionable access finding of this connection, as the notice names it."""
        service, _, raw = key.partition(":")
        number = int(raw) if raw.isdigit() else None
        for problem in self.problems:
            if _covers(problem, service, number):
                return ConnectionState("action", tr(PROBLEMS[problem.code]), problem.last_seen)
        for item in self.access:
            if item.service == service and item.number == number:
                return ConnectionState("action", tr(ACCESS_CAUSES[item.cause]), item.seen)
        return None

    def account(self, key: str) -> ConnectionState:
        """The state of one connection, as every page shows it."""
        problem = self._problem(key)
        if problem is not None:
            return problem
        observed = from_observed(self.observed.get(key, {}))
        if key in self.failed_mailboxes:
            return ConnectionState("limited", tr(_FOLDER), observed.at)
        names = (key,) if key in self.checks else checks_of(key)
        found = [from_check(self.checks[name]) for name in names if name in self.checks]
        dated = [(state.at, state) for state in (observed, *found) if state.at is not None]
        if dated:
            return max(dated, key=lambda pair: pair[0])[1]  # on a tie the observed contact stays first
        return found[0] if found else observed

    def check(self, name: str) -> ConnectionState:
        """The state behind one read-only check; for all mailboxes the worst of them."""
        covered = [key for key in self.keys if name in checks_of(key)]
        if covered:
            return worst(self.account(key) for key in covered)
        return from_check(self.checks.get(name, DiagnosticResult()))


def badge(state: ConnectionState) -> str:
    """Colour, symbol and text together; the symbol is decoration, the text is what is read aloud."""
    symbol, tone, label = LEVELS[state.level]
    detail = f' <span class="meta">{e(state.detail)}</span>' if state.detail else ""
    return (f'<span class="badge conn-state {tone}" data-level="{state.level}">'
            f'<span class="conn-symbol" aria-hidden="true">{symbol}</span> {e(tr(label))}</span>{detail}')


__all__ = ["LEVELS", "PROBLEMS", "ConnectionState", "ConnectionStates", "Level", "badge", "checks_of",
           "from_check", "from_observed", "worst"]
