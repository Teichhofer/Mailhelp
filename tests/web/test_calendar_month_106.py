"""10.6.3 (Planung 10.6, AP 42d): the month table, its day lists and the way between month and week."""
from __future__ import annotations

import re

import pytest

from tests.fakes.calendar_page import Calendar, attach, event, get, section
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import proposal


def cell(html, day):
    """The table cell whose number links to the list of *day*."""
    return next(part for part in re.findall(r'<td class="calendar-cell.*?</td>', html, re.S)
                if f'class="calendar-cell-day" href="#tag-{day}"' in part)


def days(html):
    return re.findall(r'<section class="card calendar-week-day[^"]*" id="tag-([0-9-]+)"', html)


@pytest.mark.parametrize(("anchor", "count", "first", "last"), [
    ("2027-01-01", 35, "2026-12-28", "2027-01-31"), ("2027-02-10", 28, "2027-02-01", "2027-02-28"),
    ("2028-02-29", 35, "2028-01-31", "2028-03-05"), ("2026-08-05", 42, "2026-07-27", "2026-09-06")])
def test_k01_k02_the_month_shows_complete_weeks_with_one_read(web, anchor, count, first, last):
    calendar = Calendar()
    attach(web, p1=calendar)
    response, html = get(web, f"/kalender?ansicht=monat&datum={anchor}")
    shown = days(html)
    assert response.status == 200 and (len(shown), shown[0], shown[-1]) == (count, first, last)
    assert len(re.findall(r'<td class="calendar-cell', html)) == count and len(calendar.windows) == 1
    assert "Ausgewählt" in cell(html, anchor) and "Ausgewählt" in section(html, anchor)
    assert html.count("Ausgewählt") == 2
    assert re.findall(r'<th scope="col">([^<]+)</th>', html) == [
        "Woche", "Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]


def test_edge_days_and_iso_weeks_are_named(web):
    attach(web, p1=Calendar())
    _response, html = get(web, "/kalender?ansicht=monat&datum=2027-01-01")
    assert "Januar 2027" in html and "Vormonat" in cell(html, "2026-12-31")
    assert '<a href="/kalender?ansicht=woche&datum=2026-12-28">KW 53</a>' in html
    assert "Vormonat" in section(html, "2026-12-31") and "Vormonat" not in section(html, "2027-01-01")
    _response, html = get(web, "/kalender?ansicht=monat&datum=2026-12-01")
    assert "Folgemonat" in cell(html, "2027-01-01") and "Heute" in cell(html, "2026-12-29")
    assert "Keine Termine in diesem Zeitraum." in html and "is-empty" in html


def test_navigation_keeps_date_and_filter_between_month_and_week(web):
    attach(web, p1=Calendar(), p2=Calendar())
    _response, html = get(web, "/kalender?ansicht=monat&datum=2027-01-31&profil=2")
    # January 31 becomes the last day of February.
    assert 'href="/kalender?ansicht=monat&datum=2027-02-28&profil=2"' in html
    assert 'href="/kalender?ansicht=monat&datum=2026-12-31&profil=2"' in html
    assert 'href="/kalender?ansicht=woche&datum=2027-01-31&profil=2">Woche</a>' in html
    assert 'href="/kalender?ansicht=monat&datum=2027-01-31&profil=2" aria-current="true">Monat</a>' in html
    assert 'name="ansicht" value="monat"' in html
    assert 'href="/kalender?ansicht=woche&datum=2027-01-28&profil=2#tag-2027-01-28">Woche anzeigen' in section(
        html, "2027-01-28")
    _response, week = get(web, "/kalender?datum=2027-01-28&profil=2")
    assert 'href="/kalender?ansicht=monat&datum=2027-01-28&profil=2">Monat</a>' in week
    assert "calendar-month" not in week and "Woche anzeigen<" not in week


def test_a_full_day_shows_three_entries_and_a_link_to_all(web):
    many = [event(f"e{number}", f"2026-12-30T{9 + number:02d}:00:00+01:00", f"2026-12-30T{9 + number:02d}:30:00+01:00",
                  f"Termin {number}") for number in range(6)]
    four = [event(f"f{number}", f"2026-12-31T{9 + number:02d}:00:00+01:00", f"2026-12-31T{9 + number:02d}:30:00+01:00",
                  "") for number in range(4)]
    attach(web, p1=Calendar(*many, *four, event("frei", "2026-12-31", "2027-01-02", "Neujahr")))
    _response, html = get(web, "/kalender?ansicht=monat&datum=2026-12-30")
    busy, eve = cell(html, "2026-12-30"), cell(html, "2026-12-31")
    assert "Termin 2" in busy and "Termin 3" not in busy and 'href="#tag-2026-12-30">3 weitere' in busy
    assert section(html, "2026-12-30").count("<li") == 6
    assert "ganztägig" in eve and "ohne Titel" in eve and "2 weitere" in eve
    assert "Fortsetzung" in cell(html, "2027-01-01")
    # Table and list count the same entries on every day.
    for on in days(html):
        rest = re.search(r"(\d+) weiterer?", cell(html, on))
        assert cell(html, on).count("<li") + int(rest.group(1) if rest else 0) == section(html, on).count("<li")
    assert "11 Einträge" in html
    attach(web, p1=Calendar(*many[:4]))
    assert "1 weiterer" in cell(get(web, "/kalender?ansicht=monat&datum=2026-12-30")[1], "2026-12-30")


def test_states_and_private_entries_in_the_table(web):
    web.dialog.persist(proposal(
        1, "verlegt", kind="event", title="Schulsitzung", classification="change", target_event_id="a",
        time_changes=["Beginn"], start="2026-12-31T11:00:00+01:00", end="2026-12-31T12:00:00+01:00",
        target="ziel1", target_provider="google"))
    web.site.refresh_overview(force=True)
    attach(web, p1=Calendar(event("a", summary="Schulsitzung"),
                            event("p", summary="Geheimtitel", visibility="confidential")))
    _response, html = get(web, "/kalender?ansicht=monat&datum=2026-12-30")
    assert "Änderung offen" in cell(html, "2026-12-30") and "Belegt" in cell(html, "2026-12-30")
    assert "11:00" in cell(html, "2026-12-31") and "Änderung offen" in cell(html, "2026-12-31")
    assert "Geheim" not in html


def test_the_month_in_english(web):
    attach(web, p1=Calendar())
    web.browser.cookies["mailhelp_lang"] = "en"
    _response, html = get(web, "/kalender?ansicht=monat&datum=2027-03-01")
    assert "March 2027" in html and "Week 9" in html and "Selected" in html and "Show week" in html
