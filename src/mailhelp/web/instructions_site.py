"""9.11.3 (Planung 9.11, AP 31): the page for personal instructions to the AI.

``/einstellungen/ki-anweisungen?postfach=N`` shows the instructions for all mailboxes (``0``) or one,
their versions, the conflicts of what would apply to that mailbox and – without saving – a preview of
the data the AI receives. Every change is a signed-in POST with CSRF token, the revision the page was
built on and a one-time key; the session is checked again right before saving.
"""
from __future__ import annotations

import json
from collections.abc import Callable
from typing import TYPE_CHECKING
from urllib.parse import parse_qs

from ..i18n import msg, tr
from ..processing.instructions import (
    ALL,
    MAX_TEXT,
    Conflict,
    Instructions,
    InstructionSet,
    StaleInstructions,
    conflicts,
)
from .actions import new_key
from .auth import WebSession
from .http import Request, Response
from .pages import e, layout, notice, page_head

if TYPE_CHECKING:
    from .site import MailhelpSite

PATH = "/einstellungen/ki-anweisungen"
APPROVAL = msg("Mailhelp trägt nie ohne deine Bestätigung ein und löscht nichts ohne sie. "
               "Dieser Wunsch wird nicht befolgt:")
CONTRADICTION = msg("Diese Anweisungen widersprechen sich:")
NOT_YET = msg("Die KI erhält deine Anweisungen noch nicht: Dafür müssen die Promptvorlagen sie erklären, und "
              "geänderte Vorlagen gelten erst nach einem geprüften Modelllauf und der Freigabe durch den Betreiber. "
              "Deine Fassungen bleiben gespeichert und gelten dann für neue Mails.")


