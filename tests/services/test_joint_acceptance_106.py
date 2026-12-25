"""10.6.6 (Planung 10.6, Gemeinsame Abnahme): week, month and preparation together on one stored state.

Two mailboxes, two calendars, a private entry of someone else, two meetings of the same name and an open move. The
calendars can only be read; every write service and every model fails the test when touched. The stored state is
byte for byte the same afterwards. Synthetic data only.
"""
from __future__ import annotations

import re
from collections import Counter

import pytest

from mailhelp.external.contracts import WindowRead
from mailhelp.persistence.storage import JsonStore
from mailhelp.processing.attachments import AttachmentCache
from mailhelp.web.calendar_site import CalendarSite
from mailhelp.web.event_references import EventReferences
from tests.fakes.calendar_page import Calendar, attach, event, get, section
from tests.fakes.event_page import links, mail, meeting
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import mail_id, proposal

MOVED = ("2026-12-31T11:00:00+01:00", "2026-12-31T12:00:00+01:00")
OTHER = ("2027-01-13T09:00:00+01:00", "2027-01-13T10:00:00+01:00")


def files(web):
    """Every stored state except the sessions, whose last use is ordinary upkeep."""
    root = web.store.directory
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in root.rglob("*") if path.is_file()
            and "session" not in path.name and not path.name.endswith(".lock")}


@pytest.fixture
def calendar(web):
    change = {"target_event_id": "a", "classification": "change", "time_changes": ["Beginn"]}
    mail(web, 1, meeting(1, status="created", external_id="a", target="ziel1"),
         proposal(1, "protokoll", title="Protokoll mitbringen", due="2026-12-30"), files=["Tagesordnung.pdf"])
    mail(web, 2, meeting(2, start=MOVED[0], end=MOVED[1], **change), files=["Neuer Raum.pdf"])
    mail(web, 3, meeting(3, start=OTHER[0], end=OTHER[1], status="created", external_id="b"), files=["Andere.pdf"])
    mail(web, 4, meeting(4, status="uncertain", target="ziel2", start=MOVED[0], end=MOVED[1]))
    state = web.store.load(f"mail-{mail_id(4)}")
    state["imap"]["account_id"] = "1" * 24
    web.store.save(f"mail-{mail_id(4)}", state)
    school = Calendar(event("a", summary="Schulsitzung"), event("b", *OTHER, "Schulsitzung"),
                      event("p", summary="Arzt der Kollegin", visibility="private", location="Klinik"))
    work = Calendar(event("w", *MOVED, "Teamrunde"))
    attach(web, p1=school, p2=work)
    web.site.refresh_overview(force=True)
    web.school, web.work = school, work
    yield web
    # No page queued a command, and the main thread finds nothing to write.
    web.run()
    assert web.writer.created == 0


def test_month_week_preparation_mail_and_back_without_a_single_write(calendar):
    before = files(calendar)
    # The local view of seven days asks no calendar.
    assert get(calendar, "/woche")[0].status == 200
    assert calendar.school.windows == calendar.work.windows == []
    # Month → week, both calendars, one read each.
    _response, month = get(calendar, "/kalender?ansicht=monat&datum=2026-12-30&profil=1")
    assert len(calendar.school.windows) == 1 and calendar.work.windows == []
    _response, week = get(calendar, re.search(r'href="([^"]+)">Woche</a>', month).group(1))
    assert "Verschiebung vorgeschlagen" in section(week, "2026-12-30") and "Teamrunde" not in week
    assert "Belegt" in week and "Kollegin" not in week and "Klinik" not in week
    # The moved meeting, its latest mail, and back to the same day with the same calendars.
    address = links(week)[0]
    _response, page = get(calendar, address)
    assert page.index("Betreff 2") < page.index("Betreff 1") and "Protokoll mitbringen" in page
    assert "Neuer Raum.pdf" in page and "Tagesordnung.pdf" in page and "Andere.pdf" not in page
    assert "Vorschlag, noch nicht bestätigt" in page and "30.12.2026" in page
    letter = re.search(rf'href="(/mail/{mail_id(2)}\?[^"]+)"', page).group(1)
    _response, opened = get(calendar, letter)
    assert f'href="{address}">Zurück zum Termin' in opened
    back = re.search(r'href="([^"]+)">Zurück zum Kalender', opened).group(1)
    assert back == "/kalender?ansicht=woche&datum=2026-12-30&profil=1#tag-2026-12-30"
    # The other meeting of the same name keeps its own document.
    other = get(calendar, links(get(calendar, "/kalender?datum=2027-01-13&profil=1")[1])[0])[1]
    assert "Andere.pdf" in other and "Tagesordnung.pdf" not in other
    assert files(calendar) == before


