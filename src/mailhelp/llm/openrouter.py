"""Begrenzter OpenRouter-Client mit Timeouts, Wiederholung und Rate-Limit."""
from __future__ import annotations

import hashlib
import json
import time
import traceback
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from threading import Lock
from typing import Any, cast
from urllib.parse import urlsplit

import httpx
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from pydantic.json_schema import GenerateJsonSchema, JsonSchemaValue
from pydantic_core import core_schema

from ..logging import EventLogger, NullLogger
from ..support.disclosure import kinds
from ..usage.valuations import UsageMeter
from .adapter import RetryPolicy


class RateLimitExceeded(RuntimeError):
    def __init__(self, next_allowed_at: float) -> None:
        self.next_allowed_at = next_allowed_at
        moment = datetime.fromtimestamp(next_allowed_at, UTC).isoformat()
        super().__init__(f"OpenRouter-Aufruflimit erreicht; naechster Aufruf {moment}")


class OpenRouterResponseError(ValueError):
    """OpenRouter returned a successful HTTP response without usable JSON output."""


class ProviderResponseInvalid(OpenRouterResponseError):
    """The provider envelope is incomplete or structurally invalid."""

    def __init__(self, reason: str) -> None:
        self.reason = reason
        super().__init__(f"OpenRouter chat/completions: provider_response_invalid ({reason})")


class InvalidJson(OpenRouterResponseError):
    """The provider supplied content, but it is not syntactically valid JSON."""

    def __init__(self) -> None:
        super().__init__("OpenRouter chat/completions: invalid_json")


def _raise_for_status(response: httpx.Response) -> None:
    """Raise with a service-specific, secret-free authentication diagnostic."""
    try:
        response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        if response.status_code == 401:
            cast(Any, exc).safe_detail = (
                "OpenRouter: Authentifizierungsfehler "
                "(OPENROUTER_API_KEY wurde abgelehnt)"
            )
        raise


class OpenRouterMessage(BaseModel):
    model_config = ConfigDict(extra="ignore", strict=True)
    content: str = Field(min_length=1)


class OpenRouterChoice(BaseModel):
    model_config = ConfigDict(extra="ignore", strict=True)
    message: OpenRouterMessage
    finish_reason: str | None = None


class OpenRouterResponse(BaseModel):
    model_config = ConfigDict(extra="ignore", strict=True)
    id: str = Field(min_length=1)
    choices: list[OpenRouterChoice] = Field(min_length=1)
    provider: str | None = None


@dataclass(frozen=True)
class OpenRouterOptions:
    """Optional transport, retry, budget and logging settings for ``OpenRouterClient``."""

    initial_backoff: float = 1
    max_backoff: float = 8
    clock: Callable[[], float] = time.time
    load_calls: Callable[[], list[float]] | None = None
    save_calls: Callable[[list[float]], None] | None = None
    stopped: Callable[[float], bool] | None = None
    logger: EventLogger | None = None
    base_url: str = "https://openrouter.ai/api/v1"
    meter: UsageMeter | None = None


@dataclass(frozen=True)
class CompletionRequest:
    """Bundled per-call metadata and schema options for ``OpenRouterClient.complete``."""

    stage: str = "unknown"
    retry_type: str = "initial"
    retry_number: int = 0
    provider_preferences: dict[str, Any] | None = None
    correlation_id: str | None = None
    attempt_id: str | None = None
    response_schema: type[BaseModel] | None = None
    supports_json_schema: bool = True
    revision_route: str = "standard"
    route_reason: str = ""
    images: list[str] | None = None
    usage: Callable[[dict[str, Any]], None] | None = None
    before_call: Callable[[], None] | None = None


class _OpenRouterSchema(GenerateJsonSchema):
    """Keep URL constraints but omit the URI annotation rejected by xgrammar."""

    def url_schema(self, schema: core_schema.UrlSchema) -> JsonSchemaValue:
        # This affects only the outbound grammar. Pydantic still validates the
        # original URL type and allowed schemes on every response.
        result = super().url_schema(schema)
        result.pop("format", None)
        return result


