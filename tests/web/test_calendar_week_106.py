"""10.6.2 (Planung 10.6, AP 42c): the week page – address, filter, rights, notices. Simulated calendars only."""
from __future__ import annotations

import re
from datetime import UTC, date, datetime
from html import unescape

import pytest

from mailhelp.config import TargetProfileSettings
from mailhelp.domain.proposal import ProposalStatus
from mailhelp.external.contracts import CalendarAccessError, CalendarOverlapEvent, WindowRead
from mailhelp.review.calendar_sources import CalendarBinding
from mailhelp.web.calendar_site import link, parse
from mailhelp.web.permissions import customer_may
from tests.fakes.shared_setup import configured as configured  # noqa: F401 - the fixture
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import mail_id, proposal

NOW = datetime(2026, 12, 29, 9, tzinfo=UTC)
OFFERED = {1: "Familie", 2: "Arbeit"}


def event(ident, start="2026-12-30T09:00:00+01:00", end="2026-12-30T10:00:00+01:00", summary="Termin", **fields):
    def point(value):
        return {"date": value} if len(value) == 10 else {"dateTime": value}
    return CalendarOverlapEvent.model_validate({"id": ident, "summary": summary, "start": point(start),
                                                "end": point(end), **fields})


class Calendar:
    """Can only be read; any other call fails the test."""

    def __init__(self, *events, error=None):
        self.answer, self.windows = WindowRead(events, error), []

    def read_window(self, start, end):
        self.windows.append((start, end))
        return self.answer

    def account_binding(self):
        return "anna"


def attach(web, monkeypatch=None, **calendars):
    """Calendars by target profile (``p1``, ``p2``)."""
    bound = {int(name[1:]): CalendarBinding(int(name[1:]), "google", f"ziel{name[1:]}", item)
             for name, item in calendars.items()}
    web.site.clock = lambda: NOW
    web.site.calendar.resolve = lambda number: bound.get(number, CalendarBinding(number, missing="no_target"))
    web.site.calendar.offered = lambda: {number: OFFERED[number] for number in sorted(bound)}
    return bound


def get(web, address="/kalender"):
    response = web.browser.request("GET", address)
    return response, unescape(response.body.decode())


def store(web, *items):
    for item in items:
        web.dialog.persist(item)
    web.site.refresh_overview(force=True)


def section(html, day):
    return re.search(rf'id="tag-{day}".*?</section>', html, re.S).group(0)


def test_the_page_opens_the_current_iso_week_and_only_reads(web):
    calendar = Calendar(event("a", summary="Schulsitzung", location="Raum 4"))
    attach(web, p1=calendar)
    response, html = get(web)
    assert response.status == 200 and "KW 53/2026 · 28.12.2026 bis 03.01.2027" in html
    assert re.findall(r'id="tag-([0-9-]+)"', html) == [f"2026-12-{day}" for day in range(28, 32)] + [
        "2027-01-01", "2027-01-02", "2027-01-03"]
    day = section(html, "2026-12-30")
    assert "Mittwoch, 30.12.2026" in day and "09:00–10:00 Uhr" in day and "Schulsitzung" in day and "Raum 4" in day
    assert "Kalender</span>" in day and "Familie" in day and "1 Eintrag" in html
    assert "Heute</span>" in section(html, "2026-12-29") and "Heute</span>" not in day
    assert calendar.windows == [(datetime(2026, 12, 27, 23, tzinfo=UTC), datetime(2027, 1, 3, 23, tzinfo=UTC))]
    assert web.site.commands._entries() == [] and web.writer.created == 0
    assert "no-store" in dict(response.headers).get("Cache-Control", "no-store")
    # The only calendar needs no filter.
    assert "calendar-filter" not in html


