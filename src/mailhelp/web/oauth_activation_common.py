"""Shared HTML, redirect and receipt helpers for hosted OAuth activation sites (Planung 9.1)."""
from __future__ import annotations

import re
from typing import Any
from urllib.parse import parse_qs, urlsplit

from ..i18n import msg, tr
from ..runtime.failure_reasons import reason_texts
from .forms import post_form
from .http import Request, Response
from .pages import e, layout

RECEIPT_PATTERN = re.compile(r"[A-Za-z0-9_-]{16,200}")


def activation_title(operation: Any, selection: str = "Angemeldet – Ziel auswählen") -> str:
    """One visible state per activation: failed and replaced orders never read as 'activating'."""
    if operation.error:
        return tr("Aktivierung fehlgeschlagen")
    if operation.status == "superseded":
        return tr("Anmeldung abgebrochen")
    if operation.status == "needs_target":
        return tr(selection)
    return tr("Verbunden") if operation.status == "active" else tr("Zugang wird aktiviert")


def failure_notice(operation: Any, engine: Any, operator: bool) -> str:
    """9.4: cause and next step of a failed activation; the operator also sees where it is fixed and the code."""
    if not operation.error:
        return ""
    reason = engine.reason(operation.id) or "unknown"
    cause, steps = reason_texts(reason, "operator" if operator else "customer")
    body = (f'<div class="notice notice-error" data-reason="{e(reason)}">'
            f'<p><strong>{e(tr(cause))}</strong></p>')
    body += "<ul>" + "".join(f"<li>{e(tr(step))}</li>" for step in steps) + "</ul>"
    if operator:
        body += f'<p class="meta">{e(tr("Ursache für den Betreiber: {code}", code=reason))}</p>'
    return body + "</div>"


def oauth_page(body: str, status: int = 200, refresh: int | None = None) -> Response:
    answer = Response.html(status, layout(tr("Konto verbinden"), body, refresh=refresh,
                                          after='<script src="/static/oauth.js" defer></script>'))
    answer.headers.update({"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"})
    return answer


def returned_page(request: Request, progress_path: str) -> Response:
    receipt = parse_qs(request.query, max_num_fields=5).get("beleg", [""])[0]
    if not RECEIPT_PATTERN.fullmatch(receipt):
        return oauth_page(tr("<h1>Anmeldung abgebrochen</h1><p>Die Anmeldung wurde nicht abgeschlossen.</p>"))
    href = progress_path + "?beleg=" + receipt
    return oauth_page(tr('<h1>Anmeldung zurückgekehrt</h1><p><a data-oauth-return href="{href}">'
                         'Sicher fortsetzen</a></p>', href=e(href)))


def receipt_continue_page(callback_path: str, csrf: str, receipt: str) -> Response:
    form = post_form(callback_path, csrf, "", msg("Sicher fortsetzen"), receipt=receipt)
    return oauth_page(form.replace("<form ", "<form data-oauth-continue "))


def validate_redirect_url(url: str, progress_path: str, allowed_hosts: set[str], error_message: str) -> Response:
    parsed = urlsplit(url)
    if not url.startswith(progress_path + "?") and (parsed.scheme != "https" or parsed.netloc not in allowed_hosts):
        raise ValueError(error_message)
    return Response(303, headers={"Location": url, "Cache-Control": "no-store"})


__all__ = ["RECEIPT_PATTERN", "activation_title", "failure_notice", "oauth_page", "receipt_continue_page",
           "returned_page", "validate_redirect_url"]
