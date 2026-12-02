"""9.0: a mailbox OAuth sign-in in the running app takes effect at the next cycle; simulated services only."""
from types import SimpleNamespace as NS
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest
import yaml

from inboxstride_auth.google import Client, GoogleTokens
from inboxstride_auth.models import MAIL_SCOPES
from mailhelp.app.oauth_mailbox_runtime import MailboxOAuthRuntime
from mailhelp.config import MailboxSettings
from mailhelp.web.mailbox_oauth_site import MailboxOAuthContext
from tests.fakes.hosted_web import central  # noqa: F401
from tests.fakes.oauth_90 import profile_runtime


class Mailboxes:
    """The application's mailbox runtime: adopts a requested configuration at the next cycle."""

    def __init__(self, app, secrets):
        self.app, self.secrets, self.pending, self.adopt = app, secrets, None, True
        self.authorize_mailbox = None

    def request(self, live, keys):
        self.pending = (live, keys)

    def apply_pending(self):
        live, keys = self.pending
        if self.adopt and all(self.authorize_mailbox(box) for box in live.imap.configured_mailboxes()):
            self.app.settings, self.secrets = live, keys


@pytest.fixture
def running(configured, central):
    c = profile_runtime(configured, central)
    tokens = GoogleTokens(Client("synthetic-mail", "synthetic-secret"), transport=httpx.MockTransport(
        lambda req: httpx.Response(200, json={"access_token": "private-mail", "refresh_token": "private-refresh",
            "token_type": "Bearer", "expires_in": 3600, "scope": " ".join(MAIL_SCOPES["gmail"])})))
    central.service.mail_providers["gmail"] = tokens
    app = c.context.app
    closed = []
    app.sources = [NS(mailbox=app.settings.imap.mailbox(1), reader=NS(close=lambda: closed.append(1)))]
    app.mailbox_runtime = Mailboxes(app, c.context.runtime.secrets)
    folders = [[("INBOX", "inbox"), ("Drafts", "drafts")]]

    def read(number):
        cfg = c.runtime.settings()
        box = cfg.imap.mailbox(number) or MailboxSettings(id=number, host="imap.example.invalid", port=993,
                                                         folders=["INBOX"], drafts_folder="Drafts")
        return box, c.context.runtime.setup.state().version, c.runtime.revision()

    runtime = MailboxOAuthRuntime(c.runtime, MailboxOAuthContext(read, lambda *args: None,
                                                                 lambda box, username: folders[0]))
    c.runtime.children.append(runtime)
    yield NS(c=c, runtime=runtime, app=app, folders=folders, closed=closed, central=central)
    tokens.close()


def disable(r):
    path = r.c.context.tmp_path / "config.yaml"
    cfg = yaml.safe_load(path.read_text(encoding="utf-8"))
    box = r.c.runtime.settings().imap.mailbox(1).model_dump(mode="json")
    cfg["imap"] = {"batch_size": cfg["imap"].get("batch_size", 50),
                   "mailboxes": [box, {**box, "id": 2, "label": "Ruhend", "enabled": False}]}
    path.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    r.app.sources.append(NS(mailbox=MailboxSettings.model_validate({**box, "id": 2}),
                            reader=NS(close=lambda: r.closed.append(2))))


def sign_in(r, number=1, key="mailbox-0001", **options):
    _connection, version, revision = r.runtime.snapshot(number, "gmail")
    url = r.runtime.start_mailbox(r.c.actor, "gmail", number, version, revision, key, "new@example.test", options)
    receipt = parse_qs(urlsplit(r.central.google_return(url)).query)["beleg"][0]
    operation = r.runtime.complete(r.c.actor, "gmail", receipt)
    r.c.runtime.advance()
    return r.runtime.engine.operation(operation.id)


def test_an_enabled_mailbox_uses_the_new_access_after_the_next_cycle_without_restart(running):
    r = running
    operation = sign_in(r)
    assert operation.status == "active", operation
    box = r.app.settings.imap.mailbox(1)
    assert box.oauth_connection == operation.candidate and box.oauth_username == "new@example.test"
    assert r.app.mailbox_runtime.secrets.imap_credentials(1).username == "new@example.test"
    services = {module for (_level, module, event), _fields in r.app.logger.events if event == "binding_activated"}
    assert services >= {"google_oauth", "imap"}
    assert "private" not in str(r.app.logger.events)
    assert r.runtime.authorize_runtime(box)


def test_a_runtime_that_did_not_adopt_the_mailbox_keeps_the_activation_open(running):
    r = running
    r.app.mailbox_runtime.adopt = False
    operation = sign_in(r)
    assert operation.status == "installing" and not operation.error
    r.app.mailbox_runtime.adopt = True
    r.c.runtime.advance()
    assert r.runtime.engine.operation(operation.id).status == "active"


