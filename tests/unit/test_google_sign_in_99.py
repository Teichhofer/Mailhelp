"""9.9.0 (AP 01): expired Google sign-ins are recognised; refusal, missing right and outage stay apart.

Regression: until 9.8.13 every non-200 answer of Google's token endpoint (also 500 and 503) and every
refusal of the central sign-in service (also ``temporarily_unavailable`` and ``missing_scopes``) was
recorded as ``token_refresh_denied``. The page then demanded a new sign-in although only the provider was
briefly unavailable or a right was missing. Synthetic data and simulated services only.
"""
from __future__ import annotations

from datetime import UTC, datetime, timedelta

import httpx
import pytest

from inboxstride_auth.google import TokenAnswer
from mailhelp.external.contracts import ExternalUnavailable, OAuthTokenError
from mailhelp.external.hosted_oauth import HostedAuthClient, HostedTokenProvider, HostedUnavailable
from mailhelp.external.oauth import GoogleOAuthTokenProvider
from mailhelp.i18n import Locale, use_locale
from mailhelp.persistence.storage import JsonStore
from mailhelp.runtime.failure_reasons import access_cause
from mailhelp.support.access_problems import AccessProblem
from mailhelp.support.connection_health import (
    EXPIRY_STATE,
    EXPIRY_WARNING,
    ConnectionHealthRecorder,
    ConnectionProblem,
    current,
    expiring,
)
from mailhelp.web.banners import render_banners
from mailhelp.web.problem_banners import ProblemFacts, problem_banners
from tests.fakes.auth_service import service  # noqa: F401 - the fixture
from tests.fakes.hosted_google import settings

T0 = datetime(2026, 12, 18, 9, 0, tzinfo=UTC)


class Events:
    def __init__(self):
        self.items = []

    def event(self, level, module, event, **context):
        self.items.append((level, module, event, context))

    def names(self):
        return [item[2] for item in self.items]


def direct(*responses, clock=lambda: T0.timestamp()):
    events, calls = Events(), []

    def handle(request):
        calls.append(request)
        response = responses[min(len(calls), len(responses)) - 1]
        if isinstance(response, Exception):
            raise response
        return response
    provider = GoogleOAuthTokenProvider("client", "secret", "refresh", transport=httpx.MockTransport(handle),
                                        clock=clock, logger=events)
    return provider, events


def hosted(*responses, wall=lambda: T0):
    events, calls = Events(), []

    def handle(request):
        calls.append(request)
        response = responses[min(len(calls), len(responses)) - 1]
        if isinstance(response, Exception):
            raise response
        return response
    client = HostedAuthClient(settings(), httpx.MockTransport(handle))
    return HostedTokenProvider(client, "c" * 32, events, lambda: 0.0, wall=wall), events


OK = {"access_token": "short", "expires_in": 3600, "token_type": "Bearer"}


# --- direct Google sign-in --------------------------------------------------------------------------


@pytest.mark.parametrize("status", [500, 502, 503, 429])
def test_regression_a_provider_outage_is_no_refused_renewal(status):
    provider, events = direct(httpx.Response(status, json={"error": "backendError"}), httpx.Response(200, json=OK))
    with pytest.raises(ExternalUnavailable) as raised:
        provider.access_token()
    assert not isinstance(raised.value, OAuthTokenError)
    assert "token_refresh_denied" not in events.names()
    assert events.items[-1][:3] == ("WARNING", "google_oauth", "token_refresh_failed")
    assert events.items[-1][3] == {"status": status, "cause": "provider_unavailable"}
    assert access_cause(raised.value) == "network"  # passes by itself; no sign-in demanded
    assert provider.access_token() == "short"  # the next contact works without a new sign-in
    provider.close()


@pytest.mark.parametrize("error", [httpx.ReadTimeout("langsam"), httpx.ConnectError("weg")])
def test_a_timeout_or_network_error_never_demands_a_sign_in(error):
    provider, events = direct(error)
    with pytest.raises(ExternalUnavailable) as raised:
        provider.access_token()
    cause = "timeout" if isinstance(error, httpx.TimeoutException) else "network"
    assert events.items[-1][2:] == ("token_refresh_failed", {"status": None, "cause": cause})
    assert access_cause(raised.value) in {"network", "timeout"}
    assert "token_refresh_denied" not in events.names()
    provider.close()


