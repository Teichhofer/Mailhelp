"""10.6 (Planung 10.6, AP 42c/42d): the calendar page – any week or month with what the calendars say and what is
proposed.

``/kalender?ansicht=woche&datum=2026-12-31&profil=1&profil=2`` reads the calendars bound to the chosen target
profiles once for the visible days and lays the stored proposals onto them. Opening the page only reads: it writes
nothing, queues no command and calls no model. The address holds view, date and chosen calendars and nothing else;
invalid values are refused before any calendar is asked, and an unknown profile never falls back to all calendars.

10.6.3: ``ansicht=monat`` shows the complete weeks of a month as a table with at most three entries per day; below
it every day is listed in full. "3 weitere" leads to that list on the same page, so no further request is needed.
Phones show only the list. Days are addressed by ``#tag-<date>``, which also is where a way back leads.

A calendar that was not read completely is named above the days with the time of the check and the next step. The
page then says nothing about free time. After reading, session, offered calendars and bindings are checked again,
because an answer may arrive after a sign-out or a changed target.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from typing import TYPE_CHECKING
from urllib.parse import parse_qsl, urlencode
from zoneinfo import ZoneInfo

from .. import state_names
from ..config.policies import active_profiles, target_profiles
from ..domain.proposal import Proposal
from ..external.providers import CALENDAR_LABELS
from ..i18n import msg, tr
from ..i18n.formatting import clock, day, day_time
from ..mailbox.mailbox_settings import profile_label
from ..persistence.storage import CorruptState
from ..review.calendar_day import DayEntry, DayView, Interval
from ..review.calendar_merge import candidates, merge
from ..review.calendar_period import (
    FIRST_YEAR,
    LAST_YEAR,
    CalendarItem,
    CalendarPeriod,
    CalendarSourceResult,
    Segment,
    View,
    count,
    layout_days,
    offset_label,
    offsets,
    period,
    step,
)
from ..review.calendar_sources import CalendarBinding, CalendarSources
from .auth import WebSession
from .calendar_day_site import when
from .http import Request, Response
from .pages import e, error_page, layout, notice, page_head
from .week_overview import WEEKDAYS

if TYPE_CHECKING:
    from .site import MailhelpSite

PATH = "/kalender"
MAX_FIELDS = 120
VIEW_NAMES: dict[str, View] = {"woche": "week", "monat": "month"}
VIEW_LABELS: dict[View, str] = {"week": msg("Woche"), "month": msg("Monat")}
# Entries shown in a cell of the month table; the rest is in the list of the day below it.
CELL_LIMIT = 3
# Symbol and word together, so that no state depends on colour.
STATES = {"calendar": ("●", "neutral", msg("Kalender")), "proposal": ("◇", "info", msg("Vorschlag")),
          "change": ("↷", "warn", msg("Änderung offen")), "cancellation": ("✕", "warn", msg("Absage offen")),
          "checking": ("⧗", "warn", msg("Prüfung ausstehend")),
          "deviation": ("≠", "danger", msg("Abweichung prüfen")),
          "unverified": ("?", "neutral", msg("Ungeprüfter letzter Stand"))}
REASONS = {
    "no_target": msg("Für dieses Ziel ist noch kein Kalender gewählt."),
    "disconnected": msg("Die Verbindung zu diesem Kalender ist getrennt."),
    "unreadable": msg("Mailhelp kann dieses Ziel nicht lesen."),
    "forbidden": msg("Mailhelp darf diesen Kalender nicht lesen. Bitte die Verbindung prüfen."),
    "changed": msg("Der Kalender wurde inzwischen gewechselt. Bitte erneut laden."),
    "timeout": msg("Der Kalender hat nicht rechtzeitig geantwortet."),
    "failed": msg("Der Kalender konnte nicht gelesen werden."),
    "partial": msg("Der Kalender wurde nur teilweise gelesen. Es können Termine fehlen."),
    "series": msg("Der Kalender löst Terminserien nicht auf. Wiederkehrende Termine können fehlen."),
}
MONTHS = (msg("Januar"), msg("Februar"), msg("März"), msg("April"), msg("Mai"), msg("Juni"), msg("Juli"),
          msg("August"), msg("September"), msg("Oktober"), msg("November"), msg("Dezember"))
# Reasons that end when the connection is repaired; the others are worth another try.
CONNECTION = frozenset({"no_target", "disconnected", "unreadable", "forbidden"})


# The address of an entry's preparation on a day; empty if it has none.
Address = Callable[[CalendarItem, date], str]


class BadRequest(ValueError):
    """The address names something this page does not offer."""


@dataclass(frozen=True)
class Choice:
    """What the address asks for: view, date and the chosen calendars among the offered ones."""

    shown: CalendarPeriod
    profiles: tuple[int, ...]
    offered: dict[int, str]

    def address(self, on: date | None = None, *, view: View | None = None, fragment: bool = False) -> str:
        """An address of this page, built only from checked values; all calendars need no parameter."""
        target = on or self.shown.anchor
        names = {value: name for name, value in VIEW_NAMES.items()}
        fields = [("ansicht", names[view or self.shown.view]), ("datum", target.isoformat())]
        if set(self.profiles) != set(self.offered):
            fields += [("profil", str(profile)) for profile in self.profiles]
        return f"{PATH}?{urlencode(fields)}" + (f"#tag-{target.isoformat()}" if fragment else "")


def link(on: date) -> str:
    """The week of a date with all calendars, for other pages."""
    return f"{PATH}?{urlencode([('ansicht', 'woche'), ('datum', on.isoformat())])}#tag-{on.isoformat()}"


def parse(query: str, today: date, zone: str, offered: dict[int, str]) -> Choice:
    """The checked address; a repeated single field with two values contradicts itself."""
    try:
        pairs = parse_qsl(query, keep_blank_values=True, max_num_fields=MAX_FIELDS)
    except ValueError as exc:
        raise BadRequest(tr("Die Adresse enthält zu viele Angaben.")) from exc
    values: dict[str, list[str]] = {"ansicht": [], "datum": [], "profil": []}
    for name, value in pairs:
        if name in values and value not in values[name]:
            values[name].append(value)
    if len(values["ansicht"]) > 1 or len(values["datum"]) > 1:
        raise BadRequest(tr("Ansicht und Datum dürfen nur einmal vorkommen."))
    view = VIEW_NAMES.get(values["ansicht"][0] if values["ansicht"] else "woche")
    if view is None:
        raise BadRequest(tr("Diese Ansicht gibt es nicht."))
    try:
        # An emptied date field means today, like no date at all.
        anchor = date.fromisoformat(values["datum"][0]) if values["datum"] and values["datum"][0] else today
        shown = period(view, anchor, zone)
    except ValueError as exc:
        raise BadRequest(tr("Das Datum ist ungültig.")) from exc
    known = {str(number): number for number in offered}
    if any(value not in known for value in values["profil"]):
        raise BadRequest(tr("Dieser Kalender steht nicht zur Wahl."))
    chosen = tuple(sorted(known[value] for value in values["profil"])) or tuple(sorted(offered))
    return Choice(shown, chosen, offered)


def weekday(on: date) -> str:
    return tr(WEEKDAYS[on.weekday()])


def _moment(span: Interval, zone: str) -> str:
    """The start of a span with its day, for a proposed new time."""
    if span.all_day:
        assert span.first is not None
        return f"{weekday(span.first)}, {day(span.first)}"
    assert span.start is not None
    local = span.start.astimezone(ZoneInfo(zone))
    return f"{weekday(local.date())}, {day_time(local)}"


def segment_time(segment: Segment, zone: str) -> str:
    """The time of one day's part; both 02:30 of the autumn night differ by their UTC offset."""
    span = segment.item.span
    if span.all_day:
        return tr("ganztägig") + (" · " + tr("Fortsetzung") if segment.before else "")
    text = when(DayEntry("", span), DayView(segment.day, zone))
    before, after = offsets(segment.day, zone)
    assert span.start is not None
    return text if before == after else f"{text} ({offset_label(span.start, zone)})"


