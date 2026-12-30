"""9.10.6: the personal day overview on the start page.

Everything comes from the stored state: dated events and tasks of the published overview, the
mail summaries of today (as the briefing evaluation reads them) and the recorded state of every
connection. Opening the page reads no provider and calls no model. Days follow the configured
time zone: an event over midnight belongs to both days, an all-day event ends before its
(exclusive) end date and a task due before today is overdue.
"""
from __future__ import annotations

import hashlib
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import TYPE_CHECKING
from zoneinfo import ZoneInfo

from ..domain.proposal import ProposalStatus
from ..i18n import msg, tr
from ..i18n.formatting import clock, clock_suffix, day, day_time
from ..notifications.briefing_aggregate import BriefingSummary, MailEntry, mail_entry
from ..persistence.storage import CorruptState
from ..review.view_models import AgendaEntry, Overview
from ..state_names import is_mail_state
from ..text.deadlines import open_deadlines
from .connection_state import CALENDAR_SERVICES, TASK_SERVICES
from .pages import e

if TYPE_CHECKING:
    from .site import MailhelpSite

# Written, being written or simulated: the entry is (or will be) at the target.
WRITTEN = frozenset({ProposalStatus.CONFIRMED, ProposalStatus.WRITING, ProposalStatus.VERIFYING,
                     ProposalStatus.CREATED, ProposalStatus.SIMULATED})
OPEN = frozenset({ProposalStatus.PENDING_CONFIRMATION, ProposalStatus.NEEDS_CLARIFICATION})
MESSAGE_LIMIT = 5
_CALENDARS, _TASKS = frozenset(CALENDAR_SERVICES.values()), frozenset(TASK_SERVICES.values())


@dataclass(frozen=True)
class DayRow:
    title: str
    when: str
    href: str
    flag: str = ""
    order: tuple[object, ...] = ()


@dataclass(frozen=True)
class DayOverview:
    today: date
    events: tuple[DayRow, ...] = ()
    tasks: tuple[DayRow, ...] = ()
    decisions: tuple[DayRow, ...] = ()
    messages: tuple[DayRow, ...] = ()
    gaps: tuple[DayRow, ...] = ()
    open_total: int = 0
    more_messages: int = 0

    @property
    def digest(self) -> str:
        """Changes when anything the overview shows changes, including the day itself."""
        parts = (self.today, self.events, self.tasks, self.decisions, self.messages, self.gaps,
                 self.open_total, self.more_messages)
        return hashlib.sha256(repr(parts).encode("utf-8")).hexdigest()[:8]


@dataclass(frozen=True)
class _Day:
    today: date
    start: datetime
    end: datetime
    zone: ZoneInfo


def day_window(zone: ZoneInfo, now: datetime) -> tuple[datetime, datetime]:
    """Local midnight to the next local midnight; a day with a clock change has 23 or 25 hours."""
    today = now.astimezone(zone).date()
    return datetime.combine(today, time(), zone), datetime.combine(today + timedelta(days=1), time(), zone)


def _moment(value: datetime, frame: _Day) -> str:
    local = value.astimezone(frame.zone)
    return clock(local) + clock_suffix() if local.date() == frame.today else day_time(local)


def _event(entry: AgendaEntry, start: date, frame: _Day) -> DayRow | None:
    end = entry.end or start
    href = f"/vorschlag/{entry.mail_id}/{entry.proposal_id}"
    if isinstance(start, datetime):
        until = end if isinstance(end, datetime) else start
        if not (start < frame.end and (until > frame.start or start >= frame.start)):
            return None
        when = _moment(start, frame) + ("" if until == start else " – " + _moment(until, frame))
        return DayRow(entry.title, when, href, order=(1, start.timestamp()))
    last = end if end > start else start + timedelta(days=1)  # the end date of an all-day event is exclusive
    if not start <= frame.today < last:
        return None
    return DayRow(entry.title, tr("ganztägig"), href, order=(0, start.toordinal()))


def _task(entry: AgendaEntry, due: date, frame: _Day) -> DayRow | None:
    href = f"/vorschlag/{entry.mail_id}/{entry.proposal_id}"
    if isinstance(due, datetime):
        local = due.astimezone(frame.zone)
        on, order = local.date(), (local.date().toordinal(), 1, due.timestamp())
        when = tr("heute, {time}", time=clock(local) + clock_suffix()) if on == frame.today else ""
    else:
        on, order, when = due, (due.toordinal(), 0, 0.0), tr("heute")
    if on > frame.today:
        return None
    if on < frame.today:
        return DayRow(entry.title, tr("überfällig seit {day}", day=day(on)), href, "overdue", order)
    return DayRow(entry.title, when, href, order=order)


