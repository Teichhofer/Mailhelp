import hashlib

from mailhelp.mailbox.gaps import compare, record
from mailhelp.web.gap_report import report


def test_visible_uids_against_evidence_and_queue(profiled):
    store = profiled.web.store
    account = "a" * 24
    visible = set(range(1, 30)) | {45}
    evidence = {"mail-" + hashlib.sha256(f"{account}:INBOX:3:{uid}".encode()).hexdigest()[:24]
                for uid in range(2, 29)}
    assert compare(account, "INBOX", 3, visible, {29}, evidence, {1}) == dict(
        generation=3, processed=27, excluded=1, waiting=1, missing=[45])
    assert not report(profiled.cfg, store)
    record(store, 1, account, "INBOX", (3, {1, 45}, set()), 1)
    assert "UID 45" in report(profiled.cfg, store, True)
    record(store, 1, account, "INBOX", (4, {90}, {90}))
    assert not report(profiled.cfg, store, True)
    assert "Lücken 0" in report(profiled.cfg, store)
    record(store, 1, account, "INBOX", None)
    assert "unvollständig" in report(profiled.cfg, store)
