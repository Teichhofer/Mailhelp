"""9.10.6 (Planung 9.10, AP 11): the personal day overview on the start page.

Today's events, due tasks, important messages and open decisions come from the stored state alone and
follow the configured time zone. Missing connections appear as a data gap; opening the page calls no
model and reads no provider. Synthetic state only; nothing is written to a calendar or task list.
"""
from __future__ import annotations

import json
import re
from datetime import UTC, date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from mailhelp import state_names
from mailhelp.domain.mail import MailState, Summary
from mailhelp.domain.proposal import ProposalStatus
from mailhelp.i18n import Locale, use_locale
from mailhelp.notifications.briefing_aggregate import BriefingSummary, mail_entry
from mailhelp.review.view_models import AgendaEntry, Overview
from mailhelp.web.day_overview import DayOverview, DayRow, build_day, day_window, render_day
from tests.fakes.factories import build_proposal
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.fakes.shared_web_v12 import configure
from tests.scenarios.web_scenario import mail_id, save_mail

BERLIN = ZoneInfo("Europe/Berlin")
NOW = datetime(2027, 1, 7, 10, 0, tzinfo=BERLIN)
CET = timezone(timedelta(hours=1))
CREATED, PENDING = ProposalStatus.CREATED, ProposalStatus.PENDING_CONFIRMATION
MISSING = {"service": "google_calendar", "cause": "target_missing", "profile": 1}


def entry(title, kind="event", status=CREATED, **times):
    return AgendaEntry("m" + title, "p1", kind, title, status, **times)


def overview(*agenda, open_count=0):
    return Overview(relevance=(), open=(object(),) * open_count, recent=(), run=None, damaged=0, fingerprint="f",
                    agenda=agenda)


def titles(rows):
    return [row.title for row in rows]


def test_events_tasks_and_decisions_are_sorted_into_the_users_day():
    """Acceptance: over midnight, all day and overdue, each in the user's time zone."""
    day = build_day(overview(
        entry("Nachtdienst", start=datetime(2027, 1, 6, 22, tzinfo=CET), end=datetime(2027, 1, 7, 2, tzinfo=CET)),
        entry("Gestern bis Mitternacht", start=datetime(2027, 1, 6, 20, tzinfo=CET),
              end=datetime(2027, 1, 7, 0, tzinfo=CET)),
        entry("Spätschicht", start=datetime(2027, 1, 7, 23, tzinfo=CET), end=datetime(2027, 1, 8, 1, tzinfo=CET)),
        entry("Frühstück", start=datetime(2027, 1, 6, 23, 30, tzinfo=UTC), end=datetime(2027, 1, 7, 0, 30, tzinfo=UTC)),
        entry("Ferientag", start=date(2027, 1, 7), end=date(2027, 1, 8)),
        entry("Gestriger Ganztag", start=date(2027, 1, 6), end=date(2027, 1, 7)),
        entry("Ohne Ende", start=date(2027, 1, 7)),
        entry("Erinnerung", start=datetime(2027, 1, 7, 9, tzinfo=CET)),
        entry("Morgen", start=datetime(2027, 1, 8, 9, tzinfo=CET), end=datetime(2027, 1, 8, 10, tzinfo=CET)),
        entry("Formular", "task", due=date(2027, 1, 5)),
        entry("Rückruf", "task", due=datetime(2027, 1, 6, 23, 30, tzinfo=UTC)),
        entry("Gestern spät", "task", due=datetime(2027, 1, 6, 22, 30, tzinfo=UTC)),
        entry("Heute", "task", due=date(2027, 1, 7)),
        entry("Übermorgen", "task", due=date(2027, 1, 9)),
        entry("Zu bestätigen", status=PENDING, start=datetime(2027, 1, 7, 15, tzinfo=CET),
              end=datetime(2027, 1, 7, 16, tzinfo=CET)),
        entry("Verworfen", "task", status=ProposalStatus.REJECTED, due=date(2027, 1, 7)),
        entry("Ohne Datum", "task"),
    ), (), (), BERLIN, NOW)
    assert day.today == date(2027, 1, 7)
    assert titles(day.events) == ["Ferientag", "Ohne Ende", "Nachtdienst", "Frühstück", "Erinnerung", "Spätschicht"]
    whens = {row.title: row.when for row in day.events}
    assert whens["Nachtdienst"] == "06.01.2027, 22:00 Uhr – 02:00 Uhr"
    assert whens["Frühstück"] == "00:30 Uhr – 01:30 Uhr" and whens["Ferientag"] == "ganztägig"
    assert whens["Spätschicht"] == "23:00 Uhr – 08.01.2027, 01:00 Uhr" and whens["Erinnerung"] == "09:00 Uhr"
    assert titles(day.tasks) == ["Formular", "Gestern spät", "Heute", "Rückruf"]
    rows = {row.title: row for row in day.tasks}
    assert rows["Formular"].flag == "overdue" and rows["Formular"].when == "überfällig seit 05.01.2027"
    assert rows["Gestern spät"].flag == "overdue" and rows["Heute"].when == "heute"
    assert rows["Rückruf"].flag == "" and rows["Rückruf"].when == "heute, 00:30 Uhr"
    assert [(row.title, row.flag) for row in day.decisions] == [("Zu bestätigen", "open")]
    assert day.events[0].href == "/vorschlag/mFerientag/p1"


