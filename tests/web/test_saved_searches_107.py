"""10.7.4 (Planung 10.7, AP 50): saved searches – relative and fixed periods, lost rights. Synthetic data."""
from __future__ import annotations

import re
from datetime import UTC, date, datetime
from html import unescape

import pytest

from mailhelp.domain.personal_view import MAX_SEARCHES
from mailhelp.web import personal_view
from mailhelp.web.permissions import customer_may
from mailhelp.web.search_query import PERIODS, Query, days_text, parse, span
from tests.fakes.customer_mode import signed_in
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import ACCOUNT, mail_id, proposal, save_mail

FRIDAY, MONDAY = datetime(2027, 1, 8, 9, tzinfo=UTC), datetime(2027, 1, 11, 9, tzinfo=UTC)
ACTION = "/suche/gespeichert"


def html(browser, address, status=200):
    response = browser.request("GET", address if address.startswith("/") else "/suche?" + address)
    assert response.status == status
    return unescape(response.body.decode())


def titles(page):
    return re.findall(r'class="row-title" href="/(?:mail|vorschlag)/[^"]+">([^<]+)<', page)


def form(page, action, **match):
    for body in re.findall(rf'<form method="post" action="{ACTION}"[^>]*>(.*?)</form>', page, re.S):
        values = dict(re.findall(r'<input type="(?:hidden|text)" name="([^"]+)" value="([^"]*)"', body))
        if values["action"] == action and all(values.get(key) == value for key, value in match.items()):
            return values
    raise AssertionError((action, match))


def save(browser, address, name):
    """Save the search of an address; the address of the saved one."""
    response = browser.request("POST", ACTION, {**form(html(browser, address), "save"), "name": name})
    assert response.status == 303, response.body.decode()
    return response.headers["Location"]


def searches(web, profile="owner"):
    return personal_view.read(web.store, profile).searches


@pytest.fixture
def filled(web):
    """Events and tasks around the turn from Friday to Monday, in two mailboxes."""
    now = [FRIDAY]
    web.site.clock = lambda: now[0]

    def event(number, key, title, first, last, **values):
        return proposal(number, key, kind="event", title=title, start=first, end=last, **values)
    save_mail(web.store, 50, "Verein <chor@verein.test>", "Terminliste", [
        event(50, "fr", "Chorprobe Freitag", "2027-01-08T18:00:00+01:00", "2027-01-08T19:00:00+01:00"),
        event(50, "do", "Chorprobe Donnerstag", "2027-01-14T18:00:00+01:00", "2027-01-14T19:00:00+01:00"),
        event(50, "sa", "Chorprobe Samstag", "2027-01-16T18:00:00+01:00", "2027-01-16T19:00:00+01:00"),
        event(50, "reise", "Chorreise", "2027-01-05", "2027-01-09", all_day=True),
        proposal(50, "noten", title="Chornoten kopieren", due="2027-01-15")], mail={
        "headers": {"from": "Verein <chor@verein.test>", "subject": "Terminliste"}, "text": "Chor", "metadata": {},
        "date_header_parsed": "2027-01-07T10:00:00+01:00"})
    save_mail(web.store, 51, "Büro <chef@arbeit.test>", "Chor im Büro", [], mail={
        "headers": {"from": "Büro <chef@arbeit.test>", "subject": "Chor im Büro"}, "text": "Text", "metadata": {},
        "date_header_parsed": "2027-01-08T08:00:00+01:00"})
    state = web.store.load(f"mail-{mail_id(51)}")
    state["imap"]["account_id"] = "a" * 24
    web.store.save(f"mail-{mail_id(51)}", state)
    web.site.archive.queries.mailboxes = {ACCOUNT: (1, "Privat"), "a" * 24: (2, "Arbeit")}
    web.now = now
    return web


def test_acceptance_a_relative_search_of_friday_covers_new_days_on_monday(filled):
    address = save(filled.browser, "q=chor&bereich=event&zeitraum=naechste-7", "Chorwoche")
    page = html(filled.browser, address)
    assert "08.01.2027 bis 14.01.2027" in page and "<h1>Chorwoche</h1>" in page
    assert set(titles(page)) == {"Chorprobe Freitag", "Chorprobe Donnerstag", "Chorreise"}
    filled.now[0] = MONDAY
    page = html(filled.browser, address)
    assert "11.01.2027 bis 17.01.2027" in page
    assert set(titles(page)) == {"Chorprobe Donnerstag", "Chorprobe Samstag"}
    assert "Nächste sieben Tage (11.01.2027 bis 17.01.2027)" in html(filled.browser, "/suche")


def test_acceptance_a_fixed_period_never_moves(filled):
    address = save(filled.browser, "q=chor&von=2027-01-08&bis=2027-01-14", "Zweite Woche")
    before = titles(html(filled.browser, address))
    filled.now[0] = MONDAY
    assert titles(html(filled.browser, address)) == before and "Chorprobe Donnerstag" in before
    assert "„chor“ · Alle Bereiche · 08.01.2027 bis 14.01.2027" in html(filled.browser, "/suche")
    [saved] = searches(filled)
    assert (saved.period, saved.first, saved.last) == ("fest", "2027-01-08", "2027-01-14")


