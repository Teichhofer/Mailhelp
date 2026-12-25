"""10.7.3 (Planung 10.7, AP 51): typing errors, exact numbers, own kind of hit, pages and rights. Synthetic data."""
from __future__ import annotations

import re
from html import unescape

import pytest

from mailhelp.domain.archive_questions import ArchiveSources
from mailhelp.persistence import archive_sources
from mailhelp.web import global_search
from tests.fakes.customer_mode import signed_in
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import ACCOUNT, mail_id, proposal, save_mail


def mail(web, number, subject, text="Text der Mail.", proposals=(), received=None, account=ACCOUNT):
    save_mail(web.store, number, "Schule <buero@schule.test>", subject, list(proposals), mail={
        "headers": {"from": "Schule <buero@schule.test>", "subject": subject}, "text": text, "metadata": {},
        "date_header_parsed": received or f"2026-11-{number % 28 + 1:02d}T10:00:00+01:00"})
    if account != ACCOUNT:
        state = web.store.load(f"mail-{mail_id(number)}")
        state["imap"]["account_id"] = account
        web.store.save(f"mail-{mail_id(number)}", state)
    return mail_id(number)


def search(browser, address):
    response = browser.request("GET", address if address.startswith("/") else "/suche?" + address)
    assert response.status == 200
    return unescape(response.body.decode())


def titles(page, area="mails"):
    section = re.search(rf'aria-labelledby="suche-{area}">.*?</section>', page, re.S)
    return re.findall(r'class="row-title" href="[^"]+">([^<]+)<', section.group(0)) if section else None


def test_acceptance_a_typing_error_finds_the_right_word_among_the_first_three(web):
    for number, subject in enumerate(("Elternbrief November", "Elternabend", "Abendmarkt", "Elternzeit"), start=50):
        mail(web, number, subject)
    page = search(web.browser, "q=Elternabned&bereich=mails")
    assert "Elternabend" in titles(page)[:3] and "Elternzeit" not in titles(page)
    assert "Ähnliche Schreibweise" in page and "<mark>Elternabend</mark>" in page


def test_acceptance_the_exact_title_comes_before_its_variants(web):
    subjects = ["Protokoll zum Sommerfest", "Sommerfeste im Vergleich", "Sommerfest", "Sommerfets", "Sommerfest 2027"]
    for number, subject in enumerate(subjects, start=50):
        mail(web, number, subject)
    mail(web, 60, "Rundbrief", "Das Sommerfest entfällt.")
    page = search(web.browser, "q=sommerfest&bereich=mails")
    assert titles(page)[0] == "Sommerfest" and titles(page)[-1] == "Sommerfets"
    assert titles(page)[1:4] == ["Sommerfest 2027", "Protokoll zum Sommerfest", "Sommerfeste im Vergleich"]
    assert titles(page)[4] == "Rundbrief" and page.count("Ähnliche Schreibweise") == 1


def test_acceptance_two_similar_contract_numbers_stay_apart(web):
    mail(web, 50, "Vertrag V-2026-118")
    mail(web, 51, "Vertrag V-2026-1187", "Nachfolger von V-2026-117.")
    assert titles(search(web.browser, "q=V-2026-118&bereich=mails")) == ["Vertrag V-2026-118"]
    assert titles(search(web.browser, "q=V-2026-1187&bereich=mails")) == ["Vertrag V-2026-1187"]


def test_mails_of_the_same_meaning_are_a_kind_of_their_own_after_all_others(web):
    mail(web, 50, "Wandertag", "Am Montag machen wir eine Exkursion in den Zoo.")
    mail(web, 51, "Ausflug")
    page = search(web.browser, "q=Ausflug&bereich=mails")
    assert titles(page) == ["Ausflug", "Wandertag"] and page.count("Sinngleich") == 1
    assert titles(search(web.browser, "q=%22Ausflug%22&bereich=mails")) == ["Ausflug"]
    # Only the mailboxes allowed as sources; the words themselves are still found.
    web.store.save(archive_sources.STATE, ArchiveSources(all_mailboxes=False, mailboxes=[2]).model_dump(mode="json"))
    assert titles(search(web.browser, "q=Ausflug&bereich=mails")) == ["Ausflug"]


def test_a_failing_search_by_meaning_leaves_the_word_search(web, monkeypatch):
    mail(web, 51, "Ausflug")
    events = []
    monkeypatch.setattr(web.site.logger, "event", lambda *args, **fields: events.append((*args, fields)))
    monkeypatch.setattr(web.site.archive_questions.meaning, "search", lambda *_args: 1 / 0)
    assert titles(search(web.browser, "q=Ausflug&bereich=mails")) == ["Ausflug"]
    assert ("WARNING", "web", "search_meaning_failed", {"error": "ZeroDivisionError"}) in events


