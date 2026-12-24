"""10.3.2 (Planung 10.3, AP 27): contradictions between messages, resolved or presented.

Acceptance: "Montag 10 Uhr" is followed by "Korrektur, Dienstag 11 Uhr" – the proposal names both sources and
shows the change. A later quote of the old text does not undo it. Two events of the same name stay separate.
No calendar entry changes without a new confirmation. A correction by another sender, or one that fits more
than one agreement, is presented for decision instead of being applied.

Synthetic mail through the orchestrator; the model is scripted and never sees a provider.
"""
from __future__ import annotations

from datetime import UTC, datetime, timedelta
from email.message import EmailMessage
from email.utils import format_datetime
from html import unescape
from pathlib import Path

import pytest
import yaml

from mailhelp import state_names
from mailhelp.config import PromptConfig, Settings, TargetSettings, Topic
from mailhelp.domain.extraction import (
    ActionRoute,
    EventExtraction,
    ExtractedEvent,
    ExtractedTask,
    TaskExtraction,
    TelegramAnswerInterpretation,
)
from mailhelp.domain.mail import Summary
from mailhelp.domain.proposal import SOURCE_QUESTION, Proposal, ProposalStatus
from mailhelp.domain.proposal_sources import ProposalSource
from mailhelp.domain.relevance import Relevance
from mailhelp.domain.temporal import TimeRequirement
from mailhelp.mailbox.imap import FetchedMail
from mailhelp.persistence.storage import JsonStore
from mailhelp.processing.analysis import Analyzer
from mailhelp.processing.orchestrator import Orchestrator
from mailhelp.proposals.proposal_matching import same_sender, sender_key
from mailhelp.review.views import ReviewViews
from mailhelp.web.review_pages import proposal_card
from tests.fakes.log_fakes import RecordingLogger
from tests.fakes.shared_profiles import ACCOUNT_ONE
from tests.fakes.shared_profiles import settings as profile_settings

NOW = datetime(2027, 1, 8, 9, tzinfo=UTC)
SCHOOL = "Schule <info@schule.test>"
REPOSITORY = PromptConfig.model_validate(yaml.safe_load(
    (Path(__file__).resolve().parents[2] / "prompts.yaml").read_text(encoding="utf-8")))


def mail(subject, body, *, message_id, sender=SCHOOL, reply_to=None, references=None, when=NOW) -> bytes:
    message = EmailMessage()
    message["From"], message["To"], message["Subject"] = sender, "Ich <ich@example.test>", subject
    message["Date"] = format_datetime(when)
    message["Message-ID"] = message_id
    if reply_to:
        message["In-Reply-To"] = reply_to
    if references:
        message["References"] = references
    message.set_content(body)
    return message.as_bytes()


def event(title, date_text, time_text, evidence, classification="new"):
    return ExtractedEvent(title=title, evidence=evidence, date_text=date_text, time_text=time_text,
                          duration_minutes=60, time_requirement=TimeRequirement.TIMED, responsibility="user",
                          certainty="certain", classification=classification)


class Scripted(Analyzer):
    """Returns the next scripted events or tasks; the repository templates (no conversation for the model)."""

    def __init__(self):
        self.prompts = REPOSITORY
        self.events: list[ExtractedEvent] = []
        self.tasks: list[ExtractedTask] = []

    def relevance(self, mail, topics):
        return "r", Relevance(decision="relevant", topic_ids=[topics[0].id], reason="Schule")

    def summary(self, mail):
        return "s", Summary(sentences=["Elternabend"], deadlines=[])

    def action_route(self, mail):
        state = "task" if self.tasks else "event"
        return "a", ActionRoute(action_state=state, task_count=len(self.tasks), event_count=len(self.events),
                                reason="Termin")

    def extract_events(self, mail, *, expected_count):
        return "e", EventExtraction(events=self.events)

    def extract_tasks(self, mail, *, expected_count):
        return "t", TaskExtraction(tasks=self.tasks)

    def answer_question_from_mail(self, mail, proposal, question):
        return "q", TelegramAnswerInterpretation(usable=False, reason="Nicht in der Mail")


