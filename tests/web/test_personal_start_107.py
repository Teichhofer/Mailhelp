"""10.7.2 (Planung 10.7, AP 46): the start page out of the person's own cards. Simulated calendars only."""
from __future__ import annotations

import re
from datetime import timedelta
from html import unescape

import pytest

from mailhelp.support.connection_health import STATE, ConnectionHealth, ConnectionProblem
from mailhelp.web import home_cards, personal_view
from mailhelp.web.banners import SystemBanner
from mailhelp.web.permissions import customer_may
from tests.fakes.calendar_page import NOW, Calendar, attach, event, store
from tests.fakes.customer_mode import signed_in
from tests.fakes.personal_page import form, html, post
from tests.fakes.shared_setup import configured as configured  # noqa: F401 - the fixture
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import mail_id, proposal, save_mail

PATH = "/ansicht/startseite"
FRAGMENT = "/startseite/kalender"
ALL = ["probleme", "kalender", "vorgaenge", "woche", "tag"]


def cards(browser, path="/"):
    page = html(browser, path)
    names = re.findall(r'<details class="card day-overview" id="(?:karte-)?([a-z-]+)"', page)
    return ["tag" if name == "tagesuebersicht-karte" else name for name in names]


def save(browser, names):
    response = post(browser, form(browser, "cards", f"{PATH}?karten={','.join(names)}"))
    assert response.status == 303 and response.headers["Location"] == PATH + "?gespeichert=1"


def card(page, name):
    return unescape(re.search(rf'id="karte-{name}".*?</details>', page, re.S).group(0))


def stand(browser):
    return browser.request("GET", "/api/stand", accept="application/json").body


def test_acceptance_two_profiles_have_their_own_start_page_also_after_a_new_sign_in(web):
    attach(web, p1=Calendar())
    web.auth.enter_customer_mode("kunde-a")
    customer, operator = signed_in(web), signed_in(web, "operator")
    assert cards(customer) == cards(operator) == ["tag"]
    save(operator, ALL)
    save(customer, ["woche"])
    assert cards(operator) == ALL and cards(customer) == ["woche"]
    assert cards(signed_in(web, device="Telefon")) == ["woche"]
    assert cards(signed_in(web, "operator", device="Notebook")) == ALL
    # The open decisions are no card: they stay for both.
    for browser in (customer, operator):
        assert '<div class="open-items">' in html(browser, "/")
    assert customer_may("GET", FRAGMENT) and customer_may("GET", PATH)


def test_an_expired_sign_in_is_visible_without_the_problem_card(web):
    save(web.browser, [])
    assert cards(web.browser) == [] and personal_view.read(web.store, "owner").cards == []
    before = stand(web.browser)
    problem = ConnectionProblem(key="google_oauth", service="google_oauth", code="refresh_denied", first_seen=NOW,
                                last_seen=NOW, sequence=1)
    web.store.save(STATE, ConnectionHealth(sequence=1, problems={"google_oauth": problem}).model_dump(mode="json"))
    page = html(web.browser, "/")
    assert "Google-Anmeldung: Anmeldung fehlgeschlagen." in page and '<div class="open-items">' in page
    assert stand(web.browser) != before
    save(web.browser, ["probleme"])
    shown = card(html(web.browser, "/"), "probleme")
    assert "1 Problem<" in shown and "Google-Anmeldung: Anmeldung fehlgeschlagen." in shown
    assert 'href="/probleme"' in shown


def test_restoring_the_standard_changes_no_personal_data(web):
    save(web.browser, ["woche", "tag"])
    values = form(web.browser, "cards_standard", PATH)
    names = [name for name in web.store.scan("") if name != personal_view.STATE]
    before = {name: web.store.load(name) for name in names}
    view = personal_view.read(web.store, "owner")
    assert post(web.browser, values).headers["Location"] == PATH + "?gespeichert=1"
    assert {name: web.store.load(name) for name in names} == before
    assert cards(web.browser) == ["tag"] and "Standardansicht wiederherstellen" not in html(web.browser, PATH)
    after = personal_view.read(web.store, "owner")
    assert after.cards is None and (after.theme, after.navigation) == (view.theme, view.navigation)
    save(web.browser, ["tag"])  # the standard itself is not stored as a choice
    assert personal_view.read(web.store, "owner").cards is None


