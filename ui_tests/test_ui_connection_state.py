"""9.10.0 (Planung 9.10, AP 14): the four connection states in the light and the dark view.

Each state is told by colour, symbol and text; the audit measures contrast and sizes in both views, the
symbol is hidden from assistive technology and the text alone names the state. Synthetic connections.
"""
from playwright.sync_api import expect

from checks import audit
from conftest import sign_in

TEXTS = {"ok": "Funktionsfähig", "limited": "Eingeschränkt", "action": "Handlung nötig", "unchecked": "Ungeprüft"}


def _row(page, label):
    return page.locator("dt", has_text=label).locator("xpath=following-sibling::dd[1]").locator(".conn-state")


def test_the_four_states_are_told_apart_in_both_views_without_colour(page, setup_server):
    from mailhelp.support.connection_health import ConnectionHealthRecorder

    site = setup_server.site
    metrics = site.archive.metrics
    metrics.observe("messages_discovered", {"service": "imap", "mailbox": 1, "folder": "INBOX"})
    metrics.observe("access_check_failed", {"service": "todoist", "profile": 1, "cause": "timeout"})
    ConnectionHealthRecorder(site.views.store).observe("authentication_failed",
                                                      {"service": "google_calendar", "profile": 1})
    sign_in(page, setup_server)
    page.goto(setup_server.url + "/status")
    page.get_by_text("Betriebsdetails und Zähler anzeigen", exact=True).click()
    rows = {"ok": _row(page, "IMAP 1"), "limited": _row(page, "Aufgaben · "),
            "action": _row(page, "Kalender · "), "unchecked": _row(page, "Telegram")}
    for scheme in ("light", "dark"):
        page.emulate_media(color_scheme=scheme)
        for level, badge in rows.items():
            expect(badge).to_have_attribute("data-level", level)
            # Without colour: the visible words and the symbol differ; the symbol is not read aloud.
            expect(badge).to_contain_text(TEXTS[level])
            expect(badge.locator(".conn-symbol")).to_have_attribute("aria-hidden", "true")
        colours = {level: badge.evaluate("node => getComputedStyle(node).color") for level, badge in rows.items()}
        assert len(set(colours.values())) == 4, (scheme, colours)
        assert audit(page, f"connection-states-{scheme}-" + page.device, page.mobile) == []
    symbols = {badge.locator(".conn-symbol").inner_text() for badge in rows.values()}
    assert len(symbols) == 4
    assert page.errors == [] and setup_server.writer.created == []