class Notifier:
    def send(self, chat_id, text):
        pass

    def send_proposal(self, proposal):
        pass

    def awaiting_decision(self):
        return False


@pytest.fixture
def run(tmp_path):
    with JsonStore(tmp_path / "data") as store:
        analyzer = Scripted()
        worker = Orchestrator(analyzer=analyzer, store=store, notifier=Notifier(), chat_id=1,
                              topics=[Topic(id="t1", name="Schule", enabled=True, description="Schule")],
                              max_mail_bytes=50000, logger=RecordingLogger(), user_timezone="Europe/Berlin",
                              targets=TargetSettings(todoist_project="inbox", google_calendar="primary"))
        cfg = profile_settings(tmp_path)
        cfg = Settings.model_validate({**cfg.model_dump(mode="json"), "imap": {"batch_size": 25, "mailboxes": [
            box.model_dump(mode="json") for box in cfg.imap.configured_mailboxes()]}})
        worker.configure_mailboxes(cfg, REPOSITORY, {ACCOUNT_ONE: 1})
        worker.mailbox_usernames = {1: "ich@example.test"}
        yield worker


def process(run, uid, body, *events, when=NOW, tasks=()):
    run.analyzer.events, run.analyzer.tasks = list(events), list(tasks)
    return run.process(FetchedMail("INBOX", 1, uid, body, account_id=ACCOUNT_ONE, received_at=when)).state


def current(run, state, index=0):
    return run.reconciliation.resolve(run.reconciliation.required(state["id"], state["proposals"][index]["id"])
                                      .canonical_ref or run.reconciliation.required(
                                          state["id"], state["proposals"][index]["id"]))


ORIGINAL = mail("Elternabend", "Der Elternabend ist am Montag, 11.01.2027, um 10:00 Uhr.", message_id="<a@schule.test>",
                when=NOW - timedelta(days=2))
CORRECTION = mail("Re: Elternabend", "Korrektur: Der Elternabend ist am Dienstag, 12.01.2027, um 11:00 Uhr.",
                  message_id="<b@schule.test>", reply_to="<a@schule.test>", references="<a@schule.test>",
                  when=NOW - timedelta(days=1))


def corrected(run):
    first = process(run, 1, ORIGINAL, event("Elternabend", "11.01.2027", "10:00",
                                            "Der Elternabend ist am Montag, 11.01.2027, um 10:00 Uhr."),
                    when=NOW - timedelta(days=2))
    second = process(run, 2, CORRECTION, event("Elternabend", "12.01.2027", "11:00",
                                               "Korrektur: Der Elternabend ist am Dienstag, 12.01.2027, um 11:00 Uhr.",
                                               "change"), when=NOW - timedelta(days=1))
    return first, second


# --- acceptance ------------------------------------------------------------------------------------------------

def test_acceptance_a_correction_names_both_sources_and_shows_the_change(run):
    first, second = corrected(run)
    alias = run.reconciliation.required(second["id"], second["proposals"][0]["id"])
    assert alias.status == ProposalStatus.MERGED and not alias.merge_review_required
    proposal = run.reconciliation.resolve(alias.canonical_ref)
    assert proposal.source_mail_id == first["id"] and proposal.version == 2
    assert proposal.status == ProposalStatus.PENDING_CONFIRMATION and proposal.external_id is None
    assert proposal.start == datetime(2027, 1, 12, 10, tzinfo=UTC)  # 11:00 in Berlin
    (change,) = proposal.corrections
    assert change.field == "interval" and change.before.start == datetime(2027, 1, 11, 9, tzinfo=UTC)
    assert change.before.source.mail_id == first["id"] and change.after.source.mail_id == second["id"]
    views = ReviewViews(run.store, configured_timezone="Europe/Berlin")
    html = unescape(proposal_card(views.proposal(proposal.source_mail_id, proposal.id)))
    assert "Korrigiert durch eine spätere Mail" in html
    assert "11.01.2027" in html and "12.01.2027" in html
    assert "laut Mail „elternabend“ vom 06.01." in html and "laut Mail „elternabend“ vom 07.01." in html