def _badge(state: str) -> str:
    symbol, tone, label = STATES[state]
    return f'<span class="badge {tone}"><span aria-hidden="true">{symbol}</span> {e(tr(label))}</span>'


def _pending(item: CalendarItem, zone: str) -> str:
    """What is still open about an entry of the calendar; the entry itself stays as it is."""
    if item.pending is None:
        return ""
    if item.moved_to is not None:
        text = tr("Verschiebung vorgeschlagen: {when}", when=_moment(item.moved_to, zone))
    else:
        text = {"cancellation": tr("Absage vorgeschlagen"), "checking": tr("Eine Änderung wird noch geprüft"),
                "deviation": tr("In Mailhelp abgesagt, steht noch im Kalender")}.get(
                    item.pending, tr("Änderung vorgeschlagen"))
    return f'<span class="calendar-pending">{_badge(item.pending)} <a href="{e(item.href)}">{e(text)}</a></span>'


def row(segment: Segment, zone: str, names: dict[int, str], address: str = "") -> str:
    """One entry on one day; a private entry of someone else shows nothing but its time and leads nowhere."""
    item = segment.item
    source = ", ".join(names[profile] for profile in item.profiles if profile in names)
    place = f'<span class="meta">{e(item.location)}</span>' if item.location else ""
    title = tr("Belegt") if item.busy_only else (item.title or tr("ohne Titel"))
    label = f'<a href="{e(item.href)}">{e(title)}</a>' if item.href and item.pending is None else e(title)
    if item.state == "change":
        label = f'{e(tr("Verschiebung vorgeschlagen"))}: {label}'
    prepare = (f'<a class="calendar-prepare" href="{e(address)}">{e(tr("Vorbereitung öffnen"))}'
               f'<span class="visually-hidden"> {e(title)}</span></a>' if address else "")
    return (f'<li class="calendar-day-entry is-{item.state}"><span class="calendar-day-time">'
            f'{e(segment_time(segment, zone))}</span> <span class="calendar-day-title">{label}</span> '
            f'{_badge(item.state)}{place}<span class="meta">{e(source)}</span>{_pending(item, zone)}'
            f"{prepare}</li>")


