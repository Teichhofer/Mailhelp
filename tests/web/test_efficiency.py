import time
from datetime import timedelta
from types import SimpleNamespace

import pytest

from mailhelp.usage.ledger import Purpose, UsageLedger
from mailhelp.usage.points import display
from mailhelp.web import efficiency
from tests.fakes.shared_web_actions import web as web
from tests.fakes.usage_valuation import valuation
from tests.scenarios.web_scenario import NOW, mail_id, save_mail

ZONE = "Europe/Berlin"


def test_savings(web, tmp_path):
    ledger = UsageLedger(tmp_path / "ledger.jsonl", lambda: NOW)
    start, end = NOW - timedelta(days=2), NOW + timedelta(days=1)
    assert not efficiency.savings(web.site, [], start, end, False)
    for n in range(100, 200):
        mid = mail_id(n)
        save_mail(web.store, n, "A", "B", **({"prefilter_rule": "vip"} if n < 120 else {}))
        if n < 130:
            web.store.save("history-" + mid, {"attempts": [{"analysis_round": 1, "reason": "new", "stages": [{
                "stage": "relevance", "started_wall": NOW.timestamp(), "outcome": "ok", "duration_ms": 3,
                "calls": ["relevance · reuse · mail", "other"]}]}]})
        else:
            ledger.begin(str(n), "relevance", Purpose.CUSTOMER, valuation(), mid)
            ledger.settle(str(n), 0.01)
    assert len(ledger.attempts()) == 70
    report = efficiency.savings(web.site, ledger.attempts(), start, end, False)
    assert "Vorfilter 20" in report and "Wiederverwendet 10" in report and "USD" not in report
    records = [{"mail_id": mail_id(mid), "started_at": NOW.isoformat(), "stage": "relevance", "tokens": {"input": value}}
               for mid, value in [(130, 10), (130, None), (999, 9)]]
    web.site.archive.metrics = SimpleNamespace(records=lambda: (records, 0))
    ledger.begin("x", "relevance", Purpose.CUSTOMER, valuation(), mail_id(130))
    ledger.begin("y", "relevance", Purpose.CUSTOMER, valuation(), mail_id(130))
    ledger.settle("y", None)
    ledger.begin("z", "relevance", Purpose.CUSTOMER, valuation(), mail_id(999))
    result = efficiency.savings(web.site, ledger.attempts(), start, end, True)
    assert "300 Tokens" in result and "0.3000 USD (n=70)" in result
    assert "— USD" in efficiency.savings(web.site, [], start, end, True)
    assert not efficiency.savings(web.site, [], end, end, True)


def test_large_amounts_and_steps_stay_readable(web, tmp_path):
    """Regression 10.11.3: 12,345 points were shown as "1.234e+04", steps by their internal name."""
    from mailhelp.web.usage_site import stage_label

    ledger = UsageLedger(tmp_path / "ledger.jsonl", lambda: NOW)
    save_mail(web.store, 100, "A", "B", prefilter_rule="vip")
    save_mail(web.store, 101, "A", "B")
    ledger.begin("a", "relevance", Purpose.CUSTOMER, valuation(), mail_id(101))
    ledger.settle("a", 12.345)
    day = NOW - timedelta(days=1), NOW + timedelta(days=1)
    points = display(ledger.attempts()[0].points)
    assert float(ledger.attempts()[0].points) > 10_000
    for text in (efficiency.savings(web.site, ledger.attempts(), *day, False, stage_label),
                 efficiency.warning(ledger.attempts(), NOW, 5, stage_label)):
        assert points in text and "e+" not in text
        assert "Relevanzprüfung" in text and "relevance" not in text


def test_mails_unchanged_since_before_the_period_are_not_read(web, monkeypatch):
    """Regression 10.11.3: the page read two files of every stored mail, also for a period of one day."""
    save_mail(web.store, 100, "A", "B", prefilter_rule="vip")
    allowed = web.site.documents.permitted()
    monkeypatch.setattr(web.store, "peek_model", lambda *args: pytest.fail("read"))
    assert not efficiency.avoided(web.site, allowed, NOW + timedelta(days=30), NOW + timedelta(days=31))


def test_reuse_counts_only_in_its_own_period(web):
    save_mail(web.store, 100, "A", "B")
    web.store.save("history-" + mail_id(100), {"attempts": [{"analysis_round": 1, "reason": "fetch", "stages": [
        {"stage": "summary", "started_wall": (NOW + timedelta(days=shift)).timestamp(), "outcome": "completed",
         "duration_ms": 3, "calls": ["summary · reuse · mail"]} for shift in (-3, 0)]}]})
    allowed = web.site.documents.permitted()
    counts = efficiency.avoided(web.site, allowed, NOW - timedelta(days=1), NOW + timedelta(days=1))
    assert [count["reuse"] for (_, step), count in counts.items() if step == "summary"] == [1]


def test_spike(tmp_path):
    path = tmp_path / "ledger.jsonl"
    ledger = UsageLedger(path, lambda: now)
    for i in range(9):
        now = NOW - timedelta(days=i)
        ledger.begin(str(i), "summary", Purpose.CUSTOMER, valuation(revision=1 if i else 2))
        ledger.settle(str(i), 0.04 if not i else 0.01)
    ledger.begin("a", "summary", Purpose.CUSTOMER, valuation())
    notice = efficiency.warning(ledger.attempts(), NOW, None)
    assert "Punktebewertung geändert" in notice and notice.count("Hoher Tagesverbrauch") == 1
    assert efficiency.warning(UsageLedger(path).attempts(), NOW, None) == notice
    assert not efficiency.warning(ledger.attempts()[:1], NOW, None)
    assert "Warnschwelle" in efficiency.warning(ledger.attempts()[:1], NOW, 20)
    ledger2 = UsageLedger(tmp_path / "second", lambda: NOW)
    ledger2.begin("b", "summary", Purpose.CUSTOMER, valuation())
    ledger2.settle("b", 0.05)
    assert "geändert" not in efficiency.warning(ledger2.attempts() + ledger.attempts()[1:], NOW, None)


