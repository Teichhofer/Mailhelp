"""10.7.0 (Planung 10.7, AP 46 to 48): ``/ansicht`` – the personal view of the signed-in profile.

Every change is a POST with session and CSRF token, the revision the form was shown with and an idempotency
key. It changes only how pages look, never what a session may open.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, get_args
from urllib.parse import parse_qs

from ..domain.personal_view import ProfileView, Theme
from ..i18n import msg, tr
from . import arrange, home_cards, personal_view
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
START_PATH = PATH + "/startseite"
# The page a saved change returns to.
BACK = {"navigation": NAVIGATION_PATH, "cards": START_PATH, "cards_standard": START_PATH}
TITLE = msg("Ansicht")
LEAD = msg("Wie Mailhelp für dich aussieht. Die Auswahl gilt für deine Anmeldung auf allen Geräten.")
NAVIGATION_LEAD = msg("Die Menüpunkte in deiner Reihenfolge. Auf dem Telefon stehen die ersten vier in der Leiste "
                      "unten, die übrigen unter „Mehr“.")
START_LEAD = msg("Welche Karten auf der Startseite stehen und in welcher Reihenfolge.")
ALWAYS = msg("Die offenen Entscheidungen und wichtige Hinweise stehen immer auf der Startseite, auch ohne Karte.")
SIMPLE_OFF = msg("Die vereinfachte Ansicht zeigt nur Offen, Kalender, Probleme und Suche und klappt Fachdetails ein. "
                 "Deine Navigation und deine Startseite bleiben gespeichert.")
SIMPLE_ON = msg("Du nutzt die vereinfachte Ansicht. In der vollständigen Ansicht sind deine Navigation und deine "
                "Startseite wieder wie vorher.")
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
        site.app.route("GET", START_PATH, site.signed_in(self.start))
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
        parts.append(self._mode(view, csrf))
        parts.append(self._themes(view, csrf))
        if view.simple:
            parts.append(notice(tr("Navigation und Startseite ordnest du für die vollständige Ansicht."), "info"))
        parts.append(f'<section class="card"><h2>{e(tr("Navigation"))}</h2><p>{e(tr(NAVIGATION_LEAD))}</p>'
                     f'<p><a class="button" href="{NAVIGATION_PATH}">{e(tr("Navigation anordnen"))}</a></p></section>'
                     f'<section class="card"><h2>{e(tr("Startseite"))}</h2><p>{e(tr(START_LEAD))}</p>'
                     f'<p><a class="button" href="{START_PATH}">{e(tr("Startseite anpassen"))}</a></p></section>')
        return Response.html(status, layout(tr(TITLE), "".join(parts), active="/einstellungen"))

    @staticmethod
    def _mode(view: ProfileView, csrf: str) -> str:
        """10.7.5: the switch between the reduced and the complete view; it changes no right and no stored order."""
        text = SIMPLE_ON if view.simple else SIMPLE_OFF
        label = tr("Vollständige Ansicht einschalten") if view.simple else tr("Vereinfachte Ansicht einschalten")
        return (f'<section class="card" id="bedienung"><h2>{e(tr("Bedienung"))}</h2><p>{e(tr(text))}</p>'
                + post_form(ACTION, csrf, "", label, primary=view.simple, action="simple",
                            simple="0" if view.simple else "1", revision=view.revision) + "</section>")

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

    def start(self, request: Request, session: WebSession) -> Response:
        """10.7.2: the cards of the start page as the address names them, with a preview; a draft until saved."""
        view, csrf = self.view(session), self.site.auth.csrf_token(session.id)
        values = parse_qs(request.query, max_num_fields=5)
        shown, named = home_cards.draft(request, view)
        labels = {name: str(tr(label)) for name, label in home_cards.CARDS.items()}

        def change(name: str, label: str, order: list[str]) -> str:
            href = arrange.address(START_PATH, "karten", order)
            return (f'<a class="button small" href="{e(href)}">{e(label)}'
                    f'<span class="visually-hidden"> {e(labels[name])}</span></a>')

        parts = [page_head(tr("Startseite anpassen"), tr(TITLE), tr(START_LEAD), back=(PATH, tr(TITLE)))]
        if named and shown != home_cards.chosen(view):
            parts.append(notice(tr("Entwurf – noch nicht gespeichert."), "info"))
        elif values.get("gespeichert") == ["1"]:
            parts.append(notice(tr("Gespeichert."), "ok"))
        parts.append(f'<section class="card"><h2>{e(tr("Eingeblendet"))}</h2>'
                     + (arrange.rows(START_PATH, "karten", shown, labels, values.get("fokus", [""])[0], extra={
                         name: change(name, tr("Ausblenden"), [other for other in shown if other != name])
                         for name in shown}) if shown else f'<p class="meta">{e(tr("Keine Karte."))}</p>'))
        hidden = [name for name in home_cards.CARDS if name not in shown]
        if hidden:
            parts.append(f'<h2>{e(tr("Ausgeblendet"))}</h2><ul class="arrange">' + "".join(
                f'<li class="arrange-row"><span class="arrange-name">{e(labels[name])}</span>'
                f'{change(name, tr("Einblenden"), [*shown, name])}</li>' for name in hidden) + "</ul>")
        parts.append(post_form(ACTION, csrf, "", tr("Startseite speichern"), primary=True, action="cards",
                               karten=",".join(shown), revision=view.revision)
                     + (post_form(ACTION, csrf, "", tr("Standardansicht wiederherstellen"), action="cards_standard",
                                  revision=view.revision) if view.cards is not None else "") + "</section>")
        cards, _digest = self.site.home_cards.build(shown, self.site.overview(), session, preview=True)
        parts.append(f'<section aria-labelledby="vorschau"><h2 id="vorschau">{e(tr("Vorschau"))}</h2>{cards}'
                     f'<p class="meta">{e(tr(ALWAYS))}</p></section>')
        return Response.html(200, layout(tr("Startseite anpassen"), "".join(parts), active="/einstellungen"))

    def action(self, request: Request, session: WebSession, form: dict[str, str]) -> Response:
        problem = personal_view.change(self.site.views.store, personal_view.profile(self.site.auth, session), form,
                                       lambda view: self._apply(view, form))
        if problem is not None:
            return self.page(request, session, problem, 409)
        return Response.redirect(BACK.get(form.get("action", ""), PATH) + "?gespeichert=1")

    @staticmethod
    def _apply(view: ProfileView, form: dict[str, str]) -> str | None:
        if form.get("action") == "theme":
            theme = _theme(form.get("darstellung", ""))
            if theme is None:
                return tr("Diese Darstellung gibt es nicht.")
            view.theme = theme
            return None
        if form.get("action") == "simple":
            if form.get("simple") not in {"0", "1"}:
                return tr("Unbekannte Aktion.")
            view.simple = form["simple"] == "1"
            return None
        if form.get("action") == "navigation":
            # Only entries this role may see are kept; the standard order itself is not stored.
            standard = [entry_name(href) for href in STANDARD_ORDER]
            chosen = arrange.names(form.get("reihenfolge", ""), standard)
            order = [entry_name(href) for href in arranged(chosen)] if chosen else []
            view.navigation = [] if order == [entry_name(href) for href in arranged([])] else order
            return None
        if form.get("action") == "cards":
            cards = arrange.names(form.get("karten", ""), home_cards.CARDS)
            view.cards = None if cards == list(home_cards.STANDARD) else cards
            return None
        if form.get("action") == "cards_standard":
            view.cards = None
            return None
        return tr("Unbekannte Aktion.")


__all__ = ["ACTION", "PATH", "ViewSite"]
