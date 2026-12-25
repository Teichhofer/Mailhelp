"""10.6.0 (Planung 10.6, AP 42a): week and month as local days, without network (cases K01–K04)."""
from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

import pytest

from mailhelp.external.contracts import CalendarOverlapEvent
from mailhelp.review.calendar_day import Interval
from mailhelp.review.calendar_period import (
    CalendarItem,
    count,
    item_of,
    layout_days,
    offset_label,
    offsets,
    period,
    step,
)

ZONE = "Europe/Berlin"


def event(ident, start, end, **fields) -> CalendarOverlapEvent:
    def point(value):
        return {"date": value} if len(value) == 10 else {"dateTime": value}
    return CalendarOverlapEvent.model_validate({"id": ident, "summary": "Termin", "start": point(start),
                                                "end": point(end), **fields})


def item(ident, start, end, **fields) -> CalendarItem:
    return item_of(event(ident, start, end, **fields), ZONE, key=ident)


def test_k01_new_year_belongs_to_iso_week_53_of_the_old_year():
    week = period("week", date(2027, 1, 1), ZONE)
    assert week.iso_week == (2026, 53)
    assert (week.days[0], week.days[-1], len(week.days)) == (date(2026, 12, 28), date(2027, 1, 3), 7)
    assert not any(week.outside(day) for day in week.days)
    month = period("month", date(2027, 1, 1), ZONE)
    assert month.anchor == date(2027, 1, 1) and month.days[0] == date(2026, 12, 28)
    assert month.outside(date(2026, 12, 31)) and not month.outside(date(2027, 1, 1))
    # The same month of another year is outside too.
    assert month.outside(date(2026, 1, 1))


@pytest.mark.parametrize(("anchor", "days"), [
    (date(2027, 2, 10), 28), (date(2028, 2, 29), 35), (date(2026, 8, 31), 42)])
def test_k02_a_month_shows_complete_weeks(anchor, days):
    month = period("month", anchor, ZONE)
    assert len(month.days) == days and anchor in month.days
    assert month.days[0].weekday() == 0 and month.days[-1].weekday() == 6
    assert len(month.weeks) == days // 7 and all(len(week) == 7 for week in month.weeks)


def test_k03_days_of_the_time_change_and_both_half_past_twos():
    spring, autumn = period("week", date(2026, 3, 29), ZONE), period("week", date(2026, 10, 25), ZONE)
    assert spring.upper - spring.lower == timedelta(days=7, hours=-1)
    assert autumn.upper - autumn.lower == timedelta(days=7, hours=1)
    assert spring.lower == datetime(2026, 3, 22, 23, tzinfo=UTC)
    assert spring.upper == datetime(2026, 3, 29, 22, tzinfo=UTC)
    assert offsets(date(2026, 3, 29), ZONE) == ("UTC+01:00", "UTC+02:00")
    assert offsets(date(2026, 10, 25), ZONE) == ("UTC+02:00", "UTC+01:00")
    later = item("a", "2026-10-25T02:30:00+01:00", "2026-10-25T02:45:00+01:00")
    first = item("b", "2026-10-25T02:30:00+02:00", "2026-10-25T02:45:00+02:00")
    shown = layout_days([later, first], autumn)[date(2026, 10, 25)]
    assert [segment.item.key for segment in shown] == ["b", "a"]
    assert [offset_label(segment.item.span.start, ZONE) for segment in shown] == ["UTC+02:00", "UTC+01:00"]


def test_k04_an_entry_over_several_days_counts_once():
    allday = item("frei", "2026-12-29", "2027-01-01")
    late = item("spaet", "2026-12-30T23:00:00+01:00", "2026-12-31T00:00:00+01:00")
    days = layout_days([late, allday], period("week", date(2026, 12, 31), ZONE))
    touched = {day: [segment.item.key for segment in segments] for day, segments in days.items() if segments}
    assert touched == {date(2026, 12, 29): ["frei"], date(2026, 12, 30): ["frei", "spaet"],
                       date(2026, 12, 31): ["frei"]}
    assert count(days) == 2
    marks = [(segment.before, segment.after) for segments in days.values() for segment in segments
             if segment.item.key == "frei"]
    assert marks == [(False, True), (True, True), (True, False)]


