"""Read the existing usage journal and retained reuse records, with live mail permissions."""
from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from ..i18n import msg, tr
from ..persistence.archive import HistorySnapshot
from ..support.disclosure import KINDS
from .pages import e

if TYPE_CHECKING:
    from .site import MailhelpSite

STATUS = {"requested": msg("Extern angefragt"), "local": msg("Lokal verarbeitet"),
          "confirmed": msg("Antwort bestätigt"), "unknown": msg("Empfang unklar"),
          "reuse": msg("Ergebnis übernommen")}
UNKNOWN = msg("Nicht erfasst")
# 10.10.3: why the simple or the demanding route was chosen (analysis_validation.difficulty).
ROUTE_REASONS = {"simple": msg("einfache Mail"), "conflict": msg("Widerspruch im Text"),
                 "uncertain": msg("unsichere Angabe"), "attachment": msg("Anhang"), "long": msg("langer Text")}


def evidence(site: MailhelpSite, mails: set[str]) -> tuple[list[dict[str, Any]], int]:
    recorder = site.archive.metrics
    records, missing = recorder.disclosures() if recorder else ([], 1)
    rows = []
    for record in records:
        source = record.get("mail_id")
        if source and source not in mails:
            continue
        rows.append({**{k: record[k] for k in ("started_at", "stage", "backend", "model")},
                     "route_reason": record.get("route_reason"), "mail_id": source, "transfer": record.get("transfer"),
                     "data_types": [key for key in record.get("data_types") or [] if key in KINDS]})
    for source in sorted(mails):
        history = site.views.store.peek_model("history-" + source, HistorySnapshot, HistorySnapshot())
        for attempt in history.attempts:
            for stage in attempt.stages:
                for call in stage.calls:
                    step, separator, rest = call.partition(" · reuse · ")
                    if separator:
                        rows.append({"started_at": datetime.fromtimestamp(stage.started_wall, UTC).isoformat(),
                                     "stage": step, "backend": "Mailhelp", "model": "—", "mail_id": source,
                                     "transfer": "reuse", "data_types": [k for k in rest.split(", ") if k in KINDS]})
    return sorted(rows, key=lambda row: row["started_at"], reverse=True), missing


def overview(site: MailhelpSite) -> str:
    rows, _ = evidence(site, set(site.documents.permitted()))
    body = (f'<section class="card"><h2>{e(tr("KI-Anfragen und Datenarten"))}</h2>'
            f'<p>{e(tr("KI-Nachweise fehlen möglicherweise für frühere Aufrufe."))}</p>')
    for row in rows:
        source = row["mail_id"]
        link = f'<a class="button" href="/mail/{e(source)}">{e(tr("Zur Quellmail"))}</a>' if source else ""
        types = ", ".join(tr(KINDS[key]) for key in row["data_types"]) or tr(UNKNOWN)
        if row.get("route_reason"):
            types += " · " + tr("Modellwahl") + " · " + e(tr(ROUTE_REASONS.get(row["route_reason"], UNKNOWN)))
        status = tr(STATUS.get(row["transfer"], UNKNOWN))
        body += (f'<details><summary>{e(row["started_at"])} · {e(row["stage"])} · {e(status)}</summary>'
                 f'<p>{e(row["backend"])} · {e(row["model"])}</p><p>{e(types)}</p>{link}</details>')
    return body + "</section>"
