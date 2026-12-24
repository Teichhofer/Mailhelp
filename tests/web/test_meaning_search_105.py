"""10.5.3 (Planung 10.5, AP 25): archive questions found by meaning on the archive page.

Mailbox, period and permission limit the mails before any hit is chosen; a deleted mail is no source and its
derived concepts are dropped; when the extension fails, the word search still answers. Synthetic data only.
"""
from __future__ import annotations

from datetime import date
from html import unescape

import pytest

from mailhelp.review import meaning
from mailhelp.web.archive_questions_site import PATH
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import ACCOUNT, NOW, mail_id, save_mail

SCHOOL_ACCOUNT = "c" * 24
TRIP = "Wann ist die Exkursion?"


@pytest.fixture
def site(web):
    page = web.site.archive_questions
    page.today = lambda zone: NOW.date()
    save_mail(web.store, 70, "Schule <info@schule.test>", "Klasse 3a", [],
              text="Liebe Eltern,\nam Dienstag geht die 3a auf einen Ausflug in den Tierpark.")
    save_mail(web.store, 71, "Schule <info@schule.test>", "Elternabend", [],
              text="Der Elternabend der 3a ist am Donnerstag. Bitte die Exkursion besprechen.")
    web.store.archive_revision += 1
    return page


def ask(web, question: str) -> str:
    fields = web.form(PATH, action=f"{PATH}/fragen")
    assert web.browser.request("POST", f"{PATH}/fragen", {**fields, "frage": question}).status == 303
    return unescape(web.browser.request("GET", PATH).body.decode())


def test_acceptance_a_trip_is_found_for_an_excursion_with_its_statement_and_source(web, site):
    shown = ask(web, TRIP)
    # The word search finds the mail that says "Exkursion"; the meaning search adds the one about the trip.
    assert f'href="/mail/{mail_id(71)}"' in shown and f'href="/mail/{mail_id(70)}"' in shown
    assert "am Dienstag geht die 3a auf einen Ausflug in den Tierpark." in shown
    assert shown.count("nach Bedeutung gefunden") == 1


def test_acceptance_no_hit_comes_from_a_locked_mailbox_or_a_deleted_mail(web, site):
    web.site.views.mailboxes = web.site.archive.queries.mailboxes = {
        ACCOUNT: (1, "Familie"), SCHOOL_ACCOUNT: (2, "Schule")}
    stored = web.store.peek(f"mail-{mail_id(70)}")
    web.store.save(f"mail-{mail_id(70)}", {**stored, "imap": {**stored["imap"], "account_id": SCHOOL_ACCOUNT}})
    web.store.archive_revision += 1
    fields = web.form(PATH, action=f"{PATH}/quellen")
    assert web.browser.request("POST", f"{PATH}/quellen", {**fields, "postfach-1": "1", "zurueck": "12",
                                                                      "voraus": "12"}).status == 303
    shown = ask(web, "When is the field trip?")
    assert f'href="/mail/{mail_id(70)}"' not in shown and "Tierpark" not in shown
    # A deleted mail is no source; what was derived from it is dropped.
    web.site.views.mailboxes = web.site.archive.queries.mailboxes = {}
    web.store.delete(f"mail-{mail_id(71)}")
    web.store.archive_revision += 1
    shown = ask(web, "When is the field trip?")
    assert f'href="/mail/{mail_id(71)}"' not in shown and "Elternabend der 3a" not in shown
    assert mail_id(71) not in site.meaning._mails


def test_acceptance_the_word_search_still_answers_when_the_meaning_search_fails(web, site, monkeypatch):
    def broken(*_args, **_kwargs):
        raise RuntimeError("Wortfeld nicht lesbar")
    monkeypatch.setattr(site.meaning, "search", broken)
    shown = ask(web, TRIP)
    assert f'href="/mail/{mail_id(71)}"' in shown and f'href="/mail/{mail_id(70)}"' not in shown
    assert "Die Suche nach Bedeutung ist gerade nicht verfügbar; gezeigt sind die Treffer der Wortsuche." in shown


def test_a_question_for_events_with_events_found_needs_no_meaning_search(web, site, monkeypatch):
    calls = []
    monkeypatch.setattr(site.meaning, "search", lambda *args: calls.append(args) or [])
    monkeypatch.setattr("mailhelp.web.archive_questions_site.answers.events",
                        lambda *args: [meaning_event()])
    ask(web, "Welche Termine gibt es?")
    assert calls == []


def meaning_event():
    from mailhelp.review.archive_answers import Evidence
    return Evidence(id="", mail_id=mail_id(71), kind="event", title="Elternabend", when=date(2026, 10, 15),
                    received=NOW, mails=(mail_id(71),))


def test_mails_outside_the_period_and_without_a_date_are_not_searched(web, site):
    items = {"a": {"id": "a", "received": None, "subject": "x", "updated": "1", "fields": [("Mailtext", "Ausflug")]},
             "b": {"id": "b", "received": "2020-01-01T00:00:00+00:00", "subject": "x", "updated": "1",
                   "fields": [("Mailtext", "Ausflug")]}}
    from mailhelp.review.archive_answers import Period
    assert site.by_meaning(TRIP, items, Period(date(2026, 1, 1), date(2026, 12, 31), False), set()) == []


# --- the word field ------------------------------------------------------------------------------------------

def test_base_forms_parts_and_phrases():
    assert meaning.base("kostet") == "kost" and meaning.base("bus") == "bus"
    assert meaning.concept("klassenausflug") == meaning.concept("exkursion") == meaning.concept("trip")
    assert meaning.concept("tierpark") == "tierpark"
    assert meaning.wanted("When is the field trip next week?") == meaning.wanted("Exkursion")
    assert meaning.wanted("Wann ist es?") == frozenset()


def test_the_index_reads_a_mail_once_per_text_and_honours_skip_and_share():
    index = meaning.Index()
    mail = {"id": "m", "received": "2026-10-01T00:00:00+00:00", "updated": "1",
            "fields": [("Absender", "Ausflug <a@b.test>"), ("Mailtext", "Ein Ausflug.\n\nOhne Kosten.")]}
    assert [hit.mail_id for hit in index.search("Exkursion", {"m": mail})] == ["m"]
    first = index._mails["m"][1]
    assert index.sentences(mail) is first  # unchanged text: not read again
    assert [label for label, *_rest in first] == ["Mailtext", "Mailtext"]  # the sender is no statement
    changed = {**mail, "updated": "2", "fields": [("Mailtext", "Nichts dergleichen.")]}
    assert index.search("Exkursion", {"m": changed}) == []
    assert index.search("Exkursion", {"m": mail}, {"m"}) == []
    assert index.search("Exkursion Theater Konzert", {"m": mail}) == []  # one of three is below the share
    assert index.search("Wann ist es?", {"m": mail}) == []
    newer = {**mail, "id": "n", "received": "2026-10-02T00:00:00+00:00"}
    assert [hit.mail_id for hit in index.search("Exkursion", {"m": mail, "n": newer})] == ["n", "m"]
