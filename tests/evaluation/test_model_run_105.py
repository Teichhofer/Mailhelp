"""10.5.6: the rules of 10.5 on the outputs of a real model run (quality-reports/v5-10.5.5-2026-12-25.json).

The run (OpenRouter, routes of prompts.yaml, corpus v5, 264 calls) is recorded; this test calls no model. It
builds the proposals of every case as the pipeline does and counts what the 10.5 rules make of them: steps of
tasks (AP 26) and the evidence of each field (AP 29). The report of 10.5.5 found seven contradicting times, all
of them false; the rules of 10.5.6 keep only the three of the documented limit.
"""
from __future__ import annotations

import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from mailhelp.config import TargetSettings
from mailhelp.domain.extraction import EventExtraction, TaskExtraction
from mailhelp.llm.quality_metrics import mail_context
from mailhelp.mailbox.mime import prepare
from mailhelp.proposals import task_steps
from mailhelp.proposals.proposal_builder import ProposalBuilder
from mailhelp.review import field_evidence

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "quality-reports" / "v5-10.5.5-2026-12-25.json"
CORPUS = ROOT / "tests" / "fixtures" / "mail_corpus_v5" / "corpus.json"


def measured() -> tuple[Counter[str], Counter[tuple[str, str, str]], list[str]]:
    corpus = json.loads(CORPUS.read_text(encoding="utf-8"))
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    cases = {case["id"]: case for case in corpus["cases"]}
    zone = ZoneInfo(corpus["user_timezone"])
    steps: Counter[str] = Counter()
    states: Counter[tuple[str, str, str]] = Counter()
    conflicts = []
    for result in report["cases"]:
        case = cases[result["id"]]
        outputs = result["review_outputs"]
        mail = prepare(case["raw_email"].encode("utf-8"), 100_000, user_timezone=corpus["user_timezone"],
                       received_at=datetime.fromisoformat(case["received_at"]))
        tasks = TaskExtraction.model_validate(outputs["task_extraction"]).tasks
        events = EventExtraction.model_validate(outputs["event_extraction"]).events
        built = ProposalBuilder("a" * 24, TargetSettings(todoist_project="inbox", google_calendar="primary"),
                                mail_context(mail)).build(tasks, events)
        for item in tasks:
            found = task_steps.derive(item.description or "", item.evidence, item.title).steps
            steps["tasks"] += 1
            steps["with_steps"] += bool(found)
        facts = field_evidence.text_facts(mail["text"], built)
        for proposal in built:
            for entry in field_evidence.evidence(proposal, facts, zone):
                states[(proposal.kind.value, entry.field, entry.state)] += 1
                if entry.state == "conflict":
                    conflicts.append(result["id"])
    return steps, states, conflicts


def test_the_recorded_run_is_complete_and_free_of_technical_failures():
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    assert (report["complete"], report["cases_total"], report["calls"], report["contract_version"]) == (
        True, 68, 264, 5)
    assert all(case["error"] is None for case in report["cases"])


def test_regression_the_rules_on_real_model_outputs_keep_only_the_documented_contradictions():
    steps, states, conflicts = measured()
    # The model already splits the tasks of the corpus; no description strings real steps together.
    assert steps == Counter({"tasks": 20})
    assert conflicts == ["K06_roster_own_and_other", "K09_arrival_before_start", "K10_optional_pre_program"]
    assert {key: count for key, count in states.items() if key[1] == "time"} == {
        ("event", "time", "explicit"): 28, ("event", "time", "conflict"): 3, ("event", "time", "derived"): 1,
        ("event", "time", "missing"): 17}
    assert (states[("event", "date", "explicit")], states[("task", "due", "explicit")]) == (46, 17)
