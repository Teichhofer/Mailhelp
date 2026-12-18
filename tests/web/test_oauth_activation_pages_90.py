"""9.0: the activation pages of every provider; the runtime behind them is simulated, the pages are real."""
from types import SimpleNamespace as NS

import pytest

from mailhelp.config import TargetProfileSettings
from mailhelp.runtime.oauth_activation import ActivationOperation
from mailhelp.web.oauth_activation_site import OAuthActivationSite
from tests.fakes.hosted_web import fields

RECEIPT = "r" * 32


class Runtime:
    """What the pages need from the activation runtime; every call is recorded."""

    def __init__(self, cfg):
        self.cfg, self.calls, self.connection, self.url = cfg, [], "", "https://login.microsoftonline.com/x"
        self.operations: dict[str, ActivationOperation] = {}
        self.setup = NS(state=lambda: NS(version=3))
        self.posted = []
        self.reasons: dict[str, str] = {}
        self.engine = NS(reason=lambda identity: self.reasons.get(identity, ""))

    def add(self, actor, **changes):
        values = {"id": "a" * 32, "actor": actor, "provider": "microsoft", "target": "profile:1",
                  "key": "key-00001", "revision": "rev", "version": 3, **changes}
        operation = ActivationOperation(**values)
        self.operations[operation.id] = operation
        return operation

    def snapshot(self, profile, provider):
        if profile == 9:
            raise LookupError("profile")
        return self.connection, 3, "rev"

    def start(self, actor, provider, profile, version, revision, key):
        self.calls.append(("start", provider, profile, version, revision, key))
        return self.url

    def pending(self, actor, provider, identity):
        if identity not in self.operations:
            raise ValueError("unknown")
        return self.operations[identity]

    def complete(self, actor, provider, receipt):
        self.calls.append(("complete", receipt))
        return next(iter(self.operations.values()))

    def resume(self, actor, provider, identity):
        self.calls.append(("resume", identity))
        return self.operations[identity]

    def choose(self, actor, provider, profile, version, key, form):
        self.calls.append(("choose", form.get("google_calendar"), form.get("outlook_calendar")))
        if form.get("outlook_calendar") == "broken":
            raise ValueError("broken")
        return next(iter(self.operations.values()))

    def settings(self):
        return self.cfg

    def google_choices(self, profile, tasks):
        if profile == 2:
            raise ValueError("no access")
        return [("calendar-a", "Kalender A")]

    def _client(self):
        return NS(post=lambda path, data: self.posted.append((path, data)) or {})

    def disconnect_connection(self, connection):
        self.posted.append(("/intern/disconnect", {"connection": connection}))


@pytest.fixture
def pages(configured):
    c = configured
    runtime = Runtime(c.cfg)
    for provider in ("google", "microsoft", "notion"):
        OAuthActivationSite(c.web.site, runtime, provider, "/einrichtung")
    session = c.web.auth.authenticate(c.web.browser.cookies["mh_session"])
    return NS(c=c, runtime=runtime, actor="web:" + session.id, csrf=c.web.auth.csrf_token(session.id),
              get=lambda path: c.web.browser.request("GET", path),
              post=lambda path, form: c.web.browser.request("POST", path, {"csrf": c.web.auth.csrf_token(
                  session.id), "key": "key-00001", **form}))


def test_the_offer_names_the_immediate_use_and_allows_only_the_provider_as_form_target(pages):
    p = pages
    page = p.get("/microsoft/verbinden?profile=1")
    assert page.status == 200 and "sofort verwendet" in page.body.decode()
    assert "form-action 'self' https://login.microsoftonline.com" in page.headers["Content-Security-Policy"]
    assert p.get("/microsoft/verbinden?profile=9").status == 409
    assert p.get("/microsoft/verbinden?profile=x").status == 409


@pytest.mark.parametrize("url,status", [("https://login.microsoftonline.com/authorize", 303),
                                        ("/microsoft/ziele?auftrag=" + "a" * 32, 303),
                                        ("https://evil.example.test/authorize", 409)])
def test_a_start_redirects_only_to_the_provider_or_the_own_progress_page(pages, url, status):
    p = pages
    p.runtime.url = url
    answer = p.post("/microsoft/verbinden", {"profile": "1", "version": "3", "revision": "rev"})
    assert answer.status == status
    if status == 303:
        assert answer.headers["Location"] == url and answer.headers["Cache-Control"] == "no-store"


