"""10.7.1 (Planung 10.7, AP 48): the menu in an own order – never with an entry the role may not open."""
from __future__ import annotations

import re
from html import unescape

import pytest

from mailhelp.persistence.storage import JsonStore
from mailhelp.web import arrange, pages, personal_view
from mailhelp.web.pages import CUSTOMER_VIEW, NAVIGATION, STANDARD_ORDER, TAB_BAR
from tests.fakes.customer_mode import signed_in
from tests.fakes.personal_page import form, html, post
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture

PATH = "/ansicht/navigation"


def menu(browser, path="/mails"):
    """Sidebar, phone bar and "Mehr" of a page, without the links to the view and the language."""
    page = html(browser, path)
    side = page[page.index('<nav class="nav"'):page.index("</nav>")]
    bar = page[page.index('<nav class="tab-bar"'):]
    bar = bar[:bar.index("</nav>")]
    first, more = bar.split("<details", 1)
    return tuple([href for href in re.findall(r'href="([^"?]+)', part) if href not in {"/ansicht", "/sprache"}]
                 for part in (side, first, more))


def draft(order):
    return arrange.address(PATH, "reihenfolge", order)


def rows(page):
    return re.findall(r'data-key="([a-z]+)"', page)


def save(browser, order):
    return post(browser, form(browser, "navigation", draft(order)))


def test_acceptance_the_calendar_comes_first_and_stays_there_after_a_restart(web):
    standard = menu(web.browser)
    assert "nav-section-label" in html(web.browser, "/")
    order = rows(html(web.browser, PATH))
    assert order == [pages.entry_name(href) for href in STANDARD_ORDER if href != "/verbrauch"]
    # Every step is a link: the calendar goes up twice and keeps the focus.
    page = html(web.browser, PATH)
    for _step in range(2):
        [href] = re.findall(r'href="([^"]+)" aria-label="Kalender nach oben', page)
        page = html(web.browser, unescape(href))
        assert "Entwurf – noch nicht gespeichert." in page
    assert rows(page)[:3] == ["kalender", "offen", "mails"] and page.count(" autofocus") == 1
    assert re.search(r'aria-label="Kalender nach unten, jetzt Stelle 1 von 12" autofocus', page)
    assert menu(web.browser) == standard  # a draft changes nothing
    response = save(web.browser, rows(page))
    assert response.status == 303 and response.headers["Location"] == PATH + "?gespeichert=1"
    saved = html(web.browser, PATH + "?gespeichert=1")
    assert "Gespeichert." in saved and "Entwurf" not in saved
    assert "In der Leiste auf dem Telefon: Kalender, Offen, Mails, Suche." in unescape(saved)
    side, bar, more = menu(web.browser)
    assert side[:3] == ["/kalender", "/", "/mails"] and bar == ["/kalender", "/", "/mails", "/suche"]
    assert sorted(bar + more) == sorted(side) == sorted(standard[0])
    assert "nav-section-label" not in html(web.browser, "/")
    assert personal_view.read(JsonStore(web.store.directory), "owner").navigation[0] == "kalender"


def test_another_person_keeps_the_own_view_and_a_role_never_gains_an_entry(web):
    save(web.browser, ["status", "kalender"])
    web.auth.enter_customer_mode("kunde-a")
    customer, operator = signed_in(web), signed_in(web, "operator")
    before = menu(customer)
    # The customer asks for an operator page: neither the draft nor a forged form brings it into the menu.
    assert "status" not in rows(html(customer, draft(["status", "verlauf"])))
    values = form(customer, "navigation", draft(["verlauf"]))
    assert post(customer, values, reihenfolge="status,abgleich,verlauf").status == 303
    assert personal_view.read(web.store, "customer").navigation[0] == "verlauf"
    side, bar, more = menu(customer)
    assert side[0] == "/verlauf" and sorted(side) == sorted(before[0]) and "/status" not in side + bar + more
    assert customer.request("GET", "/status").status == 403
    assert menu(operator)[1] == list(TAB_BAR)
    # Even a stored entry of another role – say after an edit of the file – is filtered on every page.
    state = web.store.load(personal_view.STATE)
    state["profiles"]["customer"]["navigation"] = ["status", "erfunden", "suche"]
    web.store.save(personal_view.STATE, state)
    assert menu(customer)[0][0] == "/suche" and "/status" not in menu(customer)[0]


