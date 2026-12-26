"""9.10.8: one search over mails, tasks, events and settings; local only, no AI service.

It combines the existing local indexes: the archive index of the mail list, the stored proposals and the
settings catalog (``settings_search``). Hits are grouped by area and filtered before they are shown: a customer
session sees only areas and settings it may open, a mailbox filter applies to mails and to the tasks and events
taken from them, and a proposal whose mail was deleted is not shown – neither its text nor its count.

10.7.3 (Planung 10.7, AP 51): hits are ordered by ``review.ranking`` – exact, title, text, similar spelling –, and
mails that say the same in other words follow as a kind of their own, from the mailboxes allowed under
"Erlaubte Quellen" only. Every hit has one place in a fixed order (rank, newest first, id). The address of the
next page names the last hit shown instead of a number, so a mail that arrives in between shifts nothing. Nothing
is kept between two requests: what a role, mailbox or deletion takes away is gone with the next one. A mailbox or
area that is not available finds nothing; the search never falls back to a wider one.
"""
from __future__ import annotations

import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from datetime import date, datetime, time
from typing import TYPE_CHECKING, Any
from urllib.parse import parse_qs, quote
from zoneinfo import ZoneInfo

from .. import state_names
from ..domain.proposal import Proposal, ProposalKind
from ..formatting import format_datetime_local
from ..i18n import heading, msg, tr
from ..i18n.formatting import day
from ..persistence import archive_sources
from ..persistence.storage import CorruptState
from ..review import meaning
from ..review.cards import sender_name
from ..review.ranking import Document, Rank, Search
from ..review.search import SEPARATOR, excerpt, fold, terms
from ..review.views import STATUS_LABELS
from . import settings_search
from .archive_pages import hit_excerpt
from .auth import WebSession
from .forms import select
from .http import Request, Response
from .pages import e, layout, notice, page_head
from .permissions import customer_may_link
from .rows import row
from .saved_searches import SavedSearches
from .search_query import FIXED, MAX_QUERY, PATH, PERIODS, SORTS, Query, days_text, parse
from .week_overview import event_days

if TYPE_CHECKING:
    from .site import MailhelpSite

LIMIT = 5
PAGE = 25
# Every area with a page that shows whether a customer may open its hits.
AREAS = {"mails": (msg("Mails"), "/mails"), "task": (msg("Aufgaben"), "/vorschlag/x/y"),
         "event": (msg("Termine"), "/vorschlag/x/y"), "settings": (msg("Einstellungen"), "")}
# Later than every date, for hits without one.
_UNDATED = 10 ** 11
_CURSOR = re.compile(r"(\d)\.(\d{1,4})\.(-?\d{1,12})\.(\S{1,300})")
# The order of the settings search (``settings_search``): exact, start of a word, title, any text.
_SETTING_RANKS = (Rank.EXACT, Rank.TITLE, Rank.TITLE, Rank.TEXT)
_KINDS = {Rank.SIMILAR: msg("Ähnliche Schreibweise"), Rank.MEANING: msg("Sinngleich")}


def _kind(rank: int) -> str:
    """Only what is no plain match is marked."""
    label = _KINDS.get(Rank(rank))
    return f'<span class="badge info">{e(tr(label))}</span>' if label else ""


def _newest(received: datetime | None) -> int:
    """Newest first in an ascending order; a mail without a date comes last."""
    return -int(received.timestamp()) if received is not None else 0


@dataclass(frozen=True)
class Found:
    """One hit: its place in the fixed order and how to show it."""

    place: tuple[int, int, int, str]
    show: Callable[[], str]
    # The own date, for the order by date: receipt, due date or start.
    moment: int | None = None

    @property
    def cursor(self) -> str:
        return ".".join(map(str, self.place))


def _by_date(hit: Found, sort: str) -> Found:
    """The place in the order by date; what has no date comes last."""
    moment = _UNDATED if hit.moment is None else -hit.moment if sort == "neueste" else hit.moment
    return replace(hit, place=(0, 0, moment, hit.place[3]))


def _seconds(value: date | datetime | None, zone: ZoneInfo) -> int | None:
    """A date counts from its local midnight."""
    if value is None:
        return None
    return int((value if isinstance(value, datetime) else datetime.combine(value, time(), zone)).timestamp())


def _place(cursor: str) -> tuple[int, int, int, str] | None:
    match = _CURSOR.fullmatch(cursor)
    return (int(match[1]), int(match[2]), int(match[3]), match[4]) if match else None


