"""Web server skeleton: request checks, security headers, limits, start and stop."""
from __future__ import annotations

import http.client
import socket
from pathlib import Path

import pytest

from mailhelp.app.composition import build_application
from mailhelp.config import Secrets, Topic, WebSettings, load_all
from mailhelp.web import Request, Response, WebApp, WebServer, WebServerError
from mailhelp.web import server as server_module
from mailhelp.web.http import CONTENT_SECURITY_POLICY, MAX_BODY_BYTES
from tests.fakes.shared_application import settings as app_settings
from tests.fakes.shared_core import prompt_config
from tests.fakes.shared_web_server import FakeWeb as FakeWeb
from tests.fakes.shared_web_server import Logger as Logger
from tests.fakes.shared_web_server import Telegram as Telegram
from tests.fakes.shared_web_server import call as call
from tests.fakes.shared_web_server import get as get
from tests.fakes.shared_web_server import lifecycle_app as lifecycle_app
from tests.fakes.shared_web_server import write_config as write_config

# Since 2.3 the writers are built in mailhelp.external.providers.
MOVED_WRITERS = ("HttpWriter", "GoogleOAuthTokenProvider")

HOST = "127.0.0.1:8765"




# --- in-process checks -----------------------------------------------------------

def test_health_needs_no_login_and_reveals_no_data():
    response = get(WebApp([HOST]), "/health")
    assert (response.status, response.body) == (200, b'{"status": "ok"}')
    headers = dict(response.all_headers())
    assert headers["Content-Security-Policy"] == CONTENT_SECURITY_POLICY
    assert "unsafe-inline" not in CONTENT_SECURITY_POLICY
    assert headers["X-Content-Type-Options"] == "nosniff"
    assert headers["Referrer-Policy"] == "no-referrer"
    assert headers["X-Frame-Options"] == "DENY"
    assert headers["Cache-Control"] == "no-store"
    assert not any(name.lower().startswith("access-control") for name in headers)


@pytest.mark.parametrize("host", ["evil.test:8765", "127.0.0.1:9999", "", "localhost"])
def test_foreign_host_headers_are_refused(host):
    """DNS rebinding: a foreign name that resolves to 127.0.0.1 must not reach a route."""
    assert get(WebApp([HOST, "localhost:8765"]), "/health", host=host).status == 421


def test_host_comparison_ignores_case_and_surrounding_space():
    assert get(WebApp([HOST, "mailhelp-pc.tail.ts.net"]), "/health",
               host=" Mailhelp-PC.tail.ts.net ").status == 200


@pytest.mark.parametrize(("method", "path", "status"), [
    ("PUT", "/health", 405), ("DELETE", "/health", 405), ("OPTIONS", "/health", 405),
    ("POST", "/health", 405), ("GET", "/unbekannt", 404), ("GET", "/../health", 400),
    ("GET", "//evil.test/health", 400), ("GET", "/a\\b", 400), ("GET", "health", 400),
    ("GET", "/static/./x", 400),
])
def test_methods_and_paths_outside_the_routes(method, path, status):
    response = get(WebApp([HOST]), path, method=method)
    assert response.status == status
    if status == 405:
        assert response.headers["Allow"] in {"GET, POST", "GET"}


def test_request_helpers_parse_cookies_forms_and_accept():
    request = Request("POST", "/x", {"cookie": "a=1; broken; a=2; b=x=y", "accept": "application/json"},
                      body=b"name=Ada&name=Eve&leer=")
    assert request.cookies() == {"a": "1", "b": "x=y"}
    assert request.form() == {"name": "Ada", "leer": ""}
    assert request.wants_json() and not Request("GET", "/").wants_json()
    assert Request("GET", "/").cookies() == {}
    with pytest.raises(ValueError):
        Request("POST", "/", body=b"&".join(b"f%d=1" % index for index in range(30))).form()
    with pytest.raises(UnicodeDecodeError):
        Request("POST", "/", body=b"x=\xff").form()


