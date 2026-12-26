"""Archive search and source access with the keyboard."""
import pytest
from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from tests.fakes.calendar_browser import letter


@pytest.mark.parametrize("language", ["de", "en"])
def test_document_archive(page, mailhelp, language):
    letter(mailhelp, 9, "Ausflug", filename="Plan.pdf")
    if language == "de":
        sign_in(page, mailhelp)
    else:
        mailhelp.auth.enter_customer_mode("sample")
        page.context.add_cookies([{"name": "mh_session", "value": mailhelp.auth._new_session("sample", "customer"),
                                   "url": mailhelp.url}])
    page.context.add_cookies([{"name": "mailhelp_lang", "value": language, "url": mailhelp.url}])
    page.emulate_media(color_scheme="dark" if language == "en" else "light")
    page.goto(mailhelp.url + "/dokumente")
    page.locator("main input[name=q]").fill("Plan.pdf")
    page.keyboard.press("Enter")
    page.get_by_role("link", name="Dokument öffnen" if language == "de" else "Open document").press("Enter")
    expect(page.locator("main h2").first).to_have_text("Plan.pdf")
    assert audit(page, "archive-" + language + page.device, page.mobile, language=language) == []
    page.get_by_role("link", name="Zur Quellmail" if language == "de" else "Go to source email").press("Enter")
    expect(page.locator("main")).to_contain_text("Ausflug")