def test_new_entries_follow_at_the_end_and_the_standard_can_be_restored(web):
    save(web.browser, ["mails", "offen"])
    state = web.store.load(personal_view.STATE)
    state["profiles"]["owner"]["navigation"] = ["mails", "offen"]  # as an older version stored it
    web.store.save(personal_view.STATE, state)
    side, _bar, _more = menu(web.browser)
    assert side[:2] == ["/mails", "/"] and len(side) == 12
    page = html(web.browser, PATH)
    assert "Standardreihenfolge wiederherstellen" in page and "Entwurf" not in page
    assert post(web.browser, form(web.browser, "navigation", PATH, reihenfolge="")).status == 303
    assert personal_view.read(web.store, "owner").navigation == []
    assert "nav-section-label" in html(web.browser, "/")
    assert "Standardreihenfolge" not in html(web.browser, PATH)
    # Saving the standard order itself stores nothing either.
    save(web.browser, rows(html(web.browser, PATH)))
    assert personal_view.read(web.store, "owner").navigation == []


@pytest.mark.parametrize(("order", "bar"), [
    (["status", "suche", "verlauf", "mails", "offen"], ["/status", "/suche", "/verlauf", "/"]),
    (["offen", "status"], ["/", "/status", "/mails", "/kalender"]),
])
def test_the_open_decisions_always_stay_in_the_phone_bar(web, order, bar):
    save(web.browser, order)
    _side, first, more = menu(web.browser, "/mails")
    assert first == bar and not set(first) & set(more)
    page = html(web.browser, "/mails")
    assert ('class="tab-more has-current"' in page) == ("/mails" not in bar)


def test_a_repeated_save_after_the_action_field_is_gone_returns_to_the_view(web):
    values = form(web.browser, "navigation", draft(["suche"]))
    post(web.browser, values)
    values.pop("action")
    assert post(web.browser, values).headers["Location"] == "/ansicht?gespeichert=1"


def test_the_ends_of_the_list_have_no_button_and_hand_the_focus_on():
    labels = {"a": "A", "b": "B"}
    top = arrange.rows("/x", "o", ["a", "b"], labels, "hoch-a")
    assert top.count("<a ") == 2 and top.count("autofocus") == 1 and 'aria-label="A nach unten' in top
    assert re.search(r'aria-label="B nach oben, jetzt Stelle 2 von 2" autofocus',
                     arrange.rows("/x", "o", ["a", "b"], labels, "runter-b"))
    assert "autofocus" not in arrange.rows("/x", "o", ["a", "b"], labels, "hoch-x")
    assert arrange.names("b,b,z,a", labels) == ["b", "a"] and arrange.address("/x", "o", ["a", "b"]) == "/x?o=a,b"


def test_every_menu_entry_has_a_name_that_can_be_stored():
    names = [pages.entry_name(href) for href, _label in NAVIGATION]
    assert len(set(names)) == len(names) == len(STANDARD_ORDER) and all(re.fullmatch("[a-z]{1,40}", n) for n in names)
    token = CUSTOMER_VIEW.set(True)
    try:
        assert "/verbrauch" in pages.arranged([]) and "/status" not in pages.arranged(["status"])
    finally:
        CUSTOMER_VIEW.reset(token)


def test_the_page_speaks_english(web):
    web.browser.cookies["mailhelp_lang"] = "en"
    page = unescape(html(web.browser, draft(["kalender", "offen"])))
    assert "Draft – not saved yet." in page and "Move Open up, now place 2 of 12" in page
    assert "In the bar on the phone: Calendar, Open" in page
