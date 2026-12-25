"""10.7.5 (Planung 10.7, AP 58): the simplified view – fewer entries, folded details, the same rights and warnings."""
from __future__ import annotations

import re
from html import unescape
from html.parser import HTMLParser

import pytest

from mailhelp.web import personal_view
from mailhelp.web.hosted_google_site import HostedGoogleSite, HostedProfiles
from mailhelp.web.permissions import customer_may
from tests.fakes.customer_mode import signed_in
from tests.fakes.hosted_web import Profiles, central, connect, fields  # noqa: F401 - the fixture
from tests.fakes.personal_page import form, html, post
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.fakes.shared_web_v12 import configure
from tests.scenarios.web_scenario import proposal, save_mail

SIMPLE = ["/", "/kalender", "/probleme", "/suche"]
OWN = "suche,mails,offen,kalender"


def menu(page, name="nav"):
    markup = re.search(rf'<nav class="{name}".*?</nav>', page, re.S).group(0).split('<p class="nav-language">')[0]
    return re.findall(r'<a href="(/[^"]*)"', markup)


def switch(browser, on):
    response = post(browser, form(browser, "simple", simple="1" if on else "0"))
    assert response.status == 303 and response.headers["Location"] == "/ansicht?gespeichert=1"


def folded(page):
    return [unescape(text) for text in re.findall(r'class="disclosure technical"[^>]*><summary>([^<]+)', page)]


def test_acceptance_the_earlier_arrangement_is_back_after_the_simplified_view(web):
    assert post(web.browser, form(web.browser, "navigation", "/ansicht/navigation"), reihenfolge=OWN).status == 303
    assert post(web.browser, form(web.browser, "cards", "/ansicht/startseite?karten=woche,tag")).status == 303
    before = html(web.browser, "/")
    assert menu(before)[:4] == ["/suche", "/mails", "/", "/kalender"]
    switch(web.browser, True)
    page = html(web.browser, "/")
    assert menu(page) == SIMPLE and menu(page, "tab-bar") == SIMPLE
    assert 'id="karte-woche"' not in page and 'id="tagesuebersicht-karte"' in page
    assert 'href="/ansicht/startseite"' in before and 'href="/ansicht/startseite"' not in page
    assert '<a href="/ansicht#bedienung">Vollständige Ansicht</a>' in page
    stored = personal_view.read(web.store, "owner")
    assert stored.simple and stored.navigation[:4] == OWN.split(",") and stored.cards == ["woche", "tag"]
    assert "Navigation und Startseite ordnest du für die vollständige Ansicht." in html(web.browser)
    # An order changed meanwhile belongs to the complete view; the start page still shows the standard cards.
    assert 'id="karte-woche"' in html(web.browser, "/ansicht/startseite")
    switch(web.browser, False)
    after = html(web.browser, "/")
    assert menu(after) == menu(before) and menu(after, "tab-bar") == menu(before, "tab-bar")
    assert after.index('id="karte-woche"') < after.index('id="tagesuebersicht-karte"')
    assert "Vollständige Ansicht</a>" not in after


def test_acceptance_a_new_user_mends_the_calendar_choice_checks_a_proposal_and_finds_an_error(
        web, central, tmp_path):
    _service, metrics, *_rest = configure(web, tmp_path)
    profiles, client = Profiles(), central.client("anna")
    HostedGoogleSite(web.site, web.store, lambda: client,
                     HostedProfiles(profiles.draft, profiles.save, profiles.target), "/einrichtung",
                     transport=central.transport("anna"))
    web.hosted_state, web.central = {"client": client}, central
    web.browser.request("POST", "/einrichtung/google/abschluss",
                        fields(connect(web).body.decode(), "/einrichtung/google/abschluss"))
    web.browser.request("POST", "/google/kalender", {
        **fields(html(web.browser, "/google/kalender"), "/google/kalender"),
        "calendar": "familie@group.calendar.google.com"})
    switch(web.browser, True)
    metrics.observe("access_check_failed", {"service": "google_calendar", "cause": "target_pending", "profile": 1,
                                            "error": "TargetPending: Angemeldet – Ziel auswählen"})
    # "Probleme" is part of the short menu, names the missing choice and leads to it.
    problems = html(web.browser, "/probleme")
    assert 'href="/probleme" aria-current="page"' in problems
    assert "Google Kalender: Angemeldet, aber noch kein Ziel gewählt." in problems
    assert 'href="/google/kalender/wechseln?profile=1">Ziel auswählen</a>' in problems
    central.calendars = [{"id": "schule", "summary": "Schule", "accessRole": "owner"}]
    change = "/google/kalender/wechseln"
    choice = fields(html(web.browser, change + "?profile=1"), change)
    assert web.browser.request("POST", change, {**choice, "calendar": "schule"}).status == 303
    assert profiles.saved[-1][2] == {"google_calendar": "schule"}
    metrics.observe("access_confirmed", {"service": "google_calendar", "profile": 1})
    assert "noch kein Ziel" not in html(web.browser, "/probleme")
    # An entry whose writing is not proven is an error to find there, too.
    save_mail(web.store, 60, "Verein <post@verein.test>", "Sommerfest", [
        proposal(60, "fest", title="Fest planen", status="uncertain")])
    assert "Eintragung prüfen · Sommerfest" in unescape(html(web.browser, "/probleme"))
    link = re.search(r'data-detail href="(/vorschlag/[^"]+)"', html(web.browser, "/")).group(1)
    assert "Beleg aus der Mail" in folded(html(web.browser, link))
    client.close()


