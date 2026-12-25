"""10.7.6 (Gemeinsame Abnahme): view, cards, search and the simplified view together, across roles and a restart."""
from __future__ import annotations

import re
from html import unescape

from mailhelp.web import personal_view
from tests.fakes.customer_mode import session_of, signed_in
from tests.fakes.personal_page import form, html, post
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture

SAVED = "/suche/gespeichert"
PAGES = ("/", "/suche", "/ansicht", "/probleme", "/kalender")


def save_search(browser, address, name):
    page = unescape(html(browser, address))
    body = next(item for item in re.findall(rf'<form method="post" action="{SAVED}"[^>]*>(.*?)</form>', page, re.S)
                if 'value="save"' in item)
    values = dict(re.findall(r'<input type="(?:hidden|text)" name="([^"]+)" value="([^"]*)"', body))
    response = browser.request("POST", SAVED, {**values, "name": name})
    assert response.status == 303
    return response.headers["Location"]


def arranged(browser, *, dark):
    """Every part of 10.7 once, each through its own form."""
    for action, path, changes in (
            ("theme", "/ansicht", {"darstellung": "dark" if dark else "light"}),
            ("navigation", "/ansicht/navigation", {"reihenfolge": "suche,offen,kalender"}),
            ("cards", "/ansicht/startseite?karten=probleme,tag", {}), ("simple", "/ansicht", {})):
        assert post(browser, form(browser, action, path), **changes).status == 303, action


def test_everything_together_keeps_roles_apart_and_changes_no_mail(web):
    web.auth.enter_customer_mode("kunde-a")
    customer, operator = signed_in(web), signed_in(web, "operator")
    names = [name for name in web.store.scan("") if not name.startswith("web-")]
    before = {name: web.store.load(name) for name in names}
    allowed = {path: customer.request("GET", path).status for path in ("/status", "/einstellungen", "/mails", *PAGES)}
    arranged(operator, dark=True)
    private = save_search(operator, "/suche?q=Eltern&bereich=mails", "Betreibersuche")
    arranged(customer, dark=False)
    save_search(customer, "/suche?q=Zahnarzt", "Kundensuche")
    for browser, theme, own, other in ((operator, "dark", "Betreibersuche", "Kundensuche"),
                                       (customer, "light", "Kundensuche", "Betreibersuche")):
        for path in PAGES:
            page = html(browser, path)
            assert f'data-theme="{theme}"' in page and "Vollständige Ansicht</a>" in page, path
            assert other not in page, path
        assert own in html(browser, "/suche")
    # Neither the address of another search nor a view opens anything the role could not open before.
    assert customer.request("GET", private).status == 404
    assert allowed == {path: customer.request("GET", path).status for path in allowed} and allowed["/status"] == 403
    assert {name: web.store.load(name) for name in names} == before


def test_a_session_that_loses_its_role_changes_neither_view(web):
    web.auth.enter_customer_mode("kunde-a")
    operator = signed_in(web, "operator")
    arranged(operator, dark=True)
    pending = form(operator, "theme"), form(operator, "simple")
    stored = web.store.load(personal_view.STATE)
    web.auth.revoke(session_of(web, operator).id)
    for values in pending:
        assert post(operator, {**values, "darstellung": "light"}).status == 403
    assert web.store.load(personal_view.STATE) == stored
    # A new sign-in finds the view of its own role again: the customer the standard, the operator the stored one.
    assert "data-theme=" not in html(signed_in(web), "/") and 'data-theme="dark"' in html(signed_in(web, "operator"), "/")
