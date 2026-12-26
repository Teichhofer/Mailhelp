"""Chronology from the retained mail history. Never expose payloads or actors."""
from datetime import UTC, datetime

from ..i18n import msg, stored, tr
from ..persistence.archive import HistorySnapshot
from ..review.views import STAGE_LABELS
from .pages import e
from .stage_page import OUTCOMES

REASONS = {"fetch": msg("Abruf"), "resume": msg("Fortsetzung"), "retry": msg("Wiederholung")}


def timeline(history: HistorySnapshot | None) -> str:
    if not history or not history.attempts or history.removed:
        return '<p class="meta">' + e(tr("Keine gespeicherten Versuchszeiten.")) + "</p>"
    rows = []
    for number, attempt in enumerate(history.attempts, 1):
        for step in attempt.stages:
            at = datetime.fromtimestamp(step.started_wall, UTC).isoformat(timespec="seconds")
            calls = " / ".join(step.calls).replace("· reuse ·", "· " + tr("Wiederverwendet") + " ·")
            label = stored(STAGE_LABELS.get(step.stage, step.stage))
            reason = tr(REASONS.get(attempt.reason, msg("Nicht erfasst")))
            outcome = tr(OUTCOMES.get(step.outcome, msg("Nicht erfasst")))
            rows.append((at, f"{number}. {reason} · {label} · {outcome} · "
                         f"{step.duration_ms:.0f} ms {calls}"))
    for event in history.events:
        rows.append((event.at.astimezone(UTC).isoformat(timespec="seconds"),
                     f"{event.source} · {event.kind} · {event.status} · v{event.version}"))
    lines = "".join(f"<li>{e(at)} · {e(line)}</li>" for at, line in sorted(rows, key=lambda row: row[0]))
    heading = e(tr("Verarbeitung über alle Versuche"))
    return f"<details><summary>{heading}</summary><ol>{lines}</ol></details>"
