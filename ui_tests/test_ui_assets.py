"""The first navigation after an update must escape an older worker's shell cache."""
import hashlib

from playwright.sync_api import expect

from conftest import DEVICES, Page, sign_in, wait_until


def test_regression_v632_first_navigation_uses_new_css_with_old_worker(browser, mailhelp):
    app = mailhelp.site.app
    css = app.assets["app.css"]

    def stylesheet(content):
        app.assets["app.css"] = content
        if hasattr(app, "asset_urls"):
            app.asset_urls["app.css"] = "/static/app.css?v=" + hashlib.sha256(content).hexdigest()[:16]

    stylesheet(css + b"\n:root { --v632-marker: old; } .swipeable article.card { touch-action:auto; }")
    context = browser.new_context(service_workers="allow", **DEVICES["mobile"])
    page = Page(context.new_page(), "mobile")
    try:
        sign_in(page, mailhelp)
        # 8.7.13: bounded, unlike evaluate, which waits for a worker that never activates without a limit.
        wait_until(page, "() => navigator.serviceWorker.ready.then(() => true)")
        page.reload()
        marker = "getComputedStyle(document.documentElement).getPropertyValue('--v632-marker').trim()"
        assert page.evaluate(marker) == "old"
        # The old controller handles the first navigation, before a new worker can take over.
        stylesheet(css + b"\n:root { --v632-marker: new; }")
        page.reload()
        assert page.evaluate(marker) == "new"
        expect(page.locator(".swipeable article.card").first).to_have_css("touch-action", "pan-y pinch-zoom")
    finally:
        page.context.close()


def test_every_served_script_is_packaged_and_measured():
    from conftest import COVERED_SCRIPTS, STATIC, Coverage
    from mailhelp.web.app import ROOT_FILES, STATIC_FILES

    scripts = {name for name in STATIC_FILES | ROOT_FILES if name.endswith(".js")}
    assert scripts == {file.name for file in STATIC.glob("*.js")}
    assert scripts == set(COVERED_SCRIPTS)
    assert Coverage().uncovered() == dict.fromkeys(scripts, ["nie geladen"])


def test_oauth_redirect_and_confirmation_use_the_current_origin(browser):
    from conftest import STATIC

    context = browser.new_context()
    page = Page(context.new_page(), "desktop")
    origin = "https://auth.example.test"
    received = []

    def respond(route):
        request = route.request
        if request.url.endswith("/oauth.js"):
            route.fulfill(path=STATIC / "oauth.js", content_type="application/javascript")
            return
        received.append((request.method, request.url))
        markup = {
            "/fragment": '<a href="#done" data-oauth-return>Return</a>',
            "/form": '<form data-oauth-continue onsubmit="document.title=\'sent\'; return false"></form>',
            "/return": '<a href="/finished" data-oauth-return>Return</a>',
            "/continue": '<form method="post" action="/confirmed" data-oauth-continue></form>',
        }.get(request.url.removeprefix(origin), "<p>Done</p>")
        route.fulfill(content_type="text/html", body=markup + '<script src="/oauth.js"></script>')

    context.route("**/*", respond)
    try:
        page.goto(origin + "/fragment")
        page.wait_for_url(origin + "/fragment#done")
        page.goto(origin + "/form")
        expect(page.page).to_have_title("sent")
        received.clear()
        page.goto(origin + "/return", wait_until="commit")
        page.wait_for_url(origin + "/finished")
        page.goto(origin + "/continue", wait_until="commit")
        page.wait_for_url(origin + "/confirmed")
        assert received == [("GET", origin + "/return"), ("GET", origin + "/finished"),
                            ("GET", origin + "/continue"), ("POST", origin + "/confirmed")]
        assert not page.errors
    finally:
        page.context.close()
