"""10.6.5 (Planung 10.6, AP 45b): preparing for one event – what changed, what is open, mails and documents.

``/kalender/termin/<reference>?ansicht=…&datum=…&profil=…&tag=…`` first reads the entry again from the calendar it was
shown from. Only then the stored mails that prove something about it are looked up. If the calendar cannot answer, no
earlier time and no documents are shown; an entry that is gone, has become private or whose calendar was exchanged
gets the same neutral answer as an unknown, foreign or expired link.

The page only reads. Documents open through the existing checks of the mail page. The ways back are built from
checked values: view, date and calendars like on the calendar page, and a day inside the shown period.
"""
from __future__ import annotations

import re
from datetime import date, datetime
from typing import TYPE_CHECKING
from urllib.parse import parse_qsl, urlencode
from zoneinfo import ZoneInfo

from ..i18n import msg, tr
from ..i18n.formatting import day, day_time
from ..review.calendar_day import Interval
from ..review.calendar_period import CalendarItem
from ..review.calendar_sources import EntryCheck
from ..review.cards import sender_name
from ..review.event_context import Change, Document, EventContext, EventContexts, EventIdentity, MailSource
from .auth import WebSession
from .calendar_site import MAX_FIELDS, PATH, REASONS, BadRequest, Choice, parse
from .event_references import EventReference, EventReferences
from .http import Request, Response
from .pages import e, error_page, layout, notice, page_head

if TYPE_CHECKING:
    from .site import MailhelpSite

DETAIL = PATH + "/termin"
GONE = msg("Dieser Termin lässt sich nicht mehr öffnen. Bitte öffne ihn neu über den Kalender.")
REASON_TEXT = {
    "created": msg("Aus dieser Mail wurde der Termin eingetragen."),
    "change": msg("Diese Mail betrifft eine Änderung des Termins."),
    "cancellation": msg("Diese Mail betrifft die Absage des Termins."),
    "invitation": msg("Einladung zu genau diesem Termin."),
    "series": msg("Einladung zur ganzen Terminserie."),
    "similar": msg("Ähnlicher Termin, Zuordnung nicht bestätigt."),
    "other_sender": msg("Einladung mit gleicher Kennung von einem anderen Absender."),
    "case": msg("Aus demselben Vorgang."),
    "thread": msg("Aus demselben Mailverlauf."),
}
CHANGE_TEXT = {
    "confirmed": msg("Bestätigt geändert"),
    "open": msg("Vorschlag, noch nicht bestätigt"),
    "checking": msg("Wird noch geprüft"),
    "newer_invitation": msg("Neuere Einladung, nicht übernommen"),
    "older_invitation": msg("Ältere Fassung der Einladung"),
    "moved": msg("Im Kalender verlegt"),
    "deviation": msg("Abweichung: Zuletzt bestätigt war ein anderer Zeitpunkt"),
}


def moment(span: Interval, zone: ZoneInfo) -> str:
    """A span in words: days for an all-day entry, else start and end with their days where they differ."""
    if span.all_day:
        assert span.first is not None and span.last is not None
        return day(span.first) if span.first == span.last else f"{day(span.first)} – {day(span.last)}"
    assert span.start is not None and span.end is not None
    start, end = span.start.astimezone(zone), span.end.astimezone(zone)
    return day_time(start) if start == end else f"{day_time(start)} – {day_time(end)}"


def _date(value: date | datetime, zone: ZoneInfo) -> str:
    return day_time(value.astimezone(zone)) if isinstance(value, datetime) else day(value)


class Way:
    """The checked way into and out of one event: the calendar choice, the day and the reference."""

    def __init__(self, token: str, choice: Choice, on: date) -> None:
        self.token, self.choice, self.on = token, choice, on

    @property
    def query(self) -> str:
        return urlencode([*parse_qsl(self.choice.address().partition("?")[2]), ("tag", self.on.isoformat())])

    @property
    def calendar(self) -> str:
        return f"{self.choice.address()}#tag-{self.on.isoformat()}"

    @property
    def event(self) -> str:
        return f"{DETAIL}/{self.token}?{self.query}"

    def with_source(self, mail_id: str) -> str:
        return f"{self.event}&{urlencode([('quelle', mail_id)])}"

    def mail(self, mail_id: str) -> str:
        return f"/mail/{mail_id}?{urlencode([('termin', self.token)])}&{self.query}"


