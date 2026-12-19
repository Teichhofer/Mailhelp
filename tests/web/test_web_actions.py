"""Writing actions through the web: forms, command queue, results and Telegram consistency."""
from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from mailhelp.domain.processing import ProposalClarificationState, ProposalRevisionStatus, TelegramDialogState
from mailhelp.domain.proposal import ActionLedger, ActionLedgerEntry, Proposal, ProposalStatus
from mailhelp.persistence.ledger import ActionLedgerService
from mailhelp.review.commands import CommandKind
from mailhelp.review.inbox import MAX_QUEUED, CommandStatus
from mailhelp.review.views import ReviewViews
from mailhelp.telegram.dialog import STALE_BUTTON
from mailhelp.web.actions import proposal_actions
from tests.fakes.shared_telegram_dialog import RelevanceHandler, callback
from tests.fakes.shared_web_actions import Web as Web
from tests.fakes.shared_web_actions import web as web
from tests.fakes.shared_web_auth import Browser, code_from
from tests.fakes.web_routes import action_id, progress_link
from tests.scenarios.web_scenario import mail_id, proposal, save_mail

MAIL1 = mail_id(1)






def test_confirm_in_the_web_writes_once_and_reports_progress(web):
    fields = web.form("/", kind="confirm", proposal_id="elternabend")
    assert fields["version"] == "1" and len(fields["key"]) == 32
    response = web.submit(fields)
    location = response.headers["Location"]
    assert response.status == 303 and location.startswith("/?aktion=")
    assert location.endswith(f"#v-{MAIL1}-elternabend")
    running = web.browser.request("GET", progress_link(location)).body.decode()
    assert '<meta http-equiv="refresh" content="1">' in running and "Wird ausgeführt" in running
    web.run()
    # Done: back to the overview at the card, which shows the result exactly once (4.4).
    done = web.browser.request("GET", progress_link(location))
    entry_id = action_id(location)
    assert done.status == 303
    assert done.headers["Location"] == f"/?ergebnis={entry_id}#v-{MAIL1}-elternabend"
    overview = web.browser.request("GET", done.headers["Location"]).body.decode()
    assert overview.count('<p class="notice notice-ok" role="status">Angelegt.</p>') == 1
    assert web.writer.created == 1
    assert web.store.load(f"proposal-{MAIL1}-elternabend")["status"] == "created"
    assert any("✅ Angelegt im Kalender" in text for _, text, _ in web.telegram.sent)


def test_a_browser_retry_with_the_same_key_never_writes_twice(web):
    """Regression: a timeout followed by a resend must not create a second entry."""
    fields = web.form("/", kind="confirm", proposal_id="formular")
    first = web.submit(fields, accept="application/json")
    assert first.status == 202 and json.loads(first.body)["status"] == "queued"
    second = web.submit(fields, accept="application/json")
    assert json.loads(second.body)["id"] == json.loads(first.body)["id"]
    web.run()
    third = web.submit(fields)
    # The proposal is decided now; the retry is answered from the queue or as stale.
    assert third.status in {303, 409}
    web.run()
    assert web.writer.created == 1


def test_simultaneous_confirmation_in_telegram_and_web_writes_once(web):
    """Regression: the same version confirmed through both channels has one effect."""
    location = web.submit(web.form("/", kind="confirm", proposal_id="elternabend")).headers["Location"]
    item = Proposal.model_validate(web.store.load(f"proposal-{MAIL1}-elternabend"))
    token = web.dialog.presenter.present(item).reply_markup["inline_keyboard"][0][0]["callback_data"]
    web.telegram.updates = [callback(1, token)]
    web.run()
    # Queued Web commands now run first; the Telegram button then sees a stale version.
    assert web.writer.created == 1
    result = web.commands.get(action_id(location)).result
    assert result.status.value == "written"
    back = web.browser.request("GET", progress_link(location)).headers["Location"]
    assert "notice-ok" in web.browser.request("GET", back).body.decode()
    assert web.telegram.sent[-1][1] == STALE_BUTTON


