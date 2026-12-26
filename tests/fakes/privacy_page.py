"""Export form, personal context and AI receipts of the privacy page (synthetic data only)."""
from __future__ import annotations

from mailhelp.llm.openrouter import _correlation
from mailhelp.support.disclosure import kinds
from mailhelp.support.metrics import MetricsRecorder, MetricsSettings
from mailhelp.web import personal_export
from tests.fakes.shared_web_actions import MAIL1
from tests.scenarios.web_scenario import NOW, mail_id

PATH = personal_export.PATH
OTHER = "b" * 24


def context(web):
    key = "a" * 32
    web.store.save("context", {"entries": {key: {"id": key, "kind": "institution", "name": "Schulbüro",
        "aliases": ["Schule", "post@schule.example", "vertretung@schule.example"], "released": True,
        "created_at": NOW.isoformat(), "updated_at": NOW.isoformat()}}})


def recorder(web):
    metrics = MetricsRecorder(web.store.directory / "metrics.jsonl", MetricsSettings())
    web.site.archive.metrics = metrics
    for call, backend, event, mid in (("local", "Ollama", "response_received", MAIL1),
                                      ("external", "OpenRouter", "response_received", MAIL1),
                                      ("interrupted", "OpenRouter", "request_failed", MAIL1),
                                      ("hidden", "OpenRouter", "response_received", mail_id(999)),
                                      ("pending", "OpenRouter", "", None)):
        payload = {"mail": {"internal_id": mid, "extracted_attachments": [{"filename": "private.pdf"}]}}
        metrics.observe("request_started", {"call_id": call, "backend": backend, "model": "model-" + call,
                                            "stage": "summary", **_correlation(payload), "data_types": kinds(payload, "summary")})
        if event:
            metrics.observe(event, {"call_id": call})
    web.store.save("history-" + MAIL1, {"attempts": [{"analysis_round": 1, "reason": "new", "stages": [{
        "stage": "summary", "started_wall": NOW.timestamp(), "outcome": "ok", "duration_ms": 3,
        "calls": ["summary · reuse · mail", "summary · OpenRouter · mail"]}]}]})
    return metrics


def form(web, operation="download"):
    return web.form("/datenschutz", action=PATH, operation=operation)


def post(web, fields, **changes):
    return web.browser.request("POST", PATH, {**fields, **changes})