def test_acceptance_a_later_quote_of_the_old_text_does_not_undo_it(run):
    first, _second = corrected(run)
    quote = mail("Re: Elternabend", "Danke für die Info!\n\n> Der Elternabend ist am Montag, 11.01.2027, um 10:00 Uhr.",
                 message_id="<c@schule.test>", sender="Elternbeirat <beirat@schule.test>", reply_to="<b@schule.test>",
                 references="<a@schule.test> <b@schule.test>")
    third = process(run, 3, quote, event("Elternabend", "11.01.2027", "10:00",
                                         "Der Elternabend ist am Montag, 11.01.2027, um 10:00 Uhr."))
    quoted = run.reconciliation.required(third["id"], third["proposals"][0]["id"])
    assert quoted.conversation_source.quoted and quoted.conversation_source.source == first["id"]
    assert quoted.status == ProposalStatus.MERGED
    proposal = run.reconciliation.resolve(quoted.canonical_ref)
    assert proposal.start == datetime(2027, 1, 12, 10, tzinfo=UTC) and len(proposal.corrections) == 1
    assert proposal.status == ProposalStatus.PENDING_CONFIRMATION and proposal.field_conflicts == []
    open_events = [item for item in run.reconciliation.current()
                   if item.status in {ProposalStatus.PENDING_CONFIRMATION, ProposalStatus.NEEDS_CLARIFICATION}]
    assert len(open_events) == 1


def test_acceptance_two_events_of_the_same_name_stay_separate(run):
    first = process(run, 1, ORIGINAL, event("Elternabend", "11.01.2027", "10:00", "Elternabend am 11.01."),
                    when=NOW - timedelta(days=2))
    other = mail("Elternabend", "Der Elternabend ist am 25.01.2027 um 10:00 Uhr.", message_id="<x@schule.test>")
    second = process(run, 2, other, event("Elternabend", "25.01.2027", "10:00", "Elternabend am 25.01."))
    ids = {(item.source_mail_id, item.status) for item in run.reconciliation.current()}
    assert ids == {(first["id"], ProposalStatus.PENDING_CONFIRMATION),
                   (second["id"], ProposalStatus.PENDING_CONFIRMATION)}
    # A correction in a conversation with two such events fits both: it is presented, not applied.
    both = mail("Re: Elternabend", "Weiterer Termin: Elternabend am 18.01.2027 um 10:00 Uhr.",
                message_id="<y@schule.test>", reply_to="<a@schule.test>", references="<a@schule.test>")
    process(run, 3, both, event("Elternabend", "18.01.2027", "10:00", "Elternabend am 18.01."),
            event("Elternabend", "25.01.2027", "10:00", "Elternabend am 25.01."), when=NOW + timedelta(hours=1))
    unclear = mail("Re: Elternabend", "Korrektur: Elternabend erst um 12:00 Uhr am 19.01.2027.",
                   message_id="<z@schule.test>", reply_to="<y@schule.test>", references="<a@schule.test> <y@schule.test>")
    last = process(run, 4, unclear, event("Elternabend", "19.01.2027", "12:00", "Korrektur: Elternabend erst um 12:00",
                                          "change"), when=NOW + timedelta(hours=2))
    held = run.reconciliation.required(last["id"], last["proposals"][0]["id"])
    assert held.status == ProposalStatus.NEEDS_CLARIFICATION and len(held.matching_candidates) >= 2
    assert all(item.corrections == [] for item in run.reconciliation.current())


def test_acceptance_no_calendar_entry_changes_without_a_new_confirmation(run):
    first = process(run, 1, ORIGINAL, event("Elternabend", "11.01.2027", "10:00", "Elternabend am 11.01."),
                    when=NOW - timedelta(days=2))
    created = run.reconciliation.required(first["id"], first["proposals"][0]["id"]).model_copy(
        update={"status": ProposalStatus.CREATED, "external_id": "evt-1"})
    run.store.save(state_names.proposal(created.source_mail_id, created.id), created.model_dump(mode="json"))
    second = process(run, 2, CORRECTION, event("Elternabend", "12.01.2027", "11:00", "Korrektur: Dienstag 11 Uhr",
                                               "change"), when=NOW - timedelta(days=1))
    change = run.reconciliation.required(second["id"], second["proposals"][0]["id"])
    assert change.classification == "change" and change.status in {ProposalStatus.PENDING_CONFIRMATION,
                                                                   ProposalStatus.NEEDS_CLARIFICATION}
    assert change.external_id is None and change.canonical_ref is None
    assert run.reconciliation.required(first["id"], created.id) == created


