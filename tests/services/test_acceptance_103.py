"""10.3.3 (Planung 10.3, joint acceptance): conversations and the user's own commitments.

A conversation with two incoming mails, one sent commitment and a contradicting deadline is played through. Then
the release for sent messages is revoked: showing the proposals again and analysing again use no passage of the
blocked message, neither directly nor from a stored or cached result (proposal evidence, Telegram message, archive
answer, reconciliation comparison, adopted re-analysis).

Synthetic mail through the orchestrator; the model is scripted and never sees a provider.
"""
from __future__ import annotations

from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from html import unescape
from types import SimpleNamespace as NS

import pytest

from mailhelp.config import ReanalysisSettings
from mailhelp.domain.conversation import ConversationSource
from mailhelp.domain.extraction import ActionRoute, ExtractedTask, TaskExtraction, TelegramAnswerInterpretation
from mailhelp.domain.mail import MailState, Summary
from mailhelp.domain.proposal import ProposalStatus
from mailhelp.domain.reanalysis import ReanalysisJob, ReanalysisStatus
from mailhelp.domain.relevance import Relevance
from mailhelp.i18n import Locale, use_locale
from mailhelp.mailbox import sent_messages
from mailhelp.mailbox.sent_messages import state_name
from mailhelp.persistence.proposals import ProposalRepository
from mailhelp.persistence.storage import JsonStore
from mailhelp.processing.analysis import Analyzer
from mailhelp.processing.analysis_reuse import Scope
from mailhelp.processing.reanalysis import ReanalysisJobs
from mailhelp.processing.reanalysis_adoption import ReanalysisAdoption
from mailhelp.proposals.proposal_reconciliation import ProposalReconciliationService
from mailhelp.review.archive_answers import Answer, AnswerCache, Period
from mailhelp.review.sent_release import BLOCKED, blocked, visible
from mailhelp.review.views import ReviewViews
from mailhelp.telegram.presenter import ProposalPresenter
from mailhelp.web.archive_questions_site import PATH as ARCHIVE
from mailhelp.web.reconciliation_pages import focus_link
from mailhelp.web.review_pages import proposal_card
from tests.fakes.conversation_103 import NOW, OWN, config, explaining, fetched, raw, sent, worker
from tests.fakes.log_fakes import RecordingLogger
from tests.fakes.reanalysis_fakes import Precheck
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import mail_id, proposal, save_mail

COMMITTED = "Ich liefere das Material bis 15.01.2027."
REQUEST = raw("Material", "Bitte liefert das Material bis 15.01.2027.", message_id="<a@schule.test>",
              when=NOW - timedelta(days=3))
COMMITMENT = raw("Re: Material", f"{COMMITTED}\n\n> Bitte liefert das Material bis 15.01.2027.",
                 sender=f"Ich <{OWN}>", message_id="<s1@example.test>", reply_to="<a@schule.test>",
                 references="<a@schule.test>", when=NOW - timedelta(days=2))
CORRECTION = raw("Re: Material", f"Korrektur: Wir brauchen das Material schon bis 12.01.2027.\n\n> {COMMITTED}",
                 message_id="<b@schule.test>", reply_to="<s1@example.test>",
                 references="<a@schule.test> <s1@example.test>", when=NOW - timedelta(days=1))
SENT_KEY = sent_messages.PREFIX + sent_messages.key_of("<s1@example.test>")


class Recording(Analyzer):
    """Scripted tasks, with templates that explain the conversation; records what the extraction receives."""

    def __init__(self):
        self.prompts = explaining()
        self.tasks: list[ExtractedTask] = []
        self.received: list[dict] = []

    def relevance(self, mail, topics):
        return "r", Relevance(decision="relevant", topic_ids=[topics[0].id], reason="Schule")

    def summary(self, mail):
        return "s", Summary(sentences=["Material"], deadlines=[])

    def action_route(self, mail):
        return "a", ActionRoute(action_state="task", task_count=len(self.tasks), event_count=0, reason="Aufgabe")

    def extract_tasks(self, mail, *, expected_count):
        self.received.append(mail)
        return "t", TaskExtraction(tasks=self.tasks)

    def answer_question_from_mail(self, mail, proposal, question):
        return "q", TelegramAnswerInterpretation(usable=False, reason="Nicht in der Mail")


def task(due, evidence, classification="new", title="Material liefern"):
    return ExtractedTask(title=title, description="", evidence=evidence, responsibility="user",
                         certainty="certain", classification=classification, due_text=due)


