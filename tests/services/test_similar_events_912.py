"""9.12.1 (Planung 9.12, AP 44): duplicates in other words.

Exact identities stay first; only without one the entries of the same day are compared by title, time, place,
the mail's sender and the mail thread, and every reason is named. A possible match never closes a proposal. On a
fixed synthetic comparison set the duplicate check of 9.12.1 is measured against the deterministic rule of
9.8.13 (identical title, without the calendar matcher). Synthetic data only.
"""
from __future__ import annotations

import json
from datetime import date, datetime
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import httpx
import pytest

from mailhelp.domain.extraction import CalendarDuplicateDecision
from mailhelp.domain.proposal import (
    DuplicateMatchInfo,
    DuplicateSource,
    Proposal,
    ProposalCertainty,
    ProposalClassification,
    ProposalKind,
    ProposalResponsibility,
    ProposalStatus,
)
from mailhelp.external.contracts import MATCHER_EXCLUDED, CalendarOverlapEvent
from mailhelp.proposals import similar_events
from mailhelp.proposals.integrations import HttpWriter
from mailhelp.proposals.precheck import DuplicatePreCheckService
from mailhelp.proposals.similar_events import best, is_possible, likeness, match_info, sender

ZONE = "Europe/Berlin"
PAIRS = json.loads((Path(__file__).parents[1] / "fixtures" / "duplicates_912" / "pairs.json").read_text("utf-8"))
MAIL = "c" * 24


def proposal(title="Elternabend Klasse 5b", start="2026-10-20T19:00:00+02:00", end="2026-10-20T20:30:00+02:00",
             **fields) -> Proposal:
    all_day = fields.pop("all_day", False)
    parse = date.fromisoformat if all_day else datetime.fromisoformat
    return Proposal(schema_version=3, id="p1", version=1, kind=ProposalKind.EVENT,
                    responsibility=ProposalResponsibility.USER, certainty=ProposalCertainty.CERTAIN,
                    classification=ProposalClassification.NEW, title=title, evidence="im Text",
                    source_mail_id=MAIL, target="primary", start=parse(start), end=parse(end), all_day=all_day,
                    **fields)


def event(summary="Elternabend 5b", start="2026-10-20T19:00:00+02:00", end="2026-10-20T21:00:00+02:00",
          ident="e1", **fields) -> CalendarOverlapEvent:
    key = "date" if len(start) == 10 else "dateTime"
    return CalendarOverlapEvent.model_validate({"id": ident, "summary": summary, "start": {key: start},
                                                "end": {key: end}, **fields})


def calendar(items, matcher=None):
    """A Google calendar answering the window query with the entries that overlap it."""
    def handler(request: httpx.Request) -> httpx.Response:
        query = parse_qs(urlparse(str(request.url)).query)
        low, high = (datetime.fromisoformat(query[name][0]) for name in ("timeMin", "timeMax"))

        def moment(raw):
            value = raw.get("dateTime") or raw["date"] + "T00:00:00+00:00"
            return datetime.fromisoformat(value)
        found = [item for item in items if moment(item["start"]) < high and moment(item["end"]) > low]
        return httpx.Response(200, json={"items": found})
    writer = HttpWriter(service="google_calendar", token="synthetic", target="primary", calendar_timezone=ZONE,
                        transport=httpx.MockTransport(handler))
    writer.calendar_matcher = matcher
    return writer


def case_input(case):
    fields = dict(case["proposal"])
    item = {"id": "existing", **case["event"]}
    for name in ("start", "end"):
        key = "date" if len(item[name]) == 10 else "dateTime"
        item[name] = {key: item[name]}
    context = {"headers": {"from": case.get("sender", "Schule <info@schule.example>")}}
    return proposal(**fields), item, context


def outcome(case) -> tuple[bool, bool]:
    """(found by the rule of 9.8.13, found by 9.12.1): a definite match, or in 9.12.1 also a possible one."""
    item, raw, context = case_input(case)
    writer = calendar([raw])
    try:
        thread = (lambda mail, ids: frozenset(ids)) if case.get("thread") else None
        checked = DuplicatePreCheckService(writer=writer, thread_events=thread).check_proposal(item, context)
    finally:
        writer.close()
    definite = checked.status == ProposalStatus.ALREADY_EXISTS or checked.target_event_id is not None
    return definite, definite or is_possible(checked)


