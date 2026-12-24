"""10.5.2 (Planung 10.5, AP 30): personal context knowledge in real browsers (desktop and phones).

An institution with its abbreviation is entered and released on ``/kontext``; a proposal that uses the
abbreviation names it as a source from the context, and removing the alias takes the source away again. In
English for a customer. Synthetic mail only; nothing is written to a calendar or task service.
"""
from __future__ import annotations

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from mailhelp.domain.mail import DisplayHeaders, MailState
from tests.scenarios.web_scenario import ACCOUNT, NOW, mail_id, proposal

SCHOOL = "Sekretariat <sekretariat@schule.test>"
TEXT = "Bitte das Anmeldeformular bis Freitag in der KGS abgeben."


def letter(mailhelp):
    item = proposal(97, "anmeldung", title="Anmeldeformular abgeben", target="projekt", due="2026-10-16",
                    evidence=TEXT)
    state = MailState(
        id=mail_id(97), config_fingerprint="f" * 64,
        imap={"account_id": ACCOUNT, "folder": "INBOX", "uidvalidity": 1, "uid": 97},
        display_headers=DisplayHeaders(sender=SCHOOL, subject="Anmeldung"), created_at=NOW, updated_at=NOW,
        proposals=[item], mail={"headers": {"from": SCHOOL, "subject": "Anmeldung"}, "text": TEXT,
                                "metadata": {"attachments_omitted": 0, "text_shortened": False}})
    mailhelp.store.save(f"mail-{mail_id(97)}", state.model_dump(mode="json"))
    for name in (f"proposal-{mail_id(97)}-anmeldung", f"proposal-{mail_id(97)}-anmeldung-v1"):
        mailhelp.store.save(name, item.model_dump(mode="json"))
    mailhelp.site.refresh_overview()


def test_an_abbreviation_is_entered_released_and_removed_again(page, mailhelp):
    letter(mailhelp)
    sign_in(page, mailhelp)
    page.goto(f"{mailhelp.url}/kontext")
    form = page.locator("section.card form")
    form.get_by_label("Name").fill("Kooperative Gesamtschule Nord")
    form.get_by_label("Aliase und Abkürzungen (durch Komma getrennt)").fill("KGS")
    form.get_by_role("button", name="Hinzufügen").click()
    expect(page.locator(".context-entry")).to_contain_text("Nicht freigegeben – wirkt nicht")
    page.get_by_role("button", name="Für die Analyse freigeben").click()
    expect(page.locator(".context-entry")).to_contain_text("Für die Analyse freigegeben")
    assert audit(page, "context-" + page.device, page.mobile) == []
    page.goto(f"{mailhelp.url}/vorschlag/{mail_id(97)}/anmeldung")
    expect(page.locator(".context-hints")).to_contain_text(
        "„KGS“: Kooperative Gesamtschule Nord – aus deinem Kontextwissen")
    page.goto(f"{mailhelp.url}/kontext")
    page.get_by_role("button", name="Alias entfernen").click()
    expect(page.get_by_text("Ohne Alias wirkt der Eintrag nicht.")).to_be_visible()
    page.goto(f"{mailhelp.url}/vorschlag/{mail_id(97)}/anmeldung")
    expect(page.locator(".context-hints")).to_have_count(0)
    assert page.errors == [] and mailhelp.writer.created == []


def test_the_context_page_in_english_for_a_customer(page, mailhelp):
    mailhelp.auth.enter_customer_mode("sample")
    token = mailhelp.auth._new_session("sample", "customer")
    page.context.add_cookies([{"name": "mh_session", "value": token, "url": mailhelp.url},
                              {"name": "mailhelp_lang", "value": "en", "url": mailhelp.url}])
    page.goto(f"{mailhelp.url}/kontext")
    expect(page.locator("h1")).to_have_text("Context knowledge")
    expect(page.get_by_text("No context knowledge yet.")).to_be_visible()
    assert page.errors == []
