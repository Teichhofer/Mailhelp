"""10.5.0 (Planung 10.5, AP 29): the evidence of each field in real browsers (desktop and phones).

A letter names the date, two different times and no place; the proposal page shows a note per field and the
passages on request. In English for a customer. Synthetic mail only; the calendar is simulated and never written.
"""
from __future__ import annotations

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from mailhelp.domain.mail import DisplayHeaders, MailState
from tests.scenarios.web_scenario import ACCOUNT, NOW, mail_id, proposal

SCHOOL = "Klassenleitung 2b <klasse2b@schule.test>"
LETTER = ("Liebe Eltern,\n\nder Laternenumzug findet am Freitag, 6.11.2026, statt. Wir treffen uns um 17 Uhr.\n"
          "Achtung: Treffpunkt ist erst um 17:30 Uhr am Schultor.\n\nViele Grüße")


def letter(mailhelp):
    item = proposal(95, "umzug", kind="event", title="Laternenumzug", target="Familie",
                    start="2026-11-06T17:00:00+01:00", end="2026-11-06T18:30:00+01:00",
                    evidence="Wir treffen uns um 17 Uhr.")
    state = MailState(
        id=mail_id(95), config_fingerprint="f" * 64,
        imap={"account_id": ACCOUNT, "folder": "INBOX", "uidvalidity": 1, "uid": 95},
        display_headers=DisplayHeaders(sender=SCHOOL, subject="Laternenumzug"), created_at=NOW, updated_at=NOW,
        proposals=[item], mail={"headers": {"from": SCHOOL, "subject": "Laternenumzug"}, "text": LETTER,
                                "metadata": {"attachments_omitted": 0, "text_shortened": False}})
    mailhelp.store.save(f"mail-{mail_id(95)}", state.model_dump(mode="json"))
    for name in (f"proposal-{mail_id(95)}-umzug", f"proposal-{mail_id(95)}-umzug-v1"):
        mailhelp.store.save(name, item.model_dump(mode="json"))
    mailhelp.site.refresh_overview()


def test_each_field_names_its_evidence_and_shows_the_passage(page, mailhelp):
    letter(mailhelp)
    sign_in(page, mailhelp)
    page.goto(f"{mailhelp.url}/vorschlag/{mail_id(95)}/umzug")
    block = page.locator(".field-evidence")
    expect(block.locator(".evidence-explicit")).to_contain_text("Datum: ✓ ausdrücklich genannt")
    expect(block.locator(".evidence-conflict")).to_contain_text("Uhrzeit: ⚠ widersprüchlich")
    expect(block.locator(".evidence-missing")).to_contain_text("Ort: – nicht genannt")
    expect(page.locator(".badge", has_text="⚠ Uhrzeit widersprüchlich").first).to_be_visible()
    block.get_by_text("2 Textstellen zeigen").click()
    expect(block.locator(".evidence-conflict blockquote").nth(1)).to_contain_text("17:30 Uhr am Schultor")
    assert audit(page, "field-evidence-" + page.device, page.mobile) == []
    assert page.errors == [] and mailhelp.writer.created == []


def test_field_evidence_in_english_for_a_customer(page, mailhelp):
    letter(mailhelp)
    mailhelp.auth.enter_customer_mode("sample")
    token = mailhelp.auth._new_session("sample", "customer")
    page.context.add_cookies([{"name": "mh_session", "value": token, "url": mailhelp.url},
                              {"name": "mailhelp_lang", "value": "en", "url": mailhelp.url}])
    page.goto(f"{mailhelp.url}/vorschlag/{mail_id(95)}/umzug")
    block = page.locator(".field-evidence")
    expect(block).to_contain_text("Evidence")
    expect(block.locator(".evidence-conflict")).to_contain_text("Time: ⚠ contradictory")
    block.get_by_text("Show passage").first.click()
    expect(block.locator(".evidence-explicit blockquote")).to_contain_text("6.11.2026")
    assert audit(page, "field-evidence-customer-en-" + page.device, page.mobile, language="en") == []
    assert page.errors == [] and mailhelp.writer.created == []
