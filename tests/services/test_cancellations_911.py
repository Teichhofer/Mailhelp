"""9.11.2 (Planung 9.11, AP 29): only an explicit, verified cancellation becomes a proposal to cancel an event.

A quoted old cancellation and a personal "I cannot attend" cancel nothing; a cancellation that only asks or
supposes stays uncertain. A cancelled invitation binds to the entry Mailhelp created only when it comes from
the invitation's sender; a cancelled series instance affects only that instance; an entry that is already
gone is settled and never cancelled twice. The card says exactly what happens before it is confirmed.
Synthetic data and a simulated calendar only.
"""
from __future__ import annotations

from datetime import date, datetime
from zoneinfo import ZoneInfo

import pytest

from mailhelp import state_names
from mailhelp.config import TargetSettings, Topic
from mailhelp.domain.extraction import EventExtraction, ExtractedEvent
from mailhelp.domain.mail import DisplayHeaders, MailState, Summary
from mailhelp.domain.proposal import Proposal, ProposalStatus
from mailhelp.domain.relevance import Relevance
from mailhelp.domain.temporal import TimeRequirement
from mailhelp.i18n import Locale, use_locale
from mailhelp.mailbox.imap import FetchedMail
from mailhelp.persistence.storage import JsonStore
from mailhelp.processing.analysis import ActionRoute, Analyzer
from mailhelp.processing.orchestrator import Orchestrator, ProcessingOutcome
from mailhelp.proposals.calendar_target import ALREADY_CANCELLED, AMBIGUOUS, GONE, CalendarTargetFinder
from mailhelp.proposals.cancellation_screen import UNCLEAR, assess, screen
from mailhelp.proposals.invitation_match import SETTLED, InvitationMatcher, same_sender
from mailhelp.proposals.precheck import DuplicatePreCheckService
from mailhelp.review.calendar_display import affected
from mailhelp.telegram.writes import ConfirmedWriteExecutor
from tests.fakes.calendar_fakes import FakeGoogleCalendar, google_writer, timed
from tests.fakes.log_fakes import RecordingLogger

BERLIN = ZoneInfo("Europe/Berlin")
UID = "elternabend-4b@schule.test"
SCHOOL = "Grundschule <sekretariat@schule.test>"
CANCEL_QUESTION = "Welcher bestehende Eintrag soll storniert werden?"


def proposal(mail="b" * 24, pid="p1", *, evidence="Der Elternabend am 14.01. fällt aus.", uid=None, sequence=1,
             instance=None, classification="cancellation", status=None, external_id=None, **changes):
    values = dict(schema_version=3, id=pid, version=1, kind="event", responsibility="user", certainty="certain",
                  classification=classification, title="Elternabend 4b", evidence=evidence, target="calendar-1",
                  source_mail_id=mail, external_id=external_id,
                  start=datetime(2027, 1, 14, 19, tzinfo=BERLIN), end=datetime(2027, 1, 14, 20, tzinfo=BERLIN),
                  invitation=None if uid is None else {"uid": uid, "sequence": sequence, "recurrence_id": instance})
    if status is None:
        status = "needs_clarification" if classification == "cancellation" else "pending_confirmation"
        values["open_questions"] = [CANCEL_QUESTION] if classification == "cancellation" else []
    values["status"] = status
    if status in {"created", "verifying", "removed"}:
        values["confirmed_web_actor"] = None
    values.update(changes)
    return Proposal.model_validate(values)


def invitation(mail="a" * 24, *, status="created", external_id="ev-1", sequence=0, **changes):
    return proposal(mail, uid=UID, sequence=sequence, classification="new", status=status, external_id=external_id,
                    evidence="Aus Kalenderanhang übernommen", **changes)


@pytest.fixture
def store(tmp_path):
    with JsonStore(tmp_path / "data") as opened:
        yield opened


def keep(store, *items, sender=SCHOOL):
    for item in items:
        store.save(state_names.proposal(item.source_mail_id, item.id), item.model_dump(mode="json"))
        state = MailState(id=item.source_mail_id, config_fingerprint="f" * 64,
                          imap={"account_id": "0" * 24, "folder": "INBOX", "uidvalidity": 1, "uid": 1},
                          display_headers=DisplayHeaders(sender=sender, subject="Elternabend"))
        store.save(state_names.mail(item.source_mail_id), state.model_dump(mode="json"))


# --- what a mail passage says --------------------------------------------------------------------------------

