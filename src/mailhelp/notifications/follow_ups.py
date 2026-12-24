"""10.2.0 (Planung 10.2, AP 22): local follow-ups with lead times and escalation stages.

An item is an open mail the user put on follow-up, or a dated task or event of the stored state (open
decision or already written). Its rule – by kind and importance, or its own stages – yields the trigger
times in local time; the notification queue delivers them through the channels and quiet hours of the
category ``follow_ups``. Only the latest stage that is due within :data:`CATCH_UP` is ever offered, so a
restart, quiet hours or a missed stage never deliver two messages for one item. Marking an item done, a
moved due date or a changed rule makes earlier pending messages obsolete. Nothing here contacts a
calendar or task service: a follow-up is never an entry at a provider.

The state ``follow-ups`` holds the mail follow-ups (with the mail subject), own stages and done markers.
Each change raises its revision, which web forms send back to detect a change from another device.
"""
from __future__ import annotations

import hashlib
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from pydantic import Field

from ..config.follow_ups import MAX_STAGES, FollowUpSettings, Importance, Kind, ordered, parse_stage
from ..domain._base import StrictModel
from ..domain.proposal import ProposalStatus
from ..persistence.storage import JsonStore
from ..review.view_models import AgendaEntry, Overview

STATE = "follow-ups"
# A stage is still offered this long after its time: enough for quiet hours and a restart, never a
# stream of messages about long-forgotten items after the feature is switched on.
CATCH_UP = timedelta(hours=24)
MAX_MAIL_FOLLOW_UPS = 500
ACTIVE = frozenset({ProposalStatus.PENDING_CONFIRMATION, ProposalStatus.NEEDS_CLARIFICATION,
                    ProposalStatus.CONFIRMED, ProposalStatus.WRITING, ProposalStatus.VERIFYING,
                    ProposalStatus.CREATED, ProposalStatus.SIMULATED})
OPEN = frozenset({ProposalStatus.PENDING_CONFIRMATION, ProposalStatus.NEEDS_CLARIFICATION})


class MailFollowUp(StrictModel):
    mail_id: str = Field(min_length=1, max_length=200, pattern=r"^[A-Za-z0-9_-]+$")
    title: str = Field(min_length=1, max_length=300)
    due: date | datetime
    importance: Importance = "normal"
    created_at: datetime


class FollowUpState(StrictModel):
    schema_version: int = Field(default=1, ge=1, le=1)
    revision: int = Field(default=0, ge=0)
    mails: dict[str, MailFollowUp] = Field(default_factory=dict, max_length=MAX_MAIL_FOLLOW_UPS)
    # Own stages per item; an empty list switches the item's follow-up off.
    stages: dict[str, list[str]] = Field(default_factory=dict)
    done: dict[str, datetime] = Field(default_factory=dict)
    # Idempotency keys of the latest web changes: a repeated submission changes nothing.
    handled: list[str] = Field(default_factory=list, max_length=50)


@dataclass(frozen=True)
class FollowUpItem:
    key: str
    kind: Kind
    importance: Importance
    title: str
    due: date | datetime
    mail_id: str
    href: str
    # The decision is still open (a proposal) rather than written or simulated.
    proposed: bool = False


@dataclass(frozen=True)
class Trigger:
    key: str
    stage: str
    at: datetime
    number: int
    total: int

    @property
    def reference(self) -> str:
        return "followup:" + hashlib.sha256(f"{self.key}|{self.stage}|{self.at.isoformat()}".encode()).hexdigest()[:40]


def load(store: JsonStore) -> FollowUpState:
    return store.load_model(STATE, FollowUpState, FollowUpState())


def save(store: JsonStore, state: FollowUpState) -> None:
    state.revision += 1
    store.save(STATE, state.model_dump(mode="json"))


def item_key(kind: str, mail_id: str, proposal_id: str = "") -> str:
    return f"{kind}:{mail_id}" + (f":{proposal_id}" if proposal_id else "")


def _agenda_item(entry: AgendaEntry) -> FollowUpItem | None:
    if entry.status not in ACTIVE or entry.kind not in {"task", "event"}:
        return None
    due = entry.due if entry.kind == "task" else entry.start
    if due is None:
        return None
    kind: Kind = "task" if entry.kind == "task" else "event"
    return FollowUpItem(item_key(kind, entry.mail_id, entry.proposal_id), kind,
                        "high" if entry.important else "normal", entry.title, due, entry.mail_id,
                        f"/vorschlag/{entry.mail_id}/{entry.proposal_id}", entry.status in OPEN)


