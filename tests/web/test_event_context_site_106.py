"""10.6.5 (Planung 10.6, AP 45b): the preparation page of one calendar entry – opening, choosing, rights, way back."""
from __future__ import annotations

import json
import re
from datetime import UTC, date, datetime, timedelta
from html import unescape

import pytest

from mailhelp.domain.cases import Case, CaseMember, CaseState
from mailhelp.processing.attachments import AttachmentCache
from mailhelp.review import cases
from mailhelp.review.calendar_day import interval
from mailhelp.review.calendar_period import CalendarItem
from mailhelp.review.calendar_sources import CalendarBinding, CalendarSources
from mailhelp.web.event_context_site import moment
from mailhelp.web.event_references import LIFETIME, EventReference, EventReferences
from mailhelp.web.permissions import customer_may
from tests.fakes.calendar_page import NOW, Calendar, attach, event, get, section
from tests.fakes.event_page import END, START, links, mail, meeting
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import ACCOUNT, mail_id, proposal, save_mail

MONTH = "/kalender?ansicht=monat&datum=2026-12-29"


def created(number, **fields):
    return meeting(number, status="created", external_id="a", **fields)


def opened(web, address=MONTH, number=0):
    """The address of the *number*-th entry's preparation on a calendar page."""
    return links(get(web, address)[1])[number]


@pytest.fixture
def school(web):
    mail(web, 1, created(1), proposal(1, "formular", title="Formular abgeben", due="2026-12-29"),
         files=["Tagesordnung.pdf"])
    calendar = Calendar(event("a", START, END, "Schulsitzung", location="Raum 12"))
    attach(web, p1=calendar)
    web.calendar = calendar
    return web


def test_an_entry_leads_to_its_mails_documents_and_back(school):
    address = opened(school, MONTH + "&profil=1")
    assert re.fullmatch(r"/kalender/termin/[a-f0-9]{32}\?ansicht=monat&datum=2026-12-29&tag=2026-12-30", address)
    response, html = get(school, address)
    assert response.status == 200 and ("Cache-Control", "no-store") in response.all_headers()
    for text in ("Schulsitzung", "Raum 12", "30.12.2026", "Europe/Berlin", "Familie", "29.12.2026", "Noch offen",
                 "Formular abgeben", "Betreff 1", "Aus dieser Mail wurde der Termin eingetragen.", "Tagesordnung.pdf",
                 "Mailhelp kennt keine frühere Fassung dieses Termins."):
        assert text in html, text
    assert 'href="/kalender?ansicht=monat&datum=2026-12-29#tag-2026-12-30">Zurück zum Kalender' in html
    assert f'href="/mail/{mail_id(1)}/original/0" download' in html
    letter = re.search(rf'href="(/mail/{mail_id(1)}\?[^"]+)"', html).group(1)
    _response, page = get(school, letter)
    assert f'href="{address}">Zurück zum Termin' in page and "Zurück zum Kalender" in page
    assert get(school, f"/mail/{mail_id(1)}/original/0")[0].status == 200
    # The account is asked for once, the entry read again, nothing else.
    assert len(school.calendar.windows) == 2 and school.calendar.asked == []


def test_links_never_leave_the_page_or_the_session(school):
    address = opened(school)
    token = address.split("/")[-1].partition("?")[0]
    letter = f"/mail/{mail_id(1)}"
    for query in ("", "?termin=https://fremd.test", f"?termin={'0' * 32}", f"?termin={token}&termin={'0' * 32}",
                  f"?termin={token}&ansicht=jahr"):
        assert "Zurück zum Termin" not in get(school, letter + query)[1], query
    _response, html = get(school, letter + f"?termin={token}&zurueck=https://fremd.test&tag=https://fremd.test")
    assert "Zurück zum Termin" in html and "fremd.test" not in html
    # A day outside the shown period falls back to the chosen date.
    assert "#tag-2026-12-29" in get(school, f"/kalender/termin/{token}?datum=2026-12-29&tag=2020-01-01")[1]
    assert get(school, f"/kalender/termin/{token}?ansicht=jahr")[0].status == 422
    neutral = get(school, f"/kalender/termin/{'0' * 32}")
    school.site.event_context.references._known[token] = (
        EventReference("f" * 16, (), CalendarItem(interval(date(2026, 12, 30), None)), date(2026, 12, 30)),
        NOW + LIFETIME)
    foreign = get(school, f"/kalender/termin/{token}")
    assert foreign[0].status == neutral[0].status == 404 and foreign[1] == neutral[1]
    assert "Schulsitzung" not in foreign[1] and customer_may("GET", f"/kalender/termin/{token}")