def test_acceptance_a_lost_mailbox_is_named_and_never_replaced(filled):
    address = save(filled.browser, "q=chor&bereich=mails&postfach=2&sortierung=neueste", "Büro")
    assert titles(html(filled.browser, address)) == ["Chor im Büro"]
    assert "„chor“ · Mails · Arbeit · Neueste zuerst" in html(filled.browser, "/suche")
    # The mailbox is gone and its number belongs to another one now.
    filled.site.archive.queries.mailboxes = {ACCOUNT: (1, "Privat"), "neu": (2, "Verein")}
    page = html(filled.browser, address)
    assert "Auf dieses Postfach hast du keinen Zugriff mehr. Es wurde nichts durchsucht." in page
    assert titles(page) == [] and "Treffer" not in page
    assert "Postfach nicht mehr verfügbar" in html(filled.browser, "/suche")
    filled.site.archive.queries.mailboxes = {}
    assert "keinen Zugriff mehr" in html(filled.browser, address)
    # The same mailbox under another number is still the same mailbox.
    filled.site.archive.queries.mailboxes = {ACCOUNT: (1, "Privat"), "a" * 24: (3, "Arbeit")}
    assert titles(html(filled.browser, address)) == ["Chor im Büro"]


def test_acceptance_deleting_a_search_leaves_every_mail(filled):
    save(filled.browser, "q=chor", "Chor")
    names = [name for name in filled.store.scan("") if name != personal_view.STATE]
    before = {name: filled.store.load(name) for name in names}
    response = filled.browser.request("POST", ACTION, form(html(filled.browser, "/suche"), "delete"))
    assert response.status == 303 and response.headers["Location"] == "/suche#gespeichert"
    assert searches(filled) == [] and {name: filled.store.load(name) for name in names} == before
    assert "Gespeicherte Suchen" not in html(filled.browser, "/suche")


def test_only_the_question_is_kept_once_and_can_be_renamed(filled):
    values = {**form(html(filled.browser, "q=chor&bereich=mails"), "save"), "name": "  Mein   Chor "}
    first, second = (filled.browser.request("POST", ACTION, values) for _ in range(2))
    assert first.headers["Location"] == second.headers["Location"] == f"/suche?gespeichert={values['key']}"
    [saved] = searches(filled)
    assert saved.model_dump() == {"id": values["key"], "name": "Mein Chor", "q": "chor", "area": "mails", "account": "",
                                  "sort": "", "period": "", "first": "", "last": ""}
    page = html(filled.browser, "/suche")
    assert filled.browser.request("POST", ACTION, {**form(page, "rename"), "name": "Chorpost"}).status == 303
    assert [item.name for item in searches(filled)] == ["Chorpost"]
    stale = filled.browser.request("POST", ACTION, {**form(page, "rename"), "name": "Zu spät", "key": "neu"})
    assert stale.status == 409 and "Deine Ansicht wurde inzwischen geändert" in stale.body.decode()


def test_what_cannot_be_saved_says_why_and_keeps_the_question(filled):
    save(filled.browser, "q=chor", "Chor")
    def refused(address, **changes):
        response = filled.browser.request("POST", ACTION, {**form(html(filled.browser, address), "save"), **changes})
        assert response.status == 409
        return unescape(response.body.decode())
    page = refused("q=noten", name="chor")
    assert "Eine gespeicherte Suche mit diesem Namen gibt es schon." in page
    assert 'name="q" value="noten"' in page and '<details class="card" id="suche-speichern" open>' in page
    assert "Bitte einen Namen angeben." in refused("q=noten", name=" ")
    assert "Bitte zuerst ein Suchwort oder einen Zeitraum angeben." in refused("q=noten", name="Leer", q="")
    assert "Diesen Bereich gibt es für dich nicht." in refused("q=noten", name="Fremd", bereich="geheim")
    assert "Unbekannte Aktion." in refused("q=noten", name="x", key="kurz")
    assert "Unbekannte Aktion." in refused("q=noten", name="x", action="anders")
    listing = html(filled.browser, "/suche")
    gone = filled.browser.request("POST", ACTION, {**form(listing, "rename"), "search": "0" * 32, "name": "Neu"})
    assert "Diese gespeicherte Suche gibt es nicht (mehr)." in gone.body.decode()
    assert "Diese gespeicherte Suche gibt es nicht (mehr)." in html(filled.browser, "gespeichert=x", 404)
    state = filled.store.load(personal_view.STATE)
    entry = state["profiles"]["owner"]["searches"][0]
    state["profiles"]["owner"]["searches"] = [{**entry, "id": f"{index:032x}", "name": f"Nr. {index}"}
                                              for index in range(MAX_SEARCHES)]
    filled.store.save(personal_view.STATE, state)
    assert "Es sind schon 50 Suchen gespeichert." in refused("q=noten", name="Zu viel")


