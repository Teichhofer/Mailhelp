"""9.10.6 (Planung 9.10, AP 11): the personal day overview on the start page (desktop and iPhone).

Today's events, due tasks and open decisions stand above the list, each row links to its source, and a new
entry appears without reloading. Synthetic state only; nothing is written to a calendar or task list.
"""
from __future__ import annotations

from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from tests.scenarios.web_scenario import mail_id, proposal, save_mail

BERLIN = ZoneInfo("Europe/Berlin")


def today() -> date:
    return datetime.now(BERLIN).date()


def test_the_day_overview_links_each_row_and_follows_new_entries(page, mailhelp):
    day = today()
    save_mail(mailhelp.store, 9, "Zoo <zoo@x.test>", "Ausflug", [proposal(
        9, "ausflug", kind="event", title="Ausflug in den Zoo", status="created",
        start=datetime.combine(day, time(12), BERLIN), end=datetime.combine(day, time(13), BERLIN))])
    mailhelp.site.refresh_overview()
    sign_in(page, mailhelp)
    card = page.locator(".day-overview")
    # Folded, the summary names the day; the first decision stays on the first screen.
    expect(card.get_by_role("heading", level=2)).to_have_text(f"Heute, {day:%d.%m.%Y}")
    expect(card.locator("summary")).to_contain_text("1 Termin")
    expect(card.locator(".day-groups")).to_be_hidden()
    card.locator("summary").click()
    events = card.locator(".day-group", has=page.get_by_role("heading", name="Termine heute"))
    expect(events).to_contain_text("Ausflug in den Zoo 12:00 Uhr – 13:00 Uhr")
    decisions = card.locator(".day-group", has=page.get_by_role("heading", name="Heute zu entscheiden"))
    expect(decisions).to_contain_text("offenen Entscheidungen sind heute fällig oder überfällig.")
    assert audit(page, "tagesuebersicht-" + page.device, page.mobile) == []
    # A new overdue task appears in place with the next state request; the opened card stays open.
    page.evaluate("window.kept = true")
    save_mail(mailhelp.store, 10, "Hort <hort@x.test>", "Anmeldung", [proposal(
        10, "anmeldung", title="Anmeldung Hort abgeben", status="created", due=day - timedelta(days=2))])
    mailhelp.site.refresh_overview()  # publish as the operator does
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    tasks = card.locator(".day-group", has=page.get_by_role("heading", name="Fällige Aufgaben"))
    expect(tasks).to_contain_text(f"Anmeldung Hort abgeben überfällig seit {day - timedelta(days=2):%d.%m.%Y}")
    expect(tasks.locator(".badge.warn")).to_have_text("überfällig")
    assert page.evaluate("window.kept === true")
    expect(card.locator(".day-groups")).to_be_visible()
    expect(card.locator("summary")).to_contain_text("(davon 1 überfällig)")
    # Each row leads to its source.
    events.get_by_role("link", name="Ausflug in den Zoo").click()
    expect(page.page).to_have_url(f"{mailhelp.url}/vorschlag/{mail_id(9)}/ausflug")
    expect(page.locator("main")).to_contain_text("Ausflug in den Zoo")
