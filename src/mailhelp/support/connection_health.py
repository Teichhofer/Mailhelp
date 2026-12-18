"""7.9.2: durable sign-in status of every used connection (Planung 7.9, section 4.5).

The status is derived from the content-free event stream the services already write, so a
page never reads logs and never calls a provider. Only explicit sign-in outcomes count:

* a refused token renewal (``token_refresh_denied``) of Google, Microsoft or Notion,
* a refused request (``authentication_failed``, HTTP 401) or missing permission
  (``target_access_failed``, HTTP 403) of a calendar or task service,
* a refused IMAP or IServ sign-in, also from the read-only access check.

9.9.0: a sign-in without a needed right (``token_scope_missing``) is its own problem, and an
outage of the sign-in (``token_refresh_failed``) is none. When the provider names the end of a
time-limited grant, the date is kept in a second file (``connection-expiry``) for an early
notice; without such a date nothing is shown and nothing is guessed.

9.9.5: the change of a connection from a problem to a confirmed contact is kept as a recovery in a
third file (``connection-recoveries``). The main loop reads it and rechecks the mails that failed
because of this connection (``processing.recovery``); a repeated success records nothing new.

Timeouts, network errors and rate limits are other kinds of failure and leave the status
alone. A later successful contact of the same connection clears exactly its warning; saving
new credentials does not. The file holds codes, numbers and times, never provider texts,
tokens or passwords.
"""
from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Iterable
from datetime import UTC, datetime, timedelta
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

STATE = "connection-health"
EXPIRY_STATE = "connection-expiry"
RECOVERY_STATE = "connection-recoveries"
RECOVERY_LIMIT = 50
# 9.9.0: a known end of a grant is announced this long before; Google's shortest test grants last 7 days.
EXPIRY_WARNING = timedelta(days=3)
OAUTH = {"google_oauth": "Google-Anmeldung", "microsoft_oauth": "Microsoft-Anmeldung",
         "notion_oauth": "Notion-Anmeldung"}
WRITERS = {"todoist": "Todoist", "google_calendar": "Google Kalender", "google_tasks": "Google Tasks",
           "caldav_calendar": "CalDAV-Kalender", "caldav_tasks": "CalDAV-Aufgaben",
           "apple_reminders": "Apple Erinnerungen", "outlook_calendar": "Outlook-Kalender",
           "microsoft_todo": "Microsoft To Do", "notion": "Notion"}
_SUCCESS = {"token_credentials_accepted", "access_confirmed", "create_completed", "duplicate_updated",
            "messages_discovered", "letters_listed", "request_completed", "message_fetched"}
_IMAP_REFUSED = "IMAP-Anmeldung vom Server abgelehnt"
_NO_SIGN_IN = frozenset({"accessNotConfigured", "SERVICE_DISABLED", "serviceDisabled", "apiDisabled"})
_ISERV_REFUSED = ("IServSignInError", "IServ-Anmeldung fehlgeschlagen", "Unbekanntes IServ-Anmeldeformular")

Code = Literal["refresh_denied", "login_rejected", "permission_denied"]


class ConnectionProblem(BaseModel):
    """The current sign-in problem of one connection; removed once a contact succeeds again."""

    model_config = ConfigDict(extra="forbid")
    key: str = Field(pattern=r"^[a-z_]{2,40}(:[A-Za-z0-9_-]{1,64})?$")
    service: str = Field(pattern=r"^[a-z_]{2,40}$")
    number: int | None = Field(default=None, ge=1, le=99)
    code: Code
    first_seen: datetime
    last_seen: datetime
    last_success: datetime | None = None
    # Strictly increasing per file: a result observed earlier never overrides a later one.
    sequence: int = Field(ge=1)


