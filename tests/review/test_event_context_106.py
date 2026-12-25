"""10.6.4 (Planung 10.6, AP 45a): the stored mails of one calendar entry, V01-V05 of the test matrix.

Only the stored state is read: no writer, no provider and no model is involved. Synthetic data.
"""
from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from mailhelp import state_names
from mailhelp.domain.cases import Case, CaseMember, CaseState
from mailhelp.domain.verification import WriteVerification, fingerprint, operation_id
from mailhelp.external.contracts import CalendarOverlapEvent
from mailhelp.notifications import follow_ups
from mailhelp.persistence.storage import JsonStore
from mailhelp.review import cases
from mailhelp.review.calendar_day import interval
from mailhelp.review.calendar_period import item_of
from mailhelp.review.event_context import EventContexts, EventIdentity
from mailhelp.review.threads import Thread
from tests.scenarios.web_scenario import ACCOUNT, NOW, mail_id, proposal, save_mail

BERLIN = ZoneInfo("Europe/Berlin")
SCHOOL = "Sekretariat <buero@schule.test>"
START, END = datetime(2026, 12, 30, 8, tzinfo=UTC), datetime(2026, 12, 30, 9, tzinfo=UTC)
LATER = (datetime(2026, 12, 31, 10, tzinfo=UTC), datetime(2026, 12, 31, 11, tzinfo=UTC))


def entry(event_id="e1", profile=1, **fields):
    data = {"provider": "google", "account": "konto-a", "target": "primary", "event_id": event_id,
            "profiles": (profile,), "span": interval(START, END), **fields}
    return EventIdentity(**data)


def meeting(number, pid="sitzung", **fields):
    data = {"kind": "event", "title": "Schulsitzung", "start": START, "end": END, "target": "primary",
            "target_provider": "google", "created_at": NOW + timedelta(hours=number), **fields}
    return proposal(number, pid, **data)


def created(number, external_id="e1", **fields):
    return meeting(number, status="created", external_id=external_id, **fields)


def invitation(number, sequence=0, recurrence_id=None, uid="uid-1", **fields):
    return meeting(number, invitation={"uid": uid, "sequence": sequence, "recurrence_id": recurrence_id}, **fields)


@pytest.fixture
def store(tmp_path):
    return JsonStore(tmp_path)


def mail(store, number, *proposals, sender=SCHOOL, files=(), text="Text", account=ACCOUNT, received=None):
    """A stored mail; *files* are (name, preview, original)."""
    attachments = [{"filename": name, **({"preview": {"index": index}} if preview else {})}
                   for index, (name, preview, _original) in enumerate(files)]
    save_mail(store, number, sender, f"Betreff {number}", proposals, mail={
        "headers": {"from": sender, "subject": f"Betreff {number}"}, "text": text,
        "date_header_parsed": received or (NOW + timedelta(days=number)).isoformat(),
        "extracted_attachments": attachments, "metadata": {}})
    if account != ACCOUNT:
        state = store.load(f"mail-{mail_id(number)}")
        state["imap"]["account_id"] = account
        store.save(f"mail-{mail_id(number)}", state)
    from mailhelp.processing.attachments import AttachmentCache
    directory = AttachmentCache(store).directory(mail_id(number))
    kept = {}
    for index, (name, preview, original) in enumerate(files):
        directory.mkdir(parents=True, exist_ok=True)
        if preview:
            (directory / f"{index}.jpg").write_bytes(b"\xff\xd8\xff")
        if original:
            (directory / f"original-{index}.bin").write_bytes(b"%PDF-1")
            kept[str(index)] = {"filename": name, "content_type": "application/pdf", "size_bytes": 6, "sha256": "0"}
    if kept:
        import json
        (directory / "originals.json").write_text(json.dumps({"files": kept}), encoding="utf-8")
    return directory


def receipt(store, item, account="konto-a", operation="create"):
    expected = {"kind": "event"}
    key = operation_id(item.source_mail_id, item.id, item.version, operation)
    record = WriteVerification(
        id=key, mail_id=item.source_mail_id, proposal_id=item.id, proposal_version=item.version, idempotency_key="k",
        operation=operation, target={"profile": 1, "provider": "google", "account": account, "container": "primary"},
        receipt={"external_id": item.external_id, "written_at": NOW, "result": "created"}, expected=expected,
        expected_fingerprint=fingerprint(expected), state="verified", checked_at=NOW, deadline_at=NOW,
        created_at=NOW, updated_at=NOW)
    store.save(state_names.write_verification(key), record.model_dump(mode="json"))


