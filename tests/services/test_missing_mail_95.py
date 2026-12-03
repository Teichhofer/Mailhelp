"""A vanished IMAP identity must not strand the durable mailbox queue."""
from datetime import UTC, datetime

import pytest

from mailhelp.domain.run import MailRunEntry, MailRunState
from mailhelp.mailbox.imap import ImapReader, MessageNotFound, UIDValidityChanged
from tests.fakes.shared_application import Orch, Store, Telegram, _persisted_run, app
from tests.fakes.shared_core import FakeImap


class VanishingImap(FakeImap):
    def __init__(self):
        super().__init__()
        self.commands = []

    def uid(self, command, *args):
        self.commands.append((command, args))
        if command == "search":
            return "OK", [b""]
        if args[0] == b"2":
            return "OK", [None]
        return super().uid(command, *args)


def reader(server):
    return ImapReader("imap.example.test", 993, "user", "secret",
                      factory=lambda *_a, **_kw: server)


def test_missing_uid_has_a_distinct_verified_cause():
    server = VanishingImap()
    with pytest.raises(RuntimeError, match="nicht mehr vorhanden"):
        reader(server).fetch_uid("INBOX", 2, 7)
    assert server.commands[-1] == ("search", (None, "UID", "2"))


def test_old_processing_entry_no_longer_blocks_following_mail(tmp_path):
    imap = reader(VanishingImap())
    entries = [MailRunEntry(account_id=imap.account_id, folder="INBOX", uidvalidity=7,
                            uid=uid, status=status)
               for uid, status in ((2, "processing"), (3, "queued"))]
    key = f"mail-run-{imap.account_id}"
    store = Store({key: _persisted_run(entries).model_dump(mode="json")})
    service = app(tmp_path, imap, Telegram([]), Orch(), store=store)
    service.mailbox.poll()
    run = MailRunState.model_validate(store.values[key])
    assert [entry.status.value for entry in run.entries] == ["skipped", "completed"]
    assert run.run_complete and run.counters.skipped == 1
    assert service.orchestrator.seen == [3]
    assert not service.mailbox._mail_processing_halted


@pytest.mark.parametrize("status,matches", [
    ("OK", [b"2"]), ("OK", [b"3"]), ("OK", [None]), ("OK", []),
    ("OK", None), ("OK", [b"nonsense"]), ("OK", [b"", b"extra"]),
    ("NO", [b""]), ("BAD", [b""]),
])
def test_unconfirmed_absence_remains_an_ordinary_failure(status, matches):
    class Server(VanishingImap):
        def uid(self, command, *args):
            if command == "search":
                return status, matches
            return super().uid(command, *args)

    with pytest.raises(RuntimeError) as error:
        reader(Server()).fetch_uid("INBOX", 2, 7)
    assert not isinstance(error.value, MessageNotFound)


@pytest.mark.parametrize("change_at", [1, 2, 3])
def test_generation_change_never_skips_an_identity(change_at):
    class Server(VanishingImap):
        checks = 0
        def response(self, key):
            self.checks += 1
            return "UIDVALIDITY", [b"8" if self.checks >= change_at else b"7"]

    with pytest.raises(UIDValidityChanged):
        reader(Server()).fetch_uid("INBOX", 2, 7)


@pytest.mark.parametrize("error", [TimeoutError, ConnectionError])
def test_search_transport_failure_never_confirms_absence(error):
    class Server(VanishingImap):
        def uid(self, command, *args):
            if command == "search":
                raise error("synthetic outage")
            return super().uid(command, *args)

    with pytest.raises(RuntimeError) as caught:
        reader(Server()).fetch_uid("INBOX", 2, 7)
    assert not isinstance(caught.value, MessageNotFound)
    assert isinstance(caught.value.__cause__, error)