def test_a_day_with_a_clock_change_has_23_hours():
    start, end = day_window(BERLIN, datetime(2027, 3, 28, 12, tzinfo=BERLIN))
    assert end.astimezone(UTC) - start.astimezone(UTC) == timedelta(hours=23) and start.hour == end.hour == 0


def test_messages_are_capped_and_link_to_their_mail():
    messages = tuple(BriefingSummary(f"mail{n}", f"Betreff {n}", "Text", ("Freitag",) if n == 0 else ())
                     for n in range(7))
    day = build_day(overview(open_count=3), messages, (), BERLIN, NOW)
    assert titles(day.messages) == [f"Betreff {n}" for n in range(5)] and day.more_messages == 2
    assert day.messages[0].when == "Frist: Freitag" and day.messages[1].when == ""
    assert day.messages[0].href == "/mail/mail0" and day.open_total == 3


def test_the_card_links_every_row_and_names_gaps_and_empty_groups():
    gap = DayRow("Kalender · Privat (1) · Google Kalender", "Kalender nicht gefunden.", "/zugaenge#google_calendar-1",
                 "gap")
    html = render_day(DayOverview(
        date(2027, 1, 7), events=(DayRow("Termin <A>", "09:00 Uhr", "/vorschlag/m/p"),),
        tasks=(DayRow("Formular", "überfällig seit 05.01.2027", "/vorschlag/m/q", "overdue"),
               DayRow("Heute", "heute", "/vorschlag/m/s")),
        decisions=(DayRow("Offen", "", "/vorschlag/m/r", "open"),),
        messages=(DayRow("Schule", "", "/mail/m"),), gaps=(gap,), open_total=4, more_messages=2))
    # Folded, the summary names the whole day; a data gap stands out.
    assert html.startswith('<details class="card day-overview" id="tagesuebersicht-karte"><summary>'
                           '<h2 id="tagesuebersicht">Heute, 07.01.2027</h2> <span class="meta">1 Termin · '
                           '2 fällige Aufgaben (davon 1 überfällig) · 3 wichtige Nachrichten · 1 Entscheidung heute'
                           '</span> <span class="badge danger">1 Datenlücke</span></summary>')
    assert '<a href="/vorschlag/m/p">Termin &lt;A&gt;</a> <span class="meta">09:00 Uhr</span>' in html
    assert '<span class="badge warn">überfällig</span>' in html and '<span class="badge danger">Datenlücke</span>' in html
    assert '<a href="/zugaenge#google_calendar-1">' in html and '<a href="/mails">2 weitere Nachrichten von heute</a>' in html
    # Open decisions are the list below; the card counts the ones due today instead of repeating them.
    assert "<h3>Heute zu entscheiden</h3><p>1 von 4 offenen Entscheidungen sind heute fällig oder überfällig.</p>" in html
    assert "/vorschlag/m/r" not in html
    assert html.index("Datenlücken") < html.index("Termine heute") < html.index("Fällige Aufgaben")
    empty = render_day(DayOverview(date(2027, 1, 7)))
    assert '<span class="meta">Keine Termine oder fälligen Aufgaben bekannt.</span></summary>' in empty
    assert "Keine Termine bekannt." in empty and "Keine fälligen Aufgaben bekannt." in empty
    assert "Datenlücke" not in empty and "Wichtige Nachrichten" not in empty and "zu entscheiden" not in empty
    assert "<p>1 offene Entscheidung, keine heute fällig.</p>" in render_day(DayOverview(date(2027, 1, 7), open_total=1))
    many = render_day(DayOverview(date(2027, 1, 7), events=(gap, gap), tasks=(gap,), messages=(gap, gap),
                                  decisions=(gap, gap), gaps=(gap, gap), open_total=2))
    assert ("2 Termine · 1 fällige Aufgabe · 2 wichtige Nachrichten · 2 Entscheidungen heute</span> "
            '<span class="badge danger">2 Datenlücken</span>') in many
    assert "<p>2 offene Entscheidungen, keine heute fällig.</p>" in render_day(DayOverview(date(2027, 1, 7),
                                                                                          open_total=2))


