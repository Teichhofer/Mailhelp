"""10.7.0 (Planung 10.7, AP 47 and 48): ``/ansicht`` – the personal view of the signed-in profile.

Every change is a POST with session and CSRF token, the revision the form was shown with and an idempotency
key. It changes only how pages look, never what a session may open.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, get_args
from urllib.parse import parse_qs

from ..domain.personal_view import ProfileView, Theme
from ..i18n import msg, tr
from . import arrange, personal_view
from .auth import WebSession
from .forms import post_form
from .http import Request, Response
from .pages import (
    NAVIGATION,
    STANDARD_ORDER,
    TAB_LABELS,
    arranged,
    e,
    entry_name,
    layout,
    notice,
    page_head,
    phone_bar,
)

if TYPE_CHECKING:
    from .site import MailhelpSite

PATH = "/ansicht"
ACTION = PATH + "/aktion"
NAVIGATION_PATH = PATH + "/navigation"
TITLE = msg("Ansicht")
LEAD = msg("Wie Mailhelp für dich aussieht. Die Auswahl gilt für deine Anmeldung auf allen Geräten.")
NAVIGATION_LEAD = msg("Die Menüpunkte in deiner Reihenfolge. Auf dem Telefon stehen die ersten vier in der Leiste "
                      "unten, die übrigen unter „Mehr“.")
THEMES = {"auto": (msg("Automatisch"), msg("folgt der Einstellung deines Geräts, auch wenn sie sich ändert")),
          "light": (msg("Hell"), msg("immer heller Hintergrund")),
          "dark": (msg("Dunkel"), msg("immer dunkler Hintergrund"))}


def _theme(value: str) -> Theme | None:
    return next((item for item in get_args(Theme) if item == value), None)


class ViewSite:
    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        site.app.route("GET", PATH, site.signed_in(self.page))
        site.app.route("GET", NAVIGATION_PATH, site.signed_in(self.navigation))
        site.app.route("POST", ACTION, site.signed_in(self.action))

    def view(self, session: WebSession) -> ProfileView:
        return personal_view.read(self.site.views.store, personal_view.profile(self.site.auth, session))

    def page(self, request: Request, session: WebSession, problem: str = "", status: int = 200) -> Response:
        view, csrf = self.view(session), self.site.auth.csrf_token(session.id)
        parts = [page_head(tr(TITLE), tr("Einstellungen"), tr(LEAD), back=("/einstellungen", tr("Einstellungen")))]
        if problem:
            parts.append(notice(problem, "warn"))
        elif parse_qs(request.query, max_num_fields=5).get("gespeichert") == ["1"]:
            parts.append(notice(tr("Gespeichert."), "ok"))
        parts.append(self._themes(view, csrf))
        parts.append(f'<section class="card"><h2>{e(tr("Navigation"))}</h2><p>{e(tr(NAVIGATION_LEAD))}</p>'
                     f'<p><a class="button" href="{NAVIGATION_PATH}">{e(tr("Navigation anordnen"))}</a></p></section>')
        return Response.html(status, layout(tr(TITLE), "".join(parts), active="/einstellungen"))

    @staticmethod
    def _themes(view: ProfileView, csrf: str) -> str:
        choices = "".join(
            f'<label class="check"><input type="radio" name="darstellung" value="{key}"'
            f'{" checked" if key == view.theme else ""}><span>{e(tr(label))} – {e(tr(text))}</span></label>'
            for key, (label, text) in THEMES.items())
        return (f'<section class="card" id="darstellung"><h2>{e(tr("Darstellung"))}</h2>'
                + post_form(ACTION, csrf, f'<fieldset class="choices"><legend>{e(tr("Hell oder dunkel"))}</legend>'
                                          f"{choices}</fieldset>",
                            tr("Darstellung speichern"), primary=True, action="theme", revision=view.revision)
                + "</section>")

    def navigation(self, request: Request, session: WebSession) -> Response:
        """The menu as the address names it: a draft until it is saved."""
        view, csrf = self.view(session), self.site.auth.csrf_token(session.id)
        values = parse_qs(request.query, max_num_fields=5)
        labels = {entry_name(href): str(tr(label)) for href, label in NAVIGATION}
        draft = "reihenfolge" in values
        chosen = arrange.names(values["reihenfolge"][0], labels) if draft else view.navigation
        entries = arranged(chosen)
        order = [entry_name(href) for href in entries]
        saved = [entry_name(href) for href in arranged(view.navigation)]
        bar = ", ".join(str(tr(TAB_LABELS.get(href, dict(NAVIGATION)[href]))) for href in phone_bar(entries))
        parts = [page_head(tr("Navigation anordnen"), tr(TITLE), tr(NAVIGATION_LEAD), back=(PATH, tr(TITLE)))]
        if order != saved:
            parts.append(notice(tr("Entwurf – noch nicht gespeichert."), "info"))
        elif values.get("gespeichert") == ["1"]:
            parts.append(notice(tr("Gespeichert."), "ok"))
        parts.append('<section class="card">' + arrange.rows(NAVIGATION_PATH, "reihenfolge", order, labels,
                                                              values.get("fokus", [""])[0])
                     + f'<p class="meta">{e(tr("In der Leiste auf dem Telefon: {names}", names=bar))}. '
                       f'{e(tr("„Offen“ behält dort immer einen Platz."))}</p>'
                     + post_form(ACTION, csrf, "", tr("Reihenfolge speichern"), primary=True, action="navigation",
                                 reihenfolge=",".join(order), revision=view.revision)
                     + (post_form(ACTION, csrf, "", tr("Standardreihenfolge wiederherstellen"), action="navigation",
                                  reihenfolge="", revision=view.revision) if view.navigation else "") + "</section>")
        return Response.html(200, layout(tr("Navigation anordnen"), "".join(parts), active="/einstellungen"))

    def action(self, request: Request, session: WebSession, form: dict[str, str]) -> Response:
        problem = personal_view.change(self.site.views.store, personal_view.profile(self.site.auth, session), form,
                                       lambda view: self._apply(view, form))
        if problem is not None:
            return self.page(request, session, problem, 409)
        back = {"navigation": NAVIGATION_PATH}.get(form.get("action", ""), PATH)
        return Response.redirect(back + "?gespeichert=1")

    @staticmethod
    def _apply(view: ProfileView, form: dict[str, str]) -> str | None:
        if form.get("action") == "theme":
            theme = _theme(form.get("darstellung", ""))
            if theme is None:
                return tr("Diese Darstellung gibt es nicht.")
            view.theme = theme
            return None
        if form.get("action") == "navigation":
            # Only entries this role may see are kept; the standard order itself is not stored.
            standard = [entry_name(href) for href in STANDARD_ORDER]
            chosen = arrange.names(form.get("reihenfolge", ""), standard)
            order = [entry_name(href) for href in arranged(chosen)] if chosen else []
            view.navigation = [] if order == [entry_name(href) for href in arranged([])] else order
            return None
        return tr("Unbekannte Aktion.")


__all__ = ["ACTION", "PATH", "ViewSite"]