# --- presented for decision ------------------------------------------------------------------------------------

def test_a_correction_by_another_sender_is_presented_not_applied(run):
    first = process(run, 1, ORIGINAL, event("Elternabend", "11.01.2027", "10:00", "Elternabend am 11.01."),
                    when=NOW - timedelta(days=2))
    foreign = mail("Re: Elternabend", "Korrektur: Dienstag, 12.01.2027, 11:00 Uhr.", message_id="<f@eltern.test>",
                   sender="Elternbeirat <beirat@eltern.test>", reply_to="<a@schule.test>", references="<a@schule.test>")
    second = process(run, 2, foreign, event("Elternabend", "12.01.2027", "11:00", "Korrektur: Dienstag", "change"),
                     when=NOW - timedelta(days=1))
    alias = run.reconciliation.required(second["id"], second["proposals"][0]["id"])
    assert alias.status == ProposalStatus.MERGED and alias.merge_review_required
    proposal = run.reconciliation.required(first["id"], first["proposals"][0]["id"])
    assert proposal.start == datetime(2027, 1, 11, 9, tzinfo=UTC) and proposal.corrections == []
    assert SOURCE_QUESTION in proposal.open_questions and proposal.status == ProposalStatus.NEEDS_CLARIFICATION


def test_a_corrected_deadline_of_the_same_task_names_both_sources(run):
    def task(due, evidence, classification="new", title="Anmeldung abgeben"):
        return ExtractedTask(title=title, description="", evidence=evidence, responsibility="user",
                             certainty="certain", classification=classification, due_text=due)
    first = process(run, 1, mail("Anmeldung", "Bitte die Anmeldung bis 15.01.2027 abgeben.",
                                 message_id="<t1@schule.test>", when=NOW - timedelta(days=2)),
                    tasks=[task("15.01.2027", "bis 15.01.2027 abgeben")], when=NOW - timedelta(days=2))
    second = process(run, 2, mail("Re: Anmeldung", "Korrektur: Abgabe bis 20.01.2027.", message_id="<t2@schule.test>",
                                  reply_to="<t1@schule.test>", references="<t1@schule.test>"),
                     tasks=[task("20.01.2027", "Korrektur: Abgabe bis 20.01.2027.", "change",
                                 "Anmeldung jetzt abgeben")])
    proposal = run.reconciliation.resolve(run.reconciliation.required(second["id"], second["proposals"][0]["id"])
                                          .canonical_ref)
    assert proposal.source_mail_id == first["id"] and str(proposal.due) == "2027-01-20"
    (change,) = proposal.corrections
    assert change.field == "due" and str(change.before.due) == "2027-01-15"


def test_sources_carry_a_hashed_sender_only_when_known():
    assert sender_key("Schule <INFO@schule.test>") == sender_key("info@schule.test") != ""
    assert sender_key("") == "" and sender_key("Ohne Adresse <>") == ""
    source = ProposalSource(mail_id="m", proposal_id="p")
    assert "sender" not in source.model_dump(mode="json")
    keyed = source.model_copy(update={"sender": "a" * 64})
    assert keyed.model_dump(mode="json")["sender"] == "a" * 64
    assert same_sender([keyed], [keyed]) and not same_sender([source], [source])


def test_a_proposal_without_corrections_keeps_its_stored_form():
    proposal = Proposal(id="p1", version=1, kind="task", responsibility="user", certainty="certain",
                        classification="new", title="Aufgabe", evidence="Beleg", source_mail_id="m" * 24,
                        target="inbox")
    assert "corrections" not in proposal.model_dump(mode="json")