def test_direct_links_filter_and_navigation_keep_the_choice(web):
    one, two = Calendar(event("a", summary="Chor")), Calendar(event("b", summary="Dienst"))
    attach(web, p1=one, p2=two)
    _response, html = get(web, "/kalender?ansicht=woche&datum=2026-12-31&profil=2&profil=2")
    assert "Dienst" in html and "Chor" not in html and one.windows == [] and len(two.windows) == 1
    assert 'href="/kalender?ansicht=woche&datum=2026-12-24&profil=2"' in html
    assert 'href="/kalender?ansicht=woche&datum=2027-01-07&profil=2"' in html
    assert 'href="/kalender?ansicht=woche&datum=2026-12-29&profil=2#tag-2026-12-29"' in html
    assert 'name="profil" value="1"> Familie' in html and 'name="profil" value="2" checked> Arbeit' in html
    _response, html = get(web, "/kalender?datum=&profil=1&profil=2")
    assert "Dienst" in html and "Chor" in html and "2 Einträge" in html
    assert 'href="/kalender?ansicht=woche&datum=2026-12-22"' in html


@pytest.mark.parametrize(("query", "message"), [
    ("ansicht=jahr", "Diese Ansicht gibt es nicht."), ("datum=2026-02-30", "Das Datum ist ungültig."),
    ("datum=0001-01-01", "Das Datum ist ungültig."), ("profil=9", "Dieser Kalender steht nicht zur Wahl."),
    ("profil=1&profil=x", "Dieser Kalender steht nicht zur Wahl."),
    ("datum=2026-12-30&datum=2026-12-31", "nur einmal vorkommen"),
    ("&".join(f"profil={number}" for number in range(130)), "zu viele Angaben")])
def test_an_invalid_address_is_refused_before_any_calendar_is_read(web, query, message):
    calendar = Calendar(event("a", summary="Chor"))
    attach(web, p1=calendar)
    response, html = get(web, "/kalender?" + query)
    assert response.status == 422 and message in html and "Chor" not in html and calendar.windows == []


def test_at_the_ends_of_the_supported_years_a_direction_is_left_out(web):
    attach(web, p1=Calendar())
    assert ">Weiter</a>" not in get(web, "/kalender?datum=2199-12-31")[1]
    assert ">Zurück</a>" not in get(web, "/kalender?datum=1971-01-01")[1]


def test_k05_unfinished_calendars_are_named_and_nothing_is_said_about_free_time(web):
    attach(web, p1=Calendar(event("a", summary="Chor")), p2=Calendar(error=TimeoutError("intern")))
    web.site.calendar.offered = lambda: {**OFFERED, 3: "Verein"}
    _response, html = get(web, "/kalender?datum=2026-12-30")
    notices = re.search(r'class="notice notice-warn calendar-gaps".*?</section>', html, re.S).group(0)
    assert "Arbeit" in notices and "hat nicht rechtzeitig geantwortet" in notices and "Familie" not in notices
    assert "Geprüft: 29.12.2026, 10:00 Uhr." in notices and "intern" not in html
    assert '<a href="/kalender?ansicht=woche&datum=2026-12-30">Erneut laden</a>' in notices
    assert "Verein" in notices and '<a href="/einstellungen/verbindungen">Verbindungen öffnen</a>' in notices
    assert "Chor" in html
    web.site.calendar.resolve(1).reader.answer = WindowRead()
    _response, html = get(web)
    assert "Keine weiteren Termine sichtbar. Arbeit, Verein: nicht vollständig geprüft." in html
    attach(web, p1=Calendar())
    assert "Keine Termine in diesem Zeitraum." in get(web)[1]


def test_k06_a_private_entry_shows_only_busy_and_its_time(web):
    attach(web, p1=Calendar(event("geheime-id", summary="Geheimtitel", location="Geheimort", visibility="private",
                                  htmlLink="https://kalender.example/geheim", conference_links=["https://geheim.example"])))
    _response, html = get(web)
    day = section(html, "2026-12-30")
    assert "Belegt" in day and "09:00–10:00 Uhr" in day and "<a" not in day
    assert "geheim" not in html.lower() and "geheim" not in str(web.logger.events).lower()


