"""9.11.5 (Planung 9.11, AP 33): questions about the own mail archive on desktop and phones.

A question is answered from the allowed sources only and stays open without evidence; the sources can be
narrowed on the page. Layout and accessibility on every device; synthetic data only.
"""
from __future__ import annotations

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in


def test_archive_questions_answer_or_stay_open(page, mailhelp):
    sign_in(page, mailhelp)
    page.goto(f"{mailhelp.url}/suche")
    page.get_by_role("link", name="Eine Frage zu deinen Mails stellen").click()
    expect(page.get_by_role("heading", name="Fragen zum Mailarchiv", level=1)).to_be_visible()
    page.get_by_label("Deine Frage").fill("Wann war das Sommerfest im Kindergarten?")
    page.get_by_role("button", name="Fragen", exact=True).click()
    expect(page.locator(".archive-answer")).to_contain_text("die Frage bleibt offen")
    page.get_by_label("Monate zurück").fill("6")
    page.get_by_role("button", name="Quellen speichern").click()
    expect(page.get_by_label("Monate zurück")).to_have_value("6")
    assert audit(page, "archivfragen-" + page.device, page.mobile) == []
    assert page.errors == []
