"""Readable, versioned state of the central OAuth service (Planung 8.0, sections 3 and 4.2).

Secrets never appear here: refresh tokens, PKCE verifiers and the client secret live in the
encrypted secret store and are referenced by name only. Every time is an absolute UTC instant,
so a restart never prolongs a deadline.
"""
from __future__ import annotations

import re
from datetime import UTC, datetime, timedelta
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

JOB_LIFETIME = timedelta(minutes=10)
RECEIPT_LIFETIME = timedelta(minutes=2)
RESERVED_SUBDOMAINS = frozenset({"auth", "demo", "www", "api", "mail", "admin"})
SCOPES = ("https://www.googleapis.com/auth/calendar.events",
          "https://www.googleapis.com/auth/calendar.calendars.readonly",
          "https://www.googleapis.com/auth/calendar.calendarlist.readonly")
MICROSOFT_TARGET_SCOPES = ("https://graph.microsoft.com/Calendars.ReadWrite",
                           "https://graph.microsoft.com/Tasks.ReadWrite")
NOTION_SCOPES = ("notion",)
# 9.3.8: requested in addition to the calendar scopes when a profile uses Google Tasks; never required, so
# calendar accesses granted without it keep working unchanged.
TASKS_SCOPE = "https://www.googleapis.com/auth/tasks"
Purpose = Literal["calendar", "gmail", "microsoft", "microsoft_targets", "notion"]
MAILBOX_PURPOSES = frozenset({"gmail", "microsoft"})
MAIL_SCOPES: dict[str, tuple[str, ...]] = {
    "calendar": SCOPES, "gmail": ("https://mail.google.com/",),
    "microsoft": ("https://outlook.office.com/IMAP.AccessAsUser.All",),
    "microsoft_targets": MICROSOFT_TARGET_SCOPES, "notion": NOTION_SCOPES}

JobState = Literal["registered", "awaiting_google", "exchanging", "candidate_ready", "awaiting_local_confirmation",
                   "activating", "active", "cancelled", "expired", "failed", "blocked"]
TERMINAL: frozenset[str] = frozenset({"active", "cancelled", "expired", "failed", "blocked"})
# Allowed transitions; anything else is refused, so a job never skips the local confirmation.
TRANSITIONS: dict[str, frozenset[str]] = {
    "registered": frozenset({"awaiting_google", "cancelled", "expired", "blocked"}),
    "awaiting_google": frozenset({"exchanging", "cancelled", "expired", "failed"}),
    "exchanging": frozenset({"candidate_ready", "failed"}),
    "candidate_ready": frozenset({"awaiting_local_confirmation", "cancelled", "expired", "failed"}),
    "awaiting_local_confirmation": frozenset({"activating", "cancelled", "expired"}),
    "activating": frozenset({"active", "failed"}),
}
_ID = r"^[a-z0-9][a-z0-9-]{2,62}$"


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=False, frozen=True)


class Instance(StrictModel):
    """A Mailhelp instance registered by the operator; nothing else may start a sign-in."""

    id: str = Field(pattern=_ID)
    host: str = Field(min_length=4, max_length=253)
    # SHA-256 of the instance's client certificate (mTLS identity), lower-case hex.
    certificate: str = Field(pattern=r"^[a-f0-9]{64}$")
    enabled: bool = True

    @field_validator("host")
    @classmethod
    def plain_host(cls, value: str) -> str:
        host = value.strip().lower()
        if not re.fullmatch(r"[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+", host):
            raise ValueError("Nur ein Hostname ohne Schema, Pfad oder Port")
        if host.split(".", 1)[0] in RESERVED_SUBDOMAINS:
            raise ValueError("Reservierte Subdomain")
        return host

    @property
    def return_url(self) -> str:
        """The only place a browser is sent back to: the instance's own completion page."""
        return f"https://{self.host}/einrichtung/google/abschluss"


class AuthJob(StrictModel):
    """One sign-in, bound to instance, session reference, target and client revision."""

    id: str = Field(pattern=r"^[a-f0-9]{32}$")
    instance: str = Field(pattern=_ID)
    # Opaque reference of the local web session; the local session itself never leaves the instance.
    session: str = Field(pattern=r"^[a-f0-9]{64}$")
    target: str = Field(pattern=r"^(profile:[1-9][0-9]?|draft:[a-f0-9]{32}|mailbox:[1-9][0-9]?)$")
    purpose: Purpose = "calendar"
    operation: Literal["connect", "reauthorize", "replace"]
    activation_protocol: Literal[1, 2] = 1
    client_revision: int = Field(ge=1)
    state: JobState = "registered"
    # SHA-256 of the OAuth state parameter; the value itself is only in the Google redirect.
    state_hash: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")
    receipt_hash: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")
    redeemed_receipt_hash: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")
    receipt_expires: datetime | None = None
    candidate: str | None = Field(default=None, pattern=r"^[a-f0-9]{32}$")
    error: str | None = Field(default=None, pattern=r"^[a-z_]{3,40}$")
    created: datetime
    expires: datetime
    version: int = Field(default=1, ge=1)

    @model_validator(mode="after")
    def consistent(self) -> AuthJob:
        if (self.purpose not in MAILBOX_PURPOSES) == self.target.startswith("mailbox:"):
            raise ValueError("Zweck und Ziel passen nicht zusammen")
        if self.expires - self.created > JOB_LIFETIME:
            raise ValueError("Ein Anmeldeauftrag läuft höchstens 10 Minuten")
        if self.receipt_expires is not None and (self.receipt_expires > self.expires or self.receipt_hash is None):
            raise ValueError("Ein Abschlussbeleg endet spätestens mit seinem Auftrag")
        if self.state in {"candidate_ready", "awaiting_local_confirmation", "activating"} and self.candidate is None:
            raise ValueError("Dieser Zustand braucht einen vorläufigen Zugang")
        return self

    def advance(self, state: JobState, now: datetime, **changes: object) -> AuthJob:
        """The next state; an expired job only ends, a refused step raises."""
        if state not in TRANSITIONS.get(self.state, frozenset()):
            raise ValueError(f"Übergang {self.state} → {state} nicht erlaubt")
        if now >= self.expires and state not in {"expired", "failed", "cancelled"}:
            raise ValueError("Auftrag abgelaufen")
        return AuthJob.model_validate({**self.model_dump(), **changes, "state": state, "version": self.version + 1})