def _row(entry: AgendaEntry, frame: _Day) -> DayRow | None:
    """Events have a start, tasks a due date (``Proposal`` checks both)."""
    if entry.start is not None:
        return _event(entry, entry.start, frame)
    if entry.due is not None:
        return _task(entry, entry.due, frame)
    return None


def _sorted(rows: Iterable[DayRow]) -> tuple[DayRow, ...]:
    return tuple(sorted(rows, key=lambda row: (row.order, row.title)))


def build_day(overview: Overview, messages: tuple[BriefingSummary, ...], gaps: tuple[DayRow, ...],
              zone: ZoneInfo, now: datetime) -> DayOverview:
    """Sort the stored entries into today's events, due tasks and open decisions."""
    start, end = day_window(zone, now)
    frame = _Day(start.date(), start, end, zone)
    events: list[DayRow] = []
    tasks: list[DayRow] = []
    decisions: list[DayRow] = []
    for entry in overview.agenda:
        row = _row(entry, frame)
        if row is None:
            continue
        if entry.status in OPEN:
            decisions.append(DayRow(row.title, row.when, row.href, "open", row.order))
        elif entry.status in WRITTEN:
            (events if entry.kind == "event" else tasks).append(row)
    shown = []
    for item in messages[:MESSAGE_LIMIT]:
        deadlines = open_deadlines(item.deadlines, frame.today)
        shown.append(DayRow(item.subject, tr("Frist: {deadline}", deadline=deadlines[0]) if deadlines else "",
                            f"/mail/{item.mail_id}"))
    return DayOverview(frame.today, _sorted(events), _sorted(tasks), _sorted(decisions), tuple(shown), gaps,
                       len(overview.open) + len(overview.relevance), max(0, len(messages) - MESSAGE_LIMIT))


_FLAGS = {"overdue": ("warn", msg("überfällig")), "gap": ("danger", msg("Datenlücke"))}


def _item(row: DayRow) -> str:
    when = f' <span class="meta">{e(row.when)}</span>' if row.when else ""
    flag = ""
    if row.flag:
        tone, label = _FLAGS[row.flag]
        flag = f' <span class="badge {tone}">{e(tr(label))}</span>'
    return f'<li><a href="{e(row.href)}">{e(row.title)}</a>{when}{flag}</li>'


def _group(title: str, rows: tuple[DayRow, ...], empty: str = "", extra: str = "") -> str:
    if rows:
        body = f'<ul class="day-list">{"".join(_item(row) for row in rows)}</ul>'
    elif empty:
        body = f'<p class="meta">{e(empty)}</p>'
    else:
        return ""
    return f'<div class="day-group"><h3>{e(title)}</h3>{body}{extra}</div>'


def _counted(number: int, one: str, many: str) -> str:
    return tr(one if number == 1 else many, count=number)


def _summary(overview: DayOverview) -> str:
    """The day in one line, readable while the card is folded; a data gap stands out."""
    overdue = sum(row.flag == "overdue" for row in overview.tasks)
    parts = [_counted(len(overview.events), msg("{count} Termin"), msg("{count} Termine")) if overview.events else "",
             _counted(len(overview.tasks), msg("{count} fällige Aufgabe"), msg("{count} fällige Aufgaben"))
             + (" " + tr("(davon {count} überfällig)", count=overdue) if overdue else "") if overview.tasks else "",
             _counted(len(overview.messages) + overview.more_messages, msg("{count} wichtige Nachricht"),
                      msg("{count} wichtige Nachrichten")) if overview.messages else "",
             _counted(len(overview.decisions), msg("{count} Entscheidung heute"), msg("{count} Entscheidungen heute"))
             if overview.decisions else ""]
    text = " · ".join(part for part in parts if part) or tr("Keine Termine oder fälligen Aufgaben bekannt.")
    gaps = _counted(len(overview.gaps), msg("{count} Datenlücke"), msg("{count} Datenlücken"))
    gaps = f' <span class="badge danger">{e(gaps)}</span>' if overview.gaps else ""
    return f'<span class="meta">{e(text)}</span>{gaps}'


