"""9.9.2 (AP 04): every error names code, affected function, effect and next step in German and English.

Regression: until 9.9.1 an AI request the provider refused as invalid (HTTP 400, as with the response
schema in 9.8.7) was reported like every permanent adapter error: "Zugangsdaten und Kontostand beim
Anbieter prüfen" – a step that cannot help. Synthetic data and simulated services only.
"""
from __future__ import annotations

import time
from datetime import UTC, datetime

import httpx
import pytest

from mailhelp.config import Topic
from mailhelp.domain.mail import MailState
from mailhelp.domain.processing import ProcessingError, ProcessingStage, ValidationIssue
from mailhelp.i18n import Locale, use_locale
from mailhelp.i18n.en import EN
from mailhelp.llm.adapter import PermanentError, RetryPolicy
from mailhelp.mailbox.imap import FetchedMail
from mailhelp.persistence.storage import JsonStore
from mailhelp.processing.orchestrator import Orchestrator
from mailhelp.review.error_reporting import error_report
from mailhelp.support.access_problems import AccessProblem
from mailhelp.support.connection_health import ConnectionProblem
from mailhelp.support.diagnosis import DIAGNOSES, UNKNOWN, diagnose, llm_cause
from mailhelp.web.banners import render_banners
from mailhelp.web.problem_banners import ProblemFacts, problem_banners
from tests.fakes.shared_services import Notify

T0 = datetime(2026, 12, 18, 9, 0, tzinfo=UTC)
KEY = "sk-or-v1-synthetic-not-a-real-key"


def refused(status: int) -> PermanentError:
    """A refused request exactly as the retry policy raises it, with the provider's answer as its cause."""
    request = httpx.Request("POST", "https://openrouter.ai/api/v1/chat/completions",
                            headers={"Authorization": f"Bearer {KEY}"})
    response = httpx.Response(status, json={"error": {"message": f"schema rejected; key {KEY}"}}, request=request)

    def call():
        response.raise_for_status()
    with pytest.raises(PermanentError) as raised:
        RetryPolicy(0, 0, 0, lambda _delay: False).run(call)
    return raised.value


def failed_state(code="permanent_adapter_error", stage=ProcessingStage.EVENT_EXTRACTION, issues=()):
    return MailState.model_construct(
        id="a" * 24, error=ProcessingError(code=code, stage=stage, occurred_at=T0, retryable=False),
        processing_filed=False, processing_retry=None, processing_operation=None, validation_errors=list(issues),
        llm_call_ids=["call-1"])


@pytest.mark.parametrize(("status", "cause"), [
    (400, "llm_request_invalid"), (422, "llm_request_invalid"), (404, "llm_request_invalid"),
    (413, "llm_request_invalid"), (401, "llm_credentials_refused"), (403, "llm_credentials_refused"),
    (402, "llm_credit_exhausted"), (409, None)])
def test_the_status_of_a_refused_ai_request_names_its_cause(status, cause):
    assert llm_cause(refused(status), ProcessingStage.EVENT_EXTRACTION) == cause


def test_only_ai_steps_and_http_answers_get_an_ai_cause():
    assert llm_cause(refused(400), ProcessingStage.DUPLICATE_PRECHECK) is None  # a calendar read, not the AI
    assert llm_cause(PermanentError("ohne Ursache"), ProcessingStage.RELEVANCE) is None


def test_regression_an_invalid_ai_request_is_explained_as_such_in_the_pipeline(tmp_path):
    class Failing:
        def relevance(self, mail, topics):
            raise refused(400)
    topic = Topic(id="x", name="x", enabled=True, description="x")
    mail = FetchedMail("INBOX", 1, 41, b"From: sender@example.test\nSubject: Elternabend\n\nPrivat")
    with JsonStore(tmp_path / "data") as store:
        first = Orchestrator(Failing(), store, Notify(), 1, [topic], 1000).process(mail)
        assert first["error"]["code"] == "permanent_adapter_error"
        assert [issue["code"] for issue in first["validation_errors"]] == ["llm_request_invalid"]
        state = MailState.model_validate(store.load(f"mail-{first['id']}"))
        state.processing_operation = "retry"  # a manual retry fails the same way: one cause, not two
        store.save(f"mail-{first['id']}", state.model_dump(mode="json"))
        again = Orchestrator(Failing(), store, Notify(), 1, [topic], 1000, clock=lambda: time.time() + 9000)
        second = again.process(mail)
        assert [issue["code"] for issue in second["validation_errors"]] == ["llm_request_invalid"]
        report = error_report(MailState.model_validate(store.load(f"mail-{first['id']}")), "Elternabend", "UTC",
                              operator=True)
    assert report.diagnosis == "llm_request_invalid"
    assert "Kontostand" not in report.advice and "prompts.yaml" in report.advice