def test_acceptance_a_quoted_old_cancellation_and_a_personal_absence_cancel_nothing():
    quoted = proposal(evidence="Der Elternabend am 14.01. fällt aus.")
    text = "Danke für die Info, wir kommen trotzdem zum Sommerfest.\n> Der Elternabend am 14.01. fällt aus."
    personal = proposal("c" * 24, "p2", evidence="Ich kann am 14.01. leider nicht teilnehmen.")
    kept = proposal("d" * 24, "p3", classification="new", evidence="Ich kann am 14.01. leider nicht teilnehmen.")
    explicit = proposal("e" * 24, "p4", evidence="Das Sommerfest am 20.06. entfällt.")
    result = screen([quoted, personal, kept, explicit], text + "\nDas Sommerfest am 20.06. entfällt.")
    assert result.kept == [kept, explicit] and result.dropped == [("p1", "quoted"), ("p2", "personal")]


@pytest.mark.parametrize("evidence,text,verdict", [
    ("Der Elternabend am 14.01. fällt aus.", "Liebe Eltern,\nder Elternabend am 14.01. fällt aus.", "explicit"),
    ("Der Termin wurde abgesagt.", None, "explicit"),
    ("The meeting is cancelled.", "The meeting is cancelled.", "explicit"),
    ("Der Elternabend findet nicht statt.", "Neu.\nAm 01.12.2026 schrieb Schule:\nDer Elternabend findet nicht statt.",
     "quoted"),
    ("Wir können nicht kommen.", "Wir können nicht kommen.", "personal"),
    ("Ich nehme am Elternabend nicht teil.", None, "personal"),
    ("Hiermit sage ich meine Teilnahme ab.", None, "personal"),
    ("I can't attend on Thursday.", None, "personal"),
    ("Ich kann nicht kommen, der Elternabend fällt ohnehin aus.", None, "explicit"),
    ("Fällt der Elternabend aus?", None, "unclear"),
    ("Der Elternabend wird eventuell abgesagt.", None, "unclear"),
    ("Bitte den Elternabend aus dem Kalender nehmen.", None, "unclear"),
])
def test_how_a_cancellation_passage_reads(evidence, text, verdict):
    assert assess(proposal(evidence=evidence), text) == verdict


def test_an_unclear_cancellation_stays_uncertain_and_cannot_be_confirmed():
    (kept,) = screen([proposal(evidence="Fällt der Elternabend aus?")], "Fällt der Elternabend aus?").kept
    assert kept.certainty == "uncertain" and kept.open_questions[0] == UNCLEAR and not kept.is_creatable
    from_invitation = proposal(uid=UID)
    plain_event = proposal(classification="new")
    assert screen([from_invitation, plain_event], None).kept == [from_invitation, plain_event]


def test_the_pipeline_leaves_out_a_personal_absence_and_logs_why(tmp_path):
    class Analyzer911(Analyzer):
        def __init__(self):
            pass

        def relevance(self, mail, topics):
            return "r", Relevance(decision="relevant", topic_ids=[topics[0].id], reason="Schule")

        def summary(self, mail):
            return "s", Summary(sentences=["Absage"], deadlines=[])

        def action_route(self, mail):
            return "a", ActionRoute(action_state="event", task_count=0, event_count=1, reason="Absage")

        def extract_events(self, mail, *, expected_count):
            return "e", EventExtraction(events=[ExtractedEvent(
                title="Elternabend 4b", evidence="Ich kann am 14.01. leider nicht teilnehmen.", date_text="14.01.2027",
                time_requirement=TimeRequirement.ALL_DAY, responsibility="user", certainty="certain",
                classification="cancellation")])

    class Notifier:
        def send(self, chat_id, text):
            pass

        def send_proposal(self, proposal):
            pass

        def awaiting_decision(self):
            return False

    logger = RecordingLogger()
    orchestrator = Orchestrator(analyzer=Analyzer911(), store=JsonStore(tmp_path), notifier=Notifier(), chat_id=1,
                                topics=[Topic(id="t1", name="Schule", enabled=True, description="Schule")],
                                max_mail_bytes=50000, logger=logger, user_timezone="Europe/Berlin",
                                targets=TargetSettings(todoist_project="inbox", google_calendar="primary"))
    raw = (b"From: eltern@familie.test\r\nTo: me@example.test\r\nSubject: Elternabend\r\n"
           b"Message-ID: <40@familie.test>\r\n\r\nIch kann am 14.01. leider nicht teilnehmen.\r\n")
    result = orchestrator.process(FetchedMail("INBOX", 1, 40, raw))
    assert result.outcome == ProcessingOutcome.COMPLETED and result.state["proposals"] == []
    assert any(key[2] == "cancellation_screened" and fields["reason"] == "personal"
               for key, fields in logger.events)