def test_acceptance_the_comparison_set_names_hits_and_false_alarms_against_9_8_13():
    counts = {"old_hits": 0, "new_hits": 0, "old_false": 0, "new_false": 0}
    missed = []
    for case in PAIRS["cases"]:
        old, new = outcome(case)
        if case["same"]:
            counts["old_hits"] += old
            counts["new_hits"] += new
            if not new:
                missed.append(case["name"])
        else:
            counts["old_false"] += old
            counts["new_false"] += new
    same = sum(case["same"] for case in PAIRS["cases"])
    assert (same, len(PAIRS["cases"]) - same) == (11, 9)
    # Recorded in docs/Release-9.12.md: hits 2 → 10 of 11, false alarms 1 → 2 of 9.
    assert counts == {"old_hits": 2, "new_hits": 10, "old_false": 1, "new_false": 2}
    assert missed == ["Vorsorge ohne gemeinsames Wort"]


def test_acceptance_a_reworded_parents_evening_is_a_possible_match_with_its_reasons():
    case = next(item for item in PAIRS["cases"] if item["name"] == "Elternabend umformuliert")
    item, raw, context = case_input(case)
    writer = calendar([raw])
    checked = DuplicatePreCheckService(writer=writer).check_proposal(item, context)
    writer.close()
    match = checked.duplicate_match
    assert checked.status == ProposalStatus.PENDING_CONFIRMATION and is_possible(checked)
    assert match.external_id == "existing" and match.matched_title == "Elternabend Klasse 5b"
    assert match.details.splitlines() == ["Möglicherweise schon im Kalender – bitte selbst entscheiden.",
                                          "ähnlicher Titel", "gleiche Klasse oder Gruppe", "gleiche Uhrzeit",
                                          "gleicher Ort"]
    assert match.similarity_score == round(6 / similar_events.MAXIMUM, 2)


def test_acceptance_equally_named_events_of_different_weeks_stay_apart():
    assert likeness(proposal("Elternabend"), event("Elternabend", "2026-10-27T19:00:00+01:00",
                                                   "2026-10-27T20:30:00+01:00"), ZONE) is None
    assert outcome(next(item for item in PAIRS["cases"] if item["name"] == "Elternabend andere Woche")) == (
        False, False)


def test_an_identity_found_by_the_matcher_comes_first_and_a_no_still_allows_a_possible_match():
    raw = {"id": "existing", "summary": "Elternabend 5b", "start": {"dateTime": "2026-10-20T19:00:00+02:00"},
           "end": {"dateTime": "2026-10-20T20:30:00+02:00"}, "attendees": [{"email": "lehrer@schule.example"}]}
    seen = []

    def matcher(item, safe, same=True):
        seen.append(safe)
        return "call", CalendarDuplicateDecision(same_event=same, reason="synthetisch")
    writer = calendar([raw], matcher)
    checked = DuplicatePreCheckService(writer=writer).check_proposal(proposal())
    assert checked.status == ProposalStatus.ALREADY_EXISTS and not is_possible(checked)
    # The participants never reach the matcher.
    assert "attendees" in MATCHER_EXCLUDED and all("attendees" not in item for item in seen)
    writer.calendar_matcher = lambda item, safe: matcher(item, safe, same=False)
    checked = DuplicatePreCheckService(writer=writer).check_proposal(proposal())
    writer.close()
    assert checked.status == ProposalStatus.PENDING_CONFIRMATION and is_possible(checked)


def test_a_possible_match_is_found_anew_and_an_old_one_disappears():
    writer = calendar([])
    old = proposal().model_copy(update={"duplicate_match": DuplicateMatchInfo(
        source=DuplicateSource.GOOGLE_CALENDAR, external_id="gone", matched_title="Weg", similarity_score=0.5)})
    calls = []
    checked = DuplicatePreCheckService(writer=writer, thread_events=lambda mail, ids: calls.append(ids) or ids
                                       ).check_proposal(old)
    writer.close()
    # Without any entry of the day the thread is not even looked up.
    assert checked.duplicate_match is None and calls == []


def test_a_definite_duplicate_keeps_its_match_and_is_never_reset():
    definite = proposal().model_copy(update={"duplicate_match": DuplicateMatchInfo(
        source=DuplicateSource.GOOGLE_CALENDAR, external_id="x", matched_title="Elternabend")})
    writer = calendar([])
    checked = DuplicatePreCheckService(writer=writer).check_proposal(definite)
    writer.close()
    assert checked.duplicate_match == definite.duplicate_match and not is_possible(checked)


def test_the_thread_lookup_receives_the_mail_and_the_ids_of_the_day():
    raw = {"id": "fest", "summary": "Schulfest", "start": {"dateTime": "2026-10-24T15:30:00+02:00"},
           "end": {"dateTime": "2026-10-24T18:00:00+02:00"}}
    writer = calendar([raw])
    asked = []
    context = {"headers": {"from": "Schule <info@schule.example>"}}
    service = DuplicatePreCheckService(writer=writer,
                                       thread_events=lambda mail, ids: asked.append((mail, ids)) or frozenset())
    checked = service.check_proposal(proposal("Sommerfest der Grundschule", "2026-10-24T15:00:00+02:00",
                                              "2026-10-24T18:00:00+02:00"), context)
    writer.close()
    assert asked == [(context, frozenset({"fest"}))] and checked.duplicate_match is None


