"""10.7.3 (Planung 10.7, AP 51): the search with typing errors, kinds of hits and pages, on all three widths."""
from __future__ import annotations

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from tests.fakes.calendar_browser import letter


def test_a_typing_error_and_the_pages_of_one_area(page, mailhelp):
    letter(mailhelp, 9, "Exkursion")
    for number in range(10, 29):
        letter(mailhelp, number, f"Klassenausflug {number}")
    for number in range(30, 32):
        letter(mailhelp, number - 25, f"Klassenausflug {number}")
    mailhelp.site.refresh_overview(force=True)
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/suche")
    page.get_by_label("Suchwort").fill("Klassenausflgu")
    page.keyboard.press("Enter")
    mails = page.locator("section[aria-labelledby='suche-mails']")
    expect(mails.get_by_text("Ähnliche Schreibweise").first).to_be_visible()
    assert audit(page, "suche-tippfehler-" + page.device, page.mobile) == []
    mails.get_by_role("link", name="Alle 21 Treffer in Mails").click()
    expect(page.get_by_label("Bereich")).to_have_value("mails")
    expect(mails.locator(".row-item")).to_have_count(21)
    page.get_by_label("Suchwort").fill("Ausflug")
    page.get_by_role("button", name="Suchen").click()
    expect(mails.get_by_text("Sinngleich")).to_have_count(1)
    expect(mails.locator(".row-title").last).to_have_text("Exkursion")
    assert audit(page, "suche-sinngleich-" + page.device, page.mobile) == [] and page.errors == []


def test_the_pages_are_turned_by_keyboard(page, mailhelp, monkeypatch):
    from mailhelp.web import global_search

    monkeypatch.setattr(global_search, "PAGE", 2)
    for number in range(10, 15):
        letter(mailhelp, number, f"Rundbrief {number}")
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/suche?q=rundbrief&bereich=mails")
    rows = page.locator(".row-title")
    seen = rows.all_inner_texts()
    for shown in ("Treffer 3 bis 4 von 5", "Treffer 5 bis 5 von 5"):
        page.get_by_role("link", name="Weiter", exact=True).press("Enter")
        expect(page.get_by_text(shown)).to_be_visible()
        seen += rows.all_inner_texts()
    assert sorted(seen) == [f"Rundbrief {number}" for number in range(10, 15)]
    assert audit(page, "suche-blaettern-" + page.device, page.mobile) == []
    page.get_by_role("link", name="Zurück", exact=True).click()
    expect(page.get_by_text("Treffer 3 bis 4 von 5")).to_be_visible()
    assert page.errors == []
