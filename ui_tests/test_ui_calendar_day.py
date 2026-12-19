"""9.12.0 (Planung 9.12, AP 36): the target calendar's day before a confirmation, on desktop and phones.

From the editor of a card the day opens read-only: entries in order, another person's private entry as busy and
the clash with the proposal in words. Another date is previewed before anything is saved; saving makes a new
version and writes nothing. Layout and accessibility on every device; synthetic data only.
"""
from __future__ import annotations

from datetime import datetime

from playwright.sync_api import expect

from checks import audit
from conftest import item, sign_in
from mailhelp.external.contracts import CalendarOverlapEvent
from tests.scenarios.web_scenario import mail_id

ELTERNABEND = f"#v-{mail_id(1)}-elternabend"


class Calendar:
    """Reads synthetic events of a window; nothing else."""

    def __init__(self):
        self.events = [CalendarOverlapEvent.model_validate({"id": ident, "summary": title, **span})
                       for ident, title, span in (
                           ("chor", "Chorprobe", {"start": {"dateTime": "2026-10-21T18:00:00+02:00"},
                                                  "end": {"dateTime": "2026-10-21T19:30:00+02:00"}}),
                           ("arzt", "Arzttermin Kollegin", {"start": {"dateTime": "2026-10-21T08:00:00+02:00"},
                                                            "end": {"dateTime": "2026-10-21T09:00:00+02:00"},
                                                            "visibility": "private"}),
                           ("sport", "Sportverein", {"start": {"dateTime": "2026-10-22T17:00:00+02:00"},
                                                     "end": {"dateTime": "2026-10-22T18:00:00+02:00"}}))]

    def fetch_events_in_window(self, start, end, *, strict=False):
        return [entry for entry in self.events if datetime.fromisoformat(entry.start["dateTime"]) < end
                and datetime.fromisoformat(entry.end["dateTime"]) > start]


def test_the_day_is_previewed_before_anything_is_saved(page, mailhelp):
    mailhelp.site.calendar_day.reader = lambda _profile: Calendar()
    sign_in(page, mailhelp)
    card = item(page, ELTERNABEND)
    card.get_by_text("Bearbeiten", exact=True).click()
    card.get_by_role("link", name="Kalendertag ansehen").click()
    expect(page.get_by_role("heading", name="Kalendertag", level=1)).to_be_visible()
    day = page.locator(".calendar-day")
    expect(day).to_contain_text("Chorprobe")
    expect(day).to_contain_text("Belegt")
    expect(day).to_contain_text("Überschneidet sich mit dem Vorschlag")
    expect(day).not_to_contain_text("Arzttermin")
    assert audit(page, "kalendertag-" + page.device, page.mobile) == []
    page.locator("#kalendertag-tag").fill("2026-10-22")
    page.get_by_role("button", name="Vorschau aktualisieren").click()
    expect(day).to_contain_text("Sportverein")
    expect(day).not_to_contain_text("Chorprobe")
    page.get_by_role("button", name="Änderung speichern").click()
    expect(page.locator("[data-command-result] .notice:visible")
           .filter(has_text="Neue Version gespeichert; bitte separat bestätigen.").first).to_be_visible(timeout=20000)
    revised = mailhelp.dialog.repository.load_current(mail_id(1), "elternabend")
    assert revised.version == 2 and revised.start.isoformat() == "2026-10-22T19:00:00+02:00"
    assert mailhelp.writer.created == [] and page.errors == []
