"""9.10.7 (Planung 9.10, AP 17): mark failed mails by checkbox, one by one or the whole visible page.

The marks are bound to mail and analysis round, survive a page change, and the confirmation names count and
scope. A mail changed before the run is skipped and named; a repeated submission and a full queue lose
nothing unseen. Synthetic failed mails only; nothing is written to a calendar or task list.
"""
from __future__ import annotations

import re
from urllib.parse import urlencode

import pytest

from mailhelp.domain.mail import MailState
from tests.fakes.failed_mails import change, failed_mail
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import mail_id

CHECKBOX = re.compile(r'<input type="checkbox" name="mail" value="([^"]+)" form="fehlerauswahl"[^>]*?( checked)?>')
CARRIED = re.compile(r'<input type="hidden" name="mail" value="([^"]+)">')


def get(web, path, pairs=()):
    query = urlencode(list(pairs))
    return web.browser.request("GET", path + ("&" if "?" in path else "?") + query if query else path)


def html(web, path, pairs=()):
    response = get(web, path, pairs)
    assert response.status == 200, response.status
    return response.body.decode()


def boxes(page):
    return [(value, bool(checked)) for value, checked in CHECKBOX.findall(page)]


def confirm_form(page):
    block = re.search(r'<form method="post" action="/mails/fehler/alle"[^>]*>(.*?)</form>', page, re.S).group(1)
    return dict(re.findall(r'<input type="hidden" name="([^"]+)" value="([^"]*)">', block))


def retries(web):
    return [entry for entry in web.commands._entries() if entry.command.kind.value == "retry_mail"]


def test_three_of_27_marked_across_pages_one_changes_two_run_one_is_named(web):
    """Acceptance: exactly two processed, one reported as skipped; a double submission adds nothing."""
    for number in range(100, 127):
        failed_mail(web.store, number)
    first = html(web, "/mails?state=failed")
    assert len(boxes(first)) == 25 and 'id="fehlerauswahl"' in first
    assert 'formaction="/mails" name="page" value="2"' in first
    picked = [value for value, _checked in boxes(first)[:2]]
    # The page button sends the marks along; page 2 keeps them as hidden values and names them.
    second = html(web, "/mails?state=failed", [("umfang", "auswahl"), *(("mail", value) for value in picked),
                                               ("page", "2")])
    assert len(boxes(second)) == 2 and CARRIED.findall(second) == picked
    assert "Auf anderen Seiten markiert: 2" in second
    third = boxes(second)[0][0]
    marks = [("state", "failed"), ("umfang", "auswahl"), ("aktion", "retry"),
             *(("mail", value) for value in [*picked, third])]
    confirmation = html(web, "/mails/fehler/alle", marks)
    assert "Möchtest du die 3 markierten Mails erneut zur Verarbeitung einreihen?" in confirmation
    assert "<h1>Markierte erneut versuchen</h1>" in confirmation
    form = confirm_form(confirmation)
    assert form["mails"] == ",".join([*picked, third])
    # Back to the list keeps the marks.
    assert "mail=" + picked[0].replace(":", "%3A") in confirmation
    skipped = picked[1].split(":")[0]
    change(web.store, skipped)
    queued = web.browser.request("POST", "/mails/fehler/alle", form)
    assert queued.status == 303
    assert queued.headers["Location"] == f"/mails?state=failed&eingereiht=2&von=3&geaendert={skipped}"
    assert len(retries(web)) == 2
    listing = html(web, queued.headers["Location"])
    number = int(skipped, 16)
    assert "2 Mails eingereiht." in listing
    assert f"Übersprungen, weil inzwischen geändert oder verarbeitet: „Fehler {number}“" in listing
    again = web.browser.request("POST", "/mails/fehler/alle", form).headers["Location"]
    assert again.endswith(f"eingereiht=0&von=3&geaendert={skipped}") and len(retries(web)) == 2
    assert "0 Mails eingereiht. 2 waren bereits eingereiht." in html(web, again)


def test_marking_the_visible_page_keeps_earlier_marks_and_the_page(web):
    for number in range(100, 127):
        failed_mail(web.store, number)
    earlier = boxes(html(web, "/mails?state=failed"))[0][0]
    page = html(web, "/mails?state=failed", [("umfang", "auswahl"), ("mail", earlier), ("markieren", "2")])
    assert "Seite 2" in page and boxes(page) and all(checked for _value, checked in boxes(page))
    assert CARRIED.findall(page) == [earlier]
    assert 'name="markieren" value="2"' in page
    # Back on page 1 the earlier mark is checked; the page-2 marks travel along.
    marks = [("mail", earlier), *(("mail", value) for value, _checked in boxes(page))]
    back = html(web, "/mails?state=failed", [("umfang", "auswahl"), *marks])
    assert dict(boxes(back))[earlier] is True and len(CARRIED.findall(back)) == 2


