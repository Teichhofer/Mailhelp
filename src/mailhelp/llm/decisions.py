"""Typed Jev decisions and standard relevance with an unclear-only LLM fallback."""
from __future__ import annotations

import hashlib
import json
import math
import re
import time
import uuid
from pathlib import Path
from typing import Annotated, Any, Literal, Protocol

import httpx
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, model_validator

from ..config import ConfigModel, Topic, read_yaml, validated_file
from ..domain.extraction import ActionRoute
from ..domain.relevance import Relevance
from ..i18n import de
from ..logging import EventLogger
from ..processing.analysis import Analyzer
from ..support.disclosure import kinds
from .openrouter import OpenRouterClient, RateLimitExceeded


class ChoiceQuestion(ConfigModel):
    type: Literal["choice"] = "choice"
    instructions: str = Field(min_length=1)
    criteria: dict[str, str] = Field(min_length=2, max_length=26)


class NoulQuestion(ConfigModel):
    type: Literal["noul"] = "noul"
    instructions: str = Field(min_length=1)
    criteria: dict[Literal["true", "false"], str]

    @model_validator(mode="after")
    def both_criteria(self) -> NoulQuestion:
        if set(self.criteria) != {"true", "false"}:
            raise ValueError("noul benötigt true und false")
        return self


class ScoreQuestion(ConfigModel):
    type: Literal["score"] = "score"
    instructions: str = Field(min_length=1)
    criteria: list[str] = Field(min_length=2, max_length=26)


Question = Annotated[ChoiceQuestion | NoulQuestion | ScoreQuestion, Field(discriminator="type")]
QUESTIONS = TypeAdapter(dict[str, Question])
Probability = Annotated[float, Field(ge=0, le=1, allow_inf_nan=False)]


class DecisionAnswer(BaseModel):
    model_config = ConfigDict(extra="ignore", strict=True)
    type: Literal["choice", "noul", "score"]
    choice: str | None = None
    noul: Probability | None = None
    score: Annotated[float, Field(ge=0, le=25, allow_inf_nan=False)] | None = None
    confidence: Probability | None = None
    probabilities: dict[str, Probability] | None = None


class DecisionResponseError(ValueError):
    """Content-free diagnostic for untrusted provider output."""


def validate_answers(raw: Any, questions: dict[str, Question], *, require_id: bool = True) -> None:
    # Ollama's local /v1/systemone answers without an id; OpenRouter always has one.
    if not isinstance(raw, dict) or (require_id and (not isinstance(raw.get("id"), str) or not raw["id"])):
        raise DecisionResponseError("Ungültige Decision-Antworthülle")
    answers = raw.get("answers")
    if not isinstance(answers, dict) or set(answers) != set(questions):
        raise DecisionResponseError("Decision-Antworten passen nicht zu den Fragen")
    for name, question in questions.items():
        try:
            answer = DecisionAnswer.model_validate(answers[name])
            if answer.type != question.type:
                raise ValueError("type")
            if question.type == "noul":
                if answer.noul is None:
                    raise ValueError("noul")
                continue
            keys = (set(question.criteria) if question.type == "choice"
                    else {str(index) for index in range(len(question.criteria))})
            if (answer.probabilities is None or set(answer.probabilities) != keys
                    or not math.isclose(sum(answer.probabilities.values()), 1, abs_tol=0.01)
                    or answer.confidence is None):
                raise ValueError("probabilities")
            if question.type == "choice":
                if answer.choice not in keys:
                    raise ValueError("choice")
            elif answer.score is None or answer.score > len(question.criteria) - 1:
                raise ValueError("score")
        except ValueError as exc:
            raise DecisionResponseError("Ungültige typisierte Decision-Antwort") from exc


class DecisionClient(OpenRouterClient):
    """Reuse bounded HTTP retries, credentials and resource ownership only."""

    endpoint = "https://openrouter.ai/api/alpha/decisions"

    def decide(self, model: str, state: Any, questions: dict[str, Any],
               *, stage: str, max_payload_bytes: int) -> tuple[str, dict[str, Any]]:
        validated = QUESTIONS.validate_python(questions)
        if not 1 <= len(validated) <= 64:
            raise ValueError("Eine Decision-Anfrage benötigt 1 bis 64 Fragen")
        request = {"model": model, "state": state,
                   "questions": {name: value.model_dump() for name, value in validated.items()}}
        if len(json.dumps(request, ensure_ascii=False).encode("utf-8")) > max_payload_bytes:
            raise ValueError("Decision-Payload überschreitet max_llm_payload_bytes")
        call_id = str(uuid.uuid4())
        started = time.perf_counter()

        def invoke() -> httpx.Response:
            # Charge every network attempt against the shared rate limit.
            with self._state_lock:
                now = self.clock()
                calls = sorted(value for value in self.load_calls() if now - value < 60)
                if len(calls) >= self.limit:
                    raise RateLimitExceeded(calls[0] + 60)
                calls.append(now)
                self.save_calls(calls)
            response = self.client.post(self.endpoint, headers=self._headers(call_id), json=request)
            self._raise_for_status(response)
            return response

        def begin(number: int) -> None:
            self.logger.llm_event("request_started", request=request, stage=stage,
                                  model=model, call_id=call_id, attempt=number, backend="OpenRouter Decisions",
                                  data_types=kinds(request, stage))

        try:
            response = self.policy.run(invoke, begin)
            try:
                raw = response.json()
            except ValueError as exc:
                raise DecisionResponseError("Decision-Antwort ist kein JSON") from exc
            self.logger.llm_event("response_received", response=raw, stage=stage,
                                  model=model, call_id=call_id, http_status=response.status_code,
                                  duration_ms=round((time.perf_counter() - started) * 1000, 3))
            self._validate_answers(raw, validated)
            return call_id, raw
        except Exception as exc:
            self.logger.llm_event("request_failed", stage=stage, model=model,
                                  call_id=call_id, error_type=type(exc).__name__)
            raise


    @staticmethod
    def _validate_answers(raw: Any, questions: dict[str, Question]) -> None:
        validate_answers(raw, questions)


