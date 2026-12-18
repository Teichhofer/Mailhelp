"""9.10.2 (Planung 9.10, AP 15): every notice leads to the place that solves it, for every role.

Before 9.10.2 a refused sign-in of profile 2, a missing CalDAV target and a broken IServ login all led to
general setup pages; a customer was sent to pages only the operator may open and ended at a refusal, and
all failed mails opened the whole failure list. Synthetic facts and simulated services only; no provider is
called and nothing is written.
"""
from __future__ import annotations

import html as markup
import re
from datetime import UTC, datetime, timedelta
from urllib.parse import parse_qs, urlsplit

import pytest

from mailhelp.domain.mail import MailState
from mailhelp.domain.processing import ProcessingError
from mailhelp.i18n import Locale, use_locale
from mailhelp.runtime.update_check import CheckResult, VersionResult
from mailhelp.runtime.watchdog import Incident
from mailhelp.support.access_problems import AccessProblem
from mailhelp.support.connection_health import STATE, ConnectionExpiry, ConnectionHealth, ConnectionProblem
from mailhelp.web.banners import render_banners
from mailhelp.web.connections_site import PATH, back_link
from mailhelp.web.hosted_google_site import HostedGoogleSite, HostedProfiles
from mailhelp.web.permissions import customer_may_link
from mailhelp.web.problem_banners import CONNECTIONS, ProblemFacts, connection_link, problem_banners
from tests.fakes.customer_mode import signed_in
from tests.fakes.hosted_web import Profiles, central, connect, fields  # noqa: F401 - central is a fixture
from tests.fakes.shared_connections import customer as customer  # noqa: F401 - the fixture
from tests.fakes.shared_connections import two_google
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import mail_id

WHEN = datetime(2026, 12, 15, 6, 12, tzinfo=UTC)
ONLY_OPERATOR = "Das kann nur der Betreiber beheben; bitte ihn informieren."


def access(service, cause, number=1):
    return AccessProblem(service, number, cause, WHEN)


def connection(key, service, number=None, code="login_rejected"):
    return ConnectionProblem(key=key, service=service, number=number, code=code, first_seen=WHEN, last_seen=WHEN,
                             sequence=1)


def stall(outcome):
    return Incident(worker="mail", activity="fetch", detected_at=WHEN, silent_seconds=900, allowed_seconds=600,
                    outcome=outcome)


# Every kind of notice ``problem_banners`` knows, each with the facts that raise it.
KINDS = {
    "sign-in-mailbox": {"connections": (connection("imap:" + "a" * 24, "imap", 1),)},
    "sign-in-mailbox-oauth": {"connections": (connection("google_oauth:mailbox-1", "google_oauth", 1),),
                              "mailbox_auth": {1: "gmail"}},
    "sign-in-iserv": {"connections": (connection("iserv:2", "iserv", 2),)},
    "sign-in-profile": {"connections": (connection("google_oauth:2", "google_oauth", 2, "refresh_denied"),)},
    "sign-in-profile-hosted": {"connections": (connection("google_oauth:2", "google_oauth", 2, "refresh_denied"),),
                               "hosted": True},
    "sign-in-writer": {"connections": (connection("todoist", "todoist", 1),)},
    "expiry": {"expiring": (ConnectionExpiry(key="microsoft_oauth:2", service="microsoft_oauth", number=2,
                                             expires=WHEN + timedelta(days=2)),)},
    "expiry-hosted": {"expiring": (ConnectionExpiry(key="microsoft_oauth:2", service="microsoft_oauth", number=2,
                                                    expires=WHEN + timedelta(days=2)),), "hosted": True},
    "access-llm": {"access": (access("llm", "login_rejected"),)},
    "access-telegram": {"access": (access("telegram", "login_rejected"),)},
    "access-iserv": {"access": (access("iserv", "login_rejected", 3),)},
    "access-writer": {"access": (access("caldav_calendar", "login_rejected", 2),)},
    "access-writer-hosted": {"access": (access("google_tasks", "auth_reconnect", 2),), "hosted": True},
    "missing-calendar": {"access": (access("google_calendar", "target_pending", 2),)},
    "missing-target": {"access": (access("caldav_tasks", "read_only"),)},
    "missing-target-hosted": {"access": (access("outlook_calendar", "target_missing", 2),), "hosted": True},
    "folders": {"imap_errors": ({"account_id": "b" * 24, "required": True},)},
    "failed-mails": {"failed_mails": 3},
    "failed-group": {"failed_mails": 3, "failure_group": "ab12cd34"},
    "damaged": {"damaged": 1},
    "quarantined": {"quarantined": 1},
    "stall-open": {"stalls": (stall("blocked"),)},
    "stall-resumed": {"stalls": (stall("resumed"),)},
    "push": {"push_warnings": ("Web-Push: Schlüssel geändert.",)},
    "self-test": {"update_check": VersionResult(version="9.10.2", checked_at=WHEN, checks=[
        CheckResult(name="config", status="limited", cause="eine Warnung")])},
    "restart": {"restart_pending": True},
}