def render_day(overview: DayOverview) -> str:
    """A folded card above the open decisions: one summary line, and on opening each row with a link to its source.

    Folded, the first decision stays on the first screen of a phone (6.2.8); the open decisions themselves
    follow as the list below, so the card names how many are due today instead of repeating them.
    """
    more = tr("{count} weitere Nachrichten von heute", count=overview.more_messages)
    more = f'<p class="meta"><a href="/mails">{e(more)}</a></p>' if overview.more_messages else ""
    decisions = ""
    if overview.open_total:
        due = (tr("{due} von {total} offenen Entscheidungen sind heute fällig oder überfällig.",
                  due=len(overview.decisions), total=overview.open_total) if overview.decisions else
               _counted(overview.open_total, msg("{count} offene Entscheidung, keine heute fällig."),
                        msg("{count} offene Entscheidungen, keine heute fällig.")))
        decisions = f'<div class="day-group"><h3>{e(tr("Heute zu entscheiden"))}</h3><p>{e(due)}</p></div>'
    groups = [
        _group(tr("Datenlücken"), overview.gaps),
        _group(tr("Termine heute"), overview.events, tr("Keine Termine bekannt.")),
        _group(tr("Fällige Aufgaben"), overview.tasks, tr("Keine fälligen Aufgaben bekannt.")),
        _group(tr("Wichtige Nachrichten"), overview.messages, extra=more),
        decisions,
    ]
    return ('<details class="card day-overview" id="tagesuebersicht-karte">'
            f'<summary><h2 id="tagesuebersicht">{e(tr("Heute, {day}", day=day(overview.today)))}</h2> '
            f'{_summary(overview)}</summary><div class="day-groups">{"".join(groups)}</div>'
            # 10.2.1 (AP 16): the next seven days, from the same stored state.
            f'<p class="meta"><a href="/woche">{e(tr("Die nächsten sieben Tage"))}</a> · '
            # 10.4.0 (AP 19): cases with their open points and deadlines.
            f'<a href="/vorgaenge">{e(tr("Alle Vorgänge"))}</a></p></details>')


class DaySource:
    """Reads what the day overview needs from the site; nothing here contacts a provider or a model."""

    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        # State name -> (change signatures of the mail and its analysis, entry); only changed files are read.
        self._entries: dict[str, tuple[tuple[object, object], MailEntry | None]] = {}

    def build(self, overview: Overview) -> DayOverview:
        zone, now = ZoneInfo(self.site.configured_timezone), self.site.clock()
        return build_day(overview, self.messages(zone, now), self.gaps(), zone, now)

    def messages(self, zone: ZoneInfo, now: datetime) -> tuple[BriefingSummary, ...]:
        """Today's summaries, newest first, as the briefing reads them; a file is read again only after it changed.

        Reading thousands of mail states on every view of the start page took over a second.
        """
        start, end = day_window(zone, now)
        store = self.site.views.store
        listing = store.scan()
        entries: dict[str, tuple[tuple[object, object], MailEntry | None]] = {}
        with store.locked():
            for name, signature in listing.items():
                if not is_mail_state(name):
                    continue
                key = (signature, listing.get("analysis-" + name[5:]))
                cached = self._entries.get(name)
                if cached is None or cached[0] != key:
                    try:
                        cached = (key, mail_entry(store, name))
                    except CorruptState:
                        cached = (key, None)  # the overview and the briefing name damaged records
                entries[name] = cached
        self._entries = entries
        found = sorted(((entry.stamp, entry.summary) for _key, entry in entries.values()
                        if entry is not None and entry.summary is not None and start < entry.stamp <= end),
                       key=lambda pair: pair[0], reverse=True)
        return tuple(summary for _stamp, summary in found)

    def gaps(self) -> tuple[DayRow, ...]:
        """Calendars and task lists whose recorded state needs action; without a calendar the whole day is a gap."""
        accounts = tuple(account for account in self.site.status_accounts()
                         if account.key.partition(":")[0] in _CALENDARS | _TASKS)
        if not accounts:
            return ()
        states = self.site.connection_states(accounts)
        rows = [DayRow(account.label, states.account(account.key).detail, "/zugaenge#" + account.key.replace(":", "-"),
                       "gap") for account in accounts
                if account.enabled and states.account(account.key).level == "action"]
        if not any(account.enabled and account.key.partition(":")[0] in _CALENDARS for account in accounts):
            rows.insert(0, DayRow(tr("Kein Kalender verbunden"), tr("Termine fehlen in dieser Übersicht."),
                                  "/zugaenge", "gap"))
        return tuple(rows)


__all__ = ["DayOverview", "DayRow", "DaySource", "build_day", "day_window", "render_day"]
