"""Fachmodelle für den Kontext LLM-Extraktion."""
from __future__ import annotations

import re
from datetime import date, datetime
from typing import Any, Literal

from pydantic import AnyHttpUrl, Field, field_validator, model_validator

from ._base import StrictModel
from .temporal import TimeRequirement


class Summary(StrictModel):
    sentences: list[str] = Field(min_length=1, max_length=2)
    deadlines: list[str] = Field(default_factory=list)


# The summary as the model must answer it (4.5.8). The stored ``Summary`` keeps its
# default so that older states stay readable. For the model ``deadlines`` is required
# and comes first: an omitted list is a schema error instead of silently meaning "no
# deadline", and the dates are listed before the sentences are shortened. No docstring:
# it would become the schema description sent to the model.
class SummaryAnswer(StrictModel):
    deadlines: list[str]
    sentences: list[str] = Field(min_length=1, max_length=2)

    def summary(self) -> Summary:
        return Summary(sentences=self.sentences, deadlines=self.deadlines)


class TelegramAnswerInterpretation(StrictModel):
    """Bounded result of comparing a Telegram reply with its open question."""

    usable: bool
    normalized_answer: str | None = Field(default=None, min_length=1, max_length=4000)
    reason: str = Field(min_length=1, max_length=1000)

    @model_validator(mode="after")
    def answer_matches_decision(self) -> TelegramAnswerInterpretation:
        if self.usable != (self.normalized_answer is not None):
            raise ValueError("Nur eine verwendbare Antwort darf einen normalisierten Wert enthalten")
        return self


class TelegramClarification(StrictModel):
    """Safe, concrete follow-up rendered for an insufficient Telegram reply."""

    message: str = Field(min_length=1, max_length=4000)


class CalendarDuplicateDecision(StrictModel):
    """Bounded LLM verdict for one time-overlapping calendar entry."""

    same_event: bool
    missing_fields: list[Literal["description", "location", "video_link"]] = Field(
        default_factory=list, max_length=3
    )
    reason: str = Field(min_length=1, max_length=1000)

    @model_validator(mode="after")
    def fields_require_same_event(self) -> CalendarDuplicateDecision:
        if not self.same_event and self.missing_fields:
            raise ValueError("Fehlende Felder sind nur beim gleichen Termin zulässig")
        if len(self.missing_fields) != len(set(self.missing_fields)):
            raise ValueError("Fehlende Felder dürfen nicht doppelt vorkommen")
        return self


class LearnedCategory(StrictModel):
    """One deliberately non-authoritative category proposed by an LLM."""

    name: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1, max_length=1000)
    examples: list[str] = Field(default_factory=list, max_length=20)


class MailClassification(StrictModel):
    categories: list[LearnedCategory] = Field(min_length=1, max_length=20)


class AbstractCategories(StrictModel):
    categories: list[LearnedCategory] = Field(default_factory=list, max_length=50)


class ActionRoute(StrictModel):
    """Bounded action classification before detailed extraction.

    For ``unclear`` the counters are the number of possible task/event
    candidates seen by the router.  One of them may be zero.  A counted
    candidate is still extracted so that its uncertainty can be reviewed in a
    concrete proposal instead of being hidden behind a generic message.  An
    ``unclear`` route without any candidate has nothing to review and is
    treated as ``none``; otherwise it only produced an unanswerable hint.
    """

    action_state: Literal["none", "task", "event", "task_and_event", "unclear"]
    task_count: int = Field(ge=0, le=20)
    event_count: int = Field(ge=0, le=20)
    reason: str = Field(min_length=1, max_length=1000)
    # 4.8: the sender expects a written answer by mail; independent of tasks and events.
    reply_needed: bool = False
    reply_reason: str | None = Field(default=None, min_length=1, max_length=500)

    @model_validator(mode="before")
    @classmethod
    def unclear_without_candidate_is_none(cls, value: Any) -> Any:
        if (isinstance(value, dict) and value.get("action_state") == "unclear"
                and value.get("task_count") == 0 and value.get("event_count") == 0):
            return {**value, "action_state": "none"}
        return value

    @model_validator(mode="after")
    def consistent_counts(self) -> ActionRoute:
        expected = {
            "none": self.task_count == 0 and self.event_count == 0,
            "task": self.task_count > 0 and self.event_count == 0,
            "event": self.task_count == 0 and self.event_count > 0,
            "task_and_event": self.task_count > 0 and self.event_count > 0,
            "unclear": True,
        }
        if not expected[self.action_state]:
            raise ValueError("Aktionszustand und Zähler widersprechen sich")
        return self


# The schema the model answers with (4.8, 19.3): it requires reply_needed and reply_reason,
# so strict structured output cannot omit them. Stored routes keep the defaults above.
class ActionRouteAnswer(ActionRoute):
    reply_needed: bool
    reply_reason: str | None = Field(min_length=1, max_length=500)


class ExtractedTask(StrictModel):
    """Unnormalised task facts copied from an untrusted message."""

    title: str = Field(min_length=1, max_length=500)
    description: str = Field(max_length=4000)
    evidence: str = Field(min_length=1, max_length=2000)
    responsibility: Literal["user", "other", "unclear"]
    certainty: Literal["certain", "uncertain", "contradictory"]
    classification: Literal["new", "non_binding", "already_completed", "change", "cancellation",
                            "recurring", "unsupported"]
    due_text: str | None = Field(default=None, min_length=1, max_length=500)