@pytest.mark.parametrize("body", [{"access_token": "x", "expires_in": 10, "token_type": "MAC"}, {"broken": True}])
def test_an_unreadable_success_is_an_outage_not_a_refusal(body):
    provider, events = direct(httpx.Response(200, json=body))
    with pytest.raises(ExternalUnavailable):
        provider.access_token()
    assert events.names()[-1] == "token_refresh_failed"
    provider.close()


@pytest.mark.parametrize("status", [400, 401, 403])
def test_a_refused_renewal_stays_a_refusal(status):
    provider, events = direct(httpx.Response(status, json={"error": "invalid_grant"}))
    with pytest.raises(OAuthTokenError):
        provider.access_token()
    assert events.items[-1][2:] == ("token_refresh_denied", {"status": status})
    provider.close()


def test_a_known_expiry_of_the_grant_is_reported_and_an_unknown_one_is_not_invented():
    provider, events = direct(httpx.Response(200, json={**OK, "refresh_token_expires_in": 7200}),
                              httpx.Response(200, json=OK))
    provider.access_token()
    assert events.items[-1][3] == {"expires_in": 3600, "refresh_expires_at": "2026-12-18T11:00:00+00:00"}
    provider.invalidate()
    provider.access_token()
    assert events.items[-1][3] == {"expires_in": 3600}
    provider.close()


# --- hosted sign-in -----------------------------------------------------------------------------


def test_regression_the_central_service_being_busy_is_no_refused_renewal():
    provider, events = hosted(httpx.Response(409, json={"error": "temporarily_unavailable"}),
                              httpx.Response(200, json={"access_token": "a", "expires_in": 3600}))
    with pytest.raises(HostedUnavailable):
        provider.access_token()
    assert "token_refresh_denied" not in events.names()
    assert events.items[-1][2:] == ("token_refresh_failed", {"mode": "hosted", "reason": "temporarily_unavailable",
                                                             "purpose": "calendar"})
    assert provider.access_token() == "a"
    provider.close()


def test_regression_a_missing_right_is_named_as_such():
    provider, events = hosted(httpx.Response(409, json={"error": "missing_scopes"}))
    with pytest.raises(OAuthTokenError) as raised:
        provider.access_token()
    assert raised.value.reason == "scope"
    assert events.items[-1][:3] == ("ERROR", "google_oauth", "token_scope_missing")
    assert "token_refresh_denied" not in events.names()
    assert access_cause(raised.value) == "scope_missing"
    provider.close()


@pytest.mark.parametrize("code", ["reconnect_required", "disconnected", "unknown_connection"])
def test_a_refused_hosted_renewal_still_asks_to_connect_again(code):
    provider, events = hosted(httpx.Response(409, json={"error": code}))
    with pytest.raises(OAuthTokenError) as raised:
        provider.access_token()
    assert raised.value.reason == "refused" and access_cause(raised.value) == "login_rejected"
    assert events.names()[-1] == "token_refresh_denied"
    provider.close()


@pytest.mark.parametrize(("answer", "expected"), [
    ({"refresh_expires_in": 86400}, {"refresh_expires_at": "2026-12-19T09:00:00+00:00"}),
    ({}, {}), ({"refresh_expires_in": 0}, {}), ({"refresh_expires_in": "bald"}, {}),
    ({"refresh_expires_in": True}, {}),
])
def test_the_hosted_expiry_is_passed_on_only_when_the_service_knows_it(answer, expected):
    provider, events = hosted(httpx.Response(200, json={"access_token": "a", "expires_in": 3600, **answer}))
    provider.access_token()
    assert events.items[-1][2:] == ("token_credentials_accepted",
                                    {"mode": "hosted", "purpose": "calendar", **expected})
    provider.close()


def test_the_auth_service_reads_googles_expiry_and_rejects_nonsense():
    assert TokenAnswer.model_validate({**OK, "refresh_token_expires_in": 60}).refresh_token_expires_in == 60
    assert TokenAnswer.model_validate(OK).refresh_token_expires_in is None
    with pytest.raises(ValueError):
        TokenAnswer.model_validate({**OK, "refresh_token_expires_in": 0})


# --- stored status and notices ----------------------------------------------------------------------