def test_one_calendar_fails_and_returns_while_the_other_stays_readable(calendar):
    answer, calendar.work.answer = calendar.work.answer, WindowRead(error=TimeoutError())
    _response, html = get(calendar, "/kalender?datum=2026-12-30")
    assert "Schulsitzung" in html and "Der Kalender hat nicht rechtzeitig geantwortet." in html
    calendar.work.answer = answer
    _response, html = get(calendar, "/kalender?datum=2026-12-30")
    assert "Teamrunde" in html and "Nicht vollständig gelesen" not in html


def test_a_withdrawn_document_and_a_restart(calendar):
    address = links(get(calendar, "/kalender?datum=2026-12-30&profil=1")[1])[0]
    download = f"/mail/{mail_id(1)}/original/0"
    assert get(calendar, address)[1].count("Tagesordnung.pdf") and get(calendar, download)[0].status == 200
    AttachmentCache(calendar.store).remove(mail_id(1))
    assert get(calendar, download)[0].status == 404
    assert "Tagesordnung.pdf" not in get(calendar, address)[1]
    stored = files(calendar)
    # A restart forgets the links and nothing else.
    calendar.site.event_context.references = EventReferences()
    assert get(calendar, address)[0].status == 404
    assert "Neuer Raum.pdf" in get(calendar, links(get(calendar, "/kalender?datum=2026-12-30&profil=1")[1])[0])[1]
    assert files(calendar) == stored


def test_a_month_with_three_calendars_a_thousand_entries_and_a_hundred_proposals(calendar, monkeypatch):
    calendars = [Calendar(*(event(f"{name}-{number}", f"2026-08-{number % 31 + 1:02d}T{number % 20:02d}:00:00+02:00",
                                  f"2026-08-{number % 31 + 1:02d}T{number % 20:02d}:30:00+02:00", f"{name} {number}")
                            for number in range(size))) for name, size in (("a", 334), ("b", 333), ("c", 333))]
    for number in range(100):
        calendar.dialog.persist(proposal(
            100 + number, "neu", kind="event", title=f"Vorschlag {number}", start=f"2026-08-{number % 31 + 1:02d}T08:00:00+02:00",
            end=f"2026-08-{number % 31 + 1:02d}T09:00:00+02:00", target="ziel1", target_provider="google"))
    calendar.site.refresh_overview(force=True)
    bound = attach(calendar, p1=calendars[0], p2=calendars[1])
    from mailhelp.review.calendar_sources import CalendarBinding
    bound[3] = CalendarBinding(3, "google", "ziel3", calendars[2])
    calendar.site.calendar.offered = lambda: {1: "A", 2: "B", 3: "C"}
    read: Counter[str] = Counter()
    peek = JsonStore.peek_model

    def counted(self, name, *args, **kwargs):
        read[name.split("-")[0]] += 1
        return peek(self, name, *args, **kwargs)

    monkeypatch.setattr(JsonStore, "peek_model", counted)
    monkeypatch.setattr(AttachmentCache, "originals", lambda *args: pytest.fail("Anhang im Raster"))
    for turn in (1, 2):
        read.clear()
        response, html = get(calendar, "/kalender?ansicht=monat&datum=2026-08-05")
        assert response.status == 200 and html.count('class="calendar-cell"') + html.count("calendar-cell is-") == 42
        assert "1100 Einträge" in html
        # One window per calendar and visit, each proposal read once, no mail opened.
        assert [len(item.windows) for item in calendars] == [turn] * 3
        assert read["proposal"] == 100 and read["mail"] == 0


def test_the_calendar_page_registers_only_reading_routes(web):
    calendar_routes = [(method, pattern.pattern) for method, pattern, _ in web.app._routes
                       if pattern.pattern.startswith("/kalender")]
    assert {method for method, _pattern in calendar_routes} == {"GET"} and len(calendar_routes) == 2
    assert isinstance(web.site.calendar, CalendarSite)
