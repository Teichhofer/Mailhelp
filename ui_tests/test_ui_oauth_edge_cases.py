"""9.1.30: real-browser Playwright tests for 9.0 Staged OAuth edge and error cases."""
from __future__ import annotations

from html import escape
from urllib.parse import parse_qs, urlencode

import httpx
import pytest
from playwright.sync_api import expect

from inboxstride_auth.http_api import public
from mailhelp.app import bootstrap
from mailhelp.app.oauth_profile_runtime import ProfileOAuthRuntime
from mailhelp.web.hosted_google_site import HostedGoogleSite
from mailhelp.web.http import Response
from tests.fakes.hosted_google import Central
from tests.fakes.initial_harness import InitialHarness
from tests.fakes.shared_web_auth import SECRET


def _setup_oauth_environment(https_browser, tmp_path, monkeypatch, width: int = 1366):
    transport = https_browser(width)
    page = transport.page
    (tmp_path / "hub").mkdir()
    central = Central(tmp_path / "hub")
    central.calendars.append(
        {"id": "arbeit@group.calendar.google.com", "summary": "Arbeit", "accessRole": "owner"}
    )
    monkeypatch.setattr(
        "mailhelp.external.hosted_oauth.mtls_transport",
        lambda settings: central.transport(settings.instance_id),
    )
    monkeypatch.setattr(
        bootstrap,
        "HostedGoogleSite",
        lambda *args, **kwargs: HostedGoogleSite(*args, **kwargs, transport=central.transport("anna")),
    )

    def google(request):
        if request.url.host == "openidconnect.googleapis.com":
            return httpx.Response(200, json={"sub": "synthetic-account"})
        return central.transport("anna").handle_request(request)

    monkeypatch.setattr(
        bootstrap,
        "ProfileOAuthRuntime",
        lambda *args, **kwargs: ProfileOAuthRuntime(*args, **kwargs, transport=httpx.MockTransport(google)),
    )
    for key, value in {
        "URL": "https://auth-intern.inboxstride.example:8443",
        "CERT": "synthetic.pem",
        "KEY": "synthetic.key",
        "CA": "synthetic-ca.pem",
    }.items():
        monkeypatch.setenv("MAILHELP_HOSTED_AUTH_" + key, value)
    monkeypatch.setenv("MAILHELP_WEB_SECRET", SECRET)
    monkeypatch.setenv("MAILHELP_HOSTED_AUTH_INSTANCE", "anna")
    harness = InitialHarness(tmp_path / "anna")
    harness.app.allowed_hosts = frozenset({"anna.inboxstride.example"})
    harness.setup.save(harness.actor, harness.form(1, password="synthetic-browser-password"))
    harness.setup.save(
        harness.actor,
        harness.form(
            2,
            **{
                "imap.host": "imap.example.test",
                "IMAP_USERNAME": "user@example.test",
                "IMAP_PASSWORD": "synthetic-imap-password",
            },
        ),
    )
    harness.setup.save(harness.actor, harness.form(3, OPENROUTER_API_KEY="synthetic-key"))
    page.context.add_cookies(
        [
            {
                "name": "mh_session",
                "value": harness.token,
                "url": "https://anna.inboxstride.example",
                "sameSite": "Strict",
            }
        ]
    )
    return transport, page, central, harness