def test_responses_only_redirect_inside_the_application():
    assert Response.redirect("/status").headers == {"Location": "/status"}
    for target in ("https://evil.test/", "//evil.test/", "status"):
        with pytest.raises(ValueError):
            Response.redirect(target)
    page = Response.html(200, "<p>ü</p>")
    page.cookies.append("a=1")
    assert page.body == "<p>ü</p>".encode() and ("Set-Cookie", "a=1") in page.all_headers()
    assert Response.text(200, "x").content_type.startswith("text/plain")


# --- real sockets ----------------------------------------------------------------







def test_server_answers_and_logs_without_query_strings(running, monkeypatch):
    from threading import Event

    server, logger = running()
    logged = Event()
    original_event = logger.event
    def record(level, module, event, **fields):
        original_event(level, module, event, **fields)
        if event == "request" and fields["method"] == "GET":
            logged.set()
    monkeypatch.setattr(logger, "event", record)
    status, headers, body = call(server, "GET", "/health?token=geheim")
    assert (status, body) == (200, b'{"status": "ok"}')
    # Sending a response and recording its log are separate server-thread
    # operations. Wait for this event before starting concurrent requests.
    assert logged.wait(5)
    # No Server header: the version is not disclosed.
    assert "Server" not in headers and headers["X-Frame-Options"] == "DENY"
    status, _, body = call(server, "HEAD", "/health")
    assert (status, body) == (405, b"")
    for method in ("PUT", "DELETE", "OPTIONS"):
        assert call(server, method, "/health", body=b"")[0] == 405
    request_events = [fields for _, _, event, fields in logger.events if event == "request"]
    assert request_events[0]["path"] == "/health" and "geheim" not in str(logger.events)
    assert request_events[0]["status"] == 200


def test_server_limits_request_bodies(running):
    server, _ = running(lambda request: Response.text(200, str(len(request.body))))
    assert call(server, "POST", "/", body=b"x=1")[2] == b"3"
    # Refused from the header alone: the server answers before any body byte is
    # sent. (Sending the body raced with the closed connection on Windows.)
    oversized = http.client.HTTPConnection(*server.address, timeout=5)
    oversized.putrequest("POST", "/")
    oversized.putheader("Host", HOST)
    oversized.putheader("Content-Length", str(MAX_BODY_BYTES + 1))
    oversized.endheaders()
    refused = oversized.getresponse()
    assert refused.status == 413 and refused.getheader("Connection") in {None, "close"}
    oversized.close()
    assert call(server, "POST", "/", headers={"Content-Length": "zehn"})[0] == 400
    connection = http.client.HTTPConnection(*server.address, timeout=5)
    connection.putrequest("POST", "/")
    connection.putheader("Host", HOST)
    connection.endheaders()
    assert connection.getresponse().status == 411
    connection.close()


def test_a_failing_route_is_an_internal_error_without_details(running):
    def broken(_request):
        raise RuntimeError("geheime Einzelheit")

    server, logger = running(broken)
    status, _, body = call(server, "GET", "/")
    assert (status, body) == (500, b"Interner Fehler.")
    failure = next(fields for _, _, event, fields in logger.events if event == "request_failed")
    assert failure == {"method": "GET", "path": "/", "error_class": "RuntimeError"}


def test_a_busy_port_is_reported_and_stop_is_idempotent(running):
    server, _ = running()
    second = WebServer("127.0.0.1", server.address[1], WebApp([HOST]), Logger())
    with pytest.raises(WebServerError, match="Port belegt"):
        second.start()
    second.stop()
    server.stop()
    server.stop()


def test_bind_without_exclusive_option(running, monkeypatch):
    monkeypatch.setattr(server_module._Server, "exclusive_bind", None)
    server, _ = running()
    assert call(server, "GET", "/health")[0] == 200


def test_bind_with_exclusive_option(running, monkeypatch):
    # Any valid socket option exercises the exclusive-bind path on every platform.
    monkeypatch.setattr(server_module._Server, "exclusive_bind", socket.SO_KEEPALIVE)
    server, _ = running()
    assert call(server, "GET", "/health")[0] == 200


# --- configuration -----------------------------------------------------------

