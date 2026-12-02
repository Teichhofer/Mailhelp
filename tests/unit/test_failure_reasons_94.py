"""9.4: every failure of an OAuth activation maps to one typed, content-free reason with cause and steps."""
import imaplib
import ssl
from types import SimpleNamespace as NS

import httpx
import pytest
from pydantic import BaseModel, ValidationError

from mailhelp.config.configuration import ConfigurationConflict
from mailhelp.external.contracts import AuthenticationError, ExternalUnavailable, TargetAccessError, TargetPending
from mailhelp.external.hosted_oauth import HostedRefused, HostedUnavailable
from mailhelp.i18n import EN
from mailhelp.persistence.storage import JsonStore
from mailhelp.runtime.failure_reasons import (
    ACCESS_CAUSES,
    REASONS,
    access_cause,
    activation_reason,
    google_reason,
    reason_texts,
)
from mailhelp.runtime.oauth_activation import KEPT_REASONS, ActivationOperation, OAuthActivations
from mailhelp.web.oauth_activation_common import failure_notice


def status(code, url="https://tasks.googleapis.com/tasks/v1/users/@me/lists", **body):
    request = httpx.Request("GET", url)
    response = httpx.Response(code, request=request, **body)
    return httpx.HTTPStatusError("x", request=request, response=response)


def google(code, reason, url="https://www.googleapis.com/calendar/v3/users/me/calendarList", key="errors"):
    return status(code, url, json={"error": {key: [{"reason": reason}]}})


class Model(BaseModel):
    value: int


def invalid():
    try:
        Model(value="x")
    except ValidationError as error:
        return error
    raise AssertionError


@pytest.mark.parametrize("error, reason", [
    (google(403, "accessNotConfigured", "https://tasks.googleapis.com/tasks/v1/users/@me/lists"),
     "api_disabled.google_tasks"),
    (google(403, "SERVICE_DISABLED", key="details"), "api_disabled.google_calendar"),
    (google(403, "apiDisabled", "https://www.googleapis.com/drive/v3/files"), "api_disabled"),
    (google(403, "serviceDisabled", "https://openidconnect.googleapis.com/v1/userinfo"), "api_disabled"),
    (google(403, "insufficientPermissions"), "scope_missing"),
    (google(403, "ACCESS_TOKEN_SCOPE_INSUFFICIENT", key="details"), "scope_missing"),
    (google(403, "rateLimitExceeded"), "rate_limited"),
    (status(429), "rate_limited"),
    (google(403, "forbidden"), "permission"),
    (status(401), "provider_rejected"),
    (status(404), "target_missing"),
    (status(500), "provider_unavailable"),
    # Only Google's own hosts are asked for a reason; another provider's body is never read.
    (google(403, "accessNotConfigured", "https://graph.microsoft.com/v1.0/me"), "permission"),
    (HostedRefused("missing_scopes"), "auth_reconnect"),
    (HostedRefused("reconnect_required"), "auth_reconnect"),
    (HostedRefused("disconnected"), "auth_reconnect"),
    (HostedRefused("temporarily_unavailable"), "auth_unavailable"),
    (HostedRefused("client_refused"), "auth_client"),
    (HostedRefused("unsupported_scope"), "auth_client"),
    (HostedRefused("connection_changed"), "auth_refused"),
    (HostedUnavailable("x"), "auth_unavailable"),
    (httpx.ReadTimeout("x"), "timeout"),
    (TimeoutError(), "timeout"),
    (imaplib.IMAP4.error("x"), "mailbox_refused"),
    (imaplib.IMAP4.abort("x"), "network"),
    (httpx.ConnectError("x"), "network"),
    (ssl.SSLError(), "network"),
    (ConnectionResetError(), "network"),
    (ConfigurationConflict("x"), "config_changed"),
    (invalid(), "config_invalid"),
    (PermissionError("x"), "session"),
    (ValueError("Ziel nicht verfügbar"), "unknown"),
])
def test_each_failure_has_a_typed_reason_with_a_catalogue_entry(error, reason):
    assert activation_reason(error) == reason and reason in REASONS


@pytest.mark.parametrize("content", [
    b"no json", b"[]", b'{"error": "text"}', b'{"error": {"errors": "x", "details": 5}}',
    b'{"error": {"errors": ["x", {"reason": "made-up"}]}}'])
def test_untrusted_google_bodies_give_no_reason(content):
    assert google_reason(httpx.Response(403, content=content)) is None


