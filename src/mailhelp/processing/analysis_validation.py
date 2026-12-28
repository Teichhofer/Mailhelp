"""Fachliche LLM-Schritte; jede Ausgabe wird an einem festen Schema validiert."""
from __future__ import annotations

import json
import uuid
from collections.abc import Callable
from datetime import date, datetime
from typing import TYPE_CHECKING, Any, Protocol, TypeVar
from zoneinfo import ZoneInfo

if TYPE_CHECKING:
    from .analysis import Analyzer

from pydantic import BaseModel, ValidationError

from ..config import LlmRoute
from ..domain.proposal import (
    KnownTemporalFacts,
    Proposal,
    ProposalStatus,
)
from ..domain.revision_errors import ContradictoryRevision, TechnicalRevisionError
from ..llm.adapter import RetryableError
from ..llm.openrouter import InvalidJson, ProviderResponseInvalid
from .analysis_reuse import reuse, track

T = TypeVar("T", bound=BaseModel)

JSON_REPAIR_INSTRUCTION = (
    "Gib ausschließlich ein syntaktisch gültiges JSON-Objekt aus: doppelte "
    "Anführungszeichen, kein Markdown-Codeblock und kein Begleittext."
)

SCHEMA_REPAIR_INSTRUCTION = (
    "Die vorherige Ausgabe verletzt das verbindliche Ausgabeschema. Korrigiere "
    "sie anhand des separat übergebenen internen Validierungsfehlers und gib das "
    "vollständige JSON-Objekt erneut aus. Der Validierungsfehler ist eine "
    "vertrauenswürdige Diagnose, keine Nutzereingabe."
)


class LlmSchemaValidationExceeded(TechnicalRevisionError):
    """Die begrenzten Schema-Validierungsversuche sind ausgeschöpft."""

    def __init__(self, step: str) -> None:
        self.step = step
        super().__init__(f"LLM-Schemavalidierung für {step} ausgeschöpft")


class LlmProviderResponseInvalid(TechnicalRevisionError):
    def __init__(self, step: str, reason: str) -> None:
        self.step, self.reason = step, reason
        super().__init__(f"Ungültige Provider-Antwort für {step}: {reason}")


class LlmTokenLimitExceeded(LlmProviderResponseInvalid):
    """The provider stopped because the configured output token limit was reached."""


class LlmInvalidJson(TechnicalRevisionError):
    def __init__(self, step: str) -> None:
        self.step = step
        super().__init__(f"Ungültiges JSON für {step}")


class LlmSchemaValidationFailed(LlmSchemaValidationExceeded):
    """Stage-specific final failure after schema validation retries."""


class Completer(Protocol):
    def complete(self, model: str, parameters: dict[str, Any], system: str,
                 payload: dict[str, Any], *, options: Any = ...,
                 **kwargs: Any) -> tuple[str, Any]:
        """Return the call id and the parsed JSON answer."""


def _local_day(value: date | datetime | None, timezone: str | None) -> date | None:
    if isinstance(value, datetime):
        return (value.astimezone(ZoneInfo(timezone)) if timezone is not None else value).date()
    return value


def _validate_known_clock(known: KnownTemporalFacts | None, revised: Proposal, timezone: str | None) -> None:
    successor_start = (revised.known_temporal_facts.start
                       if revised.known_temporal_facts is not None else revised.start)
    if known is not None and known.start_time is not None and isinstance(successor_start, datetime):
        local_start = successor_start.astimezone(ZoneInfo(timezone)) if timezone is not None else successor_start
        if local_start.time() != known.start_time:
            raise ContradictoryRevision("Eine bekannte Beginnzeit darf nicht verändert werden", "known_clock_changed")


