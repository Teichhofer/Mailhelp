"""10.5.1 (Planung 10.5, AP 26): steps of a task from running text, by rule and without a model.

Synthetic data only; Todoist and the flat service are simulated.
"""
from __future__ import annotations

import json
import re
from html import unescape

import httpx
import pytest

from mailhelp.domain.proposal import MAX_SUBTASKS, ProposalKind, SubtaskResult
from mailhelp.external import subtasks
from mailhelp.external.http_writer import HttpWriter
from mailhelp.i18n import Locale, use_locale
from mailhelp.proposals import task_steps
from mailhelp.review.cards import card_content
from mailhelp.telegram.formatting import format_proposal
from tests.fakes.proposal_builder_fakes import builder, task
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import mail_id
from tests.scenarios.web_scenario import proposal as make_proposal

SENTENCE = "Formular ausfüllen, unterschreiben lassen und bis Freitag abgeben"
STEPS = ["Formular ausfüllen", "Unterschreiben lassen", "Bis Freitag abgeben"]
ZONE = "Europe/Berlin"
TASK = "formular"


def titles(description: str, evidence: str = "") -> list[str]:
    return [step.title for step in task_steps.derive(description, evidence).steps]


def built(description: str, evidence: str = "Bitte erledigen"):
    proposals = builder().build([task(title="Anmeldung", description=description, evidence=evidence)], [])
    assert len(proposals) == 1 and proposals[0].kind == ProposalKind.TASK
    return proposals[0]


# --- the rules ---------------------------------------------------------------------------------------------

def test_acceptance_the_sentence_gives_three_checkable_steps_with_their_source():
    found = task_steps.derive(f"Bitte {SENTENCE}.")
    assert [step.title for step in found.steps] == STEPS and found.omitted == 0
    assert {step.source for step in found.steps} == {f"Bitte {SENTENCE}."}


@pytest.mark.parametrize("text", [
    "Bitte das Formular bis Freitag abgeben.",   # one action
    "Brot und Butter kaufen.",                   # one action with two objects
    "Hallo, schöne Grüße und bis bald.",         # no actions at all
    "Seiten lesen: 12, 14 und 16.",              # parts without a word
    "",
])
def test_acceptance_a_simple_task_stays_undivided(text):
    assert task_steps.derive(text) == task_steps.Steps() and task_steps.subtasks(text) == []


def test_english_steps_and_a_sentence_in_the_evidence_are_found():
    assert titles("", "Please fill in the form, sign it and then return it by Friday.") == [
        "Fill in the form", "Sign it", "Return it by Friday"]


def test_an_existing_list_keeps_its_wording_and_the_same_steps_in_the_text_are_not_repeated():
    description = "- Formular ausfüllen\n- Unterschreiben lassen"
    assert titles(description, f"Bitte {SENTENCE}.") == ["Formular ausfüllen", "Unterschreiben lassen",
                                                          "Bis Freitag abgeben"]
    # The same step with an article is still the same step.
    assert titles("Das Formular ausfüllen und Formular ausfüllen und abgeben.") == ["Das Formular ausfüllen",
                                                                                 "Abgeben"]


def test_the_lines_mailhelp_adds_itself_are_no_steps():
    assert titles("Absender: ausfüllen, lesen und senden\nBetreff: lesen und schreiben") == []


def test_at_most_twenty_steps_and_the_rest_is_counted():
    found = task_steps.derive("\n".join(f"- Punkt {number} erledigen" for number in range(1, 26)))
    assert len(found.steps) == MAX_SUBTASKS and found.omitted == 5
    assert [item.key for item in task_steps.subtasks("- Lesen\n- Schreiben")] == ["s1", "s2"]


# --- the analysis and the card -------------------------------------------------------------------------------

