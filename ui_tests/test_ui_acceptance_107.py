"""10.7.6 (Gemeinsame Abnahme): one task by keyboard with dark display, saved search, typed text and another role."""
from __future__ import annotations

import pytest
from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from tests.fakes.calendar_browser import letter
from tests.scenarios.web_scenario import mail_id

DARK = "rgb(11, 15, 20)"
PENDING = {"service": "google_calendar", "error": "TargetPending", "cause": "target_pending", "profile": 1}
BACKGROUND = "getComputedStyle(document.body).backgroundColor"
ANSWER = f"#antwort-{mail_id(1)}-formular"
WORDS = {
    "de": {"dark": "Dunkel", "display": "Darstellung speichern", "simple": "Vereinfachte Ansicht einschalten",
           "term": "Suchwort", "save": "Diese Suche speichern", "store": "Suche speichern", "search": "Suche",
           "open": "Offen", "saved": "Gespeicherte Suche"},
    "en": {"dark": "Dark", "display": "Save display", "simple": "Switch to the simplified view",
           "term": "Search term", "save": "Save this search", "store": "Save search", "search": "Search",
           "open": "Open", "saved": "Saved search"},
}


def enter(page, mailhelp, role):
    if role == "operator" and not mailhelp.auth.customer_mode:
        sign_in(page, mailhelp)
        return
    if not mailhelp.auth.customer_mode:
        mailhelp.auth.enter_customer_mode("sample")
    page.context.add_cookies([{"name": "mh_session", "value": mailhelp.auth._new_session("sample", role),
                               "url": mailhelp.url}])


@pytest.mark.parametrize(("role", "language"), [("operator", "de"), ("customer", "en")])
def test_the_same_task_by_keyboard_keeps_typed_text_and_rights(page, mailhelp, role, language):
    letter(mailhelp, 9, "Klassenausflug")
    words = WORDS[language]
    enter(page, mailhelp, role)
    page.context.add_cookies([{"name": "mailhelp_lang", "value": language, "url": mailhelp.url}])
    page.goto(mailhelp.url + "/ansicht")
    page.get_by_role("radio", name=words["dark"]).press("Space")
    page.get_by_role("button", name=words["display"]).press("Enter")
    page.wait_for_url("**/ansicht?gespeichert=1")
    page.get_by_role("button", name=words["simple"]).press("Enter")
    expect(page.locator("#bedienung button")).not_to_have_text(words["simple"])
    page.locator("nav:visible").get_by_role("link", name=words["search"], exact=True).press("Enter")
    page.get_by_label(words["term"]).fill("Klassenausflug")
    page.keyboard.press("Enter")
    page.get_by_text(words["save"], exact=True).press("Enter")
    page.locator("#suche-speichern [name=name]").fill("Ausflug")
    page.keyboard.press("Enter")
    expect(page.locator(".page-heading")).to_contain_text(words["saved"])
    expect(page.locator(".row-title").first).to_have_text("Klassenausflug")
    assert page.evaluate(BACKGROUND) == DARK
    assert audit(page, f"abnahme-suche-{language}-" + page.device, page.mobile, language=language) == []
    # A typed answer survives a new mail and a new notice, which would otherwise reload the page.
    page.locator("nav:visible").get_by_role("link", name=words["open"]).first.press("Enter")
    page.goto(mailhelp.url + "/vorschlag/" + mail_id(1) + "/formular")
    field = page.locator(ANSWER)
    page.locator("details", has=field).last.locator("summary").first.press("Enter")
    field.fill("Titel: Formular am Montag abgeben")
    field.focus()
    page.evaluate("window.kept = true")
    letter(mailhelp, 10, "Neue Nachricht")
    mailhelp.site.archive.metrics.observe("access_check_failed", PENDING)
    for _repeat in range(2):  # the second answer proves that the first one was processed
        with page.expect_response("**/api/stand*"):
            page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    assert page.evaluate("window.kept === true")
    expect(field).to_have_value("Titel: Formular am Montag abgeben")
    expect(field).to_be_focused()
    assert audit(page, f"abnahme-eingabe-{language}-" + page.device, page.mobile, language=language) == []
    # Another role in the same browser: neither the dark display nor the saved search, and no further page.
    enter_as = "customer" if role == "operator" else "operator"
    enter(page, mailhelp, enter_as)
    page.emulate_media(color_scheme="light")
    page.goto(mailhelp.url + "/suche")
    assert page.evaluate(BACKGROUND) != DARK
    expect(page.locator(".saved-search")).to_have_count(0)
    assert page.request.get(mailhelp.url + "/status").status == (403 if enter_as == "customer" else 200)
    assert page.errors == [] and mailhelp.writer.created == []
