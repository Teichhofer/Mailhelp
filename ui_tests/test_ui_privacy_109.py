"""Keyboard access to identity details and a one-use private archive."""
import io
from zipfile import ZipFile

import pytest
from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from tests.scenarios.web_scenario import mail_id, save_mail


@pytest.mark.parametrize("language", ["de", "en"])
def test_private_download(page, mailhelp, language):
    save_mail(mailhelp.store, 90, '"first@example.org" <second@example.org>', "Meeting", text="My appointment")
    if language == "de":
        sign_in(page, mailhelp)
    else:
        mailhelp.auth.enter_customer_mode("sample")
        page.context.add_cookies([{"name": "mh_session", "value": mailhelp.auth._new_session("sample", "customer"),
                                   "url": mailhelp.url}])
    page.context.add_cookies([{"name": "mailhelp_lang", "value": language, "url": mailhelp.url}])
    page.emulate_media(color_scheme="dark" if language == "en" else "light")
    page.goto(mailhelp.url + "/mail/" + mail_id(90))
    expect(page.locator("main")).to_contain_text("andere Adresse" if language == "de" else "different address")
    page.goto(mailhelp.url + "/datenschutz")
    assert audit(page, "privacy109-" + language + page.device, page.mobile, language=language) == []
    with page.expect_download() as download:
        button = "Export herunterladen" if language == "de" else "Download export"
        page.get_by_role("button", name=button).press("Enter")
    with ZipFile(io.BytesIO(download.value.path().read_bytes())) as data:
        assert b"My appointment" in data.read("mails.json")
        assert "manifest.json" in data.namelist()
    download.value.delete()
