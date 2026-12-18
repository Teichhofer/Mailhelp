"""9.10.1 (Planung 9.10, AP 13): the connections page on desktop and phone, also without JavaScript."""
from playwright.sync_api import expect

from checks import audit
from conftest import sign_in


def test_every_connection_is_listed_and_checked_alone(page, setup_server):
    sign_in(page, setup_server)
    page.goto(setup_server.url + "/einstellungen")
    page.locator('main a[href="/einstellungen/verbindungen"]').click()
    expect(page.get_by_role("heading", name="Verbindungen", exact=True)).to_be_visible()
    mailbox = page.locator("article.connection-card").first
    expect(mailbox.locator(".conn-state")).to_be_visible()
    for scheme in ("light", "dark"):
        page.emulate_media(color_scheme=scheme)
        assert audit(page, f"connections-{scheme}-" + page.device, page.mobile) == []
    mailbox.get_by_role("button", name="Jetzt prüfen", exact=True).click()
    expect(page.get_by_role("heading", name="Verbindungen", exact=True)).to_be_visible()
    assert page.url.endswith("/einstellungen/verbindungen")
    assert page.errors == [] and setup_server.writer.created == []


def test_the_connections_page_works_without_javascript(browser, setup_server):
    context = browser.new_context(java_script_enabled=False)
    page = context.new_page()
    try:
        sign_in(page, setup_server)
        page.goto(setup_server.url + "/einstellungen/verbindungen")
        page.locator("article.connection-card").first.get_by_role("button", name="Jetzt prüfen").click()
        expect(page.get_by_role("heading", name="Verbindungen", exact=True)).to_be_visible()
    finally:
        context.close()
