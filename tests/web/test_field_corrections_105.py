"""10.5.4 (Planung 10.5, AP 32): corrections of the AI's proposals per field.

The first stored version of a proposal is compared with the decided one. Synthetic proposals only.
"""
from __future__ import annotations

from datetime import UTC, datetime, timedelta
from html import unescape
from zoneinfo import ZoneInfo

import pytest

from mailhelp import state_names
from mailhelp.domain.proposal import Proposal
from mailhelp.persistence.storage import JsonStore
from mailhelp.review import field_corrections as fc
from mailhelp.web.proposal_evaluation_pages import corrections_section
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import NOW, mail_id, proposal, save_mail

BERLIN = ZoneInfo("Europe/Berlin")


def event(number: int, **fields):
    values = {"kind": "event", "title": "Elternabend", "start": "2026-11-05T19:00:00+01:00",
              "end": "2026-11-05T20:00:00+01:00", "location": "Aula", "target": "Familie"}
    values.update(fields)
    return proposal(number, f"p{number}", **values)


def decided(store: JsonStore, number: int, first, *later, sender: str = "Schule <s@schule.test>") -> None:
    """The first version as the analysis made it, the later versions, the last one decided and current."""
    save_mail(store, number, sender, "Elternabend", [first])
    for version, item in enumerate(later, start=2):
        item = revise(item, {"version": version})
        store.save(state_names.proposal(item.source_mail_id, item.id, version), item.model_dump(mode="json"))
        store.save(state_names.proposal(item.source_mail_id, item.id), item.model_dump(mode="json"))


def revise(item, changes: dict):
    """A later version, validated like a stored one."""
    return Proposal.model_validate({**item.model_dump(mode="json"), **changes})


def moved(item, day: int, **fields):
    return revise(item, {"start": datetime(2026, 11, day, 19, tzinfo=BERLIN),
                                   "end": datetime(2026, 11, day, 20, tzinfo=BERLIN), **fields})


def date_rate(evaluation: fc.Evaluation) -> fc.Rate:
    return next(rate for rate in fc.rates(evaluation.records) if rate.field == "date")


@pytest.fixture
def store(tmp_path):
    with JsonStore(tmp_path) as opened:
        yield opened


def test_acceptance_four_corrected_dates_of_twenty_are_four_of_twenty_and_twenty_percent(store):
    for number in range(1, 21):
        first = event(number)
        if number <= 4:
            decided(store, number, first, moved(first, 6, status="created", protected_fields=["start", "end"]))
        else:
            decided(store, number, revise(first, {"status": "created"}))
    rate = date_rate(fc.evaluate(store, BERLIN))
    assert (rate.corrected, rate.comparable, rate.percent) == (4, 20, 20)
    html = unescape(corrections_section(fc.evaluate(store, BERLIN)))
    assert "<td>Alle</td><td>Datum</td><td>4 von 20 · 20 %</td>" in html
    assert "<td>Termin</td><td>Datum</td><td>4 von 20 · 20 %</td>" in html


def test_acceptance_changing_the_same_field_three_times_counts_once(store):
    first = event(1)
    decided(store, 1, first, moved(first, 6, protected_fields=["start"]), moved(first, 7, protected_fields=["start"]),
            moved(first, 8, status="confirmed", protected_fields=["start"]))
    rate = date_rate(fc.evaluate(store, BERLIN))
    assert (rate.corrected, rate.comparable) == (1, 1)


def test_acceptance_an_event_moved_later_adds_no_error(store):
    first = event(1)
    # Created as proposed; a later mail moved it (no field of the user's own).
    decided(store, 1, first, moved(first, 12, status="created"))
    rate = date_rate(fc.evaluate(store, BERLIN))
    assert (rate.corrected, rate.comparable, rate.new_facts, rate.percent) == (0, 0, 1, None)
    assert "keine vergleichbaren Fälle" in unescape(corrections_section(fc.evaluate(store, BERLIN)))


def test_acceptance_without_comparable_cases_no_rate_is_shown(store):
    html = unescape(corrections_section(fc.evaluate(store, BERLIN)))
    assert "Noch keine vergleichbaren Vorschläge – es gibt keine Quote." in html and "%" not in html


