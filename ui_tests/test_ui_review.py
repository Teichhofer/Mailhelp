"""Overview, proposal detail and status pages in the browser (desktop and iPhone)."""
from __future__ import annotations

import pytest
from playwright.sync_api import expect

from checks import audit
from conftest import item, sign_in
from tests.scenarios.web_scenario import mail_id, proposal, save_mail


@pytest.mark.smoke
def test_overview_is_readable_and_mail_content_stays_inert(page, mailhelp):
    dialogs = []
    page.on("dialog", lambda dialog: (dialogs.append(dialog.message), dialog.dismiss()))
    sign_in(page, mailhelp)
    cards = page.locator("article.card")
    expect(cards.first).to_contain_text("Vereinsnachrichten Oktober")
    expect(page.locator("article.current")).to_contain_text("Elternabend Klasse 4b")
    assert audit(page, f"uebersicht-{page.device}", page.mobile) == []
    # Script and link in mail content are shown as text, never executed or clickable.
    malicious = page.locator(f"#v-{mail_id(4)}-boese")
    expect(malicious).to_contain_text('Rechnung <script>alert("x")</script> prüfen')
    assert malicious.locator("a[href^='https://evil']").count() == 0
    long_card = item(page, f"#v-{mail_id(1)}-elternabend")
    if page.mobile:
        long_card.locator(".card-context > summary").click()
    long_card.get_by_text("Beleg vollständig anzeigen").click()
    expect(long_card.locator("details .full")).to_be_visible()
    assert dialogs == [] and page.errors == []


def test_detail_and_status_pages(page, mailhelp):
    sign_in(page, mailhelp)
    page.get_by_role("link", name="Elternabend Klasse 4b").click()
    # On the desktop the detail page appears in the split view next to the list.
    scope = page.locator(".detail-pane") if page.device == "desktop" else page
    expect(scope.get_by_role("heading", name="Termin")).to_be_visible()
    scope.get_by_text("Beleg vollständig anzeigen").click()
    assert audit(page, f"detail-{page.device}", page.mobile) == []
    if page.mobile:  # 6.2.8: on phones the status page is under "Mehr"
        page.locator("nav.tab-bar").get_by_text("Mehr", exact=True).click()
    page.get_by_role("link", name="Status").click()
    # The per-mailbox card and the aggregate in the details agree for this single mailbox.
    expect(page.locator("section.card .stat").filter(has_text="Warten auf dich")).to_contain_text("4")
    expect(page.locator("details.status-details .stat").filter(has_text="Warten auf dich")).to_contain_text("4")
    assert audit(page, f"status-{page.device}", page.mobile) == []
    page.goto(f"{mailhelp.url}/vorschlag/{mail_id(5)}/turnen")
    expect(page.get_by_role("link", name="Im Kalender öffnen")).to_be_visible()
    assert audit(page, f"detail-angelegt-{page.device}", page.mobile) == []
    assert page.errors == []


def refresh(page):
    """What app.js does when the app returns to the foreground."""
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")


def test_overview_refreshes_itself_but_never_discards_typed_text(page, mailhelp):
    sign_in(page, mailhelp)
    badge = page.locator("#verbindung")
    # Wait for the state request as well as health before simulating the next event.
    with page.expect_response("**/api/stand") as unchanged:
        refresh(page)
    assert unchanged.value.json()["fingerprint"] == page.locator("body").get_attribute("data-fingerprint")
    expect(badge).to_have_text("● Verbunden")
    # A failing or refused state request does not reload.
    # The PC is unreachable: both requests of the foreground check fail. (Failing only
    # /api/stand raced with a successful /health that rightly shows "Verbunden".)
    page.route("**/api/stand", lambda route: route.abort())
    page.route("**/health", lambda route: route.abort())
    refresh(page)
    expect(badge).to_have_text("PC nicht erreichbar")
    page.wait_for_timeout(200)
    expect(badge).to_have_text("PC nicht erreichbar")
    page.unroute("**/api/stand")
    page.unroute("**/health")
    # Chrome reports each aborted request, sometimes late (under parallel load up to seconds) or only once.
    for _ in range(50):
        if len(page.errors) >= 2:
            break
        page.wait_for_timeout(100)
    assert page.errors and set(page.errors) == {"Failed to load resource: net::ERR_FAILED"}
    page.errors.clear()
    # 9.10.5: a refused state request ends the session view (ui_tests/test_ui_live_results.py).
    # In the background nothing is checked.
    page.evaluate("Object.defineProperty(document, 'visibilityState', {value: 'hidden', configurable: true})")
    refresh(page)
    page.evaluate("Object.defineProperty(document, 'visibilityState', {value: 'visible', configurable: true})")
    save_mail(mailhelp.store, 9, "Hort <hort@x.test>", "Ferienbetreuung",
              [proposal(9, "hort", title="Anmeldung Ferienbetreuung abgeben", due="2026-10-24")])
    # 4.4: state requests read the operator's published read model; publish it now
    # instead of racing the simulated operator loop.
    mailhelp.site.refresh_overview()
    # Typed text is kept: only a hint appears.
    page.evaluate("""() => { const field = document.createElement('textarea');
        field.setAttribute('aria-label', 'Notiz'); field.value = 'nicht verlieren';
        document.querySelector('main').append(field); }""")
    refresh(page)
    expect(badge).to_have_text("Neue Daten – bitte neu laden")
    assert audit(page, f"neue-daten-{page.device}", page.mobile) == []
    page.evaluate("document.querySelector('textarea[aria-label=Notiz]').value = ''")

    # The automatic reload is answered once with 204 so the document stays and
    # its script coverage can be read; then the page is loaded normally.
    reloads = []

    def hold(route):
        if route.request.resource_type == "fetch":
            route.fallback()
            return
        reloads.append(route.request.url)
        route.fulfill(status=204)

    page.route(f"{mailhelp.url}/", hold)
    refresh(page)
    # 9.10.5: every device loads the new item in place instead of reloading.
    expect(page.locator(".master-pane").get_by_text("Anmeldung Ferienbetreuung abgeben")).to_be_visible()
    expect(page.get_by_label("Notiz")).to_have_count(0)
    page.wait_for_timeout(300)
    assert reloads == []
    page.unroute(f"{mailhelp.url}/")
    page.reload()
    expect(page.get_by_text("Anmeldung Ferienbetreuung abgeben")).to_be_visible()
    assert page.errors == []



def test_read_only_privacy_from_settings(page, mailhelp):
    from tests.scenarios.web_scenario import ACCOUNT

    mailhelp.site.privacy.accounts = lambda: {ACCOUNT: (1, "Schule")}
    sign_in(page, mailhelp)
    page.goto(f"{mailhelp.url}/einstellungen?bereich=daten")
    page.get_by_role("link", name="Gespeicherte Daten und Löschfristen", exact=True).click()
    expect(page.get_by_role("heading", name="Postfach Nr. 1 · Schule")).to_be_visible()
    expect(page.get_by_text("Backupfrist unbekannt", exact=False)).to_be_visible()
    assert audit(page, f"datenschutz-{page.device}", page.mobile) == []
    assert page.errors == []
