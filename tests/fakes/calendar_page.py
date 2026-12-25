"""Simulated calendars and page helpers for the calendar tests of 10.6 (synthetic data only)."""
from __future__ import annotations

import re
from datetime import UTC, datetime
from html import unescape

from mailhelp.external.contracts import CalendarOverlapEvent, WindowRead
from mailhelp.review.calendar_sources import CalendarBinding

NOW = datetime(2026, 12, 29, 9, tzinfo=UTC)
OFFERED = {1: "Familie", 2: "Arbeit"}


def event(ident, start="2026-12-30T09:00:00+01:00", end="2026-12-30T10:00:00+01:00", summary="Termin", **fields):
    def point(value):
        return {"date": value} if len(value) == 10 else {"dateTime": value}
    return CalendarOverlapEvent.model_validate({"id": ident, "summary": summary, "start": point(start),
                                                "end": point(end), **fields})


class Calendar:
    """Can only be read; any other call fails the test."""

    def __init__(self, *events, error=None):
        self.answer, self.windows, self.asked = WindowRead(events, error), [], []
        # Entries found by their id only, outside the window (10.6.5).
        self.elsewhere = {}

    def read_window(self, start, end):
        self.windows.append((start, end))
        return self.answer

    def existing_event(self, event_id):
        self.asked.append(event_id)
        found = self.elsewhere.get(event_id)
        if isinstance(found, Exception):
            raise found
        return found

    def account_binding(self):
        return "anna"


def attach(web, **calendars):
    """Calendars by target profile (``p1``, ``p2``)."""
    bound = {int(name[1:]): CalendarBinding(int(name[1:]), "google", f"ziel{name[1:]}", item)
             for name, item in calendars.items()}
    web.site.clock = lambda: NOW
    web.site.calendar.resolve = lambda number: bound.get(number, CalendarBinding(number, missing="no_target"))
    web.site.calendar.offered = lambda: {number: OFFERED[number] for number in sorted(bound)}
    return bound


def get(web, address="/kalender"):
    response = web.browser.request("GET", address)
    return response, unescape(response.body.decode())


def store(web, *items):
    for item in items:
        web.dialog.persist(item)
    web.site.refresh_overview(force=True)


def section(html, day):
    return re.search(rf'id="tag-{day}".*?</section>', html, re.S).group(0)
