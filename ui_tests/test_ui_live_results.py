"""9.10.5 (Planung 9.10, AP 16): results update without reloading (desktop and iPhone).

Open decisions, mails and connections follow their state in place: focus, scroll position, choices and typed
drafts stay, older answers are discarded, a lost connection can be retried by hand, and after the session ends
no data is shown or loaded. Synthetic state only; nothing is written to a calendar or task list.
"""
from __future__ import annotations

import re

from playwright.sync_api import expect

from checks import audit
from conftest import Page, act, item, sign_in
from pages import MASTER
from tests.scenarios.web_scenario import mail_id, save_mail

ELTERNABEND = f"#v-{mail_id(1)}-elternabend"
FORMULAR_ANSWER = f"#antwort-{mail_id(1)}-formular"
MAILS_STATE = "**/api/stand?seite=mails"


def refresh(page):
    """What app.js does when the app returns to the foreground."""
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")


def stayed(page):
    """Whether the document is still the one marked by ``mark`` (no reload in between)."""
    return page.evaluate("window.kept === true")


def mark(page):
    page.evaluate("window.kept = true")


def test_acceptance_two_windows_show_the_same_finished_decision_and_keep_the_users_state(page, mailhelp):
    sign_in(page, mailhelp)
    other = Page(page.context.new_page(), page.device)
    try:
        other.goto(mailhelp.url + "/")
        if other.mobile:
            other.get_by_text("Suchen und sortieren", exact=True).click()
            formular = other.locator(f"#v-{mail_id(1)}-formular")
            formular.get_by_text("Ändern", exact=True).click()
            formular.locator(FORMULAR_ANSWER).fill("Titel: Formular am Montag abgeben")  # a draft in another card
        search = other.get_by_label("Suchen", exact=True)
        search.fill("Eltern")  # typed, not sent
        other.get_by_label("Sortierung").select_option("alt")
        other.get_by_label("Nach Bearbeitungsbedarf gruppieren").check()
        search.focus()
        other.evaluate("window.scrollTo(0, 120)")
        scroll = other.evaluate("window.scrollY")
        mark(other)
        # The first window decides; the second shows the same finished decision with its next state request.
        act(page, item(page, ELTERNABEND).get_by_role("button", name="Im Kalender anlegen"), "Angelegt.")
        expect(page.locator(".recent")).to_contain_text("Elternabend Klasse 4b")
        refresh(other)
        expect(other.locator(".recent")).to_contain_text("Elternabend Klasse 4b")
        assert stayed(other)
        expect(search).to_have_value("Eltern")
        expect(search).to_be_focused()
        expect(other.get_by_label("Sortierung")).to_have_value("alt")
        expect(other.get_by_label("Nach Bearbeitungsbedarf gruppieren")).to_be_checked()
        assert other.evaluate("window.scrollY") == scroll
        if other.mobile:
            expect(other.locator(FORMULAR_ANSWER)).to_have_value("Titel: Formular am Montag abgeben")
            expect(other.locator(FORMULAR_ANSWER)).to_be_visible()  # its folded section stays open
        else:
            expect(other.locator(f"{MASTER} article.selected")).to_have_count(1)
        assert audit(other, "live-zwei-fenster-" + other.device, other.mobile) == []
        assert other.errors == [] and page.errors == []
    finally:
        other.collect()
        other.page.close()


def test_older_answers_are_discarded_and_a_lost_connection_can_be_retried(page, mailhelp):
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/mails")
    body = page.locator("body")
    epoch, number = body.get_attribute("data-revision").split(".")
    assert int(number) > 0
    older = f"{epoch}.{int(number) - 1}"
    loaded = []
    page.on("request", lambda request: loaded.append(request.url)
            if request.resource_type == "fetch" and request.url.endswith("/mails") else None)
    mark(page)
    # A state answer older than the page is discarded: nothing is loaded.
    page.route(MAILS_STATE, lambda route: route.fulfill(json={
        "fingerprint": "changed", "notices": body.get_attribute("data-notices"), "revision": older}))
    with page.expect_response(MAILS_STATE):
        refresh(page)
    page.wait_for_timeout(300)
    assert loaded == []
    page.unroute(MAILS_STATE)
    # A page older than the one shown is not applied either.
    save_mail(mailhelp.store, 9, "Hort <hort@x.test>", "Ferienbetreuung")

    def older_page(route):
        response = route.fetch()
        route.fulfill(response=response, body=re.sub(r'data-revision="[^"]+"', f'data-revision="{older}"',
                                                       response.text()))

    page.route(f"{mailhelp.url}/mails", older_page)
    with page.expect_response(f"{mailhelp.url}/mails"):
        refresh(page)
    page.wait_for_timeout(300)
    expect(page.locator("main")).not_to_contain_text("Ferienbetreuung")
    page.unroute(f"{mailhelp.url}/mails")
    # Without a connection the page offers to ask again by hand.
    page.route(MAILS_STATE, lambda route: route.abort())
    page.route("**/health", lambda route: route.abort())
    refresh(page)
    retry = page.get_by_role("button", name="Erneut abrufen")
    expect(retry).to_be_visible()
    expect(page.locator("#verbindung")).to_have_text("PC nicht erreichbar")
    assert audit(page, "live-erneut-abrufen-" + page.device, page.mobile) == []
    page.unroute(MAILS_STATE)
    page.unroute("**/health")
    # The page itself cannot be loaded: the offer stays.
    page.route(f"{mailhelp.url}/mails", lambda route: route.fulfill(status=500, body="nicht verfügbar"))
    with page.expect_response(f"{mailhelp.url}/mails"):
        retry.click()
    expect(retry).to_be_visible()
    page.unroute(f"{mailhelp.url}/mails")
    # The server answers again, though without a state: the offer goes, the content stays.
    page.route(MAILS_STATE, lambda route: route.fulfill(status=503, body="{}"))
    with page.expect_response(MAILS_STATE):
        retry.click()
    expect(retry).to_be_hidden()
    expect(page.locator("main")).not_to_contain_text("Ferienbetreuung")
    page.unroute(MAILS_STATE)

    def with_noscript(route):
        response = route.fetch()
        body, count = re.subn(r'(<main id="inhalt"[^>]*>)', r"\1<noscript><p>Ohne Skript</p></noscript>",
                              response.text(), count=1)
        assert count == 1
        route.fulfill(response=response, body=body)

    # Content meant for browsers without scripts never becomes visible through an update.
    page.route(f"{mailhelp.url}/mails", with_noscript)
    refresh(page)
    expect(page.locator("main")).to_contain_text("Ferienbetreuung")
    expect(page.get_by_text("Ohne Skript")).to_have_count(0)
    page.unroute(f"{mailhelp.url}/mails")
    assert stayed(page)
    assert set(page.errors) <= {"Failed to load resource: net::ERR_FAILED",
                                "Failed to load resource: the server responded with a status of 500 "
                                "(Internal Server Error)",
                                "Failed to load resource: the server responded with a status of 503 "
                                "(Service Unavailable)"}


