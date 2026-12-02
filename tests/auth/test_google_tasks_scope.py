"""9.3.8: Google Tasks through the central sign-in – an additional, never required scope (synthetic only).

Existing calendar accesses keep working unchanged; only an instance that asks for ``extras: ["tasks"]`` gets the
Tasks scope requested, and a Tasks token is issued only for an access Google actually granted it to.
"""
import json
from urllib.parse import parse_qs, urlsplit

import pytest

from inboxstride_auth.http_api import internal
from inboxstride_auth.models import SCOPES, TASKS_SCOPE
from inboxstride_auth.service import Refused
from tests.fakes.auth_service import ANNA, receipt_of, service  # noqa: F401

PEER = "1" * 64  # anna's certificate in the shared fixture


def sign_in(service, code, extras=(), key="k1", protocol=2):
    job, url = service.start("anna", ANNA, "profile:1", "connect", key, "calendar", protocol, extras)
    oauth_state = parse_qs(urlsplit(url).query)["state"][0]
    redirect = service.callback(oauth_state, code, None)
    redeemed = service.redeem("anna", ANNA, receipt_of(redirect))
    return url, service.state.read().connections[redeemed.candidate]


def test_the_tasks_scope_is_requested_only_when_asked_for(service):
    plain, _connection = sign_in(service, "good")
    assert parse_qs(urlsplit(plain).query)["scope"][0].split() == [*SCOPES, "openid"]
    with_tasks, connection = sign_in(service, "tasks-granted", ("tasks",), key="k2")
    assert parse_qs(urlsplit(with_tasks).query)["scope"][0].split() == [*SCOPES, "openid", TASKS_SCOPE]
    assert TASKS_SCOPE in connection.scopes


def test_a_tasks_token_needs_the_granted_scope_and_never_marks_the_calendar_access(service):
    _url, calendar_only = sign_in(service, "good")
    with pytest.raises(Refused, match="missing_scopes"):
        service.access_token("anna", calendar_only.id, "google_tasks")
    assert service.state.read().connections[calendar_only.id].status == "candidate"  # the calendar still works
    assert service.access_token("anna", calendar_only.id)[0]
    _url, declined = sign_in(service, "good-declined", ("tasks",), key="k2")  # Google's granular consent
    with pytest.raises(Refused, match="missing_scopes"):
        service.access_token("anna", declined.id, "google_tasks")
    _url, granted = sign_in(service, "tasks-granted", ("tasks",), key="k3")
    assert service.access_token("anna", granted.id, "google_tasks")[0]
    with pytest.raises(Refused, match="wrong_purpose"):
        service.access_token("anna", granted.id, "notion")


@pytest.mark.parametrize(("purpose", "protocol", "extras"), [
    ("calendar", 2, ("mail",)), ("calendar", 1, ("tasks",)), ("gmail", 2, ("tasks",)), ("calendar", 2, "tasks")])
def test_unknown_or_misplaced_extras_are_refused(service, purpose, protocol, extras):
    with pytest.raises(Refused, match="unsupported_scope"):
        service.start("anna", ANNA, "mailbox:1" if purpose == "gmail" else "profile:1", "connect", "k9", purpose,
                      protocol, extras)


def test_the_internal_api_announces_and_passes_the_tasks_scope(service):
    log = lambda *_: None  # noqa: E731
    offered = json.loads(internal(service, "POST", "/intern/providers", b"{}", PEER, log).body)
    assert offered["features"] == ["google_tasks", "slot"]
    started = internal(service, "POST", "/intern/start", json.dumps(
        {"session": ANNA, "target": "profile:1", "operation": "connect", "key": "k1", "activation_protocol": 2,
         "extras": ["tasks"]}).encode(), PEER, log)
    assert TASKS_SCOPE in parse_qs(urlsplit(json.loads(started.body)["url"]).query)["scope"][0]
    wrong = internal(service, "POST", "/intern/start", json.dumps(
        {"session": ANNA, "target": "profile:1", "operation": "connect", "key": "k2", "activation_protocol": 2,
         "extras": "tasks"}).encode(), PEER, log)
    assert wrong.status == 400