def gaps(results: tuple[CalendarSourceResult, ...]) -> list[CalendarSourceResult]:
    return [result for result in results if result.status != "complete"]


def _names(result: CalendarSourceResult, offered: dict[int, str]) -> str:
    return ", ".join(offered[profile] for profile in result.profiles)


def source_notices(results: tuple[CalendarSourceResult, ...], choice: Choice) -> str:
    """Each calendar that was not read completely, since when, and what to do about it."""
    rows = []
    for result in gaps(results):
        checked = (" " + tr("Geprüft: {when}.", when=day_time(
            result.checked_at.astimezone(ZoneInfo(choice.shown.zone)))) if result.checked_at is not None else "")
        action = (f'<a href="/einstellungen/verbindungen">{e(tr("Verbindungen öffnen"))}</a>'
                  if result.reason in CONNECTION else
                  f'<a href="{e(choice.address())}">{e(tr("Erneut laden"))}</a>')
        rows.append(f'<li><strong>{e(_names(result, choice.offered))}</strong>: {e(tr(REASONS[result.reason]))}'
                    f'{e(checked)} {action}</li>')
    if not rows:
        return ""
    return (f'<section class="notice notice-warn calendar-gaps" role="status">'
            f'<h2>{e(tr("Nicht vollständig gelesen"))}</h2><ul>{"".join(rows)}</ul></section>')


