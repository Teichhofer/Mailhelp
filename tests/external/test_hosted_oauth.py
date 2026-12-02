"""8.0: the instance's client of the central service and its token provider (synthetic only)."""
import threading
from types import SimpleNamespace

import httpx
import pytest

from inboxstride_auth.ca import create_ca, issue
from mailhelp.external.contracts import OAuthTokenError
from mailhelp.external.hosted_oauth import (
    HostedAuthClient,
    HostedRefused,
    HostedTokenProvider,
    HostedUnavailable,
    cached_client,
    forget_locally,
    is_disconnected,
    mtls_transport,
)
from tests.fakes.hosted_google import settings


def answering(*responses):
    calls = []

    def handle(request):
        calls.append(request)
        response = responses[min(len(calls), len(responses)) - 1]
        if isinstance(response, Exception):
            raise response
        return response
    return httpx.MockTransport(handle), calls


class Events:
    def __init__(self):
        self.items = []

    def event(self, level, module, event, **context):
        self.items.append((module, event, context))


def test_the_client_separates_refusals_from_outages():
    transport, calls = answering(httpx.Response(200, json={"ok": True}),
                                 httpx.Response(409, json={"error": "job_changed"}),
                                 httpx.Response(403, json={"error": "unknown_certificate"}),
                                 httpx.Response(500, json={"error": "x"}), httpx.Response(200, text="kein json"),
                                 httpx.Response(200, json=["liste"]), httpx.Response(409, json={"error": 5}),
                                 httpx.ConnectError("weg"))
    client = HostedAuthClient(settings(), transport)
    assert client.post("/intern/token", {"connection": "c"}) == {"ok": True}
    assert calls[0].url == "https://auth-intern.inboxstride.example:8443/intern/token"
    for code in ("job_changed", "unknown_certificate"):
        with pytest.raises(HostedRefused) as refused:
            client.post("/intern/token", {})
        assert refused.value.code == code
    for _ in range(5):
        with pytest.raises(HostedUnavailable):
            client.post("/intern/token", {})
    client.close()


def test_tokens_are_cached_and_a_refusal_raises_the_7_9_warning():
    transport, calls = answering(httpx.Response(200, json={"access_token": "a1", "expires_in": 3600}),
                                 httpx.Response(409, json={"error": "reconnect_required"}),
                                 httpx.Response(200, json={"access_token": "", "expires_in": 3600}),
                                 httpx.Response(200, json={"access_token": "a2", "expires_in": 0}))
    events, now = Events(), [0.0]
    provider = HostedTokenProvider(HostedAuthClient(settings(), transport), "c" * 32, events, lambda: now[0])
    assert provider.access_token() == "a1" and provider.access_token() == "a1" and len(calls) == 1
    assert events.items[-1] == ("google_oauth", "token_credentials_accepted", {"mode": "hosted", "purpose": "calendar"})
    now[0] = 3571  # 30 seconds before expiry the cache ends
    with pytest.raises(OAuthTokenError, match="erneut verbinden"):
        provider.access_token()
    assert ("google_oauth", "token_refresh_denied", {"mode": "hosted", "reason": "reconnect_required",
                                                    "purpose": "calendar"}) in events.items
    for _ in range(2):
        with pytest.raises(HostedUnavailable):
            provider.access_token()
    provider.invalidate()
    provider.close()


def test_a_local_disconnect_ends_the_use_of_a_cached_token_of_that_connection_only():
    transport, calls = answering(httpx.Response(200, json={"access_token": "a1", "expires_in": 3600}))
    client = HostedAuthClient(settings(), transport)
    gone, kept = HostedTokenProvider(client, "d" * 32), HostedTokenProvider(client, "b" * 32)
    assert gone.access_token() == "a1" and kept.access_token() == "a1" and len(calls) == 2
    forget_locally("d" * 32)
    with pytest.raises(OAuthTokenError, match="getrennt"):
        gone.access_token()
    assert gone._token is None and kept.access_token() == "a1" and len(calls) == 2
    client.close()


def test_one_client_serves_unchanged_settings_and_a_change_replaces_it():
    current = {"value": settings()}
    closed = []
    factory = cached_client(lambda: current["value"], httpx.MockTransport(lambda request: httpx.Response(200)))
    first = factory()
    assert first is factory()
    first.close = lambda: closed.append(True)
    current["value"] = settings("bert")
    assert factory() is not first and closed == [True]
    current["value"] = SimpleNamespace(enabled=False)
    assert factory() is None