def test_a_telegram_button_after_a_web_decision_is_reported_as_stale(web):
    item = Proposal.model_validate(web.store.load(f"proposal-{MAIL1}-formular"))
    token = web.dialog.presenter.present(item).reply_markup["inline_keyboard"][0][0]["callback_data"]
    web.submit(web.form("/", kind="reject", proposal_id="formular"))
    web.run()
    assert web.telegram.sent[-1][1] == "🌐 Im Web: Vorschlag verworfen."
    web.telegram.updates = [callback(2, token)]
    web.run()
    assert web.telegram.sent[-1][1] == STALE_BUTTON and web.telegram.removed
    assert web.writer.created == 0


def test_an_answer_in_the_web_creates_a_version_that_needs_confirmation(web):
    fields = web.form("/", kind="answer", proposal_id="zahnarzt")
    web.submit({**fields, "text": "10 Uhr"})
    web.run()
    # The start is known now; the end is asked next.
    follow_up = web.store.load(f"proposal-{mail_id(2)}-zahnarzt")
    assert follow_up["open_questions"] == ["Wann endet der Termin?"]
    web.submit({**web.form("/", kind="answer", proposal_id="zahnarzt"), "text": "10:30"})
    web.run()
    current = web.store.load(f"proposal-{mail_id(2)}-zahnarzt")
    assert (current["version"], current["status"]) == (3, "pending_confirmation")
    assert web.writer.created == 0
    # The old version is stale; the new one has its own confirm button.
    stale = web.submit({**web.form("/", kind="reject", proposal_id="zahnarzt"), "version": "1"})
    assert stale.status == 409 and "Version 3" in stale.body.decode()
    web.submit(web.form("/", kind="confirm", proposal_id="zahnarzt"))
    web.run()
    assert web.writer.versions == [3]


def test_yes_no_quick_answers_and_relevance(web):
    yes = web.form("/", kind="answer", proposal_id="fest", text="ja")
    assert web.form("/", kind="answer", proposal_id="fest", text="nein")
    web.submit(yes)
    relevance = web.form("/", kind="relevance", decision="irrelevant")
    web.dialog.relevance_handler = type("H", (), {
        "resolve_relevance": lambda self, *args: RelevanceHandler(web.store).resolve_relevance(*args),
        "resume_mail": lambda self, state: None})()
    relevance_result = web.submit(relevance)
    web.run()
    assert web.store.load(f"proposal-{mail_id(3)}-fest")["version"] == 2
    assert web.store.load(f"mail-{mail_id(7)}")["relevance_dialog"]["decision"] == "irrelevant"
    assert "🌐 Im Web: Mail als irrelevant eingestuft." in [text for _, text, _ in web.telegram.sent]
    again = web.submit(relevance)
    assert again.status == 303 and again.headers["Location"] == relevance_result.headers["Location"]
    entry = web.commands.get(action_id(again.headers["Location"]))
    assert entry.result.message == "Mail als irrelevant eingestuft."


def test_duplicate_confirmation_is_offered_on_the_result_page(web):
    earlier = proposal(9, "alt", title="Einverständniserklärung Klassenfahrt zurückgeben",
                       due="2026-10-17", evidence="Bitte die Erklärung bis Freitag, 17.10., zurückgeben.")
    web.store.save("action-ledger", ActionLedger(entries=[ActionLedgerEntry(
        action_key=ActionLedgerService.action_key(earlier.model_copy(update={"source_mail_id": MAIL1, "id": "formular"})),
        action_key_version=2, mail_id=mail_id(9), proposal_id="alt", proposal_version=1, kind="task",
        title=earlier.title, target="Inbox")]).model_dump(mode="json"))
    location = web.submit(web.form("/", kind="confirm", proposal_id="formular")).headers["Location"]
    web.run()
    page = web.browser.request("GET", progress_link(location)).body.decode()
    assert "bereits früher angelegt" in page and "Erneut anlegen" in page
    web.submit(web.form(progress_link(location), kind="confirm_duplicate"))
    web.run()
    assert web.writer.created == 1


