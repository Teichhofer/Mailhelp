"""One read-only view over the same role-filtered notices and mail groups."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any
from urllib.parse import parse_qs

from ..i18n import tr
from .auth import WebSession
from .banners import digest
from .efficiency import slow_steps
from .failure_batch import group_panel
from .gap_report import report
from .http import Request, Response
from .pages import e, layout, page_head, technical

if TYPE_CHECKING:
    from .site import MailhelpSite


class ProblemSite:
    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        site.app.route("GET", "/probleme", site.signed_in(self.index))

    def unclear(self) -> list[dict[str, Any]]:
        """Mails with an entry whose writing failed or is not proven."""
        return [item for item in self.site.archive.queries.items()
                if {"uncertain", "verifying", "failed"} & set(item["statuses"])]

    def index(self, request: Request, session: WebSession) -> Response:
        site = self.site
        selected = parse_qs(request.query).get("fall", [""])[0]
        queries = site.archive.queries
        parts = []
        show_groups = not selected
        for banner in site.banners(session):
            if selected and selected != digest((banner,)):
                continue
            if banner.id.startswith("failed-mails:"):
                show_groups = True
                continue
            link = (f'<a class="button" href="{e(banner.action_href)}">{e(banner.action_label)}</a>'
                    if banner.action_href else "")
            parts.append(f'<article class="card"><h2>{e(banner.title or tr("Hinweis"))}</h2>'
                         f'<p>{e(banner.text)}</p>{link}</article>')
        if show_groups:
            parts.append(group_panel(queries.failure_groups(), queries.mailboxes, site.configured_timezone))
        if not selected:
            if site.archive.metrics:
                parts.extend(slow_steps(site.archive.metrics.stages.records(), set(site.documents.permitted()),
                                        site.configured_timezone))
            cfg = site.archive.configuration
            if cfg:
                gaps = report(cfg.active, site.views.store, site.configured_timezone, True)
                parts.append(technical(tr("Verarbeitungslücken"), gaps))
            for item in self.unclear():
                parts.append(f'<p><a href="/mail/{e(item["id"])}">' + e(tr("Eintragung prüfen"))
                             + " · " + e(item["subject"]) + "</a></p>")
        title = tr("Problemübersicht")
        body = page_head(title, tr("Einblicke"), tr("Ursachen und nächste Schritte"))
        body += "".join(parts) or "<p>" + e(tr("Keine aktuellen Probleme in dieser Ansicht.")) + "</p>"
        if selected:
            body += '<p><a href="/probleme">' + e(tr("Alle Probleme anzeigen")) + "</a></p>"
        return Response.html(200, layout(title, body, active="/probleme"))
