"""9.11.1 (Planung 9.11, AP 28): a revised invitation changes the event it revises, and only after confirmation.

Calendar UID, series instance (RECURRENCE-ID) and revision (SEQUENCE) decide: a revision of an event Mailhelp
created becomes a change of exactly that entry, an instance of a series targets only that instance, an older
revision changes nothing, and several possible entries are offered for selection. The proposal shows the
entry's current and new times side by side in the entry's time zone. Synthetic data and a simulated
calendar only.
"""
from __future__ import annotations

from datetime import UTC, date, datetime
from zoneinfo import ZoneInfo

import pytest

from mailhelp import state_names
from mailhelp.config import TargetSettings, Topic
from mailhelp.domain.extraction import EventExtraction
from mailhelp.domain.proposal import InvitationIdentity, PreviousInterval, Proposal, ProposalStatus
from mailhelp.i18n import Locale, use_locale
from mailhelp.mailbox.imap import FetchedMail
from mailhelp.persistence.storage import JsonStore
from mailhelp.domain.mail import Summary
from mailhelp.domain.relevance import Relevance
from mailhelp.processing.analysis import ActionRoute, Analyzer
from mailhelp.processing.orchestrator import Orchestrator, ProcessingOutcome
from mailhelp.proposals.calendar_target import AMBIGUOUS, NOT_FOUND, CalendarTargetFinder, _same_moment
from mailhelp.proposals.invitation_match import InvitationMatcher, same_instance
from mailhelp.proposals.precheck import DuplicatePreCheckService
from mailhelp.review.calendar_display import compared
from mailhelp.telegram.writes import ConfirmedWriteExecutor
from mailhelp.text.calendar_parser import parse_icalendar
from tests.fakes.calendar_fakes import FakeGoogleCalendar, google_writer, timed
from tests.fakes.log_fakes import RecordingLogger

BERLIN = ZoneInfo("Europe/Berlin")
UID = "elternabend-4b@schule.test"


class Persistence:
    def __init__(self, store):
        self.store = store

    def persist(self, proposal):
        self.store.save(state_names.proposal(proposal.source_mail_id, proposal.id), proposal.model_dump(mode="json"))


class Telegram:
    def send(self, chat_id, text, *args, **kwargs):
        pass


class InvitationAnalyzer(Analyzer):
    """Relevant mail with one event that only the invitation attachment describes."""

    def __init__(self):
        pass

    def relevance(self, mail, topics):
        return "call-rel", Relevance(decision="relevant", topic_ids=[topics[0].id], reason="Schule")

    def summary(self, mail):
        return "call-sum", Summary(sentences=["Elternabend"], deadlines=[])

    def action_route(self, mail):
        return "call-route", ActionRoute(action_state="event", task_count=0, event_count=1, reason="ICS")

    def extract_events(self, mail, *, expected_count):
        return "call-event", EventExtraction(events=[])


class Notifier:
    def send(self, chat_id, text):
        pass

    def send_proposal(self, proposal):
        pass

    def awaiting_decision(self):
        return False


def proposal(mail="a" * 24, pid="p1", *, sequence=0, uid=UID, instance=None, status="pending_confirmation",
             external_id=None, profile=1, **changes):
    values = dict(schema_version=3, id=pid, version=1, kind="event", responsibility="user", certainty="certain",
                  classification="new", title="Elternabend 4b", evidence="Aus Kalenderanhang übernommen",
                  target="calendar-1", source_mail_id=mail, status=status, external_id=external_id,
                  target_profile=profile, start=datetime(2027, 1, 14, 19, tzinfo=BERLIN),
                  end=datetime(2027, 1, 14, 20, tzinfo=BERLIN),
                  invitation=None if uid is None else {"uid": uid, "sequence": sequence, "recurrence_id": instance})
    if status in {"created", "verifying"}:
        values["confirmed_web_actor"] = None
    values.update(changes)
    return Proposal.model_validate(values)


def stored(store, *items):
    for item in items:
        store.save(state_names.proposal(item.source_mail_id, item.id), item.model_dump(mode="json"))


@pytest.fixture
def store(tmp_path):
    with JsonStore(tmp_path / "data") as opened:
        yield opened


# --- reading the invitation ---------------------------------------------------------------------------------

SERIES_INSTANCE = (
    "BEGIN:VCALENDAR\r\nMETHOD:REQUEST\r\nBEGIN:VEVENT\r\nUID:" + UID + "\r\nSEQUENCE:2\r\n"
    "RECURRENCE-ID;TZID=Europe/Berlin:20270114T190000\r\nDTSTART;TZID=Europe/Berlin:20270115T190000\r\n"
    "DTEND;TZID=Europe/Berlin:20270115T200000\r\nSUMMARY:Elternabend 4b\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n")