class ConnectionHealth(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: Literal[2] = 2
    sequence: int = Field(default=0, ge=0)
    problems: dict[str, ConnectionProblem] = Field(default_factory=dict)
    # Last successful contact of every connection, also without a problem (for late results).
    successes: dict[str, datetime] = Field(default_factory=dict)
    bindings: dict[str, str] = Field(default_factory=dict)

    @model_validator(mode="before")
    @classmethod
    def upgrade(cls, value: Any) -> Any:
        return {**value, "schema_version": 2} if isinstance(value, dict) and value.get("schema_version") == 1 else value


def _int(value: Any) -> int | None:
    return value if isinstance(value, int) and not isinstance(value, bool) and 1 <= value <= 99 else None


def classify(event: str, context: dict[str, Any]) -> tuple[str, str, int | None, Code | None] | None:
    """(key, service, number, code) of a sign-in outcome; code None is a success; None is unrelated."""
    service = str(context.get("service", ""))
    error = str(context.get("error", ""))
    profile = _int(context.get("profile"))
    bound = bool(context.get("binding_generation")) and profile is not None
    service_key = f"{service}:profile-{profile}" if bound else service
    mailbox = _int(context.get("mailbox"))
    if context.get("binding_generation") and mailbox is not None and service in OAUTH:
        service_key, profile, bound = f"{service}:mailbox-{mailbox}", mailbox, True
    if service in OAUTH:
        if event == "token_refresh_denied":
            return service_key, service, profile if bound else None, "refresh_denied"
        if event == "token_scope_missing":
            return service_key, service, profile if bound else None, "permission_denied"
        return ((service_key, service, profile if bound else None, None)
                if event == "token_credentials_accepted" else None)
    if service in WRITERS:
        number = _int(context.get("profile"))
        failed: dict[str, Code] = {"authentication_failed": "login_rejected",
                                   "target_access_failed": "permission_denied"}
        # 9.9.1: a missing target (404) or a disabled interface is no sign-in problem; the access check
        # names it with the dialog that repairs it ("Ziel auswählen").
        if event == "target_access_failed" and (context.get("status") == 404 or context.get("reason") in _NO_SIGN_IN):
            return None
        if event in failed:
            return service_key, service, number, failed[event]
        if event == "access_check_failed" and error.startswith("AuthenticationError"):
            return service_key, service, number, "login_rejected"
        return (service_key, service, number, None) if event in _SUCCESS else None
    if service == "imap":
        account = str(context.get("account_id") or "")
        if not account:
            return None
        key = f"imap:{account}"
        if event in {"poll_failed", "optional_folder_failed"} and error.startswith(_IMAP_REFUSED):
            return key, "imap", _int(context.get("mailbox")), "login_rejected"
        return (key, "imap", _int(context.get("mailbox")), None) if event in _SUCCESS else None
    if service == "iserv":
        number = _int(context.get("account"))
        if number is None:
            return None
        key = f"iserv:{number}"
        if event in {"poll_failed", "access_check_failed"} and any(part in error for part in _ISERV_REFUSED):
            return key, "iserv", number, "login_rejected"
        return (key, "iserv", number, None) if event in _SUCCESS else None
    return None


class ConnectionExpiry(BaseModel):
    """9.9.0: the end of a time-limited grant, exactly as the provider named it."""

    model_config = ConfigDict(extra="forbid")
    key: str = Field(pattern=r"^[a-z_]{2,40}(:[A-Za-z0-9_-]{1,64})?$")
    service: str = Field(pattern=r"^[a-z_]{2,40}$")
    number: int | None = Field(default=None, ge=1, le=99)
    expires: datetime


class ConnectionExpiries(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: Literal[1] = 1
    items: dict[str, ConnectionExpiry] = Field(default_factory=dict)


def _expires(value: Any) -> datetime | None:
    """An ISO time with zone from our own token providers; anything else counts as unknown."""
    try:
        parsed = datetime.fromisoformat(value) if isinstance(value, str) else None
    except ValueError:
        return None
    return parsed if parsed is not None and parsed.tzinfo is not None else None


def _load_expiries(store: Any) -> ConnectionExpiries:
    try:
        return ConnectionExpiries.model_validate(store.load(EXPIRY_STATE, {}))
    except (ValueError, ValidationError, OSError):
        return ConnectionExpiries()  # damaged: the next known date replaces it


class Recovery(BaseModel):
    """9.9.5: a connection whose problem a confirmed contact ended; the mails it affected wait for a recheck."""

    model_config = ConfigDict(extra="forbid")
    key: str = Field(pattern=r"^[a-z_]{2,40}(:[A-Za-z0-9_-]{1,64})?$")
    service: str = Field(pattern=r"^[a-z_]{2,40}$")
    number: int | None = Field(default=None, ge=1, le=99)
    code: Code
    at: datetime
    sequence: int = Field(ge=1)


class Recoveries(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: Literal[1] = 1
    pending: list[Recovery] = Field(default_factory=list, max_length=RECOVERY_LIMIT)


def load_recoveries(store: Any) -> Recoveries:
    try:
        return Recoveries.model_validate(store.load(RECOVERY_STATE, {}))
    except (ValueError, ValidationError, OSError):
        return Recoveries()  # damaged: the next recovery starts a new list


class ConnectionHealthRecorder:
    """Applies sign-in outcomes in order and keeps them in the readable state file."""

    def __init__(self, store: Any, clock: Callable[[], datetime] = lambda: datetime.now(UTC),
                 warn: Callable[[str], None] = lambda _event: None) -> None:
        self.store, self.clock, self.warn = store, clock, warn
        # Only this process writes the file; frequent success events must not read it each time.
        self._cache: ConnectionHealth | None = None

    def load(self) -> ConnectionHealth:
        """The stored status; a missing file (upgrade) or a damaged one starts empty."""
        if self._cache is None:
            try:
                self._cache = ConnectionHealth.model_validate(self.store.load(STATE, {}))
            except (ValueError, ValidationError, OSError):
                self.warn("connection_health_damaged")
                self._cache = ConnectionHealth()
        return self._cache

    def _save(self, health: ConnectionHealth) -> None:
        self.store.save(STATE, health.model_dump(mode="json"))
        self._cache = health

    def observe(self, event: str, context: dict[str, Any]) -> None:
        proof = event in {"binding_activated", "binding_selected"}
        service = context.get("service", "")
        proof_event = "token_credentials_accepted" if service in OAUTH else "access_confirmed"
        outcome = classify(proof_event if proof else event, context)
        if outcome is None:
            return
        key, service, number, code = outcome
        now = self.clock()
        with self.store.locked():
            health = self.load()
            generation = context.get("binding_generation", "")
            if proof:
                if not isinstance(generation, str) or not generation:
                    return
                health = health.model_copy(update={"bindings": {**health.bindings, key: generation}})
            elif health.bindings.get(key) and health.bindings[key] != generation:
                return  # A retired client must not clear or recreate the new generation's warning.
            changed = self._apply(health, key, service, number, code, now) if event != "binding_selected" else None
            if changed is not None:
                ended = health.problems.get(key)
                if ended is not None and key not in changed.problems:
                    self._recovered(ended, now, changed.sequence)
                self._save(changed)
            elif proof:
                self._save(health)
            if service in OAUTH and event != "binding_selected":
                self._expiry(key, service, number, None if proof or code is not None
                             else _expires(context.get("refresh_expires_at")))

    def _recovered(self, problem: ConnectionProblem, now: datetime, sequence: int) -> None:
        """9.9.5: keep the end of a problem until the main loop has rechecked the affected mails."""
        stored = load_recoveries(self.store)
        item = Recovery(key=problem.key, service=problem.service, number=problem.number, code=problem.code,
                        at=now, sequence=sequence)
        pending = [*stored.pending, item][-RECOVERY_LIMIT:]
        self.store.save(RECOVERY_STATE, Recoveries(pending=pending).model_dump(mode="json"))

    def _expiry(self, key: str, service: str, number: int | None, expires: datetime | None) -> None:
        """Keep the named end of a grant; a refusal, a new grant or a success without date forget it."""
        stored = _load_expiries(self.store)
        items = {name: item for name, item in stored.items.items() if name != key}
        if expires is not None:
            items[key] = ConnectionExpiry(key=key, service=service, number=number, expires=expires)
        if items != stored.items:
            self.store.save(EXPIRY_STATE, ConnectionExpiries(items=items).model_dump(mode="json"))

    @staticmethod
    def _apply(health: ConnectionHealth, key: str, service: str, number: int | None, code: Code | None,
               now: datetime) -> ConnectionHealth | None:
        current = health.problems.get(key)
        sequence = health.sequence + 1
        if code is None:
            if current is None:
                # Only the time of the success is kept; a quiet repetition writes nothing.
                previous = health.successes.get(key)
                if previous is not None and previous >= now:
                    return None
                return health.model_copy(update={"successes": {**health.successes, key: now}})
            if current.last_seen > now:
                return None  # a success observed before the newer failure never clears it
            problems = {name: item for name, item in health.problems.items() if name != key}
            return health.model_copy(update={"sequence": sequence, "problems": problems,
                                             "successes": {**health.successes, key: now}})
        success = health.successes.get(key)
        if success is not None and success > now:
            return None  # a failure observed before the newer success never brings the warning back
        if current is not None and current.code == code and current.last_seen >= now:
            return None
        problem = ConnectionProblem(
            key=key, service=service, number=number if number is not None else current.number if current else None,
            code=code, first_seen=current.first_seen if current is not None else now, last_seen=now,
            last_success=success, sequence=sequence)
        return health.model_copy(update={"sequence": sequence, "problems": {**health.problems, key: problem}})

    def retain(self, services: Iterable[str], accounts: Iterable[str] = ()) -> None:
        """Drop problems of connections that are no longer configured (deactivated or removed)."""
        wanted, keys = set(services), set(accounts)
        with self.store.locked():
            health = self.load()
            kept = {key: item for key, item in health.problems.items()
                    if item.service in wanted or key in keys}
            if kept != health.problems:
                self._save(health.model_copy(update={"problems": kept}))
            expiries = _load_expiries(self.store)
            known = {key: item for key, item in expiries.items.items() if item.service in wanted}
            if known != expiries.items:
                self.store.save(EXPIRY_STATE, ConnectionExpiries(items=known).model_dump(mode="json"))


SIGN_IN = {"google_calendar": "google_oauth", "google_tasks": "google_oauth", "outlook_calendar": "microsoft_oauth",
            "microsoft_todo": "microsoft_oauth", "notion": "notion_oauth"}


def used_connections(writers: Iterable[str], imap_accounts: Iterable[str],
                     iserv_accounts: Iterable[int]) -> tuple[set[str], set[str]]:
    """(services, keys) of the configured connections, including the sign-in their writers use."""
    services = set(writers)
    services |= {SIGN_IN[name] for name in services if name in SIGN_IN}
    keys = {f"imap:{account}" for account in imap_accounts} | {f"iserv:{number}" for number in iserv_accounts}
    return services, keys


def current(store: Any) -> tuple[ConnectionProblem, ...]:
    """The problems to show, oldest first; a damaged file shows nothing rather than failing the page."""
    try:
        health = ConnectionHealth.model_validate(store.load(STATE, {}))
    except (ValueError, ValidationError, OSError):
        return ()
    return tuple(sorted(health.problems.values(), key=lambda item: (item.first_seen, item.key)))


def expiring(store: Any, now: datetime, warning: timedelta = EXPIRY_WARNING) -> tuple[ConnectionExpiry, ...]:
    """9.9.0: grants whose named end lies within *warning*; past ends are told by the refusal itself."""
    try:
        problems = set(ConnectionHealth.model_validate(store.load(STATE, {})).problems)
    except (ValueError, ValidationError, OSError):
        problems = set()
    return tuple(sorted((item for item in _load_expiries(store).items.values()
                         if now < item.expires <= now + warning and item.key not in problems),
                        key=lambda item: (item.expires, item.key)))


def digest(problems: Iterable[ConnectionProblem]) -> str:
    """Changes when a warning appears, changes its kind or disappears (not on every repetition)."""
    parts = sorted((item.key, item.code) for item in problems)
    return hashlib.sha256(json.dumps(parts).encode("utf-8")).hexdigest()[:16]


__all__ = ["EXPIRY_STATE", "EXPIRY_WARNING", "OAUTH", "RECOVERY_STATE", "SIGN_IN", "STATE", "WRITERS",
           "ConnectionExpiries", "ConnectionExpiry", "ConnectionHealth", "ConnectionHealthRecorder",
           "ConnectionProblem", "Recoveries", "Recovery", "classify", "current", "digest", "expiring",
           "load_recoveries", "used_connections"]
