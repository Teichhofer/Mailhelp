"""Read-only estimates against real calls of the same account, step and period."""
from collections import Counter, defaultdict
from datetime import datetime
from statistics import median
from typing import TYPE_CHECKING

from ..domain.mail import MailState
from ..i18n import tr
from ..persistence.archive import HistorySnapshot
from ..state_names import mail
from ..usage.ledger import Attempt, Purpose
from ..usage.points import CostStatus
from .pages import e
from .prefilter_stats import category

if TYPE_CHECKING:
    from .site import MailhelpSite


def savings(site: "MailhelpSite", attempts: list[Attempt], start: datetime, end: datetime, operator: bool) -> str:
    allowed = site.documents.permitted()
    counts: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    store = site.views.store
    for mid, item in allowed.items():
        state = store.peek_model(mail(mid), MailState)
        account = item["account"]
        filtered = state and start <= state.created_at < end and category(state)
        if filtered:
            counts[account, "relevance"]["filter"] += 1
        history = store.peek_model("history-" + mid, HistorySnapshot, HistorySnapshot())
        for attempt in history.attempts:
            for stage in attempt.stages:
                if start.timestamp() <= stage.started_wall < end.timestamp():
                    for call in stage.calls:
                        step, replay, _ = call.partition(" · reuse · ")
                        if replay and not (filtered and step == "relevance" and attempt.analysis_round == 1):
                            counts[account, step]["reuse"] += 1
    if not counts:
        return ""
    points: dict[tuple[str, str], list[float]] = defaultdict(list)
    costs: dict[tuple[str, str], list[float]] = defaultdict(list)
    tokens: dict[tuple[str, str], list[int]] = defaultdict(list)
    for entry in attempts:
        b = entry.begun
        if b.purpose == Purpose.CUSTOMER and b.mail_id in allowed and start <= b.at < end:
            key = allowed[b.mail_id]["account"], b.stage
            if entry.settled and entry.settled.status != CostStatus.NOT_SENT:
                if entry.points is not None:
                    points[key].append(float(entry.points))
                if entry.settled.cost_usd is not None:
                    costs[key].append(float(entry.settled.cost_usd))
    metrics = site.archive.metrics
    for record in metrics.records()[0] if metrics else []:
        mid = record["mail_id"]
        if mid in allowed and start <= datetime.fromisoformat(record["started_at"]) < end:
            values = [n for n in record["tokens"].values() if n is not None]
            if values:
                tokens[allowed[mid]["account"], record["stage"]].append(sum(values))
    accounts = site.privacy.accounts() or site.archive.queries.mailboxes
    body = tr("Vermiedene Aufrufe im Zeitraum. Schätzung anhand des Medians je Postfach und Schritt. Ohne Vergleichswert bleibt die Schätzung offen.")
    for key, count in sorted(counts.items()):
        account, step = key
        label = accounts.get(account, (0, account))[1]
        line = f'{e(label)} · {e(step)} · {tr("Vorfilter")} {count["filter"]} · {tr("Wiederverwendet")} {count["reuse"]}'
        for unit, samples in [(tr("Punkte"), points[key]), ("Tokens", tokens[key]), ("USD", costs[key])]:
            if operator or unit != "USD":
                estimate = f"{median(samples) * count.total():.4g}" if samples else "—"
                line += f" · {unit} {estimate} (n={len(samples)})"
        body += f"<p>{line}</p>"
    return f'<section class="card">{body}</section>'