def test_the_parser_reads_the_series_instance_of_an_invitation():
    (event,) = parse_icalendar(SERIES_INSTANCE)
    assert event.uid == UID and event.sequence == 2
    assert event.recurrence_id == datetime(2027, 1, 14, 19, tzinfo=BERLIN)
    (whole,) = parse_icalendar(SERIES_INSTANCE.replace("RECURRENCE-ID;TZID=Europe/Berlin:20270114T190000\r\n",
                                                       "RECURRENCE-ID;VALUE=DATE:20270114\r\n"))
    assert whole.recurrence_id == date(2027, 1, 14)
    (plain,) = parse_icalendar(SERIES_INSTANCE.replace("RECURRENCE-ID;TZID=Europe/Berlin:20270114T190000\r\n", ""))
    assert plain.recurrence_id is None


def test_an_invitation_without_series_instance_keeps_its_analysis_input():
    from email.message import EmailMessage

    from mailhelp.mailbox.mime import MimeLimits, prepare

    def prepared(ics):
        message = EmailMessage()
        message["From"], message["Subject"], message["Message-ID"] = "a@schule.test", "Einladung", "<1@schule.test>"
        message.set_content("Einladung")
        message.add_attachment(ics.encode(), maintype="text", subtype="calendar", filename="invite.ics")
        return prepare(message.as_bytes(), MimeLimits(max_mail_bytes=500_000, max_llm_payload_bytes=500_000),
                       user_timezone="Europe/Berlin")

    plain = prepared(SERIES_INSTANCE.replace("RECURRENCE-ID;TZID=Europe/Berlin:20270114T190000\r\n", ""))
    assert "recurrence_id" not in plain["calendar_events"][0]
    assert prepared(SERIES_INSTANCE)["calendar_events"][0]["recurrence_id"] == "2027-01-14T19:00:00+01:00"


def test_the_builder_keeps_the_invitation_identity():
    from mailhelp.domain.extraction import ParsedCalendarEvent
    from tests.fakes.proposal_builder_fakes import builder

    (event,) = parse_icalendar(SERIES_INSTANCE)
    (built,) = builder().build([], [], calendar_events=[event])
    assert built.invitation == InvitationIdentity(uid=UID, sequence=2,
                                                  recurrence_id=datetime(2027, 1, 14, 19, tzinfo=BERLIN))
    anonymous = ParsedCalendarEvent(summary="Ohne UID", start=date(2027, 1, 14), end=date(2027, 1, 15), all_day=True)
    (unnamed,) = builder().build([], [], calendar_events=[anonymous])
    assert unnamed.invitation is None and "invitation" not in unnamed.model_dump(mode="json")


# --- assigning a revision ------------------------------------------------------------------------------------

def test_a_revision_of_an_event_mailhelp_created_changes_exactly_that_entry(store):
    stored(store, proposal(status="created", external_id="ev-1"))
    result = InvitationMatcher(store).assign(proposal("b" * 24, sequence=1))
    assert result.classification == "change" and result.target_event_id == "ev-1"
    assert result.status == ProposalStatus.PENDING_CONFIRMATION and result.open_questions == []


def test_acceptance_an_older_invitation_does_not_override_a_newer_change(store):
    newer = proposal(status="created", external_id="ev-1", sequence=3,
                     start=datetime(2027, 1, 15, 19, tzinfo=BERLIN), end=datetime(2027, 1, 15, 20, tzinfo=BERLIN))
    stored(store, newer)
    result = InvitationMatcher(store).assign(proposal("b" * 24, sequence=1))
    assert result.status == ProposalStatus.ALREADY_EXISTS and result.open_questions == []
    assert result.duplicate_match.external_id == "ev-1" and "Fassung 3, diese: 1" in result.duplicate_match.details
    assert result.duplicate_match.matched_time == newer.start and result.target_event_id is None


def test_several_entries_of_earlier_revisions_are_offered_for_selection(store):
    stored(store, proposal(status="created", external_id="ev-1"),
           proposal("c" * 24, status="verifying", external_id="ev-2"))
    result = InvitationMatcher(store).assign(proposal("b" * 24, sequence=1))
    assert [item.event_id for item in result.calendar_candidates] == ["ev-1", "ev-2"]
    assert result.status == ProposalStatus.NEEDS_CLARIFICATION and result.open_questions[0] == AMBIGUOUS
    assert result.target_event_id is None and not result.is_creatable