@pytest.mark.parametrize(("item", "existing", "expected"), [
    # Another class or group is another event, however similar the rest.
    (proposal("Elternabend Klasse 5b"), event("Elternabend Klasse 7a"), None),
    # Same title on the same day with the matcher saying no: title and time.
    (proposal("Elternabend"), event("Elternabend", "2026-10-20T19:00:00+02:00"), ("same_title", "same_time")),
    (proposal("Elternabend"), event("Elternabend", "2026-10-20T20:30:00+02:00"), ("same_title", "near_time")),
    # Title alone is not enough.
    (proposal("Zahnarzt Paul", "2026-10-21T10:00:00+02:00", "2026-10-21T10:30:00+02:00"),
     event("Zahnarzt Marie", "2026-10-21T13:00:00+02:00", "2026-10-21T13:30:00+02:00"), None),
    # Thread and time without a similar title.
    (proposal("Sommerfest", "2026-10-24T15:00:00+02:00", "2026-10-24T18:00:00+02:00"),
     event("Schulfest", "2026-10-24T15:30:00+02:00", "2026-10-24T18:00:00+02:00", ident="thread"),
     ("near_time", "same_thread")),
    # Time and place without title or thread are not enough.
    (proposal("Sommerfest", "2026-10-24T15:00:00+02:00", "2026-10-24T18:00:00+02:00", location="Schulhof"),
     event("Grillen", "2026-10-24T15:00:00+02:00", "2026-10-24T18:00:00+02:00", location="Schulhof"), None),
    # An all-day proposal and a timed entry on the same day share no time.
    (proposal("Geburtstag Oma", "2026-10-25", "2026-10-26", all_day=True),
     event("Geburtstagsfeier Oma", "2026-10-25T15:00:00+01:00", "2026-10-25T18:00:00+01:00"), None),
    (proposal("Laternenumzug Kita", "2026-11-11", "2026-11-12", all_day=True, location="Kita"),
     event("Laternenumzug", "2026-11-11", "2026-11-12", location="Kita"), ("related_title", "all_day", "same_place")),
    # The sender among the participants.
    (proposal("Besprechung Apollo", "2026-10-23T09:00:00+02:00", "2026-10-23T10:00:00+02:00"),
     event("Apollo Jour fixe", "2026-10-23T09:00:00+02:00", "2026-10-23T10:00:00+02:00",
           attendees=[{"email": "Lea.Berg@example.org"}, {"name": "ohne Adresse"}, "kein Name"],
           organizer={"email": "chef@example.org"}),
     ("related_title", "same_time", "shared_people")),
])
def test_reasons_of_a_likeness(item, existing, expected):
    found = likeness(item, existing, ZONE, people=("lea.berg@example.org",), thread_events=("thread",))
    assert (found.reasons if found else None) == expected


def test_an_entry_without_a_usable_start_and_the_best_of_several():
    broken = event().model_copy(update={"start": {}})
    assert likeness(proposal(), broken, ZONE) is None
    weaker = event("Elternabend 5b", "2026-10-20T20:00:00+02:00", ident="later")
    stronger = event("Elternabend 5b", ident="exact")
    twin = event("Elternabend 5b", ident="twin")
    assert best(proposal(), [weaker, stronger, twin], ZONE).event.id == "exact"
    assert best(proposal(), [broken], ZONE) is None
    found = likeness(proposal(), stronger, ZONE)
    assert match_info(found, "Elternabend").matched_title == "Elternabend 5b"
    assert match_info(likeness(proposal(), event(""), ZONE, thread_events=("e1",)), "Elternabend").matched_title \
        == "Elternabend"


def test_the_sender_and_the_open_decision():
    assert sender({"headers": {"from": "Lea Berg <Lea.Berg@Example.org>"}}) == ("lea.berg@example.org",)
    assert sender({"headers": {"from": "kein Absender"}}) == ()
    assert sender({"headers": None}) == () and sender({"headers": {"from": None}}) == () and sender(None) == ()
    possible = proposal().model_copy(update={"duplicate_match": DuplicateMatchInfo(
        source=DuplicateSource.GOOGLE_CALENDAR, matched_title="Elternabend", similarity_score=0.4)})
    assert is_possible(possible) and not is_possible(proposal())
    decided = possible.model_copy(update={"explicit_duplicate_create_confirmed_version": 1})
    assert not is_possible(decided)
    definite = possible.model_copy(update={"duplicate_match": possible.duplicate_match.model_copy(
        update={"similarity_score": None})})
    assert not is_possible(definite)
