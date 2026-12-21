"""R1: crash either side of the only durable migration boundary, plus independent rollback."""
import hashlib
import shutil

import pytest

from mailhelp.domain.mail import MailState
from mailhelp.domain.processing import ProposalClarificationState
from mailhelp.domain.proposal import Proposal
from mailhelp.persistence import storage
from mailhelp.persistence.storage import CorruptState, JsonStore
from tests.fakes.upgrade_961 import install, resume
from tests.scenarios.web_scenario import mail_id, proposal


@pytest.mark.parametrize("after", [False, True])
@pytest.mark.parametrize("kind,version", [("mail", 6), ("mail", 7), ("mail", 8),
                                          ("question", 1), ("question", 2), ("question", 3), ("proposal", 2)])
def test_interrupted_document_is_restartable(tmp_path, monkeypatch, kind, version, after):
    mid = mail_id(1)
    if kind == "mail":
        model = MailState
        data = dict(id=mid, config_fingerprint="a" * 64, steps={},
                    created_at="2026-12-01T10:00:00Z", updated_at="2026-12-01T10:00:00Z",
                    imap=dict(account_id="1" * 24, folder="INBOX", uid=1, uidvalidity=1))
    elif kind == "question":
        model = ProposalClarificationState
        data = dict(mail_id=mid, proposal_id="task", version=1, question="Wann?")
    else:
        model = Proposal
        data = proposal(1, "task").model_dump(mode="json")
        data.pop("target_profile")
    data["schema_version"] = version
    with JsonStore(tmp_path) as store:
        store.save("item", data)
        expected = store.peek_model("item", model)
        replace = storage.replace_path

        def interrupt(source, target):
            if after:
                replace(source, target)
            raise InterruptedError

        with monkeypatch.context() as patch:
            patch.setattr(storage, "replace_path", interrupt)
            with pytest.raises(InterruptedError):
                store.load_model("item", model)
    with JsonStore(tmp_path) as store:
        assert store.load_model("item", model) == expected
        revision = store.revision
        assert store.load_model("item", model) == expected and store.revision == revision


def test_restore_incompatible_copy_and_reconcile_before_retry(tmp_path):
    backup, provider = tmp_path / "backup", tmp_path / "external.json"
    entry = install(backup, provider)

    def manifest(directory):
        return {p.relative_to(directory): hashlib.sha256(p.read_bytes()).digest()
                for p in directory.rglob("*") if p.is_file()}

    expected = manifest(backup)
    broken = shutil.copytree(backup, tmp_path / "broken")
    with JsonStore(broken) as store:
        name = f"proposal-{mail_id(1)}-action"
        store.save(name, {**store.load(name), "schema_version": 999})
        with pytest.raises(CorruptState):
            store.load_model(name, Proposal)
    restored = shutil.copytree(backup, tmp_path / "restored")
    assert manifest(restored) == expected
    resume(restored, provider, entry)
    assert manifest(backup) == expected
