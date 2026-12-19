"""9.10.8: one search over mails, tasks, events and settings; local only, no AI service.

It combines the existing local searches: the archive index of the mail list (``ArchiveQueries.search``),
the stored proposals and the settings catalog (``settings_search``). Hits are grouped by area and filtered
before they are shown: a customer session sees only areas and settings it may open, a mailbox filter
applies to mails and to the tasks and events taken from them, and a proposal whose mail was deleted is
not shown – neither its text nor its count.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import TYPE_CHECKING
from urllib.parse import parse_qs, urlencode

from .. import state_names
from ..domain.proposal import Proposal, ProposalKind
from ..formatting import format_datetime_local
from ..i18n import heading, msg, tr
from ..i18n.formatting import day
from ..persistence.storage import CorruptState
from ..review.cards import sender_name
from ..review.queries import ArchiveQuery
from ..review.search import fold, terms
from ..review.views import STATUS_LABELS
from . import settings_search
from .archive_pages import hit_excerpt
from .auth import WebSession
from .forms import select
from .http import Request, Response
from .pages import e, layout, page_head
from .permissions import customer_may_link
from .rows import row

if TYPE_CHECKING:
    from .site import MailhelpSite

PATH = "/suche"
LIMIT = 5
MAX_QUERY = 200


@dataclass(frozen=True)
class Area:
    """One group of hits: its heading, how many there are, the rows shown and where all of them are listed."""

    key: str
    title: str
    total: int
    rows: tuple[str, ...]
    more: str = ""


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

    def _mails(self, q: str, postfach: int | None) -> Area:
        items, total = self.site.archive.queries.search(ArchiveQuery(q=q, size=LIMIT, postfach=postfach))
        zone = self.site.configured_timezone
        rows = tuple(row(f"/mail/{item['id']}", item["subject"], " · ".join(filter(None, (
            sender_name(item["sender"]),
            format_datetime_local(datetime.fromisoformat(item["received"]), zone) if item["received"] else ""))),
            "", hit_excerpt(item["hit"])) for item in items)
        query = urlencode([("q", q), *((("postfach", str(postfach)),) if postfach is not None else ())])
        more = (f'<a href="/mails?{e(query)}">{e(tr("Alle {count} Treffer in Mails", count=total))}</a>'
                if total > len(rows) else "")
        return Area("mails", heading("Mails"), total, rows, more)

    def _entries(self, q: str, postfach: int | None) -> tuple[Area, Area]:
        """Tasks and events whose title, description or place contain every word, from mails still stored."""
        queries = self.site.archive.queries
        mails = {item["id"]: item for item in queries.items()}
        wanted = terms(q)
        found: dict[ProposalKind, list[Proposal]] = {ProposalKind.TASK: [], ProposalKind.EVENT: []}
        for proposal in self.proposals():
            mail = mails.get(proposal.source_mail_id)
            if mail is None:
                continue  # the mail was deleted: nothing of it is shown, not even a count
            if postfach is not None and queries.mailboxes.get(mail["account"], (None,))[0] != postfach:
                continue
            text = fold(" ".join((proposal.title, proposal.description, proposal.location or "")))
            if all(term in text for term in wanted):
                found[proposal.kind].append(proposal)
        zone = self.site.configured_timezone
        areas = []
        for kind, title in ((ProposalKind.TASK, msg("Aufgaben")), (ProposalKind.EVENT, msg("Termine"))):
            hits = sorted(found[kind], key=lambda item: (fold(item.title), item.source_mail_id, item.id))
            rows = tuple(row(f"/vorschlag/{item.source_mail_id}/{item.id}", item.title,
                             _when(item.start if kind == ProposalKind.EVENT else item.due, zone),
                             f'<span class="badge">{e(tr(STATUS_LABELS[item.status]))}</span>')
                         for item in hits[:LIMIT])
            more = (f'<span class="meta">{e(tr("… und {count} weitere", count=len(hits) - LIMIT))}</span>'
                    if len(hits) > LIMIT else "")
            areas.append(Area(kind.value, tr(title), len(hits), rows, more))
        return areas[0], areas[1]

    def _settings(self, q: str, operator: bool) -> Area:
        """Settings the session may open; a customer never learns of the others, not even their number."""
        entries = [entry for entry in settings_search.search(q) if operator or customer_setting(entry.href)]
        rows = tuple(row(entry.href, entry.label, entry.area, "", f'<p class="row-detail">{e(entry.summary)}</p>')
                     for entry in entries[:LIMIT])
        more = (f'<a href="/einstellungen?{e(urlencode({"suche": q}))}">'
                f'{e(tr("Alle {count} Treffer in Einstellungen", count=len(entries)))}</a>'
                if operator and len(entries) > LIMIT else "")
        return Area("settings", tr("Einstellungen"), len(entries), rows, more)

    def areas(self, q: str, postfach: int | None, session: WebSession) -> list[Area]:
        """The hits of every area this session may open."""
        operator = self.site.auth.is_operator(session)
        tasks, events = self._entries(q, postfach)
        found = [self._mails(q, postfach), tasks, events, self._settings(q, operator)]
        allowed = {"mails": "/mails", "task": "/vorschlag/x/y", "event": "/vorschlag/x/y", "settings": ""}
        return [area for area in found if operator or not allowed[area.key] or customer_may_link(allowed[area.key])]

    def page(self, request: Request, session: WebSession) -> Response:
        values = parse_qs(request.query, max_num_fields=5)
        q = values.get("q", [""])[0].strip()[:MAX_QUERY]
        raw = values.get("postfach", [""])[0]
        mailboxes = self.site.archive.queries.mailboxes
        postfach = int(raw) if raw.isdigit() and int(raw) in {number for number, _label in mailboxes.values()} else None
        body = page_head(tr("Suche"), msg("Arbeitsbereich"),
                         tr("Mails, Aufgaben, Termine und Einstellungen an einer Stelle durchsuchen."))
        body += self._form(q, postfach, mailboxes)
        # 9.11.5: a question about the own mails goes to the archive questions, not to the help.
        body += (f'<p class="meta"><a href="/archivfragen">{e(tr("Eine Frage zu deinen Mails stellen"))}</a>'
                 "</p>")
        if not terms(q):
            body += f'<p class="meta">{e(tr("Gib ein Suchwort ein. Die Suche läuft lokal, ohne KI."))}</p>'
        else:
            areas = self.areas(q, postfach, session)
            body += f'<p class="meta" role="status">{e(tr("{count} Treffer", count=sum(a.total for a in areas)))}</p>'
            body += "".join(self._area(area) for area in areas)
        return Response.html(200, layout(tr("Suche"), body, active=PATH))

    @staticmethod
    def _form(q: str, postfach: int | None, mailboxes: dict[str, tuple[int, str]]) -> str:
        choice = (select("postfach", tr("Postfach"), postfach or "",
                         [("", tr("Alle Postfächer")), *sorted(mailboxes.values())]) if len(mailboxes) > 1 else "")
        return (f'<form method="get" action="{PATH}" class="filters global-search" role="search">'
                f'<label>{e(tr("Suchwort"))}<input id="globale-suche" type="search" name="q" value="{e(q)}"'
                f' maxlength="{MAX_QUERY}"></label>'
                f'{choice}<button class="button primary">{e(tr("Suchen"))}</button></form>')

    @staticmethod
    def _area(area: Area) -> str:
        heading = f'<h2 id="suche-{area.key}">{e(area.title)} <span class="count">{area.total}</span></h2>'
        if not area.rows:
            return (f'<section aria-labelledby="suche-{area.key}">{heading}'
                    f'<p class="meta">{e(tr("Keine Treffer."))}</p></section>')
        more = f"<p>{area.more}</p>" if area.more else ""
        return (f'<section aria-labelledby="suche-{area.key}">{heading}'
                f'<ul class="row-list">{"".join(area.rows)}</ul>{more}</section>')


__all__ = ["LIMIT", "PATH", "Area", "GlobalSearch"]
