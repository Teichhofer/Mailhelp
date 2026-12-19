"""9.11.1 (Planung 9.11, AP 28): a moved event shows its current and new times side by side (desktop, phones).

The table names the time zone of the calendar entry and fits a 320-pixel screen. Synthetic data; nothing is
written to a calendar.
"""
from __future__ import annotations

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from tests.scenarios.web_scenario import mail_id, proposal, save_mail


def test_the_change_compares_current_and_new_times_in_the_entry_zone(page, mailhelp):
    change = proposal(
        90, "verschoben", kind="event", classification="change", title="Elternabend Klasse 4b",
        target="Familie", target_event_id="serie_20270114T180000Z",
        start="2027-01-15T19:00:00+01:00", end="2027-01-15T20:30:00+01:00",
        time_changes=["Beginn 14.01.2027 19:00 Uhr → 15.01.2027 19:00 Uhr"],
        invitation={"uid": "elternabend-4b@grundschule-am-park.test", "sequence": 2,
                    "recurrence_id": "2027-01-14T19:00:00+01:00"},
        previous_interval={"start": "2027-01-14T19:00:00+01:00", "end": "2027-01-14T20:30:00+01:00",
                           "timezone": "Europe/Berlin"})
    save_mail(mailhelp.store, 90, "Grundschule am Park <sekretariat@grundschule-am-park.test>",
              "Elternabend verschoben", [change], text="Der Elternabend findet einen Tag später statt.")
    mailhelp.site.refresh_overview()
    sign_in(page, mailhelp)
    page.goto(f"{mailhelp.url}/vorschlag/{mail_id(90)}/verschoben")
    table = page.locator("table.change-compare")
    expect(table.locator("caption")).to_have_text("Bisheriger und neuer Termin (Europe/Berlin)")
    expect(table.locator("tbody tr")).to_have_count(2)
    expect(table.locator("tbody tr").first.locator("td").last).to_have_text("15.01.2027, 19:00 Uhr")
    assert audit(page, "terminverschiebung-" + page.device, page.mobile) == []
    assert page.errors == []
