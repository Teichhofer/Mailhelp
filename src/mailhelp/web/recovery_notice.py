"""9.9.5 (AP 02): the failure list tells what a recovered connection queued and what waits for review."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from ..formatting import format_datetime_local
from ..i18n import msg, stored, tr
from ..processing.recovery import SHOWN_FOR, load_outcomes, open_items
from ..support.connection_health import OAUTH, WRITERS
from .labels import count_text
from .pages import e

SHOWN = 3


def _label(service: str, number: int | None) -> str:
    name = msg("Postfach") if service == "imap" else stored(WRITERS.get(service) or OAUTH.get(service, service))
    return tr("{p0} (Profil {p1})", p0=name, p1=number) if number is not None and service != "imap" else str(name)


def recovery_notices(store: Any, now: datetime, zone: str) -> str:
    """One notice per recent recovery, or per older one that still leaves mails or proposals open."""
    shown = []
    for outcome in reversed(load_outcomes(store).items):
        mails, proposals = open_items(store, outcome)
        if not (mails or proposals) and outcome.at < now - SHOWN_FOR:
            continue
        text = tr("{p0} ist wieder erreichbar ({p1}).", p0=_label(outcome.service, outcome.number),
                  p1=format_datetime_local(outcome.at, zone))
        if outcome.queued:
            text += " " + tr("{p0} erneut eingereiht.", p0=count_text(len(outcome.queued), msg("Mail"), msg("Mails")))
        if mails or proposals:
            text += " " + tr("Zur Prüfung: {p0}, {p1}.", p0=count_text(len(mails), msg("Mail"), msg("Mails")),
                             p1=count_text(len(proposals), msg("Vorschlag"), msg("Vorschläge")))
        link = tr(' <a href="/abgleich">Vorschläge prüfen</a>') if proposals else ""
        shown.append(f'<p class="notice notice-info" role="status">{e(text)}{link}</p>')
        if len(shown) == SHOWN:
            break
    return "".join(shown)


__all__ = ["recovery_notices"]
