"""10.7.4 (Planung 10.7, AP 50): what a search asks for – from an address, a form or a saved search.

All three are read by ``parse``, so a saved search has no more rights than an address typed by hand. What a session
does not have – an area, a mailbox – is named as a problem and nothing is searched; the search never becomes wider.
A relative period such as "next seven days" is worked out anew for the day of the request, a fixed one never changes.
"""
from __future__ import annotations

import calendar
from collections.abc import Mapping
from dataclasses import dataclass, replace
from datetime import date, timedelta
from typing import Any
from urllib.parse import urlencode

from ..i18n import msg, tr
from ..i18n.formatting import day

PATH = "/suche"
MAX_QUERY = 200
FIXED = "fest"
# Relative periods: days before and after today; the week and the month end with the calendar.
PERIODS = {"heute": msg("Heute"), "naechste-7": msg("Nächste sieben Tage"), "naechste-30": msg("Nächste 30 Tage"),
           "woche": msg("Diese Woche"), "monat": msg("Dieser Monat"), "letzte-7": msg("Letzte sieben Tage"),
           "letzte-30": msg("Letzte 30 Tage")}
_DAYS = {"heute": (0, 0), "naechste-7": (0, 6), "naechste-30": (0, 29), "letzte-7": (6, 0), "letzte-30": (29, 0)}
SORTS = {"": msg("Relevanz"), "neueste": msg("Neueste zuerst"), "aelteste": msg("Älteste zuerst")}
FIELDS = ("q", "bereich", "postfach", "sortierung", "zeitraum", "von", "bis")


@dataclass(frozen=True)
class Query:
    q: str = ""
    area: str = ""
    mailbox: int | None = None
    sort: str = ""
    # A name of PERIODS, FIXED with one or both days, or empty.
    period: str = ""
    first: date | None = None
    last: date | None = None
    after: str = ""
    # Why nothing was searched.
    problem: str = ""

    def values(self) -> dict[str, str]:
        """The search as the fields of its form; a relative period keeps its name, never its days."""
        fixed = self.period == FIXED
        return {"q": self.q, "bereich": self.area, "postfach": str(self.mailbox or ""), "sortierung": self.sort,
                "zeitraum": self.period, "von": self.first.isoformat() if fixed and self.first else "",
                "bis": self.last.isoformat() if fixed and self.last else ""}

    def address(self, **changes: Any) -> str:
        """The address of this search with other values; a changed search starts at its first hit."""
        new = replace(self, **{"after": "", **changes})
        fields = {**new.values(), "nach": new.after}
        return f"{PATH}?{urlencode({name: value for name, value in fields.items() if value})}"

    def holds(self, first: date | None, last: date | None) -> bool:
        """Whether something from *first* to *last* touches the period; without a day it is in none."""
        if not self.period:
            return True
        return (first is not None and last is not None and (self.last is None or first <= self.last)
                and (self.first is None or last >= self.first))


def span(period: str, today: date) -> tuple[date, date]:
    """The days of a relative period, seen from *today*."""
    if period == "woche":
        first = today - timedelta(days=today.weekday())
        return first, first + timedelta(days=6)
    if period == "monat":
        return today.replace(day=1), today.replace(day=calendar.monthrange(today.year, today.month)[1])
    before, after = _DAYS[period]
    return today - timedelta(days=before), today + timedelta(days=after)


def _day(raw: str) -> date | None:
    return date.fromisoformat(raw) if raw else None


def parse(values: Mapping[str, str], areas: Mapping[str, str], mailboxes: Mapping[int, str], today: date) -> Query:
    """The checked search; *areas* and *mailboxes* are those of this session right now."""
    raw = {name: values.get(name, "").strip() for name in (*FIELDS, "nach")}
    query = Query(raw["q"][:MAX_QUERY], after=raw["nach"])

    def refuse(problem: str) -> Query:
        return replace(query, problem=problem)

    if raw["bereich"] and raw["bereich"] not in areas:
        return refuse(tr("Diesen Bereich gibt es für dich nicht. Es wurde nichts durchsucht."))
    known = {str(number): number for number in mailboxes}
    if raw["postfach"] and raw["postfach"] not in known:
        return refuse(tr("Auf dieses Postfach hast du keinen Zugriff mehr. Es wurde nichts durchsucht."))
    if raw["sortierung"] not in SORTS:
        return refuse(tr("Diese Sortierung gibt es nicht. Es wurde nichts durchsucht."))
    query = replace(query, area=raw["bereich"], mailbox=known.get(raw["postfach"]), sort=raw["sortierung"])
    period = raw["zeitraum"] or (FIXED if raw["von"] or raw["bis"] else "")
    if period in PERIODS:
        first, last = span(period, today)
        query = replace(query, period=period, first=first, last=last)
    elif period == FIXED:
        try:
            start, end = _day(raw["von"]), _day(raw["bis"])
        except ValueError:
            return refuse(tr("Das Datum ist ungültig."))
        if start is None and end is None:
            return refuse(tr("Bitte für einen festen Zeitraum mindestens ein Datum angeben."))
        if start is not None and end is not None and start > end:
            return refuse(tr("Der Zeitraum endet vor seinem Beginn."))
        query = replace(query, period=period, first=start, last=end)
    elif period:
        return refuse(tr("Diesen Zeitraum gibt es nicht. Es wurde nichts durchsucht."))
    if query.period and query.area == "settings":
        return refuse(tr("Einstellungen haben kein Datum. Bitte ohne Zeitraum suchen."))
    return query


def days_text(query: Query) -> str:
    """The days a search covers right now."""
    if query.first is None:
        return tr("bis {last}", last=day(query.last)) if query.last is not None else ""
    if query.last is None:
        return tr("ab {first}", first=day(query.first))
    if query.first == query.last:
        return day(query.first)
    return tr("{first} bis {last}", first=day(query.first), last=day(query.last))


__all__ = ["FIELDS", "FIXED", "MAX_QUERY", "PATH", "PERIODS", "SORTS", "Query", "days_text", "parse", "span"]
