"""9.0: direct sign-ins (Google, Microsoft, Notion) at every durable boundary; simulated providers only."""
import json
from threading import Event
from types import SimpleNamespace as NS

import httpx
import pytest

from mailhelp.external.oauth_grants import grant_path
from mailhelp.runtime.oauth_web import OAuthConfig
from tests.fakes.hosted_web import fields
from tests.fakes.initial_harness import initial, request  # noqa: F401
from tests.fakes.oauth_providers_90 import ProviderApi

NOTION_GRANT = {"access_token": "private-notion-access", "refresh_token": "private-notion-refresh",
                "workspace_id": "workspace", "bot_id": "bot", "token_type": "bearer"}


def prepare(h, provider="google"):
    h.advance()
    h.setup.save(h.actor, h.form(4, MICROSOFT_CLIENT_ID="synthetic-ms"))
    original = h.oauth.config
    h.oauth.config = lambda profile, name: (OAuthConfig("synthetic-notion", "synthetic-notion-secret", "",
        "http://localhost:8765/auth/notion/callback") if name == "notion" else original(profile, name))
    api = ProviderApi()
    h.oauth.transport = h.oauth.activation.transport = api.transport
    job = h.oauth.start(provider, h.actor, 1, "a" * 32, h.oauth.revision(1, provider))
    return api, job


def returned(h, job, provider="google"):
    receipt = h.oauth.defer_callback(job.id, provider, "private-code")
    page = request(h, "GET", f"/auth/{provider}/callback?state={job.id}&beleg={receipt}")
    return fields(page.body.decode(), f"/auth/{provider}/callback")


def switch_session(h):
    h.token = h.auth._new_session("second device")
    h.session = h.auth.authenticate(h.token)
    h.actor = "web:" + h.session.id


def test_missing_google_rights_never_store_a_grant(initial):
    h = initial
    api, job = prepare(h)
    api.overrides["/token"] = httpx.Response(200, json={"access_token": "private-access", "token_type": "Bearer",
        "refresh_token": "private-refresh", "expires_in": 60, "scope": "openid"})
    assert request(h, "POST", "/auth/google/callback", returned(h, job)).status == 303
    assert h.oauth.job(job.id, h.actor).status == "failed"
    assert h.oauth.activation.engine.operation(job.id).status == "pending"
    assert not grant_path(h.directory, job.id).exists()
    with pytest.raises(PermissionError):
        h.oauth.finish_callback("0" * 64, h.actor, "google", "receipt")


def test_missing_microsoft_rights_fail_the_device_sign_in(initial):
    h = initial
    api, job = prepare(h, "microsoft")
    api.overrides["/common/oauth2/v2.0/token"] = httpx.Response(200, json={
        "access_token": "private-access", "refresh_token": "private-refresh", "token_type": "Bearer",
        "expires_in": 3600, "scope": "User.Read"})
    h.oauth.tick(job.id)
    job = h.oauth.job(job.id, h.actor)
    job.next_poll = 0
    h.oauth._update(job)
    h.oauth.tick(job.id)
    assert h.oauth.job(job.id, h.actor).status == "failed"
    assert not grant_path(h.directory, job.id).exists()


def test_an_exchanged_token_waits_for_a_new_session_and_is_resumed_without_another_exchange(initial):
    h = initial
    api, job = prepare(h)
    job.status, job.token = "committing", "private-refresh"  # the exchange finished, then the process stopped
    h.oauth._update(job)
    h.auth.revoke(h.session.id)
    h.oauth.tick(job.id)
    operation = h.oauth.activation.engine.operation(job.id)
    assert operation.status == "pending" and operation.error == "authorization_required"
    assert next(item for item in h.oauth.state().jobs if item.id == job.id).status == "committing"
    switch_session(h)
    page = request(h, "GET", "/auth/status/" + job.id)
    assert "Sicher fortsetzen" in page.body.decode()
    form = fields(page.body.decode(), "/auth/google/callback")
    count = len(api.requests)
    assert request(h, "POST", "/auth/google/callback", form).status == 303
    assert h.oauth.activation.engine.operation(job.id).status == "active"
    assert not any(b"authorization_code" in request.content for request in api.requests[count:])
    assert h.oauth.activation.settings().targets.oauth_grants == {"google": job.id}


def test_a_crash_after_the_exchange_is_finished_by_the_next_tick(initial):
    h = initial
    _api, job = prepare(h)
    job.status, job.token = "committing", "private-refresh"
    h.oauth._update(job)
    h.oauth.tick(job.id)
    assert h.oauth.activation.engine.operation(job.id).status == "active"
    assert h.oauth.job(job.id, h.actor).status == "done"


