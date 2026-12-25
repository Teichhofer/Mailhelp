"""9.10.3 (Planung 9.10, AP 12): the settings used most come first; every saved address keeps working.

Before 9.10.3 the operator overview began with accounts and credentials, notifications were one of six
areas and topics stood under "Inhalte"; the customer overview listed eleven cards in no order of use.
Synthetic configuration only; nothing is saved and no provider is called.
"""
from __future__ import annotations

import re

import pytest

from mailhelp.web.customer_settings import AREAS as CUSTOMER_AREAS
from mailhelp.web.customer_settings import COMMON
from mailhelp.web.permissions import customer_may
from mailhelp.web.settings_pages import AREA_KEYS, COMMON_PATHS, LEGACY_AREAS
from tests.fakes.shared_connections import customer as customer  # noqa: F401 - the fixture

# Every tile of the operator overview before 9.10.3; all stay, none twice.
FORMER_TILES = {
    "/einstellungen/postfaecher", "/einstellungen/iserv", "/einstellungen/zielprofile", "/einstellungen/verbindungen",
    "/einstellungen?bereich=zugangsdaten", "/diagnose", "/themen", "/einstellungen/absender", "/einrichtung",
    "/einstellungen/neustarten", "/dienst/neu-laden", "/einstellungen/beenden",
    *(f"/einstellungen?bereich={key}" for key in AREA_KEYS - {"zugangsdaten"}),
    # 9.11.3: personal instructions to the AI, next to the sender rules.
    "/einstellungen/ki-anweisungen",
    # 10.7.0: the own view.
    "/ansicht",
}


def sections(page):
    """The headings of the overview in order, each with the links below it."""
    found = re.findall(r'<section class="settings-[a-z]+"(?: id="[a-z]+")?><h2>([^<]+)</h2>(.*?)</section>', page,
                       re.S)
    return [(title, re.findall(r'href="([^"]+)"', body)) for title, body in found]


def test_acceptance_the_four_common_areas_are_one_click_away_for_the_operator(profiled):
    browser = profiled.web.browser
    page = browser.request("GET", "/einstellungen").body.decode()
    title, links = sections(page)[0]
    assert title == "Häufig genutzt" and tuple(links) == COMMON_PATHS
    assert page.index('id="haeufig"') < page.index("<h2>Konten und Zugänge</h2>")
    for href in links:
        assert browser.request("GET", href).status == 200, href
    assert "2 eingerichtet · hinzufügen" in page


def test_every_former_tile_stays_once_and_the_rest_is_ordered_by_task(profiled):
    page = profiled.web.browser.request("GET", "/einstellungen").body.decode()
    tiles = re.findall(r'<a class="settings-tile[^"]*" href="([^"]+)">', page)
    assert {href.replace("&amp;", "&") for href in tiles} == FORMER_TILES and len(tiles) == len(FORMER_TILES)
    titles = [title for title, _links in sections(page)]
    assert titles == ["Häufig genutzt", "Konten und Zugänge", "Auswertung und Antworten", "Betrieb und Daten",
                      "System"]
    tasks = dict(sections(page))
    assert tasks["Auswertung und Antworten"] == ["/einstellungen?bereich=ki", "/einstellungen?bereich=antworten",
                                                 "/einstellungen/absender", "/einstellungen/ki-anweisungen"]


@pytest.mark.parametrize("address", [
    *(f"/einstellungen?bereich={key}" for key in sorted(AREA_KEYS)), "/einstellungen/postfaecher",
    "/einstellungen/zielprofile", "/einstellungen/iserv", "/einstellungen/absender", "/themen", "/diagnose",
    "/einstellungen/verbindungen", "/einstellungen/benachrichtigungen", "/einstellungen?suche=Zeitzone",
])
def test_acceptance_a_saved_address_still_opens_its_page(profiled, address):
    assert profiled.web.browser.request("GET", address).status == 200


@pytest.mark.parametrize(("former", "area"), sorted(LEGACY_AREAS.items()))
def test_addresses_of_former_areas_still_lead_to_their_settings(profiled, former, area):
    response = profiled.web.browser.request("GET", f"/einstellungen?bereich={former}")
    assert response.status == 308 and response.headers["Location"] == f"/einstellungen?bereich={area}"


def test_a_link_to_one_setting_and_the_search_still_find_it(profiled):
    browser = profiled.web.browser
    assert 'id="einstellung-timezone"' in browser.request("GET", "/einstellungen?bereich=allgemein").body.decode()
    found = browser.request("GET", "/einstellungen?suche=Zeitzone").body.decode()
    assert 'id="einstellung-timezone"' in found and 'href="/einstellungen?bereich=allgemein"' in found


def test_acceptance_the_customer_sees_the_same_four_areas_first(customer):
    browser = customer.web.browser
    page = browser.request("GET", "/einstellungen").body.decode()
    first = re.search(r'<section class="settings-group" id="haeufig"><h2>Häufig genutzt</h2>(.*?)</section>'
                      r'(?=<section class="settings-group")', page, re.S)
    assert first, page
    links = re.findall(r'<h3><a href="([^"]+)">', first.group(1))
    assert links == [href for href, _title, _text in COMMON]
    assert links[0:2] == list(COMMON_PATHS[0:2]) and links[3] == COMMON_PATHS[3]
    for href in links:
        # Allowed and routed; the notification page needs a runtime this synthetic instance does not start.
        assert customer_may("GET", href) and browser.request("GET", href).status not in {403, 404}, href
    assert "<h2>Kalender, Antworten und Regeln</h2>" in page and "<h2>Konto und Verbrauch</h2>" in page
    every = re.findall(r'<h3><a href="([^"]+)">', page)
    # 9.14.0 adds the read-only privacy inventory.
    assert "/datenschutz" in every
    assert every == [href for href, _title, _text in CUSTOMER_AREAS] and len(every) == len(set(every)) == 14  # 10.7.0: the own view
