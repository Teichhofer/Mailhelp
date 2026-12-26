"""Run the 10.0 upgrade matrix with isolated source trees and synthetic data only."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

REVISIONS = ("5b7d3a4b", "0d0bf0e9", "2649cabb", "292b90be", "da6ad3cf", "5a6e9948", "2492cbe1")
ROOT = Path(__file__).resolve().parents[2]


def probe(root: Path, data: Path, operation: str) -> None:
    sys.path[:0] = [str(root / "src"), str(root)]
    from mailhelp import __version__, state_names
    from mailhelp.config import RetentionSettings
    from mailhelp.domain.mail import MailState
    from mailhelp.domain.proposal import Proposal
    from mailhelp.notifications.drafts import ReplyDraft
    from mailhelp.persistence.storage import JsonStore
    from mailhelp.review.inbox import CommandInbox
    from mailhelp.web.auth import SESSIONS, SessionState, WebAuth
    from tests.fakes.safety_harness import seed
    from tests.fakes.shared_web_auth import SECRET
    from tests.scenarios.web_scenario import mail_id

    mid = mail_id(1)
    if operation == "seed":
        seed(data)
        with JsonStore(data) as store:
            auth = WebAuth(store, SECRET, 30, lambda _: None)
            auth.enter_customer_mode("synthetic")
            for role in ("customer", "operator"):
                auth.redeem(role, auth.issue_code(role), role)
            store.save(state_names.draft(mid), dict(text="Entwurf", version=1, intent="reply",
                                                    operations={}, status="editing", error=None))
            store.save("policy", RetentionSettings(full_mail_days=17, history_days=41,
                                                   analysis_days=8).model_dump(mode="json"))
    with JsonStore(data) as store:
        mail = store.load_model(state_names.mail(mid), MailState)
        proposal = store.load_model(f"proposal-{mid}-action", Proposal)
        assert mail.proposals[0] == proposal and proposal.status == "pending_confirmation"
        entries = CommandInbox(store).queued()
        assert len(entries) == 1 and entries[0].command.version == proposal.version == 1
        assert entries[0].command.idempotency_key == "synthetic-confirm"
        policy = store.load_model("policy", RetentionSettings)
        assert (policy.full_mail_days, policy.history_days, policy.analysis_days) == (17, 41, 8)
        assert ReplyDraft(text=store.load(state_names.draft(mid))["text"]).text == "Entwurf"
        sessions = store.load_model(SESSIONS, SessionState).sessions
        assert {(s.role, s.instance) for s in sessions} == {("customer", "synthetic"), ("operator", "synthetic")}
        if operation == "rewrite":
            for name, model in ((state_names.mail(mid), mail), (f"proposal-{mid}-action", proposal)):
                store.save(name, model.model_dump(mode="json"))
    print(__version__, operation, flush=True)


def snapshot(data: Path) -> str:
    files = {f.name: json.loads(f.read_text("utf8")) for f in data.glob("*.json")}
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()


def matrix(base: Path, revisions: tuple[str, ...] = REVISIONS, starts: tuple[int, ...] = (0, -1)) -> None:
    def run(root: Path, data: Path, operation: str) -> None:
        subprocess.run([sys.executable, "-I", __file__, root, data, operation], check=True)

    for rev in revisions:
        archive = base / "source.tar"
        subprocess.run(["git", "-c", "core.autocrlf=false", "archive", "-o", archive, rev,
                        "src", "tests/fakes", "tests/scenarios"], cwd=ROOT, check=True)
        with tarfile.open(archive) as source:
            source.extractall(base / rev, filter="data")
    for index in starts:
        start = index % len(revisions)
        backup = base / f"backup-{start}"
        run(base / revisions[start], backup, "seed")
        expected = snapshot(backup)
        for mode in ("direct", "step"):
            data = base / f"{mode}-{start}"
            shutil.copytree(backup, data)
            if mode == "step":
                for rev in revisions[start + 1:]:
                    run(base / rev, data, "rewrite")
                    run(base / rev, data, "check")
            run(ROOT, data, "rewrite")
            run(ROOT, data, "check")
            if mode == "direct":
                direct = snapshot(data)
            else:
                assert snapshot(data) == direct
            assert snapshot(backup) == expected
            restored = base / f"restore-{mode}-{start}"
            shutil.copytree(backup, restored)
            assert snapshot(restored) == expected
            run(base / revisions[start], restored, "check")
            assert snapshot(restored) == expected
            print(revisions[start], mode, "restore verified")


if __name__ == "__main__":
    if len(sys.argv) == 4:
        probe(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
    else:
        with tempfile.TemporaryDirectory() as work:
            matrix(Path(work))