def customer_setting(href: str) -> bool:
    """Whether a customer can open the setting behind *href*.

    The operator's settings areas (``/einstellungen?bereich=…``) show a customer only the customer's own
    settings page, so a hit there would lead nowhere.
    """
    return customer_may_link(href) and not href.startswith("/einstellungen?")


def _when(value: date | datetime | None, zone: str) -> str:
    if isinstance(value, datetime):
        return format_datetime_local(value, zone)
    return day(value) if value is not None else ""


class GlobalSearch:
    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        # State name -> (change signature, proposal); a proposal file is read again only after it changed.
        self._proposals: dict[str, tuple[object, Proposal | None]] = {}
        site.app.route("GET", PATH, site.signed_in(self.page))
        self.saved = SavedSearches(self)

    def proposals(self) -> list[Proposal]:
        """Every current proposal (no version snapshots); a damaged file is left out."""
        store = self.site.views.store
        listing = store.scan(state_names.PROPOSAL_PREFIX)
        entries: dict[str, tuple[object, Proposal | None]] = {}
        with store.locked():
            for name, signature in listing.items():
                if state_names.is_proposal_snapshot(name):
                    continue
                cached = self._proposals.get(name)
                if cached is None or cached[0] != signature:
                    try:
                        cached = (signature, store.peek_model(name, Proposal))
                    except CorruptState:
                        cached = (signature, None)
                entries[name] = cached
        self._proposals = entries
        return [proposal for _signature, proposal in entries.values() if proposal is not None]

    def _mails(self, search: Search, query: Query) -> list[Found]:
        queries, zone = self.site.archive.queries, self.site.configured_timezone
        mails = {item["id"]: item for item in queries.items()
                 if self._in_mailbox(item["account"], query.mailbox) and self._received_in(item, query)}
        found = []
        for item in mails.values():
            document = Document(item["meta_folded"].split(SEPARATOR)[1], item["meta_folded"], item["content_folded"])
            rank = search.rank(document)
            if rank is not None:
                found.append(self._mail(item, rank, zone, lambda item=item, document=document: hit_excerpt(  # type: ignore[misc]
                    excerpt(item["fields"], search.shown(document)))))
        found += [self._mail(mails[hit.mail_id], (Rank.MEANING, 100 - round(100 * hit.score)), zone,
                             lambda hit=hit: f'<p class="search-hit">{e(hit.statement)}</p>')  # type: ignore[misc]
                  for hit in self._meaning(query.q, mails, {item.place[3] for item in found})]
        return found

    def _mail(self, item: dict[str, Any], rank: tuple[Rank, int], zone: str, detail: Callable[[], str]) -> Found:
        received = datetime.fromisoformat(item["received"]) if item["received"] else None
        when = format_datetime_local(received, zone) if received else ""
        return Found((*rank, _newest(received), item["id"]), lambda: row(
            f"/mail/{item['id']}", item["subject"], " · ".join(filter(None, (sender_name(item["sender"]), when))),
            _kind(rank[0]), detail()), int(received.timestamp()) if received is not None else None)

    def _received_in(self, item: dict[str, Any], query: Query) -> bool:
        on = datetime.fromisoformat(item["received"]).astimezone(self.zone).date() if item["received"] else None
        return query.holds(on, on)

    def _meaning(self, q: str, mails: dict[str, dict[str, Any]], skip: set[str]) -> list[meaning.Hit]:
        """10.5.3: mails that say the same in other words; the word search stands on its own."""
        if not q or '"' in q:
            return []
        questions = self.site.archive_questions
        try:
            sources = archive_sources.load(self.site.views.store)
            allowed = {key: item for key, item in questions.allowed(sources).items() if key in mails}
            return questions.meaning.search(q, allowed, skip)
        except Exception as exc:
            self.site.logger.event("WARNING", "web", "search_meaning_failed", error=type(exc).__name__)
            return []

    def _in_mailbox(self, account: str, mailbox: int | None) -> bool:
        return mailbox is None or self.site.archive.queries.mailboxes.get(account, (None,))[0] == mailbox

    def _entries(self, search: Search, query: Query, kind: ProposalKind) -> list[Found]:
        """Tasks or events by title, description and place, from mails still stored."""
        mails = {item["id"]: item for item in self.site.archive.queries.items()}
        zone, found = self.site.configured_timezone, []
        for proposal in self.proposals():
            mail = mails.get(proposal.source_mail_id)
            # Without its mail nothing of a proposal is shown, not even a count.
            if proposal.kind != kind or mail is None or not self._in_mailbox(mail["account"], query.mailbox):
                continue
            own = proposal.start if kind == ProposalKind.EVENT else proposal.due
            days = event_days(own, proposal.end, self.zone) if own is not None else ()
            if not query.holds(days[0] if days else None, days[-1] if days else None):
                continue
            title = fold(proposal.title)
            rank = search.rank(Document(title, SEPARATOR.join(
                (title, fold(proposal.description), fold(proposal.location or "")))))
            if rank is None:
                continue
            received = datetime.fromisoformat(mail["received"]) if mail["received"] else None
            when = _when(own, zone)
            badges = _kind(rank[0]) + f'<span class="badge">{e(tr(STATUS_LABELS[proposal.status]))}</span>'
            href = f"/vorschlag/{proposal.source_mail_id}/{proposal.id}"
            found.append(Found((*rank, _newest(received), href), lambda href=href, title=proposal.title, when=when,  # type: ignore[misc]
                               badges=badges: row(href, title, when, badges), _seconds(own, self.zone)))
        return found

    def _settings(self, search: Search, query: Query, operator: bool) -> list[Found]:
        """Settings the session may open; a customer never learns of the others, not even their number."""
        ranked = [(entry, _SETTING_RANKS[rank], 0) for entry, rank in settings_search.ranked(query.q)]
        known = {entry.id for entry, _rank, _sub in ranked}
        for entry in settings_search.catalog():
            rank = search.rank(Document(entry.title_text, entry.title_text)) if entry.id not in known else None
            if rank is not None and rank[0] == Rank.SIMILAR:
                ranked.append((entry, *rank))
        return [Found((rank, sub, index, entry.id), lambda entry=entry, rank=rank: row(  # type: ignore[misc]
            entry.href, entry.label, entry.area, _kind(rank), f'<p class="row-detail">{e(entry.summary)}</p>'))
            for index, (entry, rank, sub) in enumerate(ranked) if operator or customer_setting(entry.href)]

    def allowed_areas(self, session: WebSession) -> dict[str, str]:
        """The areas this session may open, with their titles."""
        operator = self.site.auth.is_operator(session)
        return {key: heading(title) for key, (title, href) in AREAS.items()
                if operator or not href or customer_may_link(href)}

    def find(self, query: Query, session: WebSession) -> dict[str, list[Found]]:
        """The hits of every wanted area this session may open, each once and in its fixed order."""
        search, operator = Search(query.q), self.site.auth.is_operator(session)
        found = {}
        for key in self.allowed_areas(session):
            # Settings have no date and are in no period.
            if query.area in {"", key} and not (query.period and key == "settings"):
                hits = (self._mails(search, query) if key == "mails" else
                        self._settings(search, query, operator) if key == "settings" else
                        self._entries(search, query, ProposalKind(key)))
                if query.sort and key != "settings":
                    hits = [_by_date(hit, query.sort) for hit in hits]
                found[key] = sorted(hits, key=lambda hit: hit.place)
        return found

    @property
    def zone(self) -> ZoneInfo:
        return ZoneInfo(self.site.configured_timezone)

    def mailboxes(self) -> dict[int, str]:
        return dict(sorted(self.site.archive.queries.mailboxes.values()))

    def parse(self, values: Mapping[str, str], session: WebSession) -> Query:
        """A search with the rights of this session on this day."""
        return parse(values, self.allowed_areas(session), self.mailboxes(),
                     self.site.clock().astimezone(self.zone).date())

    def page(self, request: Request, session: WebSession) -> Response:
        values = {name: found[0] for name, found in parse_qs(request.query, max_num_fields=12).items()}
        if "gespeichert" not in values:
            return self.render(self.parse(values, session), session)
        opened = self.saved.open(session, values["gespeichert"])
        if opened is None:
            missing = tr("Diese gespeicherte Suche gibt es nicht (mehr).")
            return self.render(Query(), session, notices=missing, status=404)
        return self.render(opened[1], session, title=opened[0].name)

    def render(self, query: Query, session: WebSession, *, notices: str = "", title: str = "", name: str = "",
               status: int = 200) -> Response:
        """The page of a search; *title* names the saved search it came from, *name* the one that was not saved."""
        body = page_head(title or tr("Suche"), tr("Gespeicherte Suche") if title else msg("Arbeitsbereich"),
                         tr("Mails, Aufgaben, Termine und Einstellungen an einer Stelle durchsuchen."),
                         back=(PATH, tr("Suche")) if title else None)
        body += notice(notices, "warn") if notices else ""
        body += self._form(query, session)
        body += f'<a class="button" href="/dokumente?q={e(quote(query.q))}">{e(tr("Dokumentenarchiv"))}</a>'
        # 9.11.5: a question about the own mails goes to the archive questions, not to the help.
        body += (f'<p class="meta"><a href="/archivfragen">{e(tr("Eine Frage zu deinen Mails stellen"))}</a>'
                 "</p>")
        if query.problem:
            body += notice(query.problem, "warn")
        elif not terms(query.q) and not query.period:
            body += f'<p class="meta">{e(tr("Gib ein Suchwort ein. Die Suche läuft lokal, ohne KI."))}</p>'
            body += self.saved.listing(session)
        else:
            found = self.find(query, session)
            count = tr("{count} Treffer", count=sum(map(len, found.values())))
            covered = f" · {days_text(query)}" if query.period else ""
            body += f'<p class="meta" role="status">{e(count)}{e(covered)}</p>'
            body += "".join(self._area(key, hits, query) for key, hits in found.items())
            body += self.saved.save_form(query, session, name=name) if not title else ""
        return Response.html(status, layout(title or tr("Suche"), body, active=PATH))

    def _form(self, query: Query, session: WebSession) -> str:
        mailboxes, values = self.mailboxes(), query.values()
        areas = select("bereich", tr("Bereich"), query.area,
                       [("", tr("Alle Bereiche")), *self.allowed_areas(session).items()])
        choice = (select("postfach", tr("Postfach"), query.mailbox or "",
                         [("", tr("Alle Postfächer")), *mailboxes.items()]) if len(mailboxes) > 1 else "")
        period = select("zeitraum", tr("Zeitraum"), query.period, [
            ("", tr("Jederzeit")), *((key, tr(label)) for key, label in PERIODS.items()), (FIXED, tr("Festes Datum"))])
        sort = select("sortierung", tr("Sortierung"), query.sort, [(key, tr(label)) for key, label in SORTS.items()])
        dates = "".join(f'<label>{e(label)}<input type="date" name="{name}" value="{e(values[name])}"></label>'
                        for name, label in (("von", tr("Von (bei festem Datum)")),
                                            ("bis", tr("Bis (bei festem Datum)"))))
        used = " open" if query.period or query.sort else ""
        return (f'<form method="get" action="{PATH}" class="filters global-search" role="search">'
                f'<label>{e(tr("Suchwort"))}<input id="globale-suche" type="search" name="q" value="{e(query.q)}"'
                f' maxlength="{MAX_QUERY}"></label>'
                f'{areas}{choice}<button class="button primary">{e(tr("Suchen"))}</button>'
                f'<details id="suche-mehr"{used}><summary>{e(tr("Zeitraum und Sortierung"))}</summary>'
                f'<div class="search-more">{period}{dates}{sort}</div></details></form>')

    @staticmethod
    def _area(key: str, hits: list[Found], query: Query) -> str:
        title = heading(AREAS[key][0])
        head = (f'<section aria-labelledby="suche-{key}"><h2 id="suche-{key}">{e(title)} '
                f'<span class="count">{len(hits)}</span></h2>')
        if not hits:
            return f'{head}<p class="meta">{e(tr("Keine Treffer."))}</p></section>'
        if not query.area:
            shown, links = hits[:LIMIT], ""
            if len(hits) > LIMIT:
                text = tr("Alle {count} Treffer in {area}", count=len(hits), area=title)
                links = f'<a href="{e(query.address(area=key))}">{e(text)}</a>'
        else:
            after = _place(query.after)
            first = sum(1 for hit in hits if after is not None and hit.place <= after)
            shown, links = hits[first:first + PAGE], _pager(hits, first, query)
        return (f'{head}<ul class="row-list">{"".join(hit.show() for hit in shown)}</ul>'
                + (f"<p>{links}</p>" if links else "") + "</section>")


def _pager(hits: list[Found], first: int, query: Query) -> str:
    """Back and forward by the hit before the page, so no hit is shown twice or left out."""
    def link(after: str, label: str) -> str:
        return f'<a class="button small" href="{e(query.address(after=after))}">{e(label)}</a>'

    last = min(first + PAGE, len(hits))
    links = []
    if first:
        links.append(link(hits[first - PAGE - 1].cursor if first > PAGE else "", tr("Zurück")))
    if len(hits) > PAGE:
        shown = tr("Treffer {first} bis {last} von {count}", first=min(first + 1, last), last=last, count=len(hits))
        links.append(f'<span class="meta">{e(shown)}</span>')
    if last < len(hits):
        links.append(link(hits[last - 1].cursor, tr("Weiter")))
    return " ".join(links)


__all__ = ["AREAS", "LIMIT", "PAGE", "PATH", "Found", "GlobalSearch", "Query"]
