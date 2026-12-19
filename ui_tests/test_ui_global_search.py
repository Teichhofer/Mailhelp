"""9.10.8 (Planung 9.10, AP 19): the global search in real browsers (desktop and iPhone).

A word from the navigation's search page finds a mail, its task and event and a setting, each a working link;
an unknown word says so per area. Synthetic data only; nothing is written to a calendar or task list.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from tests.scenarios.web_scenario import mail_id, proposal, save_mail

CET = timezone(timedelta(hours=1))


def test_one_word_finds_all_four_areas_and_each_hit_opens(page, mailhelp):
    task = proposal(50, "aufgabe", title="Zeitzone im Hort prüfen", due="2027-01-08", status="created")
    event = proposal(50, "termin", kind="event", title="Elternabend Zeitzone", location="Aula",
                     start=datetime(2027, 1, 9, 19, tzinfo=CET), end=datetime(2027, 1, 9, 20, tzinfo=CET))
    save_mail(mailhelp.store, 50, "Hort <hort@example.test>", "Neue Zeitzone im Hort", [task, event],
              text="Bitte die Zeitzone beachten.")
    mailhelp.site.refresh_overview()
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/suche")
    expect(page.get_by_text("Gib ein Suchwort ein. Die Suche läuft lokal, ohne KI.")).to_be_visible()
    page.get_by_label("Suchwort").fill("zeitzone")
    page.get_by_role("button", name="Suchen", exact=True).click()
    for key in ("mails", "task", "event", "settings"):
        expect(page.locator(f"#suche-{key}")).to_be_visible()
    expect(page.locator("#suche-mails .count")).to_have_text("1")
    assert audit(page, "globale-suche-" + page.device, page.mobile) == []
    page.get_by_role("link", name="Zeitzone im Hort prüfen").click()
    expect(page.page).to_have_url(f"{mailhelp.url}/vorschlag/{mail_id(50)}/aufgabe")
    page.go_back()
    page.get_by_role("link", name="Neue Zeitzone im Hort").click()
    expect(page.page).to_have_url(f"{mailhelp.url}/mail/{mail_id(50)}")
    page.goto(mailhelp.url + "/suche?q=xyzzy")
    expect(page.get_by_text("Keine Treffer.")).to_have_count(4)
    assert page.errors == []
