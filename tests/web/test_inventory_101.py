import hashlib
from zoneinfo import ZoneInfo

from mailhelp.mailbox.gaps import compare, record
from mailhelp.web.gap_report import report

BERLIN = ZoneInfo("Europe/Berlin")


def test_visible_uids_against_evidence_and_queue(profiled):
    store = profiled.web.store
    account = "a" * 24
    visible = set(range(1, 30)) | {45}
    evidence = {"mail-" + hashlib.sha256(f"{account}:INBOX:3:{uid}".encode()).hexdigest()[:24]
                for uid in range(2, 29)}
    assert compare(account, "INBOX", 3, visible, {29}, evidence, {1}) == dict(
        generation=3, processed=27, excluded=1, waiting=1, missing=[45])
    assert not report(profiled.cfg, store, BERLIN)
    record(store, 1, account, "INBOX", (3, {1, 45}, set()), 1)
    assert "UID 45" in report(profiled.cfg, store, BERLIN, True)
    record(store, 1, account, "INBOX", (4, {90}, {90}))
    assert not report(profiled.cfg, store, BERLIN, True)
    assert "Lücken 0" in report(profiled.cfg, store, BERLIN)
    record(store, 1, account, "INBOX", None)
    assert "unvollständig" in report(profiled.cfg, store, BERLIN)


def test_poll_uses_real_discovery_generation_and_only_completed_ranges(profiled):
    from types import SimpleNamespace

    from mailhelp.mailbox.run_polling import _discover_folder
    store = profiled.web.store
    reader = SimpleNamespace(discover_since=lambda *args: [], inventory=(7, {3, 5, 6}, {6}))
    source = SimpleNamespace(mailbox=profiled.cfg.imap.enabled_mailboxes()[0], account_id="c"*24, reader=reader)
    service = SimpleNamespace(store=store, _start_checkpoint=lambda *args: ({"start_uid": 2}, [(3, 5)]),
                              _remember_generation=lambda *args: None)
    _discover_folder(service, source, "INBOX", False, False, {}, [])
    scan = store.peek("folder-inventory")["1"]["INBOX"]
    assert scan["missing"] == [3, 5] and scan["generation"] == 7 and scan["waiting"] == 1


def _box(profiled, *folders):
    """The settings with one mailbox that reads *folders*."""
    from types import SimpleNamespace
    box = SimpleNamespace(id=1, label="Büro & Hof", folders=list(folders))
    return SimpleNamespace(imap=SimpleNamespace(enabled_mailboxes=lambda: [box]))


def _visible(html):
    """What the page shows before anything is unfolded."""
    return html.split("<details")[0]


def test_folders_without_gaps_are_one_sentence_and_a_folded_list(profiled):
    store = profiled.web.store
    cfg = _box(profiled, "INBOX", "Schule", "Neu")
    store.save("folder-inventory", {"1": {
        name: dict(generation=1, processed=4, waiting=0, excluded=0, missing=[],
                   checked="2026-12-28T10:26:32.192190+00:00") for name in ("INBOX", "Schule")}})
    page = report(cfg, store, BERLIN)
    assert "Keine Lücken in 2 geprüften Ordnern." in _visible(page) and "<li>" not in _visible(page)
    folded = page.split("<details")[1]
    assert folded.startswith(' class="disclosure" id="ordnerpruefung"><summary>') and folded.count("<li>") == 2
    assert "Büro &amp; Hof · Schule · 28.12.2026, 11:26 Uhr · Verarbeitet 4" in folded
    assert "2026-12-28T" not in page  # no raw machine time
    assert "Keine Lücken in 1 geprüften Ordner." in report(_box(profiled, "INBOX"), store, BERLIN)


def test_gaps_and_incomplete_checks_stay_visible(profiled):
    store = profiled.web.store
    stamp = "2026-12-28T10:26:32+00:00"
    complete = dict(generation=7, processed=4, waiting=0, excluded=0, checked=stamp)
    store.save("folder-inventory", {"1": {"INBOX": dict(complete, missing=[]), "Schule": dict(complete, missing=[45]),
                                          "Archiv": {"checked": stamp}}})
    cfg = _box(profiled, "INBOX", "Schule", "Archiv")
    page = report(cfg, store, BERLIN)
    visible = _visible(page)
    assert "Keine Lücken" not in page and visible.count("<li>") == 2 and "INBOX" not in visible
    assert "UIDVALIDITY 7 · UID 45" in visible and "Archiv" in visible and "Prüfung unvollständig" in visible
    assert page.split("<details")[1].count("<li>") == 3
    problems = report(cfg, store, BERLIN, True)
    assert problems.count("<li>") == 1 and "UID 45" in problems and "<details" not in problems