def test_acceptance_the_analysis_proposes_the_steps_and_the_card_shows_how_todoist_takes_them():
    proposal = built(SENTENCE)
    assert [(item.key, item.title) for item in proposal.subtasks] == list(zip(("s1", "s2", "s3"), STEPS, strict=True))
    assert proposal.target_provider == "todoist"
    card = card_content(proposal, ZONE)
    assert card.steps == tuple(STEPS)
    assert card.steps_notes == ("Wird als Aufgabe mit 3 Unteraufgaben angelegt.",)
    telegram = format_proposal(proposal, ZONE)
    assert "3. Bis Freitag abgeben\nℹ️ Wird als Aufgabe mit 3 Unteraufgaben angelegt." in telegram
    with use_locale(Locale.EN):
        assert card_content(proposal, ZONE).steps_notes == ("Will be created as a task with 3 subtasks.",)
    assert built("Bitte das Formular abgeben.").subtasks == []


def test_a_flat_service_and_steps_beyond_the_limit_are_named_before_the_confirmation():
    many = "\n".join(f"- Punkt {number} erledigen" for number in range(1, 24))
    proposal = built(many).model_copy(update={"target_provider": "microsoft_todo"})
    assert card_content(proposal, ZONE).steps_notes == (
        "Dieser Dienst kennt keine Unteraufgaben: Die Teilschritte stehen als Liste im Text der Aufgabe.",
        "Weitere 3 Teilschritte nicht übernommen (höchstens 20).")
    # Steps the user set no longer count as cut off.
    own = proposal.model_copy(update={"protected_fields": ["subtasks"]})
    assert len(card_content(own, ZONE).steps_notes) == 1
    assert card_content(proposal.model_copy(update={"subtasks": []}), ZONE).steps_notes == ()


# --- writing ----------------------------------------------------------------------------------------------------

class Todoist:
    """A Todoist project; ``lost`` names a step whose task arrives but whose answer is lost."""

    def __init__(self):
        self.tasks: list[dict] = []
        self.posts: list[dict] = []
        self.lost: str | None = None

    def __call__(self, request: httpx.Request) -> httpx.Response:
        if request.method == "GET":
            return httpx.Response(200, json={"results": self.tasks, "next_cursor": None})
        body = json.loads(request.content)
        self.posts.append(body)
        entry = {"id": f"td{len(self.tasks) + 1}", "content": body["content"], "description": body["description"]}
        self.tasks.append(entry)
        if body["content"] == self.lost:
            self.lost = None
            raise httpx.ReadTimeout("answer lost", request=request)
        return httpx.Response(200, json=entry)


def created(provider: str):
    proposal = built(SENTENCE)
    return make_proposal(1, "anmeldung", title="Anmeldung", due="2026-10-30", target="projekt",
                         status="created", external_id="main", target_provider=provider,
                         subtasks=[item.model_dump() for item in proposal.subtasks])


class Saved(list):
    def __call__(self, proposal) -> None:
        self.append(proposal)


def test_acceptance_simulated_todoist_gets_three_subtasks_after_the_confirmation():
    api = Todoist()
    writer = HttpWriter("todoist", "synthetic", "projekt", transport=httpx.MockTransport(api))
    done = subtasks.complete(created("todoist"), writer, Saved(), lambda _current: True)
    writer.close()
    assert [(body["content"], body["parent_id"]) for body in api.posts] == [(step, "main") for step in STEPS]
    assert subtasks.counts(done) == {"created": 3}


def test_acceptance_an_abort_after_step_two_repeats_no_step_when_it_resumes():
    api, saved = Todoist(), Saved()
    api.lost = "Unterschreiben lassen"
    writer = HttpWriter("todoist", "synthetic", "projekt", transport=httpx.MockTransport(api))

    class Abort(BaseException):
        """The process ends right after step 2 is recorded as unclear."""

    def persist(proposal):
        saved.append(proposal)
        if proposal.subtask_results.get("s2") == SubtaskResult(state="uncertain"):
            raise Abort
    with pytest.raises(Abort):
        subtasks.complete(created("todoist"), writer, persist, lambda _current: True)
    interrupted = saved[-1]
    assert [body["content"] for body in api.posts] == STEPS[:2]
    done = subtasks.complete(interrupted, writer, saved, lambda _current: True)
    writer.close()
    assert [body["content"] for body in api.posts] == STEPS  # step 2 was found again, never sent twice
    assert [entry["content"] for entry in api.tasks] == STEPS
    assert done.subtask_results["s2"] == SubtaskResult(state="created", external_id="td2")
    assert subtasks.counts(done) == {"created": 3}


