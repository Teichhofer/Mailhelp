"""10.7.5 (Planung 10.7, AP 58): the simplified view and the way back, on all three widths, with the keyboard."""
from __future__ import annotations

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in

PENDING = {"service": "google_calendar", "error": "TargetPending: Angemeldet – Ziel auswählen",
           "cause": "target_pending", "profile": 1}


def menu(page):
    bar = page.locator("nav.tab-bar > a" if page.mobile else "nav.nav .nav-section a")
    return [text.strip() for text in bar.locator(".nav-label").all_inner_texts()]


def test_the_simplified_view_leads_to_problems_and_back(page, mailhelp):
    mailhelp.site.archive.metrics.observe("access_check_failed", PENDING)
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/")
    before = menu(page)
    page.goto(mailhelp.url + "/ansicht")
    page.get_by_role("button", name="Vereinfachte Ansicht einschalten").press("Enter")
    expect(page.get_by_text("Du nutzt die vereinfachte Ansicht.")).to_be_visible()
    assert menu(page) == ["Offen", "Kalender", "Probleme", "Suche"]
    assert audit(page, "einfach-ansicht-" + page.device, page.mobile) == []
    page.locator("nav:visible").get_by_role("link", name="Probleme").press("Enter")
    expect(page.locator("article").get_by_role("link", name="Ziel auswählen")).to_be_visible()
    assert audit(page, "einfach-probleme-" + page.device, page.mobile) == []
    page.goto(mailhelp.url + "/")
    tools = page.locator("details.technical", has=page.locator(".open-toolbar"))
    expect(tools.locator("nav.filter-chips")).to_be_hidden()
    tools.locator("summary").first.press("Enter")
    expect(tools.locator("nav.filter-chips")).to_be_visible()
    assert audit(page, "einfach-offen-" + page.device, page.mobile) == []
    page.goto(mailhelp.url + page.locator("[data-detail][href^='/vorschlag/']").first.get_attribute("href"))
    quote = page.locator("details.technical", has=page.locator("blockquote.evidence"))
    expect(quote.locator("blockquote.evidence")).to_be_hidden()
    expect(page.locator("article .facts, article .labels").first).to_be_visible()
    quote.locator("summary").first.press("Enter")
    expect(quote.locator("blockquote.evidence")).to_be_visible()
    assert audit(page, "einfach-vorschlag-" + page.device, page.mobile) == []
    if page.mobile:
        page.locator(".tab-more > summary").click()
    page.locator("nav:visible").get_by_role("link", name="Vollständige Ansicht").click()
    page.get_by_role("button", name="Vollständige Ansicht einschalten").press("Enter")
    page.wait_for_url("**/ansicht?gespeichert=1")
    page.goto(mailhelp.url + "/")
    assert menu(page) == before
    assert page.errors == [] and mailhelp.writer.created == []
