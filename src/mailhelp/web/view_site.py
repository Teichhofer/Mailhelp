"""10.7.0 (Planung 10.7, AP 47): ``/ansicht`` – the personal view of the signed-in profile.

Every change is a POST with session and CSRF token, the revision the form was shown with and an idempotency
key. It changes only how pages look, never what a session may open.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, get_args
from urllib.parse import parse_qs

from ..domain.personal_view import ProfileView, Theme
from ..i18n import msg, tr
from . import personal_view
from .auth import WebSession
from .forms import post_form
from .http import Request, Response
from .pages import e, layout, notice, page_head

if TYPE_CHECKING:
    from .site import MailhelpSite

PATH = "/ansicht"
ACTION = PATH + "/aktion"
TITLE = msg("Ansicht")
LEAD = msg("Wie Mailhelp für dich aussieht. Die Auswahl gilt für deine Anmeldung auf allen Geräten.")
THEMES = {"auto": (msg("Automatisch"), msg("folgt der Einstellung deines Geräts, auch wenn sie sich ändert")),
          "light": (msg("Hell"), msg("immer heller Hintergrund")),
          "dark": (msg("Dunkel"), msg("immer dunkler Hintergrund"))}


def _theme(value: str) -> Theme | None:
    return next((item for item in get_args(Theme) if item == value), None)


class ViewSite:
    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        site.app.route("GET", PATH, site.signed_in(self.page))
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

    def action(self, request: Request, session: WebSession, form: dict[str, str]) -> Response:
        problem = personal_view.change(self.site.views.store, personal_view.profile(self.site.auth, session), form,
                                       lambda view: self._apply(view, form))
        if problem is not None:
            return self.page(request, session, problem, 409)
        return Response.redirect(PATH + "?gespeichert=1")

    @staticmethod
    def _apply(view: ProfileView, form: dict[str, str]) -> str | None:
        if form.get("action") == "theme":
            theme = _theme(form.get("darstellung", ""))
            if theme is None:
                return tr("Diese Darstellung gibt es nicht.")
            view.theme = theme
            return None
        return tr("Unbekannte Aktion.")


__all__ = ["ACTION", "PATH", "ViewSite"]