def test_regression_a_disabled_mailbox_gets_the_access_but_stays_disabled_and_its_reader_is_closed(running):
    """Regression: the install step read the credentials of the disabled mailbox, which exist only for enabled
    ones, so a sign-in of a disabled mailbox never became active (KeyError, stuck in ``installing``)."""
    r = running
    disable(r)
    operation = sign_in(r, 2)
    assert operation.status == "active", operation
    assert not r.app.settings.imap.mailbox(2).enabled and r.closed == [2]
    assert [source.mailbox.id for source in r.app.sources] == [1]
    assert r.app.mailbox_runtime.secrets.imap_credentials(2).username == "new@example.test"


def test_a_session_ending_before_a_disabled_mailbox_switch_changes_nothing(running, monkeypatch):
    r = running
    disable(r)
    original = r.runtime.engine.event

    def expire(event, context):
        original(event, context)
        if context["status"] == "installing":
            monkeypatch.setattr(r.runtime, "authorize", lambda operation: False)

    monkeypatch.setattr(r.runtime.engine, "event", expire)
    operation = sign_in(r, 2)
    assert operation.status == "installing" and r.closed == []
    assert r.runtime.authorize_runtime(r.c.runtime.settings().imap.mailbox(2)) is False
    with pytest.raises(PermissionError, match="Postfachübernahme"):
        r.runtime.install(r.runtime.engine.operation(operation.id))
    assert r.closed == [] and 2 not in r.app.mailbox_runtime.secrets.imap


@pytest.mark.parametrize("draft", ["none", "legacy", "list", "list_without"])
def test_an_open_mailbox_draft_is_rebased_on_the_new_access(running, draft):
    r = running
    setup = r.c.context.runtime.setup
    box = r.c.runtime.settings().imap.mailbox(1).model_dump(mode="json")
    patch = {"none": {}, "legacy": {"imap.host": "imap.old.example"},
             "list": {"imap.mailboxes": [{**box, "label": "Entwurf"}]},
             "list_without": {"imap.mailboxes": [{**box, "id": 3, "label": "Drittes"}]}}[draft]
    if patch:
        setup.save(r.c.actor, setup.state().version, "draft-mailbox-1", 2, patch)
    operation = sign_in(r)
    assert operation.status == "active"
    state = setup.state()
    assert state.operations["oauth:" + operation.id] == operation.id
    if draft == "legacy":
        assert state.patch == {"imap.host": "imap.gmail.com"}
    if draft == "list":
        entry = state.patch["imap.mailboxes"][0]
        assert entry["oauth_connection"] == operation.candidate and entry["label"] == "Entwurf"
    if draft == "list_without":
        assert [entry["id"] for entry in state.patch["imap.mailboxes"]] == [3, 1]


def test_a_second_sign_in_of_a_listed_mailbox_replaces_only_its_access(running):
    r = running
    first = sign_in(r, 2, "mailbox-0002", historical_start="2026-11-28T00:00:00+01:00", enabled=True)
    assert first.status == "active", first
    again = sign_in(r, 2, "mailbox-0003")
    assert again.status == "active"
    assert [box.id for box in r.c.runtime.settings().imap.configured_mailboxes()] == [1, 2]
    assert r.c.runtime.settings().imap.mailbox(2).oauth_connection == again.candidate


def test_inputs_and_bindings_of_a_mailbox_sign_in_are_checked(running):
    r = running
    _connection, version, revision = r.runtime.snapshot(1, "gmail")
    for name in ("", "x" * 255, "new\n@example.test"):
        with pytest.raises(ValueError, match="Postfachname"):
            r.runtime.start_mailbox(r.c.actor, "gmail", 1, version, revision, "mailbox-0009", name, {})
    r.runtime.start_mailbox(r.c.actor, "gmail", 1, version, revision, "mailbox-0010", "new@example.test", {})
    with pytest.raises(ValueError, match="Anmeldeeinstellungen"):
        r.runtime.start_mailbox(r.c.actor, "gmail", 1, version, revision, "mailbox-0010", "other@example.test", {})
    pending = r.runtime.pending(r.c.actor, "gmail")
    with pytest.raises(ValueError, match="Abrufbeginn"):
        r.runtime.prepare(pending.model_copy(update={"target": "mailbox:4", "candidate": "c" * 32}))
    with pytest.raises(ValueError, match="Postfachkonfiguration"):
        r.runtime.prepare(pending.model_copy(update={"revision": "stale"}))
    selected = {**pending.prepared, "selected": {"inbox": "INBOX", "drafts": "Missing"}}
    with pytest.raises(ValueError, match="Ordner nicht"):
        r.runtime.prepare(pending.model_copy(update={"prepared": selected, "kind": "selection",
                                                                   "candidate": "c" * 32}))


