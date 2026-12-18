"""Hosted OAuth without an additional adoption step; GET callbacks never change configuration."""
from __future__ import annotations

from typing import Any
from urllib.parse import parse_qs

from ..external.hosted_oauth import HostedRefused, forget_locally
from ..i18n import msg, tr
from ..mailbox.mailbox_settings import target_profiles
from .forms import post_form, select
from .http import CONTENT_SECURITY_POLICY, Request, Response
from .oauth_activation_common import (
    activation_title as activation_title,
)
from .oauth_activation_common import (
    failure_notice,
    oauth_page,
    receipt_continue_page,
    returned_page,
    validate_redirect_url,
)
from .pages import e

HOSTS = {"google": "accounts.google.com", "microsoft": "login.microsoftonline.com", "notion": "api.notion.com"}


class OAuthActivationSite:
    page = staticmethod(oauth_page)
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
        return self._sign_in(body, session, profile, version, revision, previous)

    def _sign_in(self, body: str, session: Any, profile: int, version: int, revision: str, previous: str) -> Response:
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
            return validate_redirect_url(url, self.progress_path, {HOSTS[self.provider]}, "Falsche Anbieteradresse")
        except Exception:
            return self.failed()

    def returned(self, request: Request) -> Response:
        return returned_page(request, self.progress_path)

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
            return receipt_continue_page(self.callback_path, self.site.auth.csrf_token(session.id), query["beleg"][0])
        try:
            operation = self.runtime.pending("web:" + session.id, self.provider, query.get("auftrag", [""])[0])
        except (ValueError, PermissionError):
            return self.failed()
        active = operation.status in {"active", "needs_target", "superseded"}
        title = activation_title(operation)
        body = f'<h1>{e(title)}</h1><p role="status">{e(title)}</p>'
        body += failure_notice(operation, self.runtime.engine, self.site.auth.is_operator(session))
        if operation.error or operation.actor != "web:" + session.id:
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
            _connection, version, revision = self.runtime.snapshot(profile, "google")
            try:
                choices = self.runtime.google_choices(profile, False)
            except HostedRefused as exc:
                if exc.code not in {"reconnect_required", "disconnected", "missing_scopes"}:
                    raise
                body = f'<h1>{e(tr("Google erneut verbinden"))}</h1>' + tr(
                    "<p>Um die Kalenderliste zu laden, erneuere bitte den Google-Zugriff für Zielprofil {profile}. "
                    "Danach kannst du deinen Kalender auswählen.</p>", profile=profile)
                return self._sign_in(body, session, profile, version, revision, "")
            controls = select("google_calendar", msg("Google-Kalender"), "", choices)
            heading = tr("<h1>{p0} auswählen</h1>", p0=msg("Google-Kalender"))
            return self.page(heading + post_form("/google/kalender/wechseln", self.site.auth.csrf_token(session.id),
                controls, msg("Kalender übernehmen"), primary=True, profile=profile, version=version))
        except Exception:
            return self.failed()

    def disconnect(self, _request: Request, session: Any, form: dict[str, str]) -> Response:
        try:
            connection, version, _revision = self.runtime.snapshot(int(form["profile"]), self.provider)
            if not connection or version != int(form["version"]) or not form["key"]:
                raise ValueError("Verbindung geändert")
            self.runtime.disconnect_connection(connection)
            forget_locally(connection)
            return Response.redirect(self.site.setup_return(session, self.back))
        except Exception:
            return self.failed()
