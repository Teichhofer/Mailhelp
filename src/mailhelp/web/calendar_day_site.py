"""9.12.0 (Planung 9.12, AP 36): the target calendar's day before a proposed event is confirmed.

``/vorschlag/<mail>/<proposal>/kalendertag`` reads the chosen day from the bound calendar (only reading; the
provider's window query) and places the proposal on it: entries in time order, all-day entries first, each clash
with the proposal named in words. Another person's private entries appear only as busy. A failed read is shown
as such and never as a free day. Date, time and target come from the address, so a changed date or target is
previewed before anything is saved; the editor below the day then saves exactly these values as a new version,
which still needs its own confirmation. Opening the page creates no entry and queues no command.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import date, datetime, time, timedelta
from typing import TYPE_CHECKING, cast
from urllib.parse import parse_qs, urlencode
from zoneinfo import ZoneInfo

from .. import state_names
from ..domain.proposal import Proposal, ProposalKind
from ..external.contracts import TargetWriter
from ..external.pending_target import PendingTarget
from ..external.roles import CALENDAR_SLOT, profile_slot, provider_key
from ..i18n import msg, tr
from ..i18n.formatting import clock, clock_suffix, day
from ..proposals.target_profiles import UnavailableWriter
from ..review.calendar_day import DayEntry, DayReader, DayView, read
from ..review.calendar_sources import CalendarBinding, WindowReader
from .auth import WebSession
from .history_site import PROPOSAL_PATH
from .http import Request, Response
from .inline_edit import OPEN, Editor, Values, has_clock, shown
from .pages import e, layout, notice

if TYPE_CHECKING:
    from .site import MailhelpSite

SUFFIX = "/kalendertag"
ERRORS = {
    "no_calendar": msg("Für dieses Ziel ist kein Kalender verbunden. Der Tag lässt sich nicht anzeigen."),
    "read_failed": msg("Der Kalender konnte nicht gelesen werden. Der Tag wird deshalb nicht angezeigt – "
                       "das heißt nicht, dass er frei ist. Bitte später erneut versuchen."),
}


def _local(moment: datetime, zone: str) -> datetime:
    return moment.astimezone(ZoneInfo(zone))


def when(entry: DayEntry, view: DayView) -> str:
    """„ganztägig“ or „09:00–10:30 Uhr“, marking a start on the day before and an end on the next day."""
    span = entry.interval
    if span.all_day:
        return tr("ganztägig")
    assert span.start is not None and span.end is not None
    start, end = _local(span.start, view.zone), _local(span.end, view.zone)
    text = f"{clock(start)}–{clock(end)}{clock_suffix()}" if end != start else f"{clock(start)}{clock_suffix()}"
    if start.date() < view.day:
        text = tr("ab Vortag") + " " + text
    if end.date() > view.day and not (end.date() == view.day + timedelta(days=1) and end.time() == time()):
        text += " " + tr("bis Folgetag")
    return text


def _row(entry: DayEntry, view: DayView, mine: bool = False) -> str:
    title = tr("Belegt") if entry.busy_only else (entry.title or tr("ohne Titel"))
    classes = ["calendar-day-entry"] + (["is-proposal"] if mine else []) + (["is-clash"] if entry.overlaps else [])
    label = f'<span class="calendar-day-mark">{e(tr("Dieser Vorschlag"))}</span> ' if mine else ""
    place = (f'<span class="meta">{e(entry.location)}</span>'
             if entry.location and not entry.busy_only else "")
    clash = (f'<span class="calendar-day-clash">⚠ {e(tr("Überschneidet sich mit dem Vorschlag"))}</span>'
             if entry.overlaps and not mine else "")
    if mine and entry.overlaps:
        clash = f'<span class="calendar-day-clash">⚠ {e(tr("Überschneidet sich mit anderen Terminen"))}</span>'
    return (f'<li class="{" ".join(classes)}"><span class="calendar-day-time">{e(when(entry, view))}</span> '
            f'<span class="calendar-day-title">{label}{e(title)}</span>{place}{clash}</li>')


def render_day(view: DayView) -> str:
    """The day as a list in time order with the proposal in its place; or why it cannot be shown."""
    parts = [f'<h2>{e(day(view.day))}</h2>']
    if view.time_change:
        parts.append(notice(tr("An diesem Tag wird die Uhr umgestellt ({before} → {after}).",
                               before=view.offsets[0], after=view.offsets[1])))
    if view.gap:
        parts.append(notice(tr("Diese Uhrzeit gibt es an diesem Tag wegen der Zeitumstellung nicht. Bitte eine "
                               "andere Uhrzeit wählen."), "warn"))
    if view.error is not None:
        parts.append(notice(ERRORS[view.error], "warn"))
        return '<section class="calendar-day" aria-live="polite">' + "".join(parts) + "</section>"
    rows = [(entry, False) for entry in view.entries] + ([(view.proposal, True)] if view.proposal else [])
    rows.sort(key=lambda row: (0 if row[0].interval.all_day else 1,
                               row[0].interval.start or datetime.min.replace(tzinfo=ZoneInfo("UTC")), not row[1]))
    if not view.entries:
        parts.append(f'<p class="meta">{e(tr("Im Kalender steht an diesem Tag noch nichts."))}</p>')
    parts.append('<ol class="calendar-day-list">' + "".join(_row(entry, view, mine) for entry, mine in rows)
                 + "</ol>")
    clashes = sum(entry.overlaps for entry in view.entries)
    if clashes:
        parts.append(notice(tr("{count} Termin(e) überschneiden sich mit dem Vorschlag.", count=clashes), "warn"))
    return '<section class="calendar-day" aria-live="polite">' + "".join(parts) + "</section>"


class CalendarDaySite:
    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        # The bound calendar of a target profile (set by the composition); None without one.
        self.reader: Callable[[int], DayReader | None] = lambda _profile: None
        site.app.route("GET", PROPOSAL_PATH + SUFFIX, site.signed_in(self.page))

    @staticmethod
    def link(proposal: Proposal) -> str:
        return f"/vorschlag/{proposal.source_mail_id}/{proposal.id}{SUFFIX}?version={proposal.version}"

    def calendar(self, profile: int) -> DayReader | None:
        return self.reader(profile)

    def page(self, request: Request, session: WebSession, mail_id: str, proposal_id: str) -> Response:
        proposal = self.site.views.store.peek_model(state_names.proposal(mail_id, proposal_id), Proposal)
        if proposal is None:
            return self.site._reply(request, 404, msg("Vorschlag nicht gefunden."))
        if proposal.kind != ProposalKind.EVENT or proposal.start is None:
            return self.site._reply(request, 404, msg("Nur Termine mit Datum haben einen Kalendertag."))
        query = {name: values[0] for name, values in parse_qs(request.query, max_num_fields=6).items()}
        zone = self.site.configured_timezone
        editor = self.site.inline_editing.editor(proposal)
        current = shown(proposal, zone)
        chosen, problems = self._chosen(query, current, editor.offered)
        profile = int(chosen.profile) if chosen.profile else proposal.target_profile
        span_day = date.fromisoformat(chosen.day)
        clock_value = time.fromisoformat(chosen.clock) if chosen.clock and has_clock(proposal) else None
        view = read(self.calendar(profile), proposal, span_day, zone, clock_value,
                    lambda error: self.site.logger.event("WARNING", "web", "calendar_day_read_failed",
                                                         error=type(error).__name__))
        return Response.html(200 if not problems else 422, layout(tr("Kalendertag"), self._body(
            session, proposal, query, chosen, problems, view, editor)))

    @staticmethod
    def _chosen(query: dict[str, str], current: Values,
                offered: dict[int, tuple[str, str]]) -> tuple[Values, list[str]]:
        """Date, time and target from the address; an invalid value keeps the proposal's own one."""
        problems: list[str] = []
        wanted_day, wanted_clock, wanted_profile = current.day, current.clock, ""
        if "tag" in query:
            try:
                wanted_day = date.fromisoformat(query["tag"]).isoformat()
            except ValueError:
                problems.append(tr("Das Datum ist ungültig."))
        if query.get("uhrzeit"):
            try:
                wanted_clock = time.fromisoformat(query["uhrzeit"]).strftime("%H:%M")
            except ValueError:
                problems.append(tr("Die Uhrzeit ist ungültig."))
        if query.get("zielprofil"):
            if query["zielprofil"].isdigit() and int(query["zielprofil"]) in offered:
                wanted_profile = query["zielprofil"]
            else:
                problems.append(tr("Dieses Ziel steht nicht zur Wahl."))
        return Values(current.title, wanted_day, wanted_clock, wanted_profile), problems

    def _form(self, proposal: Proposal, chosen: Values, offered: dict[int, tuple[str, str]],
              current_profile: str) -> str:
        """A plain GET form: changing date, time or target and pressing the button reads that day."""
        fields = [f'<input type="hidden" name="version" value="{proposal.version}">',
                  f'<div class="field"><label for="kalendertag-tag">{e(tr("Datum"))}</label>'
                  f'<input id="kalendertag-tag" name="tag" type="date" value="{e(chosen.day)}" required></div>']
        if has_clock(proposal):
            fields.append(f'<div class="field"><label for="kalendertag-uhrzeit">{e(tr("Uhrzeit"))}</label>'
                          f'<input id="kalendertag-uhrzeit" name="uhrzeit" type="time" value="{e(chosen.clock)}">'
                          '</div>')
        if offered:
            options = [("", tr("{name} (bisher)", name=current_profile))]
            options += [(str(number), name) for number, (name, _digest) in sorted(offered.items())]
            items = "".join(f'<option value="{e(value)}"{" selected" if value == chosen.profile else ""}>'
                            f'{e(label)}</option>' for value, label in options)
            fields.append(f'<div class="field"><label for="kalendertag-ziel">{e(tr("Ziel"))}</label>'
                          f'<select id="kalendertag-ziel" name="zielprofil">{items}</select></div>')
        return (f'<form method="get" action="{e(self.link(proposal).split("?")[0])}" class="calendar-day-form">'
                + "".join(fields)
                + f'<button class="button" type="submit">{e(tr("Vorschau aktualisieren"))}</button></form>')

    def _neighbours(self, proposal: Proposal, chosen: Values) -> str:
        shown_day = date.fromisoformat(chosen.day)

        def address(target: date) -> str:
            values = {"version": str(proposal.version), "tag": target.isoformat()}
            values.update({name: value for name, value in (("uhrzeit", chosen.clock),
                                                           ("zielprofil", chosen.profile)) if value})
            return self.link(proposal).split("?")[0] + "?" + urlencode(values)
        return (f'<p class="calendar-day-nav"><a href="{e(address(shown_day - timedelta(days=1)))}">'
                f'{e(tr("Vortag"))}</a> · <a href="{e(address(shown_day + timedelta(days=1)))}">'
                f'{e(tr("Folgetag"))}</a> · <a href="/kalender?ansicht=woche&amp;datum={shown_day.isoformat()}'
                f'#tag-{shown_day.isoformat()}">{e(tr("Woche im Kalender anzeigen"))}</a></p>')

    def _body(self, session: WebSession, proposal: Proposal, query: dict[str, str], chosen: Values,
              problems: list[str], view: DayView, editor: Editor) -> str:
        parts = [f'<h1>{e(tr("Kalendertag"))}</h1><p class="lead">{e(proposal.title)}</p>',
                 f'<p class="meta">{e(tr("Nur lesend: Mailhelp trägt hier nichts ein."))}</p>']
        if query.get("version") not in (None, str(proposal.version)):
            parts.append(notice(tr("Der Vorschlag wurde inzwischen geändert. Angezeigt wird Version {version}.",
                                   version=proposal.version), "warn"))
        parts += [notice(problem, "warn") for problem in problems]
        parts += [self._form(proposal, chosen, editor.offered, editor.current_profile),
                  self._neighbours(proposal, chosen), render_day(view)]
        if proposal.status in OPEN:
            parts.append(f'<h2>{e(tr("Diese Angaben übernehmen"))}</h2>'
                         + editor.render(self.site.auth.csrf_token(session.id), self.site.configured_timezone,
                                         chosen, opened=True))
        else:
            parts.append(notice(tr("Dieser Vorschlag ist bereits entschieden und lässt sich nicht mehr ändern.")))
        parts.append(self.site.documents.panel(proposal.source_mail_id, proposal.id, proposal.version))
        parts.append(f'<p><a href="/#v-{e(proposal.source_mail_id)}-{e(proposal.id)}">'
                     f'{e(tr("Zurück zur Übersicht"))}</a></p>')
        return "".join(parts)


