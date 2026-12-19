"""9.10.10: joint acceptance of Planung 9.10 in real browsers (desktop, narrow and iPhone).

From the first sign-in through the connections to a changed proposal; two sessions whose updates never overwrite
typed input and whose parallel change shows as a conflict; a customer who sees only its own pages and settings.
Synthetic data and simulated services only; the one entry written is the one the test confirms explicitly.
"""
from __future__ import annotations

import re

from playwright.sync_api import expect

from checks import audit
from conftest import DEVICES, Page, act, item, sign_in
from tests.scenarios.web_scenario import mail_id

ELTERNABEND = f"#v-{mail_id(1)}-elternabend"
FORMULAR = f"#v-{mail_id(1)}-formular"


def open_editor(page, selector):
    """The card's editor: in the list on phones, in the detail pane on the desktop."""
    card = item(page, selector)
    card.get_by_text("Bearbeiten", exact=True).click()
    return card


def saved(page):
    expect(page.locator("[data-command-result] .notice:visible")
           .filter(has_text="Neue Version gespeichert").first).to_be_visible(timeout=20000)


def test_acceptance_from_the_first_sign_in_through_the_connections_to_a_changed_proposal(page, setup_server):
    mailhelp = setup_server
    sign_in(page, mailhelp)  # the first sign-in, with the code sent through Telegram
    expect(page.get_by_role("heading", name=re.compile("^Offene Entscheidungen"))).to_be_visible()
    expect(page.locator("#tagesuebersicht-karte")).to_be_visible()  # AP 11
    assert audit(page, "abnahme910-start-" + page.device, page.mobile) == []
    # AP 12/13/14: from the settings to the connections, each with its state, checked alone.
    page.goto(mailhelp.url + "/einstellungen")
    page.locator('main a[href="/einstellungen/verbindungen"]').first.click()
    expect(page.get_by_role("heading", name="Verbindungen", exact=True)).to_be_visible()
    card = page.locator("article.connection-card").first
    expect(card.locator(".conn-state")).to_be_visible()
    card.get_by_role("button", name="Jetzt prüfen", exact=True).click()
    expect(page.get_by_role("heading", name="Verbindungen", exact=True)).to_be_visible()
    assert audit(page, "abnahme910-verbindungen-" + page.device, page.mobile) == []
    # AP 19: the search finds the event; its hit opens the proposal.
    page.goto(mailhelp.url + "/suche")
    page.get_by_label("Suchwort").fill("Elternabend")
    page.get_by_role("button", name="Suchen", exact=True).click()
    expect(page.locator("#suche-event .count")).not_to_have_text("0")
    page.locator("#suche-event").locator("..").get_by_role("link", name="Elternabend Klasse 4b").click()
    expect(page.page).to_have_url(f"{mailhelp.url}/vorschlag/{mail_id(1)}/elternabend")
    # AP 21: changed on its card; a new version to confirm separately, nothing written.
    card = page.locator(ELTERNABEND)
    card.get_by_text("Bearbeiten", exact=True).click()
    card.get_by_label("Uhrzeit").fill("18:30")
    assert audit(page, "abnahme910-bearbeiten-" + page.device, page.mobile) == []
    card.get_by_role("button", name="Änderung speichern").click()
    saved(page)
    revised = mailhelp.dialog.repository.load_current(mail_id(1), "elternabend")
    assert revised.version == 2 and revised.start.isoformat() == "2026-10-21T18:30:00+02:00"
    assert revised.status == "pending_confirmation" and mailhelp.writer.created == []
    assert page.errors == []


def test_acceptance_two_sessions_keep_typed_input_and_show_a_parallel_change(page, mailhelp, browser):
    sign_in(page, mailhelp)
    context = browser.new_context(locale="de-DE", timezone_id="Europe/Berlin", service_workers="block",
                                  **DEVICES[page.device])
    other = Page(context.new_page(), page.device)
    try:
        sign_in(other, mailhelp)  # a second, separate session
        assert len(mailhelp.auth.sessions()) == 2
        draft = open_editor(other, FORMULAR)
        draft.get_by_label("Titel").fill("Formular am Montag abgeben")  # typed in session B, not sent
        # Session A confirms another proposal; B's next state request shows it and keeps the draft (AP 16).
        act(page, item(page, ELTERNABEND).get_by_role("button", name="Im Kalender anlegen"), "Angelegt.")
        other.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
        if other.mobile:
            expect(other.locator(".recent")).to_contain_text("Elternabend Klasse 4b")
        else:  # 9.10.5: with unsaved input in the detail pane the list waits instead of replacing anything
            assert other.locator(".detail-pane").evaluate("pane => pane.dataset.dirty") == "yes"
        expect(draft.get_by_label("Titel")).to_have_value("Formular am Montag abgeben")
        # Session A changes the proposal B is editing; B's save shows the conflict and saves nothing (AP 21).
        mine = open_editor(page, FORMULAR)
        mine.get_by_label("Titel").fill("Formular bis Freitag")
        mine.get_by_role("button", name="Änderung speichern").click()
        saved(page)
        other.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
        expect(draft.get_by_label("Titel")).to_have_value("Formular am Montag abgeben")
        draft.get_by_role("button", name="Änderung speichern").click()
        expect(other.get_by_role("heading", name="Vorschlag inzwischen geändert")).to_be_visible()
        expect(other.locator(".conflict-table")).to_contain_text("Formular bis Freitag")
        assert mailhelp.dialog.repository.load_current(mail_id(1), "formular").title == "Formular bis Freitag"
        assert audit(other, "abnahme910-konflikt-" + other.device, other.mobile) == []
        assert len(mailhelp.writer.created) == 1  # only the explicitly confirmed event
        assert page.errors == []
        assert [error for error in other.errors if "409 (Conflict)" not in error] == []
    finally:
        other.settle()
        context.close()


def test_acceptance_a_customer_sees_only_its_own_pages_and_settings(page, mailhelp):
    mailhelp.auth.enter_customer_mode("kunde")
    sign_in(page, mailhelp)
    expect(page.locator(ELTERNABEND).first).to_be_attached()  # the instance's own proposals
    links = page.locator("nav a[href]").evaluate_all("nodes => nodes.map(node => node.getAttribute('href'))")
    assert "/suche" in links and not {"/status", "/auswertung", "/abgleich"} & set(links)
    assert page.request.get(mailhelp.url + "/status").status == 403
    page.goto(mailhelp.url + "/suche?q=Zeitzone")
    settings = page.locator("#suche-settings").locator("..")
    hrefs = settings.locator("a[href]").evaluate_all("nodes => nodes.map(node => node.getAttribute('href'))")
    assert hrefs and not [href for href in hrefs if href.startswith("/einstellungen?")]  # no operator areas
    assert audit(page, "abnahme910-kunde-" + page.device, page.mobile) == []
    assert page.errors == []
