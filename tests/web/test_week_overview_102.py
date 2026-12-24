"""10.2.1 (Planung 10.2, AP 16): the rolling seven-day overview.

Acceptance: started on a Friday the week runs to Thursday, also over a month change and the clock change.
An event over several days is shown on every day and counted once. An unreachable calendar is a data gap.
Synthetic data; no provider is contacted.
"""
from __future__ import annotations

from datetime import UTC, date, datetime
from html import unescape
from types import SimpleNamespace as NS
from zoneinfo import ZoneInfo

from mailhelp.config.follow_ups import FollowUpSettings
from mailhelp.domain.proposal import ProposalStatus
from mailhelp.notifications import follow_ups
from mailhelp.notifications.follow_ups import FollowUpState, MailFollowUp, plan
from mailhelp.review.view_models import AgendaEntry
from mailhelp.web.day_overview import DayRow
from mailhelp.web.permissions import customer_may
from mailhelp.web.week_overview import build_week, event_days, render_week, summary
from tests.fakes.shared_web_actions import MAIL1

BERLIN = ZoneInfo("Europe/Berlin")
CONFIRMED, PENDING = ProposalStatus.CONFIRMED, ProposalStatus.PENDING_CONFIRMATION


def at(text: str) -> datetime:
    return datetime.fromisoformat(text).replace(tzinfo=BERLIN).astimezone(UTC)


def entry(proposal, kind="event", status=CONFIRMED, **values) -> AgendaEntry:
    return AgendaEntry("m" * 24, proposal, kind, proposal.capitalize(), status, **values)


def week(*entries, state=None, planned=(), gaps=(), now="2026-10-23T08:00"):
    return build_week(NS(agenda=entries), state or FollowUpState(), planned, gaps, BERLIN, at(now))


def titles(day) -> list[str]:
    return [row.title for group in (day.events, day.tasks, day.deadlines, day.reminders) for row in group]


def test_a_friday_runs_to_thursday_over_the_clock_change():
    result = week()
    assert [d.date for d in result.days] == [date(2026, 10, day) for day in range(23, 30)]
    assert result.days[0].date.weekday() == 4 and result.days[-1].date.weekday() == 3
    html = unescape(render_week(result))
    assert "Heute, 23.10.2026" in html and "Sonntag, 25.10.2026" in html and "Donnerstag, 29.10.2026" in html
    assert "Keine Termine, Aufgaben oder Fristen in diesen sieben Tagen." in html and "Nichts geplant." in html
    # Just before midnight UTC on Sunday the local day is already Monday (CET, +1 h).
    late = week(entry("abend", start=datetime(2026, 10, 25, 23, 30, tzinfo=UTC)))
    assert titles(late.days[3]) == ["Abend"] and late.days[3].events[0].when == "00:30 Uhr"


def test_a_month_change_is_counted_in_local_days():
    result = week(now="2026-10-30T23:30")
    assert [d.date for d in result.days][0] == date(2026, 10, 30)
    assert result.days[-1].date == date(2026, 11, 5)


def test_a_multi_day_event_is_on_every_day_and_counted_once():
    camp = entry("zeltlager", start=date(2026, 10, 24), end=date(2026, 10, 27))
    night = entry("nachtwanderung", start=at("2026-10-23T20:00"), end=at("2026-10-24T02:00"))
    midnight = entry("feier", start=at("2026-10-28T19:00"), end=at("2026-10-29T00:00"))
    result = week(camp, night, midnight)
    shown = {d.date.day: titles(d) for d in result.days}
    assert shown[23] == ["Nachtwanderung"] and shown[24] == ["Nachtwanderung", "Zeltlager"]
    assert shown[25] == shown[26] == ["Zeltlager"] and shown[27] == []
    assert shown[28] == ["Feier"] and shown[29] == []
    assert result.totals["events"] == 3 and summary(result) == "3 Termine"
    rows = {row.when for d in result.days for row in d.events if row.title == "Zeltlager"}
    assert rows == {"ganztägig · Tag 1 von 3", "ganztägig · Tag 2 von 3", "ganztägig · Tag 3 von 3"}
    assert result.days[0].events[0].when == "20:00 Uhr · Tag 1 von 2"
    # An event that began before the week shows only its remaining days.
    assert titles(week(camp, now="2026-10-26T08:00").days[0]) == ["Zeltlager"]
    assert event_days(date(2026, 10, 24), None, BERLIN) == (date(2026, 10, 24),)
    assert event_days(at("2026-10-24T10:00"), None, BERLIN) == (date(2026, 10, 24),)


def test_proposals_and_entries_are_marked_and_link_to_their_source():
    result = week(entry("elternabend", status=PENDING, start=at("2026-10-26T19:00")),
                  entry("formular", kind="task", due=date(2026, 10, 27)),
                  entry("abgelehnt", status=ProposalStatus.REJECTED, start=at("2026-10-26T10:00")),
                  entry("ohne", kind="task"), entry("leer"))
    monday, tuesday = result.days[3], result.days[4]
    assert [(r.title, r.flag) for r in monday.events] == [("Elternabend", "proposal")]
    assert [(r.title, r.flag, r.href) for r in tuesday.tasks] == [("Formular", "written", f"/vorschlag/{'m' * 24}/formular")]
    html = unescape(render_week(result))
    assert 'href="/vorschlag/' + "m" * 24 + '/elternabend"' in html
    assert "Vorschlag" in html and "übernommen" in html and "1 Termin · 1 Aufgabe" in html