@pytest.mark.parametrize("uids", [(2, 3), (3, 2), (2, 2 + 10, 3)])
def test_skip_positions_budget_restart_and_new_discovery(tmp_path, uids):
    from mailhelp.config import MailboxSettings
    from mailhelp.mailbox.imap import MailCandidate
    from mailhelp.mailbox.mailbox_run import MailboxSource
    from mailhelp.persistence.storage import JsonStore

    class Server(VanishingImap):
        def uid(self, command, *args):
            if command == "fetch" and args[0] == b"12":
                return "OK", [None]
            return super().uid(command, *args)

    imap = reader(Server())
    other = reader(Server())
    other.account_id = "a" * 24
    discovered = []
    def discover(folder, *_args):
        discovered.append(folder)
        return [MailCandidate(folder, 7, 4, other.account_id, datetime.now(UTC))]
    other.discover_since = discover
    imap.discover_since = lambda *_args: []
    key = f"mail-run-{imap.account_id}"
    entries = [MailRunEntry(account_id=imap.account_id, folder="INBOX", uidvalidity=7,
                            uid=uid, status="processing" if index == 0 else "queued")
               for index, uid in enumerate(uids)]
    with JsonStore(tmp_path / "state") as store:
        store.save(key, _persisted_run(entries).model_dump(mode="json"))
        service = app(tmp_path, imap, Telegram([]), Orch(), store=store)
        service.mailbox.poll(max_mails=1)
        # A fresh service resumes remaining entries, never the saved skip.
        restarted = app(tmp_path, imap, Telegram([]), Orch(), store=store)
        restarted.mailbox.sources.append(MailboxSource(
            MailboxSettings(id=2, host="other.example.test", port=993, folders=["INBOX"],
                            primary_folder="INBOX"), other))
        restarted.mailbox.poll()
        run = store.load_model(key, MailRunState)
        assert run.run_complete
        assert run.counters.skipped == len(uids) - 1
        assert service.orchestrator.seen + restarted.orchestrator.seen == [3]
        restarted.mailbox.poll()
        assert discovered and restarted.orchestrator.seen[-1] == 4
        assert sum(command == "fetch" and args[0] == b"2"
                   for command, args in imap.connection.commands) == 1


def test_failed_skip_save_is_verified_again_after_restart(tmp_path):
    class FailingStore(Store):
        fail = True
        def save(self, name, value):
            if self.fail and value.get("counters", {}).get("skipped"):
                raise OSError("synthetic disk failure")
            super().save(name, value)

    imap = reader(VanishingImap())
    entry = MailRunEntry(account_id=imap.account_id, folder="INBOX", uidvalidity=7,
                         uid=2, status="processing")
    key = f"mail-run-{imap.account_id}"
    store = FailingStore({key: _persisted_run([entry]).model_dump(mode="json")})
    service = app(tmp_path, imap, Telegram([]), Orch(), store=store)
    with pytest.raises(OSError, match="disk"):
        service.mailbox.poll()
    assert store.values[key]["entries"][0]["status"] == "processing"
    store.fail = False
    restarted = app(tmp_path, imap, Telegram([]), Orch(), store=store)
    restarted.mailbox.poll()
    assert store.values[key]["entries"][0]["status"] == "skipped"


def test_missing_original_during_resume_preserves_state_and_stops_automatic_retry(tmp_path):
    from mailhelp.domain.mail import MailState
    from mailhelp.domain.processing import ProcessingErrorCode
    from tests.fakes.factories import build_proposal
    from tests.fakes.processing_retry import errored

    state = errored()
    state.proposals = [build_proposal()]
    state.steps.completion = "pending"
    state.steps.action_detection = "pending"
    state.awaiting_relevance = False
    state.processing_retry = None
    state.deferred_until = None
    state.imap.uid = 2
    state.imap.uidvalidity = 7
    imap = reader(VanishingImap())
    state.imap.account_id = imap.account_id
    state.config_fingerprint = "0" * 64
    name = f"mail-state-{state.id}"
    store = Store({name: state.model_dump(mode="json")})
    service = app(tmp_path, imap, Telegram([]), Orch(), store=store)
    before = state.model_dump(mode="json")
    service.mailbox.resume_pending()
    saved = store.load_model(name, MailState)
    assert saved.error.code == ProcessingErrorCode.MESSAGE_NOT_FOUND
    assert saved.error.retryable is False and saved.processing_retry.abandoned
    for field, value in before.items():
        if field not in {"error", "processing_retry", "deferred_until"}:
            assert saved.model_dump(mode="json")[field] == value
    commands = list(imap.connection.commands)
    service.mailbox.resume_pending()
    assert imap.connection.commands == commands
    assert service.orchestrator.seen == [] and service.telegram.sent == []