def test_expiry_restart_and_an_exchanged_calendar_end_a_link(school):
    address = opened(school)
    school.site.clock = lambda: NOW + LIFETIME
    assert get(school, address)[0].status == 404
    school.site.clock = lambda: NOW
    assert get(school, address)[0].status == 200
    # K07: another connection behind the same target profile gives nothing of the previous account away.
    attach(school, p1=Calendar(event("a", START, END, "Anderes Konto")))
    assert get(school, address)[0].status == 404
    attach(school, p2=school.calendar)
    assert get(school, address)[0].status == 404
    attach(school, p1=school.calendar)
    address = opened(school)
    school.site.event_context.references = EventReferences()
    assert get(school, address)[0].status == 404


def test_the_target_changes_or_the_session_ends_while_the_calendar_answers(school):
    address, calendar = opened(school), school.calendar
    read = calendar.read_window

    def exchanged(start, end):
        attach(school, p1=Calendar())
        return read(start, end)

    calendar.read_window = exchanged
    assert get(school, address)[0].status == 404
    attach(school, p1=calendar)
    calendar.read_window = read
    address = opened(school)
    school.site.auth.active = lambda session_id, operator=False: False
    response, _html = get(school, address)
    assert response.status == 303 and response.headers["Location"] == "/anmelden"


def test_private_entries_have_no_link_and_an_entry_that_became_private_is_gone(school):
    attach(school, p1=Calendar(event("p", summary="Geheim", visibility="private")))
    assert links(get(school, MONTH)[1]) == []
    attach(school, p1=school.calendar)
    address = opened(school)
    school.calendar.answer = Calendar(event("a", START, END, "Geheim", visibility="private")).answer
    response, html = get(school, address)
    assert response.status == 404 and "Geheim" not in html and "Tagesordnung" not in html


def test_a_moved_deleted_or_unreachable_entry(school):
    address = opened(school)
    calendar, full = school.calendar, school.calendar.answer
    calendar.answer = Calendar().answer
    assert get(school, address)[0].status == 404 and calendar.asked == ["a"]  # deleted
    calendar.elsewhere["a"] = event("a", "2027-02-04T11:00:00+01:00", "2027-02-04T12:00:00+01:00", "Schulsitzung")
    _response, html = get(school, address)
    assert "04.02.2027" in html and "Abweichung: Zuletzt bestätigt war ein anderer Zeitpunkt" in html
    calendar.elsewhere["a"] = event("a", summary="Geheim", visibility="private")
    assert get(school, address)[0].status == 404
    for failure, text in ((RuntimeError("Interna"), "Der Kalender konnte nicht gelesen werden."),
                          (TimeoutError(), "Der Kalender hat nicht rechtzeitig geantwortet."),
                          (event("anderer"), "Der Kalender konnte nicht gelesen werden.")):
        calendar.elsewhere["a"] = failure
        response, html = get(school, address)
        assert response.status == 200 and text in html and "Erneut prüfen" in html
        assert "Tagesordnung" not in html and "09:00" not in html and "Interna" not in html
    calendar.answer = Calendar(error=TimeoutError()).answer
    assert "nicht rechtzeitig" in get(school, address)[1]
    calendar.answer = full
    assert "Tagesordnung" in get(school, address)[1]


def test_choosing_a_possible_source_changes_nothing(school):
    mail(school, 2, meeting(2, status="already_exists", duplicate_match={
        "source": "google_calendar", "matched_title": "Schulsitzung", "external_id": "a"}), files=["Anfahrt.pdf"])
    mail(school, 3)
    case = Case(id="a" * 32, title="Schule", account=ACCOUNT, created_at=NOW, updated_at=NOW, members=[
        CaseMember(kind="mail", mail_id=mail_id(number), added_at=NOW) for number in (1, 3)])
    cases.save(school.store, CaseState(cases={case.id: case}))
    stored = {name: school.store.load(name) for name in school.store.names("proposal-")}
    address = opened(school)
    _response, html = get(school, address)
    assert "Mögliche weitere Nachrichten" in html and "Anfahrt.pdf" not in html
    assert "Aus demselben Vorgang." in html and f'href="/vorgaenge/{case.id}">Schule' in html
    choice = re.search(r'class="button small" href="([^"]+quelle=[a-f0-9]{24})"', html).group(1)
    _response, html = get(school, choice)
    assert "Anfahrt.pdf" in html and "Mögliche weitere Nachrichten" not in html
    assert "Anfahrt.pdf" not in get(school, address)[1]
    assert {name: school.store.load(name) for name in school.store.names("proposal-")} == stored
    assert "Anfahrt.pdf" not in get(school, address + f"&quelle={mail_id(3)}")[1]


