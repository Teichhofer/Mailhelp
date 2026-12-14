"""Frozen 9.6.1 data and independent provider, shared by upgrade and offline restore."""
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

from mailhelp.domain.run import MailRunState
from mailhelp.mailbox.imap import FetchedMail
from mailhelp.mailbox.mailbox_run import _checkpoint_name
from mailhelp.persistence.storage import JsonStore
from mailhelp.review.inbox import CommandInbox
from mailhelp.telegram import TelegramDialogController
from tests.fakes.safety_harness import PersistentWriter
from tests.fakes.shared_application import Orch, Telegram, app
from tests.fakes.shared_telegram_dialog import Logger
from tests.fakes.shared_telegram_dialog import Telegram as DialogTelegram
from tests.scenarios.web_scenario import mail_id

FROZEN = Path(__file__).parents[1] / "upgrade" / "state-9.6.1.json"
DIGEST = "1785ac7d3c0df5a015b800cb81d78065a142c50c316c9a465e690946bca11594"
KEY = f"mailhelp:{mail_id(1)}:action:v1"


def install(data, provider):
    raw = FROZEN.read_text(encoding="utf-8")
    assert hashlib.sha256(raw.encode()).hexdigest() == DIGEST
    fixture = json.loads(raw)
    for name, value in fixture["files"].items():
        target = data / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(value), encoding="utf-8")
    provider.write_text(json.dumps(fixture["provider"]), encoding="utf-8")
    return fixture["entry"]


class Reader:
    account_id = "b" * 24
    last_uidvalidity = 7

    def discover_since(self, folder, *args):
        return []

    def fetch_uid(self, folder, uid, validity):
        assert (folder, validity) == ("INBOX", 7)
        return FetchedMail(folder, validity, uid, b"example", self.account_id, datetime(2026, 10, 11, tzinfo=UTC))


def resume(data, provider, entry):
    reader = Reader()
    checkpoint = _checkpoint_name(reader.account_id, "INBOX")
    with JsonStore(data) as store:
        assert store.load(checkpoint)["completed_uid_ranges"] == [[1, 1]]
        assert store.load(f"proposal-{mail_id(1)}-action")["status"] == "writing"
        inbox = CommandInbox(store)
        edits = [item for item in inbox.queued() if item.command.patch is not None]
        assert len(edits) == 2
        assert {item.command.proposal_id for item in edits} == {"task"}
        assert {item.command.idempotency_key for item in edits} == {"edit-0002", "edit-0003"}

    for restart in range(2):
        with JsonStore(data) as store:
            writer = PersistentWriter(provider)
            inbox = CommandInbox(store)
            dialog = TelegramDialogController(store, DialogTelegram(), 1, 2, Logger(), {"todoist": writer}, commands=inbox)
            dialog.review.web_authorizer = lambda actor: actor == "web:synthetic"
            dialog.poll_once()
            assert inbox.get(entry).status == "done"
            for edit in edits:
                assert inbox.get(edit.id).status == "done"
                assert not inbox.submit(edit.command)[1]
            created = store.load(f"proposal-{mail_id(1)}-action")
            assert (created["version"], created["status"], created["external_id"]) == (1, "created", "external-1")
            assert len(store.load("action-ledger")["entries"]) == 1
            omitted, cleared, pending = (store.load(f"proposal-{mail_id(n)}-task") for n in (2, 3, 4))
            assert (omitted["title"], omitted["version"], omitted["due"]) == ("Edited", 2, "2027-01-05")
            assert (cleared["version"], cleared["due"]) == (2, None)
            assert (pending["version"], pending["status"]) == (1, "pending_confirmation")
            service = app(data.parent, reader, Telegram([]), Orch(), store=store, global_newest_first=True)
            if not restart:
                service.mailbox.poll(max_mails=3)
                assert service.orchestrator.seen == [2, 3]
            run = store.load_model(f"mail-run-{reader.account_id}", MailRunState)
            assert run.counters.completed == 3 and {item.account_id for item in run.entries} == {reader.account_id}
            if restart:
                assert service.mailbox.poll(max_mails=3) == []
                assert service.orchestrator.seen == []
            assert store.load(checkpoint)["completed_uid_ranges"] == [[1, 3]]
            assert writer.state()["calls"] == [["reconcile", KEY], ["create", KEY], ["reconcile", KEY]]

