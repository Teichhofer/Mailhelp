"""Operator invitation management and explicit, browser-bound redemption."""
from __future__ import annotations

import secrets
from collections.abc import Callable
from typing import Protocol

from ..i18n import tr
from .app import WebApp
from .auth import PairingLimited, PairingRefused, WebSession, device_name
from .http import Request, Response
from .invitations import CustomerInvitations
from .login_site import PAIR_COOKIE, PAIR_COOKIE_SECONDS, SESSION_COOKIE, LoginHost, LoginSite, cookie
from .pages import e, layout


class InvitationHost(LoginHost, Protocol):
    app: WebApp
    login_pages: LoginSite
    link_base: Callable[[], str]

    def signed_in(self, handler: Callable[..., Response]) -> Callable[..., Response]: ...

MANAGE = "/einstellungen/kundeneinladungen"
REDEEM = "/anmelden/einladung"


class InvitationSite:
    def __init__(self, site: InvitationHost) -> None:
        self.site = site
        self.service = CustomerInvitations(site.auth)
        site.app.route("GET", MANAGE, site.signed_in(self.manage))
        site.app.route("POST", MANAGE, site.signed_in(self.change))
        site.app.route("GET", REDEEM, self.open)
        site.app.route("POST", REDEEM, self.redeem)

    def manage(self, _request: Request, session: WebSession) -> Response:
        if not self.site.auth.customer_mode:
            return Response.text(404, tr("Kundeneinladungen sind nur im Kundenmodus verfügbar."))
        if not self.site.auth.is_operator(session):
            return self.site._forbidden()
        state = self.service.state()
        hidden = (f'<input type="hidden" name="csrf" value="{e(self.site.auth.csrf_token(session.id))}">'
                  f'<input type="hidden" name="version" value="{state.version}">')
        body = '<h1>' + tr("Kundeneinladungen") + '</h1>'
        body += (f'<form method="post" class="stack">{hidden}<input type="hidden" name="key" '
                 f'value="{secrets.token_hex(16)}">'
                 f'<button class="button primary">{tr("Kundeneinladung erstellen")}</button></form><ul>')
        for item in state.items:
            body += f'<li>{e(item.id)} · {e(item.expires_at.isoformat())} · {e(item.status)}'
            if item.status == "pending" and item.expires_at > self.site.auth.clock():
                body += (f'<form method="post" class="stack">{hidden}<input type="hidden" name="key" '
                         f'value="{secrets.token_hex(16)}"><input type="hidden" name="revoke" value="{item.id}">'
                         f'<button class="button">{tr("Einladung widerrufen")}</button></form>')
            body += '</li>'
        return Response.html(200, layout(tr("Kundeneinladungen"), body + '</ul>'))

    def change(self, request: Request, session: WebSession, form: dict[str, str]) -> Response:
        try:
            token = self.service.change(session.id, int(form.get("version", "-1")), form.get("key", ""),
                                        form.get("revoke", ""))
        except PermissionError:
            return self.site._forbidden()
        except (ValueError, PairingLimited):
            return Response.text(409, tr("Einladung nicht geändert. Bitte die Seite neu laden."))
        if token is None:
            return Response.redirect(MANAGE)
        link = self.site.link_base().rstrip('/') + REDEEM + '#token=' + token
        body = ('<h1>' + tr("Kundeneinladung") + '</h1><p>' +
                tr("Dieser Link wird nur einmal angezeigt und gilt 10 Minuten. Über einen vereinbarten Kanal teilen.") +
                f'</p><p><a href="{e(link)}">{e(link)}</a></p>')
        return Response.html(200, layout(tr("Kundeneinladung"), body))

    def open(self, request: Request) -> Response:
        nonce = request.cookies().get(PAIR_COOKIE) or self.site.auth.new_browser_nonce()
        body = ('<h1>' + tr("Mit Einladung anmelden") + '</h1><p>' +
                tr("Die Einladung meldet dieses Gerät als Kunde der Instanz {instance} an.",
                   instance=e(self.site.auth.instance or "")) + '</p>' +
                f'<form method="post" action="{REDEEM}" class="stack"><input type="hidden" name="csrf" '
                f'value="{e(self.site.auth.csrf_token("pair:" + nonce))}">'
                f'<label for="invitation-token">{tr("Einladungscode aus dem Link")}</label>'
                '<input id="invitation-token" name="token" maxlength="128" required>'
                f'<button class="button primary">{tr("Einladung bestätigen und anmelden")}</button></form>'
                '<script src="/static/invitation.js" defer></script>')
        response = Response.html(200, layout(tr("Mit Einladung anmelden"), body, signed_in=False))
        response.cookies.append(cookie(request, PAIR_COOKIE, nonce, PAIR_COOKIE_SECONDS))
        return response

    def redeem(self, request: Request) -> Response:
        checked = self.site.login_pages._pairing_form(request)
        if isinstance(checked, Response):
            return checked
        _, form = checked
        try:
            token = self.service.redeem(form.get("token", ""), device_name(request.header("user-agent")))
        except (PairingRefused, PairingLimited):
            return Response.text(429, tr("Einladung ungültig oder nicht verfügbar. Beim Betreiber einen neuen Link "
                                         "anfordern und nach mehreren Fehlversuchen später erneut versuchen."))
        response = Response.redirect("/")
        response.cookies.append(cookie(request, SESSION_COOKIE, token, self.site.settings.session_days * 86400))
        response.cookies.append(cookie(request, PAIR_COOKIE, "", 0))
        return response
