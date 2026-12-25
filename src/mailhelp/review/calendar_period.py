"""10.6.0 (Planung 10.6, AP 42a): a calendar week or month as local days with the entries on them.

Pure calculation: no provider, no store and no web request is involved. A week starts on Monday; a month shows the
complete Monday-to-Sunday rows it touches (28, 35 or 42 days). Every local midnight is converted to UTC on its own,
so a day of the time change has 23 or 25 hours, and the end of the window is exclusive.

:class:`CalendarItem` is what a page may show. Another person's private or confidential entry, and every entry of
a calendar that only grants busy times, becomes an item with nothing but its times: title, place, link and identity
are dropped here, before anything is rendered or logged.
"""
from __future__ import annotations

import calendar
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from typing import Literal, get_args

from ..external.contracts import CalendarOverlapEvent
from .calendar_day import HIDDEN, Interval, bounds, interval
from .calendar_day import _offset as offset_label
from .calendar_day import _on as touches
from .calendar_day import _point as point

View = Literal["week", "month"]
VIEWS: tuple[View, ...] = get_args(View)
# Dates outside are refused before any provider is asked; ``date`` arithmetic stays valid around them.
FIRST_YEAR, LAST_YEAR = 1971, 2199

# What an item is: the calendar's own state, or a statement of Mailhelp about it.
ItemState = Literal["calendar", "proposal", "change", "cancellation", "checking", "deviation", "unverified"]
# ``complete`` alone allows the statement that nothing else is in the calendar.
SourceStatus = Literal["complete", "incomplete", "unreachable", "no_calendar"]


@dataclass(frozen=True)
class CalendarPeriod:
    view: View
    # The chosen local date; it stays the same when the view changes.
    anchor: date
    zone: str
    days: tuple[date, ...]
    lower: datetime
    upper: datetime

    @property
    def iso_week(self) -> tuple[int, int]:
        """ISO year and week of the chosen date; around New Year the ISO year differs from the calendar year."""
        found = self.anchor.isocalendar()
        return found.year, found.week

    @property
    def weeks(self) -> tuple[tuple[date, ...], ...]:
        return tuple(self.days[start:start + 7] for start in range(0, len(self.days), 7))

    def outside(self, day: date) -> bool:
        """A day of the previous or next month at the edge of the month view."""
        return self.view == "month" and (day.year, day.month) != (self.anchor.year, self.anchor.month)


@dataclass(frozen=True)
class CalendarItem:
    span: Interval
    # The provider's id of the entry within its calendar; internal, and empty for an entry shown only as busy.
    key: str = field(default="", repr=False)
    title: str = ""
    location: str | None = None
    # 10.6.4: which occurrence this is - the iCalendar UID, its series and its original start; never shown.
    uid: str = field(default="", repr=False)
    series: str = field(default="", repr=False)
    original: date | datetime | None = field(default=None, repr=False)
    busy_only: bool = False
    state: ItemState = "calendar"
    # Target profiles bound to the calendar the item belongs to.
    profiles: tuple[int, ...] = ()
    # Local page of the proposal behind the item; never an address of the provider.
    href: str = ""
    # 10.6.2: what Mailhelp still has open about an entry of the calendar, and the time it would move to.
    pending: ItemState | None = None
    moved_to: Interval | None = None


@dataclass(frozen=True)
class CalendarSourceResult:
    profiles: tuple[int, ...]
    status: SourceStatus
    checked_at: datetime | None = None
    items: tuple[CalendarItem, ...] = ()
    # Why a source is not complete; a fixed code, never the provider's own words.
    reason: str = ""
    # 10.6.1: which calendar this is, to relate stored proposals to it; never shown.
    provider: str = field(default="", repr=False)
    target: str = field(default="", repr=False)
    # Ids of the entries shown only as busy: they exist, and nothing may be said about them.
    hidden: frozenset[str] = field(default=frozenset(), repr=False)


@dataclass(frozen=True)
class Segment:
    """The visible part of one item on one local day."""

    item: CalendarItem
    day: date
    # The item began before this day, or goes on after it.
    before: bool = False
    after: bool = False


