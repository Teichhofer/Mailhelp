"""9.10.1 (Planung 9.10, AP 13): every connection on one page, per account and profile.

Before 9.10.1 the state of a connection, its target and the way to repair it lay on four pages (status,
mailboxes, target profiles, ``/diagnose``); two Google profiles could only be checked together. Synthetic
configuration and checks only; no provider is called and nothing is written.
"""
from __future__ import annotations

import re

import pytest
import yaml

from mailhelp.config import Settings
from mailhelp.support.connection_health import ConnectionHealthRecorder
from mailhelp.web.connections_site import CHECK, PATH
from tests.fakes.shared_connections import HOSTED, apply, two_google
from tests.fakes.shared_connections import customer as customer  # noqa: F401 - the fixture
from tests.fakes.shared_profiles import settings as profile_settings


def card(page, key):
    found = re.search(r'<article class="card connection-card" id="' + re.escape(key) + r'">(.*?)</article>', page,
                      re.S)
    assert found, key
    return found.group(1)


def level(html):
    return re.search(r'data-level="(\w+)"', html).group(1)


def test_acceptance_two_google_profiles_are_checked_and_repaired_separately(profiled):
    two_google(profiled)
    web = profiled.web
    ConnectionHealthRecorder(web.site.views.store).observe(
        "token_refresh_denied", {"service": "google_oauth", "profile": 2, "binding_generation": "g2"})
    page = web.browser.request("GET", PATH).body.decode()
    first, second = card(page, "google_calendar-1"), card(page, "google_calendar-2")
    assert "/google/verbinden?profile=1" in first and "/google/verbinden?profile=2" not in first
    assert "/google/verbinden?profile=2" in second and "/google/kalender/wechseln?profile=2" in second
    assert level(second) == "action" and level(first) != "action"
    assert "verein@group.test" in second and "primary" in first
    assert "Zielprofil Verein (2)" in page
    calls = []
    profiled.runtime.profile_check = lambda number, role: calls.append((number, role)) or ("ready", "")
    form = web.form(PATH, action=CHECK, name="calendar:2")
    response = web.browser.request("POST", CHECK, form)
    assert response.status == 303 and response.headers["Location"] == PATH
    assert calls == [(2, "calendar")]  # only the chosen profile is checked
    tasks = web.form(PATH, action=CHECK, name="tasks:1")
    assert web.browser.request("POST", CHECK, tasks).status == 303 and calls[-1] == (1, "tasks")
    assert web.writer.created == 0


def test_customers_see_their_own_connections_and_operator_pages_stay_closed(customer):
    two_google(customer, iserv={"accounts": [{"id": 1, "label": "Schule", "server": "https://schule.test/iserv"}]})
    browser = customer.web.browser
    page = browser.request("GET", PATH).body.decode()
    for key in ("imap-1", "imap-2", "google_calendar-1", "google_calendar-2", "google_tasks-2", "iserv-1"):
        card(page, key)
    assert 'id="telegram"' not in page
    for operator_page in ("/einstellungen/iserv", "/diagnose", "/einstellungen?bereich=zugangsdaten"):
        assert f'href="{operator_page}' not in page, operator_page
    assert "Eigene Verbindungen prüfen" in page
    for path in ("/diagnose", "/einstellungen/iserv", "/einstellungen/zugangsdaten", "/status"):
        assert browser.request("GET", path).status == 403, path
    form = customer.web.form(PATH, action=CHECK, name="calendar:2")
    assert browser.request("POST", "/diagnose/pruefen", {**form, "version": "0"}).status == 403
    assert 'href="/einstellungen/verbindungen"' in browser.request("GET", "/einstellungen").body.decode()


def test_the_operator_sees_every_connection_with_target_scope_and_its_own_pages(profiled):
    raw = profile_settings(profiled.tmp_path).model_dump(mode="json")
    raw["imap"]["mailboxes"].append({"id": 3, "label": "Google", "host": "imap.gmail.com", "port": 993,
                                     "folders": ["INBOX", "Wichtig"], "auth_method": "gmail",
                                     "oauth_connection": "a" * 32, "enabled": False})
    raw["target_profiles"] = [{"id": 2, "label": "Arbeit", "calendar_provider": "caldav",
                               "caldav_calendar_url": "https://dav.example.test/user/secret-path/",
                               "task_provider": "todoist", "todoist_project": "Arbeit"}]
    raw["iserv"] = {"accounts": [{"id": 1, "label": "Schule", "server": "https://schule.test/iserv"}]}
    raw["hosted_auth"] = HOSTED  # a mailbox signs in with OAuth only through the hosted service
    apply(profiled, Settings.model_validate(raw))
    web = profiled.web
    page = web.browser.request("GET", PATH).body.decode()
    assert "dav.example.test" in card(page, "caldav_calendar-2") and "secret-path" not in page
    assert "Termine nach Bestätigung eintragen" in card(page, "caldav_calendar-2")
    assert "/postfach/oauth?provider=gmail&amp;mailbox=3" in card(page, "imap-3")
    assert "imap.gmail.com · INBOX, Wichtig" in card(page, "imap-3")
    disabled = card(page, "imap-3")
    assert "deaktiviert" in disabled and CHECK not in disabled and CHECK in card(page, "imap-2")
    assert 'href="/einstellungen/iserv"' in card(page, "iserv-1") and "schule.test" in card(page, "iserv-1")
    assert 'href="/einstellungen?bereich=zugangsdaten"' in card(page, "telegram")
    assert CHECK not in card(page, "telegram") and CHECK not in card(page, "iserv-1")
    assert 'href="/einstellungen/verbindungen"' in web.browser.request("GET", "/einstellungen").body.decode()
    with_profile = web.form(PATH, action=CHECK, name="calendar:2")
    assert with_profile["zurueck"] == PATH


def test_without_configuration_or_setup_runtime_the_page_still_answers(profiled):
    web = profiled.web
    web.site.setup_page.runtime = None
    page = web.browser.request("GET", PATH).body.decode()
    assert CHECK not in page and "Eigene Verbindungen prüfen" not in page and 'id="imap-1"' in page
    # Without the hosted sign-in the profile page repairs a calendar; there is no reconnect link.
    assert "/google/verbinden" not in page and 'href="/einstellungen/zielprofile"' in card(page, "google_calendar-1")
    web.site.archive.configuration = None
    page = web.browser.request("GET", PATH)
    assert page.status == 200 and "Konfigurationsdienst nicht verfügbar." in page.body.decode()


def test_a_check_returns_only_to_the_connections_page(profiled):
    web = profiled.web
    form = web.form(PATH, action=CHECK, name="imap:1")
    assert web.browser.request("POST", CHECK, form).headers["Location"] == PATH
    form = web.form(PATH, action=CHECK, name="imap:1")
    elsewhere = {**form, "zurueck": "https://example.invalid/"}
    assert web.browser.request("POST", CHECK, elsewhere).headers["Location"] == "/einstellungen/postfaecher"
