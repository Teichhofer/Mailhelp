"""9.10.9 (Planung 9.10, AP 21): edit a proposal on its card in real browsers (desktop and iPhone).

On the phone the card in the list has the editor, on the desktop the detail pane next to the list. Saving shows the
new version to confirm separately and writes nothing; a change from Telegram while a draft is open neither
overwrites the draft nor is overwritten by it: saving shows the conflict. Synthetic data only.
"""
from __future__ import annotations

from playwright.sync_api import expect

from checks import audit
from conftest import item, sign_in
from mailhelp.review.commands import CommandKind, CommandSource, ReviewCommand
from mailhelp.review.editing import ProposalEditPatch
from tests.scenarios.web_scenario import mail_id

ELTERNABEND = f"#v-{mail_id(1)}-elternabend"


def editor(page):
    card = item(page, ELTERNABEND)
    card.get_by_text("Bearbeiten", exact=True).click()
    return card


def test_edit_on_the_card_saves_a_new_version_without_writing(page, mailhelp):
    sign_in(page, mailhelp)
    card = editor(page)
    expect(card.get_by_label("Uhrzeit")).to_have_value("19:00")
    assert audit(page, "schnell-bearbeiten-" + page.device, page.mobile) == []
    card.get_by_label("Titel").fill("Elternabend 4b (verschoben)")
    card.get_by_label("Datum").fill("2026-10-22")
    card.get_by_label("Uhrzeit").fill("18:30")
    card.get_by_role("button", name="Änderung speichern").click()
    expect(page.locator("[data-command-result] .notice:visible")
           .filter(has_text="Neue Version gespeichert; bitte separat bestätigen.").first).to_be_visible(timeout=20000)
    revised = mailhelp.dialog.repository.load_current(mail_id(1), "elternabend")
    assert revised.version == 2 and revised.title == "Elternabend 4b (verschoben)"
    assert revised.start.isoformat() == "2026-10-22T18:30:00+02:00" and mailhelp.writer.created == []
    assert page.errors == []


def test_an_empty_title_is_named_at_its_field(page, mailhelp):
    sign_in(page, mailhelp)
    card = editor(page)
    card.get_by_label("Titel").fill("")
    card.get_by_role("button", name="Änderung speichern").click()
    # The browser keeps the form and marks the required field; nothing is sent.
    assert card.get_by_label("Titel").evaluate("field => field.validity.valueMissing")
    assert mailhelp.dialog.repository.load_current(mail_id(1), "elternabend").version == 1
    assert page.errors == []


def test_a_telegram_change_while_editing_is_shown_as_a_conflict(page, mailhelp):
    sign_in(page, mailhelp)
    card = editor(page)
    card.get_by_label("Titel").fill("Mein Titel")
    telegram = ReviewCommand(kind=CommandKind.EDIT, source=CommandSource.TELEGRAM, actor="telegram:1:2",
                             mail_id=mail_id(1), proposal_id="elternabend", version=1,
                             idempotency_key="telegram-edit-01", patch=ProposalEditPatch(title="Aus Telegram"))
    mailhelp.dialog.review.execute(telegram)
    mailhelp.site.refresh_overview()
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")  # a live update is checked
    expect(card.get_by_label("Titel")).to_have_value("Mein Titel")  # the draft stays
    card.get_by_role("button", name="Änderung speichern").click()
    expect(page.get_by_role("heading", name="Vorschlag inzwischen geändert")).to_be_visible()
    expect(page.get_by_text("Jetzt gilt Version 2", exact=False)).to_be_visible()
    assert mailhelp.dialog.repository.load_current(mail_id(1), "elternabend").title == "Aus Telegram"
    assert audit(page, "schnell-konflikt-" + page.device, page.mobile) == []
    page.get_by_role("button", name="Änderung speichern").click()
    expect(page.locator("[data-command-result] .notice:visible")
           .filter(has_text="Neue Version gespeichert").first).to_be_visible(timeout=20000)
    assert mailhelp.dialog.repository.load_current(mail_id(1), "elternabend").title == "Mein Titel"
    # The conflict page answers 409, which the browser notes; nothing else went wrong.
    assert [error for error in page.errors if "409 (Conflict)" not in error] == []
