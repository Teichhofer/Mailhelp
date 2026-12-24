"""10.5.2 (Planung 10.5, AP 30): personal context – persons, institutions and projects with their aliases.

``/kontext`` lists every entry with kind, name, aliases, relation, scope and origin, and whether it may act in
the analysis. Users add, change, release, withhold and delete entries and single aliases. A released entry adds
a source to proposals and archive questions that use one of its aliases; it never changes a field.

Every change is a POST with session and CSRF token, the revision of the context the form was shown with and an
idempotency key. A change raises the revision, so every hint and archive answer derived before is derived anew.
"""
from __future__ import annotations

import secrets
from typing import TYPE_CHECKING

from ..domain.context import MAX_ALIAS, MAX_ALIASES, MAX_ENTRIES, ContextEntry, ContextKind, ContextState
from ..i18n import msg, tr
from ..i18n.formatting import day
from ..persistence.storage import JsonStore
from ..review import context, projects
from .auth import WebSession
from .forms import field, post_form, select
from .http import Request, Response
from .pages import e, layout, notice, page_head

if TYPE_CHECKING:
    from .site import MailhelpSite

PATH = "/kontext"
ACTION = PATH + "/aktion"
HANDLED = 50
TITLE = msg("Kontextwissen")
LEAD = msg("Personen, Einrichtungen und Projekte mit den Namen und Abkürzungen, unter denen sie in deinen Mails "
           "vorkommen.")
BOUNDS = msg("Nur freigegebenes Wissen fließt in die Analyse ein. Es ergänzt einen Vorschlag um eine Quelle und "
             "ändert keine Angabe; nennt die Mail etwas ausdrücklich, gilt die Mail. Jede Änderung wirkt sofort "
             "auf Vorschläge und Archivfragen.")
EMPTY = msg("Noch kein Kontextwissen.")
STALE = msg("Das Kontextwissen wurde inzwischen geändert, etwa auf einem anderen Gerät. Bitte die Angaben prüfen "
            "und erneut speichern.")
KINDS: dict[str, str] = {"person": msg("Person"), "institution": msg("Institution"), "project": msg("Projekt")}


def aliases(raw: str) -> tuple[list[str], str | None]:
    """The aliases of a form field, separated by commas; a problem instead when they are not usable."""
    found: list[str] = []
    for part in raw.split(","):
        alias = " ".join(part.split())
        if alias and alias.casefold() not in {item.casefold() for item in found}:
            found.append(alias)
    if any(len(alias) > MAX_ALIAS for alias in found):
        return [], tr("Ein Alias darf höchstens {count} Zeichen lang sein.", count=MAX_ALIAS)
    if len(found) > MAX_ALIASES:
        return [], tr("Höchstens {count} Aliase je Eintrag.", count=MAX_ALIASES)
    return found, None