def empty_text(results: tuple[CalendarSourceResult, ...], choice: Choice) -> str:
    """A period without entries is only called empty when every chosen calendar was read completely."""
    missing = gaps(results)
    if not missing:
        return tr("Keine Termine in diesem Zeitraum.")
    return tr("Keine weiteren Termine sichtbar. {names}: nicht vollständig geprüft.",
              names=", ".join(_names(result, choice.offered) for result in missing))


def _heading(choice: Choice) -> str:
    if choice.shown.view == "month":
        return tr("{month} {year}", month=tr(MONTHS[choice.shown.anchor.month - 1]), year=choice.shown.anchor.year)
    year, number = choice.shown.iso_week
    return tr("KW {week}/{year} · {first} bis {last}", week=number, year=year, first=day(choice.shown.days[0]),
              last=day(choice.shown.days[-1]))


def navigation(choice: Choice, today: date) -> str:
    """Back, today and forward as plain links; at the ends of the supported years a direction is left out."""
    links = [(step(choice.shown, -1), tr("Zurück")), (today, tr("Heute")), (step(choice.shown, 1), tr("Weiter"))]
    parts = [f'<a class="button small" href="{e(choice.address(target, fragment=target == today))}">{e(label)}</a>'
             for target, label in links if target is not None]
    views = [f'<a class="button small" href="{e(choice.address(view=view))}"'
             f'{" aria-current=" + chr(34) + "true" + chr(34) if view == choice.shown.view else ""}>'
             f'{e(tr(VIEW_LABELS[view]))}</a>' for view in VIEW_NAMES.values()]
    return (f'<nav class="calendar-nav" aria-label="{e(tr("Zeitraum wählen"))}">{"".join(parts)}</nav>'
            f'<nav class="calendar-nav" aria-label="{e(tr("Ansicht wählen"))}">{"".join(views)}</nav>')


def form(choice: Choice) -> str:
    """A plain GET form for date and calendars; it works without JavaScript."""
    names = {value: name for name, value in VIEW_NAMES.items()}
    boxes = "".join(
        f'<label class="check"><input type="checkbox" name="profil" value="{number}"'
        f'{" checked" if number in choice.profiles else ""}> {e(name)}</label>'
        for number, name in sorted(choice.offered.items()))
    calendars = (f'<fieldset class="calendar-filter"><legend>{e(tr("Kalender"))}</legend>{boxes}</fieldset>'
                 if len(choice.offered) > 1 else "")
    return (f'<form method="get" action="{PATH}" class="calendar-day-form">'
            f'<input type="hidden" name="ansicht" value="{names[choice.shown.view]}">'
            f'<div class="field"><label for="kalender-datum">{e(tr("Datum"))}</label>'
            f'<input id="kalender-datum" name="datum" type="date" value="{choice.shown.anchor.isoformat()}" '
            f'min="{FIRST_YEAR}-01-01" max="{LAST_YEAR}-12-31" required></div>{calendars}'
            f'<button class="button" type="submit">{e(tr("Anzeigen"))}</button></form>')


def day_list(segments: tuple[Segment, ...], choice: Choice, address: Address) -> str:
    return ('<ol class="calendar-day-list">'
            + "".join(row(segment, choice.shown.zone, choice.offered, address(segment.item, segment.day))
                      for segment in segments) + "</ol>")


def day_heading(on: date, today: date) -> str:
    mark = f' <span class="badge accent">{e(tr("Heute"))}</span>' if on == today else ""
    return f"{e(weekday(on))}, {e(day(on))}{mark}"


def outside_text(on: date, choice: Choice) -> str:
    """The word for an edge day of the month view; empty for a day of the shown period."""
    if not choice.shown.outside(on):
        return ""
    return tr("Vormonat") if on < choice.shown.anchor else tr("Folgemonat")


