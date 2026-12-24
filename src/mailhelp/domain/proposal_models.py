"""Fachmodelle für den Kontext Vorschläge und Revisionen."""
from __future__ import annotations

from datetime import UTC, date, datetime, time
from enum import StrEnum
from typing import Literal

from pydantic import Field, model_validator

from ._base import CalendarDate, StrictModel
from .proposal_sources import ProposalReference

# An old confirmation without a durable channel receipt cannot invent a live web session.
UNVERIFIED_LEGACY_ACTOR = "web:unverified-legacy"
# 4.7: the three link forms of domain.deep_links, fully percent-encoded (no spaces or quotes).
MAIL_LINK_PATTERN = (r"^(?:message://%3C[!#-&(-;=?-~]+%3E"
                     r"|https://mail\.google\.com/mail/u/0/#search/rfc822msgid%3A[!#-&(-;=?-~]+"
                     r"|https://outlook\.office\.com/mail/search\?q=[!#-&(-;=?-~]+)$")


class ProposalKind(StrEnum):
    TASK = "task"
    EVENT = "event"


class ProposalResponsibility(StrEnum):
    USER = "user"
    OTHER = "other"
    UNCLEAR = "unclear"


class ProposalCertainty(StrEnum):
    CERTAIN = "certain"
    UNCERTAIN = "uncertain"
    CONTRADICTORY = "contradictory"


class ProposalClassification(StrEnum):
    NEW = "new"
    NON_BINDING = "non_binding"
    ALREADY_COMPLETED = "already_completed"
    CHANGE = "change"
    CANCELLATION = "cancellation"
    RECURRING = "recurring"
    UNSUPPORTED = "unsupported"


class ProposalStatus(StrEnum):
    NEEDS_CLARIFICATION = "needs_clarification"
    PENDING_CONFIRMATION = "pending_confirmation"
    ALREADY_EXISTS = "already_exists"
    CONFIRMED = "confirmed"
    WRITING = "writing"
    CREATED = "created"
    SIMULATED = "simulated"
    REJECTED = "rejected"
    FAILED = "failed"
    UNCERTAIN = "uncertain"
    MERGED = "merged"
    # 5.2: written with a known external id, not yet proven by a fresh read at the target.
    VERIFYING = "verifying"
    # 6.6: successfully created externally and subsequently removed by user confirmation.
    REMOVED = "removed"


class DuplicateSource(StrEnum):
    ACTION_LEDGER = "action_ledger"
    GOOGLE_CALENDAR = "google_calendar"
    TODOIST = "todoist"


class DuplicateMatchInfo(StrictModel):
    source: DuplicateSource
    external_id: str | None = Field(default=None, max_length=500)
    external_link: str | None = Field(default=None, max_length=2000)
    matched_title: str = Field(min_length=1, max_length=500)
    matched_time: datetime | date | None = None
    similarity_score: float | None = Field(default=None, ge=0.0, le=1.0)
    details: str = Field(default="", max_length=1000)
    checked_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class CalendarCandidate(StrictModel):
    """An existing calendar entry a change or cancellation may refer to (4.6, 17.3).

    Only entries found by the calendar search are stored; the user picks one of them.
    """

    event_id: str = Field(min_length=1, max_length=500)
    title: str = Field(default="", max_length=500)
    start: date | datetime
    end: date | datetime


class InvitationIdentity(StrictModel):
    """9.11.1: the iCalendar identity of an invitation: its UID, its revision and the series instance it changes.

    A higher SEQUENCE is a newer revision of the same invitation; RECURRENCE-ID names the original start of the
    one instance of a series the invitation changes (RFC 5545).
    """

    uid: str = Field(min_length=1, max_length=500)
    sequence: int = Field(default=0, ge=0)
    recurrence_id: date | datetime | None = None


# 9.12.2: Google Calendar accepts reminders up to four weeks before the start; the others have no lower limit.
MAX_REMINDER_MINUTES = 40320


class ReminderChoice(StrictModel):
    """9.12.2: the reminder the user chose for this proposal; ``minutes`` None means no reminder at all."""

    minutes: int | None = Field(default=None, ge=0, le=MAX_REMINDER_MINUTES)


MAX_SUBTASKS = 20


class Subtask(StrictModel):
    """9.12.3: one step of a task with a key that stays the same across versions and the mail text it comes from."""

    key: str = Field(pattern=r"^s[0-9]{1,3}$")
    title: str = Field(min_length=1, max_length=500)
    source: str = Field(default="", max_length=500)


class SubtaskResult(StrictModel):
    """9.12.3: what happened to one step of a created task.

    ``writing`` is recorded before the request, ``created`` with the entry's id after it; ``uncertain`` may have
    reached the service and is only looked up again; ``blocked`` was not written because the confirmation no longer
    held; ``failed`` was refused; ``in_text`` went into the task's text for a service without steps.
    """

    state: Literal["writing", "created", "uncertain", "blocked", "failed", "in_text"]
    external_id: str | None = Field(default=None, max_length=500)


