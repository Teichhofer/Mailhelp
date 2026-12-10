"""Dedicated routes with unchanged authentication and response contracts."""

from __future__ import annotations

from typing import Protocol
from urllib.parse import parse_qs

from ..config import WebSettings
from ..i18n import tr
from ..runtime.web_password import WebPassword
from .auth import PairingLimited, PairingRefused, WebAuth, WebSession, device_name
from .http import Request, Response
from .http import cookie as cookie
from .pages import devices_page, e, error_page, layout, login_page
from .server import EventLogger

SESSION_COOKIE = "mh_session"
PAIR_COOKIE = "mh_pair"
PAIR_COOKIE_SECONDS = 15 * 60


class LoginHost(Protocol):
    auth: WebAuth
    settings: WebSettings
    logger: EventLogger
    configured_timezone: str
    def _form(self, request: Request) -> dict[str, str] | Response: ...
    def _forbidden(self) -> Response: ...


class LoginSite:
    def __init__(self, site: LoginHost) -> None:
        self.site = site

    def _cookie(self, request: Request, name: str, value: str, max_age: int) -> str:
        return cookie(request, name, value, max_age)

    def _signed_out(self, request: Request, location: str = "/anmelden") -> Response:
        response = Response.redirect(location)
        response.cookies.append(self._cookie(request, SESSION_COOKIE, "", 0))
        return response

    def _pairing_form(self, request: Request) -> tuple[str, dict[str, str]] | Response:
        nonce = request.cookies().get(PAIR_COOKIE)
        if not nonce:
            return Response.redirect("/anmelden")
        form = self.site._form(request)
        if isinstance(form, Response):
            return form
        if not self.site.auth.csrf_valid(f"pair:{nonce}", form.get("csrf")):
            self.site.logger.event("WARNING", "web", "csrf_rejected", path=request.path)
            return self.site._forbidden()
        return nonce, form

    def login(self, request: Request) -> Response:
        if self.site.auth.authenticate(request.cookies().get(SESSION_COOKIE)) is not None:
            return Response.redirect("/")
        nonce = request.cookies().get(PAIR_COOKIE)
        response = Response.html(200, "")
        if not nonce:
            nonce = self.site.auth.new_browser_nonce()
            response.cookies.append(self._cookie(request, PAIR_COOKIE, nonce, PAIR_COOKIE_SECONDS))
        response.body = login_page(self.site.auth.csrf_token(f"pair:{nonce}"),
                                   self.site.auth.code_requested(nonce),
                                   code=link_code(request.query), channel=self.site.auth.channel,
                                   password_available=bool(WebPassword(self.site.auth.store).state().digest),
                                   customer_mode=self.site.auth.customer_mode).encode("utf-8")
        return response

    def password(self, request: Request) -> Response:
        checked = self._pairing_form(request)
        if isinstance(checked, Response):
            return checked
        _, form = checked
        try:
            token = self.site.auth.password_login(form.get("password", ""),
                                                 device_name(request.header("user-agent")))
        except (PairingLimited, PairingRefused):
            return Response.html(429, error_page(
                tr("Anmeldung fehlgeschlagen"),
                tr("Passwort prüfen oder einen Code verwenden. Nach mehreren Fehlversuchen später erneut versuchen."),
                signed_in=False))
        response = Response.redirect("/")
        response.cookies.append(self._cookie(request, SESSION_COOKIE, token,
                                             self.site.settings.session_days * 86400))
        return response

    def password_settings(self, _request: Request, session: WebSession) -> Response:
        state = WebPassword(self.site.auth.store).state()
        body = tr(
            (
                '<h1>Web-Passwort ändern</h1><p>Alternativ bleiben Terminal- und Telegram-Codes verfügbar. '
                'Am Host setzt mailhelp --reset-web-password das Passwort zurück und meldet alle Geräte ab.</p>'
                '<form method="post" action="/einstellungen/web-passwort" class="stack">'
                '<input type="hidden" name="csrf" value="{p0}">'
                '<input type="hidden" name="version" value="{p1}">'
                '<label for="new-password">Neues Passwort (mindestens 12 Zeichen)</label>'
                '<input id="new-password" type="password" name="password" minlength="12" maxlength="1024" '
                'autocomplete="new-password" required><button type="submit">Passwort speichern</button></form>'
            ),
            p0=e(self.site.auth.csrf_token(session.id)),
            p1=state.version,
        )
        return Response.html(200, layout(tr("Web-Passwort"), body))

    def save_password(self, _request: Request, session: WebSession, form: dict[str, str]) -> Response:
        try:
            WebPassword(self.site.auth.store).set(form.get("password", ""), int(form.get("version", "-1")),
                                                 lambda: self.site.auth.active(session.id))
        except (ValueError, PermissionError):
            return Response.html(409, error_page(
                tr("Passwort nicht gespeichert"),
                tr("Mindestens 12 Zeichen verwenden und bei einem Versionskonflikt die Seite neu laden.")))
        return Response.redirect("/einstellungen/web-passwort")

    def request_code(self, request: Request) -> Response:
        checked = self._pairing_form(request)
        if isinstance(checked, Response):
            return checked
        nonce, _ = checked
        if self.site.auth.channel == "console":
            return Response.html(200, error_page(
                tr("Lokalen Code anfordern"),
                tr("Am Host mailhelp --pair starten; in Docker docker compose exec "
                   "mailhelp mailhelp --pair --config-directory /config. Einmalcode anschließend hier eingeben."),
                signed_in=False))
        try:
            self.site.auth.request_code(nonce, device_name(request.header("user-agent")))
        except PairingLimited as exc:
            self.site.logger.event("WARNING", "web", "pairing_limited", step="request")
            return Response.html(429, error_page(tr("Bitte später erneut versuchen"), str(exc),
                                                 signed_in=False))
        except Exception as exc:
            self.site.logger.event("ERROR", "web", "pairing_code_not_sent", error_class=type(exc).__name__)
            return Response.html(503, error_page(
                tr("Code nicht gesendet"),
                tr("Der Code konnte nicht über Telegram gesendet werden. Bitte später erneut versuchen."),
                signed_in=False))
        self.site.logger.event("INFO", "web", "pairing_code_requested")
        return Response.redirect("/anmelden")

    def pair(self, request: Request) -> Response:
        checked = self._pairing_form(request)
        if isinstance(checked, Response):
            return checked
        nonce, form = checked
        device = device_name(request.header("user-agent"), form.get("geraet"))
        try:
            token = self.site.auth.redeem(nonce, form.get("code", ""), device)
        except PairingLimited as exc:
            self.site.logger.event("WARNING", "web", "pairing_limited", step="redeem")
            return Response.html(429, error_page(tr("Bitte später erneut versuchen"), str(exc),
                                                 signed_in=False))
        except PairingRefused as exc:
            self.site.logger.event("WARNING", "web", "pairing_refused")
            # Shown again with the error; a normal page, not a failed request.
            return Response.html(200, login_page(self.site.auth.csrf_token(f"pair:{nonce}"),
                                                 self.site.auth.code_requested(nonce), str(exc),
                                                 channel=self.site.auth.channel,
                                                 customer_mode=self.site.auth.customer_mode))
        self.site.logger.event("INFO", "web", "device_paired")
        response = Response.redirect("/")
        response.cookies.append(self._cookie(request, SESSION_COOKIE, token,
                                             self.site.settings.session_days * 86400))
        response.cookies.append(self._cookie(request, PAIR_COOKIE, "", 0))
        return response

    def logout(self, request: Request, session: WebSession, _form: dict[str, str]) -> Response:
        self.site.auth.revoke(session.id)
        self.site.logger.event("INFO", "web", "session_revoked", scope="current")
        return self._signed_out(request)

    def devices(self, request: Request, session: WebSession) -> Response:
        page = devices_page(
            self.site.auth.sessions(session), session, self.site.auth.csrf_token(session.id),
            self.site.configured_timezone)
        if self.site.auth.customer_mode and self.site.auth.is_operator(session):
            page = page.replace('</main>', '<p><a href="/einstellungen/kundeneinladungen">' +
                                tr("Kundeneinladungen") + '</a></p></main>')
        return Response.html(200, page)

    def revoke(self, request: Request, session: WebSession, _form: dict[str, str],
               session_id: str) -> Response:
        if not self.site.auth.revoke(session_id, session):
            # 8.7: a customer cannot end an operator session (nor an unknown one); nothing is revealed.
            return Response.redirect("/geraete")
        self.site.logger.event("INFO", "web", "session_revoked", scope="single")
        if session_id == session.id:
            return self._signed_out(request)
        return Response.redirect("/geraete")

    def revoke_all(self, request: Request, session: WebSession, _form: dict[str, str]) -> Response:
        self.site.auth.revoke_all(customers_only=not self.site.auth.is_operator(session))
        self.site.logger.event("INFO", "web", "session_revoked", scope="all")
        return self._signed_out(request)


def link_code(query: str) -> str:
    """The code from a /web link (only digits, exactly 4), else empty."""
    try:
        value = parse_qs(query, max_num_fields=5).get("code", [""])[0]
    except ValueError:
        return ""
    return value if value.isascii() and value.isdigit() and len(value) == 4 else ""
