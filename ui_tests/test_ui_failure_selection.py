"""9.10.7 (Planung 9.10, AP 17): mark failed mails by checkbox in real browsers (desktop and iPhone).

Marks survive a page change, the confirmation names count and scope, a mail changed before the run is skipped
and named, and a double click queues nothing twice. Synthetic failed mails only; nothing is written to a
calendar or task list.
"""
from __future__ import annotations

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from mailhelp.review.inbox import CommandInbox
from tests.fakes.failed_mails import change, failed_mail


def test_three_marked_across_pages_one_changes_two_are_queued(page, mailhelp):
    for number in range(100, 127):
        failed_mail(mailhelp.store, number)
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/mails?state=failed")
    boxes = page.locator("input[type=checkbox][form=fehlerauswahl]")
    expect(boxes).to_have_count(25)
    assert audit(page, "fehlerauswahl-" + page.device, page.mobile) == []
    first, second = boxes.nth(0).get_attribute("value"), boxes.nth(1).get_attribute("value")
    boxes.nth(0).check()
    boxes.nth(1).check()
    page.get_by_role("button", name="Nächste Seite").click()
    expect(page.get_by_text("Auf anderen Seiten markiert: 2")).to_be_visible()
    expect(boxes).to_have_count(2)
    third = boxes.nth(0).get_attribute("value")
    boxes.nth(0).check()
    # Back to page 1: the earlier marks are checked again.
    page.get_by_role("button", name="Vorherige Seite").click()
    expect(page.locator(f'input[value="{first}"]')).to_be_checked()
    expect(page.get_by_text("Auf anderen Seiten markiert: 1")).to_be_visible()
    page.get_by_role("button", name="Markierte erneut versuchen").click()
    expect(page.get_by_text("Möchtest du die 3 markierten Mails erneut zur Verarbeitung einreihen?")).to_be_visible()
    changed = second.split(":")[0]
    change(mailhelp.store, changed)  # changes before the confirmation is sent
    page.get_by_role("button", name="Markierte erneut versuchen").dblclick()
    expect(page.get_by_text("2 Mails eingereiht.")).to_be_visible()
    subject = f"Fehler {int(changed, 16)}"
    expect(page.get_by_text(f"Übersprungen, weil inzwischen geändert oder verarbeitet: „{subject}“")).to_be_visible()
    retries = [entry for entry in CommandInbox(mailhelp.store)._entries()
               if entry.command.kind.value == "retry_mail"]
    assert sorted(entry.command.mail_id for entry in retries) == sorted([first.split(":")[0], third.split(":")[0]])
    assert page.errors == []


def test_marking_the_whole_page_and_naming_what_cannot_run(page, mailhelp):
    ready = failed_mail(mailhelp.store, 100)
    failed_mail(mailhelp.store, 101, requested=True)
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/mails?state=failed")
    page.get_by_role("button", name="Alle auf dieser Seite markieren").click()
    boxes = page.locator("input[type=checkbox][form=fehlerauswahl]")
    expect(boxes).to_have_count(2)
    for index in range(2):
        expect(boxes.nth(index)).to_be_checked()
    page.get_by_role("button", name="Markierte erneut versuchen").click()
    expect(page.get_by_text("Möchtest du die 1 markierten Mails erneut zur Verarbeitung einreihen?")).to_be_visible()
    expect(page.locator("ul.blocked")).to_have_text("„Fehler 101“ – erneuter Versuch bereits angefordert")
    assert audit(page, "fehlerauswahl-bestaetigung-" + page.device, page.mobile) == []
    page.get_by_role("link", name="Zurück zur Fehlerliste").click()
    expect(page.locator(f'input[value="{ready}:1"]')).to_be_checked()