def test_the_card_speaks_english():
    with use_locale(Locale.EN):
        html = render_day(DayOverview(date(2027, 1, 7), tasks=(DayRow("Form", "x", "/v", "overdue"),), open_total=3))
    assert "Today, Jan 7, 2027" in html and "Due tasks" in html and "overdue" in html and "No events known." in html
    assert "1 due task (1 of them overdue)" in html and "3 open decisions, none due today." in html


def save(web, proposal, mail="a" * 24):
    web.store.save(state_names.proposal(mail, proposal.id), proposal.model_dump(mode="json"))


def page(web, path="/"):
    return web.browser.request("GET", path).body.decode()


def answer(web):
    return json.loads(web.browser.request("GET", "/api/stand", accept="application/json").body)


def test_the_start_page_shows_the_day_without_a_model_or_provider_call(web, monkeypatch):
    web.site.clock = lambda: NOW
    save(web, build_proposal(id="d1", kind="event", title="Elternabend", status="created",
                             start=datetime(2027, 1, 7, 19, tzinfo=CET), end=datetime(2027, 1, 7, 20, tzinfo=CET)))
    save(web, build_proposal(id="d2", title="Formular abgeben", status="created", due=date(2027, 1, 5)))
    calls = []
    monkeypatch.setattr("mailhelp.notifications.briefing_aggregate.BriefingAggregator.collect",
                        lambda *args: calls.append(args))
    web.site.refresh_overview()
    budget = web.store.peek("llm-budget")
    html = page(web)
    assert '<details class="card day-overview"' in html and "Heute, 07.01.2027" in html
    assert '<a href="/vorschlag/aaaaaaaaaaaaaaaaaaaaaaaa/d1">Elternabend</a>' in html
    assert "überfällig seit 05.01.2027" in html
    assert html.index("day-overview") < html.index("open-items")
    assert calls == [] and web.writer.created == 0 and web.store.peek("llm-budget") == budget
    # The tool row narrows the list only; the narrowed list shows no day overview.
    narrowed = web.browser.request("GET", "/?filter=tasks")
    assert narrowed.status == 200 and "day-overview" not in narrowed.body.decode()


def test_the_page_and_its_state_answer_agree_and_follow_the_day(web):
    web.site.clock = lambda: NOW
    fingerprint = re.search(r'data-fingerprint="([^"]+)"', page(web)).group(1)
    assert answer(web)["fingerprint"] == fingerprint  # no reload loop
    web.site.clock = lambda: NOW + timedelta(days=1)
    assert answer(web)["fingerprint"] != fingerprint  # a new day refreshes the overview


def test_missing_and_failing_connections_are_data_gaps(web, tmp_path):
    configure(web, tmp_path)
    assert web.site.review.day.gaps() == ()
    web.site.archive.metrics.observe("access_check_failed", MISSING)
    gaps = web.site.review.day.gaps()
    assert [(row.flag, row.href) for row in gaps] == [("gap", "/zugaenge#google_calendar-1")]
    assert "Datenlücke" in page(web)