def test_format_rejections_missing_values_and_proposals_without_a_first_version_are_apart(store):
    first = event(1, location="aula", title="Elternabend 4b")
    decided(store, 1, first, revise(first, {"location": "Aula.", "title": "Elternabend 4b ",
                                                      "status": "created", "protected_fields": ["location"]}))
    decided(store, 2, event(2, status="rejected", reject_reason="not_relevant"))
    decided(store, 3, event(3, location=None), event(3, location="Turnhalle", status="created",
                                                    protected_fields=["location"]))
    # Kept by retention without its first version.
    current = event(4, status="created", version=2)
    save_mail(store, 4, "Schule <s@schule.test>", "x", [current])
    store.delete(state_names.proposal(current.source_mail_id, current.id, 2))
    evaluation = fc.evaluate(store, BERLIN)
    assert (evaluation.rejected, evaluation.without_first) == (1, 1)
    location = next(rate for rate in fc.rates(evaluation.records) if rate.field == "location")
    assert (location.format_only, location.missing, location.corrected, location.comparable) == (1, 1, 0, 1)
    title = next(rate for rate in fc.rates(evaluation.records) if rate.field == "title")
    assert (title.corrected, title.comparable) == (0, 2)  # only spaces: the same title
    html = unescape(corrections_section(evaluation))
    assert "1 abgelehnte Vorschläge und 1 ohne gespeicherte Erstfassung" in html


def test_tasks_all_day_events_and_the_groups(store):
    task = proposal(1, "p1", title="Formular abgeben", due="2026-11-06")
    decided(store, 1, task, revise(task, {"due": datetime(2026, 11, 9, 12, tzinfo=UTC).date(),
                                                    "status": "created", "protected_fields": ["due"]}))
    all_day = event(2, all_day=True, start="2026-11-05", end="2026-11-06")
    decided(store, 2, revise(all_day, {"status": "created"}))
    evaluation = fc.evaluate(store, BERLIN)
    open_ended = proposal(3, "p3", title="Lesen")
    assert fc.compare(open_ended, open_ended, BERLIN) == {"due": "missing", "title": "same"}
    outcomes = {(record.kind, record.field): record.outcome for record in evaluation.records}
    assert outcomes == {("task", "due"): "corrected", ("task", "title"): "same", ("event", "date"): "same",
                        ("event", "time"): "missing", ("event", "location"): "same", ("event", "title"): "same"}
    months = {rate.group for rate in fc.rates(evaluation.records, lambda item: item.month)}
    models = {rate.group for rate in fc.rates(evaluation.records, lambda item: item.model)}
    assert months == {"2026-10"} and models == {"ffffffff"}
    html = unescape(corrections_section(evaluation))
    assert "<td>Aufgabe</td><td>Frist</td><td>1 von 1 · 100 %</td>" in html
    assert "Konfiguration ffffffff" in html and "<td>2026-10</td>" in html
    # A mail removed by retention: no month and no configuration.
    store.delete(state_names.mail(mail_id(1)))
    html = unescape(corrections_section(fc.evaluate(store, BERLIN)))
    assert "ohne Datum" in html and "Konfiguration unbekannt" in html


def test_the_period_limits_the_decisions(store):
    first = event(1)
    decided(store, 1, revise(first, {"status": "created"}))
    assert fc.evaluate(store, BERLIN, NOW + timedelta(days=1)).records == ()
    assert fc.evaluate(store, BERLIN, NOW - timedelta(days=1)).records
    store.delete(state_names.mail(mail_id(1)))
    assert fc.evaluate(store, BERLIN, NOW).records == ()  # without a mail and a creation time: no decision time


@pytest.mark.parametrize(("corrected", "comparable", "percent"), [(1, 3, 33), (1, 8, 13), (2, 3, 67), (0, 5, 0)])
def test_percent_rounds_half_up(corrected, comparable, percent):
    assert fc.Rate("", "date", corrected, comparable, 0, 0, 0).percent == percent


def test_the_evaluation_page_shows_the_corrections(web):
    first = event(40)
    decided(web.store, 40, first, moved(first, 6, status="created", protected_fields=["start"]))
    html = unescape(web.browser.request("GET", "/lernen/vorschlaege").body.decode())
    # The scenario already holds one decided event with its date as proposed.
    assert "Korrekturen je Feld" in html and "<td>Alle</td><td>Datum</td><td>1 von 2 · 50 %</td>" in html
    # A period limits the corrections like the acceptance rate (both by the decision time).
    assert web.browser.request("GET", "/lernen/vorschlaege?days=30").status == 200
