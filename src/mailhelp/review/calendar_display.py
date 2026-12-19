"""How changes against the calendar and candidate entries are described (Planung 4.6, 17.4).

Shared by the web cards and Telegram so both channels name the same before/after values.
"""
from __future__ import annotations

from datetime import date, datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from ..domain.proposal import CalendarCandidate, PreviousInterval
from ..formatting import format_datetime_local
from ..i18n import tr
from ..i18n.formatting import day

Comparison = tuple[str, tuple[tuple[str, str, str], ...]]

ARROW = " → "


def candidate_label(candidate: CalendarCandidate, configured_timezone: str | None) -> str:
    """„Titel“ am 04.12.2026 18:00 Uhr; an all-day entry without a time."""
    start = candidate.start
    when = (f"{start.astimezone(ZoneInfo(configured_timezone or 'UTC')):%d.%m.%Y %H:%M} Uhr"
            if isinstance(start, datetime) else f"{start:%d.%m.%Y}")
    return f"„{candidate.title or 'ohne Titel'}“ am {when}"


def change_parts(change: str) -> tuple[str, str, str] | None:
    """``("Beginn", old, new)`` from "Beginn 04.12.2026 18:00 Uhr → 11.12.2026 18:00 Uhr"."""
    label, _, rest = change.partition(" ")
    old, arrow, new = rest.partition(ARROW)
    if not arrow or not label or not old or not new:
        return None
    return label, old, new


def _zone(name: str, fallback: str) -> str:
    """The entry's own zone if it is a known one (a provider value is untrusted), else *fallback*."""
    try:
        ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError):
        return fallback
    return name


def compared(previous: PreviousInterval, start: date | datetime | None, end: date | datetime | None,
             configured_timezone: str | None) -> Comparison:
    """9.11.1: the zone and the rows (label, before, after) of a change, in the entry's own time zone.

    An all-day entry is compared by its day; a timed one by start and end.
    """
    fallback = configured_timezone or "UTC"
    zone = _zone(previous.timezone, fallback) if previous.timezone else fallback

    def shown(value: date | datetime | None) -> str:
        if isinstance(value, datetime):
            return format_datetime_local(value, zone)
        return day(value) if value is not None else "—"

    if not isinstance(previous.start, datetime) or not isinstance(start, datetime):
        return zone, ((tr("Tag"), shown(previous.start), shown(start)),)
    return zone, ((tr("Beginn"), shown(previous.start), shown(start)), (tr("Ende"), shown(previous.end), shown(end)))


def affected(previous: PreviousInterval, title: str, configured_timezone: str | None) -> tuple[str, str, bool]:
    """9.11.2: what a cancellation affects – the entry's title, its time in its own zone, one series instance."""
    zone, rows = compared(previous, previous.start, previous.end, configured_timezone)
    when = " – ".join(before for _label, before, _after in rows)
    return previous.title or title, f"{when} ({zone})", previous.series_instance


__all__ = ["Comparison", "affected", "candidate_label", "change_parts", "compared"]