def section(ident: str, title: str, body: str) -> str:
    return (f'<section class="card event-part" aria-labelledby="{ident}"><h2 id="{ident}">{e(title)}</h2>'
            f"{body}</section>")


def empty(text: str) -> str:
    return f'<p class="meta">{e(text)}</p>'


def event_facts(item: CalendarItem, name: str, checked: datetime, zone: ZoneInfo) -> str:
    span = item.span
    rows = [(tr("Tag"), moment(span, zone))]
    if not span.all_day:
        assert span.start is not None and span.end is not None
        rows = [(tr("Beginn"), day_time(span.start.astimezone(zone))), 
                (tr("Ende"), day_time(span.end.astimezone(zone)))]
    rows += [(tr("Zeitzone"), zone.key), (tr("Ort"), item.location or tr("nicht angegeben")), (tr("Kalender"), name),
             (tr("Geprüft"), day_time(checked.astimezone(zone)))]
    return ('<dl class="facts">'
            + "".join(f"<dt>{e(label)}</dt><dd>{e(value)}</dd>" for label, value in rows) + "</dl>")


def changes(items: tuple[Change, ...], way: Way, zone: ZoneInfo) -> str:
    if not items:
        return empty(tr("Mailhelp kennt keine frühere Fassung dieses Termins."))
    rows = []
    for item in items:
        times = " → ".join(moment(span, zone) for span in (item.before, item.after) if span is not None)
        when = f'<span class="meta">{e(_date(item.at, zone))}</span>' if item.at is not None else ""
        links = (f'<a href="{e(way.mail(item.mail_id))}">{e(tr("Beleg öffnen"))}</a> '
                 f'<a href="{e(item.href)}">{e(tr("Vorschlag öffnen"))}</a>' if item.mail_id else "")
        tone = "ok" if item.state in {"confirmed", "moved"} else "warn"
        rows.append(f'<li><span class="badge {tone}">{e(tr(CHANGE_TEXT[item.state]))}</span> '
                    f'<span>{e(times)}</span> {when} {links}</li>')
    return f'<ul class="event-list">{"".join(rows)}</ul>'


def open_points(context: EventContext, zone: ZoneInfo) -> str:
    rows = "".join(
        f'<li><a href="{e(point.href)}">{e(point.title or tr("ohne Titel"))}</a>'
        + (f' <span class="meta">{e(tr("Frist: {when}", when=_date(point.due, zone)))}</span>' if point.due else "")
        + "</li>" for point in context.open_points)
    named = "".join(f'<p class="meta">{e(tr("Gehört zum Vorgang"))} <a href="/vorgaenge/{e(ident)}">{e(title)}</a>.</p>'
                    for ident, title in context.cases)
    return (f'<ul class="event-list">{rows}</ul>' if rows else empty(tr("Nichts mehr offen."))) + named


def message(source: MailSource, address: str, zone: ZoneInfo, action: str = "") -> str:
    return (f'<li><a href="{e(address)}">{e(source.subject or tr("Mail ohne Betreff"))}</a>'
            f'<span class="meta">{e(sender_name(source.sender))} · {e(_date(source.received, zone))}</span>'
            f'<span class="meta">{e(tr(REASON_TEXT[source.reason]))}</span>{action}</li>')


