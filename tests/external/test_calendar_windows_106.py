"""10.6.1 (Planung 10.6, AP 42b): complete and incomplete window reads of the three calendar adapters."""
from __future__ import annotations

from datetime import UTC, date, datetime

import httpx
import pytest

from mailhelp.external.caldav import CalDavCalendar
from mailhelp.external.contracts import (
    MATCHER_EXCLUDED,
    CalendarAccessError,
    CalendarOverlapEvent,
    SeriesUnresolved,
)
from mailhelp.external.icalendar_data import event_instances, parse_calendar
from mailhelp.external.microsoft import GRAPH, OutlookCalendar
from mailhelp.llm.adapter import RetryableError
from mailhelp.proposals.integrations import HttpWriter
from tests.fakes.dav_fakes import COLLECTION, FakeDav

START, END = datetime(2026, 12, 27, 23, tzinfo=UTC), datetime(2027, 1, 3, 23, tzinfo=UTC)


def google(*pages, calls=None):
    """Google Calendar answering with the given pages one after another."""
    answers = iter(pages)

    def handler(request):
        if calls is not None:
            calls.append(dict(request.url.params))
        page = next(answers)
        return page if isinstance(page, httpx.Response) else httpx.Response(200, json=page)
    return HttpWriter(service="google_calendar", token="tok", target="primary", calendar_timezone="Europe/Berlin",
                      transport=httpx.MockTransport(handler))


def entry(ident, **extra):
    return {"id": ident, "summary": ident, "start": {"dateTime": "2026-12-30T10:00:00+01:00"},
            "end": {"dateTime": "2026-12-30T11:00:00+01:00"}, **extra}


def ids(answer):
    return [event.id for event in answer.events]


# --- Google -------------------------------------------------------------------


def test_google_reads_51_entries_from_two_pages():
    calls = []
    first = {"items": [entry(f"e{number}") for number in range(50)], "nextPageToken": "zwei"}
    answer = google(first, {"items": [entry("e50")]}, calls=calls).read_window(START, END)
    assert len(answer.events) == 51 and answer.error is None and not answer.busy_only
    assert [call.get("pageToken") for call in calls] == [None, "zwei"]
    assert calls[0]["timeMin"] == START.isoformat() and calls[0]["singleEvents"] == "true"


def test_google_keeps_the_first_page_and_names_the_failure_of_the_second():
    pages = {"items": [entry("a")], "nextPageToken": "zwei"}, httpx.Response(500)
    answer = google(*pages).read_window(START, END)
    assert ids(answer) == ["a"] and isinstance(answer.error, RetryableError)


@pytest.mark.parametrize("pages", [
    ({"items": "x"},), ({"items": [], "nextPageToken": 7},), ([1],),
    ({"items": [], "nextPageToken": "a"}, {"items": [], "nextPageToken": "a"})])
def test_google_never_reports_a_malformed_answer_as_complete(pages):
    # Regression: the strict window read ended silently here and looked like an empty calendar.
    with pytest.raises(ValueError, match="ungültige Antwort"):
        google(*pages).fetch_events_in_window(START, END, strict=True)
    assert isinstance(google(*pages).read_window(START, END).error, ValueError)


def test_google_moved_instance_keeps_its_original_start_and_cancelled_ones_are_left_out():
    moved = entry("serie_1", recurringEventId="serie", iCalUID="uid@example.test",
                  originalStartTime={"dateTime": "2026-12-29T09:00:00+01:00"})
    answer = google({"items": [moved, {"id": "serie_2", "status": "cancelled"}]}).read_window(START, END)
    (event,) = answer.events
    assert answer.error is None and event.uid == "uid@example.test" and event.recurringEventId == "serie"
    assert event.originalStartTime == {"dateTime": "2026-12-29T09:00:00+01:00"}
    assert "uid" in MATCHER_EXCLUDED


def test_google_names_a_calendar_that_only_grants_busy_times():
    answer = google({"accessRole": "freeBusyReader", "items": [entry("a")], "nextPageToken": "b"},
                    {"items": []}).read_window(START, END)
    assert answer.busy_only and ids(answer) == ["a"]


