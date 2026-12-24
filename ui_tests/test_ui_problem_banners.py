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


def test_problem_link_picks_the_current_incident_and_expires(page, mailhelp):
    metrics = mailhelp.site.archive.metrics
    metrics.observe("access_check_failed", PENDING)
    sign_in(page, mailhelp)
    notice = page.locator('[data-banner="access:google_calendar:1:target_pending"]')
    notice.get_by_role("link", name="Problemübersicht").click()
    page.wait_for_url(re.compile(r"/probleme\?fall=[a-f0-9]+$"))
    expect(page.get_by_role("heading", name="Problemübersicht")).to_be_visible()
    expect(page.locator("article").get_by_role("link", name="Ziel auswählen")).to_be_visible()
    assert audit(page, "problem-overview-" + page.device, page.mobile) == []
    metrics.observe("access_confirmed", {"service": "google_calendar", "profile": 1})
    page.reload()
    expect(page.get_by_text("Keine aktuellen Probleme in dieser Ansicht.")).to_be_visible()
    page.get_by_role("link", name="Alle Probleme anzeigen").click()
    page.wait_for_url(mailhelp.url + "/probleme")
    assert mailhelp.writer.created == []


def test_problem_overview_english_customer_has_no_operator_links(page, mailhelp):
    mailhelp.auth.enter_customer_mode("sample")
    token = mailhelp.auth._new_session("sample", "customer")
    page.context.add_cookies([{"name": "mh_session", "value": token, "url": mailhelp.url},
                              {"name": "mailhelp_lang", "value": "en", "url": mailhelp.url}])
    mailhelp.site.archive.metrics.observe("access_check_failed", PENDING)
    page.goto(mailhelp.url + "/probleme")
    expect(page.get_by_role("heading", name="Problem overview")).to_be_visible()
    expect(page.locator("article").filter(has_text="Google Calendar")).to_be_visible()
    expect(page.locator('a[href="/status"]')).to_have_count(0)
    assert page.request.get(mailhelp.url + "/status").status == 403
    assert audit(page, "problem-customer-en-" + page.device, page.mobile, language="en") == []
    assert mailhelp.writer.created == []
