"""Browser consent, persistent device-code progress and the bundled Playground guide."""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any
from urllib.parse import parse_qs, urlencode

from ..i18n import msg, tr
from ..mailbox.mailbox_settings import target_profiles
from ..runtime.google_calendars import google_calendars
from ..runtime.initial_setup import default_file
from ..runtime.oauth_web import BrowserOAuth
from .auth import WebSession
from .forms import post_form, select
from .http import Request, Response
from .login_site import SESSION_COOKIE
from .oauth_activation_common import failure_notice
from .oauth_activation_site import activation_title
from .pages import e, error_page, layout


class OAuthSite:
    def __init__(self, site: Any, service: BrowserOAuth,
                 calendar_context: Callable[[int, str], tuple[str, int]],
                 save_calendar: Callable[[str, int, str, int, str, str], None],
                 setup_path: str = "/einrichtung/start") -> None:
        # Where the draft is shown: the initial setup or, in a configured app, /einrichtung.
        self.site, self.service, self.setup_path = site, service, setup_path
        self.calendar_context, self.save_calendar = calendar_context, save_calendar
        for method, path, handler in (
            ("GET", "/hilfe/google-playground", self.guide),
            ("GET", "/auth/google/start", self.google_start),
            ("POST", "/auth/google/start", self.start_google),
            ("POST", "/auth/google/callback", self.finish_google),
            ("POST", "/auth/notion/callback", self.finish_notion),
            ("POST", "/auth/microsoft/callback", self.finish_microsoft),
            ("GET", "/auth/microsoft", self.microsoft_start),
            ("GET", "/auth/notion/start", self.notion_start),
            ("POST", "/auth/notion/start", self.start_notion),
            ("POST", "/auth/microsoft/device", self.start_microsoft),
            ("GET", "/auth/microsoft/poll", self.progress),
            ("GET", r"/auth/status/(?P<identity>[a-f0-9]{64})", self.progress),
            ("GET", "/auth/google/kalender", self.calendars),
            ("POST", "/auth/google/kalender", self.choose_calendar),
            ("GET", "/auth/google/aufgabenlisten", self.task_lists),
            ("POST", "/auth/google/aufgabenlisten", self.choose_task_list)):
            site.app.route(method, path, site.signed_in(handler))
        site.app.route("GET", "/auth/google/callback", self.google_callback)
        site.app.route("GET", "/auth/notion/callback", self.notion_callback)

    @staticmethod
    def _profile(request: Request) -> int:
        values = parse_qs(request.query, max_num_fields=5)
        number = int(values.get("profile", ["1"])[0])
        if not 1 <= number <= 99:
            raise ValueError("Ungültiges Zielprofil.")
        return number

    @staticmethod
    def failed() -> Response:
        return Response.html(
            409,
            error_page(
                tr("Anmeldung nicht abgeschlossen"),
                tr(
                    "Sitzung, Zielprofil und Zugangsdaten prüfen oder die Anmeldung "
                    "erneut starten. Die Google-Anleitung ist unter "
                    "/hilfe/google-playground verfügbar."
                ),
            ),
        )

    def guide(self, _request: Request, _session: WebSession) -> Response:
        body = (
            tr(
                "<h1>Google OAuth 2.0 Playground</h1><p><a "
                'href="https://console.cloud.google.com/" rel="noreferrer">Google '
                "Cloud Console öffnen</a> · <a "
                'href="https://developers.google.com/oauthplayground/" '
                'rel="noreferrer">Playground öffnen</a></p><pre class="mail-text">'
            )
            + e(default_file("google-oauth-playground.md"))
            + "</pre>"
        )
        return Response.html(200, layout(msg("Google einrichten"), body))

    def _start_page(self, request: Request, session: WebSession, provider: str) -> Response:
        try:
            profile = self._profile(request)
            revision = self.service.revision(profile, provider)
        except (ValueError, LookupError):
            return self.failed()
        path = {"google": "/auth/google/start", "notion": "/auth/notion/start"}.get(provider, "/auth/microsoft/device")
        body = tr(
            (
                "<h1>{p0} verbinden</h1><p>Zielprofil {p1}. Clientdaten zuerst in "
                "den Zugangsdaten speichern. Die Anmeldung erstellt keine Termine "
                'oder Aufgaben.</p><p><a href="/hilfe/google-playground">Google: '
                "Playground-Anleitung</a></p>"
            ),
            p0=e(provider.title()),
            p1=profile,
        )
        body += post_form(
            path,
            self.site.auth.csrf_token(session.id),
            "",
            msg("Anmeldung starten"),
            profile=profile,
            revision=revision,
        )
        if self.service.activation is not None:
            body += tr("<p>Nach erfolgreicher Anmeldung wird dieser Zugang für dieses Profil sofort verwendet. "
                       "Mailhelp prüft den Zugang und die Kontokennung automatisch. Eine notwendige Zielauswahl "
                       "bleibt erhalten.</p>")
        return Response.html(200, layout(tr("Konto verbinden"), body))

    def google_start(self, request: Request, session: WebSession) -> Response:
        return self._start_page(request, session, "google")

    def microsoft_start(self, request: Request, session: WebSession) -> Response:
        return self._start_page(request, session, "microsoft")

    def notion_start(self, request: Request, session: WebSession) -> Response:
        return self._start_page(request, session, "notion")

    def start_notion(self, _request: Request, session: WebSession, form: dict[str, str]) -> Response:
        return self._start(session, form, "notion")

    def start_google(self, _request: Request, session: WebSession, form: dict[str, str]) -> Response:
        return self._start(session, form, "google")

    def start_microsoft(self, _request: Request, session: WebSession, form: dict[str, str]) -> Response:
        return self._start(session, form, "microsoft")

    def _start(self, session: WebSession, form: dict[str, str], provider: Any) -> Response:
        try:
            job = self.service.start(provider, "web:" + session.id, int(form["profile"]), form["key"], form["revision"])
        except (ValueError, KeyError, PermissionError, LookupError):
            return self.failed()
        if provider in {"google", "notion"}:
            return Response(303, headers={"Location": job.uri})
        return Response.redirect("/auth/status/" + job.id)

    def google_callback(self, request: Request) -> Response:
        return self._callback(request, "google")

    def notion_callback(self, request: Request) -> Response:
        return self._callback(request, "notion")

    def _callback(self, request: Request, provider: str) -> Response:
        finish_label = (
            msg("Google-Anmeldung abschließen") if provider == "google" else msg("Notion-Anmeldung abschließen")
        )
        try:
            query = parse_qs(request.query, max_num_fields=6)
            identity = query["state"][0]
            if not re.fullmatch(r"[a-f0-9]{64}", identity) or "error" in query:
                return self.failed()
            if self.service.activation is not None:
                return self._activation_callback_page(request, provider, identity, query)
            code = query["code"][0]
            if not 1 <= len(code) <= 4096:
                return self.failed()
            session = self.site.auth.authenticate(request.cookies().get(SESSION_COOKIE))
            if session is None:
                # SameSite=Strict cookies are intentionally absent on Google's cross-site return.
                # A same-origin user click then carries the session; no token exchange happens here.
                href = f"/auth/{provider}/callback?" + urlencode({"state": identity, "code": code})
                return Response.html(
                    200,
                    layout(
                        finish_label,
                        tr(
                            (
                                "<h1>Zurück bei Mailhelp</h1><p>Die Anmeldung im ursprünglichen "
                                'Browser abschließen.</p><a class="button" href="{p0}">{p1}</a>'
                            ),
                            p0=e(href),
                            p1=finish_label,
                        ),
                        signed_in=False,
                    ),
                )
            finish = self.service.google_callback if provider == "google" else self.service.notion_callback
            job = finish(identity, "web:" + session.id, code)
        except (ValueError, KeyError, PermissionError, LookupError, OSError):
            return self.failed()
        return Response.redirect("/auth/status/" + job.id)

    def _activation_callback_page(self, request: Request, provider: str, identity: str,
                                  query: dict[str, list[str]]) -> Response:
        receipt = query.get("beleg", [""])[0]
        if not receipt:
            receipt = self.service.defer_callback(identity, provider, query["code"][0])
        session = self.site.auth.authenticate(request.cookies().get(SESSION_COOKIE))
        if session is None:
            href = f"/auth/{provider}/callback?" + urlencode({"state": identity, "beleg": receipt})
            body = tr('<h1>Anmeldung zurückgekehrt</h1><p><a data-oauth-return href="{href}">'
                      'Sicher fortsetzen</a></p>', href=e(href))
        else:
            body = post_form(f"/auth/{provider}/callback", self.site.auth.csrf_token(session.id), "",
                             msg("Sicher fortsetzen"), state=identity, receipt=receipt)
            body = body.replace('<form ', '<form data-oauth-continue ')
        response = Response.html(200, layout(tr("Konto verbinden"), body, signed_in=session is not None,
                                            after='<script src="/static/oauth.js" defer></script>'))
        response.headers.update({"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"})
        return response

    def finish_google(self, _request: Request, session: WebSession, form: dict[str, str]) -> Response:
        return self._finish_callback(session, form, "google")

    def finish_notion(self, _request: Request, session: WebSession, form: dict[str, str]) -> Response:
        return self._finish_callback(session, form, "notion")

    def finish_microsoft(self, _request: Request, session: WebSession, form: dict[str, str]) -> Response:
        return self._finish_callback(session, form, "microsoft")

    def _finish_callback(self, session: WebSession, form: dict[str, str], provider: str) -> Response:
        try:
            if "resume" in form and self.service.activation is not None:
                operation = self.service.activation.resume("web:" + session.id, provider, form["resume"])
                return Response.redirect("/auth/status/" + operation.id)
            # Only an escrowed callback with its completion receipt can finish; without it nothing is exchanged.
            job = self.service.finish_callback(form["state"], "web:" + session.id, provider, form["receipt"])
            return Response.redirect("/auth/status/" + job.id)
        except (ValueError, KeyError, PermissionError, LookupError, OSError):
            return self.failed()

    def progress(self, request: Request, session: WebSession, identity: str = "") -> Response:
        if self.service.activation is not None:
            return self._activation_progress(request, session, identity)
        try:
            if not identity:
                identity = parse_qs(request.query, max_num_fields=2)["id"][0]
            job = self.service.job(identity, "web:" + session.id)
        except (ValueError, KeyError, PermissionError):
            return self.failed()
        pending = job.status in {"starting", "pending", "committing", "exchanging"}
        body = tr('<h1>Konto verbinden</h1><p role="status">Status: {p0}</p>', p0=e(job.status))
        if job.provider == "microsoft" and job.uri:
            body += tr(
                (
                    '<section role="dialog" aria-modal="false" '
                    'aria-label="Microsoft-Anmeldung"><p>Code: '
                    '<strong>{p0}</strong></p><button type="button" '
                    'data-copy-code="{p1}">Code kopieren</button><p><a href="{p2}" '
                    'target="_blank" rel="noreferrer">Bei Microsoft '
                    "anmelden</a></p></section>"
                ),
                p0=e(job.user_code),
                p1=e(job.user_code),
                p2=e(job.uri),
            )
        if job.status == "done" and job.provider == "notion":
            body += tr(
                (
                    '<p>Notion-Anmeldung gespeichert.</p><p><a href="{p0}">Zur '
                    "Einrichtung</a> · <a "
                    'href="/notion/datenquelle?profile={p1}">Notion-Datenquelle '
                    "auswählen</a></p>"
                ),
                p0=e(self.setup_path),
                p1=job.profile,
            )
        elif job.status == "done":
            body += tr(
                (
                    "<p>Anmeldung gespeichert. Nach dem nächsten Neustart nutzt der "
                    'Mailabruf die neuen Daten.</p><p><a href="{p0}">Zur '
                    "Einrichtung</a> · <a "
                    'href="/auth/google/kalender?profile={p1}">Google-Kalender '
                    "auswählen</a> · <a "
                    'href="/auth/google/aufgabenlisten?profile={p2}">Google-Tasks-List'
                    "e auswählen</a></p>"
                ),
                p0=e(self.setup_path),
                p1=job.profile,
                p2=job.profile,
            )
        return Response.html(200, layout("Anmeldestatus", body, refresh=2 if pending else None,
            after='<script src="/static/setup.js" defer></script>'))

    def _activation_progress(self, request: Request, session: WebSession, identity: str) -> Response:
        try:
            identity = identity or parse_qs(request.query, max_num_fields=2)["id"][0]
            runtime = self.service.activation
            operation = runtime.engine.operation(identity)
            operation = runtime.pending("web:" + session.id, operation.provider, identity)
            if operation.status == "pending" and operation.actor == "web:" + session.id:
                # Device-code information is private to the original authenticated session.
                job = self.service.job(identity, "web:" + session.id)
                status = tr("Anmeldung läuft")
                body = f'<h1>{e(status)}</h1><p role="status">{e(status)}</p>'
                if job.provider == "microsoft" and job.uri:
                    body += tr(
                        (
                            '<section role="dialog" aria-modal="false" '
                            'aria-label="Microsoft-Anmeldung"><p>Code: '
                            '<strong>{p0}</strong></p><button type="button" '
                            'data-copy-code="{p1}">Code kopieren</button><p><a href="{p2}" '
                            'target="_blank" rel="noreferrer">Bei Microsoft '
                            "anmelden</a></p></section>"
                        ),
                        p0=e(job.user_code),
                        p1=e(job.user_code),
                        p2=e(job.uri),
                    )
            else:
                status = activation_title(operation)
                body = f'<h1>{e(status)}</h1><p role="status">{e(status)}</p>'
            body += failure_notice(operation, runtime.engine, self.site.auth.is_operator(session))
            if operation.error or operation.actor != "web:" + session.id:
                body += post_form(f"/auth/{operation.provider}/callback", self.site.auth.csrf_token(session.id), "",
                                  msg("Sicher fortsetzen"), resume=identity)
            profile = operation.target.split(":")[1]
            if operation.status == "needs_target":
                target = target_profiles(runtime.settings())[int(profile)]
                notion_step = "zuordnung" if target.notion_data_source_id else "datenquelle"
                google_step = "kalender" if "calendar" in target.oauth_pending else "aufgabenlisten"
                path = (f"/notion/{notion_step}?profile={profile}" if operation.provider == "notion" else
                        f"/auth/google/{google_step}?profile={profile}" if operation.provider == "google" else
                        f"/microsoft/ziele?auftrag={identity}")
                body += f'<p><a href="{e(path)}">{e(tr("Ziel auswählen"))}</a></p>'
            body += f'<p><a href="{e(self.setup_path)}">{e(tr("Zur Einrichtung"))}</a></p>'
            pending = operation.status not in {"active", "needs_target", "failed", "superseded"}
            return Response.html(200, layout(tr("Anmeldestatus"), body, refresh=1 if pending else None,
                                             after='<script src="/static/setup.js" defer></script>'))
        except (ValueError, KeyError, PermissionError):
            return self.failed()

    def calendars(self, request: Request, session: WebSession) -> Response:
        return self._targets(request, session, tasks=False)

    def task_lists(self, request: Request, session: WebSession) -> Response:
        return self._targets(request, session, tasks=True)

    def _targets(self, request: Request, session: WebSession, *, tasks: bool) -> Response:
        field = "google_tasks_list" if tasks else "google_calendar"
        label = msg("Google-Tasks-Liste") if tasks else msg("Google-Kalender")
        path = "/auth/google/aufgabenlisten" if tasks else "/auth/google/kalender"
        try:
            profile = self._profile(request)
            choices = (self.service.activation.google_choices(profile, tasks) if self.service.activation is not None
                       else google_calendars(self.service.directory, profile, self.service.config(profile, "google"),
                                             self.service.transport, tasks=tasks))
            current, version = self.calendar_context(profile, field)
            # Only a checked sign-in makes the choice effective at once; otherwise it stays a settings draft.
            immediate = self.service.activation is not None and "google" in target_profiles(
                self.service.activation.settings())[profile].oauth_accounts
        except Exception:
            return self.failed()
        body = tr("<h1>{p0} auswählen</h1>", p0=label) + post_form(
            path,
            self.site.auth.csrf_token(session.id),
            select("calendar", label, current, choices),
            msg("Ziel auswählen") if immediate else msg("Als Entwurf speichern"),
            profile=profile,
            version=version,
            revision=self.service.revision(profile, "google"),
        )
        return Response.html(200, layout(label, body))

    def choose_calendar(self, _request: Request, session: WebSession, form: dict[str, str]) -> Response:
        return self._choose_target(session, form, tasks=False)

    def choose_task_list(self, _request: Request, session: WebSession, form: dict[str, str]) -> Response:
        return self._choose_target(session, form, tasks=True)

    def _choose_target(self, session: WebSession, form: dict[str, str], *, tasks: bool) -> Response:
        try:
            profile = int(form["profile"])
            if self.service.revision(profile, "google") != form["revision"]:
                raise ValueError("Zugangsdaten geändert.")
            choices = (self.service.activation.google_choices(profile, tasks) if self.service.activation is not None
                       else google_calendars(self.service.directory, profile, self.service.config(profile, "google"),
                                             self.service.transport, tasks=tasks))
            if form["calendar"] not in dict(choices):
                raise ValueError("Kalender nicht verfügbar.")
            self.save_calendar("web:" + session.id, profile, form["calendar"], int(form["version"]), form["key"],
                               "google_tasks_list" if tasks else "google_calendar")
        except Exception:
            return self.failed()
        return Response.redirect(self.site.setup_return(session, self.setup_path))