def statements(mail):
    return [text for section in mail.get("conversation", {"sections": []})["sections"]
            for item in section["contributions"] for text in item["statements"]]


@pytest.fixture
def played(tmp_path):
    """Request, own commitment from the sent folder, and a correction that contradicts the deadline."""
    with JsonStore(tmp_path / "data") as store:
        analyzer = Recording()
        run = worker(store, analyzer, config(tmp_path))
        analyzer.tasks = [task("15.01.2027", "Bitte liefert das Material bis 15.01.2027.")]
        first = run.process(fetched(1, REQUEST, NOW - timedelta(days=3))).state
        sent(store, COMMITMENT, when=NOW - timedelta(days=2))
        analyzer.tasks = [task("12.01.2027", "Korrektur: Wir brauchen das Material schon bis 12.01.2027.", "change"),
                          task("15.01.2027", COMMITTED, title="Eigene Zusage: Material liefern")]
        second = run.process(fetched(2, CORRECTION, NOW - timedelta(days=1))).state
        yield NS(store=store, run=run, analyzer=analyzer, tmp=tmp_path, first=first, second=second)


def released_views(played, settings):
    views = ReviewViews(played.store, configured_timezone="Europe/Berlin")
    views.sent_available = lambda source: source in sent_messages.shown(played.store, settings)
    views.sent_scope = lambda: sent_messages.scope(settings)
    return views


def presenter(played, settings):
    shown = ProposalPresenter("Europe/Berlin", lambda decision: "token")
    shown.sent_available = lambda source: source in sent_messages.shown(played.store, settings)
    return shown


def proposals(played):
    run = played.run
    deadline = run.reconciliation.required(played.first["id"], played.first["proposals"][0]["id"])
    commitment = run.reconciliation.required(played.second["id"], played.second["proposals"][1]["id"])
    return deadline, commitment


def card(views, item):
    return unescape(proposal_card(views.proposal(item.source_mail_id, item.id)))


# --- acceptance ------------------------------------------------------------------------------------------------

def test_acceptance_the_conversation_with_a_commitment_and_a_contradicting_deadline(played):
    deadline, commitment = proposals(played)
    # The correction of the same sender in the same conversation replaced the deadline and names both sources.
    assert deadline.due == date(2027, 1, 12) and deadline.status == ProposalStatus.PENDING_CONFIRMATION
    (change,) = deadline.corrections
    assert (change.before.due, change.after.due) == (date(2027, 1, 15), date(2027, 1, 12))
    assert change.before.source.mail_id == played.first["id"] and change.after.source.mail_id == played.second["id"]
    # The own commitment stays with its source: the sent message, quoted by the second mail.
    source = commitment.conversation_source
    assert (source.kind, source.speaker, source.source, source.quoted) == ("sent", "self", SENT_KEY, True)
    assert commitment.status == ProposalStatus.PENDING_CONFIRMATION
    # The model received the conversation with the own commitment.
    assert COMMITTED in statements(played.analyzer.received[-1])
    # Nothing was written anywhere: every proposal waits for its own confirmation.
    assert all(item.external_id is None for item in played.run.reconciliation.current())
    views = released_views(played, played.run.mailbox_settings)
    shown = card(views, commitment)
    assert COMMITTED in shown and "Eigene Nachricht vom 20.12.2026, 10:00 Uhr" in shown and BLOCKED not in shown
    assert "Korrigiert durch eine spätere Mail" in card(views, deadline)
    message = "\n".join(presenter(played, played.run.mailbox_settings).present(commitment).parts)
    assert COMMITTED in message