def test_without_a_calendar_the_day_is_a_gap(web, monkeypatch):
    from mailhelp.web.status_accounts import AccountInfo

    assert web.site.review.day.gaps() == ()  # nothing configured: nothing to name
    monkeypatch.setattr(type(web.site), "status_accounts",
                        lambda self: (AccountInfo("google_calendar:1", "Kalender", False),
                                      AccountInfo("todoist:1", "Aufgaben", True), AccountInfo("telegram", "T", True)))
    assert [(row.title, row.href) for row in web.site.review.day.gaps()] == [("Kein Kalender verbunden", "/zugaenge")]


def finished(store, number, stamp):
    save_mail(store, number, "Schule <schule@x.test>", f"Betreff {number}", text="Synthetisch")
    state = store.load_model("mail-" + mail_id(number), MailState)
    state.created_at = state.updated_at = stamp
    state.steps.completion = state.steps.relevance = state.steps.summary = "completed"
    state.summary = Summary(sentences=["Synthetische Zusammenfassung"], deadlines=["Freitag"])
    store.save("mail-" + state.id, state.model_dump(mode="json"))


def test_todays_messages_are_read_again_only_after_their_file_changed(web, monkeypatch):
    """With thousands of mails, reading every state on each view took over a second (load test)."""
    import mailhelp.web.day_overview as module

    reads = []
    monkeypatch.setattr(module, "mail_entry", lambda store, name: reads.append(name) or mail_entry(store, name))
    finished(web.store, 9, NOW - timedelta(hours=1))
    finished(web.store, 10, NOW - timedelta(days=2))
    finished(web.store, 11, NOW - timedelta(minutes=30))
    (web.store.directory / ("mail-" + "e" * 24 + ".json")).write_text("{", encoding="utf-8")
    source = web.site.review.day
    assert [item.subject for item in source.messages(BERLIN, NOW)] == ["Betreff 11", "Betreff 9"]
    first = len(reads)
    assert first >= 4 and "mail-" + "e" * 24 in reads
    assert len(source.messages(BERLIN, NOW)) == 2 and len(reads) == first  # nothing changed, nothing read
    finished(web.store, 9, NOW - timedelta(hours=2))
    source.messages(BERLIN, NOW)
    assert reads[first:] == ["mail-" + mail_id(9)]
    web.site.clock = lambda: NOW
    html = page(web)
    assert f'<a href="/mail/{mail_id(11)}">Betreff 11</a> <span class="meta">Frist: Freitag</span>' in html


def test_a_message_never_shows_a_past_date_as_its_deadline(web):
    """Regression (11.0.7): the first date of the summary was shown, even a birth date."""
    finished(web.store, 9, NOW - timedelta(hours=1))
    web.site.clock = lambda: NOW
    for deadlines, shown in ((["08.04.1951", "31.12.2099"], ' <span class="meta">Frist: 31.12.2099</span>'),
                             (["08.04.1951"], "")):
        state = web.store.load_model("mail-" + mail_id(9), MailState)
        state.summary = Summary(sentences=["Synthetische Zusammenfassung"], deadlines=deadlines)
        web.store.save("mail-" + state.id, state.model_dump(mode="json"))
        assert f'<a href="/mail/{mail_id(9)}">Betreff 9</a>{shown}</li>' in page(web)


def test_the_mail_page_lists_no_date_from_before_the_mail(web):
    """Regression (11.0.7): birth dates of an attachment stood under "Fristen"."""
    from mailhelp.web.archive_pages import analysis_section

    state = web.store.load_model("mail-" + mail_id(1), MailState)
    state.mail = {"text": "x", "imap_received_at": "2026-11-09T08:00:00+00:00"}
    record = {"summary": {"sentences": ["Kurz."], "deadlines": ["08.04.1951", "10.11.2026"]}}
    assert "<p>Fristen: 10.11.2026</p>" in analysis_section(mail_id(1), state, record)
