"""9.1.31: Hypothesis property tests for state invariants, reminders, ledger, normalization, and web safety."""
from __future__ import annotations

import tempfile
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from mailhelp.config.configuration import set_dotted
from mailhelp.external.reminders import (
    google_reminders_payload,
    minutes_from_trigger,
    reminder_fact_from_google,
    reminder_fact_from_microsoft,
    trigger_for_minutes,
)
from mailhelp.proposals.date_normalization import MailDateContext, explicit_years, resolve_day
from mailhelp.usage.ledger import CostStatus, Purpose, UsageLedger
from mailhelp.usage.valuations import UsageMeter
from mailhelp.web.banners import SystemBanner, render_banners
from mailhelp.web.http import Response


@settings(max_examples=60)
@given(enabled=st.booleans(), minutes=st.integers(min_value=0, max_value=1440))
def test_property_reminder_roundtrip_and_provider_facts(enabled: bool, minutes: int) -> None:
    assert minutes_from_trigger(trigger_for_minutes(minutes)) == minutes
    assert google_reminders_payload(enabled, minutes, all_day=True) is None
    g_payload = google_reminders_payload(enabled, minutes, all_day=False)
    expected = str(minutes) if enabled else "none"
    assert reminder_fact_from_google(g_payload) == expected
    assert reminder_fact_from_microsoft(enabled, minutes) == expected


# 9.2.1: each example writes ledger files; under a full parallel run one example took 262 ms (deadline 200 ms)
# and Hypothesis reported a FlakyFailure. Disk timing is not a property of the ledger, so no deadline here.
@settings(max_examples=30, deadline=None)
@given(
    ops=st.lists(
        st.tuples(
            st.sampled_from(["settle", "not_sent", "open"]),
            st.decimals(min_value=Decimal("0.0001"), max_value=Decimal("5.0000"), places=4),
        ),
        min_size=1,
        max_size=12,
    )
)
def test_property_usage_ledger_roundtrip(ops: list[tuple[str, Decimal]]) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        ledger_dir = Path(tmp) / "usage"
        meter = UsageMeter(ledger_dir)
        revision = meter.valuations.add(Decimal("1.0"), Decimal("100"), "operator", datetime(2020, 1, 1, tzinfo=UTC))
        ledger = meter.ledger
        expected_settled = 0
        expected_not_sent = 0
        expected_open = 0
        for idx, (outcome, cost) in enumerate(ops):
            attempt_id = f"prop-{idx}"
            ledger.begin(attempt_id, "relevance", Purpose.CUSTOMER, revision)
            if outcome == "settle":
                ledger.settle(attempt_id, str(cost), f"gen-{idx}")
                expected_settled += 1
            elif outcome == "not_sent":
                ledger.not_sent(attempt_id)
                expected_not_sent += 1
            else:
                expected_open += 1
        reloaded = UsageLedger(ledger.path)
        records = reloaded.attempts()
        assert len(records) == len(ops)
        assert sum(
            1 for r in records if r.settled is not None and r.settled.status == CostStatus.REPORTED
        ) == expected_settled
        assert sum(
            1 for r in records if r.settled is not None and r.settled.status == CostStatus.NOT_SENT
        ) == expected_not_sent
        assert sum(1 for r in records if r.settled is None) == expected_open


@settings(max_examples=50)
@given(
    segments=st.lists(
        st.text(alphabet="abcdefghijklmnopqrstuvwxyz", min_size=1, max_size=8),
        min_size=1,
        max_size=4,
    ),
    value=st.one_of(st.integers(-100, 100), st.booleans(), st.text(max_size=20)),
)
def test_property_set_dotted_preserves_siblings(segments: list[str], value: object) -> None:
    data: dict[str, object] = {"__sibling__": "kept"}
    path = ".".join(segments)
    set_dotted(data, path, value)
    assert data["__sibling__"] == "kept"
    cursor: object = data
    for part in segments:
        assert isinstance(cursor, dict)
        cursor = cursor[part]
    assert cursor == value


@settings(max_examples=60)
@given(raw=st.text(max_size=40))
def test_property_date_parsers_never_crash_on_arbitrary_strings(raw: str) -> None:
    ctx = MailDateContext("resolved", "2026-05-01T09:00:00+00:00", None, "Europe/Berlin", raw)
    assert isinstance(explicit_years(raw), set)
    resolve_day(raw, ctx)


@settings(max_examples=60)
@given(
    banner_id=st.text(min_size=1, max_size=20),
    text=st.text(max_size=60),
    href=st.text(max_size=40),
    label=st.text(max_size=30),
)
def test_property_render_banners_escapes_html_metacharacters(
    banner_id: str, text: str, href: str, label: str
) -> None:
    rendered = render_banners(
        (SystemBanner(id=banner_id, severity="warn", text=text, action_href=href, action_label=label),)
    )
    assert "<script" not in rendered.lower()


@settings(max_examples=60)
@given(target=st.text(max_size=50))
def test_property_response_redirect_blocks_external_and_protocol_relative_urls(target: str) -> None:
    if target.startswith("/") and not target.startswith("//"):
        resp = Response.redirect(target)
        assert resp.status == 303 and resp.headers["Location"] == target
    else:
        with pytest.raises(ValueError):
            Response.redirect(target)
