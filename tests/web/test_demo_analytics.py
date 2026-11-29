"""9.2: demo-only, fail-closed configuration and truthful success markers."""
from types import SimpleNamespace

import pytest

from mailhelp.config.demo_analytics import demo_measurement_id
from mailhelp.i18n import Locale, use_locale
from mailhelp.review.commands import CommandKind
from mailhelp.review.results import ResultStatus
from mailhelp.web.demo_analytics import DEMO_ANALYTICS, outcome_attributes, present_demo
from mailhelp.web.http import CONTENT_SECURITY_POLICY, Response
from tests.fakes.demo_web import instance, request, start  # noqa: F401


@pytest.mark.parametrize("source", [None, "", "[]", "broken: [", "{}", "demo_analytics: null",
                                    "demo_analytics: {enabled: yes, measurement_id: bad}",
                                    "demo_analytics: {enabled: true, measurement_id: 12}",
                                    "demo_analytics: {enabled: false, measurement_id: G-ABC123}",
                                    "demo_analytics: {enabled: true, measurement_id: ''}"])
def test_demo_keeps_working_with_missing_or_invalid_optional_configuration(tmp_path, source):
    if source is not None:
        (tmp_path / "config.yaml").write_text(source, encoding="utf-8")
    assert demo_measurement_id(tmp_path) == ""


def test_valid_explicit_config_and_unreadable_unicode(tmp_path):
    path = tmp_path / "config.yaml"
    path.write_text("demo_analytics: {enabled: true, measurement_id: G-ABC123}", encoding="utf-8")
    assert demo_measurement_id(tmp_path) == "G-ABC123"
    path.write_bytes(b"\xff")
    assert demo_measurement_id(tmp_path) == ""


@pytest.mark.parametrize("locale", [Locale.DE, Locale.EN])
def test_branding_consent_and_csp_are_only_on_enabled_demo_html(locale):
    html = '<html><head><title>Demo · Mailhelp</title></head><body><a height="28">Mailhelp</a></body></html>'
    with use_locale(locale):
        off = present_demo(Response.html(200, html), "")
        on = present_demo(Response.html(200, html), "G-ABC123")
        invalid = present_demo(Response.html(200, html), '"><script>bad</script>')
    assert b"inboxstride Demo" in off.body
    assert b"data-demo-consent" not in off.body
    assert b"data-demo-consent" in on.body
    assert b"/static/demo-analytics.js" in on.body
    assert b"<script>bad" not in invalid.body
    assert "googletagmanager" in on.headers["Content-Security-Policy"]
    assert dict(off.all_headers())["Content-Security-Policy"] == CONTENT_SECURITY_POLICY
    plain = Response.json(200, {"message": "Mailhelp"})
    assert present_demo(plain, "G-ABC123") is plain
    assert "googletagmanager" not in dict(plain.all_headers())["Content-Security-Policy"]


@pytest.mark.parametrize("kind,status,event", [
    (CommandKind.CONFIRM, ResultStatus.WRITTEN, "demo_action_success"),
    (CommandKind.CONFIRM_DUPLICATE, ResultStatus.WRITE_FAILED, ""),
    (CommandKind.REJECT, ResultStatus.DONE, "demo_action_reject"),
    (CommandKind.REJECT, ResultStatus.STALE, ""),
    (CommandKind.ANSWER, ResultStatus.DONE, ""),
])
def test_only_verified_outcomes_have_markers(kind, status, event):
    entry = SimpleNamespace(id="a" * 32, command=SimpleNamespace(kind=kind),
                            result=SimpleNamespace(status=status, message="PRIVATE"))
    assert outcome_attributes(entry) == ""
    token = DEMO_ANALYTICS.set(True)
    try:
        result = outcome_attributes(entry)
        assert (event in result) if event else result == ""
        assert "PRIVATE" not in result
        entry.result = None
        assert outcome_attributes(entry) == ""
    finally:
        DEMO_ANALYTICS.reset(token)


def test_real_demo_wraps_login_and_visitors_but_not_static_json_or_foreign_hosts(instance):
    site = instance.site
    site.measurement_id = "G-ABC123"
    login = site(request("GET", "/anmelden"))
    assert b'data-demo-stage="0"' in login.body
    assert b"data-demo-consent" in login.body
    result, jar = start(site)
    assert result.status == 303
    page = site(request("GET", "/", jar))
    assert b'data-demo-stage="1"' in page.body
    assert b"inboxstride Demo" in page.body
    assert not DEMO_ANALYTICS.get()
    assert site(request("GET", "/static/demo-analytics.js")).status == 200
    foreign = request("GET", "/")
    foreign.headers["host"] = "attacker.invalid"
    assert site(foreign).status == 421
