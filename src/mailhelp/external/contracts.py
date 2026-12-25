"""Provider response schemas and shared write contracts."""
from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Literal, Protocol

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, ValidationError, model_validator

from ..domain.proposal import Proposal
from ..domain.verification import FieldDifference, Operation
from ..llm.adapter import PermanentError, RetryableError, UncertainWriteError


class ExternalServiceError(Exception):
    """Base class for errors originating from external services."""


class ExternalUnavailable(ExternalServiceError, RetryableError):
    """External service is temporarily unreachable or returned a retryable status."""


class TargetPending(ExternalUnavailable):
    """9.4: signed in, but the target (calendar, list) is still to be chosen; nothing can be written yet."""


class ExternalRefused(ExternalServiceError, PermanentError):
    """External service permanently rejected the credentials or request."""


class ExternalUncertain(ExternalServiceError, UncertainWriteError):
    """Write outcome is uncertain and must be reconciled before retry."""


class AuthenticationError(ExternalRefused):
    """Anmeldedaten wurden dauerhaft abgelehnt; ein Schreibzugriff ist nicht unklar."""


class OAuthTokenError(AuthenticationError):
    """Client oder Refresh-Token wurden am OAuth-Endpunkt abgelehnt.

    9.9.0: *reason* trennt die abgelehnte Erneuerung (``refused``) von einer fehlenden Berechtigung
    (``scope``); Netz- und Anbieterstörungen sind nie ein ``OAuthTokenError``.
    """

    def __init__(self, message: str, reason: Literal["refused", "scope"] = "refused") -> None:
        super().__init__(message)
        self.reason = reason


class TargetAccessError(ExternalRefused):
    """6.1.4: Ziel (Kalender, Liste, Projekt) nicht erreichbar; *reason* ist ein festes Stichwort.

    Der Grund wird strukturiert übergeben, damit Meldungen nie aus Antworttexten abgeleitet werden.
    """

    def __init__(self, message: str,
                 reason: Literal["not_found", "forbidden", "api_disabled", "read_only"] = "not_found") -> None:
        super().__init__(message)
        self.reason = reason


class SeriesUnresolved(ValueError):
    """10.6.1: the server left a series unexpanded; its dates are unknown and never guessed."""


class CalendarAccessError(TargetAccessError):
    """Ein bezogener Access-Token konnte den Zielkalender nicht erreichen."""


class EntryModifiedError(ExternalRefused):
    """6.6 (E5): Eintrag beim Anbieter weicht von den bestätigten Angaben ab."""

    def __init__(self, message: str, differences: dict[str, FieldDifference] | None = None,
                 link: str | None = None) -> None:
        super().__init__(message)
        self.differences = differences or {}
        self.link = link


class IntegrationModel(BaseModel):
    model_config = ConfigDict(extra="ignore", strict=True)


class TodoistTaskResponse(IntegrationModel):
    id: str | int
    content: str = ""
    description: str = ""
    due: dict[str, Any] | None = None
    url: str | None = None


class TodoistTaskListResponse(IntegrationModel):
    results: list[TodoistTaskResponse]
    next_cursor: str | None


class CalendarEventResponse(IntegrationModel):
    id: str = Field(min_length=1)
    htmlLink: str | None = None


class CalendarListResponse(IntegrationModel):
    items: list[CalendarEventResponse]


# What the duplicate matcher never sees of a calendar entry: its link and (9.11.1) the series fields.
# 9.12.0: visibility and ownership only decide what the day preview shows; the matcher never sees them.
# 9.12.1: nor the participants' addresses, which only the deterministic likeness check compares.
# 10.6.1: nor the iCalendar UID, which only relates an entry to its invitation.
MATCHER_EXCLUDED = frozenset({"htmlLink", "recurringEventId", "originalStartTime", "visibility", "own", "attendees",
                              "uid"})
MAX_ATTENDEES = 100
VISIBILITIES = frozenset({"default", "public", "private", "confidential"})


class CalendarOverlapEvent(IntegrationModel):
    _revision: str = ""
    id: str = Field(min_length=1)
    summary: str = Field(default="", max_length=500)
    description: str = Field(default="", max_length=4000)
    location: str | None = Field(default=None, max_length=1000)
    htmlLink: str | None = None
    start: dict[str, str]
    end: dict[str, str]
    # 7.9: conference links from the provider's own fields (Google hangoutLink/conferenceData,
    # Outlook onlineMeeting); compared like links in the description, never fetched.
    conference_links: list[str] = Field(default_factory=list, max_length=10)
    # 9.11.1: an instance of a series names its series and its original start (Google ``singleEvents``).
    recurringEventId: str | None = Field(default=None, max_length=500)
    originalStartTime: dict[str, str] | None = None
    # 9.12.0: "private"/"confidential" entries of someone else appear in the day preview only as busy;
    # ``own`` is true for an entry the account organizes (Google ``organizer.self``, Outlook ``isOrganizer``).
    visibility: str | None = None
    own: bool | None = None
    # 9.12.1: the case-folded addresses of organizer and attendees (Google, Outlook, CalDAV).
    attendees: list[str] = Field(default_factory=list, max_length=MAX_ATTENDEES)
    # 10.6.1: the iCalendar UID (Google ``iCalUID``), the same in the invitation and in the calendar.
    uid: str | None = Field(default=None, max_length=1000, validation_alias=AliasChoices("uid", "iCalUID"))

    @model_validator(mode="before")
    @classmethod
    def provider_attendees(cls, value: object) -> object:
        """Google's ``attendees[].email`` and ``organizer.email``; anything else is no address."""
        if not isinstance(value, dict):
            return value
        people = list(value.get("attendees") or [])
        organizer = value.get("organizer")
        if isinstance(organizer, dict):
            people.append(organizer)
        found: list[str] = []
        for person in people:
            address = person.get("email") if isinstance(person, dict) else person
            if isinstance(address, str) and "@" in address:
                found.append(address.strip().casefold())
        return {**value, "attendees": list(dict.fromkeys(found))[:MAX_ATTENDEES]}

    @model_validator(mode="before")
    @classmethod
    def provider_visibility(cls, value: object) -> object:
        """Google's ``visibility`` and ``organizer.self``; an unknown value counts as no statement."""
        if not isinstance(value, dict):
            return value
        seen = value.get("visibility")
        organizer = value.get("organizer")
        own = value.get("own", organizer.get("self") if isinstance(organizer, dict) else None)
        return {**value, "visibility": seen if seen in VISIBILITIES else None,
                "own": own if isinstance(own, bool) else None}

    @model_validator(mode="before")
    @classmethod
    def native_conference_links(cls, value: object) -> object:
        """Collect Google's native conference fields into the provider-neutral list."""
        if not isinstance(value, dict) or "conference_links" in value:
            return value
        links: list[str] = []
        if isinstance(value.get("hangoutLink"), str):
            links.append(value["hangoutLink"])
        data = value.get("conferenceData")
        points = data.get("entryPoints") if isinstance(data, dict) else None
        for point in points if isinstance(points, list) else []:
            if isinstance(point, dict) and point.get("entryPointType") == "video" and isinstance(point.get("uri"), str):
                links.append(point["uri"])
        return {**value, "conference_links": list(dict.fromkeys(links))[:10]}


