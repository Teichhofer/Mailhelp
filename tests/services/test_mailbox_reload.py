"""Activated mailboxes join the running service only at a mail-cycle boundary."""
from contextlib import ExitStack
from threading import Event
from types import SimpleNamespace as NS

import pytest

from mailhelp.config import ImapCredentials, ImapSettings, Secrets
from mailhelp.config.target_settings import HostedAuthSettings
from mailhelp.external.contracts import ExternalUnavailable
from mailhelp.mailbox.imap import account_id
from mailhelp.mailbox.mailbox_run import MailboxSource
from mailhelp.mailbox.mailbox_runtime import MailboxRuntime
from mailhelp.mailbox.pending_reader import PendingMailboxReader
from mailhelp.runtime.experience import ExperienceRuntime
from tests.fakes.shared_application import Imap, Orch, Telegram, app
from tests.fakes.shared_decision_test import secrets


class Reader:
    instances = []
    fail = None

    def __init__(self, host, port, username, password, *args, **kwargs):
        if host == Reader.fail:
            raise OSError("private-connection-details")
        self.account_id, self.closed = account_id(host, port, username), False
        self.options = kwargs
        Reader.instances.append(self)

    def close(self):
        self.closed = True


@pytest.fixture
def reloadable(profiled, monkeypatch):
    ctx = profiled
    Reader.instances, Reader.fail = [], None
    monkeypatch.setattr("mailhelp.mailbox.imap.ImapReader", Reader)
    keys = secrets().model_dump()
    keys["imap"] = {n: {"username": f"user-{n}", "password": f"pw-{n}"} for n in range(1, 5)}
    ctx.keys = Secrets.model_validate(keys)
    ctx.app.sources = [MailboxSource(box, Reader(box.host, box.port, f"user-{box.id}", "pw"))
                       for box in ctx.cfg.imap.enabled_mailboxes()]
    ctx.original_sources = list(ctx.app.sources)
    ctx.app.mailbox = NS(settings=ctx.cfg, sources=ctx.app.sources)
    ctx.app.stop_event = Event()
    ctx.app.logger.metrics = NS(mailbox_numbers={"existing": 1})
    ctx.events = []
    ctx.app.logger.event = lambda *args, **kwargs: ctx.events.append((args, kwargs))
    ctx.app.iserv = None
    ctx.app.experience = None
    ctx.shared_keys = ctx.keys.model_copy(deep=True)
    del ctx.shared_keys.imap[3]
    ctx.controller = MailboxRuntime(ctx.app, ExitStack(), ctx.shared_keys)
    boxes = [*ctx.cfg.imap.configured_mailboxes(), ctx.cfg.imap.mailbox(1).model_copy(
        update={"id": 3, "host": "new.example.test", "label": "Verein", "drafts_folder": "Entwürfe"})]
    ctx.new_settings = ctx.cfg.model_copy(update={"imap": ImapSettings(mailboxes=boxes)})
    yield ctx
    ctx.controller.close()


@pytest.mark.parametrize("experience", [False, True])
def test_install_preserves_running_sources_and_connects_all_consumers(reloadable, experience):
    ctx = reloadable
    updates = []
    if experience:
        ctx.app.experience = NS(add_mailboxes=lambda cfg, keys: updates.append((cfg, keys)))
        ctx.app.iserv = NS(sources=[NS(reader=NS(account_id="iserv"), account=NS(label="Schule"))])
    ctx.controller.apply_pending()
    assert len(Reader.instances) == 2
    ctx.controller.request(ctx.new_settings, ctx.keys)
    assert len(ctx.app.sources) == 2
    ctx.controller.apply_pending()
    assert ctx.app.sources[:2] == ctx.original_sources and len(ctx.app.sources) == 3
    source = ctx.app.sources[2]
    assert not any(source.reader.closed for source in ctx.app.sources)
    assert ctx.app.mailbox.sources is ctx.app.sources
    assert ctx.app.settings is ctx.app.mailbox.settings
    assert ctx.app.configuration.active.imap.mailbox(3).label == "Verein"
    assert ctx.shared_keys.imap[3].username == "user-3"
    assert ctx.app.orchestrator.mailbox_numbers[source.account_id] == 3
    assert ctx.app.logger.metrics.mailbox_numbers[source.account_id] == 3
    assert ctx.app.logger.metrics.mailbox_numbers["existing"] == 1
    assert ctx.events[-1] == (("INFO", "imap", "mailboxes_activated"), {"count": 1})
    assert bool(updates) == experience
    # A repeated pending snapshot cannot install a second reader for the same mailbox.
    ctx.controller.request(ctx.new_settings, ctx.keys)
    ctx.controller.apply_pending()
    assert len(Reader.instances) == 3
    ctx.controller.close()
    assert source.reader.closed and not ctx.original_sources[0].reader.closed


