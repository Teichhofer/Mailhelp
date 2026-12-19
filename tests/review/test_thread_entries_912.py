"""9.12.1 (Planung 9.12, AP 44): participants of calendar entries and entries created from the same mail thread.

Google, Outlook and CalDAV name organizer and attendees as plain addresses. An entry Mailhelp created from a mail
counts for the thread when that mail and the analysed one share a Message-ID in their headers. Synthetic data.
"""
from __future__ import annotations

from types import SimpleNamespace

from mailhelp.app.composition import _thread_events
from mailhelp.domain.proposal import ActionLedger, ActionLedgerEntry, ProposalKind
from mailhelp.external.icalendar_data import event_summary, parse_calendar
from mailhelp.external.microsoft_calendar import OutlookCalendar
from mailhelp.persistence.ledger import ActionLedgerService
from mailhelp.persistence.proposals import ProposalRepository
from mailhelp.persistence.storage import JsonStore
from mailhelp.review.threads import created_in_thread, header_ids
from tests.scenarios.web_scenario import mail_id, save_mail

FIRST = {"headers": {"message_id": "<Start@Schule.example>", "in_reply_to": "", "references": ""}}
REPLY = {"headers": {"message_id": "<antwort@eltern.example>", "in_reply_to": "<start@schule.example>",
                     "references": "<start@schule.example>"}}
SIBLING = {"headers": {"message_id": "<zweite@eltern.example>", "references": "<start@schule.example>"}}
OTHER = {"headers": {"message_id": "<anderes@schule.example>"}}


def test_outlook_and_caldav_name_organizer_and_attendees():
    outlook = OutlookCalendar.__new__(OutlookCalendar)
    outlook.label = "Outlook"
    item = outlook._overlap({
        "id": "o1", "subject": "Teamrunde", "start": {"dateTime": "2026-10-21T08:00:00.0000000"},
        "end": {"dateTime": "2026-10-21T09:00:00.0000000"},
        "attendees": [{"emailAddress": {"address": "Lea.Berg@example.org", "name": "Lea"}},
                      {"emailAddress": {"name": "ohne Adresse"}}, {"type": "resource"}, "kaputt"],
        "organizer": {"emailAddress": {"address": "chef@example.org"}}})
    assert item.attendees == ["lea.berg@example.org", "chef@example.org"]
    plain = outlook._overlap({"id": "o2", "subject": "x", "start": {"dateTime": "2026-10-21T08:00:00"},
                              "end": {"dateTime": "2026-10-21T09:00:00"}})
    assert plain.attendees == []
    ics = ("BEGIN:VCALENDAR\r\nVERSION:2.0\r\nBEGIN:VEVENT\r\nUID:x\r\nDTSTART:20261021T080000Z\r\n"
           "DTEND:20261021T090000Z\r\nSUMMARY:Sprechstunde\r\nORGANIZER;CN=Chef:mailto:chef@example.org\r\n"
           "ATTENDEE;CN=Lea:MAILTO:lea@example.org\r\nATTENDEE:urn:uuid:raum-3\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n")
    assert event_summary(parse_calendar(ics.encode()), "Europe/Berlin")["attendees"] == [
        "chef@example.org", "lea@example.org"]


def test_header_ids_and_entries_created_in_the_same_thread():
    assert header_ids(FIRST) == {"<start@schule.example>"}
    assert header_ids(None) == frozenset() and header_ids({"headers": "kaputt"}) == frozenset()
    mails = {"a": FIRST, "b": SIBLING, "c": OTHER}
    entries = [("a", "event-a"), ("b", "event-b"), ("c", "event-c"), ("a", None), ("gone", "event-gone")]
    assert created_in_thread(REPLY, entries, mails.get) == {"event-a", "event-b"}
    # A mail without any Message-ID links nothing.
    assert created_in_thread({"headers": {}}, entries, mails.get) == frozenset()


def test_the_application_looks_up_only_the_entries_of_the_day(tmp_path):
    with JsonStore(tmp_path) as store:
        save_mail(store, 1, "Schule <info@schule.example>", "Sommerfest", text="Einladung")
        state = store.load(f"mail-{mail_id(1)}")
        state["mail"]["headers"]["message_id"] = "<start@schule.example>"
        store.save(f"mail-{mail_id(1)}", state)
        entry = {"action_key": "a" * 64, "action_key_version": 2, "proposal_version": 1,
                 "kind": ProposalKind.EVENT, "title": "Schulfest", "target": "primary"}
        store.save("action-ledger", ActionLedger(entries=[
            ActionLedgerEntry(mail_id=mail_id(1), proposal_id="fest", external_id="fest", **entry),
            ActionLedgerEntry(mail_id=mail_id(1), proposal_id="tag", external_id="anderer-tag", **entry),
            ActionLedgerEntry(mail_id=mail_id(9), proposal_id="weg", external_id="unbekannt", **entry),
        ]).model_dump(mode="json"))
        assert [item.external_id for item in ActionLedgerService(store).entries()] == [
            "fest", "anderer-tag", "unbekannt"]
        found = _thread_events(store, SimpleNamespace(repository=ProposalRepository(store)))
        assert found(REPLY, frozenset({"fest", "unbekannt"})) == {"fest"}
        assert found(OTHER, frozenset({"fest"})) == frozenset()