@pytest.mark.parametrize("width", [1366, 390])
def test_google_calendar_switch_consent_failure_and_disconnect(https_browser, tmp_path, monkeypatch, width):
    transport, page, central, harness = _setup_oauth_environment(https_browser, tmp_path, monkeypatch, width)
    consent_mode = {"error": None}
    origin = "https://anna.inboxstride.example"

    def bridge(request):
        if request.host == "accounts.google.com":
            if request.path == "/favicon.ico":
                return Response(204)
            query = parse_qs(request.query)
            params = (
                {"state": query["state"][0], "error": consent_mode["error"]}
                if consent_mode["error"]
                else {"state": query["state"][0], "code": "good"}
            )
            callback = query["redirect_uri"][0] + "?" + urlencode(params)
            return Response.html(
                200,
                '<html><title>Synthetic Google consent</title><a href="'
                + escape(callback, quote=True)
                + '">Synthetic consent</a></html>',
            )
        if request.host == "auth.inboxstride.de":
            answer = public(central.service, request.method, request.path + "?" + request.query, lambda *_: None)
            return Response(answer.status, answer.body, headers=answer.headers)
        if request.host == "anna.inboxstride.example":
            return harness.app(request)
        return Response.text(404, "Synthetic host missing")

    transport.dispatch = bridge
    try:
        # 1. Connect Google (with two writable calendars, Google asks to pick one).
        page.goto(origin + "/google/verbinden?profile=1")
        page.get_by_role("button", name="Weiter zu Google", exact=True).click()
        page.get_by_role("link", name="Synthetic consent").click()
        page.wait_for_url(origin + "/google/kalender?auftrag=*")
        if page.locator("select[name='google_calendar']").count():
            page.locator("select[name='google_calendar']").select_option("familie@group.calendar.google.com")
            page.get_by_role("button", name="Ziel auswählen", exact=True).click()
            page.wait_for_url(origin + "/google/kalender?auftrag=*")
        expect(page.locator("p[role=status]").first).to_have_text("Verbunden")
        conn_id = harness.setup.state().config["targets"]["google_connection"]
        assert central.service.state.read().connections[conn_id].status == "active"

        # 2. Switch calendar via /google/kalender/wechseln without re-authorizing.
        page.goto(origin + "/google/verbinden?profile=1")
        page.get_by_role("link", name="Anderen Kalender wählen", exact=True).click()
        expect(page.locator("select[name='google_calendar']")).to_be_visible()
        page.locator("select[name='google_calendar']").select_option("arbeit@group.calendar.google.com")
        page.get_by_role("button", name="Kalender übernehmen", exact=True).click()
        page.wait_for_url(origin + "/google/kalender?auftrag=*")
        expect(page.locator("p[role=status]").first).to_have_text("Verbunden")
        assert harness.setup.state().config["targets"]["google_calendar"] == "arbeit@group.calendar.google.com"

        # 3. Failed consent during replacement must NOT disturb the active connection.
        consent_mode["error"] = "access_denied"
        page.goto(origin + "/google/verbinden?profile=1")
        page.get_by_role("button", name="Weiter zu Google", exact=True).click()
        page.get_by_role("link", name="Synthetic consent").click()
        expect(page.locator("main")).to_be_visible()
        assert harness.setup.state().config["targets"]["google_connection"] == conn_id
        assert central.service.state.read().connections[conn_id].status == "active"

        # 4. Explicit disconnect via /google/trennen marks connection disconnected.
        page.goto(origin + "/google/verbinden?profile=1")
        page.get_by_role("button", name="Verbindung trennen", exact=True).click()
        assert central.service.state.read().connections[conn_id].status == "disconnected"
        assert harness.store.load("action-ledger", {"entries": []})["entries"] == []
    finally:
        harness.close()
        central.close()


def test_cross_session_resume_refused_in_browser(https_browser, tmp_path, monkeypatch):
    transport, page, central, harness = _setup_oauth_environment(https_browser, tmp_path, monkeypatch, 1366)
    origin = "https://anna.inboxstride.example"

    def bridge(request):
        if request.host == "anna.inboxstride.example":
            return harness.app(request)
        return Response.text(404, "Synthetic host missing")

    transport.dispatch = bridge
    try:
        # Unauthenticated / foreign session attempting to access an activation job gets redirected to sign-in.
        page.context.clear_cookies()
        page.goto(origin + "/google/kalender?auftrag=unknown-job")
        expect(page.locator("main")).to_be_visible()
        assert "/anmelden" in page.url or "Anmeldung" in page.content() or "anmelden" in page.content().lower()
    finally:
        harness.close()
        central.close()