def test_an_instance_of_a_foreign_series_becomes_a_change_of_that_day(store):
    instance = datetime(2027, 1, 14, 19, tzinfo=BERLIN)
    result = InvitationMatcher(store).assign(proposal(sequence=2, instance=instance))
    assert result.classification == "change" and result.original_date == date(2027, 1, 14)
    assert result.status == ProposalStatus.NEEDS_CLARIFICATION and result.target_event_id is None
    whole_day = InvitationMatcher(store).assign(proposal(sequence=2, instance=date(2027, 1, 14)))
    assert whole_day.original_date == date(2027, 1, 14)


def test_unrelated_proposals_and_plain_events_stay_as_they_are(store):
    stored(store,
           proposal(status="created", external_id="same-mail", sequence=5),  # the mail's own proposal
           proposal("c" * 24, uid="anderer@x.test", status="created", external_id="ev-x"),
           proposal("d" * 24, status="merged", canonical_ref={"mail_id": "e" * 24, "proposal_id": "p1"},
                    sequence=9),
           proposal("f" * 24, status="created", external_id="ev-other-profile", profile=2, target="calendar-2"),
           proposal("1" * 24, status="created", external_id="ev-other-instance",
                    instance=datetime(2027, 1, 21, 19, tzinfo=BERLIN)),
           proposal("2" * 24, uid=None, status="created", external_id="ev-no-invitation"))
    (store.directory / "proposal-333333333333333333333333-p1.json").write_text("{", encoding="utf-8")
    matcher = InvitationMatcher(store)
    fresh = proposal(sequence=1)
    assert matcher.assign(fresh) == fresh
    assert matcher.assign(proposal(uid=None)) == proposal(uid=None)
    cancellation = proposal("b" * 24, classification="cancellation", status="needs_clarification",
                            open_questions=["Welcher bestehende Eintrag soll storniert werden?"])
    assert matcher.assign(cancellation) == cancellation
    # The stored proposals are read once and only again after they changed.
    reads = []
    original = store.peek_model
    store.peek_model = lambda name, model: reads.append(name) or original(name, model)
    matcher.known()
    assert reads == []


def test_same_instance_compares_days_and_instants():
    instant = datetime(2027, 1, 14, 19, tzinfo=BERLIN)
    assert same_instance(None, None) and not same_instance(None, instant) and not same_instance(instant, None)
    assert same_instance(instant, instant.astimezone(UTC)) and not same_instance(instant, date(2027, 1, 14))
    assert _same_moment(date(2027, 1, 14), date(2027, 1, 14)) and not _same_moment(None, date(2027, 1, 14))
    assert not _same_moment(date(2027, 1, 14), instant)


# --- finding the series instance in the calendar -------------------------------------------------------------

def series():
    """Three instances of a weekly series as Google lists them with ``singleEvents``; the series is not listed."""
    return [timed(f"serie_202701{day:02d}T180000Z", "Elternabend 4b", f"2027-01-{day:02d}T19:00:00+01:00",
                  f"2027-01-{day:02d}T20:00:00+01:00", recurringEventId="serie",
                  originalStartTime={"dateTime": f"2027-01-{day:02d}T19:00:00+01:00", "timeZone": "Europe/Berlin"})
            for day in (7, 14, 21)]


def moved_instance():
    return proposal(sequence=2, instance=datetime(2027, 1, 14, 19, tzinfo=BERLIN),
                    start=datetime(2027, 1, 15, 19, tzinfo=BERLIN), end=datetime(2027, 1, 15, 20, tzinfo=BERLIN))