# The place each kind leads the operator to; None for a notice without a link.
OPERATOR_TARGETS = {
    "sign-in-mailbox": f"{CONNECTIONS}#imap-1",
    "sign-in-mailbox-oauth": "/postfach/oauth?provider=gmail&mailbox=1",
    "sign-in-iserv": f"{CONNECTIONS}#iserv-2",
    "sign-in-profile": f"{CONNECTIONS}#profil-2",
    "sign-in-profile-hosted": "/google/verbinden?profile=2",
    "sign-in-writer": f"{CONNECTIONS}#todoist-1",
    "expiry": f"{CONNECTIONS}#profil-2",
    "expiry-hosted": "/microsoft/verbinden?profile=2",
    "access-llm": "/einstellungen/zugangsdaten",
    "access-telegram": "/einstellungen/zugangsdaten",
    "access-iserv": f"{CONNECTIONS}#iserv-3",
    "access-writer": f"{CONNECTIONS}#caldav_calendar-2",
    "access-writer-hosted": "/google/verbinden?profile=2",
    "missing-calendar": "/google/kalender/wechseln?profile=2",
    "missing-target": "/einstellungen/zielprofile",
    "missing-target-hosted": "/microsoft/verbinden?profile=2",
    "folders": "/status#imap-fehler",
    "failed-mails": "/mails?state=failed",
    "failed-group": "/mails?state=failed&gruppe=ab12cd34",
    "damaged": "/status",
    "quarantined": None,
    "stall-open": "/einstellungen/neustarten",
    "stall-resumed": None,
    "push": "/einstellungen/benachrichtigungen",
    "self-test": None,
    "restart": "/einstellungen/neustarten",
}
# What the customer is led to instead, where it differs; "alternative" is the plain hint without a link.
CUSTOMER_TARGETS = {"access-llm": "alternative", "access-telegram": "alternative", "folders": f"{CONNECTIONS}#postfaecher"}
OPERATOR_ONLY_KINDS = {"damaged", "quarantined", "push", "self-test"}


def banners(kind, *, operator, back=""):
    return problem_banners(ProblemFacts(**KINDS[kind]), "Europe/Berlin", operator=operator, back=back)


def test_the_matrix_covers_every_kind_and_both_roles():
    assert set(KINDS) == set(OPERATOR_TARGETS)
    assert set(CUSTOMER_TARGETS) <= set(KINDS) and OPERATOR_ONLY_KINDS <= set(KINDS)


@pytest.mark.parametrize("kind", sorted(KINDS))
def test_acceptance_every_notice_leads_the_operator_to_its_solution(kind):
    (banner,) = banners(kind, operator=True)
    assert (banner.action_href or None) == OPERATOR_TARGETS[kind]
    assert ONLY_OPERATOR not in banner.text
    if banner.action_href:
        assert banner.action_label


@pytest.mark.parametrize("kind", sorted(KINDS))
def test_acceptance_a_customer_never_ends_at_a_refusal(kind):
    shown = banners(kind, operator=False)
    if kind in OPERATOR_ONLY_KINDS:
        assert shown == ()
        return
    (banner,) = shown
    expected = CUSTOMER_TARGETS.get(kind, OPERATOR_TARGETS[kind])
    if expected == "alternative":
        assert banner.action_href == "" and banner.action_label == ""
        assert banner.text.endswith(" " + ONLY_OPERATOR)
    else:
        assert (banner.action_href or None) == expected
        assert ONLY_OPERATOR not in banner.text
    for href in (banner.action_href, banner.secondary_href):
        assert not href or customer_may_link(href), (kind, href)


