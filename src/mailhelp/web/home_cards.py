"""10.7.2 (Planung 10.7, AP 46): the start page out of the person's own cards.

A profile chooses which cards stand above the open decisions and in which order: day, seven days, cases, calendar
and problems. The list of open decisions, the page-wide notices and the navigation are not cards; they stay
whatever a profile hides. A hidden card is not built at all, so it reads no state and asks no provider.

Every card but the calendar comes from the stored state. The calendar card is an empty frame with a link; the page
script fills it from ``/startseite/kalender``, so a slow calendar never delays the start page. The answer of the
calendars is kept for some minutes, because the page also asks after each change of the open decisions.
"""
from __future__ import annotations

import hashlib
from collections.abc import Sequence
from datetime import date, datetime, timedelta
from threading import Lock
from typing import TYPE_CHECKING
from urllib.parse import parse_qs
from zoneinfo import ZoneInfo

from ..domain.personal_view import ProfileView
from ..i18n import msg, tr
from ..i18n.formatting import clock, clock_suffix
from ..review.calendar_merge import merge
from ..review.calendar_period import CalendarSourceResult, count, days_from, layout_days
from ..review.view_models import Overview
from . import arrange
from .auth import WebSession
from .calendar_site import Choice, day_heading, day_list, empty_text, gaps, link, source_notices
from .day_overview import render_day
from .http import Request, Response
from .pages import e
from .week_overview import render_card, summary

if TYPE_CHECKING:
    from .site import MailhelpSite

PATH = "/startseite/kalender"
CARDS = {"tag": msg("Heute"), "woche": msg("Die nächsten sieben Tage"), "vorgaenge": msg("Vorgänge"),
         "kalender": msg("Kalender heute und morgen"), "probleme": msg("Probleme")}
STANDARD = ("tag",)
CASE_LIMIT = PROBLEM_LIMIT = 5
# How long the start page shows the same answer of the calendars; the calendar page itself always reads anew.
KEEP, KEEP_INCOMPLETE = timedelta(minutes=5), timedelta(minutes=1)


def chosen(view: ProfileView) -> list[str]:
    """The cards of a profile in its order; without a choice of its own those of the standard view."""
    return list(STANDARD) if view.cards is None else arrange.names(",".join(view.cards), CARDS)


def displayed(view: ProfileView) -> list[str]:
    """10.7.5: what the start page shows: the reduced view has the standard cards, the own choice stays stored."""
    return list(STANDARD) if view.simple else chosen(view)


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:8]


def _card(name: str, line: str, body: str, more: str, attributes: str = "") -> str:
    """The same folded card as the day: one line that says it all, details on opening."""
    return (f'<details class="card day-overview" id="karte-{name}"{attributes}><summary><h2>{e(tr(CARDS[name]))}</h2> '
            f'<span class="meta">{e(line)}</span></summary>{body}<p class="meta">{more}</p></details>')