class DecisionPrompts(ConfigModel):
    model: str = Field(min_length=1, pattern=r"^[^<>\s]+$")
    topic_threshold: Probability = 0.5
    # Jev reads the mail text only up to this length; links are removed first.
    max_mail_characters: int = Field(default=8000, ge=500, le=100000)
    topic_guidance: dict[str, str] = Field(default_factory=dict)
    prompts: dict[str, dict[str, Question]]

    @model_validator(mode="after")
    def required_templates(self) -> DecisionPrompts:
        required = {"relevance": {"decision", "topic_match"},
                    "action_router": {"action_state", "task_count", "event_count"}}
        if set(self.prompts) != set(required):
            raise ValueError("Decision-Vorlagen benötigen relevance und action_router")
        for stage, names in required.items():
            if set(self.prompts[stage]) != names:
                raise ValueError("Unvollständige Decision-Fragen")
        expected = {
            ("relevance", "decision"): {"relevant", "irrelevant", "unclear"},
            ("relevance", "topic_match"): {"match", "no_match", "unclear"},
            ("action_router", "action_state"): {"none", "task", "event", "task_and_event", "unclear"},
            ("action_router", "task_count"): {str(index) for index in range(21)},
            ("action_router", "event_count"): {str(index) for index in range(21)},
        }
        for (stage, name), keys in expected.items():
            question = self.prompts[stage][name]
            if not isinstance(question, ChoiceQuestion) or set(question.criteria) != keys:
                raise ValueError("Decision-Auswahl passt nicht zum Anwendungsschema")
        return self


def load_decision_prompts(path: Path) -> DecisionPrompts:
    return validated_file(path, DecisionPrompts, read_yaml(path))


_LINK = re.compile(r"https?://\S+")
# Lines left over from link footnotes and separators, e.g. "[1]", "Links:", "-----".
_NOISE = re.compile(r"Links:|[\[\]\d\s=_-]+")


def _slim(text: str) -> str:
    """*text* without links, link footnotes and repeated blank lines."""
    lines = [line.rstrip() for line in _LINK.sub("", text).splitlines()
             if not _NOISE.fullmatch(line.strip())]
    return "\n".join(line for index, line in enumerate(lines)
                     if line or (index and lines[index - 1])).strip()


def _cut(text: str, limit: int) -> str:
    return text[:limit] + "\n[gekürzt]" if len(text) > limit else text


