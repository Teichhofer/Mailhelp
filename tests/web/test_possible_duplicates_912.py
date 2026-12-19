"""9.12.1 (Planung 9.12, AP 44): a possible match in the calendar is decided by the user.

The card names the entry and every reason. Confirming asks first, on the web page and in Telegram; only
„Trotzdem anlegen“ creates the event (bound to this version), „Schon im Kalender“ records it without any write.
A possible match found only at confirmation makes a new version; one found with the mail stays. Synthetic data.
"""
from __future__ import annotations

from types import SimpleNamespace

import pytest

from mailhelp.domain.proposal import DuplicateMatchInfo, DuplicateSource, Proposal, ProposalStatus
from mailhelp.i18n import Locale, use_locale
from mailhelp.review.cards import card_content
from mailhelp.review.errors import StaleCommand
from mailhelp.telegram.callbacks import Decision, DecisionAction
from mailhelp.telegram.formatting import format_proposal
from tests.fakes.shared_telegram_dialog import callback
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.fakes.web_routes import progress_link
from tests.scenarios.web_scenario import mail_id

MAIL = mail_id(1)
REASONS = "Möglicherweise schon im Kalender – bitte selbst entscheiden.\nähnlicher Titel\ngleiche Uhrzeit"


def possible(score=0.5, details=REASONS) -> DuplicateMatchInfo:
    return DuplicateMatchInfo(source=DuplicateSource.GOOGLE_CALENDAR, external_id="existing",
                              external_link="https://calendar.example/existing", matched_title="Elternabend 4b",
                              similarity_score=score, details=details)


def mark(web, match=None) -> Proposal:
    current = web.dialog.repository.load_current(MAIL, "elternabend")
    marked = current.model_copy(update={"duplicate_match": match or possible()})
    web.store.save(f"proposal-{MAIL}-elternabend", marked.model_dump(mode="json"))
    web.store.save(f"proposal-{MAIL}-elternabend-v1", marked.model_dump(mode="json"))
    return marked


def confirm(web) -> str:
    location = web.submit(web.form("/", kind="confirm", proposal_id="elternabend")).headers["Location"]
    web.run()
    return location


def test_acceptance_the_card_names_the_entry_and_every_reason(web):
    mark(web)
    page = web.browser.request("GET", f"/vorschlag/{MAIL}/elternabend").body.decode()
    assert ("„Elternabend 4b“ – Möglicherweise schon im Kalender – bitte selbst entscheiden. · ähnlicher Titel · "
            "gleiche Uhrzeit") in page
    web.browser.cookies["mailhelp_lang"] = "en"
    page = web.browser.request("GET", f"/vorschlag/{MAIL}/elternabend").body.decode()
    assert "Possibly already in the calendar – please decide yourself. · similar title · same time" in page


def test_acceptance_confirming_asks_and_create_anyway_writes_exactly_this_version(web):
    mark(web)
    location = confirm(web)
    assert web.writer.created == 0
    page = web.browser.request("GET", progress_link(location)).body.decode()
    assert "„Elternabend Klasse 4b“ steht möglicherweise schon im Kalender." in page
    assert "Trotzdem anlegen" in page and "Schon im Kalender" in page and "Erneut anlegen" not in page
    _chat, text, markup = web.telegram.sent[-1]
    assert text.splitlines() == ["Möglicherweise schon im Kalender: „Elternabend 4b“.", "– ähnlicher Titel",
                                 "– gleiche Uhrzeit", "Soll der Termin trotzdem neu angelegt werden?"]
    assert [button["text"] for button in markup["inline_keyboard"][0]] == ["Trotzdem anlegen", "Schon im Kalender"]
    # The open overview offers the same choice.
    assert "Trotzdem anlegen" in web.browser.request("GET", "/").body.decode()
    web.submit(web.form(progress_link(location), kind="confirm_duplicate"))
    web.run()
    created = web.dialog.repository.load_current(MAIL, "elternabend")
    assert web.writer.created == 1 and created.explicit_duplicate_create_confirmed_version == created.version


def test_acceptance_already_in_the_calendar_writes_nothing(web):
    mark(web)
    location = confirm(web)
    web.submit(web.form(progress_link(location), kind="already_done"))
    web.run()
    current = web.dialog.repository.load_current(MAIL, "elternabend")
    assert current.status == ProposalStatus.REJECTED and current.resolution == "already_done"
    assert web.writer.created == 0