def test_change_request_cancel_and_card_variants(web):
    fields = web.form("/", kind="answer", proposal_id="formular")
    assert "Ändern</summary>" in web.browser.request("GET", "/").body.decode()
    web.store.save("telegram-dialog", TelegramDialogState(
        mail_id=MAIL1, proposal_id="formular", version=1).model_dump(mode="json"))
    cancel = web.form("/", kind="cancel", proposal_id="formular")
    web.submit(cancel)
    web.run()
    assert web.store.load("telegram-dialog")["proposal_id"] is None
    assert fields["version"] == "1"
    detail = web.browser.request("GET", f"/vorschlag/{MAIL1}/formular").body.decode()
    assert 'action="/aktion"' in detail


def test_saved_and_paused_answers_show_no_buttons(web):
    views = {view.proposal_id: view for view in ReviewViews(web.store, "UTC").overview().open}
    render = proposal_actions("csrf")
    saved = views["zahnarzt"].__class__(**{**views["zahnarzt"].__dict__, "answer_saved": True})
    paused = views["zahnarzt"].__class__(**{**views["zahnarzt"].__dict__, "paused": True})
    closed = views["zahnarzt"].__class__(**{**views["zahnarzt"].__dict__, "actions": frozenset()})
    assert "Antwort gespeichert" in render(saved) and "<form" not in render(saved)
    assert "pausiert" in render(paused) and render(closed) == ""


@pytest.mark.parametrize("change", [
    {"kind": "unbekannt"}, {"version": "x"}, {"key": "kurz"}, {"mail_id": "zz"},
    {"kind": "answer", "text": ""},
])
def test_invalid_actions_are_refused(web, change):
    fields = web.form("/", kind="confirm", proposal_id="elternabend")
    response = web.submit({**fields, **change})
    assert response.status == 422
    assert web.submit({**fields, **change}, accept="application/json").status == 422


def test_stale_json_conflicts_and_a_full_queue(web, monkeypatch):
    fields = web.form("/", kind="confirm", proposal_id="elternabend")
    # A lagging publication cannot refuse a newer or previously unknown version.
    stale = web.submit({**fields, "version": "7", "key": "key-newer-version"}, accept="application/json")
    assert stale.status == 202
    missing = web.submit({**fields, "proposal_id": "weg", "key": "key-missing-proposal"})
    assert missing.status == 303
    web.run()
    assert web.commands.get(json.loads(stale.body)["id"]).result.status.value == "stale"
    web.submit(fields)
    conflict = web.submit({**fields, "kind": "reject"})
    assert conflict.status == 422 and "anderen Angaben" in conflict.body.decode()
    monkeypatch.setattr("mailhelp.review.inbox.MAX_QUEUED", 1)
    full = web.submit(web.form("/", kind="reject", proposal_id="formular"))
    assert full.status == 503


def test_progress_is_private_to_the_session_and_available_as_json(web):
    location = web.submit(web.form("/", kind="reject", proposal_id="formular")).headers["Location"]
    status = json.loads(web.browser.request("GET", progress_link(location), accept="application/json").body)
    assert status["status"] == "queued" and status["result"] is None
    web.run()
    status = json.loads(web.browser.request("GET", progress_link(location), accept="application/json").body)
    assert status["result"]["status"] == "done"
    other = Browser(web.app)
    csrf = other.csrf()
    other.request("POST", "/anmelden/code", {"csrf": csrf})
    messages = []
    web.auth.notify = messages.append
    other.request("POST", "/anmelden/code", {"csrf": csrf})
    other.request("POST", "/anmelden", {"csrf": csrf, "code": code_from(messages)})
    assert other.request("GET", progress_link(location)).status == 404
    assert web.browser.request("GET", "/aktion/" + "0" * 32).status == 404