def bound_reader(writers: Callable[[], Mapping[str, object]]) -> Callable[[int], DayReader | None]:
    """The calendar writer of a target profile, if it can read a window; the writers may be reloaded."""
    def reader(profile: int) -> DayReader | None:
        writer = writers().get(profile_slot(CALENDAR_SLOT, profile))
        if writer is None or getattr(writer, "role", None) != "calendar" \
                or not callable(getattr(writer, "fetch_events_in_window", None)):
            return None
        return cast(DayReader, writer)
    return reader


def bound_calendar(writers: Callable[[], Mapping[str, object]]) -> Callable[[int], CalendarBinding]:
    """10.6.1: the calendar of a target profile for the calendar page, or why it cannot be read."""
    def binding(profile: int) -> CalendarBinding:
        writer = writers().get(profile_slot(CALENDAR_SLOT, profile))
        if writer is None or isinstance(writer, PendingTarget):
            return CalendarBinding(profile, missing="no_target")
        if isinstance(writer, UnavailableWriter):
            return CalendarBinding(profile, missing="disconnected")
        if getattr(writer, "role", None) != "calendar" or not callable(getattr(writer, "read_window", None)):
            return CalendarBinding(profile, missing="unreadable")
        target = cast(TargetWriter, writer)
        return CalendarBinding(profile, provider_key(target), target.target, cast(WindowReader, writer))
    return binding


__all__ = ["CalendarDaySite", "bound_calendar", "bound_reader", "render_day", "when"]