class ContextSite:
    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        site.app.route("GET", PATH, site.signed_in(self.page))
        site.app.route("POST", ACTION, site.signed_in(self.action))

    @property
    def store(self) -> JsonStore:
        return self.site.views.store

    def _scopes(self) -> list[tuple[str, str]]:
        found = projects.load(self.store).projects.values()
        return [("", tr("Überall")), *sorted(((item.id, tr("Nur Projekt „{name}“", name=item.name))
                                              for item in found), key=lambda pair: pair[1].casefold())]

    def _scope(self, entry: ContextEntry, names: dict[str, str]) -> str:
        if not entry.project_id:
            return tr("Gilt überall")
        name = names.get(entry.project_id)
        return (tr("Gilt nur im Projekt „{name}“", name=name) if name is not None
                else tr("Projekt aufgelöst – wirkt nicht mehr"))

    def _inputs(self, entry: ContextEntry | None) -> str:
        kind = entry.kind if entry else "institution"
        return (select("art", tr("Art"), kind, [(key, tr(label)) for key, label in KINDS.items()])
                + field("name", tr("Name"), entry.name if entry else "")
                + field("aliase", tr("Aliase und Abkürzungen (durch Komma getrennt)"),
                        ", ".join(entry.aliases) if entry else "")
                + field("beziehung", tr("Beziehung"), entry.relation if entry else "")
                + select("bereich", tr("Geltungsbereich"), entry.project_id if entry else "", self._scopes()))

    def _entry(self, entry: ContextEntry, names: dict[str, str], csrf: str, revision: int) -> str:
        state = tr("Für die Analyse freigegeben") if entry.released else tr("Nicht freigegeben – wirkt nicht")
        facts = [tr(KINDS[entry.kind]), self._scope(entry, names),
                 tr("Von dir angelegt am {date}", date=day(entry.created_at.date())), state]
        alias_items = "".join(
            f'<li>{e(alias)}'
            + post_form(ACTION, csrf, "", tr("Alias entfernen"), action="drop-alias", entry=entry.id,
                        alias=alias, revision=revision) + "</li>"
            for alias in entry.aliases)
        toggle = (post_form(ACTION, csrf, "", tr("Nicht mehr verwenden"), action="withhold", entry=entry.id,
                            revision=revision) if entry.released else
                  post_form(ACTION, csrf, "", tr("Für die Analyse freigeben"), primary=True, action="release",
                            entry=entry.id, revision=revision))
        relation = f'<p>{e(tr("Beziehung"))}: {e(entry.relation)}</p>' if entry.relation else ""
        return (f'<li class="card context-entry" id="kontext-{entry.id}"><h3>{e(entry.name)}</h3>'
                f'<p class="meta">{e(" · ".join(facts))}</p>{relation}'
                + (f'<ul class="context-aliases">{alias_items}</ul>' if alias_items else
                   f'<p class="meta">{e(tr("Ohne Alias wirkt der Eintrag nicht."))}</p>')
                + toggle
                + f'<details><summary>{e(tr("Ändern"))}</summary>'
                + post_form(ACTION, csrf, self._inputs(entry), tr("Speichern"), action="change", entry=entry.id,
                            revision=revision) + "</details>"
                + post_form(ACTION, csrf, "", tr("Eintrag löschen"), action="delete", entry=entry.id,
                            revision=revision)
                + "</li>")

    def page(self, request: Request, session: WebSession, problem: str = "", status: int = 200) -> Response:
        state = context.load(self.store)
        names = {item.id: item.name for item in projects.load(self.store).projects.values()}
        csrf = self.site.auth.csrf_token(session.id)
        parts = [page_head(tr(TITLE), tr("Lernen"), tr(LEAD), back=("/lernen", tr("Lernen")))]
        if problem:
            parts.append(notice(problem, "warn"))
        parts.append(f'<p class="meta">{e(tr(BOUNDS))}</p>')
        entries = sorted(state.entries.values(), key=lambda item: (item.name.casefold(), item.id))
        rows = "".join(self._entry(item, names, csrf, state.revision) for item in entries)
        parts.append(f'<ul class="context-list">{rows}</ul>' if rows else f'<p class="meta">{e(tr(EMPTY))}</p>')
        parts.append(f'<section class="card"><h2>{e(tr("Neuer Eintrag"))}</h2>'
                     + post_form(ACTION, csrf, self._inputs(None), tr("Hinzufügen"), action="add",
                                 revision=state.revision) + "</section>")
        return Response.html(status, layout(tr(TITLE), "".join(parts), active="/lernen"))

    def action(self, request: Request, session: WebSession, form: dict[str, str]) -> Response:
        store = self.store
        with store.locked():
            state = context.load(store)
            if form.get("key", "") in state.handled:
                return Response.redirect(PATH)
            raw = form.get("revision", "")
            problem = (tr(STALE) if not raw.isdigit() or int(raw) != state.revision else self._apply(state, form))
            if problem is None:
                if form.get("key"):
                    state.handled = [*state.handled, form["key"]][-HANDLED:]
                context.save(store, state)
        if problem is not None:
            return self.page(request, session, problem, 409)
        # Proposals shown with the old context are derived anew.
        self.site.refresh_overview()
        return Response.redirect(PATH)

    def _read(self, form: dict[str, str]) -> tuple[dict[str, object], str | None]:
        kind = form.get("art", "")
        name = " ".join(form.get("name", "").split())[:200]
        found, problem = aliases(form.get("aliase", ""))
        scope = form.get("bereich", "")
        if kind not in KINDS:
            return {}, tr("Unbekannte Art.")
        if not name:
            return {}, tr("Bitte einen Namen angeben.")
        if problem is not None:
            return {}, problem
        if scope and scope not in projects.load(self.store).projects:
            return {}, tr("Dieses Projekt gibt es nicht (mehr).")
        kind_value: ContextKind = kind  # type: ignore[assignment]
        return {"kind": kind_value, "name": name, "aliases": found,
                "relation": " ".join(form.get("beziehung", "").split())[:200], "project_id": scope}, None

    def _apply(self, state: ContextState, form: dict[str, str]) -> str | None:
        action, now = form.get("action", ""), self.site.clock()
        if action == "add":
            if len(state.entries) >= MAX_ENTRIES:
                return tr("Zu viel Kontextwissen; bitte nicht mehr benötigte Einträge löschen.")
            values, problem = self._read(form)
            if problem is not None:
                return problem
            entry_id = secrets.token_hex(16)
            state.entries[entry_id] = ContextEntry.model_validate(
                {"id": entry_id, **values, "created_at": now, "updated_at": now})
            return None
        entry = state.entries.get(form.get("entry", ""))
        if entry is None:
            return tr("Diesen Eintrag gibt es nicht (mehr).")
        if action == "change":
            values, problem = self._read(form)
            if problem is not None:
                return problem
            state.entries[entry.id] = ContextEntry.model_validate(
                {**entry.model_dump(), **values, "updated_at": now})
        elif action == "drop-alias":
            alias = form.get("alias", "")
            if alias not in entry.aliases:
                return tr("Diesen Alias gibt es nicht (mehr).")
            entry.aliases = [item for item in entry.aliases if item != alias]
            entry.updated_at = now
        elif action in {"release", "withhold"}:
            entry.released = action == "release"
            entry.updated_at = now
        elif action == "delete":
            del state.entries[entry.id]
        else:
            return tr("Unbekannte Aktion.")
        return None


__all__ = ["ACTION", "PATH", "ContextSite", "aliases"]
