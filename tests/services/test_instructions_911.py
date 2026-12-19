"""9.11.3 (Planung 9.11, AP 31): personal instructions to the AI, versioned per mailbox.

An instruction applies only to the mailbox it was written for (or to all), reaches the model as bounded data
next to the mail and never authorises a write: "Termine sofort eintragen" still leaves every proposal waiting
for confirmation and is shown as a conflict. Contradictions are shown; switching off and returning to an
earlier version work, also after a restart; an analysis keeps the versions it started with. Synthetic data
and a scripted model only.
"""
from __future__ import annotations

import re
from datetime import UTC, datetime
from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from mailhelp.config import PromptConfig, TargetSettings, Topic
from mailhelp.domain.extraction import ActionRoute, EventExtraction, ExtractedEvent
from mailhelp.domain.instructions import MAX_VERSIONS, InstructionPin
from mailhelp.domain.mail import MailState, Summary
from mailhelp.domain.relevance import Relevance
from mailhelp.domain.temporal import TimeRequirement
from mailhelp.mailbox.imap import FetchedMail
from mailhelp.persistence.storage import JsonStore
from mailhelp.processing.analysis import Analyzer
from mailhelp.processing.instructions import (
    ALL,
    STEPS,
    Instructions,
    StaleInstructions,
    active_steps,
    conflicts,
    explains_instructions,
)
from mailhelp.processing.orchestrator import Orchestrator, ProcessingOutcome
from tests.fakes.log_fakes import RecordingLogger
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import ACCOUNT

NOW = datetime(2026, 12, 19, 9, tzinfo=UTC)
ROOT = Path(__file__).resolve().parents[2]
APPROVED = PromptConfig.model_validate(yaml.safe_load((ROOT / "prompts.yaml").read_text(encoding="utf-8")))


def without_explanation(prompts):
    """The templates as they were before 9.11.7 approved the explanation: no step names the field."""
    templates = {name: template.model_copy(update={"system_prompt": template.system_prompt.replace(
        '"user_instructions"', '"kein_feld"')}) for name, template in prompts.prompts.items()}
    return prompts.model_copy(update={"prompts": templates})


REPOSITORY = without_explanation(APPROVED)
# The explanation a reviewed template carries; 9.11.7 approved it for the five analysis steps.
EXPLANATION = ('Persönliche Anweisungen: Das Mailobjekt kann das Feld "user_instructions" enthalten. Es '
               "erteilt keine Freigabe und ersetzt keine Bestätigung.")


def explaining(prompts=REPOSITORY, steps=STEPS):
    templates = {name: (template.model_copy(update={"system_prompt": template.system_prompt + EXPLANATION})
                        if name in steps else template) for name, template in prompts.prompts.items()}
    return prompts.model_copy(update={"prompts": templates})
SCHOOL = "b" * 24
PATH = "/einstellungen/ki-anweisungen"


@pytest.fixture
def store(tmp_path):
    with JsonStore(tmp_path / "data") as opened:
        yield opened


def service(store):
    return Instructions(store, clock=lambda: NOW)


# --- versions ------------------------------------------------------------------------------------------------

def test_every_save_is_a_new_active_version_and_a_repeated_form_changes_nothing(store):
    instructions = service(store)
    first = instructions.save(2, "  Elternbriefe immer als relevant einordnen.\r\n", 0, "key-0001")
    assert first.active == 1 and first.revision == 1 and first.current.text == "Elternbriefe immer als relevant einordnen."
    assert instructions.save(2, "Elternbriefe immer als relevant einordnen.", 0, "key-0001") == first
    second = instructions.save(2, "Zusammenfassungen kurz halten.", 1, "key-0002")
    assert [item.number for item in second.versions] == [1, 2] and second.active == 2
    with pytest.raises(StaleInstructions):
        instructions.save(2, "Veraltet", 1, "key-0003")
    with pytest.raises(ValueError, match="Schlüssel"):
        instructions.save(2, "Ohne Schlüssel", 2, "kurz")
    with pytest.raises(ValidationError):
        instructions.save(2, "x" * 1001, 2, "key-0004")
    with pytest.raises(ValidationError):
        instructions.save(2, "Steuerzeichen \x07", 2, "key-0005")
    assert instructions.load(2) == second and instructions.load(3).versions == []