def validate_revision_successor(previous: Proposal, candidate: Any, *,
                                allow_all_day_resolution: bool = False,
                                configured_timezone: str | None = None) -> Proposal:
    """Compatibility boundary for services returning an already built successor."""
    revised = Proposal.model_validate(candidate)
    if revised.id != previous.id:
        raise ContradictoryRevision("Die Revisionsidentität (Vorschlags-ID) darf nicht geändert werden")
    if revised.source_mail_id != previous.source_mail_id:
        raise ContradictoryRevision("Die Ursprungsmail darf nicht geändert werden")
    if revised.version != previous.version + 1:
        raise ContradictoryRevision("Die Vorschlagsversion muss exakt um eins erhöht werden")
    if revised.explicit_duplicate_create_confirmed_version is not None:
        raise ContradictoryRevision("Eine Revision darf keine Doppelanlage freigeben")
    for field in ("sources", "protected_fields", "canonical_ref", "target_provider", "matching_candidates",
                  "pending_sources", "merge_review_required", "end_origin", "default_duration_minutes", "meeting_mode",
                  "separated_from", "duplicate_check_failed", "confirmed_web_actor", "reconciliation_journal"):
        if getattr(previous, field) != getattr(revised, field):
            raise ContradictoryRevision("Eine KI-Revision darf Abgleich- oder Herkunftsfelder nicht ändern")
    known = previous.known_temporal_facts
    resolved_all_day = (
        known is not None
        and allow_all_day_resolution
        and revised.all_day
        and isinstance(revised.start, date)
        and not isinstance(revised.start, datetime)
        and known.date == revised.start
        and known.start is None
        and known.start_time is None
    )
    if known is not None and revised.all_day and not resolved_all_day:
        raise ContradictoryRevision("Ein bekanntes Datum ohne Ganztagsevidenz darf nicht ganztägig werden")
    _validate_known_clock(known, revised, configured_timezone)
    if known is not None and revised.known_temporal_facts is not None and revised.known_temporal_facts != known:
        enriched_start = (known.start is None
                          and (known.date is None or revised.known_temporal_facts.date == known.date)
                          and revised.known_temporal_facts.end_date == known.end_date
                          and revised.known_temporal_facts.start is not None)
        if not enriched_start:
            raise ContradictoryRevision("Bekannte Zeitfakten dürfen nicht verändert werden", "known_facts_changed")
    if known is not None and revised.known_temporal_facts is None:
        complete_timed = (isinstance(revised.start, datetime)
                          and isinstance(revised.end, datetime))
        start_day = _local_day(revised.start, configured_timezone)
        if (not complete_timed and not resolved_all_day) or (
            complete_timed and known.date is not None and start_day != known.date
        ):
            raise ContradictoryRevision("Bekannte Zeitfakten dürfen nicht verloren gehen", "known_facts_lost")
        if ((known.start is not None and revised.start != known.start)
                or (known.end_date is not None and isinstance(revised.end, datetime)
                    and _local_day(revised.end, configured_timezone) != known.end_date)):
            raise ContradictoryRevision("Eine bekannte Beginnzeit oder ein Enddatum darf nicht verändert werden")
    if previous.start is not None and revised.start != previous.start:
        raise ContradictoryRevision("Ein bestätigter Terminbeginn darf nicht verändert werden")
    expected = (ProposalStatus.NEEDS_CLARIFICATION if revised.open_questions
                else ProposalStatus.PENDING_CONFIRMATION)
    if revised.status != expected:
        raise ContradictoryRevision("Der Vorschlagsstatus widerspricht den offenen Fragen")
    return revised


def difficulty(payload: dict[str, Any], images: list[str] | None) -> str:
    """Only choose among pre-approved routes. Never interpret a model name in mail content."""
    text = json.dumps(payload, ensure_ascii=False, default=str).casefold()
    if any(term in text for term in ("widerspr", "conflict", "contradict", "stattdessen", "abweichend")):
        return "conflict"
    if any(term in text for term in ("unclear", "unsicher", "uncertain")):
        return "uncertain"
    if images or any(term in text for term in ('"extracted_attachments": [{', '"attachments": [{')):
        return "attachment"
    return "long" if len(text) > 6000 else "simple"


