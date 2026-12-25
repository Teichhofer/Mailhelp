"""10.7.2 (Planung 10.7, AP 46): the start page out of the person's own cards, on desktop, 390 and 320 pixels."""
from __future__ import annotations

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from tests.fakes.calendar_browser import calendars

SHOWN = "Array.from(document.querySelectorAll('main .day-overview'), card => card.id)"
FRAGMENT = "**/startseite/kalender"


def test_the_start_page_is_arranged_with_a_preview_and_survives_a_change_of_width(page, mailhelp):
    family, work = calendars(mailhelp)
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/")
    assert page.evaluate(SHOWN) == ["tagesuebersicht-karte"]
    page.get_by_role("link", name="Startseite anpassen").click()
    for name in ("Kalender heute und morgen", "Probleme", "Vorgänge", "Die nächsten sieben Tage"):
        page.get_by_role("link", name="Einblenden " + name).click()
        expect(page.get_by_role("link", name="Ausblenden " + name)).to_be_visible()
    page.get_by_role("link", name="Ausblenden Heute").click()
    page.get_by_role("link", name="Probleme nach oben").press("Enter")
    expect(page.get_by_role("link", name="Probleme nach unten, jetzt Stelle 1 von 4")).to_be_focused()
    expected = ["karte-probleme", "karte-kalender", "karte-vorgaenge", "karte-woche"]
    assert page.evaluate(SHOWN) == expected
    assert audit(page, "startseite-anpassen-" + page.device, page.mobile) == []
    assert family.reads == work.reads == 0  # the preview asks no calendar
    page.get_by_role("button", name="Startseite speichern").click()
    page.wait_for_url("**/ansicht/startseite?gespeichert=1")
    page.goto(mailhelp.url + "/")
    card = page.locator("#karte-kalender")
    expect(card.locator("summary")).to_contain_text("Einträge")
    expect(card).not_to_have_attribute("aria-busy", "true")
    assert family.reads == work.reads == 1
    card.locator("summary").click()
    expect(card.get_by_text("Schulsitzung").first).to_be_visible()
    page.locator("#karte-woche summary").click()
    assert audit(page, "startseite-karten-" + page.device, page.mobile) == []
    size = page.viewport_size
    for width in (1280, 390):
        page.set_viewport_size({"width": width, "height": 800})
        page.reload()
        assert page.evaluate(SHOWN) == expected
    page.set_viewport_size(size)
    page.goto(mailhelp.url + "/ansicht/startseite")
    page.get_by_role("button", name="Standardansicht wiederherstellen").click()
    page.wait_for_url("**?gespeichert=1")
    page.goto(mailhelp.url + "/")
    assert page.evaluate(SHOWN) == ["tagesuebersicht-karte"] and family.reads == 1
    assert page.errors == []


def test_the_calendar_card_stays_open_when_the_page_updates_and_names_a_failure(page, mailhelp):
    calendars(mailhelp)
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/ansicht/startseite?karten=kalender")
    page.get_by_role("button", name="Startseite speichern").click()
    page.wait_for_url("**?gespeichert=1")
    page.goto(mailhelp.url + "/")
    card = page.locator("#karte-kalender")
    expect(card.locator("summary")).to_contain_text("Einträge")
    card.locator("summary").click()
    page.evaluate("document.dispatchEvent(new CustomEvent('mailhelp:updated'))")
    expect(card).not_to_have_attribute("aria-busy", "true")
    expect(card.get_by_text("Schulsitzung").first).to_be_visible()
    page.route(FRAGMENT, lambda route: route.fulfill(status=503, body=""))
    page.reload()
    expect(card.locator("summary")).to_contain_text("Der Kalender konnte nicht gelesen werden.")
    card.locator("summary").click()
    expect(card.get_by_role("link", name="Kalender öffnen")).to_be_visible()