def test_the_confirmation_names_every_mail_that_cannot_run(web, monkeypatch):
    ready = failed_mail(web.store, 100)
    requested = failed_mail(web.store, 101, requested=True)
    stale = failed_mail(web.store, 102)
    healthy = mail_id(1)  # a stored mail that never failed
    marks = [("umfang", "auswahl"), ("aktion", "retry"), ("mail", f"{ready}:1"), ("mail", f"{requested}:1"),
             ("mail", f"{stale}:0"), ("mail", f"{healthy}:1"), ("mail", "f" * 24 + ":1")]
    page = html(web, "/mails/fehler/alle", marks)
    assert "Möchtest du die 1 markierten Mails erneut" in page and confirm_form(page)["mails"] == f"{ready}:1"
    blocked = re.search(r'<ul class="blocked">(.*?)</ul>', page).group(1)
    assert "„Fehler 101“ – erneuter Versuch bereits angefordert" in blocked
    assert "„Fehler 102“ – inzwischen geändert" in blocked
    assert "nicht mehr fehlgeschlagen" in blocked and "„" + "f" * 24 + "“ – nicht mehr fehlgeschlagen" in blocked
    # Ignoring works for a requested retry; a mail that cannot be rebuilt can only be ignored.
    ignore = html(web, "/mails/fehler/alle", [("umfang", "auswahl"), ("aktion", "ignore"), ("mail", f"{requested}:1")])
    assert "Möchtest du die 1 markierten Mails als nicht verarbeitet ablegen?" in ignore
    monkeypatch.setattr(MailState, "can_retry_processing", property(lambda self: False))
    change(web.store, ready)  # a new round refreshes the list
    only = html(web, "/mails/fehler/alle", [("umfang", "auswahl"), ("aktion", "retry"), ("mail", f"{ready}:2")])
    assert "„Fehler 100“ – nur Ignorieren möglich" in only
    assert "Keine fehlgeschlagene Mail ist für diese Aktion offen." in only
    nothing = html(web, "/mails/fehler/alle", [("state", "failed"), ("umfang", "auswahl"), ("aktion", "ignore")])
    assert "Keine Mail markiert." in nothing and 'href="/mails?state=failed"' in nothing


def test_rows_offer_a_checkbox_only_in_the_failure_list(web):
    failed_mail(web.store, 100, requested=True)
    page = html(web, "/mails?state=failed")
    assert boxes(page) == [(f"{mail_id(100)}:1", False)]
    assert 'aria-label="„Fehler 100“ auswählen"' in page
    assert "fehlerauswahl" not in html(web, "/mails")
    assert 'name="page"' not in page  # one page: no page buttons


@pytest.mark.parametrize("pairs", [
    [("mail", "kaputt")],
    [("mail", f"{'a' * 24}:1"), ("q", "x"), ("q", "y")],
    [("mail", f"{'a' * 24}:1"), ("markieren", "1"), ("markieren", "2")],
])
def test_forged_marks_on_the_list_are_refused(web, pairs):
    assert get(web, "/mails?state=failed", pairs).status == 422


@pytest.mark.parametrize("pairs", [
    [("aktion", "retry"), ("umfang", "auswahl"), ("mail", "kaputt")],
    [("aktion", "retry"), ("umfang", "auswahl"), *(("mail", f"{index:024x}:1") for index in range(201))],
    [("aktion", "retry"), *(("x", "1") for _ in range(300))],
])
def test_forged_or_oversized_marks_are_refused_by_the_confirmation(web, pairs):
    assert get(web, "/mails/fehler/alle", pairs).status == 422


def test_a_conflicting_command_is_named_as_skipped(web, monkeypatch):
    from mailhelp.review.inbox import CommandConflict

    first, second = failed_mail(web.store, 100), failed_mail(web.store, 101)
    form = confirm_form(html(web, "/mails/fehler/alle", [("umfang", "auswahl"), ("aktion", "ignore"),
                                                         ("mail", f"{first}:1"), ("mail", f"{second}:1")]))
    original = web.site.commands.submit

    def conflict(command):
        if command.mail_id == first:
            raise CommandConflict("anders eingereicht")
        return original(command)
    monkeypatch.setattr(web.site.commands, "submit", conflict)
    location = web.browser.request("POST", "/mails/fehler/alle", form).headers["Location"]
    assert location.endswith(f"eingereiht=1&von=2&geaendert={first}")


@pytest.mark.parametrize("query", ["eingereiht=1&von=2&geaendert=kaputt", "eingereiht=1&von=2&voll=" + "a" * 23])
def test_odd_result_names_are_not_shown(web, query):
    assert "eingereiht." not in html(web, "/mails?state=failed&" + query)