def test_acceptance_a_moved_series_instance_changes_only_that_instance_after_confirmation(store, tmp_path):
    calendar = FakeGoogleCalendar(*series(), timed("andere", "Elternabend 4b Nachtreffen",
                                                   "2027-01-14T21:00:00+01:00", "2027-01-14T22:00:00+01:00"))
    before = {key: dict(value) for key, value in calendar.events.items()}
    assigned = InvitationMatcher(store).assign(moved_instance())
    checked = DuplicatePreCheckService(writer=google_writer(calendar)).check_proposal(assigned)
    assert checked.target_event_id == "serie_20270114T180000Z" and checked.status == ProposalStatus.PENDING_CONFIRMATION
    assert checked.previous_interval == PreviousInterval(start=datetime(2027, 1, 14, 19, tzinfo=BERLIN),
                                                         end=datetime(2027, 1, 14, 20, tzinfo=BERLIN),
                                                         timezone="Europe/Berlin")
    assert calendar.patches == []  # finding the entry and proposing the change write nothing
    confirmed = Proposal.model_validate({**checked.model_dump(mode="json"), "version": 2, "status": "confirmed",
                                         "confirmed_web_actor": None})
    persistence = Persistence(store)
    persistence.persist(confirmed)
    executor = ConfirmedWriteExecutor(store, {"google_calendar": google_writer(calendar)}, persistence, Telegram(),
                                      2, False, None, "Europe/Berlin")
    result = executor.execute(confirmed)
    assert result.status == ProposalStatus.CREATED and result.external_id == "serie_20270114T180000Z"
    ((event_id, body),) = calendar.patches
    assert event_id == "serie_20270114T180000Z" and body["start"] == {"dateTime": "2027-01-15T19:00:00+01:00"}
    assert {key: value for key, value in calendar.events.items() if key != event_id} == {
        key: value for key, value in before.items() if key != event_id}


def test_an_instance_that_is_not_in_the_calendar_is_asked_for(store):
    calendar = FakeGoogleCalendar(*series()[::2])
    checked = DuplicatePreCheckService(writer=google_writer(calendar)).check_proposal(
        InvitationMatcher(store).assign(moved_instance()))
    assert checked.target_event_id is None and checked.open_questions[0] == NOT_FOUND


def test_offered_entries_stay_offered_until_the_user_picks_one(store):
    stored(store, proposal(status="created", external_id="ev-1"),
           proposal("c" * 24, status="created", external_id="ev-2"))
    offered = InvitationMatcher(store).assign(proposal("b" * 24, sequence=1))
    calendar = FakeGoogleCalendar(timed("ev-1", "Elternabend 4b", "2027-01-13T19:00:00+01:00",
                                        "2027-01-13T20:00:00+01:00"))
    finder = CalendarTargetFinder(google_writer(calendar), RecordingLogger())
    assert finder.check(offered) == offered and calendar.requests == []
    chosen = finder.choose(offered, "ev-1")
    assert chosen.target_event_id == "ev-1" and chosen.previous_interval.timezone == "Europe/Berlin"


def test_the_previous_interval_uses_the_calendar_zone_without_an_own_one(store):
    calendar = FakeGoogleCalendar(timed("ev-1", "Elternabend 4b", "2027-01-14T19:00:00+01:00",
                                        "2027-01-14T20:00:00+01:00"))
    targeted = proposal(classification="change", target_event_id="ev-1",
                        start=datetime(2027, 1, 15, 19, tzinfo=BERLIN), end=datetime(2027, 1, 15, 20, tzinfo=BERLIN))
    checked = CalendarTargetFinder(google_writer(calendar), RecordingLogger()).check(targeted)
    assert checked.previous_interval.timezone == "Europe/Berlin"
    allday = FakeGoogleCalendar({"id": "ev-1", "summary": "Elternabend 4b", "start": {"date": "2027-01-14"},
                                 "end": {"date": "2027-01-15"}})
    whole = CalendarTargetFinder(google_writer(allday), RecordingLogger()).check(
        targeted.model_copy(update={"start": date(2027, 1, 16), "end": date(2027, 1, 17), "all_day": True}))
    assert whole.previous_interval.start == date(2027, 1, 14)
    broken = FakeGoogleCalendar({"id": "ev-1", "summary": "Elternabend 4b", "start": {}, "end": {}})
    odd = CalendarTargetFinder(google_writer(broken), RecordingLogger()).check(targeted)
    assert odd.previous_interval is None


# --- showing the change --------------------------------------------------------------------------------------

def test_current_and_new_times_are_compared_in_the_entry_zone():
    previous = PreviousInterval(start=datetime(2027, 1, 14, 18, tzinfo=UTC), end=datetime(2027, 1, 14, 19, tzinfo=UTC),
                                timezone="Europe/Berlin")
    zone, rows = compared(previous, datetime(2027, 1, 15, 18, tzinfo=UTC), datetime(2027, 1, 15, 19, tzinfo=UTC),
                          "UTC")
    assert zone == "Europe/Berlin"
    assert rows == (("Beginn", "14.01.2027, 19:00 Uhr", "15.01.2027, 19:00 Uhr"),
                    ("Ende", "14.01.2027, 20:00 Uhr", "15.01.2027, 20:00 Uhr"))
    unknown = previous.model_copy(update={"timezone": "Mond/Krater"})
    assert compared(unknown, None, None, "Europe/Berlin")[1][0] == ("Tag", "14.01.2027, 19:00 Uhr", "—")
    assert compared(previous.model_copy(update={"timezone": ""}), None, None, None)[0] == "UTC"
    days = PreviousInterval(start=date(2027, 1, 14), end=date(2027, 1, 15))
    assert compared(days, date(2027, 1, 16), date(2027, 1, 17), "Europe/Berlin") == (
        "Europe/Berlin", (("Tag", "14.01.2027", "16.01.2027"),))
    with use_locale(Locale.EN):
        assert compared(days, None, None, "UTC")[1][0][0] == "Day"