def test_google_strict_reads_stay_fresh_and_fill_the_cache():
    writer = google({"items": [entry("a")]}, {"items": [entry("b")]})
    assert [item.id for item in writer.fetch_events_in_window(START, END, strict=True)] == ["a"]
    assert [item.id for item in writer.fetch_events_in_window(START, END)] == ["a"]
    assert [item.id for item in writer.fetch_events_in_window(START, END, strict=True)] == ["b"]


def test_a_refused_calendar_is_named():
    answer = google(httpx.Response(404, json={})).read_window(START, END)
    assert isinstance(answer.error, CalendarAccessError) and answer.events == ()


# --- Outlook ------------------------------------------------------------------


class Token:
    def access_token(self):
        return "graph-token"

    def invalidate(self):
        return None


def outlook_entry(ident, **extra):
    return {"id": ident, "subject": ident, "start": {"dateTime": "2026-12-31T10:00:00.0000000"},
            "end": {"dateTime": "2026-12-31T11:00:00.0000000"}, **extra}


def test_outlook_reads_all_pages_with_series_identity_and_visibility():
    requests = []
    second = f"{GRAPH}/me/calendar/calendarView?skip=1"

    def graph(request):
        requests.append(request)
        if "skip" in str(request.url):
            return httpx.Response(200, json={"value": [
                outlook_entry("ganz", isAllDay=True, start={"dateTime": "2026-12-31T00:00:00"},
                              end={"dateTime": "2027-01-01T00:00:00"}),
                outlook_entry("fremd", sensitivity="private", isOrganizer=False)]})
        return httpx.Response(200, json={"@odata.nextLink": second, "value": [
            outlook_entry("vorkommen", seriesMasterId="serie", originalStart="2026-12-30T08:00:00Z", iCalUId="uid"),
            outlook_entry("weg", isCancelled=True), outlook_entry("einzeln", originalStart="2026-12-31T10:00:00Z")]})

    writer = OutlookCalendar(Token(), "default", transport=httpx.MockTransport(graph))
    answer = writer.read_window(START, END)
    assert ids(answer) == ["vorkommen", "einzeln", "ganz", "fremd"] and answer.error is None
    moved, single, whole, foreign = answer.events
    assert (moved.recurringEventId, moved.uid) == ("serie", "uid")
    assert moved.originalStartTime == {"dateTime": "2026-12-30T08:00:00Z"}
    assert single.originalStartTime is None and single.recurringEventId is None
    assert whole.start == {"date": "2026-12-31"}
    assert (foreign.visibility, foreign.own) == ("private", False)
    assert "seriesMasterId" in requests[0].url.params["$select"]
    # The duplicate check before a write keeps its request and sees no series fields.
    checked = writer.fetch_events_in_window(START, END, strict=True)
    assert "seriesMasterId" not in requests[-2].url.params["$select"]
    assert all(item.recurringEventId is None and item.uid is None for item in checked)


def test_outlook_keeps_the_first_page_when_the_second_fails():
    def graph(request):
        if "skip" in str(request.url):
            return httpx.Response(503)
        return httpx.Response(200, json={"value": [outlook_entry("a")],
                                         "@odata.nextLink": f"{GRAPH}/me/calendar/calendarView?skip=1"})
    answer = OutlookCalendar(Token(), "default", transport=httpx.MockTransport(graph)).read_window(START, END)
    assert ids(answer) == ["a"] and isinstance(answer.error, RetryableError)


# --- CalDAV -------------------------------------------------------------------


def resource(*events: str) -> bytes:
    body = "".join(f"BEGIN:VEVENT\r\n{event}\r\nEND:VEVENT\r\n" for event in events)
    return f"BEGIN:VCALENDAR\r\nVERSION:2.0\r\n{body}END:VCALENDAR\r\n".encode()


def dav(**resources: bytes):
    server = FakeDav()
    server.resources = {COLLECTION + name + ".ics": data for name, data in resources.items()}
    return server, CalDavCalendar(COLLECTION, "anna", "app-password", transport=httpx.MockTransport(server),
                                  calendar_timezone="Europe/Berlin")


