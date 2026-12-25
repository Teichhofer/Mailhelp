"""10.7.4 (Planung 10.7, AP 50): save, open, rename and delete a search, on all three widths."""
from __future__ import annotations

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from tests.fakes.calendar_browser import letter


def test_a_search_is_saved_opened_renamed_and_deleted(page, mailhelp):
    letter(mailhelp, 9, "Klassenausflug")
    mailhelp.site.refresh_overview(force=True)
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/suche")
    page.get_by_label("Suchwort").fill("Klassenausflug")
    page.get_by_text("Zeitraum und Sortierung").press("Enter")
    page.locator("[name=zeitraum]").select_option("letzte-30")
    page.locator("[name=sortierung]").select_option("neueste")
    assert audit(page, "suche-zeitraum-" + page.device, page.mobile) == []
    page.get_by_role("button", name="Suchen", exact=True).click()
    found = page.locator(".row-title").all_inner_texts()
    page.locator("#suche-speichern > summary").press("Enter")
    page.get_by_label("Name", exact=True).fill("Ausflüge")
    assert audit(page, "suche-speichern-" + page.device, page.mobile) == []
    page.get_by_role("button", name="Suche speichern").press("Enter")
    expect(page.get_by_role("heading", level=1)).to_have_text("Ausflüge")
    assert page.locator(".row-title").all_inner_texts() == found
    page.goto(mailhelp.url + "/suche")
    saved = page.locator(".saved-search")
    expect(saved).to_contain_text("Letzte 30 Tage (")
    saved.locator("summary").click()
    assert audit(page, "suche-gespeichert-" + page.device, page.mobile) == []
    saved.get_by_label("Name", exact=True).fill("Alle Ausflüge")
    saved.get_by_role("button", name="Umbenennen").click()
    expect(saved.get_by_role("link")).to_have_text("Alle Ausflüge")
    saved.locator("summary").click()
    saved.get_by_role("button", name="Löschen").click()
    expect(saved).to_have_count(0)
    page.goto(mailhelp.url + "/suche?q=Klassenausflug")
    expect(page.locator(".row-title").first).to_be_visible()
    assert page.errors == []
