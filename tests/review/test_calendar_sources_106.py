"""10.6.1 (Planung 10.6, AP 42b): separate results per bound calendar (cases K05 and K07), simulated services."""
from __future__ import annotations

import threading
from datetime import UTC, date, datetime

import pytest

from mailhelp.external.contracts import (
    AuthenticationError,
    CalendarAccessError,
    CalendarOverlapEvent,
    SeriesUnresolved,
    TargetPending,
    WindowRead,
)
from mailhelp.external.pending_target import PendingTarget
from mailhelp.proposals.target_profiles import UnavailableWriter
from mailhelp.review.calendar_period import period
from mailhelp.review.calendar_sources import CalendarBinding, CalendarSources
from mailhelp.web.calendar_day_site import bound_calendar
from tests.fakes.log_fakes import RecordingLogger

ZONE = "Europe/Berlin"
NOW = datetime(2026, 12, 25, 12, tzinfo=UTC)
WEEK = period("week", date(2026, 12, 31), ZONE)
MONTH = period("month", date(2026, 8, 1), ZONE)


def event(ident, summary="Termin", **fields):
    return CalendarOverlapEvent.model_validate({
        "id": ident, "summary": summary, "start": {"dateTime": "2026-12-30T10:00:00+01:00"},
        "end": {"dateTime": "2026-12-30T11:00:00+01:00"}, **fields})


class Calendar:
    """A calendar that can only be read; anything else fails the test."""

    role = "calendar"
    binding = ""
    service = "google_calendar"

    def __init__(self, *events, error=None, account="anna", target="primary", busy_only=False, wait=None):
        self.answer = WindowRead(events, error, busy_only)
        self.account, self.target, self.wait = account, target, wait
        self.windows, self.accounts = [], 0

    def read_window(self, start, end):
        self.windows.append((start, end))
        if self.wait is not None:
            self.wait.wait(5)
        return self.answer

    def account_binding(self):
        self.accounts += 1
        if isinstance(self.account, Exception):
            raise self.account
        return self.account


def sources(writers, logger=None, **options):
    slots = {("google_calendar" if number == 1 else f"google_calendar:{number}"): writer
             for number, writer in writers.items()}
    return CalendarSources(bound_calendar(lambda: slots), lambda: NOW, logger, **options), slots


def test_k05_each_calendar_reports_for_itself():
    full = Calendar(*(event(f"a{number}") for number in range(51)), target="a")
    broken = Calendar(event("b1"), error=TimeoutError("geheime Antwort"), target="b")
    logger = RecordingLogger()
    service, _slots = sources({1: full, 2: broken, 3: PendingTarget("calendar", "", 3)}, logger)
    a, b, c = service.read([1, 2, 3], WEEK)
    assert (a.status, len(a.items), a.reason, a.checked_at) == ("complete", 51, "", NOW)
    assert (b.status, [item.key for item in b.items], b.reason) == ("incomplete", ["b1"], "partial")
    assert (c.status, c.reason, c.items) == ("no_calendar", "no_target", ())
    assert (("WARNING", "calendar", "calendar_window_incomplete"),
            {"profile": 2, "error": "TimeoutError"}) in logger.events
    assert "geheime" not in str(logger.events)
    # Reading again resolves the notice.
    broken.answer = WindowRead((event("b1"), event("b2")))
    assert service.read([2], WEEK)[0].status == "complete"


def test_an_empty_calendar_differs_from_an_unreadable_one():
    service, _slots = sources({1: Calendar(target="a"), 2: Calendar(error=OSError(), target="b")})
    empty, failed = service.read([1, 2], WEEK)
    assert (empty.status, empty.items) == ("complete", ())
    assert (failed.status, failed.items, failed.reason) == ("unreachable", (), "failed")


def test_two_profiles_with_the_same_calendar_share_one_read_even_for_42_days():
    shared, copy = Calendar(event("x")), Calendar(event("x"))
    other = Calendar(account="berta")
    service, _slots = sources({1: shared, 2: copy, 3: other})
    results = service.read([1, 2, 3, 2], MONTH)
    assert [result.profiles for result in results] == [(1, 2), (3,)]
    assert results[0].items[0].profiles == (1, 2)
    assert len(shared.windows) + len(copy.windows) + len(other.windows) == 2 and len(MONTH.days) == 42
    assert shared.windows == [(MONTH.lower, MONTH.upper)]
    # The account behind a connection is asked only once, and never for a calendar of its own.
    service.read([1, 2, 3], WEEK)
    assert shared.accounts == copy.accounts == other.accounts == 1
    single = Calendar(target="allein")
    sources({1: single})[0].read([1], WEEK)
    assert single.accounts == 0