class _Card(HTMLParser):
    """The words of a card, split into what is folded away as a detail and what stays in sight."""

    def __init__(self, markup):
        super().__init__()
        self.depth, self.summary, self.inside, self.outside, self.marks = 0, False, [], [], set()
        self.feed(markup)

    def handle_starttag(self, tag, attrs):
        classes = dict(attrs).get("class") or ""
        if tag == "details" and (self.depth or "technical" in classes):
            self.depth += 1
            self.summary = self.depth == 1
        elif self.depth:
            self.marks |= {tag, *classes.split()}

    def handle_endtag(self, tag):
        self.summary = self.summary and tag != "summary"
        self.depth -= tag == "details" and self.depth > 0

    def handle_data(self, data):
        if data.strip() and not self.summary:
            (self.inside if self.depth else self.outside).append(data.strip())


def test_what_a_confirmation_needs_is_never_folded(web):
    """Only the quotes are folded; every other word, form and warning of the card stays in sight."""
    links = sorted(set(re.findall(r'data-detail href="(/vorschlag/[^"]+)"', html(web.browser, "/"))))
    assert len(links) > 2

    def card(link):
        return _Card(re.search(r"<article.*?</article>", html(web.browser, link), re.S).group(0))

    complete = {link: card(link) for link in links}
    switch(web.browser, True)
    for link in links:
        simple = card(link)
        assert complete[link].inside == [] and simple.inside, link
        assert sorted(simple.outside + simple.inside) == sorted(complete[link].outside), link
        assert not simple.marks & {"form", "button", "input", "notice", "badge", "diff-box", "facts"}, link


def test_acceptance_a_withdrawn_session_prevents_the_same_action_in_both_views(web):
    for simple in (False, True):
        browser = signed_in(web, device=f"Gerät {simple}")
        if simple:
            switch(browser, True)
        values = form(browser, "theme")
        before = web.store.load(personal_view.STATE)
        web.auth.revoke_all()
        refused = post(browser, values, darstellung="dark")
        assert refused.status == 403 and "gespeichert" not in refused.headers.get("Location", "")
        assert web.store.load(personal_view.STATE) == before


def test_the_tools_of_the_list_are_folded_unless_they_are_used(web):
    assert folded(html(web.browser, "/")) == []
    switch(web.browser, True)
    assert folded(html(web.browser, "/")) == ["Filtern, suchen und sortieren"]
    assert '<details class="disclosure technical"><summary>' in html(web.browser, "/")
    for address in ("/?q=Zahnarzt", "/?sort=datum", "/?filter=events"):
        assert '<details class="disclosure technical" open>' in html(web.browser, address), address


def test_the_status_page_keeps_its_place_and_other_pages_are_no_entry(web):
    assert 'href="/status" aria-current="page"' in html(web.browser, "/probleme")
    switch(web.browser, True)
    page = html(web.browser, "/mails")
    assert menu(page) == SIMPLE and 'aria-current="page"' not in page.split("<main")[0]


def test_each_profile_switches_for_itself_and_customers_get_no_more(web):
    web.auth.enter_customer_mode("kunde-a")
    customer, operator = signed_in(web), signed_in(web, "operator")
    switch(customer, True)
    assert menu(html(customer, "/")) == [href for href in SIMPLE if customer_may("GET", href)]
    assert menu(html(operator, "/")) != SIMPLE
    assert customer.request("GET", "/status").status == 403


@pytest.mark.parametrize("value", ["", "2", "ja"])
def test_an_unknown_mode_changes_nothing(web, value):
    response = post(web.browser, form(web.browser, "simple"), simple=value)
    assert response.status == 409 and "Unbekannte Aktion." in response.body.decode()
    assert personal_view.read(web.store, "owner").simple is False


def test_the_switch_speaks_english(web):
    switch(web.browser, True)
    web.browser.cookies["mailhelp_lang"] = "en"
    page = html(web.browser, "/")
    assert "Complete view</a>" in page and folded(page) == ["Filter, search and sort"]
    assert "Switch to the complete view" in html(web.browser)
