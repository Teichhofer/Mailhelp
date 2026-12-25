"""10.6.2 (Planung 10.6, AP 42c): calendar state and stored proposals side by side (case K08, table of 42c)."""
from __future__ import annotations

from datetime import UTC, date, datetime

import pytest

from mailhelp.domain.proposal import Proposal
from mailhelp.external.contracts import CalendarOverlapEvent
from mailhelp.review.calendar_merge import candidates, merge
from mailhelp.review.calendar_period import CalendarSourceResult, item_of, period
from mailhelp.review.view_models import AgendaEntry
from tests.scenarios.web_scenario import proposal as build

ZONE = "Europe/Berlin"
WEEK = period("week", date(2026, 12, 30), ZONE)
WED = ("2026-12-30T09:00:00+01:00", "2026-12-30T10:00:00+01:00")
THU = ("2026-12-31T11:00:00+01:00", "2026-12-31T12:00:00+01:00")
LATER = ("2027-01-13T09:00:00+01:00", "2027-01-13T10:00:00+01:00")


def entry(ident="e1", times=WED, title="Schulsitzung", **fields):
    return item_of(CalendarOverlapEvent.model_validate({
        "id": ident, "summary": title, "start": {"dateTime": times[0]}, "end": {"dateTime": times[1]}, **fields}),
        ZONE, key=ident, profiles=(1,))


def calendar(*items, status="complete", hidden=(), target="familie", provider="google", profiles=(1,)):
    return CalendarSourceResult(profiles, status, items=items, provider=provider, target=target,
                                hidden=frozenset(hidden))


def proposal(pid="p", times=WED, number=1, **fields) -> Proposal:
    return build(number, pid, kind="event", title=fields.pop("title", "Schulsitzung"), start=times[0], end=times[1],
                 target=fields.pop("target", "familie"), target_provider=fields.pop("provider", "google"), **fields)


def change(times=THU, **fields):
    return proposal("verlegt", times, classification="change", target_event_id="e1", time_changes=["Beginn"], **fields)


def shown(items):
    return [(item.state, item.pending, item.span.start.day, bool(item.href)) for item in items]


def test_a_verified_entry_and_its_calendar_entry_are_one_item():
    created = proposal(status="created", external_id="e1")
    (item,) = merge([calendar(entry())], [created], WEEK)
    assert shown([item]) == [("calendar", None, 30, True)] and item.href == f"/vorschlag/{'0' * 23}1/p"
    # The same title alone never joins two entries.
    both = merge([calendar(entry("anderer"))], [proposal()], WEEK)
    assert shown(both) == [("calendar", None, 30, False), ("proposal", None, 30, True)]


def test_an_open_move_leaves_the_entry_and_names_the_new_time():
    original, moved = merge([calendar(entry())], [proposal(status="created", external_id="e1"), change()], WEEK)
    assert shown([original, moved]) == [("calendar", "change", 30, True), ("change", None, 31, True)]
    assert original.moved_to == moved.span and original.href.endswith("/verlegt")


def test_an_open_change_without_a_new_time_and_a_cancellation_mark_only_the_entry():
    (item,) = merge([calendar(entry())], [change(WED, location="Aula")], WEEK)
    assert shown([item]) == [("calendar", "change", 30, True)] and item.moved_to is None
    cancel = proposal("absage", classification="cancellation", target_event_id="e1", is_cancellation=True)
    (item,) = merge([calendar(entry())], [cancel], WEEK)
    assert shown([item]) == [("calendar", "cancellation", 30, True)] and item.moved_to is None
    # Without the entry in view the cancellation still appears on its own.
    (item,) = merge([calendar(status="unreachable")], [cancel], WEEK)
    assert item.state == "cancellation"


def test_after_the_confirmed_move_only_the_new_time_remains():
    items = merge([calendar(entry(times=THU))],
                  [proposal(status="created", external_id="e1"), change(status="created", external_id="e1")], WEEK)
    assert shown(items) == [("calendar", None, 31, True)] and items[0].href.endswith("/verlegt")
    # Moved out of this week: the earlier creation is no deviation, in whichever order both are stored.
    away = [change(LATER, status="created", external_id="e1"), proposal(status="created", external_id="e1")]
    assert merge([calendar()], away, WEEK) == merge([calendar()], away[::-1], WEEK) == ()