def test_the_mtls_transport_uses_the_instance_certificate(tmp_path):
    create_ca(tmp_path / "ca")
    issue(tmp_path / "ca", tmp_path / "certs", "anna", server=False)
    configured = settings().model_copy(update={"certificate": str(tmp_path / "certs" / "anna.pem"),
                                               "key": str(tmp_path / "certs" / "anna.key"),
                                               "ca": str(tmp_path / "ca" / "ca.pem")})
    transport = mtls_transport(configured)
    assert isinstance(transport, httpx.HTTPTransport)
    transport.close()


@pytest.mark.parametrize(("purpose", "label"), [
    ("microsoft", "Microsoft"),
    ("microsoft_targets", "Microsoft"),
    ("notion", "Notion"),
])
def test_regression_hosted_errors_name_the_actual_provider_not_google(purpose, label):
    transport, _ = answering(httpx.Response(409, json={"error": "reconnect_required"}))
    client = HostedAuthClient(settings(), transport)
    refused_provider = HostedTokenProvider(client, f"refused-{purpose}", purpose=purpose)
    with pytest.raises(OAuthTokenError) as refused:
        refused_provider.access_token()
    assert label in str(refused.value) and "Google" not in str(refused.value)

    gone_id = f"gone-{purpose}"
    gone_provider = HostedTokenProvider(client, gone_id, purpose=purpose)
    forget_locally(gone_id)
    with pytest.raises(OAuthTokenError) as disconnected:
        gone_provider.access_token()
    assert label in str(disconnected.value) and "Google" not in str(disconnected.value)
    client.close()


def test_regression_concurrent_access_token_refresh_calls_service_once():
    entered = threading.Event()
    release = threading.Event()
    calls = 0

    def handle(_request):
        nonlocal calls
        calls += 1
        entered.set()
        release.wait(timeout=2)
        return httpx.Response(200, json={"access_token": "shared-token", "expires_in": 3600})

    client = HostedAuthClient(settings(), httpx.MockTransport(handle))
    provider = HostedTokenProvider(client, "concurrent-token")
    results: list[str] = []

    def worker():
        results.append(provider.access_token())

    first = threading.Thread(target=worker)
    second = threading.Thread(target=worker)
    first.start()
    assert entered.wait(timeout=2)
    second.start()
    release.set()
    first.join(timeout=2)
    second.join(timeout=2)
    assert results == ["shared-token", "shared-token"]
    assert calls == 1
    client.close()
    client.close()


def test_regression_cached_client_swap_does_not_close_in_flight_request():
    entered = threading.Event()
    release = threading.Event()
    current = {"value": settings("anna")}

    def handle(_request):
        entered.set()
        release.wait(timeout=2)
        return httpx.Response(200, json={"ok": True})

    factory = cached_client(lambda: current["value"], httpx.MockTransport(handle))
    first = factory()
    assert first is not None
    outcome: dict[str, object] = {}

    def in_flight():
        try:
            outcome["body"] = first.post("/intern/token", {"connection": "c"})
        except Exception as exc:  # pragma: no cover - regression path
            outcome["error"] = exc

    worker = threading.Thread(target=in_flight)
    worker.start()
    assert entered.wait(timeout=2)
    current["value"] = settings("bert")
    second = factory()
    assert second is not None and second is not first
    assert first._http.is_closed is False
    release.set()
    worker.join(timeout=2)
    assert outcome == {"body": {"ok": True}}
    assert first._http.is_closed is True
    second.close()


def test_a_connection_the_service_reports_as_disconnected_is_remembered_after_a_restart():
    """9.3.7: the instance learns a disconnect made before its restart from the refusal; other refusals are kept."""
    transport, _calls = answering(httpx.Response(409, json={"error": "reconnect_required"}),
                                  httpx.Response(409, json={"error": "disconnected"}))
    client = HostedAuthClient(settings(), transport)
    provider = HostedTokenProvider(client, "7c" * 16, Events())
    with pytest.raises(OAuthTokenError):
        provider.access_token()
    assert not is_disconnected("7c" * 16)
    with pytest.raises(OAuthTokenError):
        provider.access_token()
    assert is_disconnected("7c" * 16)
    client.close()