def messages(context: EventContext, way: Way, zone: ZoneInfo) -> str:
    def listed(sources: tuple[MailSource, ...]) -> str:
        return ('<ol class="event-list">'
                + "".join(message(source, way.mail(source.mail_id), zone) for source in sources) + "</ol>")
    parts = [listed(context.sources) if context.sources
             else empty(tr("Keine zugeordneten Nachrichten oder Unterlagen."))]
    if context.candidates:
        rows = "".join(message(source, way.with_source(source.mail_id), zone,
                               f'<a class="button small" href="{e(way.with_source(source.mail_id))}">'
                               f'{e(tr("Für diese Ansicht verwenden"))}<span class="visually-hidden"> '
                               f"{e(source.subject)}</span></a>") for source in context.candidates)
        parts.append(f'<h3>{e(tr("Mögliche weitere Nachrichten"))}</h3>'
                     + empty(tr("Die Auswahl gilt nur für diese Ansicht. An den gespeicherten Zuordnungen ändert sie "
                                "nichts.")) + f'<ol class="event-list">{rows}</ol>')
    if context.related:
        parts.append(f'<h3>{e(tr("Weitere Mails aus Vorgang und Verlauf"))}</h3>{listed(context.related)}')
    return "".join(parts)


def _document(source: MailSource, item: Document) -> str:
    address = f"/mail/{e(source.mail_id)}"
    name = f'<span class="visually-hidden"> {e(item.filename)}</span>'
    preview = (f'<a class="button small" href="{address}/anhang/{item.index}" data-lightbox>'
               f'{e(tr("Vorschau"))}{name}</a>' if item.preview else "")
    original = (f'<a class="button small" href="{address}/original/{item.index}" download>'
                f'{e(tr("Original herunterladen"))}{name}</a>' if item.original else "")
    return (f'<li><strong>{e(item.filename)}</strong><span class="meta">'
            f'{e(tr("Aus: {subject}", subject=source.subject or tr("Mail ohne Betreff")))}</span>'
            f"{preview}{original}</li>")


def documents(context: EventContext, allowed: set[str]) -> str:
    rows = "".join(_document(source, item) for source in context.sources
                   if source.mail_id in allowed for item in source.documents)
    return f'<ul class="event-list">{rows}</ul>' if rows else empty(tr("Keine Unterlagen gespeichert."))