def test_the_public_return_page_changes_nothing_and_offers_only_a_same_origin_continuation(pages):
    p = pages
    assert "abgebrochen" in p.get("/einrichtung/microsoft/abschluss?beleg=short").body.decode()
    page = p.get("/einrichtung/microsoft/abschluss?beleg=" + RECEIPT).body.decode()
    assert "data-oauth-return" in page and "/microsoft/ziele?beleg=" + RECEIPT in page
    continuation = p.get("/microsoft/ziele?beleg=" + RECEIPT).body.decode()
    assert "data-oauth-continue" in continuation
    assert fields(continuation, "/einrichtung/microsoft/abschluss")["receipt"] == RECEIPT
    assert p.runtime.calls == []


def test_completion_resume_and_failures(pages):
    p = pages
    operation = p.runtime.add(p.actor)
    answer = p.post("/einrichtung/microsoft/abschluss", {"receipt": RECEIPT})
    assert answer.status == 303 and answer.headers["Location"] == "/microsoft/ziele?auftrag=" + operation.id
    assert p.post("/einrichtung/microsoft/abschluss", {"resume": operation.id}).status == 303
    assert p.post("/einrichtung/microsoft/abschluss", {"resume": "b" * 32}).status == 409
    assert p.runtime.calls == [("complete", RECEIPT), ("resume", operation.id), ("resume", "b" * 32)]


@pytest.mark.parametrize("state,title,refresh", [
    ({"status": "validated"}, "Zugang wird aktiviert", True),
    ({"status": "active"}, "Verbunden", False),
    ({"status": "superseded"}, "Anmeldung abgebrochen", False),
    ({"status": "installing", "error": "activation_failed"}, "Aktivierung fehlgeschlagen", False),
])
def test_the_progress_page_shows_one_clear_state(pages, state, title, refresh):
    p = pages
    operation = p.runtime.add(p.actor, **state)
    page = p.get("/microsoft/ziele?auftrag=" + operation.id)
    body = page.body.decode()
    assert f'<p role="status">{title}</p>' in body
    assert ('http-equiv="refresh"' in body) is refresh
    assert ("Sicher fortsetzen" in body) is bool(state.get("error"))
    assert p.get("/microsoft/ziele?auftrag=" + "f" * 32).status == 409


def test_another_session_continues_automatically_and_a_target_choice_is_offered(pages):
    p = pages
    operation = p.runtime.add("web:other-session", status="needs_target", prepared={"choices": {
        "calendar": ["outlook_calendar", [["calendar-a", "Kalender A"], ["calendar-b", "Kalender B"]]],
        "tasks": ["microsoft_todo_list", [["list-a", "Liste A"]]]}})
    body = p.get("/microsoft/ziele?auftrag=" + operation.id).body.decode()
    assert "Angemeldet – Ziel auswählen" in body and "data-oauth-continue" in body
    assert 'name="outlook_calendar"' in body and 'name="microsoft_todo_list"' in body
    form = fields(body, "/microsoft/ziele")
    answer = p.post("/microsoft/ziele", {**form, "outlook_calendar": "calendar-b"})
    assert answer.status == 303 and ("choose", None, "calendar-b") in p.runtime.calls
    assert p.post("/microsoft/ziele", {**form, "outlook_calendar": "broken"}).status == 409


@pytest.mark.parametrize("source,step", [("", "datenquelle"), ("0" * 32, "zuordnung")])
def test_notion_offers_the_data_source_or_mapping_step(pages, source, step):
    p = pages
    p.runtime.cfg = p.runtime.cfg.model_copy(update={"target_profiles": [TargetProfileSettings(
        id=2, label="Notion", google_calendar="primary", todoist_project="inbox", notion_data_source_id=source)]})
    operation = p.runtime.add(p.actor, provider="notion", target="profile:2", status="needs_target")
    body = p.get("/notion/ziele?auftrag=" + operation.id).body.decode()
    assert f'href="/notion/{step}?profile=2"' in body


def test_calendar_reconnect_uses_same_profile_without_starting_oauth_on_get(pages, monkeypatch):
    from mailhelp.external.hosted_oauth import HostedRefused

    def refused(profile, tasks):
        raise HostedRefused("reconnect_required" if profile == 3 else "client_refused")

    monkeypatch.setattr(pages.runtime, "google_choices", refused)
    page = pages.get("/google/kalender/wechseln?profile=3")
    assert page.status == 200 and "Google erneut verbinden" in page.body.decode()
    assert "accounts.google.com" in page.headers["Content-Security-Policy"]
    form = fields(page.body.decode(), "/google/verbinden")
    assert form["profile"] == "3" and form["revision"] == "rev" and form["version"] == "3"
    assert pages.get("/google/kalender/wechseln?profile=4").status == 409
    assert pages.runtime.calls == []
    pages.runtime.url = "https://accounts.google.com/o/oauth2/v2/auth"
    assert pages.post("/google/verbinden", form).status == 303
    assert pages.runtime.calls[0][:3] == ("start", "google", 3)


