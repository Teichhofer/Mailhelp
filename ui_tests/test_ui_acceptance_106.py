"""10.6.6 (Gemeinsame Abnahme): month, week, preparation and mail in one go, for both roles and languages."""
from __future__ import annotations

import pytest
from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from tests.fakes.calendar_browser import calendars, prepared

WORDS = {
    "de": {"week": "Woche", "open": "Vorbereitung öffnen Schulsitzung", "event": "Zurück zum Termin",
           "calendar": "Zurück zum Kalender", "retry": "Erneut prüfen", "failed": "nicht rechtzeitig"},
    "en": {"week": "Week", "open": "Open preparation Schulsitzung", "event": "Back to the event",
           "calendar": "Back to the calendar", "retry": "Check again", "failed": "in time"},
}


@pytest.mark.parametrize(("role", "language"), [("operator", "de"), ("customer", "en")])
def test_the_whole_way_with_an_outage_in_between(page, mailhelp, role, language):
    family, work = calendars(mailhelp)
    prepared(mailhelp)
    words = WORDS[language]
    if role == "customer":
        mailhelp.auth.enter_customer_mode("sample")
        page.context.add_cookies([{"name": "mh_session", "value": mailhelp.auth._new_session("sample", "customer"),
                                   "url": mailhelp.url}])
    else:
        sign_in(page, mailhelp)
    page.context.add_cookies([{"name": "mailhelp_lang", "value": language, "url": mailhelp.url}])
    page.goto(mailhelp.url + "/woche")
    assert family.reads == work.reads == 0  # the local seven days ask no calendar
    page.goto(mailhelp.url + "/kalender?ansicht=monat&datum=2026-12-30&profil=1")
    page.get_by_role("link", name=words["week"], exact=True).click()
    page.wait_for_url("**/kalender?ansicht=woche&datum=2026-12-30&profil=1")
    page.locator("#tag-2026-12-30").get_by_role("link", name=words["open"]).click()
    expect(page.get_by_role("heading", name="Schulsitzung", level=1)).to_be_visible()
    # The calendar stops answering: neither old times nor documents, and one step back to normal.
    family.error = TimeoutError()
    page.reload()
    expect(page.locator("main")).to_contain_text(words["failed"])
    expect(page.locator("main")).not_to_contain_text("Sitzungsunterlagen")
    assert audit(page, f"abnahme-ausfall-{language}-" + page.device, page.mobile, language=language) == []
    family.error = None
    page.get_by_role("link", name=words["retry"]).click()
    expect(page.locator("main")).to_contain_text("Sitzungsunterlagen")
    page.get_by_role("link", name="Einladung zur Schulsitzung", exact=True).click()
    page.get_by_role("link", name=words["event"]).click()
    page.get_by_role("link", name=words["calendar"]).click()
    page.wait_for_url("**/kalender?ansicht=woche&datum=2026-12-30&profil=1#tag-2026-12-30")
    expect(page.locator("#tag-2026-12-30")).to_be_focused()
    assert page.errors == [] and mailhelp.writer.created == []
