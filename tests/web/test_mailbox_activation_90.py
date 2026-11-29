"""Consent, folder choice, disabled boxes and replay through the production mailbox activation site."""
from types import SimpleNamespace as NS
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest

from inboxstride_auth.google import Client, GoogleTokens
from inboxstride_auth.models import MAIL_SCOPES
from mailhelp.config import MailboxSettings
from mailhelp.web.mailbox_oauth_site import MailboxOAuthContext
from tests.fakes.hosted_google import settings
from tests.fakes.hosted_web import central, fields
from tests.fakes.initial_harness import initial, request


@pytest.fixture
def mailbox(initial, central):
    h = initial
    h.advance()
    state = h.setup.state()
    state.config["hosted_auth"] = settings().model_dump()
    h.setup._save(state)
    tokens = GoogleTokens(Client("synthetic-mail", "synthetic-secret"), transport=httpx.MockTransport(
        lambda req: httpx.Response(200, json={"access_token": "private-mail", "refresh_token": "private-refresh",
            "token_type": "Bearer", "expires_in": 3600, "scope": " ".join(MAIL_SCOPES["gmail"])})))
    central.service.mail_providers["gmail"] = tokens
    parent = h.oauth.activation
    parent.hub = lambda: central.client()
    folders, calls = [[("INBOX", "inbox"), ("Entwürfe", "drafts")]], []
    def read(number):
        cfg = parent.settings()
        return (cfg.imap.mailbox(number) or MailboxSettings(id=number, host="imap.example.invalid", port=993,
                                                          folders=["INBOX"]),
                h.setup.state().version, parent.revision())
    def probe(box, username):
        calls.append((box, username))
        return folders[0]
    runtime = parent.children[0]
    runtime.hub = parent.hub
    runtime.context = MailboxOAuthContext(read, lambda *a: None, probe)
    yield NS(h=h, central=central, runtime=runtime, folders=folders, calls=calls)
    tokens.close()
    runtime.close()


def connect(c, number=1, **options):
    h = c.h
    offer = request(h, "GET", f"/postfach/oauth?provider=gmail&mailbox={number}")
    assert offer.status == 200
    form = {**fields(offer.body.decode(), "/postfach/oauth"), "username": "new@example.test", **options}
    if "enabled" not in options:
        form.pop("enabled", None)  # unchecked checkboxes are not submitted by a real browser
    start = request(h, "POST", "/postfach/oauth", form)
    assert start.status == 303
    back = urlsplit(c.central.google_return(start.headers["Location"]))
    receipt = parse_qs(back.query)["beleg"][0]
    before = c.runtime.revision()
    assert request(h, "GET", back.path + "?" + back.query, token=False).status == 200
    page = request(h, "GET", "/postfach/oauth/ordner?beleg=" + receipt)
    assert c.runtime.revision() == before
    finish_form = fields(page.body.decode(), "/einrichtung/postfach/abschluss")
    answer = request(h, "POST", "/einrichtung/postfach/abschluss", finish_form)
    assert answer.status == 303
    return c.runtime.pending(h.actor, "gmail"), answer, finish_form


def test_mailbox_access_is_installed_without_widening_history_or_changing_private_environment(mailbox):
    c = mailbox
    before = c.runtime.settings().imap.mailbox(1)
    env = (c.h.directory / ".env").read_bytes()
    operation, answer, form = connect(c)
    assert operation.status == "active", operation
    box = c.runtime.settings().imap.mailbox(1)
    assert (box.folders, box.historical_start, box.enabled, box.target_profile) == (
        before.folders, before.historical_start, before.enabled, before.target_profile)
    assert box.oauth_connection == operation.candidate and box.oauth_username == "new@example.test"
    assert (c.h.directory / ".env").read_bytes() == env
    assert request(c.h, "GET", answer.headers["Location"]).status == 200
    assert request(c.h, "POST", "/einrichtung/postfach/abschluss", form).status == 303
    assert len(c.runtime.engine.journal().operations) == 1
    assert c.calls[0][1] == "new@example.test"


def test_missing_folder_blocks_retrieval_until_explicit_versioned_selection(mailbox):
    c = mailbox
    c.folders[0] = [("INBOX", "inbox"), ("Drafts", "drafts")]
    operation, answer, _form = connect(c)
    assert operation.status == "needs_target" and c.runtime.settings().imap.mailbox(1).oauth_pending
    page = request(c.h, "GET", answer.headers["Location"])
    form = {**fields(page.body.decode(), "/postfach/oauth/ordner"), "inbox": "INBOX", "drafts": "Drafts"}
    assert request(c.h, "POST", "/postfach/oauth/ordner", {**form, "csrf": "wrong"}).status == 403
    assert request(c.h, "POST", "/postfach/oauth/ordner", {**form, "version": "0"}).status == 409
    assert request(c.h, "POST", "/postfach/oauth/ordner", form).status == 303
    box = c.runtime.settings().imap.mailbox(1)
    assert box.drafts_folder == "Drafts" and not box.oauth_pending
    assert c.runtime.pending(c.h.actor, "gmail").status == "active"


def test_new_mailbox_requires_history_and_keeps_disabled_default(mailbox):
    c = mailbox
    operation, _answer, _form = connect(c, 2, label="Arbeit", historical_start="2026-11-28T00:00:00+01:00",
                                        target_profile="1")
    assert operation.status == "needs_target", operation  # new box's default Drafts is not available
    box = c.runtime.settings().imap.mailbox(2)
    assert not box.enabled and box.label == "Arbeit" and box.target_profile == 1
    assert c.runtime.settings().imap.mailbox(1).auth_method == "password"


@pytest.mark.parametrize("method,path,form", [
    ("GET", "/postfach/oauth?provider=foreign&mailbox=1", None),
    ("GET", "/postfach/oauth/ordner?auftrag=missing", None),
    ("POST", "/postfach/oauth", {}),
    ("POST", "/postfach/oauth/ordner", {}),
    ("POST", "/einrichtung/postfach/abschluss", {}),
])
def test_mailbox_failures_never_expose_provider_details(mailbox, method, path, form):
    c = mailbox
    form = {"csrf": c.h.auth.csrf_token(c.h.session.id), **(form or {})}
    answer = request(c.h, method, path, form)
    assert answer.status == 409 and b"private" not in answer.body
    assert not c.runtime.engine.journal().operations


def test_cancelled_mailbox_callback_does_not_change_settings(mailbox):
    c = mailbox
    before = c.runtime.revision()
    assert request(c.h, "GET", "/einrichtung/postfach/abschluss?error=access_denied").status == 200
    assert c.runtime.revision() == before