def test_a_refused_second_link_is_left_out_for_the_customer(monkeypatch):
    refused = {"/mails/fehler/alle"}
    monkeypatch.setattr("mailhelp.web.problem_banners.customer_may_link",
                        lambda href: urlsplit(href).path not in refused)
    (banner,) = banners("failed-group", operator=False)
    assert banner.secondary_href == "" and banner.secondary_label == ""
    assert banner.action_href == "/mails?state=failed&gruppe=ab12cd34"
    (operator,) = banners("failed-group", operator=True)
    assert operator.secondary_href == "/mails/fehler/alle?aktion=retry"


def test_the_alternative_is_translated():
    with use_locale(Locale.EN):
        (banner,) = banners("access-telegram", operator=False)
    assert banner.text.endswith("Only the operator can fix this; please let them know.")


def test_links_to_the_connections_page_keep_the_way_back():
    (banner,) = banners("sign-in-iserv", operator=True, back="/mails")
    assert banner.action_href == f"{CONNECTIONS}?zurueck=%2Fmails#iserv-2"
    (same,) = banners("sign-in-iserv", operator=True, back=CONNECTIONS)
    assert same.action_href == f"{CONNECTIONS}#iserv-2"  # no way back to the page itself
    (other,) = banners("missing-calendar", operator=True, back="/mails")
    assert other.action_href == "/google/kalender/wechseln?profile=2"  # only connections links carry it
    (plain,) = banners("restart", operator=True, back="/mails")
    assert plain.action_href == "/einstellungen/neustarten"


@pytest.mark.parametrize(("service", "key", "number", "anchor"), [
    ("imap", "imap:x", 2, "imap-2"), ("imap", "imap", None, "postfaecher"),
    ("microsoft_oauth", "microsoft_oauth:mailbox-3", 3, "imap-3"), ("iserv", "iserv:1", 1, "iserv-1"),
    ("google_oauth", "google_oauth", None, "profil-1"), ("notion", "notion", None, "notion-1"),
])
def test_each_connection_has_its_card(service, key, number, anchor):
    assert connection_link(service, key, number) == f"{CONNECTIONS}#{anchor}"


@pytest.mark.parametrize(("query", "shown"), [
    ("zurueck=%2Fmails%3Fstate%3Dfailed", False), ("zurueck=%2Fverlauf", True), ("zurueck=%2F", True),
    ("zurueck=%2F%2Fevil.example", False), ("zurueck=https%3A%2F%2Fevil.example", False),
    ("zurueck=%2Feinstellungen%2Fverbindungen", False), ("zurueck=javascript%3Aalert(1)", False), ("", False),
])
def test_only_a_page_of_this_instance_is_a_way_back(query, shown):
    assert (back_link(query) != "") is shown


def anchors(page):
    return set(re.findall(r'\sid="([^"]+)"', page))


def follow(browser, href):
    response = browser.request("GET", href.partition("#")[0])
    assert response.status == 200, (href, response.status)
    return response.body.decode()


def test_acceptance_the_cards_and_sections_the_notices_name_exist(profiled):
    two_google(profiled)
    page = follow(profiled.web.browser, PATH)
    found = anchors(page)
    for kind in ("sign-in-mailbox", "sign-in-profile", "expiry"):
        (banner,) = banners(kind, operator=True)
        assert banner.action_href.partition("#")[2] in found, kind
    assert {"postfaecher", "imap-1", "imap-2", "profil-1", "profil-2", "google_calendar-2", "betrieb"} <= found


def test_acceptance_a_notice_on_a_page_leads_to_the_card_and_back(profiled):
    two_google(profiled)
    browser = profiled.web.browser
    (banner,) = banners("sign-in-mailbox", operator=True, back="/verlauf")
    page = follow(browser, banner.action_href)
    assert 'href="/verlauf">Zurück</a>' in page and 'id="imap-1"' in page
    assert 'href="/einstellungen/verbindungen"' not in back_link(urlsplit(banner.action_href).query)
    assert "Zurück</a>" not in follow(browser, PATH)


