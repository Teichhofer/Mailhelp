"""Explicit confirmation of the displayed counter-change."""
from typing import Any

from ..domain.proposal import Proposal, ProposalStatus
from ..i18n import tr
from ..review.correction import offer
from ..review.views import ReviewViews
from .forms import post_form
from .pages import e


def _value(value: Any) -> str:
    if isinstance(value, dict):
        value = (value.get("dateTime") or value.get("date") or "").replace("T", " ")
    return e(str(value or "–"))


def panel(views: ReviewViews, proposal: Proposal | None, csrf: str) -> str:
    if (proposal is None or proposal.status != ProposalStatus.CREATED or not proposal.target_event_id
            or views.test_mode):
        return ""
    data = offer(views.store, proposal, views.removal_window_minutes())
    if not data:
        provider = proposal.target_provider or proposal.target
        reason = (tr("Löschung in Mailhelp nicht wiederherstellbar. Bitte beim Anbieter prüfen.")
                  if proposal.is_cancellation else tr("Keine sichere Rücknahme verfügbar. Bitte beim Anbieter prüfen."))
        return f"<p>{e(provider)} · {e(reason)}</p>"
    labels = {"start": tr("Beginn"), "end": tr("Ende"), "location": tr("Ort"), "description": tr("Beschreibung")}
    rows = []
    for field, value in data["before"].items():
        old, new = _value(value), _value(data["after"][field])
        rows.append(f"<tr><th>{e(labels[field])}</th><td>{old}</td><td>{new}</td><td>{old}</td></tr>")
    headings = [tr("Feld"), tr("Vorher"), tr("Zuletzt geprüft"), tr("Korrektur")]
    table = ('<div style="overflow:auto"><table><thead><tr>' + "".join(f"<th>{e(h)}</th>" for h in headings)
             + "</tr></thead><tbody>" + "".join(rows) + "</tbody></table></div>")
    action = tr("Rücknahme prüfen") if data.get("sent") else tr("Diese Korrektur bestätigen")
    form = post_form("/aktion", csrf, table, action, kind="undo_change", mail_id=proposal.source_mail_id,
                     proposal_id=proposal.id, version=proposal.version, correction=data["digest"])
    return "<details><summary>" + e(tr("Terminänderung zurücknehmen")) + "</summary>" + form + "</details>"
