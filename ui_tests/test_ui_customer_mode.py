"""9.1.29: real-browser tests for customer mode, usage, restart banner, and 8.4 reminders."""
from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from mailhelp.runtime.lifecycle import Lifecycle
from mailhelp.usage.ledger import Purpose
from mailhelp.usage.valuations import UsageMeter


def _enable_customer_mode(mailhelp, tmp_path):
    mailhelp.auth.enter_customer_mode("kunde")
    meter = UsageMeter(tmp_path / "usage")
    meter.valuations.add(Decimal("1.25"), Decimal("25"), "operator", datetime(2020, 1, 1, tzinfo=UTC))
    meter.begin("ui-91-1", "relevance", None)
    meter.settle("ui-91-1", "0.01", "gen-ui-1")
    meter.ledger.begin("ui-91-open", "extraction", Purpose.CUSTOMER, meter.valuations.revisions()[0])
    mailhelp.site.usage.meter = meter
    mailhelp.site.learning_price = Decimal("0.5")
    is_operator = lambda actor: mailhelp.auth.is_operator(actor.removeprefix("web:"))
    mailhelp.site.archive.configuration.restricted = lambda actor: not is_operator(actor)
    lifecycle = Lifecycle(mailhelp.stop.set, is_operator, authorize_restart=mailhelp.dialog.review.web_authorizer)
    mailhelp.site.lifecycle = mailhelp.site.archive.lifecycle = lifecycle


def test_customer_general_settings_reminders_usage_and_restart_banner(page, mailhelp, tmp_path):
    _enable_customer_mode(mailhelp, tmp_path)
    sign_in(page, mailhelp)

    # 8.8 customer /einstellungen/allgemein + 8.4 calendar reminder controls
    page.goto(mailhelp.url + "/einstellungen/allgemein")
    expect(page.get_by_role("heading", name="Allgemein", level=1)).to_be_visible()
    expect(page.locator("select[name='setting:targets.calendar_reminder_enabled']")).to_be_visible()
    minutes = page.locator("input[name='setting:targets.calendar_reminder_minutes']")
    expect(minutes).to_be_visible()
    assert audit(page, "customer-allgemein-" + page.device, page.mobile) == []
    minutes.fill("25")
    page.locator("input[name='setting:timezone']").fill("Europe/Vienna")
    page.get_by_role("button", name="Änderungen prüfen", exact=True).click()
    expect(page.get_by_role("heading", name="Änderungen prüfen")).to_be_visible()
    page.get_by_role("button", name="Änderungen ausdrücklich speichern", exact=True).click()
    expect(page.locator("main")).to_contain_text("Gespeichert", timeout=10000)

    # 8.8 cross-page restart banner + link to /einstellungen/neustarten + /verbrauch
    page.goto(mailhelp.url + "/verbrauch")
    expect(page.locator("[data-banner='restart'] a[href='/einstellungen/neustarten']")).to_be_visible()
    expect(page.locator("main")).to_contain_text("10,00")
    assert "USD" not in page.inner_text("main")
    assert audit(page, "customer-verbrauch-" + page.device, page.mobile) == []
    period_link = page.locator("main a[href*='/verbrauch?']").first
    if period_link.count():
        period_link.click()
        expect(page.locator("main")).to_be_visible()

    # Customer navigation isolation
    links = page.locator("nav a[href]").evaluate_all("nodes => nodes.map(node => node.getAttribute('href'))")
    assert not {"/status", "/auswertung", "/abgleich"} & set(links)
    assert page.request.get(mailhelp.url + "/status").status == 403
    assert page.errors == []
