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
    expect(page.get_by_text("Gespeichert.", exact=True)).to_be_visible()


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


DRAFTS = "**/ansicht/navigation?reihenfolge=*"
ROWS = "Array.from(document.querySelectorAll('.arrange-row'), row => row.dataset.key)"


def drag(page, name, onto, *, below=False, touch="touchEnd"):
    """Drag a row by its handle to the upper (or lower) half of another one, with a finger on phones."""
    page.locator(f'.arrange-row[data-key="{onto}"]').scroll_into_view_if_needed()
    handle = page.locator(f'.arrange-row[data-key="{name}"] .arrange-handle').bounding_box()
    target = page.locator(f'.arrange-row[data-key="{onto}"]').bounding_box()
    x, y = handle["x"] + handle["width"] / 2, handle["y"] + handle["height"] / 2
    until = target["y"] + (target["height"] - 4 if below else 4)
    if not page.mobile:
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x, until, steps=6)
        page.mouse.up()
        return
    point = {"x": x, "y": y, "id": 1}
    page.cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [point]})
    for step in range(1, 7):
        moved = {**point, "y": y + (until - y) * step / 6}
        page.cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [moved]})
    page.cdp.send("Input.dispatchTouchEvent", {"type": touch, "touchPoints": []})


def test_the_menu_is_arranged_by_keyboard_and_pointer(page, mailhelp):
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/ansicht")
    page.get_by_role("link", name="Navigation anordnen").click()
    up = page.get_by_role("link", name="Kalender nach oben")
    up.focus()
    page.keyboard.press("Enter")
    expect(page.get_by_role("link", name="Kalender nach oben, jetzt Stelle 2 von 12")).to_be_focused()
    page.keyboard.press("Enter")
    expect(page.get_by_role("link", name="Kalender nach unten, jetzt Stelle 1 von 12")).to_be_focused()
    expect(page.get_by_text("Entwurf – noch nicht gespeichert.")).to_be_visible()
    assert audit(page, "navigation-anordnen-" + page.device, page.mobile) == []
    # An answer without content keeps the page, so its script coverage is not lost with it.
    page.route(DRAFTS, lambda route: route.fulfill(status=204))
    with page.expect_request(DRAFTS) as asked:
        drag(page, "lernen", "geraete", below=True)
    assert asked.value.url.endswith(",geraete,lernen")
    page.collect()
    page.unroute(DRAFTS)
    page.reload()
    drag(page, "suche", "kalender")
    page.wait_for_url("**/ansicht/navigation?reihenfolge=suche,kalender,offen,mails,*")
    drag(page, "kalender", "kalender")  # put down where it was: no new page
    assert page.evaluate(ROWS)[:3] == ["suche", "kalender", "offen"]
    page.get_by_role("button", name="Reihenfolge speichern").click()
    page.wait_for_url("**/ansicht/navigation?gespeichert=1")
    page.goto(mailhelp.url + "/kalender")
    shown = page.locator("nav.tab-bar > a" if page.mobile else "nav.nav .nav-section a")
    expect(shown.nth(0)).to_have_attribute("href", "/suche")
    expect(shown.nth(1)).to_have_attribute("aria-current", "page")
    page.goto(mailhelp.url + "/ansicht/navigation")
    page.get_by_role("button", name="Standardreihenfolge wiederherstellen").click()
    page.wait_for_url("**/ansicht/navigation?gespeichert=1")
    expect(shown.nth(0)).to_have_attribute("href", "/")
    assert page.errors == []


def test_a_cancelled_drag_puts_the_row_back(page, mailhelp):
    if page.device == "desktop":
        return
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/ansicht/navigation")
    before = page.evaluate(ROWS)
    drag(page, "kalender", "offen", touch="touchCancel")
    expect(page.locator(".moving")).to_have_count(0)
    assert page.evaluate(ROWS) == before and page.url.endswith("/navigation") and page.errors == []


def test_long_names_fit_into_the_phone_bar(page, mailhelp):
    if page.device == "desktop":
        return
    sign_in(page, mailhelp)
    for language in ("de", "en"):
        page.context.add_cookies([{"name": "mailhelp_lang", "value": language, "url": mailhelp.url}])
        for order in ("einstellungen,auswertung,abgleich,offen", "verlauf,berichte,kalender,geraete"):
            page.goto(f"{mailhelp.url}/ansicht/navigation?reihenfolge={order}")
            page.locator("form .button.primary").click()
            page.wait_for_url("**?gespeichert=1")
            assert page.evaluate("""() => [...document.querySelectorAll('.tab-bar > *')].map((item, index, all) => {
                const box = item.getBoundingClientRect(), next = all[index + 1];
                const label = item.querySelector('.nav-label').getBoundingClientRect();
                // Regression 10.7.1: "Mehr" stood 8 pixels below the others.
                return box.top !== all[0].getBoundingClientRect().top || label.left < box.left - 1
                    || label.right > box.right + 1
                    || Boolean(next && box.right > next.getBoundingClientRect().left + 1);
            })""") == [False] * 5
            assert audit(page, f"telefonleiste-{language}-{order[:5]}-{page.device}", True, language=language) == []
