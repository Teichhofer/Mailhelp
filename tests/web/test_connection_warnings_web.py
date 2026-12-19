"""7.9.2: sign-in problems name the connection, its effect and its setup page (synthetic status only).

Since 9.8.9 they are page-wide notices (``problem_banners``) instead of an area above the lists.
"""
import json
from datetime import UTC, datetime

import pytest

from mailhelp.i18n import Locale, use_locale
from mailhelp.support.connection_health import STATE, ConnectionHealth, ConnectionProblem
from tests.fakes.problem_notices import connection_warnings as warnings
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.fakes.shared_web_auth import Browser

WHEN = datetime(2026, 11, 18, 20, 18, tzinfo=UTC)


def problem(key, service, code="refresh_denied", number=None):
    return ConnectionProblem(key=key, service=service, number=number, code=code, first_seen=WHEN, last_seen=WHEN,
                             sequence=1)


def save(web, *problems):
    web.store.save(STATE, ConnectionHealth(sequence=len(problems),
                                           problems={item.key: item for item in problems}).model_dump(mode="json"))


@pytest.mark.parametrize("path", ["/", "/?filter=events&q=nichts-passt", "/mails", "/mails?filter=tasks"])
def test_a_refused_google_renewal_is_shown_above_every_list(web, path):
    save(web, problem("google_oauth", "google_oauth"))
    page = web.browser.request("GET", path).body.decode()
    assert 'data-banner="connection:google_oauth:refresh_denied"' in page
    assert "<strong>Google-Anmeldung: Anmeldung fehlgeschlagen.</strong>" in page
    assert "Zuletzt fehlgeschlagen: 18.11.2026, 21:18 Uhr." in page  # in the configured zone
    # 9.10.2: the card of the profile on the connections page, with the way back to this page.
    assert 'href="/einstellungen/verbindungen?zurueck=%2F' in page and '#profil-1">Verbindung prüfen</a>' in page
    assert "abgelaufen" not in page.split('data-banner="connection:', 1)[1].split("</p>", 1)[0]
    assert page.index('data-banner="connection:') < page.index("</main>")


def test_without_problems_there_is_no_warning_area(web):
    for path in ("/", "/mails"):
        assert "data-banner" not in web.browser.request("GET", path).body.decode()


def test_open_pages_notice_a_new_problem_and_its_repair(web):
    """The pages poll /api/stand every 15 seconds; the fingerprint changes with the notices."""
    def fingerprint(query=""):
        return json.loads(web.browser.request("GET", "/api/stand" + query, accept="application/json").body)[
            "fingerprint"]

    before, mails = fingerprint(), fingerprint("?seite=mails")
    page = web.browser.request("GET", "/mails").body.decode()
    # 9.10.5: the mail list asks for its own state; pages loaded before 9.10.5 still ask for "verbindungen".
    assert 'data-state-url="/api/stand?seite=mails"' in page and f'data-fingerprint="{mails}"' in page
    assert fingerprint("?seite=verbindungen") == mails
    save(web, problem("imap:a1", "imap", "login_rejected", 2))
    changed = fingerprint("?seite=mails")
    assert fingerprint() != before and changed != mails
    assert f'data-fingerprint="{changed}"' in web.browser.request("GET", "/mails").body.decode()
    save(web)
    assert fingerprint() == before and fingerprint("?seite=mails") == mails


def test_warnings_need_the_web_sign_in(web):
    save(web, problem("google_oauth", "google_oauth"))
    stranger = Browser(web.app)
    for path in ("/", "/mails"):
        response = stranger.request("GET", path)
        assert response.status == 303 and b"Google-Anmeldung" not in response.body
    assert stranger.request("GET", "/api/stand?seite=verbindungen", accept="application/json").status == 401


def test_each_connection_names_its_effect_and_setup_page():
    problems = [problem("imap:a1", "imap", "login_rejected", 2), problem("imap:a2", "imap", "login_rejected"),
                problem("iserv:1", "iserv", "login_rejected", 1),
                problem("google_calendar", "google_calendar", "permission_denied", 2),
                problem("todoist", "todoist", "login_rejected", 1)]
    html = warnings(problems, "Europe/Berlin")
    assert html.count("system-banner") == 5
    assert "<strong>Postfach 2: Anmeldung abgelehnt.</strong> Neue Mails dieses Postfachs" in html
    assert "<strong>Postfach: Anmeldung abgelehnt.</strong>" in html and 'href="/einstellungen/verbindungen#postfaecher"' in html
    assert "<strong>IServ-Konto 1: Anmeldung abgelehnt.</strong> Neue Elternbriefe" in html
    assert 'href="/einstellungen/verbindungen#iserv-1"' in html and 'href="/einstellungen/verbindungen#imap-2"' in html
    assert ("<strong>Google Kalender (Zielprofil 2): Zugriff verweigert – eine nötige Berechtigung fehlt.</strong> "
            "Kalenderabgleich und Kalenderänderungen") in html
    assert "<strong>Todoist: Anmeldung abgelehnt.</strong> Abgleich und Anlage von Aufgaben" in html
    with use_locale(Locale.EN):
        english = warnings(problems[:1] + [problem("google_oauth", "google_oauth")], "Europe/Berlin")
    assert "<strong>Google sign-in: Sign-in failed.</strong>" in english and ">Check connection</a>" in english
    assert "Last failed: Nov 18, 2026, 21:18." in english
    assert warnings([], "UTC") == ""


@pytest.mark.parametrize("method,provider", [("gmail", "gmail"), ("microsoft", "microsoft")])
def test_mailbox_warning_reconnects_the_affected_mailbox_only(method, provider):
    problems = [problem("imap:account", "imap", "login_rejected", 2)]
    html = warnings(problems, "UTC", mailbox_auth={2: method})
    assert f'/postfach/oauth?provider={provider}&amp;mailbox=2' in html
    assert ">Postfach erneut verbinden</a>" in html
    with use_locale(Locale.EN):
        html = warnings(problems, "UTC", mailbox_auth={2: method})
        assert ">Reconnect mailbox</a>" in html
    assert '/postfach/oauth' not in warnings(problems, "UTC", mailbox_auth={2: "password"})