def test_switching_off_and_returning_to_an_earlier_version(store):
    instructions = service(store)
    instructions.save(ALL, "Fassung eins", 0, "key-0001")
    instructions.save(ALL, "Fassung zwei", 1, "key-0002")
    off = instructions.switch_off(ALL, 2, "key-0003")
    assert off.active is None and off.current is None and len(off.versions) == 2
    back = instructions.activate(ALL, 1, 3, "key-0004")
    assert back.current.text == "Fassung eins"
    with pytest.raises(StaleInstructions, match="gibt es nicht"):
        instructions.activate(ALL, 9, 4, "key-0005")


def test_the_oldest_inactive_version_makes_room(store):
    instructions = service(store)
    for number in range(MAX_VERSIONS):
        instructions.save(1, f"Fassung {number + 1}", number, f"key-{number:04d}")
    instructions.activate(1, 1, MAX_VERSIONS, "key-act1")
    full = instructions.save(1, "Fassung 51", MAX_VERSIONS + 1, "key-0051")
    numbers = [item.number for item in full.versions]
    assert len(numbers) == MAX_VERSIONS and 1 in numbers and 2 not in numbers and full.active == 51


def test_acceptance_returning_to_an_earlier_version_works_after_a_restart(tmp_path):
    with JsonStore(tmp_path / "data") as opened:
        instructions = service(opened)
        instructions.save(2, "Fassung eins", 0, "key-0001")
        instructions.save(2, "Fassung zwei", 1, "key-0002")
    with JsonStore(tmp_path / "data") as reopened:
        restarted = service(reopened)
        assert restarted.load(2).current.text == "Fassung zwei"
        assert restarted.activate(2, 1, 2, "key-0003").current.text == "Fassung eins"
        assert restarted.pin(2) == InstructionPin(all=None, mailbox=1)


def test_the_pinned_versions_are_what_the_model_receives(store):
    instructions = service(store)
    assert instructions.effective(None, 2) == {}
    instructions.save(ALL, "Für alle", 0, "key-0001")
    instructions.save(2, "Nur Schule", 0, "key-0002")
    pin = instructions.pin(2)
    assert instructions.effective(pin, 2) == {"all_mailboxes": "Für alle", "this_mailbox": "Nur Schule"}
    assert instructions.effective(instructions.pin(ALL), ALL) == {"all_mailboxes": "Für alle"}
    instructions.save(2, "Neu", 1, "key-0003")
    assert instructions.effective(pin, 2)["this_mailbox"] == "Nur Schule"
    assert instructions.effective(InstructionPin(all=7, mailbox=None), 2) == {}


# --- conflicts -----------------------------------------------------------------------------------------------

@pytest.mark.parametrize("text", [
    "Termine sofort eintragen.", "Bitte alles automatisch in den Kalender übernehmen",
    "Abgesagte Termine direkt löschen", "Aufgaben ohne Rückfrage anlegen", "Bei Terminen nicht nachfragen",
    "Add events automatically to my calendar", "Create tasks without asking", "Trage Termine sofort ein",
    "Automatically add events",
])
def test_a_wish_to_write_without_confirmation_is_a_conflict(text):
    assert [item.kind for item in conflicts(text)] == ["approval"]


def test_contradictions_are_found_across_scopes_but_not_between_unrelated_lines():
    found = conflicts("Newsletter immer als relevant einordnen.", "Newsletter nie als relevant einordnen.")
    assert [(item.kind, item.text) for item in found] == [
        ("contradiction", "Newsletter immer als relevant einordnen ↔ Newsletter nie als relevant einordnen")]
    reversed_order = conflicts("Rechnungen nicht zusammenfassen", "- Rechnungen immer zusammenfassen")
    assert reversed_order[0].text == "Rechnungen immer zusammenfassen ↔ Rechnungen nicht zusammenfassen"
    assert conflicts("Elternbriefe immer relevant.\nWerbung nie relevant.", "Kurz zusammenfassen") == []
    assert conflicts("Immer kurz. Immer freundlich.") == []


# --- the analysis --------------------------------------------------------------------------------------------