def test_an_unknown_account_is_read_on_its_own():
    logger = RecordingLogger()
    service, _slots = sources({1: Calendar(account=OSError("offline")), 2: Calendar(event("x"))}, logger)
    results = service.read([1, 2], WEEK)
    assert [result.profiles for result in results] == [(1,), (2,)]
    assert logger.events[0] == (("WARNING", "calendar", "calendar_account_unknown"),
                                {"profile": 1, "error": "OSError"})


def test_a_slow_calendar_does_not_hide_the_others():
    release = threading.Event()
    slow = Calendar(event("spaet"), target="b", wait=release)
    service, _slots = sources({1: Calendar(event("a"), target="a"), 2: slow}, deadline=0.3)
    try:
        fast, late = service.read([1, 2], WEEK)
    finally:
        release.set()
    assert (fast.status, len(fast.items)) == ("complete", 1)
    assert (late.status, late.items, late.reason) == ("unreachable", (), "timeout")


@pytest.mark.parametrize("error", [AuthenticationError("x"), CalendarAccessError("x", "forbidden")])
def test_without_permission_nothing_of_the_calendar_is_shown(error):
    service, _slots = sources({1: Calendar(event("schon gelesen"), error=error)})
    (result,) = service.read([1], WEEK)
    assert (result.status, result.reason, result.items) == ("unreachable", "forbidden", ())


def test_a_target_that_became_pending_and_an_unresolved_series_are_named():
    service, _slots = sources({1: Calendar(error=TargetPending("x"), target="a"),
                               2: Calendar(error=SeriesUnresolved("x"), target="b")})
    pending, series = service.read([1, 2], WEEK)
    assert (pending.status, pending.reason) == ("no_calendar", "no_target")
    assert (series.status, series.reason, series.items) == ("incomplete", "series", ())


def test_one_unreadable_entry_makes_the_answer_incomplete():
    broken = event("kaputt").model_copy(update={"start": {}})
    service, _slots = sources({1: Calendar(event("a"), broken)})
    (result,) = service.read([1], WEEK)
    assert (result.status, result.reason, [item.key for item in result.items]) == ("incomplete", "partial", ["a"])


def test_private_and_busy_only_entries_keep_no_details_but_stay_known_internally():
    private = event("p1", "Geheim", visibility="private", location="Klinik")
    service, _slots = sources({1: Calendar(private, event("offen"), target="a"),
                               2: Calendar(event("b1", "Titel", own=True), busy_only=True, target="b")})
    first, second = service.read([1, 2], WEEK)
    assert first.hidden == {"p1"} and second.hidden == {"b1"}
    assert [item.busy_only for item in first.items] == [True, False] and second.items[0].busy_only
    for text in ("Geheim", "Klinik", "p1", "b1", "Titel"):
        assert text not in repr((first, second))


def test_k07_a_late_answer_of_an_exchanged_calendar_is_dropped():
    old, new = Calendar(event("alt")), Calendar(event("neu"))
    service, slots = sources({1: old})
    reading = old.read_window

    def exchange(start, end):
        slots["google_calendar"] = new
        return reading(start, end)
    old.read_window = exchange
    (result,) = service.read([1], WEEK)
    assert (result.status, result.reason, result.items) == ("unreachable", "changed", ())
    assert [item.key for item in service.read([1], WEEK)[0].items] == ["neu"]


def test_bindings_name_why_a_target_cannot_be_read():
    resolve = bound_calendar(lambda: {
        "google_calendar:2": UnavailableWriter("calendar", "x", 2), "google_calendar:3": object(),
        "google_calendar:4": type("Datei", (), {"role": "calendar"})()})
    assert [resolve(number).missing for number in (1, 2, 3, 4)] == [
        "no_target", "disconnected", "unreadable", "unreadable"]
    service = CalendarSources(resolve, lambda: NOW)
    assert [(item.status, item.reason) for item in service.read([4, 2], WEEK)] == [
        ("no_calendar", "disconnected"), ("no_calendar", "unreadable")]
    calendar = Calendar()
    assert bound_calendar(lambda: {"google_calendar": calendar})(1) == CalendarBinding(
        1, "google", "primary", calendar)
