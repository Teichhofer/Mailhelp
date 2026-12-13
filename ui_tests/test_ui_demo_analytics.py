"""9.2: real demo navigation, consent and synthetic Google transport; no real measurement."""
import json

import pytest
from playwright.sync_api import expect

from conftest import Page
from demo_server import serve


@pytest.fixture
def measured_demo(tmp_path):
    (tmp_path / "config.yaml").write_text(
        "demo_analytics: {enabled: true, measurement_id: G-DEMO1234}", encoding="utf-8")
    yield from serve(tmp_path)


def events(page):
    return page.evaluate("() => (window.dataLayer || []).map(x => Array.from(x)).filter(x => x[0] === 'event')")


@pytest.mark.parametrize("language", ["de", "en"])
@pytest.mark.parametrize("width", [1440, 768, 390, 320])
def test_consent_start_success_and_withdrawal(browser, measured_demo, language, width):
    context = browser.new_context(viewport={"width": width, "height": 900}, locale=language)
    external = []

    def google(route):
        external.append(route.request.url)
        route.fulfill(status=200, content_type="application/javascript", body="window.syntheticGoogle = true;")

    context.route("https://**/*", google)
    page = Page(context.new_page(), "desktop" if width >= 1024 else "mobile")
    page.goto(measured_demo.url + "/" + language + "/")
    expect(page.locator("[data-demo-consent]")).to_be_visible()
    assert not external
    assert "inboxstride Demo" in page.title()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.evaluate("document.cookie = '_ga_pre=1; Path=/'")
    page.locator("[data-demo-reject]").click()
    assert "_ga_pre" not in page.evaluate("document.cookie")
    page.reload()
    expect(page.locator("[data-demo-consent]")).not_to_be_visible()
    assert not external
    page.locator("[data-demo-settings]").click()
    page.locator("[data-demo-accept]").click()
    page.wait_for_function("() => window.syntheticGoogle === true")
    assert len(external) == 1
    assert [e[1] for e in events(page)] == ["demo_entry_view"]
    page.locator('form[action="/demo/starten"] button').click()
    page.wait_for_function("() => (window.dataLayer || []).some(x => x[1] === 'demo_start')")
    # Activate the first real proposal; the event follows the asynchronous result, not the click.
    # Only a card with a confirm action qualifies (the first card may be a question or relevance card).
    confirm = page.locator('form[action="/aktion"]').filter(has=page.locator('input[name="kind"][value="confirm"]'))
    page.locator("main article.card", has=confirm).first.click(position={"x": 12, "y": 12})
    form = page.locator('form[action="/aktion"]:visible').filter(
        has=page.locator('input[name="kind"][value="confirm"]')).first
    expect(form).to_be_visible()
    form.locator("button").click()
    page.wait_for_function("() => (window.dataLayer || []).some(x => x[1] === 'demo_action_success')")
    payload = json.dumps(events(page))
    assert "mail_id" not in payload and "proposal_id" not in payload and "csrf" not in payload
    assert all(e[2]["page_location"].endswith("/demo") and e[2]["page_referrer"] == "" for e in events(page))
    page.reload()
    page.wait_for_function("() => window.syntheticGoogle === true")
    assert not events(page), "Reload must not repeat a successful action or demo start"
    page.locator("[data-demo-settings]").click()
    page.locator("[data-demo-close]").click()
    page.collect()
    page.locator("[data-demo-settings]").click()
    page.evaluate("document.cookie = '_ga_test=1; Path=/'")
    count = len(external)
    with page.expect_navigation():
        page.locator("[data-demo-reject]").click()
    assert "_ga_test" not in page.evaluate("document.cookie")
    assert len(external) == count
    assert not events(page)
    page.context.close()


def test_no_javascript_and_rejected_consent_do_not_block_demo(browser, measured_demo):
    context = browser.new_context(java_script_enabled=False)
    requests = []
    context.on("request", lambda request: requests.append(request.url))
    page = context.new_page()
    page.goto(measured_demo.url + "/")
    page.locator('form[action="/demo/starten"] button').click()
    expect(page.locator("main article.card").first).to_be_visible()
    assert not any("google" in url for url in requests)
    context.close()


@pytest.mark.parametrize("value", ["garbage", '{"revision":"old","choice":"analytics","at":1}',
                                    '{"revision":"9.2-v1","choice":"analytics","at":1}'])
def test_invalid_or_expired_consent_never_loads_google(browser, measured_demo, value):
    context = browser.new_context()
    context.add_cookies([{"url": measured_demo.url, "name": "inboxstride_demo_consent", "value": value}])
    requests = []
    context.route("https://**/*", lambda route: (requests.append(route.request.url), route.abort()))
    page = context.new_page()
    page.goto(measured_demo.url + "/")
    expect(page.locator("[data-demo-consent]")).to_be_visible()
    assert not requests
    context.close()


def test_consent_with_blocked_storage_and_changed_choice(browser):
    from conftest import STATIC
    from mailhelp.web.demo_analytics import consent_panel

    context = browser.new_context()
    page = Page(context.new_page(), "desktop")
    calls = []

    def respond(route):
        url = route.request.url
        if url.endswith("/demo-analytics.js"):
            route.fulfill(path=STATIC / "demo-analytics.js", content_type="application/javascript")
        elif url.startswith("https://www.googletagmanager.com/"):
            calls.append(url)
            route.fulfill(content_type="application/javascript", body="window.syntheticGoogle = true;")
        else:
            body = "" if url.endswith("/plain") else consent_panel("G-DEMO1234", False)
            route.fulfill(content_type="text/html", body='<main data-demo-stage="2"></main>' + body +
                          '<script src="/demo-analytics.js"></script>')

    context.route("**/*", respond)
    try:
        page.goto("https://demo.example.test/plain")
        assert not calls and not events(page)
        page.add_init_script("""Object.defineProperty(window, 'sessionStorage', {
            get() {throw new Error('blocked')}});
            Object.defineProperty(document, 'cookie', {get() { return '' }, set() {throw new Error('blocked')}});""")
        page.goto("https://demo.example.test/start")
        page.locator("[data-demo-accept]").click()
        page.wait_for_function("() => window.syntheticGoogle === true")
        assert [e[1] for e in events(page)] == ["demo_reset"]
        assert len(calls) == 1
        page.collect()
        with page.expect_navigation():
            page.evaluate("window.dispatchEvent(new Event('focus'))")
        expect(page.locator("[data-demo-consent]")).to_be_visible()
        assert len(calls) == 1 and not events(page)
        assert not page.errors
    finally:
        page.context.close()