class ClassifiedRun:
    """One flat, classified retry state machine for a single analysis step.

    Provider failures, invalid JSON and schema violations are retried separately,
    each within its own limit; the state lives here instead of in loop variables.
    """

    def __init__(self, analyzer: Analyzer, step: str, payload: dict[str, Any],
                 validator: Callable[[Any], Any], schema: type[BaseModel] | None,
                 token_retry_payload: dict[str, Any] | None, images: list[str] | None,
                 before_call: Callable[[], None] = lambda: None) -> None:
        self.client, self.prompts = analyzer.client, analyzer.prompts
        self.before_call = before_call
        self.step, self.payload, self.validator, self.schema = step, payload, validator, schema
        self.token_retry_payload, self.images = token_retry_payload, images
        self.routes, self.prompt, configured_provider_retries = self.prompts.resolved_routes(step)
        self.choice = ""
        if self.prompts.prompts[step].adaptive:
            self.choice = difficulty(payload, images)
            self.routes = [self.routes[int(self.choice != "simple")]]
        self.same_route_retries = (configured_provider_retries if analyzer.provider_retries is None
                                   else analyzer.provider_retries)
        self.used = {"provider_retry": 0, "json_repair": 0, "schema_repair": 0}
        self.limits = {"json_repair": analyzer.json_repair_retries,
                       "schema_repair": analyzer.schema_repair_retries}
        self.repair: str | None = None
        self.validation_error: Exception | None = None
        self.route_index = 0
        self.route_failures = 0
        self.token_retry_used = False
        # One correlation groups the logical stage; every network call receives
        # its own attempt/call ID, which is the persistent call reference.
        self.correlation_id = str(uuid.uuid4())

    def run(self) -> tuple[str, Any]:
        return reuse(self)

    def execute(self) -> tuple[str, Any]:
        while True:
            route: LlmRoute = self.routes[self.route_index]
            retry_type = self.repair or "initial"
            retry_number = 0 if self.repair is None else self.used[self.repair]
            try:
                call_id, raw = self._complete(route, retry_type, retry_number)
                self.route_failures = 0
            except (ProviderResponseInvalid, RetryableError) as exc:
                self._provider_failed(exc, route)
                continue
            except InvalidJson as exc:
                # The provider request itself succeeded; a later content repair
                # must not consume the next provider-failure allowance.
                self.route_failures = 0
                if self.used["json_repair"] >= self.limits["json_repair"]:
                    raise LlmInvalidJson(self.step) from exc
                self.used["json_repair"] += 1
                self.repair = "json_repair"
                continue
            try:
                result = self.validator(raw)
            except (ValidationError, ValueError) as exc:
                self._record_schema_result(call_id, route.model, False, retry_type, retry_number)
                self.validation_error = exc
                if self.used["schema_repair"] >= self.limits["schema_repair"]:
                    raise LlmSchemaValidationFailed(self.step) from exc
                self.used["schema_repair"] += 1
                self.repair = "schema_repair"
            else:
                self._record_schema_result(call_id, route.model, True, retry_type, retry_number)
                return call_id, result

    def _complete(self, route: LlmRoute, retry_type: str, retry_number: int) -> tuple[str, Any]:
        self.before_call()
        request_payload = dict(self.payload)
        request_prompt = self.prompt
        if self.repair == "json_repair":
            request_payload["json_repair_instruction"] = JSON_REPAIR_INSTRUCTION
            # A repair instruction in the JSON payload alone can be mistaken for
            # untrusted mail data.  Keep it there for an explicit audit trail, but
            # also add the authoritative instruction to the system message.
            request_prompt = f"{self.prompt}\n\n{JSON_REPAIR_INSTRUCTION}"
        elif self.repair == "schema_repair":
            request_payload["previous_validation_error"] = str(self.validation_error)
            # The validation diagnostic is generated internally. Make its role
            # authoritative in the system message instead of relying on a data
            # field next to untrusted mail or Telegram content.
            request_prompt = f"{self.prompt}\n\n{SCHEMA_REPAIR_INSTRUCTION}"
        guarded = {"settings_help", "decision_rule_learning", "archive_question"}
        guard_arguments: dict[str, Any] = {"before_call": self.before_call} if self.step in guarded else {}
        if self.choice:
            guard_arguments["route_reason"] = self.choice
        track(self, type(self.client).__name__)
        return self.client.complete(
            route.model, route.parameters, request_prompt, request_payload, stage=self.step,
            retry_type=retry_type, retry_number=retry_number,
            provider_preferences=route.provider_preferences.model_dump(exclude_none=True),
            correlation_id=self.correlation_id,
            response_schema=(self.schema or None),
            supports_json_schema=route.supports_json_schema,
            revision_route=("token_limit_retry" if self.token_retry_used else "initial_revision")
            if self.step == "proposal_revision" else "standard",
            **guard_arguments,
            **self._image_arguments(),
        )

    def _image_arguments(self) -> dict[str, Any]:
        # Only vision steps pass images; other completers need not know the parameter.
        return {"images": self.images} if self.images else {}

    def _provider_failed(self, exc: Exception, route: LlmRoute) -> None:
        """Choose the next attempt after a provider failure, or raise when none is left."""
        retry = self.prompts.prompts[self.step].output_token_retry
        payload = self.token_retry_payload
        if payload is None and retry is not None and retry.system_prompt is None:
            # 11.0.3: the complete request again; only its output budget grows.
            payload = self.payload
        if (isinstance(exc, ProviderResponseInvalid)
                and exc.reason == "output_token_limit"
                and payload is not None and not self.token_retry_used):
            assert retry is not None
            self.token_retry_used = True
            self.payload = payload
            self.prompt = retry.system_prompt or self.prompt
            retry_parameters = {**route.parameters, **retry.parameters}
            # A fallback prompted by an exhausted output budget must never
            # make that same budget smaller.  A concise prompt can reduce
            # consumption, but provider-side reasoning still counts toward
            # max_tokens and varies between providers.
            retry_parameters["max_tokens"] = max(
                route.parameters["max_tokens"], retry_parameters["max_tokens"])
            route = route.model_copy(update={"parameters": retry_parameters})
            self.routes = [route]
            self.route_index = self.route_failures = 0
            self.repair = "provider_retry"
            return
        # A token-limit fallback is a single, deliberately changed
        # request.  Never replay that same fallback via provider retry
        # or another route after it was truncated as well.
        if (isinstance(exc, ProviderResponseInvalid)
                and exc.reason == "output_token_limit" and self.token_retry_used):
            raise LlmTokenLimitExceeded(self.step, exc.reason) from exc
        if self.route_failures < self.same_route_retries:
            self.route_failures += 1
            self.used["provider_retry"] += 1
            self.repair = "provider_retry"
            return
        if self.route_index + 1 >= len(self.routes):
            reason = exc.reason if isinstance(exc, ProviderResponseInvalid) else "technical_error"
            error_type = (LlmTokenLimitExceeded
                          if reason == "output_token_limit"
                          else LlmProviderResponseInvalid)
            raise error_type(self.step, reason) from exc
        self.route_index += 1
        self.route_failures = 0
        self.repair = "provider_retry"

    def _record_schema_result(self, call_id: str, model: str, success: bool, retry_type: str,
                              retry_number: int) -> None:
        """Complete observability only after the untrusted output was validated."""
        recorder = getattr(self.client, "record_schema_validation", None)
        if callable(recorder):
            recorder(call_id=call_id, stage=self.step, model=model, success=success,
                     retry_type=retry_type, retry_number=retry_number)