def test_a_timed_entry_over_midnight_is_continued_and_a_zero_length_one_belongs_to_its_start():
    night = item("nacht", "2026-12-30T22:00:00+01:00", "2026-12-31T06:00:00+01:00")
    instant = item("punkt", "2026-12-31T00:00:00+01:00", "2026-12-31T00:00:00+01:00")
    days = layout_days([night, instant], period("month", date(2026, 12, 1), ZONE))
    assert [(s.item.key, s.before, s.after) for s in days[date(2026, 12, 30)]] == [("nacht", False, True)]
    assert [(s.item.key, s.before, s.after) for s in days[date(2026, 12, 31)]] == [
        ("nacht", True, False), ("punkt", False, False)]


def test_two_entries_without_identity_at_the_same_time_count_twice():
    span = Interval(first=date(2026, 12, 30), last=date(2026, 12, 30))
    days = layout_days([CalendarItem(span, busy_only=True), CalendarItem(span, busy_only=True)],
                       period("week", date(2026, 12, 30), ZONE))
    assert count(days) == 2


@pytest.mark.parametrize("visibility", ["private", "confidential"])
def test_a_private_entry_of_someone_else_keeps_only_its_times(visibility):
    secret = item("geheime-id", "2026-12-30T10:00:00+01:00", "2026-12-30T11:00:00+01:00", summary="Geheimtitel",
                  location="Geheimort", htmlLink="https://kalender.example/geheim", visibility=visibility)
    assert secret.busy_only and "eheim" not in repr(secret)
    assert (secret.key, secret.title, secret.location, secret.href) == ("", "", None, "")
    own = item("meine", "2026-12-30", "2026-12-31", summary=" Arzt ", visibility=visibility, own=True)
    assert own.title == "Arzt" and own.key == "meine" and not own.busy_only
    # The internal key never appears in a printed or logged item.
    assert "meine" not in repr(own)


def test_a_calendar_with_busy_rights_only_shows_no_details_at_all():
    entry = item_of(event("x", "2026-12-30", "2026-12-31", summary="Titel", own=True), ZONE, key="x", profiles=(2,),
                    busy_only=True)
    assert entry == CalendarItem(entry.span, busy_only=True, profiles=(2,))


@pytest.mark.parametrize("start", [{}, {"date": "kein Datum"}, {"dateTime": "2026-12-30T10:00:00+01:00"}])
def test_an_entry_without_usable_times_is_refused(start):
    broken = event("x", "2026-12-30", "2026-12-31").model_copy(update={"start": start, "end": {}})
    with pytest.raises(ValueError):
        item_of(broken, ZONE, key="x")


@pytest.mark.parametrize(("view", "anchor", "zone", "reason"), [
    ("jahr", date(2026, 1, 1), ZONE, "view"), ("week", date(1, 1, 1), ZONE, "date"),
    ("month", date(9999, 12, 31), ZONE, "date"), ("week", date(2026, 1, 1), "Mond/Krater", "zone")])
def test_an_invalid_period_is_refused(view, anchor, zone, reason):
    with pytest.raises(ValueError, match=reason):
        period(view, anchor, zone)


def test_steps_keep_the_day_where_the_month_has_it():
    january = period("month", date(2027, 1, 31), ZONE)
    assert step(january, 1) == date(2027, 2, 28) and step(january, -1) == date(2026, 12, 31)
    assert step(period("month", date(2028, 1, 31), ZONE), 1) == date(2028, 2, 29)
    week = period("week", date(2026, 12, 31), ZONE)
    assert step(week, 1) == date(2027, 1, 7) and step(week, -1) == date(2026, 12, 24)
    assert step(period("week", date(2199, 12, 31), ZONE), 1) is None
    assert step(period("month", date(1971, 1, 1), ZONE), -1) is None