def _cell_entry(segment: Segment, zone: str) -> str:
    """One line of a month cell: time, title and – unless it is a plain calendar entry – the state in words."""
    item = segment.item
    title = tr("Belegt") if item.busy_only else (item.title or tr("ohne Titel"))
    if item.span.all_day or segment.before:
        time = tr("Fortsetzung") if segment.before else tr("ganztägig")
    else:
        assert item.span.start is not None
        time = clock(item.span.start.astimezone(ZoneInfo(zone)))
    state = item.pending or item.state
    mark = _badge(state) if state != "calendar" else ""
    return (f'<li class="is-{item.state}"><span class="calendar-cell-time">{e(time)}</span> '
            f'<span>{e(title)}</span>{mark}</li>')


def _cell(on: date, segments: tuple[Segment, ...], choice: Choice, today: date) -> str:
    """A day of the table: its number leads to the full list, the week link opens the week of that day."""
    outside = outside_text(on, choice)
    notes = "".join(f' <span class="meta">{e(text)}</span>' for text in (
        tr("Heute") if on == today else "", tr("Ausgewählt") if on == choice.shown.anchor else "", outside) if text)
    rest = len(segments) - CELL_LIMIT
    more = (f'<a class="calendar-more" href="#tag-{on.isoformat()}">'
            f'{e(tr("1 weiterer") if rest == 1 else tr("{count} weitere", count=rest))}'
            f'<span class="visually-hidden"> {e(day(on))}</span></a>' if rest > 0 else "")
    entries = "".join(_cell_entry(segment, choice.shown.zone) for segment in segments[:CELL_LIMIT])
    classes = "calendar-cell" + (" is-outside" if outside else "") + (" is-today" if on == today else "")
    return (f'<td class="{classes}"><a class="calendar-cell-day" href="#tag-{on.isoformat()}" '
            f'aria-label="{e(weekday(on))}, {e(day(on))}">{on.day}</a>{notes}'
            + (f"<ul>{entries}</ul>" if entries else "") + more + "</td>")


def render_grid(days: dict[date, tuple[Segment, ...]], choice: Choice, today: date) -> str:
    """The month as a table with weekday headings and one row per ISO week."""
    head = "".join(f'<th scope="col">{e(tr(name))}</th>' for name in WEEKDAYS)
    rows = []
    for week in choice.shown.weeks:
        number = week[0].isocalendar().week
        rows.append(f'<tr><th scope="row"><a href="{e(choice.address(week[0], view="week"))}">'
                    f'{e(tr("KW {week}", week=number))}</a></th>'
                    + "".join(_cell(on, days[on], choice, today) for on in week) + "</tr>")
    return (f'<table class="calendar-month"><caption class="visually-hidden">{e(_heading(choice))}</caption>'
            f'<thead><tr><th scope="col">{e(tr("Woche"))}</th>{head}</tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table>')


def render_days(days: dict[date, tuple[Segment, ...]], choice: Choice, today: date, address: Address) -> str:
    """Every visible day with all its entries; in the month view each day also leads to its week."""
    parts = []
    month = choice.shown.view == "month"
    for on, segments in days.items():
        change = offsets(on, choice.shown.zone)
        hint = (notice(tr("An diesem Tag wird die Uhr umgestellt ({before} → {after}).", before=change[0],
                          after=change[1])) if change[0] != change[1] else "")
        body = (day_list(segments, choice, address) if segments
                else f'<p class="meta">{e(tr("Kein Termin sichtbar."))}</p>')
        outside = outside_text(on, choice)
        note = "".join(f' <span class="meta">{e(text)}</span>' for text in (
            tr("Ausgewählt") if month and on == choice.shown.anchor else "", outside) if text)
        week = (f'<p class="calendar-day-nav"><a href="{e(choice.address(on, view="week", fragment=True))}">'
                f'{e(tr("Woche anzeigen"))}<span class="visually-hidden"> {e(day(on))}</span></a></p>' if month else "")
        empty = "" if segments or not month else " is-empty"
        parts.append(f'<section class="card calendar-week-day{empty}" id="tag-{on.isoformat()}" tabindex="-1">'
                     f'<h2>{day_heading(on, today)}{note}</h2>{hint}{body}{week}</section>')
    return "".join(parts)


