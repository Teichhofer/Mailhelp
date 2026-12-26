"""Read-only estimates against real calls of the same account, step and period."""

from collections import Counter, defaultdict
from datetime import datetime
from statistics import median
from typing import TYPE_CHECKING, Any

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
    counts = avoided(site, allowed, start, end)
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
    body = tr(
        "Vermiedene Aufrufe im Zeitraum. Schätzung anhand des Medians je Postfach und Schritt. "
        "Ohne Vergleichswert bleibt die Schätzung offen."
    )
    for key, count in sorted(counts.items()):
        account, step = key
        label = accounts.get(account, (0, account))[1]
        line = (
            f"{e(label)} · {e(step)} · {tr('Vorfilter')} {count['filter']} · {tr('Wiederverwendet')} {count['reuse']}"
        )
        for unit, samples in [(tr("Punkte"), points[key]), ("Tokens", tokens[key]), ("USD", costs[key])]:
            if operator or unit != "USD":
                estimate = f"{median(samples) * count.total():.4g}" if samples else "—"
                line += f" · {unit} {estimate} (n={len(samples)})"
        body += f"<p>{line}</p>"
    return f'<section class="card">{body}</section>'


def warning(attempts: list[Attempt], today: datetime, limit: float | None) -> str:
    """One reproducible notice per day. A partial baseline never triggers the relative rule."""
    values: Counter[int] = Counter()
    calls: Counter[int] = Counter()
    revisions: dict[int, set[int]] = defaultdict(set)
    steps: Counter[str] = Counter()
    for entry in attempts:
        b = entry.begun
        day = (today.date() - b.at.astimezone(today.tzinfo).date()).days
        if b.purpose != Purpose.CUSTOMER or day not in range(8) or entry.points is None:
            continue
        values[day] += float(entry.points)
        calls[day] += 1
        revisions[day].add(b.valuation.revision)
        if not day:
            steps[b.stage] += float(entry.points)
    baseline = median(values[i] for i in range(1, 8)) if len(values) == 8 else 0
    if not ((limit and values[0] >= limit) or (baseline and values[0] >= baseline * 2)):
        return ""
    body = (
        f"{tr('Hoher Tagesverbrauch')} · {today.date()} · {values[0]:.4g} {tr('Punkte')} · {calls[0]} {tr('Aufrufe')}"
    )
    if limit:
        body += f" · {tr('Warnschwelle')} {limit:g}"
    if baseline:
        body += (
            f" · {tr('Median der sieben Vortage')} {baseline:.4g} {tr('Punkte')} · "
            f"{median(calls[i] for i in range(1, 8))} {tr('Aufrufe')}"
        )
        if revisions[0] != set.union(*(revisions[i] for i in range(1, 8))):
            body += " · " + tr("Punktebewertung geändert")
    return f'<p role="status">{body} · {e(", ".join(steps))}</p>'


def slow_steps(records: list[dict[str, Any]], allowed: set[str]) -> list[str]:
    groups: dict[tuple[str, str], list[tuple[str, float]]] = defaultdict(list)
    for row in sorted(records, key=lambda r: r["started_at"]):
        stage = row["stage"]
        if stage == "total" or row["outcome"] != "completed" or (row["mail_id"] and row["mail_id"] not in allowed):
            continue
        category = stage.partition(".")[0]
        if category in {"provider_check", "fetch", "queue"}:
            groups[category, stage].append((row["started_at"], row["duration_ms"]))
        for key, duration in (("ai", row["llm_ms"]), ("attachments", row["parts"].get("anhaenge"))):
            if duration:
                groups[key, stage].append((row["started_at"], duration))
    labels = {
        "ai": tr("KI-Verarbeitung"),
        "attachments": tr("Anhangsextraktion"),
        "provider_check": tr("Anbieterabgleich"),
        "fetch": tr("Mailabruf"),
        "queue": tr("Warteschlange"),
    }
    notices = []
    for (kind, step), samples in groups.items():
        if len(samples) < 11:
            continue
        base = median(ms for _, ms in samples[-23:-3])
        if min(ms for _, ms in samples[-3:]) >= max(1000, base * 2):
            notices.append(
                f'<p class="card">{tr("Drei langsame Fälle in Folge")} · {labels[kind]} '
                f"({e(step)}) · {e(samples[-3][0])} – {e(samples[-1][0])} · "
                f"{min(ms for _, ms in samples[-3:]):.0f} ms / {base:.0f} ms</p>"
            )
    return notices


def avoided(
    site: "MailhelpSite", allowed: dict[str, dict[str, Any]], start: datetime, end: datetime
) -> dict[tuple[str, str], Counter[str]]:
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
    return counts