def read(store, item=None, chosen="", threads=lambda mail_id: None):
    return EventContexts(store, threads).of(item or entry(), BERLIN, NOW, chosen)


def ids(sources):
    return [int(source.mail_id, 16) for source in sources]


def test_v01_equal_titles_and_equal_ids_in_two_accounts_stay_apart(store):
    mine, namesake, other = created(1), created(2, "e2"), created(3)
    mail(store, 1, mine, files=[("Tagesordnung.pdf", False, True)])
    mail(store, 2, namesake, files=[("Fremd.pdf", False, True)])
    mail(store, 3, other)
    receipt(store, mine)
    receipt(store, other, account="konto-b")
    mail(store, 4, created(4, target_profile=2))
    mail(store, 5, created(5, target="arbeit"))
    mail(store, 6, created(6, target_provider="outlook"))
    mail(store, 7, meeting(7))  # the same title and time, but never related to any entry
    mail(store, 8, proposal(8, "aufgabe", title="Schulsitzung", status="created", external_id="e1"))
    context = read(store)
    assert ids(context.sources) == [1] and context.candidates == ()
    assert [item.filename for item in context.sources[0].documents] == ["Tagesordnung.pdf"]
    assert context.sources[0].reason == "created" and context.sources[0].subject == "Betreff 1"
    assert context.changes == () and context.open_points == () and context.cases == ()
    assert ids(read(store, entry("unbekannt")).sources) == []


def test_v02_a_moved_occurrence_keeps_its_mails_and_its_neighbour_keeps_its_own(store):
    wednesday, next_week = START, START + timedelta(days=7)
    mail(store, 1, invitation(1, recurrence_id=None, status="rejected"))
    mail(store, 2, invitation(2, 1, recurrence_id=wednesday, start=LATER[0], end=LATER[1], status="rejected"))
    mail(store, 3, invitation(3, 1, recurrence_id=next_week, status="rejected"))
    moved = entry("serie_1", series="serie", uid="UID-1", original=wednesday, span=interval(*LATER))
    context = read(store, moved)
    assert [(int(item.mail_id, 16), item.reason) for item in context.sources] == [(2, "invitation"), (1, "series")]
    (change,) = context.changes
    assert change.state == "moved" and change.before.start == wednesday and change.after.start == LATER[0]
    neighbour = read(store, entry("serie_2", series="serie", uid="uid-1", original=next_week,
                                  span=interval(next_week, next_week + timedelta(hours=1))))
    assert ids(neighbour.sources) == [3, 1] and neighbour.changes == ()
    # A series entered by Mailhelp is known by the id of the series.
    mail(store, 4, created(4, "serie"))
    assert 4 in ids(read(store, moved).sources)


def test_v03_newer_and_older_invitations_never_replace_the_confirmed_state(store):
    original = invitation(1, 1, status="created", external_id="e1")
    change = invitation(2, 2, status="created", external_id="e1", target_event_id="e1", classification="change",
                        time_changes=["Beginn"], previous_interval={"start": LATER[0], "end": LATER[1]})
    mail(store, 1, original)
    mail(store, 2, change)
    receipt(store, change, operation="update")
    mail(store, 3, invitation(3, 4, status="rejected", start=LATER[0], end=LATER[1]))
    mail(store, 4, invitation(4, 0, status="already_exists", duplicate_match={
        "source": "action_ledger", "matched_title": "Schulsitzung", "external_id": "e1"}))
    mail(store, 5, invitation(5, 9, status="rejected"), sender="Fremd <x@anders.test>")
    mail(store, 6, meeting(6, status="needs_clarification", classification="change", open_questions=["Welcher?"],
                           calendar_candidates=[{"event_id": item, "title": "Schulsitzung", "start": START, "end": END}
                                                for item in ("e1", "e2")]))
    before = store.names("")
    context = read(store)
    assert ids(context.sources) == [4, 3, 2, 1]
    assert [(int(item.mail_id, 16), item.reason) for item in context.candidates] == [
        (6, "similar"), (5, "other_sender")]
    assert {(item.state, int(item.mail_id, 16)) for item in context.changes} == {
        ("confirmed", 2), ("newer_invitation", 3), ("older_invitation", 4)}
    assert context.changes[0].state == "confirmed" and context.changes[0].at == NOW
    # Choosing a candidate opens it for this view only.
    chosen = read(store, chosen=mail_id(6))
    assert ids(chosen.sources) == [6, 4, 3, 2, 1] and ids(chosen.candidates) == [5]
    assert ("open", 6) in {(item.state, int(item.mail_id, 16)) for item in chosen.changes}
    assert ids(read(store, chosen=mail_id(5)).sources)[0] == 5
    assert store.names("") == before and ids(read(store).candidates) == [6, 5]


