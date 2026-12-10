"""Sender/date preview and one-PDF download; independent of paid activity reports."""
from __future__ import annotations

import base64
import secrets
import subprocess
from typing import TYPE_CHECKING

from ..i18n import tr
from ..reports.service import PdfReports
from .auth import WebSession
from .http import Request, Response
from .pages import e, layout

if TYPE_CHECKING:
    from .site import MailhelpSite

BASE = "/berichte/absender-pdf"
REPORT = BASE + r"/(?P<report_id>[a-f0-9]{32})"


class PdfReportSite:
    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        self.service = PdfReports(site.auth, site.configured_timezone)
        for method, path, handler in (("GET", BASE, self.new), ("POST", BASE, self.search),
                                      ("GET", REPORT, self.preview), ("POST", REPORT, self.build),
                                      ("GET", REPORT + r"/download.pdf", self.download)):
            site.app.route(method, path, site.signed_in(handler))

    def new(self, _request: Request, session: WebSession) -> Response:
        body = ('<h1>' + tr("E-Mails eines Absenders als PDF") + '</h1><p>' +
                tr("Alle eingebundenen IMAP-Postfächer und Ordner, auch bereits verarbeitete E-Mails. "
                   "Der Stichtag gilt einschließlich ab Mitternacht in {timezone}.",
                   timezone=e(self.site.configured_timezone)) + '</p>' +
                f'<form method="post" class="stack"><input type="hidden" name="csrf" '
                f'value="{e(self.site.auth.csrf_token(session.id))}">'
                f'<input type="hidden" name="key" value="{secrets.token_hex(16)}">'
                f'<label for="sender">{tr("Absenderadresse")}</label>'
                '<input type="email" id="sender" name="sender" maxlength="254" required>'
                f'<label for="since">{tr("Stichtag")}</label><input type="date" id="since" name="since" required>'
                f'<button class="button primary">{tr("E-Mails suchen")}</button></form>')
        return Response.html(200, layout(tr("PDF-Bericht"), body, active="/berichte"))

    def search(self, _request: Request, session: WebSession, form: dict[str, str]) -> Response:
        try:
            snapshot = self.service.search(session.id, form.get("sender", "").strip(), form.get("since", ""),
                                           form.get("key", ""))
        except (ValueError, RuntimeError, PermissionError, OSError, OverflowError):
            return self.failure()
        return Response.redirect(BASE + '/' + snapshot.id)

    def preview(self, _request: Request, session: WebSession, report_id: str) -> Response:
        try:
            snapshot = self.service.load(report_id, session.id)
        except PermissionError:
            return Response.text(404, tr("Bericht nicht vorhanden oder abgelaufen."))
        body = ('<h1>' + tr("PDF-Bericht") + '</h1><p>' + e(snapshot.sender) + ' / ' + e(snapshot.since) + '</p><p>' +
                tr("{mails} E-Mails und {attachments} Anhänge gefunden.",
                   mails=len(snapshot.mails), attachments=snapshot.attachments) + '</p><h2>' +
                tr("Durchsuchte Quellen") + '</h2><ul>' +
                ''.join('<li>' + e(source) + '</li>' for source in snapshot.sources) + '</ul>')
        if snapshot.warnings:
            body += '<p role="alert">' + tr("Unvollständiger Bericht: Folgende Quellen oder Anhänge sind nicht "
                                            "vollständig verfügbar.") + '</p><ul>'
            body += ''.join('<li>' + e(warning) + '</li>' for warning in snapshot.warnings) + '</ul>'
        if snapshot.pdf:
            body += f'<p><a href="{BASE}/{report_id}/download.pdf">{tr("PDF herunterladen")}</a></p>'
        elif snapshot.mails:
            body += (f'<form method="post" class="stack"><input type="hidden" name="csrf" '
                     f'value="{e(self.site.auth.csrf_token(session.id))}">'
                     f'<input type="hidden" name="version" value="{snapshot.version}">'
                     f'<button class="button primary">{tr("PDF-Bericht erstellen")}</button></form>')
        else:
            body += '<p>' + tr("Keine passenden E-Mails gefunden.") + '</p>'
        body += '<p>' + tr("Temporäre Daten und Downloads werden nach {minutes} Minuten gelöscht.",
                          minutes=self.service.settings.retention_minutes) + '</p>'
        return Response.html(200, layout(tr("PDF-Bericht"), body, active="/berichte"))

    def build(self, _request: Request, session: WebSession, form: dict[str, str], report_id: str) -> Response:
        try:
            self.service.build(session.id, report_id, int(form.get("version", "-1")))
        except (ValueError, RuntimeError, PermissionError, OSError, subprocess.SubprocessError):
            return self.failure()
        return Response.redirect(BASE + '/' + report_id)

    def download(self, _request: Request, session: WebSession, report_id: str) -> Response:
        try:
            snapshot = self.service.load(report_id, session.id)
        except PermissionError:
            return Response.text(404, tr("Bericht nicht vorhanden oder abgelaufen."))
        if not snapshot.pdf:
            return self.failure()
        return Response(200, base64.b64decode(snapshot.pdf), "application/pdf",
                        {"Content-Disposition": 'attachment; filename="mailhelp-report.pdf"'})

    @staticmethod
    def failure() -> Response:
        return Response.text(409, tr("Bericht nicht erstellt. Eingaben, Sitzung und Grenzen prüfen; "
                                     "bei laufender Erstellung später erneut versuchen."))
