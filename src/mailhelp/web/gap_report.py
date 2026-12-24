"""Read the latest complete folder scans for currently active mailboxes."""
from ..config import Settings
from ..i18n import tr
from ..persistence.storage import JsonStore
from .pages import e


def report(settings: Settings, store: JsonStore, problems_only: bool = False) -> str:
    scans = store.peek("folder-inventory", {})
    rows = []
    for box in settings.imap.enabled_mailboxes():
        for folder in box.folders:
            scan = scans.get(str(box.id), {}).get(folder)
            if not scan or problems_only and not scan.get("missing"):
                continue
            detail = tr("Prüfung unvollständig")
            if "missing" in scan:
                detail = tr("Verarbeitet {a} · ausstehend {b} · ausgeschlossen {c} · Lücken {d}",
                            a=scan["processed"], b=scan["waiting"], c=scan["excluded"], d=len(scan["missing"]))
                if scan["missing"]:
                    detail += f' · UIDVALIDITY {scan["generation"]} · UID ' + ", ".join(map(str, scan["missing"]))
            rows.append(f'<li>{e(box.label)} · {e(folder)} · {e(scan["checked"])} · {e(detail)}</li>')
    if not rows:
        return ""
    return ("<h2>" + e(tr("Verarbeitungslücken")) + "</h2><ul>" + "".join(rows)
            + '</ul><a href="/einstellungen/verbindungen#postfaecher">' + e(tr("Postfächer")) + "</a>")