def items(overview: Overview, state: FollowUpState) -> tuple[FollowUpItem, ...]:
    """Every item that is not done: dated tasks and events, then the mail follow-ups."""
    found = [item for entry in overview.agenda if (item := _agenda_item(entry)) is not None]
    found += [FollowUpItem(item_key("mail", mail.mail_id), "mail", mail.importance, mail.title, mail.due,
                           mail.mail_id, f"/mail/{mail.mail_id}") for mail in state.mails.values()]
    return tuple(item for item in found if item.key not in state.done)


def titles(overview: Overview, state: FollowUpState) -> dict[str, str]:
    """The title of every item, done or not."""
    found = {item.key: item.title for entry in overview.agenda if (item := _agenda_item(entry)) is not None}
    found.update((item_key("mail", mail.mail_id), mail.title) for mail in state.mails.values())
    return found


def stages_of(item: FollowUpItem, settings: FollowUpSettings, state: FollowUpState) -> tuple[list[str], bool]:
    """The item's stages and whether they are its own (``True``) or its rule's."""
    if item.key in state.stages:
        return state.stages[item.key], True
    return settings.rule(item.kind, item.importance), False


def _local(day: date, clock: str, zone: ZoneInfo) -> datetime:
    """A local wall time as an instant; a time skipped by the clock change counts one hour later."""
    wall = datetime.combine(day, time.fromisoformat(clock), zone)
    instant = wall.astimezone(UTC)
    if instant.astimezone(zone).replace(tzinfo=None) != wall.replace(tzinfo=None):
        instant = (wall + timedelta(hours=1)).astimezone(UTC)
    return instant


def triggers(item: FollowUpItem, stages: Iterable[str], zone: ZoneInfo) -> tuple[Trigger, ...]:
    """The trigger times of *stages* in order; a stage before a dated item's due time that would fall after
    its start is left out (a reminder at 09:00 is no use for an event at 08:00 on the same day)."""
    if isinstance(item.due, datetime):
        moment: datetime | None = item.due.astimezone(UTC)
        day = item.due.astimezone(zone).date()
    else:
        moment, day = None, item.due
    found = []
    for stage in stages:
        days, clock = parse_stage(stage)
        at = _local(day - timedelta(days=days), clock, zone)
        if moment is not None and days >= 0 and at >= moment:
            continue
        found.append((stage, at))
    found.sort(key=lambda pair: pair[1])
    return tuple(Trigger(item.key, stage, at, number, len(found))
                 for number, (stage, at) in enumerate(found, start=1))


@dataclass(frozen=True)
class Planned:
    item: FollowUpItem
    own: bool
    triggers: tuple[Trigger, ...]

    def next(self, now: datetime) -> Trigger | None:
        return next((trigger for trigger in self.triggers if trigger.at > now), None)


def plan(overview: Overview, state: FollowUpState, settings: FollowUpSettings, zone: ZoneInfo) -> tuple[Planned, ...]:
    result = []
    for item in items(overview, state):
        stages, own = stages_of(item, settings, state)
        result.append(Planned(item, own, triggers(item, stages, zone)))
    return tuple(result)


def due(planned: Iterable[Planned], now: datetime) -> dict[str, tuple[FollowUpItem, Trigger]]:
    """Per item only its latest stage whose time has come within :data:`CATCH_UP`."""
    found: dict[str, tuple[FollowUpItem, Trigger]] = {}
    for entry in planned:
        passed = [trigger for trigger in entry.triggers if now - CATCH_UP < trigger.at <= now]
        if passed:
            found[passed[-1].reference] = (entry.item, passed[-1])
    return found


def parse_stages(text: str) -> list[str]:
    """Own stages from a form: ``"2d@09:00, 0d@09:00"``; raises ``ValueError``."""
    parts = [part for part in text.replace(";", ",").replace(" ", ",").split(",") if part]
    if len(parts) > MAX_STAGES:
        raise ValueError(f"Höchstens {MAX_STAGES} Stufen")
    return ordered(parts)


def prune(store: JsonStore, state: FollowUpState, exists: Iterable[str]) -> bool:
    """Drop entries of mails that no longer exist (deleted by retention); ``True`` when anything changed."""
    present = set(exists)
    before = state.model_dump()
    state.mails = {key: value for key, value in state.mails.items() if key in present}
    state.stages = {key: value for key, value in state.stages.items() if key.split(":")[1] in present}
    state.done = {key: value for key, value in state.done.items() if key.split(":")[1] in present}
    if state.model_dump() == before:
        return False
    save(store, state)
    return True


__all__ = ["CATCH_UP", "STATE", "FollowUpItem", "FollowUpState", "MailFollowUp", "Planned", "Trigger", "due",
           "item_key", "items", "titles", "load", "parse_stages", "plan", "prune", "save", "stages_of", "triggers"]
