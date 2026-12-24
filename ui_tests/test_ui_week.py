"""10.2.1 (Planung 10.2, AP 16): the rolling seven-day overview, reached from the day card.

Synthetic mails only; the page reads the stored state and never writes to the simulated services.
"""
from datetime import date, timedelta

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in


def test_the_day_card_leads_to_seven_local_days(page, mailhelp):
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/")
    card = page.locator("#tagesuebersicht-karte")
    card.locator("summary").click()
    card.get_by_role("link", name="Die nächsten sieben Tage").click()
    page.wait_for_url(mailhelp.url + "/woche")
    expect(page.get_by_role("heading", name="Sieben Tage", exact=True)).to_be_visible()
    days = page.locator("section.week-day")
    expect(days).to_have_count(7)
    today = date.today()
    expect(days.first).to_have_id(f"tag-{today.isoformat()}")
    expect(days.last).to_have_id(f"tag-{(today + timedelta(days=6)).isoformat()}")
    expect(days.first.get_by_role("heading", level=2)).to_contain_text("Heute")
    assert audit(page, "week-" + page.device, page.mobile) == []
    page.get_by_role("link", name="Zur Übersicht").click()
    page.wait_for_url(mailhelp.url + "/")
    assert page.errors == [] and mailhelp.writer.created == []


def test_the_week_in_english_for_a_customer(page, mailhelp):
    mailhelp.auth.enter_customer_mode("sample")
    token = mailhelp.auth._new_session("sample", "customer")
    page.context.add_cookies([{"name": "mh_session", "value": token, "url": mailhelp.url},
                              {"name": "mailhelp_lang", "value": "en", "url": mailhelp.url}])
    page.goto(mailhelp.url + "/woche")
    expect(page.get_by_role("heading", name="Seven days", exact=True)).to_be_visible()
    expect(page.locator("section.week-day").first.get_by_role("heading", level=2)).to_contain_text("Today")
    assert audit(page, "week-customer-en-" + page.device, page.mobile, language="en") == []
    assert page.errors == [] and mailhelp.writer.created == []