def test_the_arranging_page_shows_a_draft_with_its_preview(web):
    calendar = Calendar(event("a"))
    attach(web, p1=calendar)
    page = html(web.browser, PATH)
    assert re.findall(r'data-key="([a-z]+)"', page) == ["tag"] and "Entwurf" not in page
    [show] = [href for href in re.findall(r'href="([^"]+)">Einblenden', page) if href.endswith("kalender")]
    page = html(web.browser, unescape(show))
    assert "Entwurf – noch nicht gespeichert." in page and cards(web.browser, unescape(show)) == ["tag", "kalender"]
    assert "In der Vorschau wird kein Kalender gelesen." in page and "data-fragment" not in page
    [hide] = [href for href in re.findall(r'href="([^"]+)">Ausblenden', page) if href.endswith("=kalender")]
    assert cards(web.browser, unescape(hide)) == ["kalender"]
    empty = html(web.browser, PATH + "?karten=")
    assert "Keine Karte." in empty and "Entwurf" in empty and cards(web.browser, PATH + "?karten=") == []
    assert cards(web.browser, PATH + "?karten=erfunden,woche,woche") == ["woche"]
    everything = html(web.browser, f"{PATH}?karten={','.join(ALL)}")
    assert "Ausgeblendet" not in everything and "with-extra" in everything
    assert cards(web.browser) == ["tag"] and calendar.windows == []
    save(web.browser, ["tag", "woche"])
    saved = html(web.browser, PATH + "?gespeichert=1")
    assert "Gespeichert." in saved and "Entwurf" not in saved
    assert 'href="/ansicht/startseite"' in html(web.browser, "/")


def test_only_the_shown_calendar_card_leads_to_a_request_and_its_answer_is_kept_for_some_minutes(web):
    calendar = Calendar(event("a", "2026-12-29T12:00:00+01:00", "2026-12-29T13:00:00+01:00", "Chor"),
                        event("b", summary="Zahnarzt"))
    attach(web, p1=calendar)
    now = [NOW]
    web.site.clock = lambda: now[0]
    assert "data-fragment" not in html(web.browser, "/") and calendar.windows == []
    save(web.browser, ["kalender"])
    shell = html(web.browser, "/")
    assert f'data-fragment="{FRAGMENT}"' in shell and "/kalender?ansicht=woche" in card(shell, "kalender")
    stand(web.browser)
    assert calendar.windows == []  # neither the page nor its state check asks the calendar
    shown = card(html(web.browser, FRAGMENT), "kalender")
    assert "2 Einträge" in shown and "Dienstag, 29.12.2026" in shown and "Heute" in shown
    assert shown.index("Chor") < shown.index("Mittwoch") < shown.index("Zahnarzt") and "Stand: 10:00 Uhr" in shown
    [(start, end)] = calendar.windows
    assert end - start == timedelta(days=2)
    now[0] = NOW + timedelta(minutes=4, seconds=59)
    # A new proposal is laid over the kept answer at once.
    store(web, proposal(1, "neu", kind="event", title="Elternabend", start="2026-12-30T18:00:00+01:00",
                        end="2026-12-30T19:00:00+01:00"))
    shown = card(html(web.browser, FRAGMENT), "kalender")
    assert "3 Einträge" in shown and "Elternabend" in shown and "Stand: 10:00 Uhr" in shown
    assert len(calendar.windows) == 1
    now[0] = NOW + timedelta(minutes=5)
    assert "Stand: 10:05 Uhr" in html(web.browser, FRAGMENT) and len(calendar.windows) == 2
    now[0] = NOW  # the clock was set back: the kept answer proves nothing
    html(web.browser, FRAGMENT)
    assert len(calendar.windows) == 3
    # Another calendar is asked at once, and nothing of the former one is shown.
    other = Calendar(event("c", summary="Nur hier"))
    attach(web, p1=other)
    shown = card(html(web.browser, FRAGMENT), "kalender")
    assert "2 Einträge" in shown and "Nur hier" in shown and "Zahnarzt" not in shown