class OpenRouterClient:
    # Overridable protocol details; the retry, budget, logging and JSON
    # validation flow in ``complete`` is shared by every LLM backend.
    service_name = "OpenRouter"
    endpoint = "/chat/completions"
    schema_generator: type[GenerateJsonSchema] = _OpenRouterSchema

    def __init__(self, key: str, timeout: float, retries: int, calls_per_minute: int,
                 transport: httpx.BaseTransport | None = None, sleep: Callable[[float], None] = time.sleep, *,
                 options: OpenRouterOptions | None = None, **kwargs: Any) -> None:
        cfg = options or OpenRouterOptions(**kwargs)
        self.calls: list[float] = []
        # 8.7: the usage ledger of this instance; local backends never get one.
        self.meter = cfg.meter
        self.key, self.limit, self.clock = key, calls_per_minute, cfg.clock
        self.load_calls = cfg.load_calls or (lambda: self.calls)
        self.save_calls = cfg.save_calls or (lambda calls: self.calls.__setitem__(slice(None), calls))
        self.client = httpx.Client(base_url=cfg.base_url, timeout=timeout, transport=transport)
        self.logger = cfg.logger or NullLogger()
        self._observations: dict[str, dict[str, Any]] = {}
        self._state_lock = Lock()
        def uninterrupted(delay: float) -> bool:
            sleep(delay)
            return False
        wait = cfg.stopped or uninterrupted
        self.policy = RetryPolicy(retries, cfg.initial_backoff, cfg.max_backoff, wait, cfg.clock)

    def check_access(self) -> None:
        """Validate the API key using a read-only endpoint without an LLM call."""
        def invoke() -> httpx.Response:
            response = self.client.get(
                "/auth/key", headers={"Authorization": f"Bearer {self.key}"},
            )
            _raise_for_status(response)
            return response

        response = self.policy.run(invoke)
        value = response.json()
        if not isinstance(value, dict) or not isinstance(value.get("data"), dict):
            raise ValueError("OpenRouter auth/key: ungültige Antwort am Schlüsselpfad data")

    def complete(self, model: str, parameters: dict[str, Any], system: str,
                 payload: dict[str, Any], *, options: CompletionRequest | None = None,
                 **kwargs: Any) -> tuple[str, Any]:
        """Run one validated JSON completion; ``images`` are data URLs for vision steps.

        ``usage`` receives the provider-reported token usage of the answer, if any
        (the learning budget settles its reservation with it).
        """
        opt = options or CompletionRequest(**kwargs)
        model = self._resolve_model(model)
        self._reserve_call()
        correlation_id = opt.correlation_id or str(uuid.uuid4())
        call_id = opt.attempt_id or str(uuid.uuid4())
        request, response_format = self._request(model, parameters, system, payload, opt.response_schema,
                                                 opt.supports_json_schema, opt.provider_preferences, opt.images)
        started = time.perf_counter()
        messages = json.dumps(request["messages"], ensure_ascii=False, sort_keys=True)
        fingerprint = hashlib.sha256(messages.encode()).hexdigest()
        correlation = _correlation(payload)
        attempt = 0
        server = urlsplit(str(getattr(self.client, "base_url", ""))).hostname or "unknown"
        metadata: dict[str, Any] = dict(stage=opt.stage, model=model, provider=None, call_id=call_id,
                        backend=self.service_name, server=server,
                        correlation_id=correlation_id, attempt_id=call_id,
                        http_status=None, finish_reason=None, content_present=False,
                        content_length=0, json_parse_success=False,
                        schema_validation_success=None, retry_type=opt.retry_type,
                        retry_number=opt.retry_number)
        metadata["data_types"] = kinds(payload, opt.stage, opt.images)
        metadata["route_reason"] = opt.route_reason
        metadata["revision_route"] = opt.revision_route
        metadata["structured_output"] = response_format["type"]
        def begin(number: int) -> None:
            nonlocal attempt
            attempt = number
            self.logger.llm_event("request_started", request=_without_image_data(request),
                                  parameters=parameters, prompt_fingerprint=fingerprint, attempt=number,
                                  status="started", **metadata, **correlation)
        def failed_attempt(number: int, exc: Exception) -> None:
            self.logger.event("WARNING", "openrouter", "retry_failed", attempt=number,
                              error=exc, status=getattr(getattr(exc, "response", None), "status_code", None),
                              **metadata, **correlation)
        def invoke() -> httpx.Response:
            if opt.before_call is not None:
                opt.before_call()
            response = self._metered_post(f"{call_id}:{attempt}", opt.stage, correlation.get("mail_id"),
                                          call_id, request)
            self._raise_for_status(response)
            return response
        try:
            response = self.policy.run(invoke, begin, failed_attempt)
            raw, content, token_usage = self._content(response, metadata, correlation, parameters,
                                                      fingerprint, attempt)
            with self._state_lock:
                self._observations[call_id] = metadata
            usage_cost = raw.get("usage", {}).get("cost") if isinstance(raw.get("usage"), dict) else None
            self.logger.llm_event("response_received", response=raw, parameters=parameters,
                                  prompt_fingerprint=fingerprint,
                                  duration_ms=round((time.perf_counter() - started) * 1000, 3),
                                  status=response.status_code, attempt=attempt, token_usage=token_usage,
                                  reported_cost=raw.get("cost", usage_cost), **metadata, **correlation)
            if opt.usage is not None and token_usage is not None:
                opt.usage(token_usage)
            return call_id, content
        except Exception as exc:
            if not isinstance(exc, (ProviderResponseInvalid, InvalidJson)):
                failed_response = getattr(exc, "response", None)
                metadata["http_status"] = getattr(failed_response, "status_code", None)
                self.logger.llm_event("request_failed", parameters=parameters,
                                      prompt_fingerprint=fingerprint,
                                      duration_ms=round((time.perf_counter() - started) * 1000, 3),
                                      status=getattr(failed_response, "status_code", "error"), attempt=attempt,
                                      error=exc, stacktrace=traceback.format_exc(), **metadata, **correlation)
            raise

    def _reserve_call(self) -> None:
        """Charge the shared, durable per-minute budget before any request is sent."""
        with self._state_lock:
            now = self.clock()
            calls = sorted(value for value in self.load_calls() if isinstance(value, (int, float)) and now - value < 60)
            if len(calls) >= self.limit:
                raise RateLimitExceeded(calls[0] + 60)
            calls.append(now)
            self.save_calls(calls)

    def _request(self, model: str, parameters: dict[str, Any], system: str, payload: dict[str, Any],
                 response_schema: type[BaseModel] | None, supports_json_schema: bool,
                 provider_preferences: dict[str, Any] | None,
                 images: list[str] | None) -> tuple[dict[str, Any], dict[str, Any]]:
        response_format: dict[str, Any] = {"type": "json_object"}
        if response_schema is not None and supports_json_schema:
            response_format = {"type": "json_schema", "json_schema": {
                "name": response_schema.__name__, "strict": True,
                "schema": response_schema.model_json_schema(schema_generator=self.schema_generator),
            }}
        user: Any = json.dumps(payload, ensure_ascii=False)
        if images:
            user = [{"type": "text", "text": user},
                    *({"type": "image_url", "image_url": {"url": url}} for url in images)]
        request = {**parameters, "model": model,
                   "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
                   "response_format": response_format}
        if provider_preferences is not None:
            request["provider"] = provider_preferences
        return self._prepare_request(request), response_format

    def _content(self, response: httpx.Response, metadata: dict[str, Any], correlation: dict[str, Any],
                 parameters: dict[str, Any], fingerprint: str, attempt: int) -> tuple[Any, Any, Any]:
        """Validate the provider envelope and parse the JSON answer; record token usage."""
        try:
            raw = self._envelope(response.json())
        except (ValueError, json.JSONDecodeError) as exc:
            metadata["http_status"] = response.status_code
            self._log_attempt("provider_response_invalid", metadata,
                              reason="invalid_provider_envelope", retryable=True,
                              **correlation)
            raise ProviderResponseInvalid("invalid_provider_envelope") from exc
        provider = raw.get("provider") if isinstance(raw, dict) else None
        metadata.update(http_status=response.status_code, provider=provider if isinstance(provider, str) else None)
        reason = _provider_error_reason(raw)
        if reason is not None:
            choices = raw.get("choices") if isinstance(raw, dict) else None
            choice = choices[0] if isinstance(choices, list) and choices else {}
            if isinstance(choice, dict):
                finish = choice.get("finish_reason")
                metadata["finish_reason"] = finish if isinstance(finish, str) else None
            details = _truncation(raw, choice) if reason == "output_token_limit" else {}
            self._log_attempt("provider_response_invalid", metadata,
                              reason=reason, retryable=True, **details, **correlation)
            raise ProviderResponseInvalid(reason)
        try: data = OpenRouterResponse.model_validate(raw)
        except (ValueError, ValidationError) as exc:
            self._log_attempt("provider_response_invalid", metadata,
                              reason="invalid_provider_envelope", retryable=True,
                              **correlation)
            raise ProviderResponseInvalid("invalid_provider_envelope") from exc
        text = data.choices[0].message.content
        metadata.update(provider=data.provider, finish_reason=data.choices[0].finish_reason,
                        content_present=True, content_length=len(text))
        token_usage = raw.get("usage") if isinstance(raw.get("usage"), dict) else None
        self.logger.llm_event(
            "token_usage_recorded", parameters=parameters,
            prompt_fingerprint=fingerprint, attempt=attempt,
            token_usage=token_usage, token_usage_available=token_usage is not None,
            **metadata, **correlation,
        )
        try: content = json.loads(text)
        except json.JSONDecodeError as exc:
            self._log_attempt("invalid_json", metadata, **correlation)
            raise InvalidJson() from exc
        metadata["json_parse_success"] = True
        return raw, content, token_usage

    def _metered_post(self, usage_key: str, stage: str, mail_id: Any, call_id: str,
                      request: dict[str, Any]) -> httpx.Response:
        """8.7: bound to its valuation before the request; every attempt, retries included, is its own."""
        metered = self.meter is not None and self.meter.begin(
            usage_key, stage, mail_id if isinstance(mail_id, str) else None)
        try:
            response = self.client.post(self.endpoint, headers=self._headers(call_id), json=request)
        except BaseException as exc:
            if metered:
                assert self.meter is not None
                # Only a refused connection proves the request never left; anything else stays unclear.
                if isinstance(exc, httpx.ConnectError):
                    self.meter.ledger.not_sent(usage_key)
                else:
                    self.meter.settle(usage_key, None)
            raise
        if metered:
            self._settle(usage_key, response)
        return response

    def _settle(self, usage_key: str, response: httpx.Response) -> None:
        """Record the cost the provider reported for this attempt, also for an error or unusable answer."""
        assert self.meter is not None
        try:
            body = response.json()
        except ValueError:
            body = None
        raw: dict[str, Any] = body if isinstance(body, dict) else {}
        usage = raw["usage"] if isinstance(raw.get("usage"), dict) else {}
        provider_id = raw.get("id")
        self.meter.settle(usage_key, raw.get("cost", usage.get("cost")),
                          provider_id if isinstance(provider_id, str) else None)

    def _resolve_model(self, model: str) -> str:
        return model

    def _prepare_request(self, request: dict[str, Any]) -> dict[str, Any]:
        return request

    def _headers(self, call_id: str) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.key}", "X-Request-Id": call_id}

    @staticmethod
    def _raise_for_status(response: httpx.Response) -> None:
        _raise_for_status(response)

    @staticmethod
    def _envelope(raw: Any) -> Any:
        """Return the provider answer in the OpenAI-compatible envelope."""
        return raw

    def _log_attempt(self, event: str, metadata: dict[str, Any], **context: Any) -> None:
        self.logger.llm_event(event, **metadata, **context)

    def record_schema_validation(self, *, call_id: str, stage: str, model: str,
                                 success: bool, retry_type: str,
                                 retry_number: int) -> None:
        with self._state_lock:
            metadata = self._observations.pop(call_id)
        metadata["schema_validation_success"] = success
        self._log_attempt("schema_validation_succeeded" if success else "schema_validation_failed",
                          metadata)
    def close(self) -> None: self.client.close()


