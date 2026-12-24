"""10.4.0 (Planung 10.4, AP 19): a case in real browsers (desktop and phones).

A letter about a trip and the note about its form are offered as one case, taken over, shown with deadline and
open points, and the trip is split off again. In English for a customer. Synthetic mails only; the calendar and
task service are simulated and must never be written to.
"""
from __future__ import annotations

from datetime import timedelta

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from mailhelp.domain.mail import DisplayHeaders, MailState
from tests.scenarios.web_scenario import ACCOUNT, NOW, mail_id, proposal

SCHOOL = "Klassenleitung 3a <klasse3a@schule.test>"
TRIP = "Ausflug in den Tierpark"
FORM = "Anmeldeformular zurückgeben"


def save(store, number, subject, text, own, reply_to="", proposals=(), hours=0):
    state = MailState(
        id=mail_id(number), config_fingerprint="f" * 64,
        imap={"account_id": ACCOUNT, "folder": "INBOX", "uidvalidity": 1, "uid": number},
        display_headers=DisplayHeaders(sender=SCHOOL, subject=subject), created_at=NOW, updated_at=NOW,
        proposals=list(proposals),
        mail={"headers": {"from": SCHOOL, "subject": subject, "message_id": own, "in_reply_to": reply_to},
              "text": text, "message_ids": [own], "date_header_parsed": (NOW + timedelta(hours=hours)).isoformat(),
              "metadata": {"attachments_omitted": 0, "text_shortened": False}})
    store.save(f"mail-{mail_id(number)}", state.model_dump(mode="json"))
    for item in proposals:
        for name in (f"proposal-{item.source_mail_id}-{item.id}", f"proposal-{item.source_mail_id}-{item.id}-v1"):
            store.save(name, item.model_dump(mode="json"))


def school_trip(mailhelp):
    trip = proposal(90, "ausflug", kind="event", title=TRIP, target="Familie",
                    start=(NOW + timedelta(days=4)).isoformat(), end=(NOW + timedelta(days=4, hours=6)).isoformat(),
                    evidence="Am Donnerstag fahren wir in den Tierpark.")
    form = proposal(91, "formular", title=FORM, due=(NOW + timedelta(days=2)).date().isoformat(),
                    evidence="Bitte das Anmeldeformular bis Dienstag zurückgeben.")
    save(mailhelp.store, 90, TRIP, "Am Donnerstag fahren wir in den Tierpark.", "<90@schule.test>", proposals=[trip])
    save(mailhelp.store, 91, "Re: " + TRIP, "Bitte das Anmeldeformular bis Dienstag zurückgeben.",
         "<91@schule.test>", "<90@schule.test>", [form], hours=2)
    mailhelp.site.refresh_overview()


def test_a_suggested_case_is_taken_over_shown_and_split(page, mailhelp):
    school_trip(mailhelp)
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/")
    card = page.locator("#tagesuebersicht-karte")
    card.locator("summary").click()
    card.get_by_role("link", name="Alle Vorgänge").click()
    page.wait_for_url(f"{mailhelp.url}/vorgaenge")
    offered = page.locator("#vorschlaege")
    expect(offered).to_contain_text(TRIP)
    expect(offered).to_contain_text("2 Mails, 1 Aufgaben, 1 Termine")
    assert audit(page, "cases-" + page.device, page.mobile) == []
    offered.get_by_role("button", name="Als Vorgang übernehmen").click()
    expect(page.get_by_role("heading", name=TRIP, exact=True)).to_be_visible()
    facts = page.locator("dl.facts")
    expect(facts).to_contain_text(FORM)
    expect(facts).to_contain_text("Offene Punkte")
    assert audit(page, "case-" + page.device, page.mobile) == []
    page.locator("summary", has_text="Vorgang ändern").click()
    page.locator('input[type="checkbox"][value^="event:"]').check()
    page.get_by_label("Titel des neuen Vorgangs").fill("Tierpark")
    page.get_by_role("button", name="Trennen").click()
    expect(page.get_by_role("heading", name="Tierpark", exact=True)).to_be_visible()
    page.goto(f"{mailhelp.url}/mail/{mail_id(91)}")
    expect(page.locator("#vorgang")).to_contain_text(TRIP)
    assert page.errors == [] and mailhelp.writer.created == []


def test_cases_in_english_for_a_customer(page, mailhelp):
    school_trip(mailhelp)
    mailhelp.auth.enter_customer_mode("sample")
    token = mailhelp.auth._new_session("sample", "customer")
    page.context.add_cookies([{"name": "mh_session", "value": token, "url": mailhelp.url},
                              {"name": "mailhelp_lang", "value": "en", "url": mailhelp.url}])
    page.goto(mailhelp.url + "/vorgaenge")
    expect(page.get_by_role("heading", name="Cases and deadlines", exact=True)).to_be_visible()
    page.get_by_role("button", name="Make it a case").click()
    expect(page.locator("dl.facts")).to_contain_text("Next deadline")
    assert audit(page, "case-customer-en-" + page.device, page.mobile, language="en") == []
    assert page.errors == [] and mailhelp.writer.created == []