def test_acceptance_a_missing_calendar_opens_the_choice_and_an_expired_grant_the_sign_in(web, central):
    client = central.client("anna")
    profiles = Profiles()
    HostedGoogleSite(web.site, web.store, lambda: client, HostedProfiles(profiles.draft, profiles.save, profiles.target),
                     "/einrichtung", transport=central.transport("anna"))
    web.auth.enter_customer_mode("kunde-a")
    web.browser = signed_in(web)
    web.profiles, web.central = profiles, central
    try:
        facts = ProblemFacts(connections=(connection("google_oauth:1", "google_oauth", 1, "refresh_denied"),),
                             hosted=True)
        (expired,) = problem_banners(facts, "UTC", operator=False)
        assert expired.action_href == "/google/verbinden?profile=1"
        assert "Google" in web.browser.request("GET", expired.action_href).body.decode()
        returned = connect(web)
        web.browser.request("POST", "/einrichtung/google/abschluss",
                            fields(returned.body.decode(), "/einrichtung/google/abschluss"))
        first = web.browser.request("GET", "/google/kalender").body.decode()
        web.browser.request("POST", "/google/kalender", {**fields(first, "/google/kalender"),
                                                         "calendar": "familie@group.calendar.google.com"})
        # The chosen calendar was deleted later: the notice opens the choice of another one.
        (calendar,) = problem_banners(ProblemFacts(access=(access("google_calendar", "target_missing"),)), "UTC",
                                      operator=False)
        choice = web.browser.request("GET", calendar.action_href)
        assert choice.status == 200 and 'name="calendar"' in choice.body.decode()
    finally:
        client.close()


def fail(web, number, stage):
    state = web.store.load_model("mail-" + mail_id(number), MailState)
    state.error = ProcessingError(code="llm_schema_validation_exhausted", stage=stage, occurred_at=WHEN,
                                  retryable=True)
    web.store.save("mail-" + mail_id(number), state.model_dump(mode="json"))


def notice_link(page, banner_id):
    found = re.search(r'data-banner="' + re.escape(banner_id) + r'">.*?href="([^"]+)">Fehler ansehen</a>', page, re.S)
    assert found, banner_id
    return markup.unescape(found.group(1))


def test_acceptance_a_failure_group_opens_exactly_its_mails(web):
    fail(web, 7, "action_router")
    fail(web, 6, "action_router")
    web.site.refresh_overview()
    link = notice_link(web.browser.request("GET", "/verlauf").body.decode(), "failed-mails:2")
    (group,) = web.site.archive.queries.failure_groups()
    assert link == f"/mails?state=failed&gruppe={group['id']}"
    listed = web.browser.request("GET", link).body.decode()
    assert mail_id(7) in listed and mail_id(6) in listed
    fail(web, 5, "summary")  # a second cause: the notice opens all failed mails again
    web.site.refresh_overview()
    assert notice_link(web.browser.request("GET", "/").body.decode(), "failed-mails:3") == "/mails?state=failed"


def test_without_failed_mails_no_group_is_looked_up(web, monkeypatch):
    monkeypatch.setattr(web.site.archive.queries, "failure_groups", lambda: pytest.fail("looked up"))
    assert web.site.problem_facts().failure_group == ""


def test_acceptance_the_customer_follows_every_link_without_refusal(customer):
    two_google(customer)
    browser = customer.web.browser
    for kind in sorted(set(KINDS) - OPERATOR_ONLY_KINDS):
        for banner in banners(kind, operator=False, back="/"):
            for href in (banner.action_href, banner.secondary_href):
                if href and not href.startswith("/mails/fehler/alle"):  # a POST confirmation page, not a GET target
                    response = browser.request("GET", href.partition("#")[0])
                    assert response.status != 403, (kind, href)
    page = render_banners(banners("access-telegram", operator=False))
    assert "/einstellungen/zugangsdaten" not in page and ONLY_OPERATOR in page


def test_the_page_frame_passes_the_page_as_the_way_back(web):
    problem = connection("iserv:1", "iserv", 1)
    web.store.save(STATE, ConnectionHealth(sequence=1, problems={"iserv:1": problem}).model_dump(mode="json"))
    page = web.browser.request("GET", "/verlauf").body.decode()
    assert 'href="/einstellungen/verbindungen?zurueck=%2Fverlauf#iserv-1"' in page
