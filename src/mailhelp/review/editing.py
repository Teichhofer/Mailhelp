"""Deterministic, bounded human edits. Saving an edit never authorizes a write."""
from __future__ import annotations

from datetime import UTC, date, datetime
from typing import Literal
from zoneinfo import ZoneInfo

from pydantic import AnyHttpUrl, BaseModel, ConfigDict, Field

from ..domain.proposal import (
    MAX_SUBTASKS,
    Proposal,
    ProposalKind,
    ProposalStatus,
    ReminderChoice,
    Subtask,
    required_revision_questions,
    settled_conflict_questions,
    time_question,
)


class ProposalEditPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str | None = Field(default=None, min_length=1, max_length=500)
    description: str | None = Field(default=None, max_length=4000)
    target: str | None = Field(default=None, min_length=1, max_length=500)
    due: str | None = Field(default=None, max_length=40)
    start: str | None = Field(default=None, max_length=40)
    end: str | None = Field(default=None, max_length=40)
    all_day: bool | None = None
    location: str | None = Field(default=None, max_length=1000)
    video_link: str | None = Field(default=None, max_length=2000)
    meeting_mode: Literal["video", "in_person", "hybrid", "unknown"] | None = None
    # 9.12.2: "auto" follows the suggestion, "none" means no reminder, a number the minutes before the start.
    reminder: str | None = Field(default=None, pattern=r"^(?:auto|none|\d{1,5})$")
    # 9.12.3: the whole list of steps of a task; a step keeps its key while it is edited.
    subtasks: list[Subtask] | None = Field(default=None, max_length=MAX_SUBTASKS)


def reminder_choice(value: str) -> ReminderChoice | None:
    """The stored form of an edited reminder; None follows the suggestion again."""
    if value == "auto":
        return None
    return ReminderChoice(minutes=None if value == "none" else int(value))


def local_time(value: str | None, zone: str, date_only: bool = False) -> date | datetime | None:
    if not value:
        return None
    if len(value) == 10:
        return date.fromisoformat(value)
    if date_only:
        raise ValueError("Ganztägige Termine benötigen reine Datumswerte")
    stamp = datetime.fromisoformat(value)
    if stamp.tzinfo is not None:
        return stamp
    tz = ZoneInfo(zone)
    candidates = {stamp.replace(tzinfo=tz, fold=fold).astimezone(UTC)
                  for fold in (0, 1)
                  if stamp.replace(tzinfo=tz, fold=fold).astimezone(UTC)
                  .astimezone(tz).replace(tzinfo=None) == stamp}
    if len(candidates) != 1:
        raise ValueError("Uhrzeit ist mehrdeutig oder existiert nicht; bitte eindeutigen UTC-Offset angeben")
    return candidates.pop().astimezone(tz)


def edit_proposal(previous: Proposal, patch: ProposalEditPatch, zone: str, targets: set[str]) -> Proposal:
    if previous.status not in {ProposalStatus.PENDING_CONFIRMATION, ProposalStatus.NEEDS_CLARIFICATION}:
        raise ValueError("Nur offene Vorschläge können bearbeitet werden")
    changes = patch.model_dump(exclude_unset=True)
    if "target" in changes and changes["target"] not in targets:
        raise ValueError("Unzulässiges Ziel")
    calendar_fields = {"start", "end", "all_day", "location", "video_link", "meeting_mode", "reminder"}
    if previous.kind == ProposalKind.TASK and set(changes) & calendar_fields:
        raise ValueError("Aufgaben haben keine Kalenderfelder")
    if previous.kind == ProposalKind.EVENT and {"due", "subtasks"} & changes.keys():
        raise ValueError("Termine haben keine Aufgabenfrist und keine Teilschritte")
    if "subtasks" in changes:
        changes["subtasks"] = [Subtask.model_validate(item) for item in changes["subtasks"] or []]
    for field in {"due", "start", "end"} & changes.keys():
        changes[field] = local_time(changes[field], zone, bool(changes.get("all_day", previous.all_day)))
    if changes.get("video_link") and not changes["video_link"].startswith("https://"):
        raise ValueError("Videolinks benötigen HTTPS")
    if "reminder" in changes:
        changes["reminder"] = reminder_choice(changes["reminder"])
    for field in {"location", "video_link"} & changes.keys():
        changes[field] = changes[field] or None
    if changes.get("video_link"):
        changes["video_link"] = AnyHttpUrl(changes["video_link"])
    changes = {field: value for field, value in changes.items() if getattr(previous, field) != value}
    if not changes:
        return previous
    if {"due", "start", "end"} & changes.keys():
        changes.update(known_temporal_facts=None, temporal_fact=None, duration_minutes=None,
                       duration_is_upper_bound=False)
    protected = list(dict.fromkeys([*previous.protected_fields, *changes]))
    if {"start", "end"} & changes.keys():
        changes.update(end_origin="manual", default_duration_minutes=None)
    changes.update(protected_fields=protected, explicit_create_fallback_confirmed=False,
                   explicit_non_binding_create_confirmed=False)
    candidate = previous.model_copy(update=changes)
    questions = required_revision_questions(candidate)
    # Preserve unresolved questions not replaced by the directly entered facts.
    temporal = settled_conflict_questions(previous, set(changes))
    questions = list(dict.fromkeys(questions + [q for q in previous.open_questions
                                                if q not in temporal and not time_question(q)]))
    changes.update(version=previous.version + 1, open_questions=questions,
                   explicit_duplicate_create_confirmed_version=None,
                   explicit_create_fallback_confirmed=False,
                   explicit_non_binding_create_confirmed=False,
                   status=ProposalStatus.NEEDS_CLARIFICATION if questions else ProposalStatus.PENDING_CONFIRMATION)
    return Proposal.model_validate(previous.model_copy(update=changes).model_dump())
