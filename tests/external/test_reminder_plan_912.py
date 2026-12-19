"""9.12.2 (Planung 9.12, AP 39): reminders by kind of event.

The lead follows the kind of event and the importance named in the mail, never shorter than the user's own
setting; an all-day event is reminded at 18:00 local time the evening before, also around the clock changes.
Reminders switched off stay off, the user's choice wins, and a change of an existing entry keeps its reminders,
so none appears twice. Synthetic data only.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import httpx
import pytest

from mailhelp.domain.proposal import Proposal, ReminderChoice
from mailhelp.external.http_writer import HttpWriter
from mailhelp.external.icalendar_data import parse_calendar, updated_event
from mailhelp.external.microsoft_calendar import OutlookCalendar
from mailhelp.external.reminders import (
    ALL_DAY_EVENING,
    ReminderPlan,
    event_kind,
    for_new_entry,
    plan,
    plan_payload,
    plan_text,
)
from mailhelp.i18n import Locale, use_locale
from tests.scenarios.web_scenario import proposal as make_proposal

BERLIN = ZoneInfo("Europe/Berlin")


def event(title="Vereinstreffen", **fields) -> Proposal:
    base = {"kind": "event", "title": title, "target": "primary",
            "start": datetime(2026, 7, 2, 19, 0, tzinfo=BERLIN), "end": datetime(2026, 7, 2, 21, 0, tzinfo=BERLIN)}
    base.update(fields)
    return make_proposal(3, "e", **base)


def all_day(day: date, **fields) -> Proposal:
    return event("Wandertag", all_day=True, start=day, end=day + timedelta(days=1), **fields)


@pytest.mark.parametrize(("title", "fields", "expected"), [
    ("Flug nach Lissabon", {}, (180, "travel", False)),
    ("Zahnarzt Kontrolle", {}, (60, "medical", False)),
    ("Termin", {"location": "Praxis Dr. Weber"}, (60, "medical", False)),
    ("Termin im Bürgerbüro", {}, (60, "office", False)),
    ("Elternabend 4b", {}, (30, "school", False)),
    ("Projektbesprechung", {"meeting_mode": "video"}, (10, "video", False)),
    ("Vereinstreffen", {}, (5, "setting", False)),
    # Important: twice the lead, at least an hour.
    ("Elternabend 4b", {"evidence": "Bitte unbedingt erscheinen."}, (60, "school", True)),
    ("Zahnarzt", {"description": "Wichtig: nüchtern kommen"}, (120, "medical", True)),
    ("Vereinstreffen", {"evidence": "Verbindliche Anmeldung, wichtig"}, (60, "setting", True)),
    # A word inside another word is no kind: "Umzug" is no train, "Laternenumzug" no travel.
    ("Laternenumzug", {}, (5, "setting", False)),
])
def test_acceptance_the_lead_follows_the_kind_and_the_importance(title, fields, expected):
    found = plan(event(title, **fields), True, 5)
    assert (found.minutes, found.kind, found.important) == expected and found.source == "suggested"


def test_the_users_own_setting_is_the_shortest_lead():
    assert plan(event("Elternabend 4b"), True, 45) == ReminderPlan(45, "suggested", "setting", False)
    assert plan(event("Flug nach Rom"), True, 45).minutes == 180
    assert event_kind(event("Vereinstreffen")) is None


@pytest.mark.parametrize("day", [date(2026, 3, 29), date(2026, 10, 25), date(2026, 7, 2)])
def test_acceptance_an_all_day_event_is_reminded_at_18_local_time_also_on_clock_changes(day):
    found = plan(all_day(day), True, 5)
    assert found == ReminderPlan(ALL_DAY_EVENING, "suggested", "all_day")
    midnight = datetime.combine(day, datetime.min.time(), BERLIN)
    moment = (midnight.astimezone(ZoneInfo("UTC")) - timedelta(minutes=found.minutes)).astimezone(BERLIN)
    assert (moment.date(), moment.hour, moment.minute) == (day - timedelta(days=1), 18, 0)
    assert plan_text(found, all_day=True) == "Erinnerung: am Vortag um 18:00 Uhr"


def test_switched_off_reminders_stay_off_and_the_users_choice_wins():
    assert plan(event("Flug"), False, 5) == ReminderPlan(None, "off")
    assert plan(all_day(date(2026, 7, 2)), False, 5) == ReminderPlan(None, "off")
    chosen = event("Flug", reminder=ReminderChoice(minutes=1440))
    assert plan(chosen, False, 5) == ReminderPlan(1440, "user", "user")
    removed = event("Flug", reminder=ReminderChoice())
    assert plan_payload(for_new_entry(removed, True, 5)) == {"useDefault": False, "overrides": []}
    assert plan_text(plan(removed, True, 5), all_day=False) == "Erinnerung: keine"
    assert plan_text(plan(chosen, True, 5), all_day=False) == "Erinnerung: 1440 Minuten vor Beginn (von dir gewählt)"


def test_a_change_or_cancellation_keeps_the_reminders_of_the_entry_and_a_task_has_none():
    change = event("Flug", target_event_id="alt", classification="change", time_changes=["x"])
    assert plan(change, True, 5) == ReminderPlan(None, "existing")
    assert plan_text(plan(change, True, 5), all_day=False) == "Erinnerung: bleibt wie im Kalender"
    cancel = event("Flug", is_cancellation=True, classification="cancellation", target_event_id="alt")
    assert plan(cancel, True, 5).source == "existing"
    assert plan(make_proposal(3, "t", title="Formular"), True, 5) is None
    assert plan_text(None, all_day=False) is None


def test_regression_a_change_created_anew_because_its_entry_is_gone_gets_the_reminder_of_a_new_entry():
    """Before the fix the body of the new entry carried no reminders, so Google's default applied instead."""
    writer = HttpWriter("google_calendar", "synthetic", "primary", calendar_timezone="Europe/Berlin",
                        transport=httpx.MockTransport(lambda request: httpx.Response(500)))
    change = event("Flug nach Rom", target_event_id="weg", classification="change", time_changes=["x"],
                   explicit_create_fallback_confirmed=True)
    assert writer._calendar_event_body(change, "key")["reminders"] == {
        "useDefault": False, "overrides": [{"method": "popup", "minutes": 180}]}
    writer.close()