def test_overdue_items_stand_apart_and_finished_ones_leave_the_week():
    state = FollowUpState(mails={"r" * 24: MailFollowUp(mail_id="r" * 24, title="Rückmeldung Verein",
                                                        due=date(2026, 10, 20), created_at=at("2026-10-01T10:00")),
                                 "s" * 24: MailFollowUp(mail_id="s" * 24, title="Antwort Schule",
                                                        due=at("2026-10-28T12:00"), created_at=at("2026-10-01T10:00")),
                                 "d" * 24: MailFollowUp(mail_id="d" * 24, title="Schon beantwortet",
                                                        due=date(2026, 10, 26), created_at=at("2026-10-01T10:00"))},
                          done={f"task:{'m' * 24}:erledigt": at("2026-10-22T10:00"),
                                "mail:" + "d" * 24: at("2026-10-22T11:00")})
    result = week(entry("alt", kind="task", due=at("2026-10-21T10:00")),
                  entry("erledigt", kind="task", due=date(2026, 10, 24)),
                  entry("spaet", kind="task", due=date(2026, 11, 3)), state=state)
    assert [(r.title, r.when, r.flag) for r in result.overdue] == [
        ("Rückmeldung Verein", "fällig seit 20.10.2026", "overdue"), ("Alt", "fällig seit 21.10.2026", "overdue")]
    assert [(r.title, r.when, r.href) for r in result.days[5].deadlines] == [
        ("Antwort Schule", "12:00 Uhr", "/mail/" + "s" * 24)]
    assert all({"Erledigt", "Spaet", "Schon beantwortet"}.isdisjoint(titles(d)) for d in result.days)
    html = unescape(render_week(result))
    assert "Überfällig" in html and "1 Rückmeldefrist · 2 überfällig" in html
    only_overdue = week(entry("alt", kind="task", due=date(2026, 10, 20)))
    assert summary(only_overdue) == "1 überfällig"


def test_follow_up_reminders_of_the_week_are_shown_on_their_day():
    task = entry("formular", kind="task", due=date(2026, 10, 30))
    settings = FollowUpSettings(enabled=True, task_normal=["8d@09:00", "2d@09:00", "0d@09:00"])
    planned = plan(NS(agenda=(task,)), FollowUpState(), settings, BERLIN)
    result = week(task, planned=planned)
    assert [(d.date.day, [r.when for r in d.reminders]) for d in result.days if d.reminders] == [
        (28, ["09:00 Uhr · Stufe 2 von 3"])]
    assert result.days[5].reminders[0].href == f"/wiedervorlage#task-{'m' * 24}-formular"
    assert summary(result) == "1 Wiedervorlage"


def test_an_unreachable_calendar_is_a_data_gap():
    gap = DayRow("Google Kalender", "Anmeldung abgelehnt", "/zugaenge#google_calendar-1", "gap")
    html = unescape(render_week(week(gaps=(gap,))))
    assert "Datenlücken" in html and "Datenlücke" in html and "Anmeldung abgelehnt" in html


# --- page ----------------------------------------------------------------------------------------


def test_the_week_page_reads_the_stored_state_only(configured):
    web = configured.web
    web.site.clock = lambda: at("2026-10-16T08:00")  # a Friday
    state = follow_ups.load(web.store)
    state.mails["a" * 24] = MailFollowUp(mail_id="a" * 24, title="Rückruf Praxis", due=date(2026, 10, 19),
                                         created_at=at("2026-10-01T10:00"))
    follow_ups.save(web.store, state)
    calls = (web.writer.created, web.writer.removed, web.writer.reconciled)
    response = web.browser.request("GET", "/woche")
    html = unescape(response.body.decode())
    assert response.status == 200 and "Sieben Tage" in html and "16.10.2026 bis 22.10.2026" in html
    assert "Rückruf Praxis" in html and "Rückmeldefristen" in html
    assert (web.writer.created, web.writer.removed, web.writer.reconciled) == calls
    assert customer_may("GET", "/woche")
    start = unescape(web.browser.request("GET", "/").body.decode())
    assert 'href="/woche"' in start


def test_switched_on_follow_ups_add_their_reminders_and_without_configuration_the_page_still_opens(configured):
    web = configured.web
    web.site.clock = lambda: at("2026-10-14T08:00")
    web.site.archive.configuration.active.follow_ups = FollowUpSettings(enabled=True, task_normal=["1d@09:00"],
                                                                        event_normal=[])
    web.site.refresh_overview()
    html = unescape(web.browser.request("GET", "/woche").body.decode())
    assert "Wiedervorlagen" in html and f"/wiedervorlage#task-{MAIL1}-formular" in html
    web.site.archive.configuration = None
    assert web.browser.request("GET", "/woche").status == 200