SINGLE = "UID:einzeln\r\nSUMMARY:Einzeln\r\nDTSTART:20261230T100000Z\r\nDTEND:20261230T110000Z"
FIRST = "UID:serie\r\nSUMMARY:Chor\r\nDTSTART:20261228T180000Z\r\nDTEND:20261228T190000Z"
MOVED = ("UID:serie\r\nSUMMARY:Chor\r\nRECURRENCE-ID:20261230T080000Z\r\nDTSTART:20261231T100000Z\r\n"
         "DURATION:PT1H30M")
GONE = "UID:serie\r\nSTATUS:CANCELLED\r\nRECURRENCE-ID:20270101T080000Z\r\nDTSTART:20270101T080000Z"


def test_caldav_reads_single_events_exceptions_and_leaves_cancelled_instances_out():
    server, writer = dav(einzeln=resource(SINGLE), serie=resource(FIRST, MOVED, GONE))
    answer = writer.read_window(START, END)
    assert answer.error is None
    series = COLLECTION + "serie.ics"
    assert ids(answer) == [COLLECTION + "einzeln.ics", series + "#2026-12-28T18:00:00+00:00",
                           series + "#2026-12-30T08:00:00+00:00"]
    single, first, moved = answer.events
    assert single.recurringEventId is None and single.originalStartTime is None and single.uid == "einzeln"
    assert first.originalStartTime == first.start and first.recurringEventId == series
    assert moved.start == {"dateTime": "2026-12-31T10:00:00+00:00"}
    assert moved.end == {"dateTime": "2026-12-31T11:30:00+00:00"}
    assert moved.originalStartTime == {"dateTime": "2026-12-30T08:00:00+00:00"} and moved.uid == "serie"
    (report,) = server.requests
    assert b'<c:expand start="20261227T230000Z" end="20270103T230000Z"/>' in report.content
    # The duplicate check asks without expansion and still leaves series out.
    assert [item.id for item in writer.fetch_events_in_window(START, END, strict=True)] == [
        COLLECTION + "einzeln.ics"]
    assert b"<c:calendar-data/>" in server.requests[-1].content


@pytest.mark.parametrize("rule", ["RRULE:FREQ=DAILY", "RDATE:20270101T100000Z"])
def test_caldav_reports_an_unexpanded_series_and_keeps_the_other_entries(rule):
    _server, writer = dav(serie=resource(FIRST + "\r\n" + rule), einzeln=resource(SINGLE))
    answer = writer.read_window(START, END)
    assert ids(answer) == [COLLECTION + "einzeln.ics"] and isinstance(answer.error, SeriesUnresolved)


@pytest.mark.parametrize(("lines", "end"), [
    ("DTSTART;VALUE=DATE:20261230\r\nDURATION:P2D", {"date": "2027-01-01"}),
    ("DTSTART;VALUE=DATE:20261230\r\nDURATION:P1W", {"date": "2027-01-06"}),
    ("DTSTART:20261230T100000Z\r\nDURATION:+PT90S", {"dateTime": "2026-12-30T10:01:30+00:00"}),
    ("DTSTART:20261230T100000Z", {"dateTime": "2026-12-30T10:00:00+00:00"})])
def test_caldav_ends_follow_duration_or_start(lines, end):
    found, complete = event_instances(parse_calendar(resource(lines)), "Europe/Berlin", "u")
    assert complete and found[0]["end"] == end and found[0]["uid"] is None


@pytest.mark.parametrize("lines", ["SUMMARY:ohne Beginn", "DTSTART:20261230T100000Z\r\nDURATION:lange",
                                   "DTSTART:kaputt", "DTSTART;VALUE=DATE:99991230\r\nDURATION:P9999W"])
def test_caldav_entries_without_usable_times_make_the_answer_incomplete(lines):
    assert event_instances(parse_calendar(resource(lines)), "Europe/Berlin", "u") == ([], False)


def test_a_resource_without_any_event_is_not_complete():
    assert event_instances(parse_calendar(resource()), "Europe/Berlin", "u") == ([], False)


def test_dates_only_windows_still_work_for_the_duplicate_check():
    _server, writer = dav(einzeln=resource(SINGLE))
    assert len(writer.fetch_events_in_window(date(2026, 12, 30), date(2026, 12, 31), strict=True)) == 1
    assert isinstance(writer.read_window(START, END).events[0], CalendarOverlapEvent)