def test_k08_the_states_of_a_proposal_are_named_in_words(web):
    fields = {"kind": "event", "target": "ziel1", "target_provider": "google"}
    wednesday = {"start": "2026-12-30T09:00:00+01:00", "end": "2026-12-30T10:00:00+01:00"}
    thursday = {"start": "2026-12-31T11:00:00+01:00", "end": "2026-12-31T12:00:00+01:00"}
    move = proposal(1, "verlegt", title="Schulsitzung", classification="change", target_event_id="a",
                    time_changes=["Beginn"], **fields, **thursday)
    store(web, move)
    calendar = Calendar(event("a", summary="Schulsitzung"), event("ohne", summary=""))
    attach(web, p1=calendar)
    _response, html = get(web)
    before, after = section(html, "2026-12-30"), section(html, "2026-12-31")
    address = f"/vorschlag/{mail_id(1)}/verlegt"
    assert "Änderung offen" in before and "ohne Titel" in before
    assert f'<a href="{address}">Verschiebung vorgeschlagen: Donnerstag, 31.12.2026, 11:00 Uhr</a>' in before
    assert "Verschiebung vorgeschlagen: <a" in after and "Änderung offen" in after
    # An unclear write leads to its single check; the calendar's state stays.
    store(web, move.model_copy(update={"status": ProposalStatus.UNCERTAIN}))
    html = get(web)[1]
    assert "Prüfung ausstehend" in section(html, "2026-12-30") and "Prüfung ausstehend" in section(html, "2026-12-31")
    # Confirmed and checked: only Thursday remains.
    store(web, move.model_copy(update={"status": ProposalStatus.CREATED, "external_id": "a"}))
    calendar.answer = WindowRead((event("a", **thursday, summary="Schulsitzung"),))
    html = get(web)[1]
    assert "Schulsitzung" not in section(html, "2026-12-30")
    assert f'<a href="{address}">Schulsitzung</a>' in section(html, "2026-12-31")
    calendar.answer = WindowRead()
    assert "Abweichung prüfen" in section(get(web)[1], "2026-12-31")
    calendar.answer = WindowRead(error=OSError())
    assert "Ungeprüfter letzter Stand" in section(get(web)[1], "2026-12-31")
    # Changes without a new time and cancellations.
    calendar.answer = WindowRead((event("a", summary="Schulsitzung"),))
    for update, text in (({**wednesday, "location": "Aula"}, "Änderung vorgeschlagen"),
                         ({**wednesday, "classification": "cancellation", "is_cancellation": True},
                          "Absage vorgeschlagen")):
        store(web, type(move).model_validate({**move.model_dump(mode="json"), **update}))
        assert text in section(get(web)[1], "2026-12-30")
    cancelled = {**move.model_dump(mode="json"), **wednesday, "classification": "cancellation",
                 "is_cancellation": True}
    store(web, type(move).model_validate({**cancelled, "status": "created", "external_id": "a"}))
    assert "In Mailhelp abgesagt, steht noch im Kalender" in get(web)[1]
    store(web, type(move).model_validate({**cancelled, "status": "writing"}))
    assert "Eine Änderung wird noch geprüft" in get(web)[1]
    assert web.writer.created == 0


def test_all_day_entries_continue_and_the_autumn_night_names_its_offsets(web):
    attach(web, p1=Calendar(event("lager", "2026-10-24", "2026-10-26", "Zeltlager"),
                            event("a", "2026-10-25T02:30:00+02:00", "2026-10-25T02:45:00+02:00", "Erste"),
                            event("b", "2026-10-25T02:30:00+01:00", "2026-10-25T02:45:00+01:00", "Zweite")))
    move = proposal(1, "frei", title="Ausflug", kind="event", classification="change", target_event_id="lager",
                    target="ziel1", start="2026-10-23", end="2026-10-24", all_day=True)
    store(web, move)
    _response, html = get(web, "/kalender?datum=2026-10-25")
    sunday = section(html, "2026-10-25")
    assert "ganztägig · Fortsetzung" in sunday and "UTC+02:00 → UTC+01:00" in sunday
    assert sunday.index("02:30–02:45 Uhr (UTC+02:00)") < sunday.index("02:30–02:45 Uhr (UTC+01:00)")
    assert "Fortsetzung" not in section(html, "2026-10-24")
    assert "Verschiebung vorgeschlagen: Freitag, 23.10.2026" in section(html, "2026-10-24")