class CalendarSite:
    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        # The calendar bound to a target profile (set by the composition); nothing readable without one.
        self.resolve: Callable[[int], CalendarBinding] = lambda profile: CalendarBinding(
            profile, missing="no_target")
        self.sources = CalendarSources(lambda profile: self.resolve(profile), lambda: site.clock(), site.logger)
        site.app.route("GET", PATH, site.signed_in(self.page))

    def offered(self) -> dict[int, str]:
        """The calendars of this instance's active target profiles by profile number, with their names."""
        configuration = self.site.archive.configuration
        if configuration is None:
            return {1: tr("Kalender")}
        settings = configuration.active
        profiles = active_profiles(settings) or target_profiles(settings)
        single = not settings.target_profiles
        return {number: (tr(CALENDAR_LABELS[target.calendar_provider]) if single else
                         f"{profile_label(settings, number)} · {tr(CALENDAR_LABELS[target.calendar_provider])}")
                for number, target in profiles.items()}

    def _today(self) -> date:
        return self.site.clock().astimezone(ZoneInfo(self.site.configured_timezone)).date()

    def proposals(self, results: tuple[CalendarSourceResult, ...], shown: CalendarPeriod) -> list[Proposal]:
        """The current versions of the stored events that matter for these days."""
        store, found = self.site.views.store, []
        for entry in candidates(self.site.overview().agenda, results, shown):
            try:
                proposal = store.peek_model(state_names.proposal(entry.mail_id, entry.proposal_id), Proposal)
            except CorruptState:
                continue
            if proposal is not None:
                found.append(proposal)
        return found

    def page(self, request: Request, session: WebSession) -> Response:
        offered, today = self.offered(), self._today()
        try:
            choice = parse(request.query, today, self.site.configured_timezone, offered)
        except BadRequest as exc:
            return Response.html(422, error_page(tr("Kalender"), str(exc)))
        results = self.sources.read(choice.profiles, choice.shown)
        # The calendars may have taken a while: a session that ended meanwhile sees nothing of them.
        if not self.site.auth.active(session.id):
            return Response.redirect("/anmelden")
        if self.offered() != offered:
            return Response.html(409, error_page(tr("Kalender"), tr(
                "Die Kalenderauswahl wurde inzwischen geändert. Bitte die Seite neu laden.")))
        items = merge(results, self.proposals(results, choice.shown), choice.shown)
        return Response.html(200, layout(tr("Kalender"), self.render(items, results, choice, today, session),
                                         active=PATH))

    def render(self, items: tuple[CalendarItem, ...], results: tuple[CalendarSourceResult, ...], choice: Choice,
               today: date, session: WebSession) -> str:
        # 10.6.5: each entry of a calendar leads to its preparation.
        def address(item: CalendarItem, on: date) -> str:
            return self.site.event_context.link(item, on, choice, session)

        days = layout_days(items, choice.shown)
        total = count(days)
        summary = (tr("1 Eintrag") if total == 1 else tr("{count} Einträge", count=total)) if total \
            else empty_text(results, choice)
        return "".join((
            page_head(tr("Kalender"), tr("Arbeitsbereich"), _heading(choice)), navigation(choice, today),
            form(choice), source_notices(results, choice), f'<p class="meta" id="kalender-summe">{e(summary)}</p>',
            render_grid(days, choice, today) if choice.shown.view == "month" else "",
            render_days(days, choice, today, address),
            f'<p class="meta">{e(tr("Nur lesend: Mailhelp trägt hier nichts ein."))} '
            f'<a href="/woche">{e(tr("Die nächsten sieben Tage"))}</a></p>'))


__all__ = ["PATH", "BadRequest", "CalendarSite", "Choice", "link", "parse"]