def test_acceptance_pages_show_every_hit_once_even_if_a_mail_arrives_in_between(web):
    expected = {f"Rundbrief Nummer {number}" for number in range(50, 110)}
    for number in range(50, 110):
        mail(web, number, f"Rundbrief Nummer {number}", received="2026-11-05T10:00:00+01:00")
    page, seen = search(web.browser, "q=rundbrief&bereich=mails"), []
    assert "Treffer 1 bis 25 von 60" in page and ">Zurück</a>" not in page
    seen += titles(page)
    mail(web, 110, "Rundbrief ganz neu", received="2026-12-24T10:00:00+01:00")
    addresses = []
    while more := re.search(r'href="([^"]+)">Weiter</a>', page):
        addresses.append(more.group(1))
        page = search(web.browser, more.group(1))
        seen += titles(page)
    assert len(seen) == len(set(seen)) == 60 and set(seen) == expected and len(addresses) == 2
    assert "Treffer 52 bis 61 von 61" in page
    back = search(web.browser, re.search(r'href="([^"]+)">Zurück</a>', page).group(1))
    assert "Treffer 27 bis 51 von 61" in back
    first = search(web.browser, re.search(r'href="([^"]+)">Zurück</a>', back).group(1))
    assert "Treffer 2 bis 26 von 61" in first
    start = search(web.browser, re.search(r'href="([^"]+)">Zurück</a>', first).group(1))
    assert titles(start)[0] == "Rundbrief ganz neu" and "Treffer 1 bis 25 von 61" in start
    assert titles(search(web.browser, "q=rundbrief&bereich=mails&nach=quatsch")) == titles(start)
    end = search(web.browser, "q=rundbrief&bereich=mails&nach=9.0.0.x")
    assert titles(end) == [] and "Treffer 61 bis 61 von 61" in end


def test_acceptance_a_removed_right_works_at_once(web):
    entry = proposal(50, "probe", title="Chorprobe", due="2026-12-30")
    mail(web, 50, "Chorprobe", proposals=[entry])
    web.site.archive.queries.mailboxes = {ACCOUNT: (1, "Privat"), "arbeit": (2, "Arbeit")}
    page = search(web.browser, "q=chorprobe&postfach=1")
    assert titles(page) == ["Chorprobe"] == titles(page, "task")
    web.site.archive.queries.mailboxes = {"arbeit": (2, "Arbeit"), "drei": (3, "Verein")}
    page = search(web.browser, "q=chorprobe&postfach=1")
    assert "Auf dieses Postfach hast du keinen Zugriff mehr. Es wurde nichts durchsucht." in page
    assert titles(page) is None and "Chorprobe" not in page
    assert "Diesen Bereich gibt es für dich nicht." in search(web.browser, "q=chorprobe&bereich=geheim")


def test_a_customer_gets_only_its_settings_also_for_a_typing_error(web):
    page = search(web.browser, "q=Zugangsdatne&bereich=settings")
    assert "Ähnliche Schreibweise" in page and any("ugangsdaten" in title for title in titles(page, "settings"))
    web.auth.enter_customer_mode("kunde-a")
    customer = search(signed_in(web), "q=Zugangsdatne&bereich=settings")
    assert 'href="/einstellungen/zugangsdaten' not in customer
    assert '<option value="settings" selected>' in customer


def test_an_area_the_role_may_not_open_is_not_searched(web, monkeypatch):
    mail(web, 50, "Chorprobe")
    monkeypatch.setattr(global_search, "customer_may_link", lambda href: href != "/mails")
    web.auth.enter_customer_mode("kunde-a")
    customer = signed_in(web)
    assert titles(search(customer, "q=chorprobe")) is None
    assert "Diesen Bereich gibt es für dich nicht." in search(customer, "q=chorprobe&bereich=mails")


@pytest.mark.parametrize("kind", ["task", "event"])
def test_tasks_and_events_are_ranked_too(web, kind):
    times = {"start": "2026-12-30T10:00:00+01:00", "end": "2026-12-30T11:00:00+01:00"} if kind == "event" else {
        "due": "2026-12-30"}
    mail(web, 50, "Brief", proposals=[proposal(50, f"p{index}", kind=kind, title=title, **times) for index, title in
                                      enumerate(("Zeugniss abholen", "Zeugnis", "Zeugnis Kopie"))])
    page = search(web.browser, f"q=Zeugnsi&bereich={kind}")
    assert set(titles(page, kind)) == {"Zeugnis", "Zeugnis Kopie"}
    assert titles(search(web.browser, f"q=Zeugnis&bereich={kind}"), kind)[0] == "Zeugnis"


def test_a_mail_without_a_date_comes_last(web):
    mail(web, 50, "Notiz eins", received="unbekannt")
    mail(web, 51, "Notiz zwei")
    assert titles(search(web.browser, "q=notiz&bereich=mails")) == ["Notiz zwei", "Notiz eins"]