def test_acceptance_after_revoking_the_release_no_passage_of_the_sent_message_is_used_again(played):
    deadline, commitment = proposals(played)
    revoked = config(played.tmp, released=False)
    # Shown again on the web and in Telegram: a notice instead of the passage, no reference to it.
    views = released_views(played, revoked)
    shown = card(views, commitment)
    assert COMMITTED not in shown and BLOCKED in shown and "Eigene Nachricht vom" not in shown
    assert "Eigene Zusage: Material liefern" in shown
    message = "\n".join(presenter(played, revoked).present(commitment, previous=commitment,
                                                           additional=commitment).parts)
    assert COMMITTED not in message and BLOCKED in message
    # A proposal from the incoming mails is shown as before.
    assert "Bitte liefert das Material bis 15.01.2027." in card(views, deadline)
    # The stored proposal is unchanged; it is never shown with the passage while the release is missing.
    assert played.run.reconciliation.required(commitment.source_mail_id, commitment.id) == commitment
    # Analysed again: the model receives no passage of the sent message, the proposal no reference to it, and
    # no result of the released conversation is reused.
    run, analyzer = played.run, played.analyzer
    state = MailState.model_validate(played.second)
    before = Scope(run, NS(name="mail-" + state.id, state=state), fetched(2, CORRECTION)).key(
        NS(step="task_extraction", payload={"mail": {"text": "Danke"}}, prompt="p", routes=(), schema=None))
    run.mailbox_settings = revoked
    after = Scope(run, NS(name="mail-" + state.id, state=state), fetched(2, CORRECTION)).key(
        NS(step="task_extraction", payload={"mail": {"text": "Danke"}}, prompt="p", routes=(), schema=None))
    assert before != after
    later = raw("Re: Material", f"Danke!\n\n> {COMMITTED}", message_id="<c@schule.test>", reply_to="<b@schule.test>",
                references="<a@schule.test> <s1@example.test> <b@schule.test>")
    analyzer.tasks = [task("15.01.2027", COMMITTED, title="Zusage nochmals bestätigt")]
    third = MailState.model_validate(run.process(fetched(3, later)).state)
    received = statements(analyzer.received[-1])
    assert COMMITTED not in received and "Bitte liefert das Material bis 15.01.2027." in received
    assert all(item.conversation_source is None or item.conversation_source.kind != "sent"
               for item in third.proposals)
    # The next poll deletes the stored messages; a new release alone does not bring the old passage back.
    played.store.delete(state_name(1))
    assert COMMITTED not in card(released_views(played, config(played.tmp)), commitment)


def test_archive_answers_hide_the_passage_and_drop_cached_answers_after_revocation(web):
    source = ConversationSource(kind="sent", source=SENT_KEY, speaker="self", version="a" * 16,
                                sent_at=datetime(2027, 1, 2, 9, tzinfo=UTC))
    # A Wednesday in the queried week, also when the suite runs on Saturday or Sunday.
    monday = datetime(2027, 1, 4, 10, tzinfo=UTC)
    meeting = proposal(80, "treffen", kind="event", title="Materialübergabe",
                       start=monday + timedelta(days=2), end=monday + timedelta(days=2, hours=1),
                       evidence=COMMITTED, conversation_source=source.model_dump(mode="json"))
    save_mail(web.store, 80, "Schule <info@schule.test>", "Materialübergabe", [meeting], text="Danke!")
    views, released = web.site.views, {"value": True}
    views.sent_available = lambda name: released["value"]
    views.sent_scope = lambda: repr(released["value"])
    web.site.archive_questions.today = lambda zone: monday.astimezone(zone).date()

    def answer():
        fields = web.form(ARCHIVE, action=f"{ARCHIVE}/fragen")
        assert web.browser.request("POST", f"{ARCHIVE}/fragen", {**fields, "frage": "Wann ist die Materialübergabe "
                                                                                     "diese Woche?"}).status == 303
        return unescape(web.browser.request("GET", ARCHIVE).body.decode())

    assert COMMITTED in answer()
    released["value"] = False
    shown = unescape(web.browser.request("GET", ARCHIVE).body.decode())
    assert COMMITTED not in shown  # the cached answer of the released state is dropped
    assert COMMITTED not in answer() and BLOCKED in unescape(web.browser.request("GET", ARCHIVE).body.decode())


def test_the_reconciliation_comparison_hides_the_passage(web):
    source = ConversationSource(kind="sent", source=SENT_KEY, speaker="self", version="a" * 16,
                                sent_at=datetime(2027, 1, 2, 9, tzinfo=UTC))
    from mailhelp.domain.proposal import MATCHING_QUESTION
    from mailhelp.domain.proposal_sources import ProposalReference

    candidate = proposal(90, "zusage", title="Material liefern", evidence=COMMITTED,
                         conversation_source=source.model_dump(mode="json"))
    held = proposal(91, "neu", title="Material liefern", evidence="Bitte bis 12.01. liefern",
                    status=ProposalStatus.NEEDS_CLARIFICATION, open_questions=[MATCHING_QUESTION],
                    matching_candidates=[ProposalReference(mail_id=mail_id(90), proposal_id="zusage")])
    save_mail(web.store, 90, "schule@example.test", "Material", [candidate])
    save_mail(web.store, 91, "schule@example.test", "Re: Material", [held])
    web.site.views.sent_available = lambda name: False
    focused = unescape(web.browser.request("GET", focus_link(held.source_mail_id, held.id)).body.decode())
    assert COMMITTED not in focused and BLOCKED in focused and "Bitte bis 12.01. liefern" in focused


