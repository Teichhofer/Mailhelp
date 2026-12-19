"""9.9.6 (AP 03): pages without their own refresh signal follow their notices (desktop and iPhone)."""
from __future__ import annotations

from playwright.sync_api import expect

from conftest import sign_in

MISSING = {"service": "google_calendar", "cause": "target_missing", "profile": 1}
NOTICES = "**/api/stand?seite=hinweise"


def refresh(page):
    """What app.js does when the app returns to the foreground."""
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")


def kept(page):
    """Ask for the notices once; whether the page stayed instead of reloading itself."""
    page.evaluate("window.kept = true")
    with page.expect_response(NOTICES):
        refresh(page)
    page.wait_for_timeout(300)
    # The guard ran in this document; a later reload by the page itself replaces it before the harness collects.
    page.collect()
    return page.evaluate("window.kept === true")


def test_a_page_without_own_state_follows_its_notices_but_keeps_changed_choices(page, mailhelp):
    sign_in(page, mailhelp)
    page.goto(f"{mailhelp.url}/verlauf")
    body, banner = page.locator("body"), page.locator("[data-banner^='access:google_calendar']")
    assert body.get_attribute("data-state-url") == "/api/stand?seite=hinweise"
    with page.expect_response(NOTICES) as unchanged:
        refresh(page)
    assert unchanged.value.json() == {"notices": body.get_attribute("data-notices"),
                                      "revision": unchanged.value.json()["revision"]}  # 9.10.5
    expect(banner).to_have_count(0)
    metrics = mailhelp.site.archive.metrics
    metrics.observe("access_check_failed", MISSING)
    with page.expect_navigation():
        refresh(page)
    expect(banner).to_have_count(1)
    # The target is chosen meanwhile: a changed switch or choice is never lost, the reload waits.
    page.evaluate("""() => { const box = document.createElement('input'); box.type = 'checkbox';
        box.setAttribute('aria-label', 'Auswahl'); const choice = document.createElement('select');
        choice.setAttribute('aria-label', 'Ziel'); choice.innerHTML = '<option>A</option><option>B</option>';
        document.querySelector('main').append(box, choice); }""")
    metrics.observe("binding_activated", {"service": "google_calendar", "profile": 1, "binding_generation": "g2"})
    page.get_by_label("Auswahl").check()
    assert kept(page)
    page.get_by_label("Auswahl").uncheck()
    page.get_by_label("Ziel").select_option("B")
    assert kept(page)
    page.get_by_label("Ziel").select_option("A")
    with page.expect_navigation():
        refresh(page)
    expect(banner).to_have_count(0)
    assert page.errors == []
