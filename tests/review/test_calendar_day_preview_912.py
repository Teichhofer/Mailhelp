"""9.12.0 (Planung 9.12, AP 36): the target calendar's day around a proposal, read before confirmation.

Acceptance: the change to and from summer time, all-day and overlapping entries are placed correctly; a read
error is reported explicitly; opening creates no entry. Synthetic events only.
"""
from __future__ import annotations

from datetime import UTC, date, datetime, time, timedelta

import pytest
from pydantic import ValidationError

from mailhelp.domain.proposal import Proposal
from mailhelp.external.contracts import CalendarOverlapEvent
from mailhelp.external.icalendar_data import event_summary, parse_calendar
from mailhelp.external.microsoft_calendar import OutlookCalendar
from mailhelp.review import calendar_day
from mailhelp.review.calendar_day import Interval, bounds, build, interval, placed, read
from mailhelp.web.calendar_day_site import render_day, when

ZONE = "Europe/Berlin"


def proposal(start="2026-10-21T19:00:00+02:00", end="2026-10-21T20:30:00+02:00", **fields) -> Proposal:
    return Proposal.model_validate({
        "id": "elternabend", "version": 1, "kind": "event", "responsibility": "user", "certainty": "certain",
        "classification": "new", "title": "Elternabend 4b", "description": "", "evidence": "Beleg",
        "source_mail_id": "0" * 23 + "1", "target": "Familie",
        "status": "needs_clarification" if fields.get("open_questions") else "pending_confirmation",
        "start": start, "end": end, **fields})


def event(ident, start, end, summary="Termin", **fields) -> CalendarOverlapEvent:
    def point(value):
        return {"date": value} if len(value) == 10 else {"dateTime": value}
    return CalendarOverlapEvent.model_validate({"id": ident, "summary": summary, "start": point(start),
                                                "end": point(end), **fields})


class Reader:
    """A calendar that can only be read; any other call fails the test."""

    def __init__(self, events=(), error: Exception | None = None):
        self.events, self.error, self.calls = list(events), error, []

    def fetch_events_in_window(self, start, end, *, strict=False):
        self.calls.append((start, end, strict))
        if self.error is not None:
            raise self.error
        return self.events

    def __getattr__(self, name):
        raise AssertionError(f"only reading is allowed, not {name}")


def test_acceptance_summer_time_starts_a_23_hour_day_and_a_skipped_time_is_not_moved_silently():
    lower, upper = bounds(date(2027, 3, 28), ZONE)
    assert upper - lower == timedelta(hours=23)
    reader = Reader([event("frueh", "2027-03-28T01:30:00+01:00", "2027-03-28T03:30:00+02:00", "Bereitschaft")])
    view = read(reader, proposal(), date(2027, 3, 28), ZONE, time(2, 30))
    assert view.gap and view.proposal is None and view.time_change
    assert view.offsets == ("UTC+01:00", "UTC+02:00")
    (entry,) = view.entries
    assert when(entry, view) == "01:30–03:30 Uhr"  # one real hour, shown in local clock time
    html = render_day(view)
    assert "wegen der Zeitumstellung nicht" in html and "UTC+01:00 → UTC+02:00" in html
    # The same clock time an hour later exists and is placed.
    later = read(reader, proposal(), date(2027, 3, 28), ZONE, time(3, 30))
    assert not later.gap and later.proposal is not None and when(later.proposal, later) == "03:30–05:00 Uhr"


def test_acceptance_winter_time_gives_a_25_hour_day_with_both_two_oclocks():
    lower, upper = bounds(date(2026, 10, 25), ZONE)
    assert upper - lower == timedelta(hours=25)
    first = event("erste", "2026-10-25T02:30:00+02:00", "2026-10-25T02:45:00+02:00", "Vor der Umstellung")
    second = event("zweite", "2026-10-25T02:30:00+01:00", "2026-10-25T02:45:00+01:00", "Nach der Umstellung")
    view = read(Reader([second, first]), proposal(), date(2026, 10, 25), ZONE)
    assert [entry.title for entry in view.entries] == ["Vor der Umstellung", "Nach der Umstellung"]
    assert view.offsets == ("UTC+02:00", "UTC+01:00") and not view.gap


def test_acceptance_all_day_entries_cover_their_days_come_first_and_never_clash():
    entries = [event("reise", "2026-10-20", "2026-10-23", "Klassenfahrt"),       # 20.–22.10.
               event("gestern", "2026-10-20", "2026-10-21", "Nur gestern"),       # exclusive end: not the 21st
               event("abend", "2026-10-21T18:00:00+02:00", "2026-10-21T19:30:00+02:00", "Chorprobe"),
               event("tag", "2026-10-21", "2026-10-21", "Ohne Ende")]             # an end not after the start
    view = read(Reader(entries), proposal(), date(2026, 10, 21), ZONE)
    assert [entry.title for entry in view.entries] == ["Klassenfahrt", "Ohne Ende", "Chorprobe"]
    assert [entry.overlaps for entry in view.entries] == [False, False, True]
    assert view.proposal is not None and view.proposal.overlaps
    html = render_day(view)
    assert html.index("Klassenfahrt") < html.index("Chorprobe") < html.index("Dieser Vorschlag")
    assert "ganztägig" in html and "1 Termin(e) überschneiden sich mit dem Vorschlag." in html
    assert "Überschneidet sich mit anderen Terminen" in html


