"""Read the latest complete folder scans for currently active mailboxes."""
from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

from ..config import Settings
from ..formatting import format_datetime_local
from ..i18n import tr
from ..persistence.storage import JsonStore
from .labels import count_text
from .pages import e


def _row(label: str, folder: str, scan: dict[str, Any], zone: str | ZoneInfo) -> str:
    detail = tr("Prüfung unvollständig")
    if "missing" in scan:
        detail = tr("Verarbeitet {a} · ausstehend {b} · ausgeschlossen {c} · Lücken {d}",
                    a=scan["processed"], b=scan["waiting"], c=scan["excluded"], d=len(scan["missing"]))
        if scan["missing"]:
            detail += f' · UIDVALIDITY {scan["generation"]} · UID ' + ", ".join(map(str, scan["missing"]))
    checked = format_datetime_local(datetime.fromisoformat(scan["checked"]), zone)
    return f"<li>{e(label)} · {e(folder)} · {e(checked)} · {e(detail)}</li>"


def report(settings: Settings, store: JsonStore, zone: str | ZoneInfo, problems_only: bool = False) -> str:
    """11.0.5: folders that need a look stay visible; the complete list is folded below them."""
    scans = store.peek("folder-inventory", {})
    rows, gaps, unusual = [], [], []
    for box in settings.imap.enabled_mailboxes():
        for folder in box.folders:
            scan = scans.get(str(box.id), {}).get(folder)
            if not scan:
                continue
            row = _row(box.label, folder, scan, zone)
            rows.append(row)
            if scan.get("missing"):
                gaps.append(row)
            if scan.get("missing") or "missing" not in scan:
                unusual.append(row)
    shown = gaps if problems_only else unusual
    if not rows or problems_only and not gaps:
        return ""
    body = "<h2>" + e(tr("Verarbeitungslücken")) + "</h2>"
    if shown:
        body += "<ul>" + "".join(shown) + "</ul>"
    else:
        body += "<p>" + e(tr("Keine Lücken in {p0}.", p0=count_text(
            len(rows), tr("geprüften Ordner"), tr("geprüften Ordnern")))) + "</p>"
    if not problems_only:
        body += ('<details class="disclosure" id="ordnerpruefung"><summary>' + e(tr("Alle geprüften Ordner anzeigen"))
                 + "</summary><ul>" + "".join(rows) + "</ul></details>")
    return (body + '<p><a class="button" href="/einstellungen/verbindungen#postfaecher">'
            + e(tr("Postfächer")) + "</a></p>")