def test_reload_waits_for_oauth_folder_selection_before_connecting(reloadable, monkeypatch):
    ctx = reloadable
    monkeypatch.setattr("mailhelp.mailbox.imap.HostedAuthClient", lambda settings: NS())
    ctx.app.settings.hosted_auth = HostedAuthSettings(
        enabled=True, service_url="https://auth.example.test", instance_id="example",
        certificate="client.pem", key="client.key", ca="ca.pem")
    username = "mail@example.test"
    ctx.keys.imap[3] = ImapCredentials(username=username, password="")
    box = ctx.new_settings.imap.mailbox(3).model_copy(update={
        "host": "imap.gmail.com", "port": 993, "auth_method": "gmail", "oauth_connection": "a" * 32,
        "oauth_username": username, "oauth_pending": True})
    ctx.new_settings.imap.mailboxes[-1] = box
    ctx.controller.request(ctx.new_settings, ctx.keys)
    ctx.controller.apply_pending()
    waiting = ctx.app.sources[-1].reader
    assert isinstance(waiting, PendingMailboxReader) and len(Reader.instances) == 2
    assert waiting.account_id == account_id(box.host, box.port, username)
    with pytest.raises(ExternalUnavailable, match="Postfachordner"):
        waiting.check_access()
    ready = ctx.new_settings.model_copy(deep=True)
    ready.imap.mailboxes[-1] = box.model_copy(update={"oauth_pending": False, "folders": ["INBOX"]})
    ctx.controller.request(ready, ctx.keys)
    ctx.controller.apply_pending()
    assert len(Reader.instances) == 3 and ctx.app.sources[-1].reader is Reader.instances[-1]
    assert ctx.app.sources[-1].account_id == waiting.account_id
    assert ctx.app.sources[:2] == ctx.original_sources


def test_revoked_authorization_during_reader_creation_cannot_install_or_retry_unguarded(reloadable, monkeypatch):
    ctx = reloadable
    authorized = [True]
    original = Reader.__init__
    def revoke(reader, *args, **kwargs):
        original(reader, *args, **kwargs)
        authorized[0] = False
    monkeypatch.setattr(Reader, "__init__", revoke)
    ctx.controller.authorize_mailbox = lambda mailbox: authorized[0]
    ctx.controller.request(ctx.new_settings, ctx.keys)
    ctx.controller.apply_pending()
    assert ctx.app.sources == ctx.original_sources and Reader.instances[-1].closed
    ctx.controller.apply_pending()
    assert ctx.app.sources == ctx.original_sources and Reader.instances[-1].closed
    monkeypatch.setattr(Reader, "__init__", original)
    authorized[0] = True
    ctx.controller.apply_pending()
    assert len(ctx.app.sources) == 3 and not Reader.instances[-1].closed