def issue(code, stage=ProcessingStage.EVENT_EXTRACTION):
    return ValidationIssue(stage=stage, code=code, occurred_at=T0)


def test_customer_and_operator_get_the_same_cause_but_only_the_operator_the_repair_place():
    state = failed_state(issues=[issue("missing_field"), issue("llm_credentials_refused")])
    customer = error_report(state, "Betreff", "UTC")
    operator = error_report(state, "Betreff", "UTC", operator=True)
    assert customer.diagnosis == operator.diagnosis == "llm_credentials_refused"
    assert customer.advice == "Den Betreiber informieren."
    assert "OPENROUTER_API_KEY" in operator.advice and "OPENROUTER_API_KEY" not in customer.advice
    assert customer.function == "KI-Auswertung der Mail"
    text = customer.text()
    assert "Diagnose: llm_credentials_refused" in text and "Fehlercode: permanent_adapter_error" in text
    assert KEY not in text and "schema rejected" not in text and "Privat" not in text
    # A cause of another step, or of an error that is not a refused request, does not apply.
    assert error_report(failed_state(issues=[issue("llm_request_invalid", ProcessingStage.RELEVANCE)]),
                        "B", "UTC").diagnosis == "permanent_adapter_error"
    assert error_report(failed_state("invalid_json", issues=[issue("llm_request_invalid")]),
                        "B", "UTC").diagnosis == "invalid_json"


def test_an_expired_grant_a_missing_target_and_an_invalid_ai_request_are_three_different_hints():
    grant = render_banners(problem_banners(ProblemFacts(connections=(ConnectionProblem(
        key="google_oauth", service="google_oauth", code="refresh_denied", first_seen=T0, last_seen=T0,
        sequence=1),)), "UTC", operator=False))
    target = render_banners(problem_banners(ProblemFacts(access=(
        AccessProblem("google_calendar", 1, "target_missing", T0),)), "UTC", operator=False))
    report = error_report(failed_state(issues=[issue("llm_request_invalid")]), "B", "UTC")
    assert "Die Freigabe gilt nicht mehr. Erneut verbinden und dasselbe Konto wählen." in grant
    assert "Das gewählte Ziel wurde gelöscht oder ist nicht mehr sichtbar." in target
    assert report.advice == "Den Betreiber informieren; die Mail bleibt erhalten."
    assert len({DIAGNOSES["refresh_denied"].remedy, DIAGNOSES["target_missing"].remedy, report.advice}) == 3
    with use_locale(Locale.EN):
        english = render_banners(problem_banners(ProblemFacts(access=(
            AccessProblem("google_calendar", 1, "target_missing", T0),)), "UTC", operator=False))
        assert "Choose an existing target." in english
        assert str(diagnose("llm_request_invalid").effect).startswith("This email is not analysed")


def test_every_diagnosis_is_complete_in_german_and_english():
    for code, item in [*DIAGNOSES.items(), ("unknown", UNKNOWN)]:
        assert item.code == code and item.function and item.effect and item.remedy
        for text in (item.function, item.effect, item.remedy, item.operator):
            assert not text or text in EN, (code, text)


def test_an_unknown_cause_gets_a_neutral_diagnosis():
    neutral = diagnose("etwas_neues")
    assert neutral is UNKNOWN and "nicht eindeutig zuordnen" in neutral.remedy
    assert neutral.steps(operator=False) == neutral.remedy
    assert neutral.steps(operator=True).endswith("Im Anwendungsprotokoll die Zeile zu diesem Zeitpunkt prüfen.")
    assert diagnose("target_pending").steps(operator=True) == diagnose("target_pending").remedy  # nothing extra