def test_each_profile_has_its_own_searches(filled):
    filled.auth.enter_customer_mode("kunde-a")
    customer, operator = signed_in(filled), signed_in(filled, "operator")
    address = save(customer, "q=chor", "Privat")
    assert "Privat</a>" in html(customer, "/suche") and "Gespeicherte Suchen" not in html(operator, "/suche")
    assert "gibt es nicht (mehr)" in html(operator, address, 404)
    assert customer_may("POST", ACTION) and len(searches(filled, "customer")) == 1


def test_an_order_by_date_and_a_period_without_a_word(filled):
    page = html(filled.browser, "zeitraum=naechste-30&sortierung=aelteste")
    assert titles(page) == ["Chor im Büro", "Chornoten kopieren", "Chorreise", "Chorprobe Freitag",
                            "Chorprobe Donnerstag", "Chorprobe Samstag"]
    assert 'id="suche-settings"' not in page and 'id="suche-mehr" open' in page
    page = html(filled.browser, "q=chorprobe&bereich=event&sortierung=neueste")
    assert titles(page) == ["Chorprobe Samstag", "Chorprobe Donnerstag", "Chorprobe Freitag"]
    save_mail(filled.store, 52, "Verein <chor@verein.test>", "Ohne Datum", [proposal(52, "offen", title="Chor ohne Tag")])
    for sort in ("neueste", "aelteste"):
        assert titles(html(filled.browser, f"q=chor&bereich=task&sortierung={sort}"))[-1] == "Chor ohne Tag"
        assert titles(html(filled.browser, f"q=verein&bereich=mails&sortierung={sort}"))[-1] == "Ohne Datum"
    assert "Chor ohne Tag" not in html(filled.browser, "q=chor&zeitraum=naechste-30")
    assert 'id="suche-settings"' in html(filled.browser, "q=kalender&sortierung=neueste")


@pytest.mark.parametrize(("query", "message"), [
    ("sortierung=quer", "Diese Sortierung gibt es nicht."), ("zeitraum=immer", "Diesen Zeitraum gibt es nicht."),
    ("zeitraum=fest", "mindestens ein Datum angeben"), ("von=2027-02-30", "Das Datum ist ungültig."),
    ("von=2027-01-02&bis=2027-01-01", "Der Zeitraum endet vor seinem Beginn."),
    ("bereich=settings&zeitraum=heute", "Einstellungen haben kein Datum.")])
def test_a_contradicting_search_is_refused(web, query, message):
    page = html(web.browser, "q=chor&" + query)
    assert message in page and "Treffer" not in page and "Diese Suche speichern" not in page


def test_the_periods_of_a_day():
    on = date(2027, 2, 3)  # a Wednesday
    assert {name: tuple(map(str, span(name, on))) for name in PERIODS} == {
        "heute": ("2027-02-03", "2027-02-03"), "naechste-7": ("2027-02-03", "2027-02-09"),
        "naechste-30": ("2027-02-03", "2027-03-04"), "woche": ("2027-02-01", "2027-02-07"),
        "monat": ("2027-02-01", "2027-02-28"), "letzte-7": ("2027-01-28", "2027-02-03"),
        "letzte-30": ("2027-01-05", "2027-02-03")}
    assert days_text(Query()) == "" and days_text(Query(first=on)) == "ab 03.02.2027"
    assert days_text(Query(last=on)) == "bis 03.02.2027" and days_text(Query(first=on, last=on)) == "03.02.2027"
    since, until = (parse({name: "2027-02-03"}, {}, {}, on) for name in ("von", "bis"))
    assert since.holds(on, on) and not since.holds(date(2027, 2, 1), date(2027, 2, 2)) and not since.holds(None, None)
    assert until.holds(on, on) and not until.holds(date(2027, 2, 4), date(2027, 2, 4))
    assert "zeitraum=fest&bis=2027-02-03" in until.address() and "von" not in until.address()
    # An address keeps the name of a relative period, not its days.
    assert parse({"zeitraum": "heute"}, {}, {}, on).address() == "/suche?zeitraum=heute"


def test_an_unknown_order_from_a_later_version_is_refused_not_ignored(filled):
    address = save(filled.browser, "q=chor", "Chor")
    state = filled.store.load(personal_view.STATE)
    state["profiles"]["owner"]["searches"][0].update(sort="farbe", period="jahr")
    filled.store.save(personal_view.STATE, state)
    assert "Diese Sortierung gibt es nicht." in html(filled.browser, address)
    assert "Chor</a>" in html(filled.browser, "/suche")


def test_the_page_speaks_english(filled):
    address = save(filled.browser, "q=chor&zeitraum=woche", "Choir")
    filled.browser.cookies["mailhelp_lang"] = "en"
    assert "This week (" in html(filled.browser, "/suche") and "Saved search" in html(filled.browser, address)
