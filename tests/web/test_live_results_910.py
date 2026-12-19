"""9.10.5 (Planung 9.10, AP 16): open decisions, mails and connections update without reloading.

The server side: every signed-in page names the state revision it was rendered at, every state answer names
its revision, and the mail list and the connections page have a refresh signal of their own. The browser side
is in ``ui_tests/test_ui_live_results.py``. Synthetic state only; nothing is written to a calendar or task list.
"""
from __future__ import annotations

import json
import re

from mailhelp.web.connections_site import PATH
from tests.fakes.customer_mode import signed_in
from tests.fakes.factories import build_mail_state
from tests.fakes.shared_connections import customer as customer  # noqa: F401 - the fixture
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.fakes.shared_web_auth import Browser
from tests.fakes.shared_web_v12 import configure

MISSING = {"service": "google_calendar", "cause": "target_missing", "profile": 1}


def state(browser, query=""):
    response = browser.request("GET", "/api/stand" + query, accept="application/json")
    assert response.status == 200, response.status
    return json.loads(response.body)


def body(browser, path):
    page = browser.request("GET", path).body.decode()
    return dict(re.findall(r' data-([a-z-]+)="([^"]*)"', re.search(r"<body[^>]*>", page).group(0)))


def test_every_state_answer_names_a_revision_that_only_grows(web):
    queries = ("", "?seite=hinweise", "?seite=mails", "?seite=verbindungen", "?seite=status", "?seite=zugaenge")
    first = [state(web.browser, query)["revision"] for query in queries]
    epoch, number = first[0].split(".")
    assert {item.split(".")[0] for item in first} == {epoch} and len(epoch) == 8
    web.store.save("mail-" + "c" * 24, build_mail_state("c" * 24).model_dump(mode="json"))
    later = state(web.browser)["revision"].split(".")
    assert later[0] == epoch and int(later[1]) > int(number)
    # A page names the revision it was rendered at, never a newer one than the next answer.
    shown, answered = body(web.browser, "/")["revision"].split("."), state(web.browser)["revision"].split(".")
    assert shown[0] == epoch and int(shown[1]) <= int(answered[1])


def test_revisions_of_two_processes_are_never_compared(web, tmp_path):
    from mailhelp.web.site import MailhelpSite

    other = MailhelpSite(type(web.app)(["127.0.0.1:1"]), web.auth, web.site.settings, "Europe/Berlin", web.logger,
                         web.site.views, web.commands)
    assert other.revision().split(".")[0] != web.site.revision().split(".")[0]
    assert other.revision().split(".")[1] == web.site.revision().split(".")[1]


def test_open_decisions_mails_and_connections_are_live_other_pages_reload(web, tmp_path):
    configure(web, tmp_path)
    for path, url in (("/", "/api/stand"), ("/mails", "/api/stand?seite=mails"),
                      (PATH, "/api/stand?seite=zugaenge")):
        data = body(web.browser, path)
        assert data["live"] == "yes" and data["state-url"] == url and data["revision"], path
        assert state(web.browser, url.removeprefix("/api/stand"))["fingerprint"] == data["fingerprint"], path
    for path in ("/status", "/verlauf", "/einstellungen"):
        data = body(web.browser, path)
        assert "live" not in data and data["revision"], path
    login = Browser(web.app).request("GET", "/anmelden").body.decode()
    assert "data-revision" not in login and "data-live" not in login


def test_the_mail_list_follows_its_mails_but_not_other_state(web):
    before = state(web.browser, "?seite=mails")["fingerprint"]
    web.store.save("web-ui-test", {"value": 1})
    web.store.save("runtime-test", {"value": 1})
    assert state(web.browser, "?seite=mails")["fingerprint"] == before
    web.store.save("mail-" + "d" * 24, build_mail_state("d" * 24).model_dump(mode="json"))
    changed = state(web.browser, "?seite=mails")["fingerprint"]
    assert changed != before and body(web.browser, "/mails")["fingerprint"] == changed


def test_the_connections_page_follows_its_states(web, tmp_path):
    configure(web, tmp_path)
    before = state(web.browser, "?seite=zugaenge")["fingerprint"]
    assert state(web.browser, "?seite=zugaenge")["fingerprint"] == before  # stable while nothing changes
    web.site.archive.metrics.observe("access_check_failed", MISSING)
    changed = state(web.browser, "?seite=zugaenge")
    assert changed["fingerprint"] != before and body(web.browser, PATH)["fingerprint"] == changed["fingerprint"]


def test_a_finished_check_changes_the_connections_page(profiled):
    browser, runtime = profiled.web.browser, profiled.runtime
    before = state(browser, "?seite=zugaenge")["fingerprint"]
    assert body(browser, PATH)["fingerprint"] == before
    runtime.update_profile_checks()
    runtime.diagnostics.checks["calendar:2"] = lambda _actor: ("ready", "")
    session = profiled.web.auth.sessions()[0].id
    runtime.diagnostics.run(session, "calendar:2", runtime.diagnostics.state().version, "probe-live-1")
    after = state(browser, "?seite=zugaenge")["fingerprint"]
    assert after != before and body(browser, PATH)["fingerprint"] == after


def test_customers_follow_their_connections_without_the_operator_ones(customer):  # noqa: F811
    browser = customer.web.browser
    data = body(browser, PATH)
    assert data["live"] == "yes" and state(browser, "?seite=zugaenge")["fingerprint"] == data["fingerprint"]


def test_the_state_needs_a_live_session(web):
    stranger = Browser(web.app)
    for query in ("?seite=mails", "?seite=zugaenge", ""):
        assert stranger.request("GET", "/api/stand" + query, accept="application/json").status == 401
    second = signed_in(web)
    assert state(second, "?seite=mails")["fingerprint"] == state(web.browser, "?seite=mails")["fingerprint"]
