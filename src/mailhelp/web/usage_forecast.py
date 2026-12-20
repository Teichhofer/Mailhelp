"""Local calendar month, using only customer attempts and completed days for the daily rates."""
from __future__ import annotations

from calendar import monthrange
from datetime import datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from ..i18n import tr
from ..usage.ledger import Attempt, Purpose
from ..usage.points import CostStatus, display, total
from .pages import e


def forecast(attempts: list[Attempt], now: datetime, zone: ZoneInfo, operator: bool, english: bool) -> str:
    today = now.date()
    first = today.replace(day=1)
    remaining = monthrange(today.year, today.month)[1] - today.day
    points = [Decimal(0)] * today.day
    costs = points.copy()
    revisions: set[int] = set()
    started = today
    incomplete = known = False
    for attempt in attempts:
        day = attempt.begun.at.astimezone(zone).date()
        if attempt.begun.purpose != Purpose.CUSTOMER or attempt.begun.at > now:
            continue
        started = min(started, day)
        if day < first:
            continue
        revisions.add(attempt.begun.valuation.revision)
        if attempt.settled is not None and attempt.settled.status == CostStatus.NOT_SENT:
            continue
        if attempt.points is None:
            incomplete = True
            continue
        known |= day < today
        points[day.day - 1] += attempt.points
        assert attempt.settled is not None and attempt.settled.cost_usd is not None
        costs[day.day - 1] += attempt.settled.cost_usd

    start = max(started, first).day - 1

    def project(values: list[Decimal], money: bool) -> str:
        daily = values[start:-1]
        actual = total(values)
        rates = (total(daily) / len(daily), min(daily), max(daily))
        estimate, low, high = (actual + rate * remaining for rate in rates)
        if money:
            return f"{actual:.4f} USD → {estimate:.4f} USD ({low:.4f}–{high:.4f} USD)"
        return e(display(estimate, english=english)) + " (" + e(display(low, english=english)) + " – " + e(
            display(high, english=english)) + ")"

    lines = [tr("Monatsprognose")]
    if known:
        lines.append(tr("Verbleibende Tage nach heute: {days}", days=remaining))
        lines.append(project(points, False))
        if operator:
            lines.append(tr("Anbieterkosten bisher und erwartet") + " · " + project(costs, True))
        lines.append(tr("Basis: Tagesmittel und Spanne bisheriger ganzer Tage."))
    else:
        lines.append(tr("Noch kein abgeschlossener Tag mit bewertetem Verbrauch."))
    if incomplete or started > first:
        lines.append(tr("Daten unvollständig. Nur bekannte Werte berücksichtigt."))
    if len(revisions) > 1:
        lines.append(tr("Bewertung im laufenden Monat geändert."))
    return '<section class="card"><h2>' + lines[0] + "</h2><p>" + "</p><p>".join(lines[1:]) + "</p></section>"