@pytest.fixture
def recorder(tmp_path):
    with JsonStore(tmp_path / "data") as store:
        now = [T0]
        health = ConnectionHealthRecorder(store, lambda: now[0])
        health.now = now
        yield health


def accepted(recorder, expires=None, **context):
    extra = {"refresh_expires_at": expires} if expires is not None else {}
    recorder.observe("token_credentials_accepted", {"service": "google_oauth", **context, **extra})


def test_a_missing_right_is_kept_apart_from_a_refused_renewal(recorder):
    recorder.observe("token_scope_missing", {"service": "google_oauth", "profile": 2, "binding_generation": "g"})
    assert [(item.key, item.number, item.code) for item in current(recorder.store)] == [
        ("google_oauth:profile-2", 2, "permission_denied")]
    recorder.observe("token_refresh_failed", {"service": "google_oauth", "profile": 2, "binding_generation": "g"})
    assert len(current(recorder.store)) == 1  # an outage neither adds nor clears anything
    accepted(recorder, profile=2, binding_generation="g")
    assert current(recorder.store) == ()


def test_the_expiry_warning_appears_only_close_to_a_known_date(recorder):
    bound = {"profile": 2, "binding_generation": "g"}
    accepted(recorder, (T0 + EXPIRY_WARNING + timedelta(hours=1)).isoformat(), **bound)
    assert expiring(recorder.store, T0) == ()  # known, but not close yet
    items = expiring(recorder.store, T0 + timedelta(hours=2))
    assert [(item.key, item.service, item.number) for item in items] == [("google_oauth:profile-2", "google_oauth", 2)]
    assert expiring(recorder.store, T0 + EXPIRY_WARNING + timedelta(hours=2)) == ()  # past: the refusal will tell
    accepted(recorder, **bound)  # the provider no longer names a date: nothing is invented
    assert expiring(recorder.store, T0 + timedelta(hours=2)) == ()
    assert recorder.store.load(EXPIRY_STATE, {})["items"] == {}


def test_expiry_entries_follow_refusals_new_grants_retired_clients_and_removal(recorder):
    soon = (T0 + timedelta(days=1)).isoformat()
    accepted(recorder, soon)
    assert len(expiring(recorder.store, T0)) == 1
    accepted(recorder, soon)  # a repetition writes nothing new
    recorder.observe("token_refresh_denied", {"service": "google_oauth"})
    assert expiring(recorder.store, T0) == ()  # the refusal itself is shown now
    accepted(recorder, soon, profile=1, binding_generation="g1")
    recorder.observe("binding_activated", {"service": "google_oauth", "profile": 1, "binding_generation": "g2"})
    assert expiring(recorder.store, T0) == ()  # a new grant has its own lifetime
    accepted(recorder, soon, profile=1, binding_generation="g1")  # late success of the retired client
    assert expiring(recorder.store, T0) == ()
    accepted(recorder, soon, profile=1, binding_generation="g2")
    accepted(recorder, "kein Datum", profile=3, binding_generation="g3")
    assert [item.number for item in expiring(recorder.store, T0)] == [1]
    recorder.retain(["todoist"])
    assert expiring(recorder.store, T0) == ()


def test_a_damaged_expiry_file_shows_nothing(recorder):
    recorder.store.save(EXPIRY_STATE, {"schema_version": 1, "items": {"x": {"service": 5}}})
    assert expiring(recorder.store, T0) == ()
    accepted(recorder, (T0 + timedelta(days=1)).isoformat())  # and is replaced by the next known date
    assert len(expiring(recorder.store, T0)) == 1


def html(**facts):
    return render_banners(problem_banners(ProblemFacts(**facts), "Europe/Berlin", operator=True))


def expiry(key="google_oauth:profile-2", number=2, service="google_oauth"):
    from mailhelp.support.connection_health import ConnectionExpiry
    return ConnectionExpiry(key=key, service=service, number=number, expires=T0 + timedelta(days=1))


