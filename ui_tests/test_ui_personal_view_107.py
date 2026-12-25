"""10.7 (Planung 10.7): the personal view on desktop, 390 and 320 pixels."""
from __future__ import annotations

import pytest
from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from tests.fakes.calendar_browser import calendars
from tests.scenarios.web_scenario import mail_id

BACKGROUND = "getComputedStyle(document.body).backgroundColor"
LIGHT, DARK = "rgb(248, 250, 252)", "rgb(11, 15, 20)"


def choose(page, mailhelp, label):
    page.goto(mailhelp.url + "/ansicht")
    page.get_by_role("radio", name=label).check()
    page.get_by_role("button", name="Darstellung speichern").click()
    expect(page.get_by_text("Gespeichert.")).to_be_visible()


def test_only_the_automatic_display_follows_the_system(page, mailhelp):
    page.emulate_media(color_scheme="light")
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/mails")
    assert page.evaluate(BACKGROUND) == LIGHT
    page.emulate_media(color_scheme="dark")  # the system changes while the page is open
    assert page.evaluate(BACKGROUND) == DARK
    for label, expected in (("Hell", LIGHT), ("Dunkel", DARK)):
        choose(page, mailhelp, label)
        for scheme in ("dark", "light"):
            page.emulate_media(color_scheme=scheme)
            assert page.evaluate(BACKGROUND) == expected
        page.reload()
        assert page.evaluate(BACKGROUND) == expected
    page.emulate_media(media="print")
    assert page.evaluate(BACKGROUND) == LIGHT
    page.emulate_media(media="screen")
    choose(page, mailhelp, "Automatisch")
    assert page.evaluate(BACKGROUND) == LIGHT
    assert page.errors == []


@pytest.mark.parametrize("label", ["Hell", "Dunkel"])
def test_pages_stay_readable_in_the_opposite_system_display(page, mailhelp, label):
    calendars(mailhelp)
    page.emulate_media(color_scheme="dark" if label == "Hell" else "light")
    sign_in(page, mailhelp)
    choose(page, mailhelp, label)
    problems = []
    for path in ("/ansicht", "/", "/kalender?datum=2026-12-30", "/auswertung", "/status", "/einstellungen",
                 f"/mail/{mail_id(1)}"):
        page.goto(mailhelp.url + path)
        name = path.strip("/").split("/")[0].split("?")[0] or "offen"
        problems += [f"{path}: {item}" for item in audit(page, f"ansicht-{label}-{name}-{page.device}", page.mobile)]
    assert problems == [] and page.errors == []