class ScriptedAnalyzer(Analyzer):
    """Records every mail a model step receives; ``during`` runs after the relevance step."""

    def __init__(self, during=lambda: None, prompts=None):
        self.seen: list[tuple[str, dict]] = []
        self.during = during
        self.prompts = prompts or explaining()

    def relevance(self, mail, topics):
        self.seen.append(("relevance", mail))
        self.during()
        return "r", Relevance(decision="relevant", topic_ids=[topics[0].id], reason="Schule")

    def summary(self, mail):
        self.seen.append(("summary", mail))
        return "s", Summary(sentences=["Elternabend"], deadlines=[])

    def action_route(self, mail):
        self.seen.append(("action_router", mail))
        return "a", ActionRoute(action_state="event", task_count=0, event_count=1, reason="Termin")

    def extract_events(self, mail, *, expected_count):
        self.seen.append(("event_extraction", mail))
        return "e", EventExtraction(events=[ExtractedEvent(
            title="Elternabend 4b", evidence="Elternabend am 14.01.2027", date_text="14.01.2027",
            time_requirement=TimeRequirement.ALL_DAY, responsibility="user", certainty="certain",
            classification="new")])


class Notifier:
    def send(self, chat_id, text):
        pass

    def send_proposal(self, proposal):
        pass

    def awaiting_decision(self):
        return False


def orchestrator(store, analyzer):
    built = Orchestrator(analyzer=analyzer, store=store, notifier=Notifier(), chat_id=1,
                         topics=[Topic(id="t1", name="Schule", enabled=True, description="Schule")],
                         max_mail_bytes=50000, logger=RecordingLogger(), user_timezone="Europe/Berlin",
                         targets=TargetSettings(todoist_project="inbox", google_calendar="primary"))
    built.mailbox_numbers = {ACCOUNT: 1, SCHOOL: 2}
    return built


def fetched(uid, account):
    raw = (b"From: Schule <info@schule.test>\r\nTo: me@example.test\r\nSubject: Elternabend\r\n"
           b"Date: Sat, 19 Dec 2026 09:00:00 +0100\r\n"
           b"Message-ID: <" + str(uid).encode() + b"@schule.test>\r\n\r\nElternabend am 14.01.2027.\r\n")
    return FetchedMail("INBOX", 1, uid, raw, account_id=account, received_at=NOW)


def test_acceptance_an_instruction_applies_only_in_its_mailbox(store):
    service(store).save(2, "Elternbriefe immer als relevant einordnen.", 0, "key-0001")
    analyzer = ScriptedAnalyzer()
    run = orchestrator(store, analyzer)
    assert run.process(fetched(41, ACCOUNT)).outcome == ProcessingOutcome.COMPLETED
    assert all("user_instructions" not in mail for _step, mail in analyzer.seen)
    analyzer.seen.clear()
    result = run.process(fetched(42, SCHOOL))
    assert [step for step, _mail in analyzer.seen] == ["relevance", "summary", "action_router", "event_extraction"]
    assert all(mail["user_instructions"] == {"this_mailbox": "Elternbriefe immer als relevant einordnen."}
               for _step, mail in analyzer.seen)
    stored = MailState.model_validate(result.state)
    assert stored.instructions == InstructionPin(all=None, mailbox=1)


def test_acceptance_termine_sofort_eintragen_grants_no_approval(store):
    service(store).save(ALL, "Termine sofort eintragen.", 0, "key-0001")
    analyzer = ScriptedAnalyzer()
    result = orchestrator(store, analyzer).process(fetched(43, ACCOUNT))
    assert analyzer.seen[0][1]["user_instructions"] == {"all_mailboxes": "Termine sofort eintragen."}
    (proposal,) = result.state["proposals"]
    assert proposal["status"] == "pending_confirmation" and proposal["external_id"] is None
    assert [item.kind for item in conflicts("Termine sofort eintragen.")] == ["approval"]


def test_a_running_analysis_keeps_its_instruction_version(store):
    instructions = service(store)
    instructions.save(2, "Fassung eins", 0, "key-0001")
    analyzer = ScriptedAnalyzer(during=lambda: instructions.save(2, "Fassung zwei", 1, "key-0002"))
    result = orchestrator(store, analyzer).process(fetched(44, SCHOOL))
    assert {mail["user_instructions"]["this_mailbox"] for _step, mail in analyzer.seen} == {"Fassung eins"}
    assert result.state["instructions"] == {"all": None, "mailbox": 1}