def test_after_the_session_ends_no_data_is_shown_or_loaded(page, mailhelp):
    sign_in(page, mailhelp)
    expect(page.locator(ELTERNABEND).first).to_be_attached()
    asked = []
    page.on("request", lambda request: asked.append(request.url) if "/api/stand" in request.url else None)
    page.context.clear_cookies()
    refresh(page)
    alert = page.get_by_role("alert")
    expect(alert).to_have_text("Sitzung abgelaufen. Bitte erneut anmelden.")
    expect(page.locator("main")).not_to_contain_text("Elternabend")
    expect(page.locator(".nav-count")).to_have_count(0)
    expect(page.get_by_role("link", name="Anmelden", exact=True)).to_have_attribute("href", "/anmelden")
    assert audit(page, "live-sitzung-abgelaufen-" + page.device, page.mobile) == []
    count = len(asked)
    refresh(page)
    page.wait_for_timeout(300)
    assert len(asked) == count  # nothing more is asked for
    # The state still answers, but the page itself is refused: the same end.
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/mails")
    save_mail(mailhelp.store, 9, "Hort <hort@x.test>", "Ferienbetreuung")
    page.route(f"{mailhelp.url}/mails", lambda route: route.fulfill(status=401, body="{}"))
    with page.expect_response(f"{mailhelp.url}/mails"):
        refresh(page)
    expect(alert).to_have_text("Sitzung abgelaufen. Bitte erneut anmelden.")
    expect(page.locator("main")).not_to_contain_text("Ferienbetreuung")
    page.unroute(f"{mailhelp.url}/mails")
    assert set(page.errors) <= {"Failed to load resource: the server responded with a status of 401 (Unauthorized)"}


def test_the_connections_page_shows_a_new_state_without_reloading(page, mailhelp):
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/einstellungen/verbindungen")
    card = page.locator("#google_calendar-1")
    expect(card).to_be_visible()
    mark(page)
    mailhelp.site.archive.metrics.observe(
        "access_check_failed", {"service": "google_calendar", "cause": "target_missing", "profile": 1})
    refresh(page)
    expect(card.locator("[data-level]").first).to_have_attribute("data-level", "action")
    assert stayed(page)
    assert page.errors == []


def test_other_pages_still_reload_but_never_over_typed_text(page, mailhelp):
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/verlauf")
    assert page.locator("body").get_attribute("data-live") is None
    page.evaluate("""() => { const field = document.createElement('textarea');
        field.setAttribute('aria-label', 'Notiz'); document.querySelector('main').append(field); }""")
    page.get_by_label("Notiz").fill("nicht verlieren")
    metrics = mailhelp.site.archive.metrics
    metrics.observe("access_check_failed", {"service": "google_calendar", "cause": "target_missing", "profile": 1})
    refresh(page)
    expect(page.locator("#verbindung")).to_have_text("Neue Daten – bitte neu laden")
    page.get_by_label("Notiz").fill("")
    # The reload is answered with 204, so the document and its script coverage stay.
    reloads = []
    page.route(f"{mailhelp.url}/verlauf", lambda route: reloads.append(route.request.url) or route.fulfill(status=204))
    refresh(page)
    for _ in range(50):
        if reloads:
            break
        page.wait_for_timeout(100)
    page.collect()
    assert reloads == [f"{mailhelp.url}/verlauf"]
    page.unroute(f"{mailhelp.url}/verlauf")