def test_the_telegram_buttons_decide_the_same_way(web):
    mark(web)
    confirm(web)
    create = web.telegram.sent[-1][2]["inline_keyboard"][0][0]["callback_data"]
    web.telegram.updates = [callback(1, create)]
    web.run()
    assert web.writer.created == 1


def test_a_definite_earlier_creation_keeps_its_own_question(web):
    """Without a likeness score the match is not a possible one: no question of this kind."""
    mark(web, possible(score=None, details="Bereits im Kalender eingetragen (Google Kalender)"))
    confirm(web)
    assert web.writer.created == 1


def test_a_possible_match_found_only_at_confirmation_makes_a_new_version(web):
    current = web.dialog.repository.load_current(MAIL, "elternabend")
    web.dialog.decision_service.precheck = SimpleNamespace(
        check_proposal=lambda item: item.model_copy(update={"duplicate_match": possible()}))
    decision = Decision(mail_id=MAIL, proposal_id="elternabend", version=current.version,
                        action=DecisionAction.CONFIRM)
    with pytest.raises(StaleCommand, match="Dublettenprüfung"):
        web.dialog.decision_service.decide(decision, 1, 2)
    revised = web.dialog.repository.load_current(MAIL, "elternabend")
    assert revised.version == current.version + 1 and revised.duplicate_match.similarity_score == 0.5
    assert web.writer.created == 0


def test_a_possible_match_found_with_the_mail_stays_when_the_check_without_it_no_longer_sees_it(web):
    marked = mark(web)
    web.dialog.decision_service.precheck = SimpleNamespace(
        check_proposal=lambda item: item.model_copy(update={"duplicate_match": None}))
    decision = Decision(mail_id=MAIL, proposal_id="elternabend", version=marked.version,
                        action=DecisionAction.CONFIRM)
    status, _text = web.dialog.decision_service.decide_with_status(decision, 1, 2)
    assert status == "needs_duplicate_confirmation" and web.writer.created == 0


def test_create_anyway_without_any_match_is_stale(web):
    current = web.dialog.repository.load_current(MAIL, "elternabend")
    decision = Decision(mail_id=MAIL, proposal_id="elternabend", version=current.version,
                        action=DecisionAction.CONFIRM_DUPLICATE)
    with pytest.raises(StaleCommand, match="veraltet"):
        web.dialog.decision_service.decide(decision, 1, 2)


def test_telegram_card_and_reminder_of_a_possible_match(web):
    marked = mark(web)
    text = format_proposal(marked, "Europe/Berlin")
    assert "🔁 Möglicherweise schon im Kalender: „Elternabend 4b“\n- ähnlicher Titel\n- gleiche Uhrzeit" in text
    with use_locale(Locale.EN):
        assert "- similar title\n- same time" in format_proposal(marked, "Europe/Berlin")
    # Created anyway, the reminder applies; a definite duplicate is skipped.
    assert "übersprungen" not in (card_content(marked, "Europe/Berlin").reminder or "")
    definite = marked.model_copy(update={"duplicate_match": possible(score=None)})
    assert card_content(definite, "Europe/Berlin").reminder != card_content(marked, "Europe/Berlin").reminder


@pytest.mark.parametrize("stored", [True, False])
def test_a_recheck_compares_again_with_the_mail(web, stored):
    current = web.dialog.repository.load_current(MAIL, "elternabend")
    failed = current.model_copy(update={"duplicate_check_failed": True, "status": ProposalStatus.NEEDS_CLARIFICATION,
                                        "open_questions": ["Dublettenprüfung nicht verfügbar; vor einer Anlage "
                                                           "erneut prüfen."]})
    web.dialog.persist(failed)
    form = web.form(f"/vorschlag/{MAIL}/elternabend", kind="recheck_proposal", proposal_id="elternabend")
    if not stored:
        web.store.delete(f"mail-{MAIL}")
    contexts = []
    web.dialog.decision_service.precheck = SimpleNamespace(
        check_proposal=lambda item, mail_context=None: contexts.append(mail_context) or item)
    web.submit(form)
    web.run()
    assert len(contexts) == 1 and (contexts[0]["headers"]["from"] if stored else contexts[0] is None)