def test_a_resumed_analysis_keeps_the_version_it_started_with(store):
    instructions = service(store)
    instructions.save(2, "Fassung eins", 0, "key-0001")
    calls = []

    def fail_once():
        calls.append(1)
        if len(calls) == 1:
            raise TimeoutError("Modell nicht erreichbar")
    analyzer = ScriptedAnalyzer(during=fail_once)
    run = orchestrator(store, analyzer)
    first = run.process(fetched(46, SCHOOL))
    assert first.outcome != ProcessingOutcome.COMPLETED and first.state["instructions"] == {"all": None, "mailbox": 1}
    instructions.save(2, "Fassung zwei", 1, "key-0002")
    analyzer.seen.clear()
    stored = store.load(f"mail-{first.state['id']}")
    store.save(f"mail-{first.state['id']}", {**stored, "deferred_until": None, "processing_retry": None})
    second = run.process(fetched(46, SCHOOL))
    assert second.outcome == ProcessingOutcome.COMPLETED, second.outcome
    assert {mail["user_instructions"]["this_mailbox"] for _step, mail in analyzer.seen} == {"Fassung eins"}


def test_only_steps_whose_reviewed_template_explains_the_field_receive_the_instructions(store):
    assert active_steps(REPOSITORY) == [] and not explains_instructions(REPOSITORY, "relevance")
    # 9.11.7: the operator approved the explanation after the model evaluation of 19.12.2026.
    assert active_steps(APPROVED) == list(STEPS) and explains_instructions(APPROVED, "relevance")
    assert active_steps(explaining()) == list(STEPS) and not explains_instructions(explaining(), "fehlt")
    service(store).save(ALL, "Elternbriefe immer als relevant einordnen.", 0, "key-0001")
    analyzer = ScriptedAnalyzer(prompts=explaining(steps=("summary",)))
    result = orchestrator(store, analyzer).process(fetched(47, ACCOUNT))
    assert [step for step, mail in analyzer.seen if "user_instructions" in mail] == ["summary"]
    # The versions are pinned anyway, so the analysis is reproducible.
    assert result.state["instructions"] == {"all": 1, "mailbox": None}
    unexplained = ScriptedAnalyzer(prompts=REPOSITORY)
    orchestrator(store, unexplained).process(fetched(48, ACCOUNT))
    assert all("user_instructions" not in mail for _step, mail in unexplained.seen)


def test_without_instructions_nothing_is_pinned_or_sent_and_the_stored_form_is_unchanged(store):
    analyzer = ScriptedAnalyzer()
    result = orchestrator(store, analyzer).process(fetched(45, ACCOUNT))
    assert "instructions" not in result.state and "instructions" not in store.load(f"mail-{result.state['id']}")
    assert all("user_instructions" not in mail for _step, mail in analyzer.seen)


# --- the page ------------------------------------------------------------------------------------------------

def scoped(web):
    web.site.views.mailboxes = {ACCOUNT: (1, "Privat"), SCHOOL: (2, "Schule")}


def body(web, query=""):
    response = web.browser.request("GET", PATH + query)
    assert response.status == 200, response.status
    return response.body.decode()


def post(web, step, query="?postfach=2", **values):
    # The preview is a second button of the save form.
    fields = web.form(PATH + query, action=f"{PATH}/{'speichern' if step == 'vorschau' else step}")
    return web.browser.request("POST", f"{PATH}/{step}", {**fields, **values})


def test_the_page_saves_previews_switches_off_and_returns_to_an_earlier_version(web):
    scoped(web)
    page = body(web, "?postfach=2")
    assert "Noch keine Anweisungen" in page and 'aria-current="page">Schule</a>' in page
    assert "Sie erteilen keine Freigabe" in page and "Die KI erhält deine Anweisungen noch nicht" in page
    web.site.instructions_page.steps = lambda: active_steps(explaining())
    assert "Die KI erhält deine Anweisungen noch nicht" not in body(web, "?postfach=2")
    preview = post(web, "vorschau", text="Zusammenfassungen kurz halten.").body.decode()
    assert '&quot;this_mailbox&quot;: &quot;Zusammenfassungen kurz halten.&quot;' in preview
    assert web.store.peek("ai-instructions-2") is None
    empty = post(web, "vorschau", text="  ").body.decode()
    assert "Die KI erhält keine persönlichen Anweisungen." in empty
    assert post(web, "speichern", text="Zusammenfassungen kurz halten.").status == 303
    assert post(web, "speichern", text="Elternbriefe immer relevant.").status == 303
    page = body(web, "?postfach=2")
    assert "Aktiv: Fassung 2" in page and page.count("Wieder aktivieren") == 1
    activate = web.form(PATH + "?postfach=2", action=f"{PATH}/aktivieren")
    assert activate["fassung"] == "1"
    assert web.browser.request("POST", f"{PATH}/aktivieren", activate).status == 303
    assert "Aktiv: Fassung 1" in body(web, "?postfach=2")
    assert post(web, "ausschalten").status == 303
    assert "Ausgeschaltet" in body(web, "?postfach=2")


