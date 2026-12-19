"""9.8.9: a signed-in calendar without a chosen target is a notice on every page (synthetic events only).

9.10.2 (AP 15): a refused sign-in leads to the card of this connection and back to the page it was shown on.
"""
import re

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in

PENDING = {"service": "google_calendar", "error": "TargetPending: Angemeldet – Ziel auswählen",
           "cause": "target_pending", "profile": 1}


def test_a_pending_calendar_target_is_named_everywhere_and_leads_to_the_choice(page, mailhelp):
    metrics = mailhelp.site.archive.metrics
    metrics.observe("access_check_failed", PENDING)
    sign_in(page, mailhelp)
    notice = page.locator('[data-banner="access:google_calendar:1:target_pending"]')
    for path in ("/", "/mails", "/verlauf", "/status"):
        page.goto(mailhelp.url + path)
        # Once per page: the desktop's detail pane of the overview drops the notices of its loaded page.
        expect(notice).to_have_count(1)
        expect(notice).to_be_visible()
        expect(notice).to_contain_text("Google Kalender: Angemeldet, aber noch kein Ziel gewählt.")
    assert audit(page, "problem-banner-" + page.device, page.mobile) == []
    page.emulate_media(color_scheme="dark")
    assert audit(page, "problem-banner-dark-" + page.device, page.mobile) == []
    expect(notice.get_by_role("link", name="Ziel auswählen")).to_have_attribute(
        "href", "/google/kalender/wechseln?profile=1")
    metrics.observe("access_confirmed", {"service": "google_calendar", "profile": 1})
    page.reload()
    expect(notice).to_have_count(0)
    assert mailhelp.writer.created == []


def test_a_notice_leads_to_the_card_of_its_connection_and_back(page, setup_server):
    from mailhelp.support.connection_health import ConnectionHealthRecorder

    ConnectionHealthRecorder(setup_server.site.views.store).observe("authentication_failed",
                                                                    {"service": "google_calendar", "profile": 1})
    sign_in(page, setup_server)
    page.goto(setup_server.url + "/verlauf")
    notice = page.locator('[data-banner^="connection:google_calendar"]')
    notice.get_by_role("link", name="Verbindung prüfen", exact=True).click()
    page.wait_for_url(re.compile(r".*/einstellungen/verbindungen\?zurueck=%2Fverlauf#google_calendar-1$"))
    card = page.locator("#google_calendar-1")
    expect(card.locator(".conn-state")).to_have_attribute("data-level", "action")
    expect(card).to_be_in_viewport()
    assert audit(page, "problem-banner-target-" + page.device, page.mobile) == []
    page.get_by_role("link", name="Zurück", exact=True).click()
    page.wait_for_url(setup_server.url + "/verlauf")
    assert page.errors == [] and setup_server.writer.created == []
