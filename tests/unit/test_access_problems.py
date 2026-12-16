"""9.8.9: the access check's problems that only the user can repair, kept in memory (synthetic events only)."""
from datetime import UTC, datetime

import pytest

from mailhelp.support.access_problems import ROUND_FINISHED, ROUND_STARTED, AccessProblem, AccessProblems
from mailhelp.support.metrics import MetricsRecorder, MetricsSettings

WHEN = datetime(2026, 12, 16, 7, tzinfo=UTC)


def failed(cause, service="google_calendar", **context):
    return "access_check_failed", {"service": service, "cause": cause, **context}


@pytest.fixture
def problems():
    return AccessProblems(lambda: WHEN)


@pytest.mark.parametrize("cause", ["target_pending", "api_disabled", "permission", "target_missing",
                                   "auth_reconnect", "login_rejected"])
def test_actionable_causes_are_kept_until_a_success(problems, cause):
    assert problems.observe(*failed(cause, profile=2)) is True
    assert problems.current() == (AccessProblem("google_calendar", 2, cause, WHEN),)
    assert problems.observe(*failed(cause, profile=2)) is False  # a repetition changes nothing shown
    assert problems.observe("access_confirmed", {"service": "google_calendar", "profile": 1}) is False
    assert problems.observe("access_confirmed", {"service": "google_calendar", "profile": 2}) is True
    assert problems.current() == ()


@pytest.mark.parametrize("cause", ["network", "timeout", "auth_unavailable", "", None])
def test_transient_or_unknown_causes_neither_add_nor_clear(problems, cause):
    problems.observe(*failed("target_pending"))
    assert problems.observe(*failed(cause)) is False
    assert [item.cause for item in problems.current()] == ["target_pending"]


def test_a_changed_cause_replaces_the_entry(problems):
    problems.observe(*failed("target_pending"))
    assert problems.observe(*failed("auth_reconnect")) is True
    assert [item.cause for item in problems.current()] == ["auth_reconnect"]


@pytest.mark.parametrize(("context", "number"), [({"profile": 3}, 3), ({"account": 2}, 2), ({}, 1),
                                                 ({"profile": True}, 1), ({"profile": 0}, 1),
                                                 ({"profile": 100, "account": 4}, 4), ({"profile": "2"}, 1)])
def test_profile_or_account_number_defaults_to_one(problems, context, number):
    problems.observe(*failed("login_rejected", "iserv", **context))
    assert problems.current()[0].number == number


@pytest.mark.parametrize("event", ["binding_activated", "create_completed", "duplicate_updated", "letters_listed",
                                   "request_completed"])
def test_every_proven_contact_clears_its_entry(problems, event):
    problems.observe(*failed("target_pending"))
    assert problems.observe(event, {"service": "google_calendar"}) is True
    assert problems.current() == ()


def test_events_without_a_service_or_of_other_kinds_are_ignored(problems):
    assert problems.observe("access_check_failed", {"cause": "target_pending"}) is False
    assert problems.observe("access_check_failed", {"service": "", "cause": "target_pending"}) is False
    assert problems.observe("binding_selected", {"service": "google_calendar"}) is False  # still pending
    assert problems.observe(ROUND_FINISHED, {}) is False  # a round that never started drops nothing
    assert problems.current() == ()


def test_a_finished_round_drops_what_it_no_longer_checked(problems):
    problems.observe(*failed("target_pending", profile=1))
    problems.observe(*failed("login_rejected", "todoist"))
    problems.observe(*failed("api_disabled", "google_tasks"))
    problems.observe(ROUND_STARTED, {})
    problems.observe(*failed("target_pending", profile=1))
    problems.observe(*failed("network", "todoist"))  # checked, not repaired: stays
    assert problems.observe(ROUND_FINISHED, {}) is True  # google_tasks was not checked (profile removed)
    assert [(item.service, item.cause) for item in problems.current()] == [
        ("google_calendar", "target_pending"), ("todoist", "login_rejected")]
    problems.observe(ROUND_STARTED, {})
    problems.observe(*failed("target_pending", profile=1))
    problems.observe(*failed("login_rejected", "todoist"))
    assert problems.observe(ROUND_FINISHED, {}) is False


def test_the_metrics_recorder_keeps_and_reports_them(tmp_path):
    metrics = MetricsRecorder(tmp_path / "metrics.jsonl", MetricsSettings())
    changes = []
    metrics.changed = lambda: changes.append(1)
    metrics.observe("access_check_failed", {"service": "google_calendar", "cause": "target_pending", "profile": 1,
                                            "error": "TargetPending: Angemeldet – Ziel auswählen"})
    assert [(item.service, item.number, item.cause) for item in metrics.access_problems()] == [
        ("google_calendar", 1, "target_pending")]
    assert changes == [1]
    metrics.observe("access_confirmed", {"service": "google_calendar", "profile": 1})
    assert metrics.access_problems() == () and changes == [1, 1]