def test_web_settings_defaults_and_validation():
    assert WebSettings().model_dump() == {
        "enabled": False, "host": "127.0.0.1", "port": 8765,
        "pdf_reports": {"max_messages": 500, "max_bytes": 25000000, "max_pages": 500,
                        "timeout_seconds": 120, "retention_minutes": 30},
        "allowed_hosts": ["127.0.0.1:8765", "localhost:8765"], "session_days": 30,
        "lan_access": False, "google_redirect_uri": "http://localhost:8765/auth/google/callback",
        "notion_redirect_uri": "http://localhost:8765/auth/notion/callback"}
    WebSettings(host="0.0.0.0", allowed_hosts=["mailhelp-pc.tail-1.ts.net", "127.0.0.1:8765"])
    for invalid in ({"host": "localhost"}, {"allowed_hosts": ["https://x.test"]},
                    {"allowed_hosts": ["Upper.test"]}, {"allowed_hosts": []}, {"port": 0},
                    {"notion_redirect_uri": "http://mailhelp.example/auth/notion/callback"},
                    {"notion_redirect_uri": "https://mailhelp.example/auth/google/callback"}):
        with pytest.raises(ValueError):
            WebSettings(**invalid)
    assert WebSettings(notion_redirect_uri="https://mailhelp.example/auth/notion/callback").notion_redirect_uri




def test_web_secret_is_required_only_when_enabled_and_never_changes_the_fingerprint(tmp_path):
    env = write_config(tmp_path)
    settings, secrets, *_, fingerprint = load_all(tmp_path, env)
    assert not settings.web.enabled and secrets.mailhelp_web_secret is None
    text = (tmp_path / "config.yaml").read_text(encoding="utf8")
    marker = "  enabled: false\n  # Nur lokal"
    assert text.count(marker) == 1
    (tmp_path / "config.yaml").write_text(
        text.replace(marker, "  enabled: true\n  # Nur lokal"), encoding="utf8")
    with pytest.raises(ValueError, match="MAILHELP_WEB_SECRET"):
        load_all(tmp_path, env)
    with pytest.raises(ValueError, match="mindestens 32"):
        load_all(tmp_path, {**env, "MAILHELP_WEB_SECRET": "kurz"})
    enabled, secrets, *_, enabled_fingerprint = load_all(tmp_path, {**env, "MAILHELP_WEB_SECRET": "s" * 32})
    assert enabled.web.enabled and secrets.mailhelp_web_secret.get_secret_value() == "s" * 32
    assert "s" * 32 not in repr(secrets)
    assert enabled_fingerprint == fingerprint


# --- application lifecycle -------------------------------------------------------







def test_web_start_failure_keeps_mail_processing_running(tmp_path):
    web, telegram = FakeWeb(WebServerError("Weboberfläche konnte nicht starten")), Telegram()
    service = lifecycle_app(tmp_path, web, telegram)
    service._start_web()
    assert service.web is None
    assert telegram.sent == ["⚠️ Weboberfläche konnte nicht starten. Mailhelp läuft ohne Weboberfläche weiter."]
    assert service.logger.events[0][0][2] == "server_start_failed"
    service.services.stop_web()
    assert web.calls == ["start"]


def test_web_start_notice_failure_is_only_logged(tmp_path):
    service = lifecycle_app(tmp_path, FakeWeb(WebServerError("x")), Telegram(RuntimeError("down")))
    service._start_web()
    assert [event[0][2] for event in service.logger.events] == [
        "server_start_failed", "web_start_notice_failed"]


def test_web_runs_with_the_application_and_stops_with_it(tmp_path):
    web = FakeWeb()
    service = lifecycle_app(tmp_path, web, Telegram())
    service._start_web()
    service.services.stop_web()
    service.services.stop_web()
    assert web.calls == ["start", "stop"]
    lifecycle_app(tmp_path, None, Telegram())._start_web()


