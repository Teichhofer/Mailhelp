"""Read the same synthetic daily warning as operator and customer."""
from datetime import timedelta
from decimal import Decimal

import pytest
from playwright.sync_api import expect

from checks import audit
from mailhelp.support.metrics import MetricsRecorder, MetricsSettings
from mailhelp.usage.valuations import UsageMeter
from tests.scenarios.web_scenario import NOW, mail_id, save_mail


@pytest.mark.parametrize(("role", "language"), [("operator", "de"), ("customer", "en")])
def test_savings_and_warning(page, mailhelp, tmp_path, role, language):
    mailhelp.auth.enter_customer_mode("test11")
    token = mailhelp.auth._new_session("sample", role)
    page.context.add_cookies([{"name": "mh_session", "value": token, "url": mailhelp.url},
                              {"name": "mailhelp_lang", "value": language, "url": mailhelp.url}])
    page.emulate_media(color_scheme="dark" if language == "en" else "light")
    mailhelp.site.clock = lambda: NOW
    meter = UsageMeter(tmp_path / "usage", lambda: NOW)
    meter.valuations.add(Decimal("1.25"), Decimal(25), "operator", NOW - timedelta(days=5))
    mailhelp.site.usage.meter = meter
    mailhelp.site.archive.metrics = MetricsRecorder(
        tmp_path / "metrics.jsonl", MetricsSettings(warning_points_per_day=5))
    save_mail(mailhelp.store, 92, "A", "B", prefilter_rule="vip")
    save_mail(mailhelp.store, 93, "C", "D")
    meter.begin("call", "relevance", mail_id(93))
    meter.settle("call", "0.01")
    page.goto(mailhelp.url + "/verbrauch")
    main = page.locator("main")
    expect(main).to_contain_text("High daily usage" if language == "en" else "Hoher Tagesverbrauch")
    expect(main).to_contain_text("n=1")
    assert ("USD" in main.inner_text()) == (role == "operator")
    assert audit(page, "efficiency-" + role + page.device, page.mobile, language=language) == []