class HomeCards:
    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        self._lock = Lock()
        self._read: tuple[object, datetime, tuple[CalendarSourceResult, ...]] | None = None
        site.app.route("GET", PATH, site.signed_in(self.calendar_card))

    def build(self, names: Sequence[str], overview: Overview, session: WebSession, *,
              preview: bool = False) -> tuple[str, str]:
        """The markup of the cards and what changes whenever one of them shows something else."""
        parts, digests = [], []
        for name in names:
            if name == "tag":
                day = self.site.review.day.build(overview)
                parts.append(render_day(day))
                digests.append(day.digest)
            else:
                card = (self._week() if name == "woche" else self._cases() if name == "vorgaenge" else
                        self._calendar(preview) if name == "kalender" else self._problems(overview, session))
                parts.append(card)
                digests.append(_digest(card))
        return "".join(parts), ".".join(digests)

    def _week(self) -> str:
        week = self.site.week.build()
        return _card("woche", summary(week), render_card(week),
                     f'<a href="/woche">{e(tr("Sieben Tage im Einzelnen"))}</a>')

    def _cases(self) -> str:
        rows = self.site.cases.rows()
        line = tr("1 laufender Vorgang") if len(rows) == 1 else tr("{count} laufende Vorgänge", count=len(rows))
        body = f'<ul class="case-list">{"".join(rows[:CASE_LIMIT])}</ul>' if rows else ""
        return _card("vorgaenge", line if rows else tr("Noch keine Vorgänge."), body,
                     f'<a href="/vorgaenge">{e(tr("Alle Vorgänge"))}</a>')

    def _problems(self, overview: Overview, session: WebSession) -> str:
        """The same notices as at the top of the page, and entries whose writing is not proven yet."""
        rows = [f'<li><a href="{e(item.action_href)}">{e(item.title or item.text)}</a></li>' if item.action_href
                else f"<li>{e(item.title or item.text)}</li>" for item in self.site.banners(session, "/")]
        rows += [f'<li><a href="/mail/{e(item["id"])}">{e(tr("Eintragung prüfen"))} · {e(item["subject"])}</a></li>'
                 for item in self.site.problems.unclear()]
        line = tr("1 Problem") if len(rows) == 1 else tr("{count} Probleme", count=len(rows))
        body = f'<ul class="day-list">{"".join(rows[:PROBLEM_LIMIT])}</ul>' if rows else ""
        return _card("probleme", line if rows else tr("Keine aktuellen Probleme."), body,
                     f'<a href="/probleme">{e(tr("Problemübersicht"))}</a>')

    # --- calendar ---------------------------------------------------------------------------------

    def _calendar(self, preview: bool) -> str:
        """Only the frame; without the page script its link opens the calendar itself."""
        failed = tr("Der Kalender konnte nicht gelesen werden.")
        attributes = "" if preview else f' data-fragment="{PATH}" data-failed="{e(failed)}"'
        line = tr("In der Vorschau wird kein Kalender gelesen.") if preview else tr("Direkt aus deinen Kalendern")
        return _card("kalender", line, "", self._calendar_link(), attributes)

    def _calendar_link(self) -> str:
        return f'<a href="{e(link(self._today()))}">{e(tr("Kalender öffnen"))}</a>'

    def _now(self) -> datetime:
        return self.site.clock().astimezone(ZoneInfo(self.site.configured_timezone))

    def _today(self) -> date:
        return self._now().date()

    def _results(self, choice: Choice) -> tuple[datetime, tuple[CalendarSourceResult, ...]]:
        """What the calendars said, at most some minutes ago; another binding or day is always asked anew."""
        calendar = self.site.calendar
        # One request asks for all: whoever comes meanwhile waits for the same answer.
        with self._lock:
            key = (tuple(calendar.resolve(profile) for profile in choice.profiles), choice.shown.days)
            now = self._now()
            if self._read is not None and self._read[0] == key:
                keep = KEEP_INCOMPLETE if gaps(self._read[2]) else KEEP
                if timedelta() <= now - self._read[1] < keep:
                    return self._read[1], self._read[2]
            results = calendar.sources.read(choice.profiles, choice.shown)
            self._read = (key, now, results)
            return now, results

    def calendar_card(self, request: Request, session: WebSession) -> Response:
        calendar, today = self.site.calendar, self._today()
        offered = calendar.offered()
        choice = Choice(days_from(today, 2, self.site.configured_timezone), tuple(sorted(offered)), offered)
        read_at, results = self._results(choice)
        if not self.site.auth.active(session.id):
            return Response.redirect("/anmelden")
        days = layout_days(merge(results, calendar.proposals(results, choice.shown), choice.shown), choice.shown)
        total = count(days)
        line = ((tr("1 Eintrag") if total == 1 else tr("{count} Einträge", count=total)) if total
                else empty_text(results, choice))
        body = source_notices(results, choice) + "".join(
            f'<div class="day-group"><h3>{day_heading(on, today)}</h3>{day_list(segments, choice, lambda *_: "")}</div>'
            for on, segments in days.items() if segments)
        stand = tr("Stand: {time}", time=clock(read_at) + clock_suffix())
        return Response.html(200, _card("kalender", line, body, f"{e(stand)} · {self._calendar_link()}"))


def draft(request: Request, view: ProfileView) -> tuple[list[str], bool]:
    """The cards the address of the arranging page names, and whether it names any choice at all."""
    values = parse_qs(request.query, max_num_fields=5, keep_blank_values=True)
    if "karten" not in values:
        return chosen(view), False
    return arrange.names(values["karten"][0], CARDS), True


__all__ = ["CARDS", "PATH", "STANDARD", "HomeCards", "chosen", "draft"]