def period(view: str, anchor: date, zone: str) -> CalendarPeriod:
    """The days of a view around *anchor*; an unknown view, zone or a date out of range is a ``ValueError``."""
    if view not in VIEWS:
        raise ValueError("view")
    if not FIRST_YEAR <= anchor.year <= LAST_YEAR:
        raise ValueError("date")
    if view == "week":
        first = anchor - timedelta(days=anchor.weekday())
        last = first + timedelta(days=6)
    else:
        start = anchor.replace(day=1)
        end = anchor.replace(day=calendar.monthrange(anchor.year, anchor.month)[1])
        first = start - timedelta(days=start.weekday())
        last = end + timedelta(days=6 - end.weekday())
    days = tuple(first + timedelta(days=number) for number in range((last - first).days + 1))
    try:
        lower, upper = bounds(first, zone)[0], bounds(last, zone)[1]
    except KeyError as exc:  # ZoneInfoNotFoundError
        raise ValueError("zone") from exc
    return CalendarPeriod("week" if view == "week" else "month", anchor, zone, days, lower, upper)


def days_from(first: date, number: int, zone: str) -> CalendarPeriod:
    """10.7.2: *number* days in a row from *first*, for the card of the start page."""
    days = tuple(first + timedelta(days=offset) for offset in range(number))
    return CalendarPeriod("week", first, zone, days, bounds(first, zone)[0], bounds(days[-1], zone)[1])


def step(shown: CalendarPeriod, count: int) -> date | None:
    """The chosen date *count* weeks or months away; the day is limited to the length of the target month."""
    if shown.view == "week":
        target = shown.anchor + timedelta(days=7 * count)
    else:
        months = shown.anchor.year * 12 + shown.anchor.month - 1 + count
        year, month = months // 12, months % 12 + 1
        target = date(year, month, min(shown.anchor.day, calendar.monthrange(year, month)[1]))
    return target if FIRST_YEAR <= target.year <= LAST_YEAR else None


def item_of(event: CalendarOverlapEvent, zone: str, *, key: str, profiles: tuple[int, ...] = (),
            busy_only: bool = False) -> CalendarItem:
    """A calendar entry as it may be shown; an entry without usable times is a ``ValueError``."""
    try:
        span = interval(point(event.start, zone), point(event.end, zone))
    except (KeyError, TypeError) as exc:
        raise ValueError("Termin ohne lesbare Zeit") from exc
    if busy_only or (event.visibility in HIDDEN and event.own is not True):
        return CalendarItem(span, busy_only=True, profiles=profiles)
    original = point(event.originalStartTime, zone) if event.recurringEventId and event.originalStartTime else None
    return CalendarItem(span, key, event.summary.strip(), event.location, event.uid or "",
                        event.recurringEventId or "", original, profiles=profiles)


def order(item: CalendarItem) -> tuple[int, datetime, str, str]:
    """All-day items first, then the real moment (both 02:30 of the autumn night stay apart), then the key."""
    return (0 if item.span.all_day else 1, item.span.start or datetime.min.replace(tzinfo=UTC), item.key,
            item.title.casefold())


def _segment(item: CalendarItem, day: date, lower: datetime, upper: datetime) -> Segment:
    span = item.span
    if span.all_day:
        assert span.first is not None and span.last is not None
        return Segment(item, day, span.first < day, span.last > day)
    assert span.start is not None and span.end is not None
    return Segment(item, day, span.start < lower, span.end > upper)


def layout_days(items: Iterable[CalendarItem], shown: CalendarPeriod) -> dict[date, tuple[Segment, ...]]:
    """Every visible day with its segments in order; an item over several days has one segment on each."""
    ordered = sorted(items, key=order)
    result: dict[date, tuple[Segment, ...]] = {}
    for day in shown.days:
        lower, upper = bounds(day, shown.zone)
        result[day] = tuple(_segment(item, day, lower, upper) for item in ordered
                            if touches(item.span, day, lower, upper))
    return result


def count(days: dict[date, tuple[Segment, ...]]) -> int:
    """How many items are visible; an item over several days counts once."""
    return len({id(segment.item) for segments in days.values() for segment in segments})


def offsets(day: date, zone: str) -> tuple[str, str]:
    """The UTC offsets at the start and the end of a day; they differ on a day of the time change."""
    lower, upper = bounds(day, zone)
    return offset_label(lower, zone), offset_label(upper, zone)


__all__ = ["FIRST_YEAR", "LAST_YEAR", "VIEWS", "CalendarItem", "CalendarPeriod", "CalendarSourceResult", "ItemState",
           "Segment", "SourceStatus", "View", "count", "days_from", "item_of", "layout_days",
           "offset_label", "offsets", "order", "period", "step"]
