from datetime import timedelta
from types import SimpleNamespace

from mailhelp.usage.ledger import Purpose, UsageLedger
from mailhelp.web import efficiency
from tests.fakes.shared_web_actions import web as web
from tests.scenarios.web_scenario import NOW, mail_id, save_mail
from tests.usage.test_usage_ledger import valuation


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
    assert "Tokens 300" in result and "USD 0.3 (n=70)" in result
    assert "USD —" in efficiency.savings(web.site, [], start, end, True)
    assert not efficiency.savings(web.site, [], end, end, True)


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
    assert not efficiency.slow_steps(rows, set())
    assert not efficiency.slow_steps(rows[:-2], {mail_id(1)})
    metrics.stages.records = lambda: rows
    text = web.browser.request("GET", "/probleme").body.decode()
    assert "Drei langsame Fälle in Folge" in text and "KI-Verarbeitung" in text
    assert len(efficiency.slow_steps(rows, {mail_id(1)})) == 1
    rows.append({**rows[-2], "llm_ms": 80})
    assert not efficiency.slow_steps(rows, {mail_id(1)})


def test_adaptive_routing_and_guard(web, tmp_path):
    import pytest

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
    assert "Modellwahl · long" in web.browser.request("GET", "/datenschutz").body.decode()