def test_slow_steps(web, tmp_path):
    from mailhelp.support.metrics import MetricsRecorder, MetricsSettings

    metrics = MetricsRecorder(tmp_path / "metrics.jsonl", MetricsSettings())
    web.site.archive.metrics = metrics
    metrics.observe("command_finished", {"queue_wait_ms": 10})
    metrics.observe("uid_loaded", {"duration_ms": 50, "size_bytes": 2000000})
    metrics.observe("write_checked", {"duration_ms": 12})
    assert {r["stage"] for r in metrics.stages.records()} == {"queue.small", "fetch.large", "provider_check.small"}
    rows = []
    for i in range(11):
        rows.append(dict(started_at=str(NOW + timedelta(seconds=i)), stage="summary", mail_id=mail_id(1),
                         outcome="completed", llm_ms=300 if i < 8 else 2400, parts={"anhaenge": 8}))
        rows.append({**rows[-1], "stage": "fetch.small", "duration_ms": 42, "llm_ms": 0})
    assert not efficiency.slow_steps(rows, set(), ZONE)
    assert not efficiency.slow_steps(rows[:-2], {mail_id(1)}, ZONE)
    metrics.stages.records = lambda: rows
    text = web.browser.request("GET", "/probleme").body.decode()
    assert "Drei langsame Fälle in Folge" in text and "KI-Verarbeitung" in text
    assert len(efficiency.slow_steps(rows, {mail_id(1)}, ZONE)) == 1
    assert "(Zusammenfassung)" in text and "mindestens 2,40 s" in text and "T08" not in text
    rows.append({**rows[-2], "llm_ms": 80})
    assert not efficiency.slow_steps(rows, {mail_id(1)}, ZONE)
    fetches = [{**rows[1], "stage": "fetch.large", "duration_ms": 100 if n < 8 else 5000} for n in range(11)]
    (notice,) = efficiency.slow_steps(fetches, {mail_id(1)}, ZONE)
    assert "Mailabruf (ab 1 MB)" in notice


def test_operations_stay_out_of_the_step_evaluation(tmp_path):
    """Regression 10.11.3: retrieval and queue times appeared as processing steps and in the run time of a mail."""
    from mailhelp.support.metrics import MetricsRecorder, MetricsSettings
    from mailhelp.support.stage_metrics import report

    metrics = MetricsRecorder(tmp_path / "metrics.jsonl", MetricsSettings())
    metrics.observe("write_checked", {"duration_ms": 9000, "mail_id": mail_id(1)})
    metrics.observe("stage_finished", {"stage": "completion", "mail_id": mail_id(1), "outcome": "completed",
                                       "started_wall": time.time(), "duration_ms": 5, "final": True})
    figures = report(metrics.stages)
    assert set(figures["stages"]) == {"completion"} and figures["total"]["sum_ms"] == 5


def test_adaptive_routing_and_guard(web, tmp_path):
    from mailhelp.config.loader import load_all
    from mailhelp.config.prompts import PromptStep
    from mailhelp.processing.analysis import Analyzer
    from mailhelp.processing.analysis_validation import ClassifiedRun
    from mailhelp.support.metrics import MetricsRecorder, MetricsSettings
    from tests.fakes.shared_core import shipped_configuration

    prompts = load_all(tmp_path, shipped_configuration(tmp_path))[4]
    with pytest.raises(ValueError, match="zwei"):
        PromptStep(system_prompt="x", adaptive=True)
    prompts.prompts["summary"] = PromptStep.model_validate(dict(system_prompt="test", adaptive=True,
        routes=[dict(provider="openrouter", model=m) for m in ("small", "large")]))
    assert prompts.prompts["summary"].model_dump()["adaptive"]
    calls = []

    def complete(model, params, system, payload, **kw):
        calls.append((model, kw["route_reason"]))
        return "call", "ok"

    analyzer = Analyzer(SimpleNamespace(complete=complete), prompts)

    def run(text, guard=lambda: None):
        return ClassifiedRun(analyzer, "summary", {"mail": text}, str, None, None, None, guard).run()

    for item in ["Hi", "Widerspruch im Vertrag", "uncertain", {"attachments": [{}]}, "x" * 6500]:
        assert run(item) == ("call", "ok")
    assert calls == [("small", "simple"), ("large", "conflict"), ("large", "uncertain"),
                     ("large", "attachment"), ("large", "long")]

    def denied():
        raise PermissionError

    with pytest.raises(PermissionError):
        run("conflict", denied)
    assert len(calls) == 5
    metrics = MetricsRecorder(tmp_path / "metrics.jsonl", MetricsSettings())
    web.site.archive.metrics = metrics
    metrics.observe("request_started", dict(call_id="call", stage="summary", model="large", route_reason="long"))
    metrics.observe("response_received", dict(call_id="call"))
    assert "Modellwahl · langer Text" in web.browser.request("GET", "/datenschutz").body.decode()
