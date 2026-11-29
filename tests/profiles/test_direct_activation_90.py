"""Production direct callbacks: GET escrows a code, only a protected POST activates access."""
import json
from urllib.parse import parse_qs, urlsplit

import pytest

from mailhelp.runtime.oauth_web import OAuthJobs
from tests.fakes.hosted_web import fields
from tests.fakes.initial_harness import initial, request
from tests.fakes.oauth_providers_90 import ProviderApi


def prepare(h, provider="google"):
    h.advance()
    h.setup.save(h.actor, h.form(4, MICROSOFT_CLIENT_ID="synthetic-ms"))
    api = ProviderApi()
    h.oauth.transport = h.oauth.activation.transport = api.transport
    job = h.oauth.start(provider, h.actor, 1, "a" * 32, h.oauth.revision(1, provider))
    return api, job


def test_direct_google_return_never_exposes_code_or_changes_access_until_csrf_post(initial):
    h = initial
    api, job = prepare(h)
    script = request(h, "GET", "/static/oauth.js")
    assert script.status == 200 and b"requestSubmit" in script.body
    before, env = h.setup.state().config.copy(), (h.directory / ".env").read_bytes()
    response = request(h, "GET", "/auth/google/callback?state=" + job.id + "&code=private-code", token=False)
    assert response.status == 200 and not api.requests
    assert b"private-code" not in response.body and h.setup.state().config == before
    assert response.headers["Cache-Control"] == "no-store"
    receipt = h.oauth.defer_callback(job.id, "google", "private-code")
    assert receipt == h.oauth.defer_callback(job.id, "google", "private-code")
    with pytest.raises(ValueError, match="geändert"):
        h.oauth.defer_callback(job.id, "google", "different-code")
    page = request(h, "GET", f"/auth/google/callback?state={job.id}&beleg={receipt}")
    form = fields(page.body.decode(), "/auth/google/callback")
    assert "data-oauth-continue" in page.body.decode() and not api.requests
    assert request(h, "POST", "/auth/google/callback", {**form, "csrf": "wrong"}).status == 403
    assert request(h, "POST", "/auth/google/callback", {**form, "receipt": "wrong"}).status == 409
    completed = request(h, "POST", "/auth/google/callback", form)
    assert completed.status == 303
    operation = h.oauth.activation.engine.operation(job.id)
    assert operation.status == "active", operation
    target = h.oauth.activation.settings().targets
    assert target.oauth_grants == {"google": job.id} and target.google_calendar == "calendar-a"
    assert not (h.directory / "config.yaml").exists()  # first-run completion still owns the activation marker
    assert (h.directory / ".env").read_bytes() == env
    assert not (h.directory / ".oauth-callbacks" / (job.id + ".json")).exists()
    assert b"private-refresh" in (h.directory / ".oauth-grants" / (job.id + ".json")).read_bytes()
    journal = (h.store.directory / "oauth-activations.json").read_text()
    assert all(secret not in journal for secret in ("private-refresh", "private-access", "private-code"))
    count = len(api.requests)
    assert request(h, "POST", "/auth/google/callback", form).status == 303
    assert len(api.requests) == count
    assert "Verbunden" in request(h, "GET", completed.headers["Location"]).body.decode()


def test_direct_microsoft_device_consent_activates_without_env_overwrite(initial):
    h = initial
    api, job = prepare(h, "microsoft")
    before = (h.directory / ".env").read_bytes()
    h.oauth.tick(job.id)
    job = h.oauth.job(job.id, h.actor)
    assert job.status == "pending" and job.user_code == "CODE-9000"
    job.next_poll = 0
    h.oauth._update(job)
    h.oauth.tick(job.id)
    operation = h.oauth.activation.engine.operation(job.id)
    assert operation.status == "active", operation
    assert h.oauth.job(job.id, h.actor).status == "done"
    assert h.oauth.activation.settings().targets.oauth_grants["microsoft"] == job.id
    assert (h.directory / ".env").read_bytes() == before
    assert any(request.url.path == "/v1.0/me" for request in api.requests)


def test_callback_escrow_rejects_expired_foreign_legacy_and_changed_requests(initial):
    h = initial
    _api, job = prepare(h)
    with pytest.raises(ValueError, match="fehlt"):
        h.oauth.defer_callback("0" * 64, "google", "code")
    with pytest.raises(ValueError):
        h.oauth.defer_callback(job.id, "notion", "code")
    with pytest.raises(ValueError):
        h.oauth.defer_callback(job.id, "google", "")
    receipt = h.oauth.defer_callback(job.id, "google", "code")
    with pytest.raises(PermissionError):
        h.oauth.finish_callback(job.id, "web:foreign", "google", receipt)
    with pytest.raises(PermissionError):
        h.oauth.finish_callback(job.id, h.actor, "notion", receipt)
    h.oauth.clock = lambda: job.expires
    with pytest.raises(ValueError):
        h.oauth.defer_callback(job.id, "google", "code")
    assert OAuthJobs.model_validate({"schema_version": 1}).schema_version == 2
    assert json.loads((h.store.directory / "web-oauth.json").read_text())["schema_version"] == 2