def test_a_session_that_ends_while_reading_sees_nothing(web):
    calendar = Calendar(event("a", summary="Chor"))
    attach(web, p1=calendar)
    reading = calendar.read_window

    def sign_out(start, end):
        web.auth.revoke_all()
        return reading(start, end)
    calendar.read_window = sign_out
    response, html = get(web)
    assert response.status == 303 and dict(response.headers)["Location"] == "/anmelden" and "Chor" not in html
    assert web.browser.request("GET", "/kalender").status == 303 and len(calendar.windows) == 1


def test_a_changed_choice_of_calendars_while_reading_asks_to_reload(web):
    calendar = Calendar(event("a", summary="Chor"))
    attach(web, p1=calendar)
    answers = iter([{1: "Familie"}, {2: "Arbeit"}])
    web.site.calendar.offered = lambda: next(answers)
    response, html = get(web)
    assert response.status == 409 and "Chor" not in html and "neu laden" in html


def test_a_damaged_or_missing_proposal_does_not_stop_the_page(web, monkeypatch):
    attach(web, p1=Calendar(event("a", summary="Chor")))
    fields = {"kind": "event", "start": "2026-12-30T09:00:00+01:00", "end": "2026-12-30T10:00:00+01:00"}
    store(web, proposal(1, "kaputt", title="Kaputt", **fields), proposal(1, "weg", title="Weg", **fields),
          proposal(1, "gut", title="Gut", **fields))
    published = web.site.overview()
    web.site.overview = lambda: published
    (web.store.directory / f"proposal-{mail_id(1)}-kaputt.json").write_text("{", encoding="utf-8")
    (web.store.directory / f"proposal-{mail_id(1)}-weg.json").unlink()
    _response, html = get(web)
    assert "Chor" in html and "Gut" in html and "Kaputt" not in html and "Weg" not in html


def test_the_offered_calendars_come_from_the_active_profiles(configured):
    web = configured.web
    web.site.clock = lambda: NOW
    assert web.site.calendar.offered() == {1: "Google Kalender"}
    response, html = get(web)
    assert response.status == 200 and "Für dieses Ziel ist noch kein Kalender gewählt." in html
    work = TargetProfileSettings(id=2, label="Arbeit", google_calendar="arbeit", todoist_project="inbox")
    configured.app.configuration.active = configured.cfg.model_copy(update={"target_profiles": [work]})
    # Profile 2 is configured, but no mailbox uses it.
    assert web.site.calendar.offered() == {1: "Standard · Google Kalender"}
    web.site.archive.configuration = None
    assert web.site.calendar.offered() == {1: "Kalender"}


def test_entry_points_and_rights(web):
    attach(web, p1=Calendar())
    web.site.clock = lambda: NOW
    assert 'href="/kalender"' in get(web, "/")[1]
    assert 'href="/kalender?ansicht=woche&datum=2026-12-29"' in get(web, "/woche")[1]
    day = get(web, f"/vorschlag/{mail_id(1)}/elternabend/kalendertag")[1]
    assert 'href="/kalender?ansicht=woche&datum=2026-10-21#tag-2026-10-21"' in day
    assert link(date(2026, 10, 21)) == "/kalender?ansicht=woche&datum=2026-10-21#tag-2026-10-21"
    assert customer_may("GET", "/kalender") and not customer_may("POST", "/kalender")


def test_the_page_speaks_english(web):
    attach(web, p1=Calendar(event("a", summary="Choir")), p2=Calendar(error=OSError()))
    web.browser.cookies["mailhelp_lang"] = "en"
    response, html = get(web)
    assert response.status == 200 and "Week 53/2026 · Dec 28, 2026 to Jan 3, 2027" in html
    assert "The calendar could not be read." in html and "Wednesday, Dec 30, 2026" in html and "Load again" in html


def test_all_calendars_need_no_parameter():
    choice = parse("profil=1&profil=2", date(2026, 12, 31), "Europe/Berlin", OFFERED)
    assert choice.address() == "/kalender?ansicht=woche&datum=2026-12-31" and choice.profiles == (1, 2)