@pytest.mark.parametrize("enabled", [True, False])
def test_build_application_creates_the_web_server_only_when_enabled(tmp_path, monkeypatch, enabled):
    sent = []

    class Resource:
        def __init__(self, *args, **kwargs): pass
        def close(self): pass
        def send(self, *args): sent.append(args)

    for name in ("ImapReader", "OpenRouterClient", "DecisionClient", "TelegramClient",
                 "HttpWriter", "GoogleOAuthTokenProvider"):
        monkeypatch.setattr(f"mailhelp.{'external.providers' if name in MOVED_WRITERS else 'app.composition'}.{name}", Resource)
    cfg = app_settings(tmp_path)
    cfg.logging.file.enabled = cfg.logging.console.enabled = False
    cfg.web.enabled = enabled
    secrets = Secrets(imap={1: {"username": "u", "password": "p"}}, openrouter_api_key="o", telegram_bot_token="t",
                      todoist_token="d", todoist_client_id="ti", todoist_client_secret="ts",
                      google_oauth_client_id="i", google_oauth_client_secret="s",
                      google_oauth_refresh_token="r", mailhelp_web_secret="w" * 32)
    with build_application(cfg, secrets, [Topic(id="x", name="x", enabled=True, description="x")],
                           prompt_config(), "f" * 64, base_directory=tmp_path) as made:
        assert isinstance(made.web, WebServer) is enabled
        assert made.dialog.commands is not None  # Also records completed Telegram results for the shared queue.
        if enabled:
            assert (made.web.host, made.web.port) == ("127.0.0.1", 8765)
            # With Telegram, pairing codes are sent to the authorized chat.
            auth = made.experience.site.auth
            assert auth.channel == "telegram"
            auth.request_code("n" * 32, "iPhone")
            assert "Code " in sent[-1][1] and sent[-1][0] == cfg.telegram.chat_id


@pytest.mark.parametrize("name", ["app.css", "app.js", "open-list.js", "dialogs.js", "push.js", "settings.js",
                                  "help.js", "icon-192.png", "icon-512.png", "icon-maskable-512.png"])
def test_static_application_files_are_served_from_the_package(name):
    response = get(WebApp([HOST]), f"/static/{name}")
    assert response.status == 200 and response.cache == "no-cache" and response.body
    assert response.body == (Path("src/mailhelp/web/static") / name).read_bytes()


@pytest.mark.parametrize("path", ["/static/app.css", "/sw.js", "/offline.html"])
def test_assets_stay_those_of_the_running_version_when_files_change(path, monkeypatch):
    """Regression: after a branch switch of the editable install, a reload combined new pages
    with the old stylesheet from disk and broke the layout."""
    app = WebApp([HOST])
    before = get(app, path).body
    monkeypatch.setattr("mailhelp.web.app.static_file", lambda name: b"/* other version */")
    assert get(app, path).body == before != b"/* other version */"
    assert get(WebApp([HOST]), path).body == b"/* other version */"  # a restart serves the new files


@pytest.mark.parametrize("path", ["/static/unbekannt.css", "/static/..", "/static/pages.py",
                                  "/static/APP.CSS"])
def test_only_listed_static_files_are_readable(path):
    assert get(WebApp([HOST]), path).status in {400, 404}


def test_aborted_connections_are_logged_without_traceback(running, capsys):
    server, logger = running()
    try:
        raise ConnectionAbortedError("client gone")
    except ConnectionAbortedError:
        server._server.handle_error(None, ("127.0.0.1", 1))
    assert logger.events[-1][2:] == ("connection_error", {"error_class": "ConnectionAbortedError"})
    assert capsys.readouterr().err == ""


def test_pwa_files_are_served_at_the_root_without_login():
    import json as json_module

    from mailhelp.web.app import ROOT_FILES, STATIC_FILES
    app = WebApp([HOST])
    manifest = get(app, "/manifest.webmanifest")
    assert manifest.content_type.startswith("application/manifest+json")
    data = json_module.loads(manifest.body)
    assert (data["display"], data["start_url"], data["scope"], data["lang"]) == ("standalone", "/", "/", "de")
    assert {icon["src"].removeprefix("/static/") for icon in data["icons"]} <= set(STATIC_FILES)
    assert any(icon.get("purpose") == "maskable" for icon in data["icons"])
    worker = get(app, "/sw.js")
    assert worker.status == 200 and worker.content_type.startswith("text/javascript")
    offline = get(app, "/offline.html")
    assert b"PC nicht erreichbar" in offline.body and b"<script" not in offline.body
    assert set(ROOT_FILES) == {"manifest.webmanifest", "manifest-en.webmanifest", "sw.js",
                               "offline.html", "offline-en.html"}
    english = json_module.loads(get(app, "/manifest-en.webmanifest").body)
    assert english["lang"] == "en" and english["start_url"] == "/en/"
    assert english["icons"] == data["icons"]
    offline_en = get(app, "/offline-en.html")
    assert b'lang="en"' in offline_en.body and b"No action is possible offline" in offline_en.body
    assert b"<script" not in offline_en.body