def test_google_calendar_switch_lists_with_the_active_access_and_chooses_a_calendar(pages):
    p = pages
    p.runtime.add(p.actor, provider="google")
    page = p.get("/google/kalender/wechseln?profile=1")
    form = fields(page.body.decode(), "/google/kalender/wechseln")
    assert 'name="google_calendar"' in page.body.decode()
    assert '>Kalender übernehmen</button>' in page.body.decode()
    assert 'value="calendar-a"' in page.body.decode()
    assert p.post("/google/kalender/wechseln", {**form, "calendar": "calendar-a"}).status == 303
    assert ("choose", "calendar-a", None) in p.runtime.calls
    assert p.get("/google/kalender/wechseln?profile=2").status == 409


def test_disconnect_needs_an_unchanged_connection_and_forgets_it_at_once(pages, monkeypatch):
    p = pages
    forgotten = []
    monkeypatch.setattr("mailhelp.web.oauth_activation_site.forget_locally", forgotten.append)
    assert p.post("/microsoft/trennen", {"profile": "1", "version": "3"}).status == 409
    p.runtime.connection = "c" * 32
    assert p.post("/microsoft/trennen", {"profile": "1", "version": "2"}).status == 409
    answer = p.post("/microsoft/trennen", {"profile": "1", "version": "3"})
    assert answer.status == 303
    assert p.runtime.posted == [("/intern/disconnect", {"connection": "c" * 32})] and forgotten == ["c" * 32]


def test_profile_runtime_disconnect_connection_posts_to_central_service():
    from mailhelp.app.oauth_profile_runtime import ProfileOAuthRuntime

    posted = []
    stub = NS(_client=lambda: NS(post=lambda path, data: posted.append((path, data)) or {}))
    ProfileOAuthRuntime.disconnect_connection(stub, "conn-123")
    assert posted == [("/intern/disconnect", {"connection": "conn-123"})]


@pytest.mark.parametrize("provider", ["google", "microsoft"])
def test_an_existing_access_offers_disconnect_and_for_google_another_calendar(pages, provider):
    p = pages
    assert "Verbindung trennen" not in p.get(f"/{provider}/verbinden?profile=1").body.decode()
    p.runtime.connection = "c" * 32
    body = p.get(f"/{provider}/verbinden?profile=1").body.decode()
    assert "Verbindung trennen" in body and fields(body, f"/{provider}/trennen")["version"] == "3"
    assert ("/google/kalender/wechseln?profile=1" in body) is (provider == "google")


class MailboxRuntime(Runtime):
    def __init__(self, cfg):
        super().__init__(cfg)
        self.engine = NS(operation=lambda identity: self.operations[identity],
                         reason=lambda identity: self.reasons.get(identity, ""))

    def start_mailbox(self, actor, provider, number, version, revision, key, username, options):
        return self.url


@pytest.fixture
def mailbox_pages(configured):
    from mailhelp.web.oauth_mailbox_activation_site import MailboxActivationSite

    c = configured
    runtime = MailboxRuntime(c.cfg)
    MailboxActivationSite(c.web.site, runtime, "/einstellungen/postfaecher")
    session = c.web.auth.authenticate(c.web.browser.cookies["mh_session"])
    return NS(c=c, runtime=runtime, actor="web:" + session.id,
              get=lambda path: c.web.browser.request("GET", path),
              post=lambda path, form: c.web.browser.request("POST", path, {"csrf": c.web.auth.csrf_token(
                  session.id), "key": "key-00001", **form}))


def test_the_mailbox_start_goes_only_to_the_mail_provider(mailbox_pages):
    p = mailbox_pages
    form = {"provider": "gmail", "mailbox": "1", "version": "3", "revision": "rev", "username": "a@example.test"}
    p.runtime.url = "https://accounts.google.com/o/oauth2/auth"
    assert p.post("/postfach/oauth", form).status == 303
    p.runtime.url = "https://evil.example.test/"
    assert p.post("/postfach/oauth", form).status == 409


def test_a_mailbox_order_is_resumed_and_a_failed_one_offers_the_continuation(mailbox_pages):
    p = mailbox_pages
    operation = p.runtime.add(p.actor, provider="gmail", target="mailbox:1", status="installing",
                              error="activation_failed")
    answer = p.post("/einrichtung/postfach/abschluss", {"resume": operation.id})
    assert answer.status == 303 and ("resume", operation.id) in p.runtime.calls
    body = p.get("/postfach/oauth/ordner?auftrag=" + operation.id).body.decode()
    assert "Aktivierung fehlgeschlagen" in body and fields(body, "/einrichtung/postfach/abschluss")["resume"] == (
        operation.id)
