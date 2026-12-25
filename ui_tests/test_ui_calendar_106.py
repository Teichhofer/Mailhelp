"""10.6 (AP 42): the calendar page on desktop, 390 and 320 pixels, for operator and customer.

Simulated calendars with synthetic entries; the page only reads and works without JavaScript.
"""
from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from mailhelp.external.contracts import CalendarOverlapEvent, WindowRead
from mailhelp.review.calendar_sources import CalendarBinding
from tests.scenarios.web_scenario import mail_id, proposal

NOW = datetime(2026, 12, 29, 9, tzinfo=UTC)
WEDNESDAY = ("2026-12-30T09:00:00+01:00", "2026-12-30T10:00:00+01:00")
THURSDAY = ("2026-12-31T11:00:00+01:00", "2026-12-31T12:00:00+01:00")


class Calendar:
    """A calendar that can only be read; it answers with the entries of the window."""

    def __init__(self, *events, error=None):
        self.events, self.error, self.reads = events, error, 0

    def read_window(self, start, end):
        self.reads += 1
        if self.error is not None:
            return WindowRead(error=self.error)
        return WindowRead(tuple(item for item in self.events
                                if _moment(item.start) < end and _moment(item.end) > start))

    def account_binding(self):
        return "sample"


def _moment(raw):
    return datetime.fromisoformat(raw.get("dateTime") or raw["date"] + "T00:00:00+01:00")


def event(ident, summary, times=WEDNESDAY, **fields):
    key = "date" if len(times[0]) == 10 else "dateTime"
    return CalendarOverlapEvent.model_validate({"id": ident, "summary": summary, "start": {key: times[0]},
                                                "end": {key: times[1]}, **fields})


def calendars(mailhelp, family=None, work=None):
    """Two calendars; the school meeting of the first has an open move from Wednesday to Thursday."""
    family = family or Calendar(
        event("sitzung", "Schulsitzung", location="Raum 4"), event("ferien", "Weihnachtsferien",
                                                                   ("2026-12-23", "2027-01-07")),
        event("arzt", "Arzttermin Kollegin", visibility="private"),
        event("sitzung-2", "Schulsitzung", ("2027-01-13T09:00:00+01:00", "2027-01-13T10:00:00+01:00")))
    work = work or Calendar(event("lang", "Sehr lange Besprechung " * 6, THURSDAY))
    bound = {1: CalendarBinding(1, "google", "familie", family), 2: CalendarBinding(2, "google", "arbeit", work)}
    mailhelp.site.clock = lambda: NOW
    mailhelp.site.calendar.resolve = lambda number: bound[number]
    mailhelp.site.calendar.offered = lambda: {1: "Familie · Google Kalender", 2: "Arbeit · Google Kalender"}
    mailhelp.dialog.persist(proposal(
        1, "verlegt", kind="event", title="Schulsitzung", classification="change", target_event_id="sitzung",
        time_changes=["Beginn"], start=THURSDAY[0], end=THURSDAY[1], target="familie", target_provider="google"))
    mailhelp.site.refresh_overview(force=True)
    return family, work


def test_a_week_with_an_open_move_and_the_filter(page, mailhelp):
    family, work = calendars(mailhelp)
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/kalender")
    expect(page.get_by_role("heading", name="Kalender", level=1)).to_be_visible()
    expect(page.locator(".page-intro")).to_have_text("KW 53/2026 · 28.12.2026 bis 03.01.2027")
    wednesday, thursday = page.locator("#tag-2026-12-30"), page.locator("#tag-2026-12-31")
    expect(wednesday).to_contain_text("Verschiebung vorgeschlagen: Donnerstag, 31.12.2026, 11:00 Uhr")
    expect(wednesday).to_contain_text("Belegt")
    expect(thursday).to_contain_text("Verschiebung vorgeschlagen: Schulsitzung")
    expect(page.locator("body")).not_to_contain_text("Arzttermin")
    assert audit(page, "kalender-woche-" + page.device, page.mobile) == []
    page.get_by_role("checkbox", name="Familie · Google Kalender").uncheck()
    page.get_by_label("Datum", exact=True).fill("2026-12-31")
    page.get_by_role("button", name="Anzeigen", exact=True).click()
    page.wait_for_url("**/kalender?ansicht=woche&datum=2026-12-31&profil=2")
    expect(page.locator("body")).not_to_contain_text("Weihnachtsferien")
    page.get_by_role("link", name="Weiter", exact=True).click()
    page.wait_for_url("**/kalender?ansicht=woche&datum=2027-01-07&profil=2")
    expect(page.get_by_text("Keine Termine in diesem Zeitraum.")).to_be_visible()
    page.get_by_role("link", name="Heute", exact=True).click()
    page.wait_for_url("**&profil=2#tag-2026-12-29")
    # The proposal opens in its known view; confirming stays there.
    page.goto(mailhelp.url + "/kalender?datum=2026-12-31&profil=1")
    thursday.get_by_role("link", name="Schulsitzung").click()
    page.wait_for_url(f"**/vorschlag/{mail_id(1)}/verlegt")
    assert mailhelp.writer.created == [] and page.errors == []


def test_a_calendar_that_failed_is_named_and_can_be_loaded_again(page, mailhelp):
    family, work = calendars(mailhelp, work=Calendar(error=OSError()))
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/kalender?datum=2026-12-30")
    gaps = page.locator(".calendar-gaps")
    expect(gaps).to_contain_text("Arbeit · Google Kalender: Der Kalender konnte nicht gelesen werden.")
    expect(page.locator("#tag-2026-12-30")).to_contain_text("Schulsitzung")
    assert audit(page, "kalender-luecke-" + page.device, page.mobile) == []
    work.error = None
    gaps.get_by_role("link", name="Erneut laden").click()
    expect(gaps).to_have_count(0)
    assert page.errors == []


def test_the_week_in_english_for_a_customer(page, mailhelp):
    calendars(mailhelp, work=Calendar(error=OSError()))
    mailhelp.auth.enter_customer_mode("sample")
    token = mailhelp.auth._new_session("sample", "customer")
    page.context.add_cookies([{"name": "mh_session", "value": token, "url": mailhelp.url},
                              {"name": "mailhelp_lang", "value": "en", "url": mailhelp.url}])
    page.goto(mailhelp.url + "/kalender")
    expect(page.get_by_role("heading", name="Calendar", level=1)).to_be_visible()
    expect(page.locator("#tag-2026-12-30")).to_contain_text("Move proposed: Thursday, Dec 31, 2026, 11:00")
    expect(page.locator(".calendar-gaps")).to_contain_text("The calendar could not be read.")
    assert audit(page, "kalender-woche-en-" + page.device, page.mobile, language="en") == []
    assert page.errors == [] and mailhelp.writer.created == []


def test_the_seven_days_and_the_calendar_day_lead_to_the_week(page, mailhelp):
    calendars(mailhelp)
    mailhelp.site.clock = lambda: datetime.now(UTC)
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/woche")
    page.get_by_role("link", name="Woche im Kalender anzeigen").click()
    page.wait_for_url("**/kalender?ansicht=woche&datum=*")
    today = date.today()
    monday = today - timedelta(days=today.weekday())
    expect(page.locator("section.calendar-week-day").first).to_have_id(f"tag-{monday.isoformat()}")
    page.goto(f"{mailhelp.url}/vorschlag/{mail_id(1)}/verlegt/kalendertag")
    page.get_by_role("link", name="Woche im Kalender anzeigen").click()
    page.wait_for_url("**#tag-2026-12-31")
    assert page.errors == []