class EventContextSite:
    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        self.references = EventReferences()
        self.contexts = EventContexts(site.views.store, lambda mail_id: site.mail_threads.thread_of(mail_id))
        site.app.route("GET", DETAIL + r"/(?P<token>[a-f0-9]{32})", site.signed_in(self.page))

    # --- links -------------------------------------------------------------------------------------------------

    def link(self, item: CalendarItem, on: date, choice: Choice, session: WebSession) -> str:
        """The address of an entry of the calendar page; empty for one that must stay anonymous."""
        if not item.key or item.busy_only:
            return ""
        bindings = tuple(self.site.calendar.resolve(profile) for profile in item.profiles)
        token = self.references.issue(EventReference(session.id, bindings, item, on), self.site.clock())
        return Way(token, choice, on).event

    def _way(self, token: str, query: str) -> Way:
        """The checked way of an address; the day must lie in the shown period."""
        calendar = self.site.calendar
        choice = parse(query, calendar._today(), self.site.configured_timezone, calendar.offered())
        days = [value for name, value in parse_qsl(query, max_num_fields=MAX_FIELDS) if name == "tag"]
        on = next((on for on in choice.shown.days if [on.isoformat()] == days), None)
        return Way(token, choice, on or choice.shown.anchor)

    def _reference(self, token: str, session: WebSession) -> EventReference | None:
        """The reference if its calendar is still the one it was made for."""
        found = self.references.find(token, session.id, self.site.clock())
        calendar = self.site.calendar
        if found is None or any(binding.profile not in calendar.offered()
                                or calendar.resolve(binding.profile) != binding for binding in found.bindings):
            return None
        return found

    def back(self, request: Request, session: WebSession) -> str:
        """The way back on the mail page, only for a link this session really came from."""
        tokens = [value for name, value in parse_qsl(request.query, max_num_fields=MAX_FIELDS) if name == "termin"]
        if (len(tokens) != 1 or not re.fullmatch(r"[a-f0-9]{32}", tokens[0])
                or self._reference(tokens[0], session) is None):
            return ""
        try:
            way = self._way(tokens[0], request.query)
        except BadRequest:
            return ""
        return (f'<p class="calendar-nav"><a class="button small" href="{e(way.event)}">'
                f'{e(tr("Zurück zum Termin"))}</a>'
                f'<a class="button small" href="{e(way.calendar)}">{e(tr("Zurück zum Kalender"))}</a></p>')

    # --- the page ----------------------------------------------------------------------------------------------

    def _gone(self) -> Response:
        """The same words for every link that leads nowhere, so nothing is said about the entry."""
        body = (page_head(tr("Termin"), tr("Kalender"), "") + notice(tr(GONE))
                + f'<p><a class="button" href="{PATH}">{e(tr("Kalender öffnen"))}</a></p>')
        return Response.html(404, layout(tr("Termin"), body, active=PATH))

    def page(self, request: Request, session: WebSession, token: str) -> Response:
        try:
            way = self._way(token, request.query)
        except BadRequest as exc:
            return Response.html(422, error_page(tr("Kalender"), str(exc)))
        reference = self._reference(token, session)
        if reference is None:
            return self._gone()
        check = self.site.calendar.sources.entry(reference.bindings[0], reference.item, reference.on,
                                                 way.choice.shown.zone)
        # The calendar may have taken a while: a session or target that ended meanwhile sees nothing of it.
        if not self.site.auth.active(session.id):
            return Response.redirect("/anmelden")
        if self._reference(token, session) is None or check.status == "gone":
            return self._gone()
        if check.item is None:
            return Response.html(200, layout(tr("Termin"), self._unreachable(check, way), active=PATH))
        chosen = next((value for name, value in parse_qsl(request.query) if name == "quelle"), "")
        return Response.html(200, layout(check.item.title or tr("ohne Titel"),
                                         self._render(check.item, check, reference, way, chosen), active=PATH))

    def _navigation(self, way: Way) -> str:
        return (f'<p class="calendar-nav"><a class="button small" href="{e(way.calendar)}">'
                f'{e(tr("Zurück zum Kalender"))}</a></p>')

    def _unreachable(self, check: EntryCheck, way: Way) -> str:
        return (page_head(tr("Termin"), tr("Kalender"), "") + self._navigation(way)
                + notice(tr(REASONS[check.reason]) + " " + tr("Der Termin wird erst nach einer neuen Prüfung gezeigt."))
                + f'<p><a class="button" href="{e(way.event)}">{e(tr("Erneut prüfen"))}</a></p>')

    def _render(self, item: CalendarItem, check: EntryCheck, reference: EventReference, way: Way,
                chosen: str) -> str:
        zone, binding, first = ZoneInfo(way.choice.shown.zone), reference.bindings[0], reference.item
        identity = EventIdentity(binding.provider, check.account, binding.target, first.key, first.profiles, item.span,
                                 first.uid, first.series, first.original)
        context = self.contexts.of(identity, zone, self.site.clock(), chosen)
        allowed = set(self.site.documents.permitted())
        if any(source.mail_id not in allowed for source in (*context.sources, *context.candidates, *context.related)):
            context = EventContext()
        name = ", ".join(way.choice.offered[number] for number in first.profiles)
        return "".join((
            page_head(item.title or tr("ohne Titel"), tr("Kalender"), moment(item.span, zone)), self._navigation(way),
            section("termin-daten", tr("Termin"), event_facts(item, name, check.checked_at, zone)),
            section("termin-aenderungen", tr("Was hat sich geändert?"), changes(context.changes, way, zone)),
            section("termin-offen", tr("Noch offen"), open_points(context, zone)),
            section("termin-nachrichten", tr("Nachrichten"), messages(context, way, zone)),
            *(self.site.documents.panel(*target) for target in context.targets),
            section("termin-unterlagen", tr("Unterlagen"), documents(context, allowed))
            if context.sources else "",
            f'<p class="meta">{e(tr("Nur lesend: Mailhelp trägt hier nichts ein."))}</p>'))


__all__ = ["DETAIL", "EventContextSite", "Way"]
