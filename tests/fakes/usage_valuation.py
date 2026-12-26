"""A synthetic point valuation for ledger tests."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta
from decimal import Decimal

from mailhelp.usage.points import Valuation

START = datetime(2026, 12, 1, 8, tzinfo=UTC)


def valuation(rate: str = "1.25", markup: str = "25", revision: int = 1) -> Valuation:
    return Valuation(revision=revision, usd_per_eur=Decimal(rate), markup_percent=Decimal(markup),
                     valid_from=START - timedelta(days=1), actor="operator-cli")
