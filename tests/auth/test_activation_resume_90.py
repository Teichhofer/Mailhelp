"""9.0: a protocol-2 order is resumed by status and recovery calls, never by an old or foreign receipt."""
import json
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest

from inboxstride_auth.google import Client, UnclearResult
from inboxstride_auth.http_api import internal
from inboxstride_auth.microsoft import CALLBACK, MicrosoftTokens
from inboxstride_auth.service import Refused
from tests.fakes.auth_service import ANNA, receipt_of, service  # noqa: F401


def returned(service, key, protocol=2):
    _, url = service.start("anna", ANNA, "profile:1", "connect", key, activation_protocol=protocol)
    oauth_state = parse_qs(urlsplit(url).query)["state"][0]
    return service.callback(oauth_state, "good", None)


def call(service, route, data):
    answer = internal(service, "POST", "/intern/" + route, json.dumps(data).encode(), "1" * 64, lambda *_: None)
    return answer.status, json.loads(answer.body)


def test_status_and_recovery_continue_a_ready_order_after_local_reauthentication(service):
    returned(service, "first")
    job = next(iter(service.state.read().jobs.values()))
    status, answer = call(service, "job", {"session": ANNA, "job": job.id})
    assert status == 200 and answer["state"] == "candidate_ready" and answer["protocol"] == 2
    assert "token" not in json.dumps(answer)
    status, recovered = call(service, "recover", {"session": ANNA, "job": job.id, "version": answer["version"]})
    assert status == 200 and recovered["connection"] == answer["connection"]
    # Repeated recovery (lost answer) returns the same awaiting order.
    again = service.recover("anna", ANNA, job.id, recovered["version"])
    assert again.state == "awaiting_local_confirmation" and again.version == recovered["version"]
    service.prepare_activation("anna", ANNA, job.id, again.version, "")
    status, answer = call(service, "job", {"session": ANNA, "job": job.id})
    assert answer["version"] == again.version  # the request version of the prepared activation
    with pytest.raises(Refused, match="job_changed"):
        service.recover("anna", ANNA, job.id, again.version - 1)


def test_a_repeated_protocol_two_receipt_returns_the_same_order(service):
    back = returned(service, "repeat")
    first = service.redeem("anna", ANNA, receipt_of(back))
    assert service.redeem("anna", ANNA, receipt_of(back)) == first  # lost answer of the first redeem


def test_recovery_refuses_legacy_orders_and_finished_orders(service):
    legacy = returned(service, "legacy", protocol=1)
    job = service.redeem("anna", ANNA, receipt_of(legacy))
    with pytest.raises(Refused, match="job_changed"):
        service.recover("anna", ANNA, job.id, job.version)
    service.activate("anna", ANNA, job.id, job.version)
    second = returned(service, "second")
    ready = service.redeem("anna", ANNA, receipt_of(second))
    service.state.update(lambda state: state.model_copy(update={"jobs": {
        **state.jobs, ready.id: state.jobs[ready.id].model_copy(update={"state": "failed"})}}))
    with pytest.raises(Refused, match="job_changed"):
        service.recover("anna", ANNA, ready.id, ready.version)


def test_microsoft_scoped_exchange_requests_exactly_the_scopes_and_never_retries_an_unclear_code():
    seen = []

    def endpoint(request):
        seen.append(dict(parse_qs(request.content.decode())))
        if len(seen) == 2:
            return httpx.Response(503)
        return httpx.Response(200, json={"access_token": "synthetic", "token_type": "Bearer", "expires_in": 60,
                                         "scope": "Calendars.ReadWrite User.Read", "refresh_token": "r"})

    tokens = MicrosoftTokens(Client("synthetic-client", "synthetic-secret", CALLBACK),
                             transport=httpx.MockTransport(endpoint))
    try:
        answer = tokens.exchange_scoped("code", "verifier", ("Calendars.ReadWrite", "User.Read"))
        assert answer.scope.split() == ["https://graph.microsoft.com/Calendars.ReadWrite",
                                        "https://graph.microsoft.com/User.Read"]
        assert seen[0]["scope"] == ["Calendars.ReadWrite User.Read offline_access"]
        assert seen[0]["grant_type"] == ["authorization_code"] and seen[0]["code_verifier"] == ["verifier"]
        with pytest.raises(UnclearResult):
            tokens.exchange_scoped("code-2", "verifier", ("User.Read",))
        assert len(seen) == 2
    finally:
        tokens.close()