def test_the_expiry_notice_names_the_date_and_leads_to_the_same_profile():
    text = html(hosted=True, expiring=(expiry(),))
    assert 'data-banner="expiry:google_oauth:profile-2"' in text
    assert "<strong>Google-Anmeldung (Zielprofil 2): Die Freigabe läuft am 19.12.2026, 10:00 Uhr ab.</strong>" in text
    assert 'href="/google/verbinden?profile=2">Google erneut verbinden</a>' in text
    local = html(expiring=(expiry("google_oauth", None),))
    assert "<strong>Google-Anmeldung: Die Freigabe" in local
    assert 'href="/einstellungen/verbindungen#profil-1">Verbindung prüfen</a>' in local  # 9.10.2: its card
    mailbox = html(hosted=True, mailbox_auth={3: "gmail"}, expiring=(expiry("google_oauth:mailbox-3", 3),))
    assert 'href="/postfach/oauth?provider=gmail&amp;mailbox=3">Postfach erneut verbinden</a>' in mailbox
    with use_locale(Locale.EN):
        english = html(expiring=(expiry(),))
    assert "The authorisation expires on" in english


def problem(service, code, key=None, number=None):
    return ConnectionProblem(key=key or service, service=service, number=number, code=code, first_seen=T0,
                             last_seen=T0, sequence=1)


def test_regression_a_refused_google_sign_in_is_one_notice_leading_to_the_same_profile():
    """Until 9.8.13 the refused renewal and the failed calendar check of the same profile were two notices."""
    text = html(hosted=True, connections=(problem("google_oauth", "refresh_denied", "google_oauth:profile-2", 2),),
                access=(AccessProblem("google_calendar", 2, "login_rejected", T0),
                        AccessProblem("google_tasks", 2, "login_rejected", T0),
                        AccessProblem("google_calendar", 1, "login_rejected", T0)))
    assert text.count("system-banner") == 2
    assert 'href="/google/verbinden?profile=2">Google erneut verbinden</a>' in text
    assert 'data-banner="access:google_calendar:1:login_rejected"' in text  # another profile stays visible
    scope = html(hosted=True, connections=(problem("google_oauth", "permission_denied"),),
                 access=(AccessProblem("google_tasks", 1, "scope_missing", T0),))
    assert scope.count("system-banner") == 1
    assert "Google-Anmeldung: Zugriff verweigert – eine nötige Berechtigung fehlt." in scope


def test_a_missing_right_found_by_the_access_check_leads_to_a_new_sign_in():
    text = html(hosted=True, access=(AccessProblem("google_tasks", 2, "scope_missing", T0),))
    assert "<strong>Google Tasks (Zielprofil 2): Eine nötige Berechtigung fehlt.</strong>" in text
    assert 'href="/google/verbinden?profile=2">Google erneut verbinden</a>' in text


def test_a_damaged_status_file_does_not_hide_a_known_expiry(recorder):
    accepted(recorder, (T0 + timedelta(days=1)).isoformat())
    recorder.store.save("connection-health", {"schema_version": 2, "problems": "kaputt"})
    assert [item.key for item in expiring(recorder.store, T0)] == ["google_oauth"]


def test_the_auth_service_passes_on_only_the_end_google_named(service):  # noqa: F811 - the fixture
    from inboxstride_auth.google import TokenAnswer as Answer
    from inboxstride_auth.http_api import _call
    from tests.fakes.auth_service import ANNA, receipt_of, sign_in
    _job, _url, _state, redirect = sign_in(service)
    redeemed = service.redeem("anna", ANNA, receipt_of(redirect))
    connection = service.activate("anna", ANNA, redeemed.id, redeemed.version)
    assert "refresh_expires_in" not in _call(service, "anna", "/intern/token", {"connection": connection.id})
    answers = iter([Answer.model_validate({**OK, "access_token": "a2", "refresh_token_expires_in": 7200}),
                    Answer.model_validate({**OK, "access_token": "a3"})])
    service.google.refresh = lambda _token: next(answers)
    service.clock_.tick = 4000  # the first token has run out: Google names the end of the grant
    assert _call(service, "anna", "/intern/token", {"connection": connection.id})["refresh_expires_in"] == 7200
    service.clock_.tick = 4100  # from the cache, counting down
    assert service.grant_remaining(connection.id) == 7100
    service.clock_.tick = 11300  # past the end: nothing is passed on
    assert service.grant_remaining(connection.id) is None
    service.access_token("anna", connection.id)  # renewed; Google names no end any more
    service.clock_.tick = 11400
    assert service.grant_remaining(connection.id) is None
    service.disconnect("anna", connection.id)
    assert service.grant_remaining(connection.id) is None
