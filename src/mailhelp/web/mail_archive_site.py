"""Search over stored mails and the stored analysis of one mail."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from .. import state_names
from ..domain.mail import MailState
from ..i18n import heading, msg, stored, tr
from ..persistence.archive import AnalysisSnapshot, HistorySnapshot
from ..persistence.storage import CorruptState
from ..review.consistency import hints
from ..review.error_reporting import error_report, retry_pending
from ..review.explanation import explain
from ..review.queries import ArchiveQuery
from .actions import failure_forms, result_kind
from .archive_pages import analysis_section, mail_list_page, processing_path_section, revisions_list
from .attempts import timeline
from .auth import WebSession
from .failure_batch import batch_links, group_panel
from .failure_selection import parse
from .http import Request, Response
from .pages import e, layout, notice
from .recovery_notice import recovery_notices

if TYPE_CHECKING:
    from .archive_site import ArchiveSite


_IDS = re.compile(r"^(?:[a-f0-9]{24}(?:,[a-f0-9]{24}){0,199})?$")


def _batch_result(parameters: dict[str, str], subjects: dict[str, str]) -> str:
    """7.3.3: how many mails a batch action queued; 9.10.7: each mail not queued is named with its reason."""
    queued, total = parameters.pop("eingereiht", ""), parameters.pop("von", "")
    changed, full = parameters.pop("geaendert", ""), parameters.pop("voll", "")
    if not (queued.isdigit() and total.isdigit() and _IDS.match(changed) and _IDS.match(full)):
        return ""
    changed_ids, full_ids = [item for item in changed.split(",") if item], [item for item in full.split(",") if item]
    repeated = int(total) - int(queued) - len(changed_ids) - len(full_ids)
    text = tr("{p0} Mails eingereiht.", p0=f"{queued}")
    if repeated > 0:
        text += " " + tr("{count} waren bereits eingereiht.", count=repeated)
    parts = [notice(text, "ok" if not (changed_ids or full_ids) else "info")]
    for ids, reason, kind in (
            (changed_ids, msg("Übersprungen, weil inzwischen geändert oder verarbeitet:"), "info"),
            (full_ids, msg("Nicht eingereiht, weil die Warteschlange voll ist – bitte später erneut versuchen:"),
             "warn")):
        if ids:
            names = ", ".join(f"„{subjects.get(mail_id, mail_id)}“" for mail_id in ids)
            parts.append(notice(f"{tr(reason)} {names}", kind))
    return "".join(parts)


class MailArchiveSite:
    def __init__(self, archive: ArchiveSite) -> None:
        self.archive, self.site = archive, archive.site
        self.site.app.route("GET", "/mails", self.site.signed_in(self.mails))

    def mails(self, request: Request, session: WebSession) -> Response:
        queries = self.archive.queries
        try:
            parameters, picked, mark = self.archive.selection_parameters(request)
            chosen = parse(picked)
            if chosen is None:
                raise ValueError("Ungültige Auswahl")
            subjects = {item["id"]: item["subject"] for item in queries.items()} if "von" in parameters else {}
            result = self._result(parameters.pop("ergebnis", ""), session) + _batch_result(parameters, subjects)
            query = ArchiveQuery.model_validate(parameters)
        except ValueError:
            return self.site._reply(request, 422, msg("Ungültige Suche oder Filter."))
        items, total = queries.search(query)
        if mark:  # 9.10.7: "Alle auf dieser Seite markieren" adds every failed mail shown
            chosen += [(item["id"], item["analysis_round"]) for item in items
                       if item["failed"] and item["id"] not in {mail_id for mail_id, _round in chosen}]
        topics = sorted({topic for item in queries.items() for topic in item["topics"]})
        if query.state == "failed":
            result += recovery_notices(self.site.views.store, self.site.clock(), self.site.configured_timezone)
            result += group_panel(queries.failure_groups(), queries.mailboxes, self.site.configured_timezone,
                                  query.gruppe) + batch_links(items, query.gruppe)
        page = mail_list_page(query, items, total, queries.damaged, topics, self.site.configured_timezone,
                              queries.mailboxes, self.site.auth.csrf_token(session.id), result=result,
                              chosen=chosen if query.state == "failed" else None)
        # 9.10.5: the list follows its mails and the page-wide notices, and updates itself in place.
        return Response.html(200, layout(heading("Mails"), page, active="/mails",
                                         fingerprint=self.site.mails_fingerprint(session),
                                         state_url="/api/stand?seite=mails"))

    def _result(self, entry_id: str, session: WebSession) -> str:
        """7.3: the result of this browser's action from the failure list (?ergebnis=<id>)."""
        entry = self.site.commands.get(entry_id) if re.fullmatch(r"[a-f0-9]{32}", entry_id) else None
        if entry is None or entry.result is None or entry.command.actor != f"web:{session.id}":
            return ""
        return notice(entry.result.message, result_kind(entry.result.status))

    def analysis(self, mail_id: str) -> str:
        store = self.site.views.store
        try:
            state = store.peek_model(state_names.mail(mail_id), MailState)
            snapshot = store.peek_model(f"analysis-{mail_id}", AnalysisSnapshot)
            record = snapshot.model_dump(mode="json") if snapshot is not None else {}
        except CorruptState:
            return notice(tr("Analyse beschädigt; bitte Protokolle prüfen."), "error")
        if state is None:
            return ""
        controls = ""
        if state.processing_filed:
            controls = notice(tr("Nicht verarbeitet – bewusst abgelegt."), "info")
        elif state.error is not None:
            controls = tr(
                "<p>Diese Mail hat einen Verarbeitungsfehler; Ursache und Aktionen stehen oben im Fehlerbericht.</p>"
            )
        return controls + analysis_section(mail_id, state, record)

    def failure_card(self, mail_id: str, subject: str, csrf: str, *, operator: bool = False) -> str:
        """7.3.2: cause, advice and actions of a failed mail at the top of its page; the full report
        opens below and can be copied. Works without JavaScript; the list's "Details" opens it as a dialog."""
        try:
            state = self.site.views.store.peek_model(state_names.mail(mail_id), MailState)
        except CorruptState:
            return ""  # the analysis section below names the damaged state
        report = (error_report(state, subject, self.site.configured_timezone, operator=operator)
                  if state is not None else None)
        if state is None or report is None:
            return ""
        facts = [
            (msg("Betroffener Schritt"), stored(report.stage_label)),
            (msg("Fehlerursache"), f"{stored(report.label)}. {stored(report.explanation)}"),
            (msg("Betroffene Funktion"), stored(report.function)),
            (msg("Auswirkung"), stored(report.effect)),
            (msg("Empfehlung"), stored(report.advice)),
            (msg("Wiederholung"), stored(report.retry)),
            (msg("Fehler aufgetreten"), report.occurred),
            (msg("Erster Fehlversuch"), report.first_failed),
            (msg("Letzter Versuch"), report.last_failed),
        ]
        facts += [(msg("Feldpfade"), ", ".join(report.paths))] if report.paths else []
        facts += [(msg("Modellaufrufe"), ", ".join(report.call_ids))] if report.call_ids else []
        rows = "".join(f"<dt>{e(name)}</dt><dd>{e(value)}</dd>" for name, value in facts)
        actions = failure_forms(csrf, state.id, state.analysis_round,
                                retryable=state.can_retry_processing and not retry_pending(state))
        return tr(
            (
                '<section class="card error-card" id="fehlerbericht" '
                'aria-labelledby="fehlerbericht-titel"><h2 '
                'id="fehlerbericht-titel">Verarbeitungsfehler</h2><p>{p0} – '
                "Stufe: {p1}. {p2}</p>{p3}<details "
                'class="error-report"><summary>Fehlerbericht '
                'anzeigen</summary><dl class="facts">{p4}</dl><div '
                'class="report-box"><textarea readonly rows="8" '
                'aria-label="Fehlerbericht als Text">{p5}</textarea><button '
                'class="button small" type="button" data-copy-report>Bericht '
                'kopieren</button><p class="meta" role="status" '
                "data-copy-status></p></div></details></section>"
            ),
            p0=e(stored(report.label)),
            p1=e(stored(report.stage_label)),
            p2=e(stored(report.retry)),
            p3=actions,
            p4=rows,
            p5=e(report.text()),
        )

    def processing_path(self, mail_id: str) -> str:
        """5.1.1: the stored processing path of a mail, explained without a model call."""
        store = self.site.views.store
        try:
            state = store.peek_model(state_names.mail(mail_id), MailState)
            snapshot = store.peek_model(f"analysis-{mail_id}", AnalysisSnapshot)
            history = store.peek_model(f"history-{mail_id}", HistorySnapshot)
        except CorruptState:
            return notice(tr("Verarbeitungsweg beschädigt; bitte Protokolle prüfen."), "error")
        if state is None:
            return ""
        topics = snapshot.topics if snapshot is not None else {}
        return processing_path_section(explain(state), topics, hints(state)) + timeline(history)

    def revisions(self, mail_id: str, proposal_id: str) -> str:
        """Recorded events of one proposal with links to every stored version."""
        rows = sorted((row for row in self.archive.queries.history_of(mail_id)
                       if row["proposal_id"] == proposal_id),
                      key=lambda row: row["at"], reverse=True)
        return revisions_list(mail_id, proposal_id, rows, self.site.configured_timezone)