class Tampered:
    def __init__(self, client, route, change):
        self.client, self.route, self.change = client, route, change

    def post(self, path, data):
        if path == self.route and self.change is not None:
            change, self.change = self.change, None
            return change(self.client.post(path, data))
        return self.client.post(path, data)


def tamper(r, route, change):
    hub = Tampered(r.central.client(), route, change)
    r.runtime.hub = lambda: hub


def test_a_wrong_central_connection_or_a_lost_commit_answer_is_reconciled(running):
    r = running
    tamper(r, "/intern/activation/prepare", lambda answer: {**answer, "connection": "0" * 32})
    operation = sign_in(r)
    assert operation.status == "validated" and operation.error == "activation_failed"

    def lost(_answer):
        raise OSError("synthetic outage")

    tamper(r, "/intern/activation/commit", lost)
    r.c.runtime.advance()
    assert r.runtime.engine.operation(operation.id).status == "committing"
    version = r.c.context.runtime.setup.state().version
    tamper(r, "", None)
    r.c.runtime.advance()
    assert r.runtime.engine.operation(operation.id).status == "active"
    assert r.c.context.runtime.setup.state().version == version  # the draft marker was written once


def test_a_foreign_kind_of_draft_and_a_repeated_start_are_left_alone(running):
    r = running
    setup = r.c.context.runtime.setup
    state = setup.state()
    state.kind = "topics"
    setup._save(state)
    _connection, version, revision = r.runtime.snapshot(1, "gmail")
    url = r.runtime.start_mailbox(r.c.actor, "gmail", 1, version, revision, "mailbox-0020", "new@example.test", {})
    receipt = parse_qs(urlsplit(r.central.google_return(url)).query)["beleg"][0]
    operation = r.runtime.complete(r.c.actor, "gmail", receipt)
    assert r.runtime.start_mailbox(r.c.actor, "gmail", 1, version, revision, "mailbox-0020", "new@example.test",
                                   {}) == "/postfach/oauth/ordner?auftrag=" + operation.id
    r.c.runtime.advance()
    assert r.runtime.engine.operation(operation.id).status == "active"
    assert setup.state().kind == "topics" and setup.state().patch == {}


def test_install_refuses_a_changed_generation_and_missing_credentials(running, monkeypatch):
    r = running
    original = r.runtime.engine.event

    def edited(event, context):
        original(event, context)
        if context["status"] == "installing":
            path = r.c.context.tmp_path / "config.yaml"
            path.write_text(path.read_text(encoding="utf-8") + "# edited" + chr(10), encoding="utf-8")

    monkeypatch.setattr(r.runtime.engine, "event", edited)
    operation = sign_in(r)
    assert operation.status == "installing" and operation.error == "activation_failed"
    current = r.runtime.engine.operation(operation.id)
    current = current.model_copy(update={"prepared": {**current.prepared, "after": r.runtime.revision()}})
    monkeypatch.setattr(r.c.context.runtime, "secrets", None)
    with pytest.raises(ValueError, match="Postfachzugang fehlt"):
        r.runtime.install(current)


def test_a_folder_choice_for_a_replaced_access_is_refused(running):
    r = running
    r.folders[0] = [("INBOX", "inbox"), ("Entwürfe", "drafts")]
    operation = sign_in(r)
    assert operation.status == "needs_target"
    path = r.c.context.tmp_path / "config.yaml"
    cfg = yaml.safe_load(path.read_text(encoding="utf-8"))
    cfg["imap"]["oauth_connection"] = "9" * 32
    path.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    with pytest.raises(ValueError, match="Postfachzugang inzwischen"):
        r.runtime.choose_folders(r.c.actor, operation.id, r.c.context.runtime.setup.state().version,
                                 "folders-0001", "INBOX", "Entwürfe")


def test_regression_the_slot_of_a_mailbox_is_asked_under_its_own_target_also_in_the_initial_setup(running):
    """9.3.7 – browser suite: 9.3.5 asked ``/intern/slot`` for a mailbox under the setup draft's target; the active
    access was not found, the replacement named no previous access and failed with ``connection_changed``."""
    r = running
    first = sign_in(r, 2, "mailbox-0002", historical_start="2026-11-28T00:00:00+01:00", enabled=True)
    assert first.status == "active"
    client = r.central.client()
    r.runtime.initial = True  # as in the first setup, where profile sign-ins are bound to the draft
    try:
        assert r.runtime._orphan(client, ["slot"], "gmail", 2, first.candidate) == first.candidate
    finally:
        r.runtime.initial = False
        client.close()
