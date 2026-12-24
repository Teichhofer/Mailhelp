"""10.2.0 (Planung 10.2, AP 22): a follow-up is set on the mail page, gets its own stage and is finished.

Synthetic mails only; the task service is simulated and must never be written to. Desktop and phones in German,
an English customer session without the operator's notification page.
"""
import re
from datetime import date, timedelta

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from tests.scenarios.web_scenario import mail_id


def test_a_mail_follow_up_is_set_changed_finished_and_reopened(page, mailhelp):
    sign_in(page, mailhelp)
    page.goto(f"{mailhelp.url}/mail/{mail_id(2)}")
    page.get_by_role("link", name="Wiedervorlage", exact=True).click()
    page.wait_for_url(f"{mailhelp.url}/wiedervorlage/mail/{mail_id(2)}")
    due = date.today() + timedelta(days=5)
    page.get_by_label("Fällig am").fill(due.isoformat())
    page.get_by_label("Uhrzeit (optional)").fill("10:30")
    page.get_by_label("Wichtigkeit").select_option("high")
    assert audit(page, "follow-up-mail-" + page.device, page.mobile) == []
    page.get_by_role("button", name="Wiedervorlage speichern").click()
    page.wait_for_url(re.compile(re.escape(f"{mailhelp.url}/wiedervorlage#mail-{mail_id(2)}") + "$"))
    row = page.locator(f"#mail-{mail_id(2)}")
    expect(row).to_contain_text("Ihr Kontrolltermin")
    expect(row).to_contain_text("wichtig")
    expect(row).to_contain_text("nächste Erinnerung:")
    assert audit(page, "follow-up-" + page.device, page.mobile) == []
    row.locator("summary").click()
    row.get_by_label("Eigene Stufen, z. B. 2d@09:00, 0d@09:00").fill("1d@08:15")
    row.get_by_role("button", name="Stufen speichern").click()
    expect(row).to_contain_text("eigene Stufen")
    expect(row).to_contain_text("1 Tag vorher, 08:15 Uhr")
    expect(row.get_by_text("Mail", exact=True)).to_have_count(1)
    row.locator("summary").click()
    row.get_by_role("button", name="Erledigt").click()
    done = page.locator("section").filter(has=page.get_by_role("heading", name="Erledigt"))
    expect(done).to_contain_text("Ihr Kontrolltermin")
    expect(row).to_have_count(0)
    done.get_by_role("button", name="Wieder öffnen").click()
    expect(row).to_contain_text("nächste Erinnerung:")
    assert page.errors == [] and mailhelp.writer.created == []


def test_follow_ups_in_english_for_a_customer(page, mailhelp):
    mailhelp.auth.enter_customer_mode("sample")
    token = mailhelp.auth._new_session("sample", "customer")
    page.context.add_cookies([{"name": "mh_session", "value": token, "url": mailhelp.url},
                              {"name": "mailhelp_lang", "value": "en", "url": mailhelp.url}])
    page.goto(mailhelp.url + "/wiedervorlage")
    expect(page.get_by_role("heading", name="Follow-up", exact=True)).to_be_visible()
    expect(page.get_by_text("Nothing here creates an entry with the calendar or task service.")).to_be_visible()
    expect(page.locator('a[href="/einrichtung/benachrichtigungen"]')).to_have_count(0)
    expect(page.locator('a[href="/einstellungen?bereich=benachrichtigungen"]')).to_have_count(1)
    assert audit(page, "follow-up-customer-en-" + page.device, page.mobile, language="en") == []
    assert page.errors == [] and mailhelp.writer.created == []