def _path(exc: Exception) -> str:
    if isinstance(exc, ValidationError):
        return ", ".join(".".join(str(value) for value in item["loc"]) or "<root>"
                         for item in exc.errors(include_input=False))
    return "<json>"


def _truncation(raw: dict[str, Any], choice: Any) -> dict[str, Any]:
    """5.7.7: what used the output budget of a truncated (and billed) answer, never its text."""
    usage = raw.get("usage") if isinstance(raw.get("usage"), dict) else None
    details = (usage or {}).get("completion_tokens_details")
    message = choice.get("message") if isinstance(choice, dict) else None
    message = message if isinstance(message, dict) else {}
    content, reasoning = (value if isinstance(value, str) else ""
                          for value in (message.get("content"), message.get("reasoning")))
    return {"token_usage": usage, "reported_cost": raw.get("cost", (usage or {}).get("cost")),
            "completion_tokens": (usage or {}).get("completion_tokens"),
            "reasoning_tokens": details.get("reasoning_tokens") if isinstance(details, dict) else None,
            "partial_content_length": len(content), "partial_reasoning_length": len(reasoning),
            "partial_content_sha256": hashlib.sha256(content.encode()).hexdigest() if content else None}


def _provider_error_reason(raw: Any) -> str | None:
    """Return a content-free, stable reason for a malformed provider envelope."""
    if not isinstance(raw, dict):
        return "invalid_provider_envelope"
    if "choices" not in raw:
        return "choices_missing"
    choices = raw["choices"]
    if not isinstance(choices, list):
        return "invalid_provider_envelope"
    if not choices:
        return "choice_missing"
    choice = choices[0]
    if not isinstance(choice, dict):
        return "invalid_provider_envelope"
    # A provider may return a truncated, non-null fragment. It is still a token
    # limit failure and must not be misclassified as repairable JSON.
    if choice.get("finish_reason") == "length":
        return "output_token_limit"
    if "message" not in choice:
        return "message_missing"
    message = choice["message"]
    if not isinstance(message, dict) or "content" not in message:
        return "invalid_provider_envelope"
    content = message["content"]
    if content is None:
        return "message_content_null"
    if isinstance(content, str) and not content.strip():
        return "message_content_empty"
    if not isinstance(content, str):
        return "invalid_provider_envelope"
    return None


def _without_image_data(value: Any) -> Any:
    """Replace inline image data with its size; full LLM logs stay readable."""
    if isinstance(value, dict):
        return {key: _without_image_data(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_without_image_data(item) for item in value]
    if isinstance(value, str) and value.startswith("data:image/"):
        header = value.split(",", 1)[0]
        return f"{header},<{len(value)} Zeichen>"
    return value


def _correlation(payload: dict[str, Any]) -> dict[str, Any]:
    result = {}
    mail = payload.get("mail")
    if isinstance(mail, dict) and mail.get("internal_id"):
        result["mail_id"] = mail["internal_id"]
    for source, target in (("internal_id", "mail_id"), ("mail_id", "mail_id"), ("source_mail_id", "mail_id"),
                           ("proposal_id", "proposal_id")):
        if source in payload and target not in result:
            result[target] = payload[source]
    return result