@pytest.mark.parametrize("status", ["confirmed", "writing", "uncertain", "verifying"])
def test_an_unfinished_write_keeps_the_provider_state(status):
    fields = {"external_id": "e1"} if status == "verifying" else {}
    items = merge([calendar(entry())], [change(status=status, **fields)], WEEK)
    assert shown(items) == [("calendar", "checking", 30, True), ("checking", None, 31, True)]
    (new,) = merge([calendar()], [proposal(status=status, external_id="neu" if fields else None)], WEEK)
    assert new.state == "checking"


@pytest.mark.parametrize(("status", "state"), [
    ("complete", "deviation"), ("incomplete", "unverified"), ("unreachable", "unverified")])
def test_an_entry_missing_in_the_calendar(status, state):
    (item,) = merge([calendar(status=status)], [proposal(status="created", external_id="e1")], WEEK)
    assert item.state == state and item.title == "Schulsitzung"


def test_a_cancelled_entry_is_gone_or_a_deviation():
    cancel = proposal("absage", classification="cancellation", target_event_id="e1", is_cancellation=True,
                      status="created", external_id="e1", created_at=datetime(2026, 12, 20, tzinfo=UTC))
    created = proposal(status="created", external_id="e1", created_at=datetime(2026, 12, 1, tzinfo=UTC))
    assert merge([calendar()], [created, cancel], WEEK) == ()
    (item,) = merge([calendar(entry())], [created, cancel], WEEK)
    assert shown([item]) == [("calendar", "deviation", 30, True)]


def test_a_later_creation_does_not_hide_an_open_mark():
    items = merge([calendar(entry())], [change(), proposal(status="created", external_id="e1")], WEEK)
    assert items[0].href.endswith("/verlegt")


def test_an_entry_shown_only_as_busy_is_never_related_to_a_mail():
    busy = entry(visibility="private")
    (item,) = merge([calendar(busy, hidden={"e1"})], [proposal(status="created", external_id="e1")], WEEK)
    assert item == busy and item.busy_only and not item.href


@pytest.mark.parametrize("fields", [{"target": "altes Ziel"}, {"provider": "outlook"}, {"target_profile": 2}])
def test_a_proposal_of_another_binding_is_not_related(fields):
    (item,) = merge([calendar(entry())], [proposal(status="created", external_id="e1", **fields)], WEEK)
    assert not item.href
    # Nor is anything said about it without an accessible calendar.
    gone = calendar(status="no_calendar", target="", provider="")
    assert merge([gone], [proposal(status="created", external_id="e1", **fields)], WEEK) == ()


def test_open_proposals_stay_reachable_without_a_calendar():
    (item,) = merge([calendar(status="no_calendar", target="", provider="")], [proposal(provider="")], WEEK)
    assert item.state == "proposal"


@pytest.mark.parametrize("status", ["rejected", "removed", "simulated", "failed"])
def test_other_states_are_no_booked_time(status):
    fields = {"external_id": "weg"} if status == "removed" else {}
    assert merge([calendar()], [proposal(status=status, **fields)], WEEK) == ()


def test_tasks_events_without_a_date_and_times_outside_are_left_out():
    undated = build(1, "offen", kind="event", open_questions=["Wann?"])
    assert merge([calendar()], [build(1, "aufgabe"), undated, proposal(times=LATER)], WEEK) == ()


def test_all_day_events_are_compared_by_their_days():
    def days(start, end):
        return build(1, "frei", kind="event", start=start, end=end, all_day=True, target="familie")
    assert len(merge([calendar()], [days("2027-01-03", "2027-01-05")], WEEK)) == 1
    assert merge([calendar()], [days("2027-01-04", "2027-01-05")], WEEK) == ()
    assert merge([calendar()], [days("2026-12-26", "2026-12-28")], WEEK) == ()


def test_only_proposals_that_matter_are_read():
    def stored(pid, times=WED, status="created", kind="event", entry_id=""):
        start = None if times is None else datetime.fromisoformat(times[0])
        end = None if times is None else datetime.fromisoformat(times[1])
        return AgendaEntry("m", pid, kind, pid, status, start, end, entry_id=entry_id)
    agenda = [stored("drin", entry_id="e1"), stored("verlegt", LATER, entry_id="e1"),
              stored("gesehen", LATER, entry_id="e2"), stored("fremd", LATER, entry_id="e9"),
              stored("ohne", LATER, "pending_confirmation"), stored("aufgabe", kind="task"),
              stored("abgelehnt", status="rejected"), stored("undatiert", None)]
    found = candidates(agenda, [calendar(entry("e2"), entry("x", visibility="private"))], WEEK)
    assert [item.proposal_id for item in found] == ["drin", "verlegt", "gesehen"]