def test_an_adopted_reanalysis_keeps_the_source_of_its_own_evidence(tmp_path):
    # Regression: the new version took the evidence of the re-analysis but kept the source of the old version,
    # so a passage of a revoked sent message was shown under an incoming mail (or a mail passage was hidden).
    store = JsonStore(tmp_path)
    jobs = ReanalysisJobs(store, ReanalysisSettings(), RecordingLogger(), lambda: NOW)
    engine = NS(precheck=Precheck(), reconciliation=ProposalReconciliationService(store))
    adoption = ReanalysisAdoption(jobs, engine, lambda proposal: None, lambda: NOW)
    source = ConversationSource(kind="sent", source=SENT_KEY, speaker="self", version="a" * 16,
                                sent_at=datetime(2026, 11, 8, 9, tzinfo=UTC))
    old = proposal(7, "offen", title="Material liefern", evidence=COMMITTED,
                   conversation_source=source.model_dump(mode="json"))
    save_mail(store, 7, "Schule <schule@example.test>", "Material", [old], text="Info",
              steps=dict(preparation="completed", completion="completed"))
    ProposalRepository(store).save_revision(old)
    candidate = proposal(7, "x", title="Material liefern", description="neu", evidence="Bitte bis 12.01. liefern")
    jobs.save(ReanalysisJob(id="a" * 32, mail_id=mail_id(7), source_round=1, config_fingerprint="f" * 64,
                            imap={"account_id": "0" * 24, "folder": "INBOX", "uidvalidity": 1, "uid": 7},
                            key_hash="b" * 64, status=ReanalysisStatus.COMPLETED, stage="done", max_attempts=2,
                            max_llm_calls=5, proposals=[candidate], created_at=NOW, updated_at=NOW))
    adoption.adopt("a" * 32, expected_round=1, expected_versions={"offen": 1})
    revised = ProposalRepository(store).load_current(mail_id(7), "offen")
    assert (revised.version, revised.evidence, revised.conversation_source) == (2, "Bitte bis 12.01. liefern", None)


def test_only_a_sent_source_can_be_blocked_and_the_release_scope_names_the_folders(tmp_path):
    mail = proposal(1, "p", conversation_source=ConversationSource(
        kind="mail", source="m" * 24, speaker="other", version="b" * 16,
        sent_at=datetime(2027, 1, 1, tzinfo=UTC)).model_dump(mode="json"))
    plain = proposal(1, "q")
    assert not blocked(mail, lambda name: False) and visible(plain, lambda name: False) is plain
    hidden = proposal(1, "s", evidence=COMMITTED, conversation_source=ConversationSource(
        kind="sent", source=SENT_KEY, speaker="self", version="b" * 16,
        sent_at=datetime(2027, 1, 1, tzinfo=UTC)).model_dump(mode="json"))
    with use_locale(Locale.EN):
        assert visible(hidden, lambda name: False).evidence == (
            "Evidence from one of your sent messages – hidden because it is no longer released")
    assert sent_messages.scope(None) == "" and sent_messages.scope(config(tmp_path, released=False)) == "[]"
    assert sent_messages.scope(config(tmp_path)) == "[(1, 'Sent')]"
    with JsonStore(tmp_path / "data") as store:
        assert sent_messages.shown(store, None) == frozenset()
        sent(store, COMMITMENT)
        assert sent_messages.shown(store, config(tmp_path)) == {SENT_KEY}
        assert sent_messages.shown(store, config(tmp_path, released=False)) == frozenset()


def test_a_changed_release_drops_a_cached_archive_answer():
    cache, mails = AnswerCache(), {}
    result = Answer("Frage", Period(date(2027, 1, 1), date(2027, 1, 31), True), ())
    cache.add("s", replace(result, source_digest=cache.digest(result, mails, "a")))
    assert len(cache.visible("s", lambda name: True, mails, "a")) == 1
    assert cache.visible("s", lambda name: True, mails, "b") == []