def test_rejected_and_failed_results_and_a_revoked_session(web):
    location = web.submit(web.form("/", kind="reject", proposal_id="formular")).headers["Location"]
    web.auth.revoke_all()
    web.run()
    entry = web.commands.get(action_id(location))
    assert entry.status == CommandStatus.REJECTED and entry.result.status.value == "unauthorized"
    assert web.store.load(f"proposal-{MAIL1}-formular")["status"] == "pending_confirmation"


def test_a_failing_telegram_notice_does_not_affect_the_result(web, monkeypatch):
    location = web.submit(web.form("/", kind="reject", proposal_id="formular")).headers["Location"]

    def down(*_args, **_kwargs):
        raise RuntimeError("telegram down")

    monkeypatch.setattr(web.telegram, "send", down)
    web.run()
    assert web.commands.get(action_id(location)).status == CommandStatus.DONE
    assert any(args[2] == "web_notice_failed" for args, _ in web.dialog.logger.events)


def test_paused_revision_offers_no_action(web):
    web.store.save(f"clarification-{mail_id(2)}-zahnarzt-v1", ProposalClarificationState(
        mail_id=mail_id(2), proposal_id="zahnarzt", version=1, question="Wann beginnt der Termin?",
        authorized_answer="10", answer_status="valid", question_status="answered",
        normalized_answer="10", interpretation_status="completed",
        proposal_revision_status=ProposalRevisionStatus.PAUSED).model_dump(mode="json"))
    html = web.browser.request("GET", f"/vorschlag/{mail_id(2)}/zahnarzt").body.decode()
    assert "pausiert" in html and 'value="answer"' not in html
    assert MAX_QUEUED == 50 and CommandKind.ANSWER.value == "answer"
    save_mail(web.store, 20, "x <x@x.test>", "x", [])


def test_a_failed_duplicate_check_can_be_repeated_from_the_card(web):
    """Regression: after a failed duplicate check the web offered no way to retry, so it could not be confirmed."""
    question = "Dublettenprüfung nicht verfügbar; vor einer Anlage erneut prüfen."
    current = Proposal.model_validate(web.store.load(f"proposal-{MAIL1}-elternabend"))
    web.dialog.persist(current.model_copy(update={"duplicate_check_failed": True, "status": ProposalStatus.NEEDS_CLARIFICATION,
                                                  "open_questions": [question]}))
    web.site.refresh_overview()
    page = web.browser.request("GET", "/").body.decode()
    assert "Dublettenprüfung wiederholen" in page
    assert web.form("/", kind="confirm", proposal_id="formular")
    with pytest.raises(IndexError):
        web.form("/", kind="confirm", proposal_id="elternabend")
    with pytest.raises(IndexError):
        web.form("/", kind="recheck_proposal", proposal_id="formular")
    checked = []
    web.dialog.decision_service.precheck = SimpleNamespace(check_proposal=lambda p, mail_context=None: checked.append(p) or p)
    web.submit(web.form(f"/vorschlag/{MAIL1}/elternabend", kind="recheck_proposal", proposal_id="elternabend"))
    web.run()
    rechecked = web.store.load(f"proposal-{MAIL1}-elternabend")
    assert len(checked) == 1 and not checked[0].duplicate_check_failed and question not in checked[0].open_questions
    assert (rechecked["version"], rechecked["status"], rechecked["duplicate_check_failed"]) == (
        2, "pending_confirmation", False)
    assert web.form("/", kind="confirm", proposal_id="elternabend")["version"] == "2"
    assert web.writer.created == 0


def test_decision_help_renders_short_sentences_per_button(web):
    page = web.browser.request("GET", "/").body.decode()
    assert '<details class="decision-help"><summary>Was bedeuten diese Entscheidungen?</summary>' in page
    assert "<p><strong>Verwerfen</strong>: Lehnt diesen Vorschlag ab; es wird nichts angelegt.</p>" in page
    assert "<p><strong>Schon erledigt</strong>: Relevant, aber bereits erledigt; es wird kein neuer Eintrag angelegt.</p>" in page
    assert "Diese Entscheidungen können später ausdrücklich" not in page