def test_service_worker_caches_only_the_shell():
    source = (Path("src/mailhelp/web/static") / "sw.js").read_text(encoding="utf-8")
    shell = source.split("var SHELL = [", 1)[1].split("]", 1)[0]
    assert shell == ('"/offline.html", "/offline-en.html", "/static/app.css", '
                     '"/static/icon-192.png", "/static/icon-512.png"')
    # No API, page or data URL is ever put into the cache, and nothing is replayed later.
    assert "cache.put" not in source and "sync" not in source and "/api" not in source


def test_compose_publishes_the_web_port_only_on_localhost():
    import yaml
    service = yaml.safe_load(Path("compose.yaml").read_text(encoding="utf-8"))["services"]["mailhelp"]
    assert service["ports"] == ["127.0.0.1:8765:8765"]
    assert "EXPOSE 8765" in Path("Dockerfile").read_text(encoding="utf-8")


def test_regression_a_changed_stylesheet_renews_the_service_worker_cache(monkeypatch):
    """Regression: the cache name stayed "mailhelp-shell-v5" while app.css changed, so browsers kept
    serving an outdated stylesheet (charts without colours) from the worker's cache."""
    import re

    from mailhelp.web.app import static_file
    worker = get(WebApp([HOST]), "/sw.js").body
    first = re.search(rb'var CACHE = "mailhelp-shell-([0-9a-f]{16})";', worker)
    assert first is not None and b"__SHELL_VERSION__" not in worker
    assert get(WebApp([HOST]), "/sw.js").body == worker  # stable for unchanged files
    changed = {"app.css": b"/* neuer Stil */"}
    monkeypatch.setattr("mailhelp.web.app.static_file", lambda name: changed.get(name) or static_file(name))
    renewed = re.search(rb'"mailhelp-shell-([0-9a-f]{16})"', get(WebApp([HOST]), "/sw.js").body)
    assert renewed is not None and renewed.group(1) != first.group(1)


def test_a_request_knows_the_address_of_its_client(running):
    seen = []

    def remember(request):
        seen.append(request.client)
        return Response.text(200, "ok")

    server, _ = running(remember)
    assert call(server, "GET", "/")[0] == 200 and seen == ["127.0.0.1"]


def test_7_5_language_choice_cookie_browser_and_safe_return():
    """7.5.1: /sprache remembers the choice and returns only to a page of this host."""
    from mailhelp.i18n import Locale
    from mailhelp.web.app import WebApp
    app = WebApp(["mailhelp.test"])
    app.default_locale = Locale.EN
    def ask(path, **headers):
        route, _, query = path.partition("?")
        return app(Request("GET", route, {"host": "mailhelp.test", **headers}, query=query))
    chosen = ask("/sprache?wert=de", referer="https://mailhelp.test/mails?state=failed")
    assert chosen.status == 303 and chosen.headers["Location"] == "/mails?state=failed"
    assert chosen.cookies == ["mailhelp_lang=de; Path=/; SameSite=Lax; Max-Age=31536000; Secure"]
    assert ask("/sprache?wert=en", referer="https://evil.example/x").headers["Location"] == "/"
    assert ask("/sprache?wert=en", referer="https://mailhelp.test//evil.example/x").headers["Location"] == "/"
    assert ask("/sprache?wert=en", referer="https://mailhelp.test/").headers["Location"] == "/"
    unknown = ask("/sprache?wert=fr")
    assert unknown.status == 400 and unknown.cookies == []
