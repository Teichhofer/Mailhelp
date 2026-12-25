"""10.2.1 (Planung 10.2, AP 16): a rolling seven-day overview – today and the six following local days.

``/woche`` joins per local calendar day the events, due tasks, reply deadlines (mail follow-ups) and the
follow-up reminders of that day, and shows what is overdue on its own. Each row says whether it is a
proposal still to be decided or an entry already taken over, and links to its source. An event over
several days appears on every day it touches and counts once in the totals. A calendar or task list that
needs action is a data gap, as on the day card. Opening the page reads only the stored state: no provider
and no model is contacted.

A task or reply deadline marked done under ``/wiedervorlage`` leaves the week; an event stays, because it
still takes place.

10.4.0 (AP 19): a row of an item that belongs to a case names the case. The case adds no row of its own, so
its deadline appears once – as the task or reply deadline it is.
"""
from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from typing import TYPE_CHECKING
from zoneinfo import ZoneInfo

from ..config.follow_ups import FollowUpSettings
from ..i18n import msg, tr
from ..i18n.formatting import clock, clock_suffix, day
from ..notifications import follow_ups
from ..notifications.follow_ups import FollowUpState, Planned, item_key
from ..review import cases
from ..review.cases import titles as case_titles
from ..review.view_models import AgendaEntry, Overview
from .day_overview import OPEN, WRITTEN, DayRow
from .http import Request, Response
from .pages import e, layout, page_head

if TYPE_CHECKING:
    from .auth import WebSession
    from .site import MailhelpSite

DAYS = 7
WEEKDAYS = (msg("Montag"), msg("Dienstag"), msg("Mittwoch"), msg("Donnerstag"), msg("Freitag"), msg("Samstag"),
            msg("Sonntag"))
GROUPS = ("events", "tasks", "deadlines", "reminders")
_FLAGS = {"proposal": ("info", msg("Vorschlag")), "written": ("ok", msg("übernommen")),
          "overdue": ("warn", msg("überfällig")), "gap": ("danger", msg("Datenlücke"))}


@dataclass(frozen=True)
class WeekDay:
    date: date
    events: tuple[DayRow, ...] = ()
    tasks: tuple[DayRow, ...] = ()
    deadlines: tuple[DayRow, ...] = ()
    reminders: tuple[DayRow, ...] = ()


@dataclass(frozen=True)
class WeekOverview:
    days: tuple[WeekDay, ...]
    overdue: tuple[DayRow, ...] = ()
    gaps: tuple[DayRow, ...] = ()
    # Each item once, however many days it touches.
    totals: dict[str, int] = field(default_factory=dict)


def event_days(start: date | datetime, end: date | datetime | None, zone: ZoneInfo) -> tuple[date, ...]:
    """Every local day an event touches; an all-day end date and an end at local midnight are exclusive."""
    if isinstance(start, datetime):
        first = start.astimezone(zone).date()
        until = end.astimezone(zone) if isinstance(end, datetime) else start.astimezone(zone)
        last = until.date() - timedelta(days=1) if until.time() == time() and until.date() > first else until.date()
    else:
        first = start
        last = end - timedelta(days=1) if isinstance(end, date) and not isinstance(end, datetime) and end > start \
            else start
    return tuple(first + timedelta(days=offset) for offset in range((last - first).days + 1))


def _clock(value: datetime, zone: ZoneInfo) -> str:
    return clock(value.astimezone(zone)) + clock_suffix()


@dataclass
class _Week:
    first: date
    zone: ZoneInfo
    rows: dict[tuple[str, date], list[DayRow]] = field(default_factory=dict)
    overdue: list[DayRow] = field(default_factory=list)
    counted: dict[str, set[str]] = field(default_factory=lambda: {group: set() for group in GROUPS})
    # 10.4.0: member key -> title of its case.
    cases: Mapping[str, str] = field(default_factory=dict)

    def label(self, key: str, when: str) -> str:
        case = self.cases.get(key)
        return " · ".join(part for part in (when, tr("Vorgang: {title}", title=case) if case else "") if part)

    def inside(self, on: date) -> bool:
        return self.first <= on < self.first + timedelta(days=DAYS)

    def add(self, group: str, on: date, key: str, row: DayRow) -> None:
        self.rows.setdefault((group, on), []).append(row)
        self.counted[group].add(key)

    def rows_of(self, group: str, on: date) -> tuple[DayRow, ...]:
        return _sorted(self.rows.get((group, on), []))