# --- a cancelled invitation ----------------------------------------------------------------------------------

def test_a_cancelled_invitation_from_its_sender_cancels_exactly_the_created_entry(store):
    keep(store, invitation())
    result = InvitationMatcher(store).assign(proposal(uid=UID), SCHOOL)
    assert result.target_event_id == "ev-1" and result.is_cancellation and result.classification == "cancellation"
    assert result.open_questions == []


def test_a_cancellation_from_another_sender_asks_first(store):
    keep(store, invitation())
    result = InvitationMatcher(store).assign(proposal(uid=UID), "Fremd <info@anders.test>")
    assert result.target_event_id is None and result.status == ProposalStatus.NEEDS_CLARIFICATION
    assert result.open_questions[0].startswith("Die Absage kommt von Fremd <info@anders.test>, die Einladung kam von "
                                               "Grundschule")
    (store.directory / f"mail-{'a' * 24}.json").unlink()
    unknown = InvitationMatcher(store).assign(proposal(uid=UID), "")
    assert "von unbekannt, die Einladung kam von unbekannt" in unknown.open_questions[0]
    (store.directory / f"mail-{'a' * 24}.json").write_text("{", encoding="utf-8")
    assert InvitationMatcher(store).sender_of("a" * 24) == ""
    assert same_sender(SCHOOL, "Leitung <leitung@schule.test>") and not same_sender("", SCHOOL)


def test_an_already_cancelled_or_removed_event_is_settled(store):
    keep(store, invitation(), proposal("c" * 24, uid=UID, status="created", external_id="ev-1", target_event_id="ev-1",
                                       is_cancellation=True, open_questions=[]))
    settled = InvitationMatcher(store).assign(proposal(uid=UID), SCHOOL)
    assert settled.status == ProposalStatus.ALREADY_EXISTS and settled.duplicate_match.details == SETTLED
    removed_store = store.directory.parent / "removed"
    with JsonStore(removed_store) as other:
        keep(other, invitation(status="removed"))
        assert InvitationMatcher(other).assign(proposal(uid=UID), SCHOOL).status == ProposalStatus.ALREADY_EXISTS


def test_several_created_entries_are_offered_and_nothing_known_is_left_to_the_calendar(store):
    assert InvitationMatcher(store).assign(proposal(uid=UID), SCHOOL) == proposal(uid=UID)
    keep(store, invitation(), invitation("c" * 24, external_id="ev-2"))
    offered = InvitationMatcher(store).assign(proposal(uid=UID), SCHOOL)
    assert [item.event_id for item in offered.calendar_candidates] == ["ev-1", "ev-2"]
    assert offered.open_questions[0] == AMBIGUOUS and CANCEL_QUESTION in offered.open_questions


def test_a_newer_revision_outweighs_an_older_cancellation(store):
    keep(store, invitation(sequence=4))
    result = InvitationMatcher(store).assign(proposal(uid=UID, sequence=2), SCHOOL)
    assert result.status == ProposalStatus.ALREADY_EXISTS and "Fassung 4, diese: 2" in result.duplicate_match.details


# --- the calendar --------------------------------------------------------------------------------------------

def instances():
    return [timed(f"serie_202701{day:02d}T180000Z", "Elternabend 4b", f"2027-01-{day:02d}T19:00:00+01:00",
                  f"2027-01-{day:02d}T20:00:00+01:00", recurringEventId="serie",
                  originalStartTime={"dateTime": f"2027-01-{day:02d}T19:00:00+01:00"})
            for day in (7, 14, 21)]


