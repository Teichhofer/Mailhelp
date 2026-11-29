"""Mailbox consent activates the checked access; only missing folder choices require another form."""
from __future__ import annotations

import hashlib
import re
from datetime import datetime
from typing import Any
from urllib.parse import parse_qs, urlsplit
from zoneinfo import ZoneInfo

from ..i18n import msg, tr
from ..mailbox.mailbox_settings import target_profiles
from .forms import field, post_form, select
from .http import CONTENT_SECURITY_POLICY, Request, Response
from .oauth_activation_site import OAuthActivationSite, activation_title
from .pages import e

BASE = "/postfach/oauth"
RETURN = "/einrichtung/postfach/abschluss"


class MailboxActivationSite:
    page = staticmethod(OAuthActivationSite.page)

    def __init__(self, site: Any, runtime: Any, back: str) -> None:
        self.site, self.runtime, self.back = site, runtime, back
        for method, path, handler in (("GET", BASE, self.offer), ("POST", BASE, self.start),
                                      ("GET", BASE + "/ordner", self.progress),
                                      ("POST", BASE + "/ordner", self.choose), ("POST", RETURN, self.complete)):
            site.app.route(method, path, site.signed_in(handler))
        site.app.route("GET", RETURN, self.returned)

    def failed(self) -> Response:
        return self.page(tr("<h1>Postfachaktivierung nicht abgeschlossen</h1><p>Bitte Sitzung und Postfachzuordnung "
                            "prüfen. Ein unklarer Wechsel wird vor einer Wiederholung abgeglichen.</p>"), 409)

    def offer(self, request: Request, session: Any) -> Response:
        try:
            query = parse_qs(request.query, max_num_fields=5)
            purpose, number = query["provider"][0], int(query["mailbox"][0])
            provider = {"gmail": "gmail", "microsoft": "microsoft_mail"}[purpose]
            _old, version, revision = self.runtime.snapshot(number, provider)
            cfg = self.runtime.settings()
            current = cfg.imap.mailbox(number)
            controls = field("username", msg("E-Mail-Adresse des Postfachs"), current.oauth_username if current else "")
            if current is None:
                start = datetime.now(ZoneInfo(cfg.timezone)).replace(
                    hour=0, minute=0, second=0, microsecond=0).isoformat()
                controls += field("label", msg("Name des Postfachs"), f"Postfach {number}")
                controls += field("historical_start", msg("Abrufbeginn"), start)
                controls += select("target_profile", msg("Zielprofil"), "", [(n, str(n)) for n in target_profiles(cfg)])
                controls += ('<label><input type="checkbox" name="enabled" value="yes">'
                             + e(tr("Postfach aktivieren")) + "</label>")
            body = tr("<h1>Postfach verbinden</h1><p>Nach erfolgreicher Anmeldung wird dieser Zugang für dieses "
                      "Postfach sofort verwendet. Die Ordner werden automatisch lesend geprüft. Ein deaktiviertes "
                      "Postfach bleibt deaktiviert; Abrufumfang und Abrufbeginn werden nicht erweitert.</p>")
            response = self.page(body + post_form(BASE, self.site.auth.csrf_token(session.id), controls,
                msg("Beim Anbieter anmelden"), provider=provider, mailbox=number, version=version, revision=revision))
            response.headers["Content-Security-Policy"] = CONTENT_SECURITY_POLICY.replace(
                "form-action 'self'", "form-action 'self' https://accounts.google.com https://login.microsoftonline.com")
            return response
        except Exception:
            return self.failed()

    def start(self, _request: Request, session: Any, form: dict[str, str]) -> Response:
        try:
            options: dict[str, Any] = {name: form[name] for name in ("label", "historical_start", "target_profile")
                                       if name in form}
            options["enabled"] = form.get("enabled") == "yes"
            if "target_profile" in options:
                options["target_profile"] = int(options["target_profile"])
            url = self.runtime.start_mailbox("web:" + session.id, form["provider"], int(form["mailbox"]),
                int(form["version"]), form["revision"], form["key"], form["username"].strip(), options)
            destination = urlsplit(url)
            if not url.startswith(BASE + "/ordner?") and (destination.scheme != "https" or destination.netloc not in {
                    "accounts.google.com", "login.microsoftonline.com"}):
                raise ValueError("Ungültige Anbieteradresse")
            return Response(303, headers={"Location": url, "Cache-Control": "no-store"})
        except Exception:
            return self.failed()

    def returned(self, request: Request) -> Response:
        receipt = parse_qs(request.query, max_num_fields=5).get("beleg", [""])[0]
        if not re.fullmatch(r"[A-Za-z0-9_-]{16,200}", receipt):
            return self.page(tr("<h1>Anmeldung abgebrochen</h1><p>Die Anmeldung wurde nicht abgeschlossen.</p>"))
        href = BASE + "/ordner?beleg=" + receipt
        return self.page(tr('<h1>Anmeldung zurückgekehrt</h1><p><a data-oauth-return href="{href}">'
                            'Sicher fortsetzen</a></p>', href=e(href)))

    def complete(self, _request: Request, session: Any, form: dict[str, str]) -> Response:
        try:
            actor = "web:" + session.id
            if "resume" in form:
                operation = self.runtime.engine.operation(form["resume"])
                operation = self.runtime.resume(actor, operation.provider, operation.id)
            else:
                reference = hashlib.sha256(("mailhelp-session:" + session.id).encode()).hexdigest()
                result = self.runtime._client().post("/intern/redeem", {"session": reference,
                                                                      "receipt": form["receipt"]})
                operation = self.runtime.engine.operation(result["job"])
                operation = self.runtime._adopt_reply(actor, operation.provider, result)
            return Response.redirect(BASE + "/ordner?auftrag=" + operation.id)
        except Exception:
            return self.failed()

    def progress(self, request: Request, session: Any) -> Response:
        try:
            query = parse_qs(request.query, max_num_fields=5)
            csrf = self.site.auth.csrf_token(session.id)
            if "beleg" in query:
                form = post_form(RETURN, csrf, "", msg("Sicher fortsetzen"), receipt=query["beleg"][0])
                return self.page(form.replace('<form ', '<form data-oauth-continue '))
            operation = self.runtime.engine.operation(query["auftrag"][0])
            operation = self.runtime.pending("web:" + session.id, operation.provider, operation.id)
            title = activation_title(operation, "Angemeldet – Postfachordner auswählen")
            body = f'<h1>{e(title)}</h1><p role="status">{e(title)}</p>'
            if operation.status == "needs_target":
                choices = [(name, name) for name, _role in operation.prepared["choices"]]
                controls = (select("inbox", msg("Posteingang"), "", choices)
                            + select("drafts", msg("Entwurfsordner"), "", choices))
                body += post_form(BASE + "/ordner", csrf, controls, msg("Ordner auswählen"),
                    operation=operation.id, version=self.runtime.setup.state().version)
            elif operation.error or operation.actor != "web:" + session.id:
                body += post_form(RETURN, csrf, "", msg("Sicher fortsetzen"), resume=operation.id)
            body += f'<p><a href="{e(self.back)}">{e(tr("Zur Einrichtung"))}</a></p>'
            pending = operation.status not in {"active", "needs_target", "failed", "superseded"}
            return self.page(body, refresh=1 if pending and not operation.error else None)
        except Exception:
            return self.failed()

    def choose(self, _request: Request, session: Any, form: dict[str, str]) -> Response:
        try:
            operation = self.runtime.choose_folders("web:" + session.id, form["operation"], int(form["version"]),
                form["key"], form["inbox"], form["drafts"])
            return Response.redirect(BASE + "/ordner?auftrag=" + operation.id)
        except Exception:
            return self.failed()