class Connection(StrictModel):
    """A Google access of one instance and profile; candidates and active accesses stay apart."""

    id: str = Field(pattern=r"^[a-f0-9]{32}$")
    instance: str = Field(pattern=_ID)
    # The same binding as the job: a target profile, or a setup draft before config.yaml exists.
    target: str = Field(pattern=r"^(profile:[1-9][0-9]?|draft:[a-f0-9]{32}|mailbox:[1-9][0-9]?)$")
    purpose: Purpose = "calendar"
    status: Literal["candidate", "active", "reconnect_required", "disconnected"]
    generation: int = Field(ge=1)
    scopes: tuple[str, ...]
    # Name of the encrypted refresh token in the secret store.
    secret: str = Field(pattern=r"^refresh:[a-f0-9]{32}$")
    client_revision: int = Field(ge=1)
    created: datetime

    @field_validator("scopes")
    @classmethod
    def normalized_scopes(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        return tuple(sorted(set(value)))

    @model_validator(mode="after")
    def required_scopes(self) -> Connection:
        if (self.purpose not in MAILBOX_PURPOSES) == self.target.startswith("mailbox:"):
            raise ValueError("Zweck und Ziel passen nicht zusammen")
        missing = [scope for scope in MAIL_SCOPES[self.purpose] if scope not in self.scopes]
        if missing:
            raise ValueError("Erforderliche Kalenderberechtigungen fehlen")
        return self


class Activation(StrictModel):
    """Protocol 2: an old access survives until the local runtime acknowledges its replacement."""

    job: str = Field(pattern=r"^[a-f0-9]{32}$")
    request_version: int = Field(ge=1)
    candidate: str = Field(pattern=r"^[a-f0-9]{32}$")
    previous: str = Field(default="", pattern=r"^([a-f0-9]{32})?$")
    generation: int = Field(ge=1)
    status: Literal["prepared", "committed", "active", "aborted"] = "prepared"


class AuthState(StrictModel):
    """The whole readable state; ``revision`` is the compare-and-swap counter of every write."""

    schema_version: Literal[3] = 3
    revision: int = Field(default=0, ge=0)
    client_revision: int = Field(default=1, ge=1)
    instances: dict[str, Instance] = Field(default_factory=dict)
    jobs: dict[str, AuthJob] = Field(default_factory=dict)
    connections: dict[str, Connection] = Field(default_factory=dict)
    activations: dict[str, Activation] = Field(default_factory=dict)

    @model_validator(mode="before")
    @classmethod
    def upgrade_calendar_state(cls, value: object) -> object:
        if isinstance(value, dict) and value.get("schema_version") in {1, 2}:
            return {**value, "schema_version": 3}
        return value

    @model_validator(mode="after")
    def references(self) -> AuthState:
        keyed: list[tuple[str, str]] = [(key, item.id) for key, item in self.instances.items()]
        keyed += [(key, item.id) for key, item in self.jobs.items()]
        keyed += [(key, item.id) for key, item in self.connections.items()]
        if any(key != ident for key, ident in keyed):
            raise ValueError("Schlüssel und Kennung müssen übereinstimmen")
        owners = [item.instance for item in self.jobs.values()] + [item.instance for item in self.connections.values()]
        if any(owner not in self.instances for owner in owners):
            raise ValueError("Unbekannte Instanz")
        for key, activation in self.activations.items():
            if (key != activation.job or key not in self.jobs or activation.candidate not in self.connections
                    or activation.previous and activation.previous not in self.connections):
                raise ValueError("Unbekannter Aktivierungsbezug")
            job = self.jobs[key]
            candidate = self.connections[activation.candidate]
            related = [candidate]
            if activation.previous:
                related.append(self.connections[activation.previous])
            if (job.activation_protocol != 2 or job.candidate != candidate.id
                    or any((item.instance, item.target, item.purpose) != (job.instance, job.target, job.purpose)
                           for item in related) or activation.previous == candidate.id):
                raise ValueError("Fremde Aktivierungsbindung")
        return self


def utc(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("Zeitpunkte brauchen eine Zeitzone")
    return value.astimezone(UTC)


__all__ = ["JOB_LIFETIME", "RECEIPT_LIFETIME", "RESERVED_SUBDOMAINS", "SCOPES", "TASKS_SCOPE", "TERMINAL",
           "TRANSITIONS",
           "AuthJob", "AuthState", "Connection", "Instance", "JobState", "utc"]