class PreviousInterval(StrictModel):
    """9.11.1: start and end of the calendar entry before a change, with the time zone the entry uses.

    9.11.2: also the entry's title and whether it is one instance of a series, so a cancellation can say
    exactly what it affects before it is confirmed.
    """

    start: date | datetime
    end: date | datetime
    timezone: str = Field(default="", max_length=100)
    title: str = Field(default="", max_length=500)
    series_instance: bool = False


class CalendarSupplement(StrictModel):
    """7.9: a confirmed field change of an existing calendar entry, bound to its target.

    It is the execution order, not a display text: the write applies exactly this change to
    the entry it names and re-checks the entry's current state immediately before.
    """

    field: Literal["video_link"] = "video_link"
    operation: Literal["add", "replace"]
    previous: str | None = Field(default=None, max_length=2000)
    proposed: str = Field(min_length=1, max_length=2000)
    target_event_id: str = Field(min_length=1, max_length=500)
    target_profile: int = Field(default=1, ge=1, le=99)
    target_provider: str = Field(default="", max_length=30)
    source_mail_id: str = Field(min_length=1, max_length=64)

    @model_validator(mode="after")
    def previous_matches_operation(self) -> CalendarSupplement:
        if (self.operation == "replace") != (self.previous is not None):
            raise ValueError("Nur eine Ersetzung nennt den bisherigen Wert")
        return self


class KnownTemporalFacts(StrictModel):
    """Valid temporal facts retained while an event interval is incomplete."""

    date: CalendarDate | None = None
    start: datetime | None = None
    # A clock explicitly present in the mail can be retained before an
    # ambiguous/yearless calendar date has been resolved.
    start_time: time | None = None
    end_date: CalendarDate | None = None

    @model_validator(mode="after")
    def validate_facts(self) -> KnownTemporalFacts:
        if self.start is not None and (self.start.tzinfo is None or self.start.utcoffset() is None):
            raise ValueError("Eine bekannte Beginnzeit benötigt einen eindeutigen UTC-Offset")
        if self.date is None and self.start is None and self.start_time is None:
            raise ValueError("Mindestens ein bekannter Zeitfakt ist erforderlich")
        if self.date is not None and self.start is not None and self.start.date() != self.date:
            raise ValueError("Bekanntes Datum und bekannte Beginnzeit müssen zusammenpassen")
        if self.start is not None and self.start_time is not None:
            raise ValueError("Beginnzeit darf nicht zugleich vollständig und datumslos gespeichert sein")
        start_day = self.date or (self.start.date() if self.start is not None else None)
        if self.end_date is not None and start_day is not None and self.end_date < start_day:
            raise ValueError("Das bekannte Enddatum darf nicht vor dem Beginn liegen")
        return self


class ConflictVariant(StrictModel):
    """One competing value of a field conflict (5.9.2); typed, so choosing it can apply it."""

    id: Literal["a", "b", "c"]
    start: date | datetime | None = None
    end: date | datetime | None = None
    due: date | datetime | None = None
    text: str | None = Field(default=None, max_length=2000)
    # The value the proposal had, a value the user had set, or the value of an additional source.
    origin: Literal["current", "manual", "source"]
    source: ProposalReference | None = None
    # The end follows from the previous duration because the source named no end.
    derived_end: bool = False


class FieldConflict(StrictModel):
    """Contradicting values of merged sources; its question is the identity in open_questions."""

    id: str = Field(pattern=r"^[a-z_]{1,20}-[0-9]{1,6}$")
    field: Literal["interval", "due", "location", "video_link"]
    variants: list[ConflictVariant] = Field(min_length=2, max_length=3)
    question: str = Field(min_length=1, max_length=4000)


class ValueCorrection(StrictModel):
    """10.3.2: a value an explicit, later correction of the same agreement replaced, with both sources."""

    field: Literal["interval", "due", "location", "video_link"]
    before: ConflictVariant
    after: ConflictVariant


class ActionLedgerEntry(StrictModel):
    """Human-readable record of an action successfully created externally."""

    action_key: str = Field(pattern=r"^[a-f0-9]{64}$")
    action_key_version: Literal[1, 2] = 1
    mail_id: str = Field(pattern=r"^[a-f0-9]{24}$")
    proposal_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,64}$")
    proposal_version: int = Field(ge=1)
    kind: ProposalKind
    title: str = Field(min_length=1, max_length=500)
    target: str = Field(min_length=1, max_length=500)
    external_id: str | None = Field(default=None, max_length=500)
    external_link: str | None = Field(default=None, max_length=2000)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class ActionLedger(StrictModel):
    """Durable, validated bookkeeping for completed calendar/task writes."""

    schema_version: Literal[1] = 1
    entries: list[ActionLedgerEntry] = Field(default_factory=list)

    @model_validator(mode="after")
    def unique_proposal_versions(self) -> ActionLedger:
        keys = [(item.mail_id, item.proposal_id, item.proposal_version) for item in self.entries]
        if len(keys) != len(set(keys)):
            raise ValueError("Angelegte Aktionen dürfen nicht doppelt verbucht werden")
        return self


