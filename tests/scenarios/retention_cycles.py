"""Run the longer offline measurement with python -m tests.scenarios.retention_cycles."""
import gc
import json
import threading
import tracemalloc
from datetime import timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

from mailhelp.config import RetentionSettings
from mailhelp.domain.mail import MailState
from mailhelp.domain.proposal import ProposalStatus
from mailhelp.mailbox.imap import ImapReader
from mailhelp.persistence.storage import JsonStore
from mailhelp.runtime.retention import RetentionService
from tests.fakes.shared_retention import NOW, Log, state


def fetch_after_disconnect(uid, connections):
    class Session:
        def __init__(self, *args, **kwargs):
            connections.add(self)
            self.interrupt = not opened
            opened.append(self)

        def login(self, *args):
            return "OK", []

        def select(self, folder, readonly):
            assert readonly
            if self.interrupt:
                raise TimeoutError("synthetic disconnect")
            return "OK", []

        def response(self, key):
            return key, [b"7"]

        def uid(self, command, *args):
            if command == "search":
                return "OK", [str(uid).encode()]
            assert command == "fetch"
            return "OK", [(b'1 (INTERNALDATE "16-Sep-2026 10:00:00 +0000" BODY[] {4}', b"test")]

        def logout(self):
            connections.remove(self)

    opened = []
    reader = ImapReader("imap.example.test", 993, "synthetic", "example", factory=Session)
    try:
        mail, = reader.fetch_since("INBOX", uid - 1, 7)
        assert mail.uid == uid and len(opened) == 2
        assert reader.fetch_since("INBOX", uid, 7) == []
        return mail
    finally:
        reader.close()


def cycles(directory, days, measure=False):
    connections, samples = set(), []
    with JsonStore(directory) as store:
        pending = state("f" * 24, status=ProposalStatus.PENDING_CONFIRMATION)
        store.save("mail-" + pending.id, pending.model_dump(mode="json"))
    for day in range(1, days + 1):
        now = NOW + timedelta(days=day)
        fetched = fetch_after_disconnect(day, connections)
        with JsonStore(directory) as store:
            item = state(f"{day:024x}", age=-day)
            item.imap = item.imap.model_copy(update={"account_id": fetched.account_id, "uid": day})
            store.save("mail-" + item.id, item.model_dump(mode="json"))
            cleanup = RetentionService(store, RetentionSettings(full_mail_days=2), Log(), lambda now=now: now)
            result = cleanup.run()
            assert result.protected == 1 and result.mail_scrubbed == int(day > 2)
            assert store.load_model("mail-" + pending.id, MailState).mail
            assert store.load_model("mail-" + item.id, MailState).mail
            if day > 2:
                old = store.load_model(f"mail-{day-2:024x}", MailState)
                assert old.mail is None and old.imap.uid == day - 2
                assert old.write_attempts[0].idempotency_key == "stable-key"
        assert not connections
        count = len(list(directory.glob("mail-*.json")))
        assert count == day + 1  # one protected mail plus durable duplicate protection for every UID
        if measure:
            gc.collect()
            samples.append(dict(day=day, connections=len(connections), threads=threading.active_count(),
                                files=len(list(directory.rglob("*.json"))), mail_files=count,
                                python_bytes=tracemalloc.get_traced_memory()[0]))
    return samples


if __name__ == "__main__":
    with TemporaryDirectory() as root:
        tracemalloc.start()
        print(json.dumps(cycles(Path(root), 32, measure=True), indent=2))