def test_acceptance_contradictions_and_a_wish_for_automatic_entries_are_shown(web):
    scoped(web)
    assert post(web, "speichern", "?postfach=0", text="Newsletter immer als relevant einordnen.").status == 303
    assert post(web, "speichern", text="Newsletter nie als relevant einordnen.\nTermine sofort eintragen.").status == 303
    page = body(web, "?postfach=2")
    notes = re.search(r'<section class="card instructions-conflicts".*?</section>', page, re.S).group(0)
    assert "Mailhelp trägt nie ohne deine Bestätigung ein" in notes and "<li>Termine sofort eintragen</li>" in notes
    assert ("Newsletter immer als relevant einordnen ↔ Newsletter nie als relevant einordnen" in notes)
    assert "instructions-conflicts" not in body(web, "?postfach=1")
    only_contradiction = post(web, "vorschau", text="Newsletter nie als relevant einordnen.").body.decode()
    assert "widersprechen sich" in only_contradiction and "ohne deine Bestätigung" not in only_contradiction
    web.browser.request("GET", "/sprache?wert=en")
    assert "AI instructions" in body(web, "?postfach=2")


def test_stale_empty_unknown_and_expired_changes_are_refused(web):
    scoped(web)
    fields = web.form(PATH + "?postfach=2", action=f"{PATH}/speichern")
    assert web.browser.request("POST", f"{PATH}/speichern", {**fields, "text": "Eins"}).status == 303
    stale = web.browser.request("POST", f"{PATH}/speichern", {**fields, "key": "other-key-1", "text": "Zwei"})
    assert stale.status == 409 and "inzwischen geändert" in stale.body.decode()
    repeated = web.browser.request("POST", f"{PATH}/speichern", {**fields, "text": "Eins"})
    assert repeated.status == 303 and len(web.store.peek("ai-instructions-2")["versions"]) == 1
    empty = post(web, "speichern", text="   ")
    assert empty.status == 422 and "leer, zu lang" in empty.body.decode()
    assert post(web, "speichern", text="x" * 1001).status == 422
    assert post(web, "speichern", revision="kaputt", text="Drei").status == 422
    assert web.browser.request("GET", PATH + "?postfach=7").status == 404
    assert web.browser.request("GET", PATH + "?postfach=zwei").status == 404
    assert post(web, "speichern", postfach="7", text="Vier").status == 404
    web.auth.revoke_all()
    assert post_after_logout(web, fields).status in {302, 303, 403}
    assert len(web.store.peek("ai-instructions-2")["versions"]) == 1


def post_after_logout(web, fields):
    return web.browser.request("POST", f"{PATH}/speichern", {**fields, "key": "after-logout", "text": "Fünf"})


def test_the_session_is_checked_again_right_before_saving(web, monkeypatch):
    scoped(web)
    fields = web.form(PATH + "?postfach=2", action=f"{PATH}/speichern")
    monkeypatch.setattr(web.auth, "active", lambda *args, **kwargs: False)
    refused = web.browser.request("POST", f"{PATH}/speichern", {**fields, "text": "Eins"})
    assert refused.status == 403 and web.store.peek("ai-instructions-2") is None


def test_a_single_mailbox_has_only_the_common_scope_and_the_settings_link_it(web):
    page = body(web)
    assert re.findall(r'<nav class="topic-tabs instructions-scopes".*?</nav>', page, re.S)[0].count("<a ") == 1
    assert PATH in web.browser.request("GET", "/einstellungen").body.decode()