def test_acceptance_a_flat_list_takes_the_steps_as_its_description():
    flat = created("microsoft_todo")
    assert subtasks.flat_text(flat) == "Teilschritte:\n- " + "\n- ".join(STEPS)
    done = subtasks.complete(flat, object(), Saved(), lambda _current: True)
    assert subtasks.counts(done) == {"in_text": 3}


# --- the web pages -------------------------------------------------------------------------------------------

def page() -> str:
    return f"/vorschlag/{mail_id(1)}/{TASK}/teilschritte"


def current(web):
    return web.dialog.repository.load_current(mail_id(1), TASK)


def forms(web) -> list[tuple[str, dict[str, str]]]:
    html = web.browser.request("GET", page()).body.decode()
    found = []
    for action, body in re.findall(r'<form method="post" action="([^"]+)"(.*?)</form>', html, re.S):
        values = {name: unescape(value) for name, value in re.findall(r'<input[^>]*name="([^"]+)" value="([^"]*)"',
                                                                       body)}
        found.append((unescape(action), values))
    return found


def test_the_editor_suggests_the_steps_of_the_sentence_and_all_of_them_can_be_discarded(web):
    web.dialog.persist(current(web).model_copy(update={"description": f"Bitte {SENTENCE}."}))
    html = web.browser.request("GET", page()).body.decode()
    assert "Vorschlag aus der Beschreibung – erst Speichern übernimmt ihn." in html
    assert "Alle Teilschritte verwerfen" not in html  # nothing to discard yet
    action, values = forms(web)[0]
    assert [values[f"schritt-s{number}"] for number in (1, 2, 3)] == STEPS
    web.browser.request("POST", action, values)
    web.run()
    assert [item.title for item in current(web).subtasks] == STEPS and current(web).version == 2
    detail = web.browser.request("GET", f"/vorschlag/{mail_id(1)}/{TASK}").body.decode()
    assert "Dieser Dienst kennt keine Unteraufgaben: Die Teilschritte stehen als Liste im Text der Aufgabe." in (
        unescape(detail))
    (_action, _values), (discard, values) = forms(web)
    assert values["verwerfen"] == "1"
    before = current(web)
    web.browser.request("POST", discard, values)
    web.run()
    after = current(web)
    assert after.subtasks == [] and after.version == 3
    assert (after.title, after.description, after.due) == (before.title, before.description, before.due)


# --- 10.5.6: steps a real model run produced that are none ---------------------------------------------------

def test_regression_a_step_that_repeats_the_task_or_only_says_to_do_it_is_none():
    # 21_jimdo_inquiry and K19_two_tasks_sign_return of the evaluation corpus, as the model described them.
    answer = "Anfrage einer Kindergruppe für eine Hofführung im Oktober prüfen und beantworten."
    assert [step.title for step in task_steps.derive(answer).steps] == [
        "Anfrage einer Kindergruppe für eine Hofführung im Oktober prüfen", "Beantworten"]
    assert task_steps.derive(answer, title="Jimdo-Anfrage zur Hofführung beantworten").steps == ()
    assert task_steps.derive("Den Vertrag unterzeichnen und fristgerecht erledigen.",
                             title="Mietvertrag unterschreiben").steps == ()
    assert [step.title for step in task_steps.derive("Sign the form and return it on time.").steps] == [
        "Sign the form", "Return it on time"]
    assert task_steps.derive("Sign the form and complete it on time.").steps == ()
    # Real steps stay, and so do the items of a list.
    assert titles(f"Bitte {SENTENCE}.") == STEPS
    assert [step.title for step in task_steps.derive(f"Bitte {SENTENCE}.", title="Formular abgeben").steps] == STEPS
    assert [step.title for step in task_steps.derive("- Beantworten\n- Erledigen", title="Beantworten").steps] == [
        "Beantworten", "Erledigen"]


def test_regression_the_analysis_and_the_editor_leave_out_such_steps():
    answer = "Anfrage prüfen und beantworten."
    proposals = builder().build([task(title="Anfrage beantworten", description=answer)], [])
    assert proposals[0].subtasks == []
    assert builder().build([task(title="Anmeldung", description=answer)], [])[0].subtasks != []
