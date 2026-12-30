"""Which date texts of a summary are still a deadline (11.0.7).

The model lists every calendar date of a mail verbatim, also birth dates, dates of old events and
send times of quoted messages. The stored list stays complete; only what is shown as a deadline is
checked here. A text without a readable full date ("Freitag", "09.11.") stays, because dropping it
could hide a real deadline.
"""
from __future__ import annotations

import re
from collections.abc import Iterable
from datetime import date

from .german_dates import MONTH_PATTERN, MONTHS

_DAY = re.compile(
    r"(?i)(?<![\d.])(?:(\d{4})-(\d{2})-(\d{2})|(\d{1,2})\.(\d{1,2})\.(\d{4}|\d{2})|"
    rf"(\d{{1,2}})\.?\s+({MONTH_PATTERN})\s+(\d{{4}}))(?![\d.:-]?\d)")
# A clock time with seconds is the send time of a quoted message, not an agreed time.
_SEND_TIME = re.compile(r"\d{1,2}:\d{2}:\d{2}")


def _day(match: re.Match[str]) -> date | None:
    iso_year, iso_month, iso_day, day, month, year, named_day, name, named_year = match.groups()
    try:
        if iso_year:
            return date(int(iso_year), int(iso_month), int(iso_day))
        if name:
            return date(int(named_year), MONTHS[name.casefold()], int(named_day))
        return date(int(year) + (2000 if len(year) == 2 else 0), int(month), int(day))
    except ValueError:
        return None


def _open(entry: str, today: date) -> bool:
    days = [_day(match) for match in _DAY.finditer(entry)]
    if _SEND_TIME.search(entry):
        return any(day is not None and day > today for day in days)
    return not days or any(day is None or day >= today for day in days)


def open_deadlines(entries: Iterable[str], today: date | None) -> list[str]:
    """The *entries* that are not over on *today*, in their order; all of them if the day is unknown."""
    return [entry for entry in entries if today is None or _open(entry, today)]


__all__ = ["open_deadlines"]