def _sorted(rows: Iterable[DayRow]) -> tuple[DayRow, ...]:
    return tuple(sorted(rows, key=lambda row: (row.order, row.title)))


def _flag(entry: AgendaEntry) -> str:
    return "proposal" if entry.status in OPEN else "written"


def _event(week: _Week, entry: AgendaEntry, start: date | datetime) -> None:
    days = event_days(start, entry.end, week.zone)
    href = f"/vorschlag/{entry.mail_id}/{entry.proposal_id}"
    key = item_key("event", entry.mail_id, entry.proposal_id)
    for number, on in enumerate(days, start=1):
        if not week.inside(on):
            continue
        timed = isinstance(start, datetime) and number == 1
        when = _clock(start, week.zone) if isinstance(start, datetime) and timed else tr("ganztägig")
        if len(days) > 1:
            when += " · " + tr("Tag {number} von {total}", number=number, total=len(days))
        order = (1, start.timestamp()) if isinstance(start, datetime) and timed else (0, 0.0)
        week.add("events", on, key, DayRow(entry.title, week.label(key, when), href, _flag(entry), order))


def _dated(week: _Week, group: str, key: str, title: str, due: date | datetime, href: str, flag: str) -> None:
    on = due.astimezone(week.zone).date() if isinstance(due, datetime) else due
    when = _clock(due, week.zone) if isinstance(due, datetime) else ""
    order = (1, due.timestamp()) if isinstance(due, datetime) else (0, 0.0)
    if on < week.first:
        week.overdue.append(DayRow(title, week.label(key, tr("fällig seit {day}", day=day(on))), href, "overdue",
                                   (on.toordinal(), *order)))
    elif week.inside(on):
        week.add(group, on, key, DayRow(title, week.label(key, when), href, flag, order))


def build_week(overview: Overview, state: FollowUpState, planned: Iterable[Planned], gaps: tuple[DayRow, ...],
               zone: ZoneInfo, now: datetime, cases: Mapping[str, str] | None = None) -> WeekOverview:
    """Sort the stored entries into today and the six following local days; nothing outside is read."""
    week = _Week(now.astimezone(zone).date(), zone, cases=cases or {})
    for entry in overview.agenda:
        if entry.status not in OPEN | WRITTEN:
            continue
        if entry.kind == "event" and entry.start is not None:
            _event(week, entry, entry.start)
        elif entry.kind == "task" and entry.due is not None:
            key = item_key("task", entry.mail_id, entry.proposal_id)
            if key not in state.done:
                _dated(week, "tasks", key, entry.title, entry.due, f"/vorschlag/{entry.mail_id}/{entry.proposal_id}",
                       _flag(entry))
    for mail in state.mails.values():
        key = item_key("mail", mail.mail_id)
        if key not in state.done:
            _dated(week, "deadlines", key, mail.title, mail.due, f"/mail/{mail.mail_id}", "")
    start = datetime.combine(week.first, time(), zone)
    for planned_item in planned:
        for trigger in planned_item.triggers:
            on = trigger.at.astimezone(zone).date()
            if trigger.at >= start and week.inside(on):
                week.add("reminders", on, trigger.reference, DayRow(
                    planned_item.item.title, _clock(trigger.at, zone) + " · "
                    + tr("Stufe {number} von {total}", number=trigger.number, total=trigger.total),
                    "/wiedervorlage#" + planned_item.item.key.replace(":", "-"), "", (1, trigger.at.timestamp())))
    days = tuple(WeekDay(on, *(week.rows_of(group, on) for group in GROUPS))
                 for on in (week.first + timedelta(days=offset) for offset in range(DAYS)))
    return WeekOverview(days, _sorted(week.overdue), gaps, {group: len(keys) for group, keys in week.counted.items()})


def _item(row: DayRow) -> str:
    when = f' <span class="meta">{e(row.when)}</span>' if row.when else ""
    flag = ""
    if row.flag:
        tone, label = _FLAGS[row.flag]
        flag = f' <span class="badge {tone}">{e(tr(label))}</span>'
    return f'<li><a href="{e(row.href)}">{e(row.title)}</a>{when}{flag}</li>'


