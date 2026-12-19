"""9.12.0 (Planung 9.12, AP 36): the day of the target calendar around a proposal, before it is confirmed.

The day is read from the bound calendar with the provider's own window query; nothing is written, and a failed
read is reported as such instead of looking like a free day. Days follow the configured time zone, so a day of
the change to or from summer time has 23 or 25 hours. An all-day entry covers the days from its start up to its
(exclusive) end. Another person's private or confidential entry appears only as busy: neither its title nor its
place leaves this module.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from typing import Protocol
from zoneinfo import ZoneInfo

from ..domain.proposal import Proposal
from ..external.contracts import CalendarOverlapEvent

# Visibility values that hide an entry of someone else (Google ``visibility``, Outlook ``sensitivity``,
# iCalendar ``CLASS``).
HIDDEN = frozenset({"private", "confidential"})


class DayReader(Protocol):
    def fetch_events_in_window(self, start: datetime, end: datetime, *,
                               strict: bool = False) -> list[CalendarOverlapEvent]:
        """Events overlapping the window; *strict* raises instead of returning an empty list."""


@dataclass(frozen=True)
class Interval:
    """A timed span in UTC, or the days ``[first, last]`` of an all-day span."""

    start: datetime | None = None
    end: datetime | None = None
    first: date | None = None
    last: date | None = None

    @property
    def all_day(self) -> bool:
        return self.first is not None


@dataclass(frozen=True)
class DayEntry:
    title: str
    interval: Interval
    busy_only: bool = False
    location: str | None = None
    link: str | None = None
    overlaps: bool = False


@dataclass(frozen=True)
class DayView:
    day: date
    zone: str
    entries: tuple[DayEntry, ...] = ()
    proposal: DayEntry | None = None
    error: str | None = None
    # The UTC offsets at the start and the end of the day; different on a day of the time change.
    offsets: tuple[str, str] = ("", "")
    gap: bool = False

    @property
    def time_change(self) -> bool:
        return self.offsets[0] != self.offsets[1]


def bounds(day: date, zone: str) -> tuple[datetime, datetime]:
    """Local midnight to the next local midnight, in UTC (23, 24 or 25 hours)."""
    tz = ZoneInfo(zone)
    return (datetime.combine(day, time(), tz).astimezone(UTC),
            datetime.combine(day + timedelta(days=1), time(), tz).astimezone(UTC))


def _offset(moment: datetime, zone: str) -> str:
    offset = moment.astimezone(ZoneInfo(zone)).utcoffset() or timedelta()
    minutes = int(offset.total_seconds()) // 60
    sign = "+" if minutes >= 0 else "-"
    return f"UTC{sign}{abs(minutes) // 60:02d}:{abs(minutes) % 60:02d}"


def _point(raw: dict[str, str], zone: str) -> datetime | date:
    """A provider boundary: ``dateTime`` (a naive one in the configured zone) or an all-day ``date``."""
    if "dateTime" in raw:
        moment = datetime.fromisoformat(raw["dateTime"])
        return (moment if moment.tzinfo is not None else moment.replace(tzinfo=ZoneInfo(zone))).astimezone(UTC)
    return date.fromisoformat(raw["date"])


def interval(start: datetime | date, end: datetime | date | None) -> Interval:
    """The span of an entry; an all-day end is exclusive, a missing or inverted one ends with the start."""
    if isinstance(start, datetime):
        stop = end if isinstance(end, datetime) and end > start else start
        return Interval(start=start.astimezone(UTC), end=stop.astimezone(UTC))
    last = end - timedelta(days=1) if isinstance(end, date) and not isinstance(end, datetime) and end > start \
        else start
    return Interval(first=start, last=last)


def _on(span: Interval, day: date, lower: datetime, upper: datetime) -> bool:
    if span.all_day:
        assert span.first is not None and span.last is not None
        return span.first <= day <= span.last
    assert span.start is not None and span.end is not None
    # A zero-length entry at midnight belongs to the day it starts.
    return span.start < upper and (span.end > lower or span.start == span.end == lower)


def _overlap(left: Interval, right: Interval) -> bool:
    """Two timed spans share time; all-day spans are shown but never reported as a clash."""
    if left.all_day or right.all_day:
        return False
    assert left.start is not None and left.end is not None and right.start is not None and right.end is not None
    if left.start == left.end or right.start == right.end:
        return left.start <= right.start < left.end or right.start <= left.start < right.end or \
            left.start == right.start
    return left.start < right.end and right.start < left.end


def _entry(item: CalendarOverlapEvent, zone: str) -> DayEntry:
    span = interval(_point(item.start, zone), _point(item.end, zone))
    if item.visibility in HIDDEN and item.own is not True:
        return DayEntry("", span, busy_only=True)
    return DayEntry(item.summary.strip(), span, location=item.location, link=item.htmlLink)


def _key(entry: DayEntry) -> tuple[int, datetime, str]:
    moment = entry.interval.start or datetime.min.replace(tzinfo=UTC)
    return (0 if entry.interval.all_day else 1, moment, entry.title.casefold())


def placed(proposal: Proposal, day: date | None, clock: time | None, zone: str) -> tuple[Interval | None, bool]:
    """Where the proposal lies if moved to *day* (and *clock*), keeping its duration.

    The second value is true for a clock time that does not exist on that day (the hour skipped at the change to
    summer time); such a time is never moved silently.
    """
    start, end = proposal.start, proposal.end
    if start is None:
        return None, False
    if not isinstance(start, datetime):
        if day is None:
            return interval(start, end), False
        length = (end - start) if isinstance(end, date) and not isinstance(end, datetime) and end > start \
            else timedelta(days=1)
        return interval(day, day + length), False
    tz = ZoneInfo(zone)
    local = start.astimezone(tz)
    target_day, target_clock = day or local.date(), clock or local.time().replace(tzinfo=None)
    moved = datetime.combine(target_day, target_clock, tz)
    if moved.astimezone(UTC).astimezone(tz).replace(tzinfo=None) != moved.replace(tzinfo=None):
        return None, True
    duration = (end - start) if isinstance(end, datetime) and end > start else timedelta()
    return interval(moved, moved + duration), False


def build(events: list[CalendarOverlapEvent], day: date, zone: str, proposal: Proposal,
          span: Interval | None, gap: bool = False) -> DayView:
    """The day's entries in order (all-day first) and the proposal with its clashes."""
    lower, upper = bounds(day, zone)
    entries = [entry for entry in (_entry(item, zone) for item in events) if _on(entry.interval, day, lower, upper)]
    marked = tuple(sorted((DayEntry(entry.title, entry.interval, entry.busy_only, entry.location, entry.link,
                                    span is not None and _overlap(entry.interval, span)) for entry in entries),
                          key=_key))
    own = None if span is None else DayEntry(proposal.title, span, location=proposal.location,
                                             overlaps=any(entry.overlaps for entry in marked))
    return DayView(day, zone, marked, own, offsets=(_offset(lower, zone), _offset(upper, zone)), gap=gap)


def read(reader: DayReader | None, proposal: Proposal, day: date, zone: str, clock: time | None = None,
         failed: Callable[[Exception], None] = lambda _error: None) -> DayView:
    """Read *day* from the bound calendar (only reading) and place the proposal on it."""
    span, gap = placed(proposal, day, clock, zone)
    lower, upper = bounds(day, zone)
    offsets = (_offset(lower, zone), _offset(upper, zone))
    if reader is None:
        return DayView(day, zone, error="no_calendar", offsets=offsets, gap=gap)
    try:
        events = reader.fetch_events_in_window(lower, upper, strict=True)
    except Exception as exc:
        failed(exc)
        return DayView(day, zone, error="read_failed", offsets=offsets, gap=gap)
    return build(events, day, zone, proposal, span, gap)


__all__ = ["DayEntry", "DayReader", "DayView", "Interval", "bounds", "build", "interval", "placed", "read"]