def test_changes_and_an_event_without_any_mail(school):
    mail(school, 4, meeting(4, status="created", external_id="a", target_event_id="a", classification="change",
                            time_changes=["Beginn"], created_at=NOW,
                            previous_interval={"start": "2026-12-29T09:00:00+01:00", "end": "2026-12-29T10:00:00+01:00"}))
    mail(school, 5, meeting(5, status="pending_confirmation", target_event_id="a", classification="change",
                            time_changes=["Beginn"], start="2026-12-31T09:00:00+01:00",
                            end="2026-12-31T10:00:00+01:00"))
    _response, html = get(school, opened(school))
    done = re.search(r"<li>(?:(?!</li>).)*Bestätigt geändert.*?</li>", html, re.S).group(0)
    assert done.index("29.12.2026") < done.index("→") < done.index("30.12.2026") and "Beleg öffnen" in done
    assert "Vorschlag, noch nicht bestätigt" in html
    school.calendar.answer = Calendar(event("allein", "2026-12-30", "2027-01-01", "", recurringEventId="s",
                                            originalStartTime={"date": "2026-12-28"})).answer
    _response, html = get(school, opened(school))
    assert "ohne Titel" in html and "30.12.2026 – 31.12.2026" in html and "nicht angegeben" in html
    assert "Im Kalender verlegt" in html and "Keine zugeordneten Nachrichten oder Unterlagen." in html
    assert "Nichts mehr offen." in html and "termin-unterlagen" not in html


def test_a_removed_document_and_a_deleted_mail_disappear(school):
    address = opened(school)
    (AttachmentCache(school.store).directory(mail_id(1)) / "original-0.bin").unlink()
    assert get(school, f"/mail/{mail_id(1)}/original/0")[0].status == 404
    html = get(school, address)[1]
    assert "Tagesordnung.pdf" not in html and "Keine Unterlagen gespeichert." in html
    school.store.delete(f"mail-{mail_id(1)}")
    assert "Betreff 1" not in get(school, address)[1]


def test_untrusted_titles_and_names_are_masked(school):
    evil = '<script>alert("x")</script>'
    mail(school, 6, meeting(6, "boese", status="created", external_id="b"), files=[evil + ".pdf"], subject=evil)
    state = school.store.load(f"mail-{mail_id(6)}")
    state["mail"]["extracted_attachments"][0]["preview"] = {"index": 0}
    school.store.save(f"mail-{mail_id(6)}", state)
    (AttachmentCache(school.store).directory(mail_id(6)) / "0.jpg").write_bytes(b"\xff\xd8\xff")
    school.calendar.answer = Calendar(event("b", START, END, evil, location=evil)).answer
    body = school.browser.request("GET", opened(school)).body.decode()
    assert "<script>alert" not in body and "&lt;script&gt;" in body
    assert f'/mail/{mail_id(6)}/anhang/0" data-lightbox' in unescape(body)


def test_references_are_renewed_and_limited():
    def reference(key, session="a" * 16):
        return EventReference(session, (CalendarBinding(1),), CalendarItem(interval(date(2026, 1, 1), None), key),
                              date(2026, 1, 1))
    known = EventReferences(limit=2)
    first = known.issue(reference("a"), NOW)
    assert known.issue(reference("a"), NOW + timedelta(hours=1)) == first
    assert known.find(first, "a" * 16, NOW + LIFETIME) == reference("a")
    assert known.issue(reference("a", "b" * 16), NOW) != first
    known.issue(reference("c"), NOW)
    assert known.find(first, "a" * 16, NOW) is None and len(known._known) == len(known._tokens) == 2
    assert known.issue(reference("a"), NOW) != first and "a" not in repr(reference("geheim")).partition("item")[2]


def test_a_calendar_without_an_answer_and_a_moment():
    sources = CalendarSources(lambda number: CalendarBinding(number, missing="disconnected"), lambda: NOW)
    item = CalendarItem(interval(date(2026, 12, 30), None), "a")
    check = sources.entry(CalendarBinding(1, missing="disconnected"), item, date(2026, 12, 30), "UTC")
    assert (check.status, check.reason, check.checked_at) == ("unreachable", "disconnected", NOW)
    start = datetime(2026, 12, 30, 9, tzinfo=UTC)
    from zoneinfo import ZoneInfo
    assert "–" not in moment(interval(start, start), ZoneInfo("UTC"))


def test_the_page_in_english(school):
    school.browser.cookies["mailhelp_lang"] = "en"
    html = get(school, opened(school))[1]
    for text in ("What has changed?", "Still open", "Messages", "Documents", "Back to the calendar"):
        assert text in html
    assert "Open preparation" in section(get(school, MONTH)[1], "2026-12-30")
