"""9.11.0 (Planung 9.11, AP 24): the conversation card of a mail in real browsers (desktop and phones).

Three synthetic mails linked by their headers appear as one conversation; each entry opens its mail and
the card fits the narrow screen. Nothing is written to a calendar or task list.
"""
from __future__ import annotations

from datetime import timedelta

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from mailhelp.domain.mail import DisplayHeaders, MailState
from tests.scenarios.web_scenario import ACCOUNT, NOW, mail_id


def save(store, number, subject, text, sender, own, reply_to="", hours=0):
    state = MailState(
        id=mail_id(number), config_fingerprint="f" * 64,
        imap={"account_id": ACCOUNT, "folder": "INBOX", "uidvalidity": 1, "uid": number},
        display_headers=DisplayHeaders(sender=sender, subject=subject), created_at=NOW, updated_at=NOW,
        mail={"headers": {"from": sender, "subject": subject, "message_id": own, "in_reply_to": reply_to},
              "text": text, "message_ids": [own], "date_header_parsed": (NOW + timedelta(hours=hours)).isoformat(),
              "metadata": {"attachments_omitted": 0, "text_shortened": False}})
    store.save(f"mail-{mail_id(number)}", state.model_dump(mode="json"))


def test_the_conversation_card_links_every_mail_and_fits_the_screen(page, mailhelp):
    school = "Grundschule am Park <sekretariat@grundschule-am-park.test>"
    save(mailhelp.store, 80, "Elternabend der Klasse 4b im Januar",
         "Der Elternabend ist am 9.1. um 19 Uhr in Raum 12.", school, "<80@grundschule-am-park.test>")
    save(mailhelp.store, 81, "Re: Elternabend der Klasse 4b im Januar",
         "Wir kommen zu zweit.\n> Der Elternabend ist am 9.1. um 19 Uhr in Raum 12.",
         "Familie Beispiel <familie@beispiel.test>", "<81@beispiel.test>", "<80@grundschule-am-park.test>", 2)
    save(mailhelp.store, 82, "Re: Elternabend der Klasse 4b im Januar", "Neue Uhrzeit: 19:30 Uhr.", school,
         "<82@grundschule-am-park.test>", "<81@beispiel.test>", 5)
    mailhelp.site.refresh_overview()
    sign_in(page, mailhelp)
    page.goto(f"{mailhelp.url}/mail/{mail_id(81)}")
    card = page.locator(".mail-thread")
    expect(card.locator(".thread-entry")).to_have_count(3)
    expect(card.get_by_text("Der Elternabend ist am 9.1. um 19 Uhr in Raum 12.")).to_have_count(1)
    assert audit(page, "mailverlauf-" + page.device, page.mobile) == []
    card.get_by_role("link", name="Elternabend der Klasse 4b im Januar", exact=True).first.click()
    expect(page.page).to_have_url(f"{mailhelp.url}/mail/{mail_id(80)}")
    expect(page.locator(".mail-thread .thread-entry.current")).to_contain_text("Elternabend der Klasse 4b")
    assert page.errors == []
