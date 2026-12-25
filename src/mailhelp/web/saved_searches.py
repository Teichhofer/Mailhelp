"""10.7.4 (Planung 10.7, AP 50): searches a person keeps under an own name.

Only the question is kept – words, area, mailbox, order and period –, never a hit, a count or a right. Opening one
reads it like any address (``search_query.parse``) with the rights of the session at that moment. The mailbox is
kept by its account, so another mailbox that later gets the same number is never searched instead.
"""
from __future__ import annotations

import re
from typing import TYPE_CHECKING

from ..domain.personal_view import MAX_SEARCHES, ProfileView, SavedSearch
from ..i18n import msg, tr
from . import personal_view
from .auth import WebSession
from .forms import field, post_form
from .http import Request, Response
from .pages import e
from .search_query import FIXED, PATH, PERIODS, SORTS, Query, days_text

if TYPE_CHECKING:
    from .global_search import GlobalSearch

ACTION = PATH + "/gespeichert"
LOST = msg("Postfach nicht mehr verfügbar")
_ID = re.compile(r"[a-f0-9]{32}")


class SavedSearches:
    def __init__(self, search: GlobalSearch) -> None:
        self.search, self.site = search, search.site
        self.site.app.route("POST", ACTION, self.site.signed_in(self.action))

    def view(self, session: WebSession) -> ProfileView:
        return self.site.personal.view(session)

    def open(self, session: WebSession, identity: str) -> tuple[SavedSearch, Query] | None:
        """A saved search of this profile as it is allowed right now; one of another profile does not exist."""
        saved = next((item for item in self.view(session).searches if item.id == identity), None)
        return (saved, self.query(saved, session)) if saved is not None else None

    def query(self, saved: SavedSearch, session: WebSession) -> Query:
        number = self.site.archive.queries.mailboxes.get(saved.account, (None,))[0]
        # An account that is gone is asked for by a number no mailbox has, so it is refused and never left out.
        mailbox = "" if not saved.account else str(number) if number is not None else "-"
        return self.search.parse({"q": saved.q, "bereich": saved.area, "postfach": mailbox, "sortierung": saved.sort,
                                  "zeitraum": saved.period, "von": saved.first, "bis": saved.last}, session)

    # --- markup -----------------------------------------------------------------------------------

    def describe(self, saved: SavedSearch, session: WebSession) -> str:
        """The question in words; a relative period with its days as of today."""
        query = self.query(saved, session)
        areas = self.search.allowed_areas(session)
        parts = [f"„{saved.q}“" if saved.q else "", areas.get(saved.area, "") if saved.area else tr("Alle Bereiche")]
        if saved.account:
            parts.append(self.site.archive.queries.mailboxes.get(saved.account, (0, tr(LOST)))[1])
        if saved.sort:
            parts.append(tr(SORTS.get(saved.sort, "")))
        if saved.period and not query.problem:
            days = days_text(query)
            parts.append(days if saved.period == FIXED else f"{tr(PERIODS[saved.period])} ({days})")
        return " · ".join(part for part in parts if part)

    def listing(self, session: WebSession) -> str:
        """Every saved search with its question, renaming and deleting."""
        view, csrf = self.view(session), self.site.auth.csrf_token(session.id)
        if not view.searches:
            return ""
        rows = "".join(
            f'<li class="saved-search"><a class="row-title" href="{PATH}?gespeichert={item.id}">{e(item.name)}</a>'
            f'<p class="meta">{e(self.describe(item, session))}</p><details><summary>{e(tr("Ändern"))}'
            f'<span class="visually-hidden"> {e(item.name)}</span></summary>'
            + post_form(ACTION, csrf, field("name", tr("Name"), item.name), tr("Umbenennen"), action="rename",
                        search=item.id, revision=view.revision)
            + post_form(ACTION, csrf, "", tr("Suche löschen"), action="delete", search=item.id,
                        revision=view.revision)
            + "</details></li>" for item in sorted(view.searches, key=lambda item: item.name.casefold()))
        return (f'<section class="card" id="gespeichert"><h2>{e(tr("Gespeicherte Suchen"))}</h2>'
                f'<ul class="saved-searches">{rows}</ul></section>')

    def save_form(self, query: Query, session: WebSession, *, name: str = "") -> str:
        view, csrf = self.view(session), self.site.auth.csrf_token(session.id)
        body = (field("name", tr("Name"), name)
                + "".join(field(key, "", value, hidden=True) for key, value in query.values().items())
                + f'<p class="meta">{e(tr("Gespeichert wird nur die Abfrage, kein Treffer."))}</p>')
        return (f'<details class="card" id="suche-speichern"{" open" if name else ""}><summary>'
                f'{e(tr("Diese Suche speichern"))}</summary>'
                + post_form(ACTION, csrf, body, tr("Suche speichern"), action="save", revision=view.revision)
                + "</details>")

    # --- changes ----------------------------------------------------------------------------------

    def action(self, request: Request, session: WebSession, form: dict[str, str]) -> Response:
        query = self.search.parse(form, session)
        problem = personal_view.change(self.site.views.store, personal_view.profile(self.site.auth, session), form,
                                       lambda view: self._apply(view, form, query))
        if problem is not None:
            kept = query if form.get("action") == "save" and not query.problem else Query()
            return self.search.render(kept, session, notices=problem, name=form.get("name", ""), status=409)
        key = form.get("key", "")
        saved = form.get("action") == "save" and self.open(session, key) is not None
        return Response.redirect(f"{PATH}?gespeichert={key}" if saved else f"{PATH}#gespeichert")

    def _apply(self, view: ProfileView, form: dict[str, str], query: Query) -> str | None:
        action, name = form.get("action", ""), " ".join(form.get("name", "").split())[:80]
        identity = form.get("search", "")
        if action == "delete":
            view.searches = [item for item in view.searches if item.id != identity]
            return None
        if action not in {"save", "rename"}:
            return tr("Unbekannte Aktion.")
        if not name:
            return tr("Bitte einen Namen angeben.")
        if any(item.name.casefold() == name.casefold() and item.id != identity for item in view.searches):
            return tr("Eine gespeicherte Suche mit diesem Namen gibt es schon.")
        if action == "rename":
            found = next((item for item in view.searches if item.id == identity), None)
            if found is None:
                return tr("Diese gespeicherte Suche gibt es nicht (mehr).")
            found.name = name
            return None
        if query.problem:
            return query.problem
        if not query.q and not query.period:
            return tr("Bitte zuerst ein Suchwort oder einen Zeitraum angeben.")
        if len(view.searches) >= MAX_SEARCHES:
            return tr("Es sind schon {count} Suchen gespeichert. Bitte zuerst eine löschen.", count=MAX_SEARCHES)
        if not _ID.fullmatch(form.get("key", "")):
            return tr("Unbekannte Aktion.")
        values = query.values()
        account = next((account for account, (number, _label) in self.site.archive.queries.mailboxes.items()
                        if number == query.mailbox), "")
        view.searches = [*view.searches, SavedSearch(
            id=form["key"], name=name, q=query.q, area=query.area, account=account, sort=query.sort,
            period=query.period, first=values["von"], last=values["bis"])]
        return None


__all__ = ["ACTION", "SavedSearches"]
