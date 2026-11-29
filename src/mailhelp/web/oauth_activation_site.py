"""Hosted OAuth without an additional adoption step; GET callbacks never change configuration."""
from __future__ import annotations

import re
from typing import Any
from urllib.parse import parse_qs, urlsplit

from ..external.hosted_oauth import forget_locally
from ..i18n import msg, tr
from ..mailbox.mailbox_settings import target_profiles
from .forms import post_form, select
from .http import CONTENT_SECURITY_POLICY, Request, Response
from .pages import e, layout

HOSTS = {"google": "accounts.google.com", "microsoft": "login.microsoftonline.com", "notion": "api.notion.com"}


def activation_title(operation: Any, selection: str = "Angemeldet – Ziel auswählen") -> str:
    """One visible state per activation: failed and replaced orders never read as "activating"."""
    if operation.error:
        return tr("Aktivierung fehlgeschlagen")
    if operation.status == "superseded":
        return tr("Anmeldung abgebrochen")
    if operation.status == "needs_target":
        return tr(selection)
    return tr("Verbunden") if operation.status == "active" else tr("Zugang wird aktiviert")


class OAuthActivationSite:
    def __init__(self, site: Any, runtime: Any, provider: str, back: str) -> None:
        self.site, self.runtime, self.provider, self.back = site, runtime, provider, back
        self.base = "/" + provider
        self.progress_path = self.base + ("/kalender" if provider == "google" else "/ziele")
        self.callback_path = "/einrichtung/" + provider + "/abschluss"
        for method, path, handler in (("GET", self.base + "/verbinden", self.offer),
                                      ("POST", self.base + "/verbinden", self.start),
                                      ("POST", self.callback_path, self.complete),
                                      ("GET", self.progress_path, self.progress),
                                      ("POST", self.progress_path, self.choose),
                                      ("POST", self.base + "/trennen", self.disconnect)):
            site.app.route(method, path, site.signed_in(handler))
        site.app.route("GET", self.callback_path, self.returned)
        if provider == "google":
            site.app.route("GET", "/google/kalender/wechseln", site.signed_in(self.calendars))
            site.app.route("POST", "/google/kalender/wechseln", site.signed_in(self.choose))

    @staticmethod
    def page(body: str, status: int = 200, refresh: int | None = None) -> Response:
        answer = Response.html(status, layout(tr("Konto verbinden"), body, refresh=refresh,
                                             after='<script src="/static/oauth.js" defer></script>'))
        answer.headers.update({"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"})
        return answer

    def failed(self) -> Response:
        return self.page(tr("<h1>Aktivierung nicht abgeschlossen</h1><p>Bitte Sitzung und Verbindungsstand prüfen. "
                            "Ein bereits gespeicherter Wechsel wird vor einer Wiederholung abgeglichen.</p>"), 409)

    def offer(self, request: Request, session: Any) -> Response:
        try:
            profile = int(parse_qs(request.query, max_num_fields=5).get("profile", ["1"])[0])
            previous, version, revision = self.runtime.snapshot(profile, self.provider)
        except (ValueError, LookupError):
            return self.failed()
        body = tr("<h1>{provider} verbinden</h1><p>Zielprofil {profile}. Nach erfolgreicher Anmeldung wird dieser "
                  "Zugang für dieses Profil sofort verwendet. Die Anwendung prüft den Zugang automatisch. "
                  "Eine notwendige Zielauswahl bleibt erhalten. Die Anmeldung legt keine Einträge an.</p>"
                  "<p>Zur sicheren Kontozuordnung wird auch die Kontokennung lesend geprüft.</p>",
                  provider=self.provider.title(), profile=profile)
        answer = self.page(body + post_form(self.base + "/verbinden", self.site.auth.csrf_token(session.id), "",
            msg("Weiter zu Google") if self.provider == "google" else msg("Weiter zum Anbieter"),
            profile=profile, version=version, revision=revision)
            + self._existing(previous, profile, version, session))
        answer.headers["Content-Security-Policy"] = CONTENT_SECURITY_POLICY.replace(
            "form-action 'self'", "form-action 'self' https://" + HOSTS[self.provider])
        return answer

    def _existing(self, connection: str, profile: int, version: int, session: Any) -> str:
        """An existing access can change its calendar without a new sign-in or be disconnected (Planung 8.0)."""
        if not connection:
            return ""
        body = ""
        if self.provider == "google":
            body += tr('<p><a href="/google/kalender/wechseln?profile={profile}">Anderen Kalender wählen</a></p>',
                       profile=profile)
        body += tr("<p>Trennen beendet die Tokenausgabe für diese Verbindung. Bereits angelegte Einträge bleiben; "
                   "die Freigabe beim Anbieter selbst wird nicht widerrufen.</p>")
        return body + post_form(self.base + "/trennen", self.site.auth.csrf_token(session.id), "",
                                msg("Verbindung trennen"), profile=profile, version=version)

    def start(self, _request: Request, session: Any, form: dict[str, str]) -> Response:
        try:
            url = self.runtime.start("web:" + session.id, self.provider, int(form["profile"]), int(form["version"]),
                                     form["revision"], form["key"])
            parsed = urlsplit(url)
            if not url.startswith(self.progress_path + "?") and (parsed.scheme, parsed.netloc) != (
                    "https", HOSTS[self.provider]):
                raise ValueError("Falsche Anbieteradresse")
            return Response(303, headers={"Location": url, "Cache-Control": "no-store"})
        except Exception:
            return self.failed()

    def returned(self, request: Request) -> Response:
        query = parse_qs(request.query, max_num_fields=5)
        receipt = query.get("beleg", [""])[0]
        if not re.fullmatch(r"[A-Za-z0-9_-]{16,200}", receipt):
            return self.page(tr("<h1>Anmeldung abgebrochen</h1><p>Die Anmeldung wurde nicht abgeschlossen.</p>"))
        href = self.progress_path + "?beleg=" + receipt
        return self.page(tr('<h1>Anmeldung zurückgekehrt</h1><p><a data-oauth-return href="{href}">'
                            'Sicher fortsetzen</a></p>', href=e(href)))

    def complete(self, _request: Request, session: Any, form: dict[str, str]) -> Response:
        try:
            if "resume" in form:
                operation = self.runtime.resume("web:" + session.id, self.provider, form["resume"])
            else:
                operation = self.runtime.complete("web:" + session.id, self.provider, form["receipt"])
            return Response.redirect(self.progress_path + "?auftrag=" + operation.id)
        except Exception:
            return self.failed()

    def progress(self, request: Request, session: Any) -> Response:
        query = parse_qs(request.query, max_num_fields=5)
        if "beleg" in query:
            body = post_form(self.callback_path, self.site.auth.csrf_token(session.id), "", msg("Sicher fortsetzen"),
                             receipt=query["beleg"][0]).replace('<form ', '<form data-oauth-continue ')
            return self.page(body)
        try:
            operation = self.runtime.pending("web:" + session.id, self.provider, query.get("auftrag", [""])[0])
        except (ValueError, PermissionError):
            return self.failed()
        active = operation.status in {"active", "needs_target", "superseded"}
        title = activation_title(operation)
        body = f'<h1>{e(title)}</h1><p role="status">{e(title)}</p>'
        if operation.error or operation.actor != "web:" + session.id:
            body += tr("<p>Aktivierung nicht abgeschlossen. Bitte erneut anmelden oder den gespeicherten "
                       "Stand prüfen.</p>")
            form = post_form(self.callback_path, self.site.auth.csrf_token(session.id), "",
                             msg("Sicher fortsetzen"), resume=operation.id)
            body += form.replace('<form ', '<form data-oauth-continue ') if operation.actor != (
                "web:" + session.id) else form
        if operation.status == "needs_target":
            body += self._choices(operation, session)
        body += f'<p><a href="{e(self.site.setup_return(session, self.back))}">{e(tr("Zur Einrichtung"))}</a></p>'
        return self.page(body, refresh=1 if not active and not operation.error else None)

    def _choices(self, operation: Any, session: Any) -> str:
        if self.provider == "notion":
            number = int(operation.target.split(":")[1])
            target = target_profiles(self.runtime.settings())[number]
            step = "zuordnung" if target.notion_data_source_id else "datenquelle"
            return (f'<p><a href="/notion/{step}?profile={number}">'
                    f'{e(tr("Notion-Datenquelle auswählen"))}</a></p>')
        controls = ""
        for role, (field, choices) in operation.prepared["choices"].items():
            controls += select(field, tr("Kalender") if role == "calendar" else tr("Aufgabenliste"), "", choices)
        return post_form(self.progress_path, self.site.auth.csrf_token(session.id), controls, msg("Ziel auswählen"),
                         profile=operation.target.split(":")[1], version=self.runtime.setup.state().version)

    def choose(self, _request: Request, session: Any, form: dict[str, str]) -> Response:
        try:
            if "calendar" in form:
                form = {**form, "google_calendar": form["calendar"]}
            operation = self.runtime.choose("web:" + session.id, self.provider, int(form["profile"]),
                int(form["version"]), form["key"], form)
            return Response.redirect(self.progress_path + "?auftrag=" + operation.id)
        except Exception:
            return self.failed()

    def calendars(self, request: Request, session: Any) -> Response:
        try:
            profile = int(parse_qs(request.query, max_num_fields=5).get("profile", ["1"])[0])
            choices = self.runtime.google_choices(profile, False)
            _connection, version, _revision = self.runtime.snapshot(profile, "google")
            controls = select("google_calendar", msg("Google-Kalender"), "", choices)
            return self.page(post_form("/google/kalender/wechseln", self.site.auth.csrf_token(session.id),
                controls, msg("Ziel auswählen"), profile=profile, version=version))
        except Exception:
            return self.failed()

    def disconnect(self, _request: Request, session: Any, form: dict[str, str]) -> Response:
        try:
            connection, version, _revision = self.runtime.snapshot(int(form["profile"]), self.provider)
            if not connection or version != int(form["version"]) or not form["key"]:
                raise ValueError("Verbindung geändert")
            self.runtime._client().post("/intern/disconnect", {"connection": connection})
            forget_locally(connection)
            return Response.redirect(self.site.setup_return(session, self.back))
        except Exception:
            return self.failed()