def test_acceptance_a_documented_single_cancellation_affects_only_the_chosen_instance(store, tmp_path):
    calendar = FakeGoogleCalendar(*instances())
    before = {key: dict(value) for key, value in calendar.events.items()}
    cancelled = proposal(uid=UID, sequence=3, instance=datetime(2027, 1, 14, 19, tzinfo=BERLIN))
    checked = DuplicatePreCheckService(writer=google_writer(calendar)).check_proposal(
        InvitationMatcher(store).assign(cancelled, SCHOOL))
    assert checked.target_event_id == "serie_20270114T180000Z" and checked.is_cancellation
    assert checked.status == ProposalStatus.PENDING_CONFIRMATION and calendar.patches == []
    assert checked.previous_interval.series_instance and checked.previous_interval.title == "Elternabend 4b"
    confirmed = Proposal.model_validate({**checked.model_dump(mode="json"), "version": 2, "status": "confirmed",
                                         "confirmed_web_actor": None})
    store.save(state_names.proposal(confirmed.source_mail_id, confirmed.id), confirmed.model_dump(mode="json"))

    class Persistence:
        def persist(self, item):
            store.save(state_names.proposal(item.source_mail_id, item.id), item.model_dump(mode="json"))

    class Telegram:
        def send(self, *args, **kwargs):
            pass

    executor = ConfirmedWriteExecutor(store, {"google_calendar": google_writer(calendar)}, Persistence(), Telegram(),
                                      2, False, None, "Europe/Berlin")
    executor.execute(confirmed)
    ((event_id, body),) = calendar.patches
    assert event_id == "serie_20270114T180000Z" and body["status"] == "cancelled"
    assert {key: value for key, value in calendar.events.items() if key != event_id} == {
        key: value for key, value in before.items() if key != event_id}
    # Acceptance: the entry is gone now; the same cancellation again is settled and writes nothing.
    again = CalendarTargetFinder(google_writer(calendar), RecordingLogger()).check(checked)
    assert again.status == ProposalStatus.ALREADY_EXISTS and again.target_event_id is None
    assert again.duplicate_match.details.startswith(ALREADY_CANCELLED.split("(")[0])
    assert len(calendar.patches) == 1


def test_a_gone_entry_settles_a_cancellation_but_asks_again_for_a_change():
    calendar = FakeGoogleCalendar()
    finder = CalendarTargetFinder(google_writer(calendar), RecordingLogger())
    change = proposal(classification="change", status="pending_confirmation", target_event_id="weg",
                      open_questions=[])
    assert finder.check(change).open_questions[0] == GONE
    offered = proposal(calendar_candidates=[{"event_id": "weg", "title": "Elternabend 4b",
                                             "start": "2027-01-14T19:00:00+01:00", "end": "2027-01-14T20:00:00+01:00"}])
    chosen = finder.choose(offered, "weg")
    assert chosen.status == ProposalStatus.ALREADY_EXISTS and chosen.duplicate_match.external_id == "weg"


# --- what the card says before confirming ----------------------------------------------------------------------

def test_the_card_says_exactly_what_the_cancellation_does(tmp_path):
    from mailhelp.review.views import ReviewViews
    from mailhelp.web.review_pages import proposal_card

    previous = {"start": "2027-01-14T19:00:00+01:00", "end": "2027-01-14T20:00:00+01:00", "timezone": "Europe/Berlin",
                "title": "Elternabend Klasse 4b", "series_instance": True}
    cancellation = proposal(uid=UID, target_event_id="serie_20270114T180000Z", is_cancellation=True,
                            open_questions=[], status="pending_confirmation", previous_interval=previous)
    with JsonStore(tmp_path / "views") as views_store:
        views_store.save(state_names.proposal(cancellation.source_mail_id, cancellation.id),
                         cancellation.model_dump(mode="json"))
        views = ReviewViews(views_store, configured_timezone="UTC")
        card = proposal_card(views.proposal(cancellation.source_mail_id, cancellation.id))
        with use_locale(Locale.EN):
            english = proposal_card(views.proposal(cancellation.source_mail_id, cancellation.id))
    assert "Nach deiner Bestätigung:" in card
    assert ("Abgesagt wird „Elternabend Klasse 4b“, 14.01.2027, 19:00 Uhr – 14.01.2027, 20:00 Uhr "
            "(Europe/Berlin).") in card
    assert "Nur dieser Termin der Serie; die übrigen Termine bleiben bestehen." in card
    assert "After you confirm:" in english and "Only this event of the series" in english
    single = affected(cancellation.previous_interval.model_copy(update={"series_instance": False, "title": ""}),
                      "Elternabend 4b", "UTC")
    assert single[0] == "Elternabend 4b" and not single[2]


def test_a_whole_day_cancellation_names_the_day():
    previous = proposal(uid=UID, target_event_id="ev-1", is_cancellation=True, open_questions=[],
                        status="pending_confirmation", start=date(2027, 1, 14), end=date(2027, 1, 15), all_day=True,
                        previous_interval={"start": "2027-01-14", "end": "2027-01-15"}).previous_interval
    assert affected(previous, "Wandertag", "Europe/Berlin") == ("Wandertag", "14.01.2027 (Europe/Berlin)", False)