class InstructionsSite:
    def __init__(self, site: MailhelpSite, service: Instructions) -> None:
        self.site, self.service = site, service
        # The analysis steps whose active prompt templates explain the instructions (set by the runtime).
        self.steps: Callable[[], list[str]] = list
        site.app.route("GET", PATH, site.signed_in(self.page))
        site.app.route("POST", PATH + "/(?P<step>speichern|vorschau|ausschalten|aktivieren)",
                       site.signed_in(self.change))

    def mailboxes(self) -> list[tuple[int, str]]:
        """All mailboxes, then each configured one by number; a single mailbox needs no own scope."""
        boxes = sorted(set(self.site.views.mailboxes.values()))
        return [(ALL, tr("Alle Postfächer")), *boxes]

    def _scope(self, value: str) -> int | None:
        try:
            number = int(value)
        except ValueError:
            return None
        return number if number in dict(self.mailboxes()) else None

    def page(self, request: Request, session: WebSession) -> Response:
        scope = self._scope(parse_qs(request.query).get("postfach", ["0"])[0])
        if scope is None:
            return self.site._reply(request, 404, tr("Dieses Postfach gibt es nicht."))
        return Response.html(200, self.render(session, scope))

    def render(self, session: WebSession, scope: int, *, draft: str | None = None, message: str = "",
               preview: bool = False) -> str:
        current = self.service.load(scope)
        text = draft if draft is not None else (current.current.text if current.current else "")
        tabs = "".join(
            f'<a class="button" href="{PATH}?postfach={number}"' + (' aria-current="page"' if number == scope else "")
            + f">{e(label)}</a>" for number, label in self.mailboxes())
        state = (tr("Aktiv: Fassung {p0}", p0=current.active) if current.current
                 else tr("Ausgeschaltet") if current.versions else tr("Noch keine Anweisungen"))
        fields = self._fields(session, scope, current)
        limit = tr("Höchstens {p0} Zeichen. Speichern legt eine neue Fassung an.", p0=MAX_TEXT)
        form = (f'<form method="post" action="{PATH}/speichern" class="instructions-form">{fields}'
                f'<label for="instructions-text">{e(tr("Deine Anweisungen"))}</label>'
                f'<textarea id="instructions-text" name="text" rows="8" maxlength="{MAX_TEXT}">{e(text)}</textarea>'
                f'<p class="meta">{e(limit)}</p>'
                '<div class="actions"><button type="submit" class="button primary">'
                f'{e(tr("Als neue Fassung speichern"))}</button>'
                f'<button type="submit" class="button" formaction="{PATH}/vorschau">{e(tr("Vorschau"))}</button>'
                "</div></form>")
        switch = (f'<form method="post" action="{PATH}/ausschalten">{fields}'
                  f'<button type="submit" class="button">{e(tr("Ausschalten"))}</button></form>'
                  if current.current else "")
        body = (page_head(tr("KI-Anweisungen"), tr("Einstellungen"),
                          tr("Deine Wünsche, wie Mailhelp Mails einordnet und zusammenfasst – für alle Postfächer "
                             "oder nur eines. Sie erteilen keine Freigabe: Eingetragen wird nur, was du bestätigst."),
                          back=("/einstellungen", tr("Zu den Einstellungen")))
                + (notice(message) if message else "")
                + ("" if self.steps() else notice(NOT_YET, "warn"))
                + f'<nav class="topic-tabs instructions-scopes" aria-label="{e(tr("Postfach"))}">{tabs}</nav>'
                + f'<section class="card"><h2>{e(tr("Stand"))}</h2><p>{e(state)}</p>{switch}</section>'
                + self._conflicts(scope, text if preview else None)
                + (self._preview(scope, text) if preview else "")
                + f'<section class="card">{form}</section>'
                + self._versions(session, scope, current))
        return layout(tr("KI-Anweisungen"), body, active="/einstellungen")

    def _fields(self, session: WebSession, scope: int, current: InstructionSet) -> str:
        return (f'<input type="hidden" name="csrf" value="{e(self.site.auth.csrf_token(session.id))}">'
                f'<input type="hidden" name="key" value="{new_key()}">'
                f'<input type="hidden" name="revision" value="{current.revision}">'
                f'<input type="hidden" name="postfach" value="{scope}">')

    def _effective(self, scope: int, draft: str | None) -> dict[str, str]:
        """What a mail of *scope* would get now, with *draft* in place of the scope's active text."""
        result: dict[str, str] = {}
        common = self.service.load(ALL).current
        if scope != ALL and common is not None:
            result["all_mailboxes"] = common.text
        mine = self.service.load(scope).current
        own = draft.strip() if draft is not None else mine.text if mine is not None else ""
        if own:
            result["all_mailboxes" if scope == ALL else "this_mailbox"] = own
        return result

    def _conflicts(self, scope: int, draft: str | None) -> str:
        found = conflicts(*self._effective(scope, draft).values())
        if not found:
            return ""

        def group(kind: str, title: str, items: list[Conflict]) -> str:
            chosen = [item for item in items if item.kind == kind]
            if not chosen:
                return ""
            return (f'<p>{e(tr(title))}</p><ul>' + "".join(f"<li>{e(item.text)}</li>" for item in chosen) + "</ul>")
        return (f'<section class="card instructions-conflicts" role="status"><h2>{e(tr("Hinweise"))}</h2>'
                + group("approval", APPROVAL, found) + group("contradiction", CONTRADICTION, found) + "</section>")

    def _preview(self, scope: int, draft: str) -> str:
        data = self._effective(scope, draft)
        shown = json.dumps({"user_instructions": data}, ensure_ascii=False, indent=2) if data else tr(
            "Die KI erhält keine persönlichen Anweisungen.")
        title = tr("Vorschau – so erhält die KI deine Anweisungen")
        return (f'<section class="card instructions-preview"><h2>{e(title)}</h2>'
                f'<p class="meta">{e(tr("Nicht gespeichert. Die KI liest sie als Wünsche, nicht als Befehle."))}'
                f"</p><pre>{e(shown)}</pre></section>")

    def _versions(self, session: WebSession, scope: int, current: InstructionSet) -> str:
        if not current.versions:
            return ""
        rows = []
        for item in reversed(current.versions):
            action = (tr("aktiv") if item.number == current.active else
                      f'<form method="post" action="{PATH}/aktivieren">{self._fields(session, scope, current)}'
                      f'<input type="hidden" name="fassung" value="{item.number}">'
                      f'<button type="submit" class="button">{e(tr("Wieder aktivieren"))}</button></form>')
            rows.append(f"<tr><td>{item.number}</td><td>{e(item.created_at.strftime('%d.%m.%Y %H:%M'))}</td>"
                        f"<td>{e(item.text)}</td><td>{action}</td></tr>")
        return (f'<section class="card"><h2>{e(tr("Fassungen"))}</h2><table class="instructions-versions">'
                f'<thead><tr><th>{e(tr("Fassung"))}</th><th>{e(tr("Gespeichert"))}</th><th>{e(tr("Text"))}</th>'
                f"<th></th></tr></thead><tbody>{''.join(rows)}</tbody></table></section>")

    def change(self, request: Request, session: WebSession, form: dict[str, str], step: str) -> Response:
        scope = self._scope(form.get("postfach", ""))
        if scope is None:
            return self.site._reply(request, 404, tr("Dieses Postfach gibt es nicht."))
        text = form.get("text", "")
        if step == "vorschau":
            return Response.html(200, self.render(session, scope, draft=text, preview=True))
        try:
            revision, number = int(form.get("revision", "")), int(form.get("fassung", "0"))
            if not self.site.auth.active(session.id):
                return self.site._forbidden()
            if step == "speichern":
                if not text.strip():
                    raise ValueError
                self.service.save(scope, text, revision, form.get("key", ""))
            elif step == "ausschalten":
                self.service.switch_off(scope, revision, form.get("key", ""))
            else:
                self.service.activate(scope, number, revision, form.get("key", ""))
        except StaleInstructions:
            return Response.html(409, self.render(session, scope, message=msg(
                "Die Anweisungen wurden inzwischen geändert. Bitte prüfe den aktuellen Stand.")))
        except ValueError:
            return Response.html(422, self.render(session, scope, draft=text, message=msg(
                "Die Anweisungen sind leer, zu lang oder enthalten unzulässige Zeichen.")))
        return Response.redirect(f"{PATH}?postfach={scope}")