def test_failed_connection_closes_new_readers_and_retries_without_partial_install(reloadable):
    ctx = reloadable
    fourth = ctx.new_settings.imap.mailbox(3).model_copy(update={"id": 4, "host": "fail.example.test"})
    settings = ctx.new_settings.model_copy(deep=True)
    settings.imap.mailboxes.append(fourth)
    Reader.fail = fourth.host
    ctx.controller.request(settings, ctx.keys)
    ctx.controller.apply_pending()
    assert len(ctx.app.sources) == 2 and ctx.app.settings is ctx.cfg
    assert Reader.instances[2].closed and 3 not in ctx.shared_keys.imap
    assert ctx.controller.pending is not None
    assert ctx.events[-1] == (("ERROR", "imap", "activation_failed"), {})
    Reader.fail = None
    ctx.controller.apply_pending()
    assert len(ctx.app.sources) == 4 and ctx.controller.pending is None


def test_reconnect_replaces_one_reader_at_the_safe_boundary(reloadable):
    ctx = reloadable
    cfg = ctx.cfg.model_copy(deep=True)
    cfg.imap.mailboxes[0] = cfg.imap.mailbox(1).model_copy(update={"label": "Reconnected"})
    old = ctx.app.sources[0]
    ctx.controller.request(cfg, ctx.keys)
    assert ctx.app.sources[0] is old and not old.reader.closed
    ctx.controller.apply_pending()
    assert ctx.app.sources[0] is not old and old.reader.closed
    assert ctx.app.sources[0].account_id == old.account_id
    assert ctx.app.sources[1] is ctx.original_sources[1] and not ctx.app.sources[1].reader.closed
    ctx.controller.request(cfg, ctx.keys)
    ctx.controller.apply_pending()
    assert len(Reader.instances) == 3


def test_failed_reconnect_keeps_the_old_reader(reloadable):
    ctx = reloadable
    cfg = ctx.cfg.model_copy(deep=True)
    cfg.imap.mailboxes[0] = cfg.imap.mailbox(1).model_copy(update={"host": "fail.example.test"})
    Reader.fail = "fail.example.test"
    ctx.controller.request(cfg, ctx.keys)
    ctx.controller.apply_pending()
    assert ctx.app.sources == ctx.original_sources and not ctx.original_sources[0].reader.closed
    assert ctx.controller.pending is not None


@pytest.mark.parametrize("drafts", [False, True])
@pytest.mark.parametrize("multiple", [False, True])
def test_experience_updates_draft_targets_and_mailbox_filters(reloadable, drafts, multiple):
    ctx = reloadable
    feature = ExperienceRuntime.__new__(ExperienceRuntime)
    feature.app, feature.site = ctx.app, ctx.web.site
    feature.mailbox_numbers = {}
    feature.draft_targets = {} if drafts else None
    ctx.app.settings = ctx.new_settings
    if not multiple:
        ctx.app.sources[:] = ctx.app.sources[:1]
    feature.add_mailboxes(ctx.new_settings, ctx.keys)
    new_account = account_id("new.example.test", 993, "user-3")
    if drafts:
        assert feature.mailbox_numbers[new_account] == 3
        target = feature.draft_targets[new_account]
        assert target.sender == "user-3" and target.folder == "Entwürfe"
        assert feature.draft_policy(new_account)[0] == ctx.cfg.smart_reply
    assert bool(ctx.web.site.views.mailboxes) == multiple
    if multiple:
        assert ctx.web.site.views.mailboxes == ctx.web.site.archive.queries.mailboxes


def test_mail_cycle_installs_mailboxes_then_iserv_before_polling(tmp_path):
    service = app(tmp_path, Imap([]), Telegram([]), Orch())
    calls = []
    service.mailbox_runtime = NS(apply_pending=lambda: calls.append("imap"))
    service.iserv_runtime = NS(apply_pending=lambda: calls.append("iserv"))
    service.iserv = NS(poll=lambda limit: calls.append("poll"))
    service._poll_telegram = lambda timeout=None: True
    service._idle = lambda delay: None
    assert service._cycle(None, False)
    assert calls == ["imap", "iserv", "poll"]