def test_an_entry_found_similar_by_the_duplicate_check_is_a_candidate(store):
    mail(store, 1, meeting(1, status="already_exists", duplicate_match={
        "source": "google_calendar", "matched_title": "Schulsitzung", "external_id": "e1"}))
    state = store.load(f"mail-{mail_id(1)}")
    state["mail"].pop("date_header_parsed")
    store.save(f"mail-{mail_id(1)}", state)
    (candidate,) = read(store).candidates
    assert candidate.reason == "similar" and candidate.received == NOW - timedelta(days=1)


def test_invitations_of_different_senders_are_all_candidates(store):
    mail(store, 1, invitation(1, status="rejected"))
    mail(store, 2, invitation(2, status="rejected"), sender="Fremd <x@anders.test>")
    context = read(store, entry(uid="uid-1"))
    assert context.sources == () and ids(context.candidates) == [2, 1]
    # A source whose mail is gone proves no sender.
    mail(store, 3, invitation(3, status="created", external_id="e1"))
    store.delete(f"mail-{mail_id(3)}")
    assert ids(read(store, entry(uid="uid-1")).candidates) == [2, 1]


def test_v04_a_blocked_attachment_and_a_withdrawn_mail_disappear(store):
    item = created(1)
    directory = mail(store, 1, item, files=[("Plan.jpg", True, False), ("Protokoll.pdf", False, True),
                                            ("Ohne.xyz", False, False)])
    (source,) = read(store).sources
    assert [(part.index, part.filename, part.preview, part.original) for part in source.documents] == [
        (0, "Plan.jpg", True, False), (1, "Protokoll.pdf", False, True)]
    (directory / "original-1.bin").unlink()
    assert [part.filename for part in read(store).sources[0].documents] == ["Plan.jpg"]
    # After the retention period the text is gone and with it every document.
    mail(store, 1, item, files=[("Plan.jpg", True, False)], text=None)
    assert read(store).sources[0].documents == ()
    store.delete(f"mail-{mail_id(1)}")
    assert read(store) == read(store, entry("nichts"))


def test_v05_one_mail_over_case_and_invitation_with_one_open_task(store):
    due = proposal(1, "formular", title="Formular abgeben", due="2026-12-29", status="created", external_id="t1")
    done = proposal(1, "fertig", title="Erledigt", due="2026-12-28", status="created", external_id="t2")
    undated = proposal(2, "frage", title="Ohne Frist")
    mail(store, 1, created(1), due, done, files=[("Info.pdf", False, True)])
    mail(store, 2, undated, invitation(2, 1, status="rejected"))
    mail(store, 3, created(3, "anderer"), meeting(3, "offen"), files=[("Anderer.pdf", False, True)])
    mail(store, 4, account="1" * 24)
    case = Case(id="a" * 32, title="Schule", account=ACCOUNT, created_at=NOW, updated_at=NOW, members=[
        CaseMember(kind="mail", mail_id=mail_id(number), added_at=NOW) for number in (1, 3, 4)] + [
        CaseMember(kind="task", mail_id=mail_id(1), proposal_id="formular", added_at=NOW)] + [
        CaseMember(kind="event", mail_id=mail_id(3), proposal_id=pid, added_at=NOW) for pid in ("sitzung", "offen")])
    cases.save(store, CaseState(cases={case.id: case}))
    follow = follow_ups.load(store)
    follow.done[follow_ups.item_key("task", mail_id(1), "fertig")] = NOW
    follow_ups.save(store, follow)
    thread = Thread((mail_id(1), mail_id(2), mail_id(3), "sent-1"))
    context = read(store, entry(uid="uid-1"), threads=lambda ident: thread)
    assert ids(context.sources) == [2, 1] and len(context.sources[1].documents) == 1
    # The other event of the same case is context, without its documents.
    assert [(int(item.mail_id, 16), item.reason, item.documents) for item in context.related] == [(3, "case", ())]
    assert [item.title for item in context.open_points] == ["Formular abgeben", "Ohne Frist"]
    assert context.open_points[0].case_id == case.id and context.cases == ((case.id, "Schule"),)