def test_an_unreachable_calendar_is_named_and_asked_again_after_a_minute(web):
    calendar = Calendar(error=TimeoutError())
    attach(web, p1=calendar)
    now = [NOW]
    web.site.clock = lambda: now[0]
    shown = card(html(web.browser, FRAGMENT), "kalender")
    assert "nicht vollständig geprüft" in shown and "Der Kalender hat nicht rechtzeitig geantwortet." in shown
    now[0] += timedelta(seconds=59)
    html(web.browser, FRAGMENT)
    assert len(calendar.windows) == 1
    now[0] += timedelta(seconds=1)
    html(web.browser, FRAGMENT)
    assert len(calendar.windows) == 2


def test_a_session_that_ends_while_the_calendar_answers_sees_nothing(web):
    calendar = Calendar(event("a"))
    attach(web, p1=calendar)
    session = web.auth.sessions()[0]
    read = calendar.read_window

    def leave(start, end):
        web.auth.revoke(session.id)
        return read(start, end)

    calendar.read_window = leave
    response = web.browser.request("GET", FRAGMENT)
    assert response.status == 303 and response.headers["Location"] == "/anmelden"


def test_the_stored_cards_show_week_cases_and_unclear_entries(configured):
    web = configured.web
    save(web.browser, ["woche", "vorgaenge", "probleme"])
    page = html(web.browser, "/")
    assert "Noch keine Vorgänge." in card(page, "vorgaenge") and 'href="/woche"' in card(page, "woche")
    before = stand(web.browser)
    today = web.site.clock().date()
    store(web, proposal(1, "chor", kind="event", title="Chorprobe", start=f"{today}T18:00:00+02:00",
                        end=f"{today}T19:00:00+02:00"),
          proposal(1, "alt", title="Formular abgeben", due=str(today - timedelta(days=3))),
          proposal(1, "tasche", title="Tasche packen", due=str(today + timedelta(days=1))))
    assert stand(web.browser) != before
    week = card(html(web.browser, "/"), "woche")
    assert "Chorprobe" in week and "Überfällig" in week and "Formular abgeben" in week and "Heute, " in week
    assert "Tasche packen" in week
    values = dict(re.findall(r'name="([^"]+)" value="([^"]*)"', re.search(
        r'<form method="post" action="/vorgaenge/aktion"[^>]*>(.*?)</form>', html(web.browser, f"/mail/{mail_id(1)}"),
        re.S).group(1)))
    for number, line in ((1, "1 laufender Vorgang"), (2, "2 laufende Vorgänge")):
        state = web.site.cases.state()
        web.browser.request("POST", "/vorgaenge/aktion", {**values, "mail": mail_id(number), "key": f"k{number}",
                                                         "revision": str(state.revision)})
        assert line in card(html(web.browser, "/"), "vorgaenge")
    save_mail(web.store, 40, "Praxis <praxis@arzt.test>", "Neuer Termin", [
        proposal(40, "unklar", title="Unklare Anlage", due=str(today), status="uncertain")])
    assert "Eintragung prüfen · Neuer Termin" in card(html(web.browser, "/"), "probleme")


def test_a_problem_without_a_page_is_named_as_text(web, monkeypatch):
    notices = (SystemBanner("a", "error", "Nur Text."), SystemBanner("b", "warn", "x", "/status", "y", title="Titel"))
    monkeypatch.setattr(web.site, "banners", lambda *_args: notices)
    monkeypatch.setattr(web.site.problems, "unclear", list)
    save(web.browser, ["probleme"])
    shown = card(html(web.browser, "/"), "probleme")
    assert "<li>Nur Text.</li>" in shown and '<li><a href="/status">Titel</a></li>' in shown and "2 Probleme" in shown
    monkeypatch.setattr(web.site, "banners", lambda *_args: ())
    assert "Keine aktuellen Probleme." in card(html(web.browser, "/"), "probleme")


def test_a_narrowed_list_shows_no_card(web):
    save(web.browser, ["woche"])
    assert cards(web.browser, "/offen?q=Elternabend") == []


@pytest.mark.parametrize("name", home_cards.CARDS)
def test_every_card_speaks_english(web, name):
    attach(web, p1=Calendar())
    web.browser.cookies["mailhelp_lang"] = "en"
    page = unescape(html(web.browser, f"{PATH}?karten={name}"))
    page = page[page.index("<main"):page.index("</main>")]
    assert "Customise start page" in page and "Draft – not saved yet." in page or name == "tag"
    assert not re.search(r"Vorgänge|Probleme|Heute|Einblenden|Kalender ", page)