def test_texts_of_every_lead_and_in_english():
    assert plan_text(ReminderPlan(0, "user", "user"), all_day=True) == (
        "Erinnerung: zum Beginn des Tages (von dir gewählt)")
    assert plan_text(ReminderPlan(900, "user", "user"), all_day=True).startswith("Erinnerung: am Vortag um 9:00 Uhr")
    assert plan_text(ReminderPlan(1440, "suggested", "all_day"), all_day=True) == (
        "Erinnerung: am Vortag um 0:00 Uhr")
    assert plan_text(ReminderPlan(1800, "suggested", "all_day"), all_day=True) == (
        "Erinnerung: 2 Tage vorher um 18:00 Uhr")
    assert plan_text(ReminderPlan(60, "suggested", "medical", True), all_day=False) == (
        "Erinnerung: 60 Minuten vor Beginn (Vorlauf für Arzttermine, als wichtig genannt)")
    with use_locale(Locale.EN):
        assert plan_text(ReminderPlan(ALL_DAY_EVENING, "suggested", "all_day"), all_day=True) == (
            "Reminder: the day before at 18:00")
        assert plan_text(ReminderPlan(180, "suggested", "travel"), all_day=False) == (
            "Reminder: 180 minutes before start (lead for travel)")
        assert plan_text(ReminderPlan(1800, "suggested", "all_day"), all_day=True) == (
            "Reminder: 2 days before at 18:00")
        assert plan_text(ReminderPlan(None, "existing"), all_day=False) == "Reminder: stays as in the calendar"
        assert plan_text(ReminderPlan(0, "user", "user"), all_day=True) == (
            "Reminder: at the start of the day (chosen by you)")


def test_acceptance_an_existing_reminder_appears_only_once():
    """CalDAV: a new event gets exactly one alarm; a change keeps the entry's alarm and adds none."""
    ics = ("BEGIN:VCALENDAR\r\nVERSION:2.0\r\nBEGIN:VEVENT\r\nUID:x\r\nDTSTART:20261021T080000Z\r\n"
           "DTEND:20261021T090000Z\r\nSUMMARY:Sprechstunde\r\nBEGIN:VALARM\r\nTRIGGER:-PT15M\r\nACTION:DISPLAY\r\n"
           "END:VALARM\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n")
    def alarms(content: bytes) -> list[str]:
        vevent = parse_calendar(content).children[0]
        return [child.text("TRIGGER") for child in vevent.children if child.name == "VALARM"]
    changed = updated_event(ics.encode(), {"start": {"dateTime": "2026-10-22T08:00:00+00:00"},
                                           "end": {"dateTime": "2026-10-22T09:00:00+00:00"}}, "key")
    assert alarms(changed) == ["-PT15M"]
    created = updated_event(changed, {"reminders": plan_payload(for_new_entry(event("Zahnarzt"), True, 5))}, "key")
    assert alarms(created) == ["-PT60M"]
    # Outlook: a change without reminders leaves the entry's reminder alone, also for an all-day entry.
    outlook = OutlookCalendar.__new__(OutlookCalendar)
    body = outlook._graph_body({"start": {"date": "2026-10-22"}, "end": {"date": "2026-10-23"}}, "key")
    assert "isReminderOn" not in body and body["isAllDay"] is True