def test_the_card_shows_the_comparison_but_not_for_a_cancellation(tmp_path):
    from mailhelp.review.views import ReviewViews
    from mailhelp.web.review_pages import proposal_card

    def view(views_store, item):
        stored(views_store, item)
        return ReviewViews(views_store, configured_timezone="Europe/Berlin").proposal(item.source_mail_id, item.id)

    with JsonStore(tmp_path / "views") as views_store:
        change = proposal(classification="change", target_event_id="ev-1", time_changes=["Beginn a → b"],
                          start=datetime(2027, 1, 15, 19, tzinfo=BERLIN), end=datetime(2027, 1, 15, 20, tzinfo=BERLIN),
                          previous_interval={"start": "2027-01-14T19:00:00+01:00", "end": "2027-01-14T20:00:00+01:00",
                                             "timezone": "Europe/Berlin"})
        card = proposal_card(view(views_store, change))
        assert '<caption>Bisheriger und neuer Termin (Europe/Berlin)</caption>' in card
        assert '<td>14.01.2027, 19:00 Uhr</td><td><strong>15.01.2027, 19:00 Uhr</strong></td>' in card
        cancelled = change.model_copy(update={"classification": "cancellation", "is_cancellation": True})
        assert "change-compare" not in proposal_card(view(views_store, cancelled))
        assert "change-compare" not in proposal_card(view(views_store, proposal("b" * 24)))


# --- in the mail pipeline ------------------------------------------------------------------------------------

def invitation_mail(uid, sequence, day, number):
    ics = (f"BEGIN:VCALENDAR\r\nBEGIN:VEVENT\r\nUID:{uid}\r\nSEQUENCE:{sequence}\r\n"
           f"DTSTART:202701{day:02d}T180000Z\r\nDTEND:202701{day:02d}T190000Z\r\nSUMMARY:Elternabend 4b\r\n"
           "END:VEVENT\r\nEND:VCALENDAR").encode()
    raw = (b"From: schule@example.test\r\nTo: me@example.test\r\nSubject: Elternabend\r\n"
           + f"Message-ID: <{number}@schule.test>\r\n".encode()
           + b'Content-Type: multipart/mixed; boundary="sep"\r\n\r\n--sep\r\nContent-Type: text/plain\r\n\r\n'
           b"Termin anbei.\r\n\r\n--sep\r\nContent-Type: text/calendar; name=\"invite.ics\"\r\n\r\n"
           + ics + b"\r\n--sep--\r\n")
    return FetchedMail("INBOX", 1, number, raw)


def test_the_pipeline_settles_an_older_revision_before_the_pre_check(tmp_path):
    store = JsonStore(tmp_path)
    orchestrator = Orchestrator(
        analyzer=InvitationAnalyzer(), store=store, notifier=Notifier(), chat_id=1,
        topics=[Topic(id="t1", name="Schule", enabled=True, description="Schule")], max_mail_bytes=50000,
        targets=TargetSettings(todoist_project="inbox", google_calendar="primary"), user_timezone="UTC")
    checked = []
    original = orchestrator.precheck.check_proposal
    orchestrator.precheck.check_proposal = lambda item, **kwargs: checked.append(item.id) or original(item, **kwargs)
    newer = orchestrator.process(invitation_mail(UID, 2, 15, 30))
    assert newer.outcome == ProcessingOutcome.COMPLETED
    (first,) = [item for item in newer.state["proposals"] if item["kind"] == "event"]
    assert first["status"] == "pending_confirmation" and first["invitation"]["sequence"] == 2
    older = orchestrator.process(invitation_mail(UID, 1, 14, 31))
    (late,) = [item for item in older.state["proposals"] if item["kind"] == "event"]
    assert late["status"] == "already_exists" and "Fassung 2, diese: 1" in late["duplicate_match"]["details"]
    assert checked == [first["id"]]  # the settled older revision never reached the pre-check