def test_the_customer_never_sees_the_operator_steps_and_unknown_codes_read_as_unknown():
    cause, customer = reason_texts("api_disabled.google_tasks", "customer")
    _cause, operator = reason_texts("api_disabled.google_tasks", "operator")
    assert customer == REASONS["api_disabled.google_tasks"].steps
    assert operator == customer + REASONS["api_disabled.google_tasks"].operator
    assert reason_texts("", "customer") == reason_texts("not.a.reason", "customer") == (
        REASONS["unknown"].cause, REASONS["unknown"].steps)


def test_every_reason_text_has_an_english_entry():
    texts = {text for entry in REASONS.values() for text in (entry.cause, *entry.steps, *entry.operator)}
    assert not sorted(text for text in texts if text not in EN)
    assert "Ursache für den Betreiber: {code}" in EN


def operation(**changes):
    values = {"id": "a" * 32, "actor": "web:s", "provider": "google", "target": "profile:1", "key": "key-00001",
              "revision": "r", "version": 1, **changes}
    return ActivationOperation(**values)


@pytest.mark.parametrize("operator", [False, True])
def test_the_notice_shows_cause_and_steps_and_the_code_only_to_the_operator(operator):
    engine = NS(reason=lambda identity: "api_disabled.google_tasks")
    body = failure_notice(operation(error="activation_failed"), engine, operator)
    assert "Google Tasks ist für diese Anmeldung noch nicht freigeschaltet." in body
    assert ("Google Tasks API aktivieren" in body) is operator
    assert ("Ursache für den Betreiber: api_disabled.google_tasks" in body) is operator
    assert failure_notice(operation(), engine, operator) == ""


def test_an_old_failure_without_a_stored_reason_reads_as_unknown():
    body = failure_notice(operation(error="activation_failed"), NS(reason=lambda identity: ""), True)
    assert 'data-reason="unknown"' in body and REASONS["unknown"].cause in body


class Ports:
    def __init__(self):
        self.failure = None

    def authorize(self, operation):
        return True

    def prepare(self, operation):
        if self.failure:
            raise self.failure
        return {}

    def persist(self, operation):
        return None

    def install(self, operation):
        return True

    def finalize(self, operation):
        return None


def engine(tmp_path):
    ports, events = Ports(), []
    store = JsonStore(tmp_path)
    return OAuthActivations(store, ports, lambda name, context: events.append(context)), ports, events


def validated(activations, number):
    identity = f"{number:032x}"
    item = activations.begin(operation(id=identity, key=f"key-{number:05d}"))
    return activations.validated(item.id, "web:s", "c" * 32, 1)


def test_the_reason_is_journalled_beside_the_journal_logged_and_cleared_on_success(tmp_path):
    activations, ports, events = engine(tmp_path)
    ports.failure = status(403, json={"error": {"errors": [{"reason": "accessNotConfigured"}]}})
    item = activations.advance(validated(activations, 1).id)
    assert item.error == "activation_failed" and activations.reason(item.id) == "api_disabled.google_tasks"
    assert events[-1]["reason"] == "api_disabled.google_tasks"
    # The journal itself keeps the 9.3 format, so that a rollback still reads it.
    assert "reason" not in (tmp_path / "oauth-activations.json").read_text(encoding="utf-8")
    ports.failure = None
    item = activations.advance(item.id)
    assert item.status == "active" and activations.reason(item.id) == ""


def test_only_the_newest_reasons_are_kept(tmp_path):
    activations, ports, _events = engine(tmp_path)
    ports.failure = PermissionError("x")
    for number in range(1, KEPT_REASONS + 3):
        activations._note(f"{number:032x}", "session")
    reasons = activations.store.load("oauth-activation-reasons")["reasons"]
    assert len(reasons) == KEPT_REASONS and f"{1:032x}" not in reasons
    item = activations.advance(validated(activations, 1).id)
    assert activations.reason(item.id) == "session"


@pytest.mark.parametrize("error, cause", [
    (TargetPending("x"), "target_pending"),
    (AuthenticationError("x"), "login_rejected"),
    (TargetAccessError("x", "api_disabled"), "api_disabled"),
    (TargetAccessError("x", "forbidden"), "permission"),
    (TargetAccessError("x", "not_found"), "target_missing"),
    (ExternalUnavailable("x"), "network"),
    (HostedUnavailable("x"), "auth_unavailable"),
    (HostedRefused("reconnect_required"), "auth_reconnect"),
    (httpx.ReadTimeout("x"), "timeout"),
    (HostedRefused("client_refused"), ""),
    (RuntimeError("x"), "")])
def test_a_failed_access_check_gets_a_typed_cause(error, cause):
    assert access_cause(error) == cause and (not cause or cause in ACCESS_CAUSES)


def test_every_access_cause_has_an_english_entry():
    assert not sorted(text for text in ACCESS_CAUSES.values() if text not in EN)
