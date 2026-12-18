"""9.3 (A10): first setup of a customer instance in a real browser – four steps, no AI step, then Google.

The operator's AI key and central sign-in come from the environment (operator.env on the server); the
central service, Google and the mailbox are synthetic.
"""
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

OPERATOR_KEY = "sk-or-synthetic-operator-key-0123456789"


@pytest.mark.parametrize("width", [1366, 390])
def test_customer_setup_shows_four_steps_and_connects_google_through_the_central_sign_in(
        https_browser, tmp_path, monkeypatch, width):
    transport = https_browser(width)
    page = transport.page
    (tmp_path / "hub").mkdir()
    central = Central(tmp_path / "hub")
    monkeypatch.setattr("mailhelp.external.hosted_oauth.mtls_transport",
                        lambda settings: central.transport(settings.instance_id))
    monkeypatch.setattr(bootstrap, "HostedGoogleSite", lambda *args, **kwargs:
        HostedGoogleSite(*args, **kwargs, transport=central.transport("anna")))

    def google(request):
        if request.url.host == "openidconnect.googleapis.com":
            return httpx.Response(200, json={"sub": "synthetic-account"})
        return central.transport("anna").handle_request(request)

    monkeypatch.setattr(bootstrap, "ProfileOAuthRuntime", lambda *args, **kwargs:
        ProfileOAuthRuntime(*args, **kwargs, transport=httpx.MockTransport(google)))
    for key, value in {"URL": "https://auth-intern.inboxstride.example:8443", "INSTANCE": "anna",
                       "CERT": "synthetic.pem", "KEY": "synthetic.key", "CA": "synthetic-ca.pem"}.items():
        monkeypatch.setenv("MAILHELP_HOSTED_AUTH_" + key, value)
    monkeypatch.setenv("MAILHELP_WEB_SECRET", SECRET)
    monkeypatch.setenv("OPENROUTER_API_KEY", OPERATOR_KEY)
    directory = tmp_path / "anna"
    directory.mkdir()
    (directory / "operator.yaml").write_text("schema_version: 1\ncustomer_mode: true\ninstance: anna\n",
                                             encoding="utf-8")
    harness = InitialHarness(directory)
    try:
        harness.app.allowed_hosts = frozenset({"anna.inboxstride.example"})
        assert harness.session.role == "customer"
        harness.setup.save(harness.actor, harness.form(1, password="synthetic-browser-password"))
        page.context.add_cookies([{"name": "mh_session", "value": harness.token,
                                   "url": "https://anna.inboxstride.example", "sameSite": "Strict"}])

        def bridge(request):
            if request.host == "accounts.google.com":
                if request.path == "/favicon.ico":
                    return Response(204)
                query = parse_qs(request.query)
                callback = query["redirect_uri"][0] + "?" + urlencode({"state": query["state"][0], "code": "good"})
                return Response.html(200, '<html><title>Synthetic Google consent</title><a href="'
                                     + escape(callback, quote=True) + '">Synthetic consent</a></html>')
            if request.host == "auth.inboxstride.de":
                answer = public(central.service, request.method, request.path + "?" + request.query, lambda *_: None)
                return Response(answer.status, answer.body, headers=answer.headers)
            if request.host == "anna.inboxstride.example":
                return harness.app(request)
            return Response.text(404, "Synthetic host missing")

        transport.dispatch = bridge
        origin = "https://anna.inboxstride.example"
        page.goto(origin + "/einrichtung/start")
        expect(page.get_by_text("Schritt 2 von 4")).to_be_visible()
        navigation = page.get_by_role("navigation", name="Einrichtungsschritte")
        # 9.10.4: the step list carries each step's state and the share done; no AI step for customers.
        expect(navigation.get_by_role("listitem")).to_have_text(["1. Web-Zugang und Zeitzone erledigt",
                                                                 "2. Postfach offen", "3. Kalender und Aufgaben offen",
                                                                 "4. Abschluss offen"])
        expect(navigation.get_by_text("20 % erledigt")).to_be_visible()
        harness.setup.save(harness.actor, harness.form(2, **{
            "imap.host": "imap.example.test", "IMAP_USERNAME": "kunde@example.test",
            "IMAP_PASSWORD": "synthetic-imap-password"}))
        page.reload()
        # After the mailbox the targets follow at once: no AI step, no key field, no provider choice.
        expect(page.get_by_role("heading", name="Mailhelp einrichten: Kalender und Aufgaben")).to_be_visible()
        expect(page.get_by_text("Schritt 3 von 4")).to_be_visible()
        content = page.content()
        for hidden in ("OPENROUTER_API_KEY", "KI-Anbieter", "Ollama", OPERATOR_KEY):
            assert hidden not in content
        page.goto(origin + "/einrichtung/schritt/3")
        expect(page.get_by_text("Schritt 3 von 4")).to_be_visible()
        assert page.url == origin + "/einrichtung/start"
        page.get_by_role("link", name="Mit Google verbinden").click()
        page.get_by_role("button", name="Weiter zu Google", exact=True).click()
        page.get_by_role("link", name="Synthetic consent").click()
        page.wait_for_url(origin + "/google/kalender?auftrag=*")
        expect(page.locator("p[role=status]").first).to_have_text("Verbunden")
        assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
        assert harness.setup.state().config["targets"]["google_connection"]
        assert not (directory / "config.yaml").exists()
    finally:
        harness.close()