def test_a_pending_direct_order_cannot_be_resumed_before_the_provider_answered(initial):
    h = initial
    _api, job = prepare(h)
    with pytest.raises(ValueError, match="erneut starten"):
        h.oauth.activation.resume(h.actor, "google", job.id)


def test_another_session_of_the_same_owner_can_finish_the_returned_sign_in(initial):
    h = initial
    _api, job = prepare(h)
    form = returned(h, job)
    switch_session(h)
    form["csrf"] = h.auth.csrf_token(h.session.id)
    assert request(h, "POST", "/auth/google/callback", form).status == 303
    operation = h.oauth.activation.engine.operation(job.id)
    assert operation.status == "active" and operation.actor == h.actor
    assert not (h.directory / ".oauth-callbacks" / (job.id + ".json")).exists()


def test_a_changed_setup_before_the_return_blocks_the_activation(initial):
    h = initial
    _api, job = prepare(h)
    form = returned(h, job)
    h.setup.save(h.actor, h.form(1, timezone="Europe/Vienna", password="synthetic-password"))
    request(h, "POST", "/auth/google/callback", form)
    operation = h.oauth.activation.engine.operation(job.id)
    assert operation.status == "pending" and operation.error == "authorization_required"
    assert not grant_path(h.directory, job.id).exists()


def test_a_grant_saved_before_a_crash_is_reused_not_overwritten(initial):
    h = initial
    _api, job = prepare(h)
    grant_path(h.directory, job.id).parent.mkdir(parents=True, exist_ok=True)
    grant_path(h.directory, job.id).write_text(json.dumps({"refresh_token": "private-saved"}), encoding="utf-8")
    job.status, job.token = "committing", "private-refresh"
    h.oauth._update(job)
    h.oauth.tick(job.id)
    assert h.oauth.activation.engine.operation(job.id).status == "active"
    assert "private-saved" in grant_path(h.directory, job.id).read_text(encoding="utf-8")


def test_a_failing_target_check_keeps_the_direct_order_open(initial):
    h = initial
    api, job = prepare(h)
    api.overrides["/v1/userinfo"] = httpx.Response(500)
    request(h, "POST", "/auth/google/callback", returned(h, job))
    operation = h.oauth.activation.engine.operation(job.id)
    assert operation.error == "activation_failed" and operation.status == "validated"
    assert h.oauth.job(job.id, h.actor).status == "committing"


def test_direct_notion_sign_in_activates_with_the_private_grant(initial):
    h = initial
    api, job = prepare(h, "notion")
    api.overrides["/v1/oauth/token"] = httpx.Response(200, json=NOTION_GRANT)
    assert request(h, "POST", "/auth/notion/callback", returned(h, job, "notion")).status == 303
    operation = h.oauth.activation.engine.operation(job.id)
    assert operation.status == "needs_target", operation  # the mapping is chosen separately
    assert h.oauth.activation.settings().targets.oauth_grants["notion"] == job.id
    grant_path(h.directory, job.id).unlink()
    with pytest.raises(ValueError, match="Vorbereiteter Zugang"):
        h.oauth.activation._token(operation)


def test_calendar_choices_without_a_new_access_use_the_previously_saved_direct_token(initial):
    h = initial
    api, _job = prepare(h)
    assert h.oauth.activation.google_choices(1, False) == [("calendar-a", "Kalender A")]
    assert all(request.method in {"GET", "POST"} and "calendar/v3/calendars/" not in str(request.url)
               for request in api.requests)


def test_the_main_loop_wait_ends_on_wake_deadline_request_or_stop(initial):
    h = initial
    runtime = h.oauth.activation
    runtime.app = NS(stop_event=Event())
    runtime.wait(0)
    runtime.wake.set()
    runtime.wait(30)
    runtime.wake.clear()
    runtime.app.stop_event.set()
    runtime.wait(30)


def test_the_status_page_shows_the_device_code_only_to_its_own_session(initial):
    h = initial
    _api, job = prepare(h, "microsoft")
    h.oauth.tick(job.id)
    page = request(h, "GET", "/auth/status/" + job.id).body.decode()
    assert "Anmeldung läuft" in page and "CODE-9000" in page
    assert request(h, "GET", "/auth/status/" + "f" * 64).status == 409
    switch_session(h)
    other = request(h, "GET", "/auth/status/" + job.id).body.decode()
    assert "CODE-9000" not in other and "Sicher fortsetzen" in other
    form = fields(other, "/auth/microsoft/callback")
    assert request(h, "POST", "/auth/microsoft/callback", form).status == 409  # the provider has not answered