def test_acceptance_overlaps_adjacent_entries_and_entries_over_midnight():
    entries = [event("davor", "2026-10-21T17:00:00+02:00", "2026-10-21T19:00:00+02:00", "Direkt davor"),
               event("nacht", "2026-10-20T22:00:00+02:00", "2026-10-21T01:00:00+02:00", "Nachtschicht"),
               event("spaet", "2026-10-21T20:00:00+02:00", "2026-10-22T02:00:00+02:00", "Spätschicht"),
               event("punkt", "2026-10-21T19:30:00+02:00", "2026-10-21T19:30:00+02:00", "Erinnerung"),
               event("mitternacht", "2026-10-21T23:00:00+02:00", "2026-10-22T00:00:00+02:00", "Bis Mitternacht"),
               event("morgen", "2026-10-22T00:00:00+02:00", "2026-10-22T01:00:00+02:00", "Morgen")]
    view = read(Reader(entries), proposal(), date(2026, 10, 21), ZONE)
    found = {entry.title: entry for entry in view.entries}
    assert "Morgen" not in found  # it starts at the next midnight
    assert not found["Direkt davor"].overlaps and found["Spätschicht"].overlaps and found["Erinnerung"].overlaps
    assert not found["Nachtschicht"].overlaps
    assert when(found["Nachtschicht"], view) == "ab Vortag 22:00–01:00 Uhr"
    assert when(found["Spätschicht"], view) == "20:00–02:00 Uhr bis Folgetag"
    assert when(found["Bis Mitternacht"], view) == "23:00–00:00 Uhr"
    assert when(found["Erinnerung"], view) == "19:30 Uhr"


def test_point_entries_clash_only_where_they_meet():
    def span(start, end):
        return Interval(start=datetime.fromisoformat(start).astimezone(UTC),
                        end=datetime.fromisoformat(end).astimezone(UTC))
    point = span("2026-10-21T19:00:00+02:00", "2026-10-21T19:00:00+02:00")
    assert calendar_day._overlap(point, point)
    assert calendar_day._overlap(point, span("2026-10-21T18:00:00+02:00", "2026-10-21T20:00:00+02:00"))
    assert not calendar_day._overlap(point, span("2026-10-21T18:00:00+02:00", "2026-10-21T19:00:00+02:00"))
    # A zero-length entry exactly at midnight belongs to the day it starts.
    view = read(Reader([event("null", "2026-10-21T00:00:00+02:00", "2026-10-21T00:00:00+02:00", "Null")]),
                proposal(), date(2026, 10, 21), ZONE)
    assert [entry.title for entry in view.entries] == ["Null"]


def test_acceptance_private_entries_of_others_appear_only_as_busy():
    entries = [event("fremd", "2026-10-21T10:00:00+02:00", "2026-10-21T11:00:00+02:00", "Arzttermin Kollegin",
                     location="Praxis Dr. Geheim", visibility="private"),
               event("vertraulich", "2026-10-21T12:00:00+02:00", "2026-10-21T13:00:00+02:00", "Personalgespräch",
                     visibility="confidential", organizer={"self": False}),
               event("eigen", "2026-10-21T14:00:00+02:00", "2026-10-21T15:00:00+02:00", "Eigener Privattermin",
                     visibility="private", organizer={"self": True}),
               event("offen", "2026-10-21T16:00:00+02:00", "2026-10-21T17:00:00+02:00", "",
                     location="Sporthalle", visibility="unbekannt")]
    view = read(Reader(entries), proposal(), date(2026, 10, 21), ZONE)
    html = render_day(view)
    assert "Arzttermin" not in html and "Geheim" not in html and "Personalgespräch" not in html
    assert html.count("Belegt") == 2 and "Eigener Privattermin" in html
    assert "ohne Titel" in html and "Sporthalle" in html
    assert entries[3].visibility is None


def test_acceptance_a_read_error_is_named_and_never_looks_like_a_free_day():
    failures = []
    reader = Reader(error=RuntimeError("Zeitüberschreitung"))
    view = read(reader, proposal(), date(2026, 10, 21), ZONE, failed=failures.append)
    html = render_day(view)
    assert view.error == "read_failed" and view.entries == () and view.proposal is None
    assert "konnte nicht gelesen werden" in html and "nicht, dass er frei ist" in html
    assert "noch nichts" not in html and [type(error) for error in failures] == [RuntimeError]
    missing = read(None, proposal(), date(2026, 10, 21), ZONE)
    assert missing.error == "no_calendar" and "kein Kalender verbunden" in render_day(missing)