def test_a_mail_merged_into_a_proposal_is_a_source_too(store):
    mail(store, 1, created(1, sources=[{"mail_id": mail_id(number), "proposal_id": "sitzung"} for number in (1, 2)]))
    mail(store, 2, received="kein Datum")
    mail(store, 3, received="2026-12-01T10:00:00")
    context = read(store)
    assert ids(context.sources) == [1, 2] and context.sources[1].received == NOW - timedelta(days=1)
    mail(store, 4, created(4, "e4"), received="2026-12-01T10:00:00")
    assert read(store, entry("e4")).sources[0].received == datetime(2026, 12, 1, 10, tzinfo=UTC)


def test_deviation_cancellation_and_running_writes_are_named(store):
    mail(store, 1, created(1, start=LATER[0], end=LATER[1]))
    mail(store, 2, meeting(2, status="verifying", external_id="e1", target_event_id="e1", classification="change",
                           time_changes=["Beginn"], created_at=None, start=LATER[0], end=LATER[1]))
    mail(store, 3, meeting(3, status="uncertain", target_event_id="e1", classification="change",
                           time_changes=["Beginn"]))
    context = read(store)
    assert [(item.state, int(item.mail_id, 16)) for item in context.changes] == [("checking", 3), ("deviation", 2)]
    mail(store, 4, created(4, target_event_id="e1", is_cancellation=True, classification="cancellation"))
    context = read(store)
    assert context.sources[0].reason == "cancellation"
    assert "deviation" not in [item.state for item in context.changes]


def test_a_change_without_receipt_and_invitations_without_time(store):
    change = {"status": "created", "target_event_id": "e1", "classification": "change", "time_changes": ["Beginn"],
              "previous_interval": {"start": LATER[0], "end": LATER[1]}}
    mail(store, 1, meeting(1, external_id="e1", invitation={"uid": "u", "sequence": 2}, **change))
    mail(store, 2, meeting(2, external_id="e1", created_at=None, **change))
    mail(store, 3, meeting(3, start=None, end=None, status="rejected", open_questions=["Wann?"],
                           invitation={"uid": "u", "sequence": 3}))
    context = read(store)
    assert [item.at for item in context.changes[:2]] == [NOW + timedelta(hours=1), None]
    assert context.changes[2].state == "newer_invitation" and context.changes[2].after is None


def test_damaged_files_prove_nothing(store):
    item = created(1)
    mail(store, 1, item)
    name = state_names.write_verification(operation_id(item.source_mail_id, item.id, 1, "create"))
    store.save(name, {"id": "kaputt"})
    store.save(state_names.proposal(mail_id(9), "x"), {"id": "x"})
    contexts = EventContexts(store)
    assert ids(contexts.of(entry(), BERLIN, NOW).sources) == [1]
    store.save(f"mail-{mail_id(1)}", {"id": "kaputt"})
    assert contexts.of(entry(), BERLIN, NOW).sources == ()


def test_an_all_day_occurrence_and_the_identity_in_the_read_model(store):
    fields = {"id": "s_1", "summary": "Fest", "start": {"date": "2026-12-31"}, "end": {"date": "2027-01-01"},
              "recurringEventId": "s", "originalStartTime": {"date": "2026-12-30"}, "iCalUID": "u"}
    item = item_of(CalendarOverlapEvent.model_validate(fields), "Europe/Berlin", key="s_1")
    assert (item.uid, item.series, item.original) == ("u", "s", date(2026, 12, 30)) and "u'" not in repr(item)
    hidden = item_of(CalendarOverlapEvent.model_validate({**fields, "visibility": "private"}), "Europe/Berlin", key="s_1")
    assert (hidden.uid, hidden.series, hidden.original, hidden.key) == ("", "", None, "")
    (change,) = read(store, entry("s_1", series="s", original=item.original, span=item.span)).changes
    assert change.state == "moved" and change.before.first == date(2026, 12, 30)
    single = item_of(CalendarOverlapEvent.model_validate({**fields, "recurringEventId": None}), "Europe/Berlin", key="x")
    assert single.original is None