def _group(title: str, rows: tuple[DayRow, ...]) -> str:
    if not rows:
        return ""
    return f'<div class="day-group"><h3>{e(title)}</h3><ul class="day-list">{"".join(map(_item, rows))}</ul></div>'


_COUNTS = {"events": (msg("{count} Termin"), msg("{count} Termine")),
           "tasks": (msg("{count} Aufgabe"), msg("{count} Aufgaben")),
           "deadlines": (msg("{count} Rückmeldefrist"), msg("{count} Rückmeldefristen")),
           "reminders": (msg("{count} Wiedervorlage"), msg("{count} Wiedervorlagen"))}
_TITLES = {"events": msg("Termine"), "tasks": msg("Aufgaben"), "deadlines": msg("Rückmeldefristen"),
           "reminders": msg("Wiedervorlagen")}


def summary(week: WeekOverview) -> str:
    """The seven days in one line; a multi-day event counts once."""
    parts = [tr(_COUNTS[group][0] if week.totals[group] == 1 else _COUNTS[group][1], count=week.totals[group])
             for group in GROUPS if week.totals[group]]
    if week.overdue:  # Regression 10.2.1: an overdue item alone read as an empty week.
        parts.append(tr("{count} überfällig", count=len(week.overdue)))
    return " · ".join(parts) or tr("Keine Termine, Aufgaben oder Fristen in diesen sieben Tagen.")


def render_week(week: WeekOverview) -> str:
    first, last = week.days[0].date, week.days[-1].date
    parts = [page_head(tr("Sieben Tage"), tr("Übersicht"), tr("{first} bis {last}", first=day(first), last=day(last)),
                       back=("/", tr("Zur Übersicht"))),
             f'<p class="meta">{e(summary(week))}</p>'
             f'<p class="meta"><a href="/kalender?ansicht=woche&amp;datum={first.isoformat()}">'
             f'{e(tr("Woche im Kalender anzeigen"))}</a></p>']
    if week.gaps:
        parts.append(f'<section class="card">{_group(tr("Datenlücken"), week.gaps)}</section>')
    if week.overdue:
        parts.append(f'<section class="card">{_group(tr("Überfällig"), week.overdue)}</section>')
    for entry in week.days:
        label = tr("Heute") if entry.date == first else tr(WEEKDAYS[entry.date.weekday()])
        body = "".join(_group(tr(_TITLES[group]), getattr(entry, group)) for group in GROUPS)
        parts.append(f'<section class="card week-day" id="tag-{entry.date.isoformat()}">'
                     f'<h2>{e(label)}, {e(day(entry.date))}</h2>'
                     + (body or f'<p class="meta">{e(tr("Nichts geplant."))}</p>') + "</section>")
    return "".join(parts)


def render_card(week: WeekOverview) -> str:
    """10.7.2: the same week as the body of a card on the start page; only days with something on them."""
    parts = [_group(tr("Datenlücken"), week.gaps), _group(tr("Überfällig"), week.overdue)]
    for entry in week.days:
        label = tr("Heute") if entry.date == week.days[0].date else tr(WEEKDAYS[entry.date.weekday()])
        rows = tuple(row for group in GROUPS for row in getattr(entry, group))
        parts.append(_group(f"{label}, {day(entry.date)}", rows))
    return f'<div class="day-groups">{"".join(parts)}</div>' if any(parts) else ""


class WeekSite:
    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        site.app.route("GET", "/woche", site.signed_in(self.page))

    def build(self) -> WeekOverview:
        site = self.site
        zone, now = ZoneInfo(site.configured_timezone), site.clock()
        configuration = site.archive.configuration
        settings = configuration.active.follow_ups if configuration is not None else FollowUpSettings()
        overview = site.views.overview()
        state = follow_ups.load(site.views.store)
        # Switched off, follow-ups plan no reminder; reply deadlines still belong to the week.
        planned = follow_ups.plan(overview, state, settings, zone) if settings.enabled else ()
        return build_week(overview, state, planned, site.review.day.gaps(), zone, now,
                          case_titles(cases.load(site.views.store)))

    def page(self, request: Request, session: WebSession) -> Response:
        return Response.html(200, layout(tr("Sieben Tage"), render_week(self.build()), active="/"))


__all__ = ["DAYS", "WeekDay", "WeekOverview", "WeekSite", "build_week", "event_days", "render_card",
           "render_week", "summary"]