def test_acceptance_opening_only_reads_the_local_day_strictly():
    reader = Reader()
    view = read(reader, proposal(), date(2027, 3, 28), ZONE)
    assert reader.calls == [(datetime(2027, 3, 27, 23, tzinfo=UTC), datetime(2027, 3, 28, 22, tzinfo=UTC), True)]
    assert "Im Kalender steht an diesem Tag noch nichts." in render_day(view)


def test_the_proposal_keeps_its_duration_when_previewed_on_another_day_or_time():
    timed, gap = placed(proposal(), date(2026, 11, 3), time(18, 0), ZONE)
    assert not gap and (timed.start, timed.end) == (datetime(2026, 11, 3, 17, tzinfo=UTC),
                                                    datetime(2026, 11, 3, 18, 30, tzinfo=UTC))
    same, _ = placed(proposal(), None, None, ZONE)
    assert same.start == datetime(2026, 10, 21, 17, tzinfo=UTC)
    open_end, _ = placed(proposal(end=None, open_questions=["Wie lange?"]), date(2026, 11, 3), None, ZONE)
    assert open_end.start == open_end.end == datetime(2026, 11, 3, 18, tzinfo=UTC)
    whole = proposal(start="2026-10-21", end="2026-10-23", all_day=True)
    assert placed(whole, None, None, ZONE)[0] == Interval(first=date(2026, 10, 21), last=date(2026, 10, 22))
    assert placed(whole, date(2026, 12, 1), None, ZONE)[0] == Interval(first=date(2026, 12, 1), last=date(2026, 12, 2))
    single = proposal(start="2026-10-21", end=None, all_day=True, open_questions=["Wie lange?"])
    assert placed(single, date(2026, 12, 1), None, ZONE)[0] == Interval(first=date(2026, 12, 1), last=date(2026, 12, 1))
    assert placed(proposal(start=None, end=None, open_questions=["Wann?"]), date(2026, 12, 1), None, ZONE) == (None, False)


def test_intervals_and_provider_boundaries():
    moment = datetime(2026, 10, 21, 19, tzinfo=UTC)
    assert interval(moment, moment - timedelta(hours=1)) == Interval(start=moment, end=moment)
    assert interval(date(2026, 10, 21), date(2026, 10, 20)) == Interval(first=date(2026, 10, 21),
                                                                         last=date(2026, 10, 21))
    # A boundary without an offset (CalDAV floating time) is read in the configured zone.
    assert calendar_day._point({"dateTime": "2026-10-21T19:00:00"}, ZONE) == datetime(2026, 10, 21, 17, tzinfo=UTC)
    view = build([], date(2026, 10, 21), ZONE, proposal(), None)
    assert view.proposal is None and view.offsets == ("UTC+02:00", "UTC+02:00") and not view.time_change
    assert calendar_day._offset(datetime(2026, 1, 1, tzinfo=UTC), "America/St_Johns") == "UTC-03:30"


def test_outlook_and_caldav_name_visibility_and_ownership():
    outlook = OutlookCalendar.__new__(OutlookCalendar)
    outlook.label = "Outlook"
    base = {"id": "o1", "subject": "Teamrunde", "start": {"dateTime": "2026-10-21T08:00:00.0000000"},
            "end": {"dateTime": "2026-10-21T09:00:00.0000000"}}
    assert (outlook._overlap({**base, "sensitivity": "private", "isOrganizer": False}).visibility,
            outlook._overlap({**base, "sensitivity": "private", "isOrganizer": False}).own) == ("private", False)
    assert outlook._overlap({**base, "sensitivity": "normal", "isOrganizer": True}).visibility == "default"
    assert outlook._overlap({**base, "sensitivity": "personal"}).visibility is None
    assert outlook._overlap(base).visibility is None
    ics = ("BEGIN:VCALENDAR\r\nVERSION:2.0\r\nBEGIN:VEVENT\r\nUID:x\r\nDTSTART:20261021T080000Z\r\n"
           "DTEND:20261021T090000Z\r\nSUMMARY:Sprechstunde\r\nCLASS:CONFIDENTIAL\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n")
    fields = event_summary(parse_calendar(ics.encode()), ZONE)
    assert fields["visibility"] == "confidential"
    parsed = CalendarOverlapEvent.model_validate({"id": "c1", **{k: v for k, v in fields.items() if k != "cancelled"}})
    assert parsed.visibility == "confidential" and parsed.own is None
    assert CalendarOverlapEvent.model_validate({"id": "g", "start": {"date": "2026-10-21"},
                                                "end": {"date": "2026-10-22"}, "own": "ja"}).own is None
    # Anything but a mapping is left to the field validation, which refuses it.
    with pytest.raises(ValidationError):
        CalendarOverlapEvent.model_validate(["kein", "Termin"])


@pytest.mark.parametrize("value", [None, "default", "public"])
def test_entries_without_a_hiding_visibility_show_their_title(value):
    view = read(Reader([event("x", "2026-10-21T08:00:00+02:00", "2026-10-21T09:00:00+02:00", "Sichtbar",
                              visibility=value)]), proposal(), date(2026, 10, 21), ZONE)
    assert "Sichtbar" in render_day(view)
