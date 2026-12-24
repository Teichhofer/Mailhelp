"""10.5.3 (Planung 10.5, AP 25): an archive question found by meaning, on desktop and phones.

A mail about a "Ausflug" answers a question about an "Exkursion"; the hit names its statement, its source and that
it was found by meaning. Synthetic mail only; no model is asked.
"""
from __future__ import annotations

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from tests.scenarios.web_scenario import NOW, mail_id, save_mail


def test_an_excursion_finds_the_trip_with_its_statement(page, mailhelp):
    save_mail(mailhelp.store, 98, "Schule <info@schule.test>", "Klasse 3a", [],
              text="Liebe Eltern,\nam Dienstag geht die 3a auf einen Ausflug in den Tierpark.")
    mailhelp.store.archive_revision += 1
    mailhelp.site.archive_questions.today = lambda zone: NOW.date()
    sign_in(page, mailhelp)
    page.goto(f"{mailhelp.url}/archivfragen")
    page.get_by_label("Deine Frage").fill("Wann ist die Exkursion der 3a?")
    page.get_by_role("button", name="Fragen", exact=True).click()
    answer = page.locator(".archive-answer")
    expect(answer).to_contain_text("nach Bedeutung gefunden")
    expect(answer).to_contain_text("am Dienstag geht die 3a auf einen Ausflug in den Tierpark.")
    expect(answer.locator(f'a[href="/mail/{mail_id(98)}"]')).to_be_visible()
    assert audit(page, "bedeutungssuche-" + page.device, page.mobile) == []
    assert page.errors == []
