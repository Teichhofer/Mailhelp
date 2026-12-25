"""10.6.2 (Planung 10.6, AP 42c): what the calendars say and what Mailhelp proposed, side by side.

The calendar's own state always stays. A proposal never replaces it: an open change marks the entry where it is
and appears separately where it would go. A proposal is related to an entry only by the entry's id in the calendar
the proposal is bound to, never by its title. Entries shown only as busy are not related to anything.

An entry Mailhelp once verified but the calendar no longer lists is a deviation to look at - if the calendar was
read completely. Otherwise its last known state is shown as unchecked. Nothing here writes or repeats a write.
"""
from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field, replace

from ..domain.proposal import Proposal, ProposalKind, ProposalStatus
from .calendar_day import Interval, interval
from .calendar_period import CalendarItem, CalendarPeriod, CalendarSourceResult, ItemState
from .view_models import AgendaEntry

OPEN = frozenset({ProposalStatus.PENDING_CONFIRMATION, ProposalStatus.NEEDS_CLARIFICATION})
CHECKING = frozenset({ProposalStatus.CONFIRMED, ProposalStatus.WRITING, ProposalStatus.UNCERTAIN,
                      ProposalStatus.VERIFYING})
RELEVANT = OPEN | CHECKING | {ProposalStatus.CREATED}


def visible(span: Interval, shown: CalendarPeriod) -> bool:
    """Whether a span lies at least partly in the visible days."""
    if span.all_day:
        assert span.first is not None and span.last is not None
        return span.first <= shown.days[-1] and span.last >= shown.days[0]
    assert span.start is not None and span.end is not None
    return span.start < shown.upper and (span.end > shown.lower or span.start == shown.lower)


def candidates(agenda: Iterable[AgendaEntry], results: Iterable[CalendarSourceResult],
               shown: CalendarPeriod) -> list[AgendaEntry]:
    """The stored events that can matter for the visible days; only their proposals are read.

    Besides events in the period these are all that concern an entry seen in the calendar or one of those events:
    a later move or cancellation decides whether an earlier time still counts.
    """
    events = [entry for entry in agenda if entry.kind == "event" and entry.start is not None
              and entry.status in RELEVANT]
    inside = [entry for entry in events if visible(_agenda_span(entry), shown)]
    wanted = {item.key for result in results for item in result.items if item.key}
    wanted |= {entry.entry_id for entry in inside if entry.entry_id}
    chosen = {id(entry) for entry in inside}
    return [entry for entry in events if id(entry) in chosen or entry.entry_id in wanted]


def _agenda_span(entry: AgendaEntry) -> Interval:
    assert entry.start is not None  # filtered by the caller
    return interval(entry.start, entry.end)


def href(proposal: Proposal) -> str:
    return f"/vorschlag/{proposal.source_mail_id}/{proposal.id}"


def _span(proposal: Proposal) -> Interval:
    assert proposal.start is not None  # only events with a date are candidates
    return interval(proposal.start, proposal.end)


def _newer(left: Proposal, right: Proposal) -> bool:
    """Whether *left* states the entry's times later than *right*: a change follows the creation."""
    def rank(proposal: Proposal) -> tuple[bool, float, int]:
        created = proposal.created_at.timestamp() if proposal.created_at is not None else 0.0
        return proposal.target_event_id is not None, created, proposal.version
    return rank(left) > rank(right)


@dataclass
class _Calendar:
    """One calendar's answer while the proposals are laid onto it."""

    result: CalendarSourceResult
    shown: CalendarPeriod
    items: list[CalendarItem] = field(default_factory=list)
    extra: list[CalendarItem] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.items = list(self.result.items)
        self.index = {item.key: number for number, item in enumerate(self.items) if item.key}

    def bound(self, proposal: Proposal) -> bool:
        """The proposal was made for exactly this calendar."""
        return (bool(self.result.target) and proposal.target == self.result.target
                and proposal.target_provider in {"", self.result.provider})

    def mark(self, entry_id: str | None, **changes: object) -> CalendarItem | None:
        """Mark the entry in the calendar and return it as it is there; None if it is not among the entries."""
        number = self.index.get(entry_id or "")
        if number is None:
            return None
        found = self.items[number]
        self.items[number] = replace(found, **changes)  # type: ignore[arg-type]
        return found

    def add(self, proposal: Proposal, state: ItemState) -> None:
        span = _span(proposal)
        if visible(span, self.shown):
            self.extra.append(CalendarItem(span, title=proposal.title, location=proposal.location, state=state,
                                           profiles=self.result.profiles, href=href(proposal)))

    def pending(self, proposal: Proposal, state: ItemState, entry_id: str | None) -> None:
        """An open or unfinished proposal: the entry keeps its place, a new time appears on its own."""
        span = _span(proposal)
        found = None
        if self.bound(proposal):
            found = self.mark(entry_id, pending=state, href=href(proposal))
            if found is not None and found.span != span and not proposal.is_cancellation:
                self.mark(entry_id, moved_to=span)
        if found is None or (found.span != span and not proposal.is_cancellation):
            self.add(proposal, state)

    def written(self, proposal: Proposal, entry_id: str) -> None:
        """The latest verified state Mailhelp knows of an entry, compared with the calendar."""
        if proposal.is_cancellation:
            self.mark(entry_id, pending="deviation", href=href(proposal))
            return
        number = self.index.get(entry_id)
        if number is not None:
            if not self.items[number].href:
                self.items[number] = replace(self.items[number], href=href(proposal))
        elif entry_id not in self.result.hidden:
            self.add(proposal, "deviation" if self.result.status == "complete" else "unverified")


def _state(proposal: Proposal) -> ItemState:
    if proposal.is_cancellation:
        return "cancellation"
    return "proposal" if proposal.target_event_id is None else "change"


def merge(results: Sequence[CalendarSourceResult], proposals: Iterable[Proposal],
          shown: CalendarPeriod) -> tuple[CalendarItem, ...]:
    """The entries of all calendars together with the stored proposals of the same target profiles."""
    calendars = [_Calendar(result, shown) for result in results]
    by_profile = {profile: calendar for calendar in calendars for profile in calendar.result.profiles}
    latest: dict[tuple[int, str], tuple[_Calendar, Proposal]] = {}
    for proposal in proposals:
        calendar = by_profile.get(proposal.target_profile)
        if calendar is None or proposal.kind != ProposalKind.EVENT or proposal.start is None:
            continue
        entry_id = proposal.external_id or proposal.target_event_id
        if proposal.status in OPEN:
            calendar.pending(proposal, _state(proposal), proposal.target_event_id)
        elif proposal.status in CHECKING:
            calendar.pending(proposal, "checking", entry_id)
        elif proposal.status == ProposalStatus.CREATED and entry_id and calendar.bound(proposal):
            key = (id(calendar), entry_id)
            if key not in latest or _newer(proposal, latest[key][1]):
                latest[key] = (calendar, proposal)
    for (_calendar, entry_id), (calendar, proposal) in latest.items():
        calendar.written(proposal, entry_id)
    return tuple(item for calendar in calendars for item in (*calendar.items, *calendar.extra))


__all__ = ["RELEVANT", "candidates", "merge", "visible"]