@dataclass(frozen=True)
class WindowRead:
    """10.6.1: what a calendar really delivered for a window, and why the answer is not complete."""

    events: tuple[CalendarOverlapEvent, ...] = ()
    error: Exception | None = None
    # The account may only see busy times here (Google ``freeBusyReader``).
    busy_only: bool = False


@dataclass(frozen=True)
class PreparedWrite:
    operation: Callable[[], dict[str, Any]]
    requires_write: bool = True
    # 5.2: the facts the entry has after this operation; a written entry is compared with them.
    expected: dict[str, Any] | None = None
    kind: Operation = "create"


class ExternalWriter(Protocol):
    def reconcile(self, key: str) -> dict[str, Any] | None: ...
    def create(self, proposal: Proposal, key: str) -> dict[str, Any]: ...
    def remove(self, proposal: Proposal, key: str) -> dict[str, Any]: ...
    def reconcile_remove(self, proposal: Proposal, key: str) -> dict[str, Any] | None: ...


class AccessTokenProvider(Protocol):
    def access_token(self) -> str: ...
    def invalidate(self) -> None: ...


# 9.9.1: what the read-only target check proved about the right to write.
Rights = Literal["writable", "unchecked"]


def read_only(label: str, logger: Any, service: str) -> TargetAccessError:
    """The target exists, but this account may only read it; another target must be chosen."""
    logger.event("WARNING", service, "target_read_only")
    return TargetAccessError(f"{label}: Das gewählte Ziel ist schreibgeschützt", "read_only")


class TargetWriter(ABC):
    """Common interface of every confirmed write target (calendar or task list).

    *service* names the provider, *role* the slot it fills ("calendar" or
    "tasks") and *target* the configured calendar, project or list against
    which each proposal version was confirmed.
    """

    service: str
    target_profile: int = 1
    role: str
    target: str
    label: str
    # 8.0: set for a hosted Google calendar ("google-<connection>"); empty means the provider name.
    binding: str = ""

    @property
    def supports_remove(self) -> bool:
        """7.2: whether "Wieder entfernen" is offered; pages and commands ask this, never a provider name."""
        return True

    @abstractmethod
    def check_access(self) -> None: ...

    def check_target(self) -> Rights:
        """9.9.1: read-only check of the stored target by its id and, where the provider names it, the right
        to write. ``writable`` when proven, ``unchecked`` when the provider does not tell; a target the account
        may only read raises ``TargetAccessError(reason="read_only")``. Never creates or changes an entry."""
        self.check_access()
        return "unchecked"

    @abstractmethod
    def reconcile(self, key: str) -> dict[str, Any] | None: ...

    @abstractmethod
    def prepare(self, proposal: Proposal, key: str) -> PreparedWrite: ...

    @abstractmethod
    def close(self) -> None: ...

    def create(self, proposal: Proposal, key: str) -> dict[str, Any]:
        return self.prepare(proposal, key).operation()

    def prepare_remove(self, proposal: Proposal, key: str) -> PreparedWrite:
        raise NotImplementedError(f"{self.label}: Entfernen wird nicht unterstützt")

    def remove(self, proposal: Proposal, key: str) -> dict[str, Any]:
        return self.prepare_remove(proposal, key).operation()

    def reconcile_remove(self, proposal: Proposal, key: str) -> dict[str, Any] | None:
        return None

    def fetch_events_in_window(self, start: Any, end: Any, *, strict: bool = False) -> list[CalendarOverlapEvent]:
        """Existing calendar entries for the duplicate pre-check; task lists have none."""
        return []

    def fetch_active_tasks(self, *, strict: bool = False) -> list[TodoistTaskResponse]:
        """Open tasks for the duplicate pre-check; calendars have none."""
        return []


def proposal_is_writable(proposal: Proposal) -> bool:
    """Return whether the proposal may be confirmed and externally created."""
    return proposal.is_creatable


def validation_path(exc: Exception) -> str:
    if isinstance(exc, ValidationError):
        return ", ".join(".".join(str(value) for value in item["loc"]) or "<root>"
                         for item in exc.errors(include_input=False))
    return "<json>"
