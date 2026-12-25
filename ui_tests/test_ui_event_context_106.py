"""10.6.5 (AP 45): preparing for one event on desktop, 390 and 320 pixels, and the way back to its day."""
from __future__ import annotations

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from tests.fakes.calendar_browser import LONG, calendars, prepared


def test_from_the_day_to_the_mail_and_back(page, mailhelp):
    calendars(mailhelp)
    prepared(mailhelp)
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/kalender?ansicht=monat&datum=2026-12-29&profil=1")
    wednesday = page.locator("#tag-2026-12-30")
    entry = wednesday.get_by_role("link", name="Vorbereitung öffnen Schulsitzung")
    entry.focus()
    page.keyboard.press("Enter")
    expect(page.get_by_role("heading", name="Schulsitzung", level=1)).to_be_visible()
    for heading in ("Was hat sich geändert?", "Noch offen", "Nachrichten", "Unterlagen"):
        expect(page.get_by_role("heading", name=heading, level=2)).to_be_visible()
    expect(page.locator("main")).to_contain_text("Protokoll mitbringen")
    assert audit(page, "termin-" + page.device, page.mobile) == []
    # A possible source is opened for this view and is gone again after going back.
    page.get_by_role("link", name="Für diese Ansicht verwenden").click()
    expect(page.locator("main")).not_to_contain_text("Mögliche weitere Nachrichten")
    page.go_back()
    expect(page.locator("main")).to_contain_text("Mögliche weitere Nachrichten")
    with page.expect_download() as download:
        page.get_by_role("link", name="Original herunterladen " + LONG).click()
    assert download.value.suggested_filename.endswith(".pdf")
    page.get_by_role("link", name="Einladung zur Schulsitzung", exact=True).click()
    expect(page.get_by_role("heading", name="Mail", level=1)).to_be_visible()
    assert audit(page, "termin-mail-" + page.device, page.mobile) == []
    page.get_by_role("link", name="Zurück zum Termin").click()
    page.get_by_role("link", name="Zurück zum Kalender").click()
    page.wait_for_url("**/kalender?ansicht=monat&datum=2026-12-29&profil=1#tag-2026-12-30")
    expect(wednesday).to_be_focused()
    assert page.errors == [] and mailhelp.writer.created == []


def test_a_customer_prepares_in_english_and_an_old_link_is_neutral(page, mailhelp):
    calendars(mailhelp)
    prepared(mailhelp)
    mailhelp.auth.enter_customer_mode("sample")
    token = mailhelp.auth._new_session("sample", "customer")
    page.context.add_cookies([{"name": "mh_session", "value": token, "url": mailhelp.url},
                              {"name": "mailhelp_lang", "value": "en", "url": mailhelp.url}])
    page.goto(mailhelp.url + "/kalender?datum=2027-01-13")
    page.get_by_role("link", name="Open preparation Schulsitzung").click()
    # The meeting of the same name two weeks later has no mails of its own.
    expect(page.locator("main")).to_contain_text("No related messages or documents.")
    assert audit(page, "termin-en-" + page.device, page.mobile, language="en") == []
    page.goto(mailhelp.url + "/kalender/termin/" + "0" * 32)
    expect(page.locator("main")).to_contain_text("This event can no longer be opened.")
    page.get_by_role("link", name="Open calendar").click()
    page.wait_for_url("**/kalender")
    assert [error for error in page.errors if "404" not in error] == []