class TaskExtraction(StrictModel):
    schema_version: Literal[1] = 1
    tasks: list[ExtractedTask] = Field(max_length=20)


class ExtractedEvent(StrictModel):
    """Unnormalised event facts; missing facts remain explicitly absent."""

    title: str = Field(min_length=1, max_length=500)
    description: str | None = Field(default=None, max_length=4000)
    evidence: str = Field(min_length=1, max_length=2000)
    date_text: str | None = Field(default=None, min_length=1, max_length=500)
    time_text: str | None = Field(default=None, min_length=1, max_length=500)
    end_time_text: str | None = Field(default=None, min_length=1, max_length=500)
    duration_minutes: int | None = Field(default=None, ge=1, le=1440)
    duration_is_upper_bound: bool = False
    timezone_offset_text: str | None = None
    time_requirement: TimeRequirement
    location: str | None = Field(default=None, min_length=1, max_length=1000)
    video_link: AnyHttpUrl | None = Field(default=None, max_length=2000)
    responsibility: Literal["user", "other", "unclear"]
    certainty: Literal["certain", "uncertain", "contradictory"]
    classification: Literal["new", "non_binding", "already_completed", "change", "cancellation",
                            "recurring", "unsupported"]
    # 4.6: for a "change", the verbatim date the event had before (e.g. "4.12.2026").
    original_date_text: str | None = Field(default=None, min_length=1, max_length=500)

    @field_validator("timezone_offset_text")
    @classmethod
    def explicit_timezone_offset(cls, value: str | None) -> str | None:
        """Accept only an explicit, bounded UTC offset copied from the mail."""
        if value is None:
            return None
        match = re.fullmatch(r"UTC([+-])(\d{2}):(\d{2})", value)
        if match is None:
            raise ValueError("Zeitzonen-Offset muss exakt UTC±HH:MM entsprechen")
        hours, minutes = int(match.group(2)), int(match.group(3))
        if minutes > 59 or hours > 14 or (hours == 14 and minutes != 0):
            raise ValueError("Zeitzonen-Offset muss im Bereich UTC-14:00 bis UTC+14:00 liegen")
        return value


class EventExtraction(StrictModel):
    schema_version: Literal[1] = 1
    events: list[ExtractedEvent] = Field(max_length=20)


class ExtractionCountConflict(StrictModel):
    """Durable evidence that a router count disagreed with an extraction."""

    schema_version: Literal[1] = 1
    category: Literal["task", "event"]
    expected_count: int = Field(ge=0, le=20)
    actual_count: int = Field(ge=0, le=20)
    router_call_id: str = Field(min_length=1, max_length=500)
    extractor_call_id: str = Field(min_length=1, max_length=500)
    notification_marked_at: datetime | None = None

    @model_validator(mode="after")
    def validates_real_conflict(self) -> ExtractionCountConflict:
        if self.expected_count == self.actual_count:
            raise ValueError("Ein Zählerkonflikt benötigt unterschiedliche Werte")
        if (self.notification_marked_at is not None
                and (self.notification_marked_at.tzinfo is None
                     or self.notification_marked_at.utcoffset() is None)):
            raise ValueError("Der Benachrichtigungszeitpunkt benötigt einen UTC-Offset")
        return self


class ExtractedAttachment(StrictModel):
    """Structured text extract and metadata from an email attachment."""

    filename: str = Field(min_length=1, max_length=500)
    content_type: str = Field(min_length=1, max_length=200)
    size_bytes: int = Field(ge=0)
    text: str = Field(default="", max_length=50000)
    extraction_status: Literal[
        "success", "no_text_found", "encrypted", "skipped_oversized", "error", "unsupported_format"
    ] = "success"
    character_count: int = Field(default=0, ge=0)
    # Outcome of the multimodal OCR (1.4); ``None`` when no image was involved.
    vision: Literal[
        "read", "no_text", "failed", "skipped_small", "skipped_limit",
        "skipped_oversized", "skipped_unreadable",
    ] | None = None


class VisionExtractionResult(StrictModel):
    """Bounded answer of the vision model for one image or scanned document."""

    legible: bool
    # Longer texts are shortened to the attachment limit like digital documents.
    text: str = Field(default="", max_length=50000)

    @model_validator(mode="after")
    def text_requires_legibility(self) -> VisionExtractionResult:
        if not self.legible and self.text.strip():
            raise ValueError("Ein unlesbares Dokument darf keinen Text enthalten")
        return self


class ParsedCalendarEvent(StrictModel):
    """Deterministic event extracted from an RFC 5545 iCalendar stream."""

    uid: str | None = Field(default=None, max_length=500)
    sequence: int = Field(default=0, ge=0)
    summary: str = Field(min_length=1, max_length=500)
    description: str = Field(default="", max_length=4000)
    start: datetime | date
    end: datetime | date
    all_day: bool = False
    location: str | None = Field(default=None, max_length=1000)
    video_link: AnyHttpUrl | None = None
    status: Literal["CONFIRMED", "TENTATIVE", "CANCELLED"] = "CONFIRMED"
    # 9.11.1: the original start of the one series instance this invitation changes (RECURRENCE-ID).
    recurrence_id: datetime | date | None = None
