"""A successful new generation clears only its own connection and rejects late retired-client results."""
from datetime import UTC, datetime
from types import SimpleNamespace as NS

import pytest

from mailhelp.config import MailboxSettings, TargetSettings
from mailhelp.external.connection_logger import ActivationLogger, ConnectionLogger, MailboxConnectionLogger
from mailhelp.persistence.storage import JsonStore
from mailhelp.support.connection_health import ConnectionHealth, ConnectionHealthRecorder
from mailhelp.web.connection_warnings import connection_warnings


@pytest.fixture
def health(tmp_path):
    with JsonStore(tmp_path / "state") as store:
        yield ConnectionHealthRecorder(store, lambda: datetime(2026, 11, 28, tzinfo=UTC))


def test_profile_and_mailbox_warning_generations_are_independent(health):
    c = health
    one = {"service": "google_oauth", "profile": 1, "binding_generation": "old"}
    two = {**one, "profile": 2}
    mail = {"service": "google_oauth", "mailbox": 1, "binding_generation": "mail-old"}
    for context in (one, two, mail):
        c.observe("token_refresh_denied", context)
    new = {**one, "binding_generation": "new"}
    c.observe("binding_selected", new)
    assert len(c.load().problems) == 3  # saving/selecting alone proves no repair
    c.observe("binding_activated", new)
    assert set(c.load().problems) == {"google_oauth:profile-2", "google_oauth:mailbox-1"}
    c.observe("token_refresh_denied", one)
    c.observe("token_credentials_accepted", two)
    assert set(c.load().problems) == {"google_oauth:mailbox-1"}
    html = connection_warnings(c.load().problems.values(), "UTC", hosted_google=True, mailbox_auth={1: "gmail"})
    assert "Postfach 1" in html and "/postfach/oauth?provider=gmail" in html
    c.observe("binding_activated", {**mail, "binding_generation": "mail-new"})
    c.observe("token_refresh_denied", mail)
    assert not c.load().problems
    before = c.load()
    c.observe("binding_selected", {"service": "google_oauth"})
    assert c.load() == before
    assert ConnectionHealth.model_validate({"schema_version": 1}).schema_version == 2


@pytest.mark.parametrize("provider", ["google", "microsoft", "notion"])
def test_connection_logger_tags_actual_generation_and_suppresses_preinstallation_probes(provider):
    records = []
    logger = NS(event=lambda level, module, event, **context: records.append((module, event, context)), other="delegate")
    staged = ActivationLogger(logger)
    target = TargetSettings(google_calendar="primary", todoist_project="inbox")
    if provider == "microsoft":
        target = target.model_copy(update={"calendar_provider": "outlook", "task_provider": "microsoft_todo"})
    if provider == "notion":
        target = target.model_copy(update={"task_provider": "notion"})
    target = target.model_copy(update={provider + "_connection": "a" * 32})
    bound = ConnectionLogger(staged, target, 2)
    service = provider + "_oauth"
    bound.event("INFO", service, "token_credentials_accepted", profile=999)
    assert not records
    staged.active = True
    bound.event("ERROR", service, "token_refresh_denied")
    assert records[-1][2] == {"profile": 2, "binding_generation": "a" * 32}
    assert bound.other == staged.other == "delegate"
    box = MailboxSettings(id=3, host="imap.example.test", port=993, folders=["INBOX"], oauth_connection="b" * 32)
    mail = MailboxConnectionLogger(logger, box, "account-3")
    mail.event("ERROR", "imap", "poll_failed", mailbox=999)
    assert records[-1][2] == {"mailbox": 3, "binding_generation": "b" * 32, "account_id": "account-3"}
    assert mail.other == "delegate"
    plain = MailboxConnectionLogger(logger, box.model_copy(update={"oauth_connection": ""}), "account-3")
    plain.event("INFO", "imap", "request_completed", existing="kept")
    assert records[-1][2] == {"existing": "kept"}
