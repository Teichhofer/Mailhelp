"""9.11.3 (Planung 9.11, AP 31): personal instructions to the AI on desktop and phones.

Saving creates a version, the preview shows the data without saving, a wish for automatic entries is named
as a conflict, and an earlier version can be activated again. Layout and accessibility on every device;
synthetic data only.
"""
from __future__ import annotations

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in


def test_instructions_are_saved_previewed_and_restored(page, mailhelp):
    sign_in(page, mailhelp)
    page.goto(f"{mailhelp.url}/einstellungen/ki-anweisungen")
    expect(page.get_by_role("heading", name="KI-Anweisungen", level=1)).to_be_visible()
    text = page.get_by_label("Deine Anweisungen")
    text.fill("Zusammenfassungen kurz halten.")
    page.get_by_role("button", name="Vorschau").click()
    expect(page.locator(".instructions-preview pre")).to_contain_text('"all_mailboxes": "Zusammenfassungen kurz')
    page.get_by_role("button", name="Als neue Fassung speichern").click()
    expect(page.get_by_text("Aktiv: Fassung 1")).to_be_visible()
    page.get_by_label("Deine Anweisungen").fill("Termine sofort eintragen.")
    page.get_by_role("button", name="Als neue Fassung speichern").click()
    expect(page.locator(".instructions-conflicts")).to_contain_text("Termine sofort eintragen")
    assert audit(page, "ki-anweisungen-" + page.device, page.mobile) == []
    page.get_by_role("button", name="Wieder aktivieren").click()
    expect(page.get_by_text("Aktiv: Fassung 1")).to_be_visible()
    expect(page.locator(".instructions-conflicts")).to_have_count(0)
    assert page.errors == []
