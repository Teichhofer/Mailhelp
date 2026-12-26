"""Read-only estimates against real calls of the same account, step and period."""

from collections import Counter, defaultdict
from collections.abc import Callable
from datetime import datetime
from decimal import Decimal
from statistics import median
from typing import TYPE_CHECKING, Any

from ..domain.mail import MailState
from ..formatting import duration_text, format_datetime_local
from ..i18n import Locale, current, tr
from ..persistence.archive import HistorySnapshot
from ..review.view_models import STAGE_LABELS
from ..state_names import mail
from ..support.stage_metrics import is_operation
from ..usage.ledger import Attempt, Purpose
from ..usage.points import CostStatus, display, total
from .pages import e
from .prefilter_stats import category

if TYPE_CHECKING:
    from .site import MailhelpSite


def _points(value: Decimal) -> str:
    return display(value, english=current() is Locale.EN)


def savings(
    site: "MailhelpSite",
    attempts: list[Attempt],
    start: datetime,
    end: datetime,
    operator: bool,
    name: Callable[[str], str] = str,
) -> str:
    allowed = site.documents.permitted()
    counts = avoided(site, allowed, start, end)
    if not counts:
        return ""
    points: dict[tuple[str, str], list[Decimal]] = defaultdict(list)
    costs: dict[tuple[str, str], list[Decimal]] = defaultdict(list)
    tokens: dict[tuple[str, str], list[float]] = defaultdict(list)
    for entry in attempts:
        b = entry.begun
        if b.purpose == Purpose.CUSTOMER and b.mail_id in allowed and start <= b.at < end:
            key = allowed[b.mail_id]["account"], b.stage
            if entry.settled and entry.settled.status != CostStatus.NOT_SENT:
                if entry.points is not None:
                    points[key].append(entry.points)
                if entry.settled.cost_usd is not None:
                    costs[key].append(entry.settled.cost_usd)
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
        line = f"{e(label)} · {e(name(step))} · {tr('Vorfilter')} {count['filter']} · "
        line += f"{tr('Wiederverwendet')} {count['reuse']}"
        saved = count.total()
        estimates = [
            (_points(median(points[key]) * saved) if points[key] else f"— {tr('Punkte')}", len(points[key])),
            (f"{median(tokens[key]) * saved:.0f} Tokens" if tokens[key] else "— Tokens", len(tokens[key])),
        ]
        if operator:
            usd = f"{median(costs[key]) * saved:.4f} USD" if costs[key] else "— USD"
            estimates.append((usd, len(costs[key])))
        line += "".join(f" · {value} (n={size})" for value, size in estimates)
        body += f"<p>{line}</p>"
    return f'<section class="card">{body}</section>'


def warning(
    attempts: list[Attempt], today: datetime, limit: float | None, name: Callable[[str], str] = str
) -> str:
    """One reproducible notice per day. A partial baseline never triggers the relative rule."""
    values: dict[int, Decimal] = defaultdict(Decimal)
    calls: Counter[int] = Counter()
    revisions: dict[int, set[int]] = defaultdict(set)
    steps: dict[str, Decimal] = defaultdict(Decimal)
    for entry in attempts:
        b = entry.begun
        day = (today.date() - b.at.astimezone(today.tzinfo).date()).days
        if b.purpose != Purpose.CUSTOMER or day not in range(8) or entry.points is None:
            continue
        values[day] = total([values[day], entry.points])
        calls[day] += 1
        revisions[day].add(b.valuation.revision)
        if not day:
            step = name(b.stage)
            steps[step] = total([steps[step], entry.points])
    baseline = median(values[i] for i in range(1, 8)) if len(values) == 8 else Decimal(0)
    if not ((limit and values[0] >= limit) or (baseline and values[0] >= baseline * 2)):
        return ""
    body = (
        f"{tr('Hoher Tagesverbrauch')} · {today.date()} · {_points(values[0])} · {calls[0]} {tr('Aufrufe')}"
    )
    if limit:
        body += f" · {tr('Warnschwelle')} {_points(Decimal(str(limit)))}"
    if baseline:
        body += (
            f" · {tr('Median der sieben Vortage')} {_points(baseline)} · "
            f"{median(calls[i] for i in range(1, 8))} {tr('Aufrufe')}"
        )
        if revisions[0] != set.union(*(revisions[i] for i in range(1, 8))):
            body += " · " + tr("Punktebewertung geändert")
    return f'<p role="status">{body} · {e(", ".join(sorted(steps, key=lambda step: -steps[step])))}</p>'


def slow_steps(records: list[dict[str, Any]], allowed: set[str], zone: str) -> list[str]:
    groups: dict[tuple[str, str], list[tuple[str, float]]] = defaultdict(list)
    for row in sorted(records, key=lambda r: r["started_at"]):
        stage = row["stage"]
        if stage == "total" or row["outcome"] != "completed" or (row["mail_id"] and row["mail_id"] not in allowed):
            continue
        if is_operation(stage):
            groups[stage.partition(".")[0], stage].append((row["started_at"], row["duration_ms"]))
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
            # Large messages and files form their own group: they are compared only with each other.
            detail = tr("ab 1 MB") if step.endswith(".large") else ""
            if step in STAGE_LABELS:
                detail = tr(STAGE_LABELS[step])
            first, last = (format_datetime_local(datetime.fromisoformat(samples[n][0]), zone) for n in (-3, -1))
            least, usual = (
                duration_text(ms / 1000, precise=True) for ms in (min(ms for _, ms in samples[-3:]), base)
            )
            notices.append(
                f'<p class="card">{tr("Drei langsame Fälle in Folge")} · {labels[kind]}'
                f"{f' ({e(detail)})' if detail else ''} · {e(first)} – {e(last)} · "
                f"{e(tr('mindestens {least}, sonst üblich {usual}', least=least, usual=usual))}</p>"
            )
    return notices


def avoided(
    site: "MailhelpSite", allowed: dict[str, dict[str, Any]], start: datetime, end: datetime
) -> dict[tuple[str, str], Counter[str]]:
    counts: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    store = site.views.store
    for mid, item in allowed.items():
        # Nothing of a mail happened after its last change: older mails need no reading.
        if datetime.fromisoformat(item["updated"]) < start:
            continue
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