def jev_mail(mail: dict[str, Any], limit: int) -> dict[str, Any]:
    """The part of a prepared mail Jev needs for relevance: sender, subject, date, text, attachment texts.

    Jev rejects requests above 32,000 tokens for state plus the longest question,
    and irrelevant state lowers its accuracy, so links and link footnotes are
    removed and all texts together are cut to *limit* characters. A quarter stays
    reserved for attachments: without them a forwarded document looked empty (11.0.7).
    """
    headers = mail.get("headers") or {}
    files = [(str(item.get("filename") or ""), text) for item in mail.get("extracted_attachments") or []
             if (text := _slim(str(item.get("text") or "")))]
    text = _slim(mail.get("text", ""))
    room = limit - min(sum(len(content) for _name, content in files), limit // 4)
    result: dict[str, Any] = {key: headers.get(key, "") for key in ("from", "subject", "date")}
    result["text"] = _cut(text, room)
    left = limit - min(len(text), room)
    attachments = []
    for name, content in files:
        if left <= 0:
            break
        attachments.append({"filename": name, "text": _cut(content, left)})
        left -= len(content)
    return result | ({"attachments": attachments} if attachments else {})


class Decider(Protocol):
    logger: EventLogger

    def decide(self, model: str, state: Any, questions: dict[str, Any],
               *, stage: str, max_payload_bytes: int) -> tuple[str, dict[str, Any]]:
        """Call id and the validated answers to the closed questions."""


class DecisionAnalyzer:
    """Only classification/routing; generative stages stay with Analyzer."""

    def __init__(self, client: Decider, prompts: DecisionPrompts,
                 max_payload_bytes: int) -> None:
        self.client, self.prompts, self.max_payload_bytes = client, prompts, max_payload_bytes

    def relevance(self, mail: dict[str, Any], topics: list[Topic]) -> tuple[str, Relevance]:
        enabled = [topic for topic in topics if topic.enabled]
        templates = self.prompts.prompts["relevance"]
        questions = {"decision": templates["decision"].model_dump()}
        for index, topic in enumerate(enabled):
            question = templates["topic_match"].model_dump()
            question["instructions"] += (
                f"\nBewerte ausschließlich topics[{index}]: "
                + json.dumps(topic.model_dump(), ensure_ascii=False)
                + "\nJev-spezifische Präzisierung: "
                + self.prompts.topic_guidance.get(topic.id, "Keine zusätzliche Präzisierung."))
            questions[f"topic_{index}"] = question
        # The topic guidance is part of each topic question, not of the shared state.
        call, raw = self.client.decide(
            self.prompts.model, {"mail": jev_mail(mail, self.prompts.max_mail_characters),
                                 "topics": [topic.model_dump(exclude={"enabled"}) for topic in enabled]},
            questions, stage="relevance", max_payload_bytes=self.max_payload_bytes)
        answers = raw["answers"]
        decision = answers["decision"]["choice"]
        ids, uncertain = [], []
        for index, topic in enumerate(enabled):
            answer = answers[f"topic_{index}"]
            choice = answer["choice"]
            if choice == "unclear" or answer["probabilities"][choice] < self.prompts.topic_threshold:
                uncertain.append(topic.id)
            elif choice == "match":
                ids.append(topic.id)
        contradiction = ((decision == "irrelevant" and bool(ids))
                         or (decision == "relevant" and not ids))
        if contradiction or uncertain:
            decision = "unclear"
        reason = de("Decision-Modell: typisierte Relevanz- und Themenentscheidung.")
        if contradiction:
            reason += " " + de("Widerspruch zwischen Gesamtentscheidung und Themenzuordnung.")
        if uncertain:
            reason += " " + de("Unsichere Themen: {p0}.", p0=", ".join(uncertain))
        return call, Relevance(decision=decision, topic_ids=ids, reason=reason)

    def action_route(self, mail: dict[str, Any]) -> tuple[str, ActionRoute]:
        questions = {name: value.model_dump()
                     for name, value in self.prompts.prompts["action_router"].items()}
        call, raw = self.client.decide(self.prompts.model, {"mail": mail}, questions,
                                     stage="action_router", max_payload_bytes=self.max_payload_bytes)
        answers = raw["answers"]
        return call, ActionRoute(
            action_state=answers["action_state"]["choice"],
            task_count=int(answers["task_count"]["choice"]),
            event_count=int(answers["event_count"]["choice"]),
            reason=de("Decision-Modell: typisierte Aktionsart und Kandidatenzahlen."))


def load_relevance_prompts(directory: Path) -> DecisionPrompts:
    """Use editable Jev configuration, or the packaged template if absent."""
    path = directory / "decisions_prompts.yaml"
    if not path.exists():
        path = Path(__file__).parents[1] / "defaults" / "decisions_prompts.yaml"
    return load_decision_prompts(path)


def relevance_fingerprint(previous: str, prompts: DecisionPrompts) -> str:
    """Track relevant Jev configuration without experimental action routing."""
    configuration = {"policy": "jev_relevance_unclear_fallback_v2", "previous": previous,
                     "model": prompts.model, "topic_threshold": prompts.topic_threshold,
                     "max_mail_characters": prompts.max_mail_characters,
                     "topic_guidance": prompts.topic_guidance,
                     "relevance": {key: value.model_dump()
                                   for key, value in prompts.prompts["relevance"].items()}}
    return hashlib.sha256(json.dumps(configuration, sort_keys=True).encode()).hexdigest()


class JevRelevanceAnalyzer(Analyzer):
    """Override relevance only; inherit every subsequent LLM stage unchanged."""

    def __init__(self, *args: Any, decisions: DecisionAnalyzer, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.decisions = decisions

    def relevance(self, mail: dict[str, Any], topics: list[Topic]) -> tuple[str, Relevance]:
        if self.suspicious_link_bait(mail):
            return super().relevance(mail, topics)
        call, result = self.decisions.relevance(mail, topics)
        logger = self.decisions.client.logger
        logger.event("INFO", "decisions", "jev_relevance_completed",
                     call_id=call, decision=result.decision)
        if result.decision != "unclear":
            self.last_relevance_source = "JEV"
            return call, result
        logger.event("INFO", "decisions", "relevance_fallback_started", jev_call_id=call)
        fallback_call, fallback = super().relevance(mail, topics)
        logger.event("INFO", "decisions", "relevance_fallback_completed",
                     jev_call_id=call, call_id=fallback_call, decision=fallback.decision)
        self.last_relevance_source = "JEV → Standard-LLM-Fallback"
        return fallback_call, fallback
