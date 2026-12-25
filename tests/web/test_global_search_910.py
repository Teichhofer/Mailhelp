"""9.10.8 (Planung 9.10, AP 19): one search over mails, tasks, events and settings.

A word finds hits in all four areas with direct links; a deleted mail takes its preview texts and counts
along; a customer sees only what it may open; a mailbox filter applies to mails and their entries. The
search is local and calls no AI service. Synthetic data only; nothing is written to a calendar or task list.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

from mailhelp import state_names
from tests.fakes.customer_mode import signed_in
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import ACCOUNT, mail_id, proposal, save_mail

CET = timezone(timedelta(hours=1))


def stored(web, number=50, subject="Neue Zeitzone im Hort", *, word="Zeitzone"):
    task = proposal(number, "aufgabe", title=f"{word} im Hort prüfen", due="2027-01-08", status="created")
    event = proposal(number, "termin", kind="event", title=f"Elternabend {word}", location="Aula",
                     start=datetime(2027, 1, 9, 19, tzinfo=CET), end=datetime(2027, 1, 9, 20, tzinfo=CET))
    save_mail(web.store, number, "Hort <hort@example.test>", subject, [task, event], text=f"Bitte die {word} beachten.")
    return mail_id(number)


def search(browser, query):
    response = browser.request("GET", "/suche?" + query)
    assert response.status == 200, response.status
    return response.body.decode()


def counts(page):
    return dict(re.findall(r'<h2 id="suche-([a-z]+)">[^<]*<span class="count">(\d+)</span>', page))


def test_a_word_finds_mails_tasks_events_and_settings_with_direct_links(web):
    """Acceptance: hits from all four areas, each with its link; no AI service is involved."""
    mail = stored(web)
    budget = web.store.peek("llm-budget")
    page = search(web.browser, "q=zeitzone")
    found = counts(page)
    assert set(found) == {"mails", "task", "event", "settings"} and all(int(value) >= 1 for value in found.values())
    assert f'href="/mail/{mail}">Neue Zeitzone im Hort</a>' in page
    assert f'href="/vorschlag/{mail}/aufgabe">Zeitzone im Hort prüfen</a>' in page
    assert f'href="/vorschlag/{mail}/termin">Elternabend Zeitzone</a>' in page
    assert 'href="/einstellungen/allgemein#einstellung-' in page or 'href="/einstellungen' in page
    assert "<mark>" in page and "08.01.2027" in page and "09.01.2027, 19:00 Uhr" in page
    assert "Gefunden in" in page and web.store.peek("llm-budget") == budget
    # The place of an event is searched too; a word nowhere found says so per area.
    assert f'/vorschlag/{mail}/termin"' in search(web.browser, "q=aula")
    assert search(web.browser, "q=xyzzy").count("Keine Treffer.") == 4


def test_a_deleted_mail_takes_its_previews_and_counts_along(web):
    mail = stored(web)
    before = counts(search(web.browser, "q=zeitzone"))
    (web.store.directory / f"mail-{mail}.json").unlink()
    web.store.archive_revision += 1  # as a deletion through the store does
    page = search(web.browser, "q=zeitzone")
    after = counts(page)
    assert "Zeitzone im Hort prüfen" not in page and "Elternabend Zeitzone" not in page and "Hort</a>" not in page
    assert int(after["task"]) == int(before["task"]) - 1 and int(after["event"]) == int(before["event"]) - 1
    assert int(after["mails"]) == int(before["mails"]) - 1


def test_a_customer_sees_only_settings_it_may_open(web):
    from mailhelp.web.permissions import customer_may_link

    stored(web)
    operator = search(web.browser, "q=zeit")
    web.auth.enter_customer_mode("kunde-a")
    customer = search(signed_in(web), "q=zeit")
    links = re.findall(r'<section aria-labelledby="suche-settings">.*?</section>', customer, re.S)[0]
    hrefs = re.findall(r'href="([^"]+)"', links)
    assert hrefs and all(customer_may_link(href) for href in hrefs)
    assert int(counts(customer)["settings"]) < int(counts(operator)["settings"])
    # Since 10.7.3 the full list is a page of this search, with the same limits.
    assert re.search(r'href="/suche\?q=zeit&amp;bereich=settings">Alle \d+ Treffer in Einstellungen</a>', links)


def test_the_mailbox_filter_applies_to_mails_and_their_entries(web):
    stored(web)
    web.site.archive.queries.mailboxes = {ACCOUNT: (1, "Privat"), "arbeit": (2, "Arbeit")}
    page = search(web.browser, "q=zeitzone")
    assert '<select name="postfach">' in page and ">Alle Postfächer</option>" in page
    other = counts(search(web.browser, "q=zeitzone&postfach=2"))
    assert other["mails"] == other["task"] == other["event"] == "0"
    own = counts(search(web.browser, "q=zeitzone&postfach=1"))
    assert own["task"] == own["event"] == "1"
    unknown = search(web.browser, "q=zeitzone&postfach=9")  # since 10.7.3 it never falls back to all mailboxes
    assert counts(unknown) == {} and "Es wurde nichts durchsucht." in unknown and counts(page)["mails"] == "1"


def test_many_hits_link_to_the_full_lists(web):
    for number in range(50, 57):
        stored(web, number, f"Hortbrief {number}")
    page = search(web.browser, "q=zeitzone")
    assert counts(page)["mails"] == "7" and "Alle 7 Treffer in Mails</a>" in page
    assert '<a href="/suche?q=zeitzone&amp;bereich=mails">' in page and "Alle 7 Treffer in Aufgaben</a>" in page
    assert re.search(r'<a href="/suche\?q=zeit&amp;bereich=settings">Alle \d+ Treffer in Einstellungen</a>',
                     search(web.browser, "q=zeit"))
    web.site.archive.queries.mailboxes = {ACCOUNT: (1, "Privat"), "arbeit": (2, "Arbeit")}
    assert '<a href="/suche?q=zeitzone&amp;bereich=mails&amp;postfach=1">' in search(web.browser, "q=zeitzone&postfach=1")


def test_an_empty_query_explains_and_stored_proposals_are_read_once(web, monkeypatch):
    page = search(web.browser, "q=++")
    assert "Gib ein Suchwort ein. Die Suche läuft lokal, ohne KI." in page and "suche-mails" not in page
    assert 'class="filters global-search" role="search"' in page and 'aria-current="page"' in page
    mail = stored(web)
    (web.store.directory / f"proposal-{'e' * 24}-kaputt.json").write_text("{", encoding="utf-8")
    reads = []
    original = web.store.peek_model
    monkeypatch.setattr(web.store, "peek_model", lambda name, *args: reads.append(name) or original(name, *args))
    first = web.site.global_search.proposals()
    assert f"proposal-{mail}-aufgabe" in reads and f"proposal-{'e' * 24}-kaputt" in reads
    assert not any(state_names.is_proposal_snapshot(name) for name in reads)
    reads.clear()
    assert len(web.site.global_search.proposals()) == len(first) and reads == []