@pytest.mark.parametrize("provider,link", [("google", "/auth/google/kalender?profile=1"),
                                           ("notion", "/notion/datenquelle?profile=1")])
def test_the_status_page_links_the_required_target_choice(initial, provider, link):
    h = initial
    api, job = prepare(h, provider)
    api.calendars.append({"id": "calendar-b", "summary": "Kalender B", "accessRole": "owner"})
    api.overrides["/v1/oauth/token"] = httpx.Response(200, json=NOTION_GRANT)
    request(h, "POST", f"/auth/{provider}/callback", returned(h, job, provider))
    assert h.oauth.activation.engine.operation(job.id).status == "needs_target"
    page = request(h, "GET", "/auth/status/" + job.id).body.decode()
    if provider == "notion":
        link = "/notion/zuordnung?profile=1"  # the only data source was chosen, the mapping is still open
    assert f'href="{link}"' in page and "Angemeldet – Ziel auswählen" in page
    if provider == "google":  # the signed-in account makes the choice effective at once, not as a draft
        choice = request(h, "GET", link).body.decode()
        assert "Ziel auswählen" in choice and "Als Entwurf speichern" not in choice


def test_the_status_page_links_the_microsoft_targets_of_the_order(initial):
    h = initial
    api, job = prepare(h, "microsoft")
    api.graph_calendars.append({"id": "calendar-b", "name": "Kalender B", "canEdit": True})
    state = h.setup.state()
    state.config["targets"].update(calendar_provider="outlook", task_provider="microsoft_todo")
    h.setup._save(state)
    job = h.oauth.start("microsoft", h.actor, 1, "b" * 32, h.oauth.revision(1, "microsoft"))
    h.oauth.tick(job.id)
    job = h.oauth.job(job.id, h.actor)
    job.next_poll = 0
    h.oauth._update(job)
    h.oauth.tick(job.id)
    assert h.oauth.activation.engine.operation(job.id).status == "needs_target"
    page = request(h, "GET", "/auth/status/" + job.id).body.decode()
    assert f'href="/microsoft/ziele?auftrag={job.id}"' in page


def test_notion_data_sources_are_listed_with_the_private_direct_grant(initial, monkeypatch):
    from mailhelp.web import notion_site

    h = initial
    api, job = prepare(h, "notion")
    listing = notion_site.data_sources
    monkeypatch.setattr(notion_site, "data_sources", lambda token, _transport: listing(token, api.transport))
    api.overrides["/v1/oauth/token"] = httpx.Response(200, json=NOTION_GRANT)
    request(h, "POST", "/auth/notion/callback", returned(h, job, "notion"))
    count = len(api.requests)
    page = request(h, "GET", "/notion/datenquelle?profile=1")
    assert page.status == 200 and "Aufgaben" in page.body.decode()
    assert any(r.headers.get("Authorization") == "Bearer private-notion-access" for r in api.requests[count:])
    grant_path(h.directory, job.id).unlink()
    assert request(h, "GET", "/notion/datenquelle?profile=1").status != 200


def test_regression_an_open_google_task_list_choice_links_the_task_list_page(initial):
    """Regression: the status page linked the calendar choice although only the task list was still open."""
    h = initial
    api, _job = prepare(h)
    api.overrides["/tasks/v1/users/@me/lists"] = httpx.Response(200, json={"items": [
        {"id": "list-a", "title": "Liste A"}, {"id": "list-b", "title": "Liste B"}]})
    state = h.setup.state()
    state.config["targets"].update(task_provider="google_tasks", google_tasks_list="@default")
    h.setup._save(state)
    job = h.oauth.start("google", h.actor, 1, "c" * 32, h.oauth.revision(1, "google"))
    request(h, "POST", "/auth/google/callback", returned(h, job))
    assert h.oauth.activation.settings().targets.oauth_pending == ["tasks"]
    page = request(h, "GET", "/auth/status/" + job.id).body.decode()
    assert 'href="/auth/google/aufgabenlisten?profile=1"' in page
    assert "/auth/google/kalender?profile=1" not in page


def test_regression_a_running_google_sign_in_shows_no_microsoft_code_dialog(initial):
    """Regression: the status page showed the Microsoft device-code dialog for every job with an address."""
    h = initial
    _api, job = prepare(h)
    page = request(h, "GET", "/auth/status/" + job.id).body.decode()
    assert "Anmeldung läuft" in page and "Microsoft-Anmeldung" not in page and "Code kopieren" not in page
