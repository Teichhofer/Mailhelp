"""9.0: every durable boundary of a hosted profile activation, with simulated central service and providers."""
import hashlib
from types import SimpleNamespace as NS
from urllib.parse import parse_qs, urlsplit

import pytest
import yaml

from mailhelp.config import TargetProfileSettings
from mailhelp.proposals.target_profiles import ProfileWriters
from tests.fakes.hosted_web import central, fields  # noqa: F401
from tests.fakes.initial_harness import initial  # noqa: F401
from tests.fakes.oauth_90 import profile_runtime


@pytest.fixture
def activated(configured, central):
    context = profile_runtime(configured, central)
    yield context
    context.runtime.close()


class Tampered:
    """The real central client whose answers for one route are changed or fail once."""

    def __init__(self, client, route, change):
        self.client, self.route, self.change = client, route, change

    def post(self, path, data):
        if path == self.route and self.change is not None:
            change, self.change = self.change, None
            return change(self.client.post(path, data))
        return self.client.post(path, data)


def tamper(c, route, change):
    hub = Tampered(c.central.client(), route, change)
    c.runtime.hub = lambda: hub
    return hub


def start(c, profile=1):
    browser = c.context.web.browser
    page = browser.request("GET", f"/google/verbinden?profile={profile}")
    form = fields(page.body.decode(), "/google/verbinden")
    answer = browser.request("POST", "/google/verbinden", form)
    assert answer.status == 303, answer.body
    return form, answer.headers["Location"]


def validated(c, profile=1):
    form, location = start(c, profile)
    receipt = parse_qs(urlsplit(c.central.google_return(location)).query)["beleg"][0]
    operation = c.runtime.complete(c.actor, "google", receipt)
    assert operation.status == "validated"
    return form, operation


def failing(error):
    def change(_answer):
        raise error
    return change


def test_a_missing_or_outdated_central_service_never_starts_a_sign_in(activated):
    c = activated
    c.runtime.hub = lambda: None
    with pytest.raises(ValueError, match="Anmeldedienst nicht"):
        c.runtime.start(c.actor, "google", 1, *c.runtime.snapshot(1, "google")[1:], "key-0001")
    tamper(c, "/intern/providers", lambda answer: {**answer, "activation_protocols": [1]})
    with pytest.raises(ValueError, match="aktualisiert"):
        c.runtime.start(c.actor, "google", 1, *c.runtime.snapshot(1, "google")[1:], "key-0001")
    tamper(c, "/intern/start", lambda answer: {**answer, "job": "f" * 32})
    with pytest.raises(ValueError, match="Falscher Anmeldeauftrag"):
        c.runtime.start(c.actor, "google", 1, *c.runtime.snapshot(1, "google")[1:], "key-0002")
    with pytest.raises(ValueError, match="Kein passender"):
        c.runtime.pending(c.actor, "notion")


def test_a_repeated_start_after_the_receipt_leads_to_the_progress_page_not_a_new_order(activated):
    c = activated
    form, operation = validated(c)
    url = c.runtime.start(c.actor, "google", 1, int(form["version"]), form["revision"], form["key"])
    assert url == "/google/kalender?auftrag=" + operation.id
    identity = hashlib.sha256(b"anna" + bytes([10]) + b"microsoft-1").hexdigest()[:32]
    microsoft = c.runtime.engine.begin(operation.model_copy(update={
        "id": identity, "provider": "microsoft", "key": "microsoft-1", "status": "validated"}))
    assert microsoft.status == "validated"
    assert c.runtime.start(c.actor, "microsoft", 1, int(form["version"]), form["revision"], "microsoft-1") == (
        "/microsoft/ziele?auftrag=" + identity)
    with pytest.raises(ValueError, match="Anmeldebindung"):
        c.runtime._adopt_reply(c.actor, "google", {"job": operation.id, "target": "profile:2",
                                                   "purpose": "calendar"})


def test_resume_after_reauthentication_recovers_the_bound_order_in_a_new_session(activated):
    c = activated
    _form, location = start(c)
    c.central.google_return(location)  # the receipt never reaches the browser of the old session
    operation = c.runtime.pending(c.actor, "google")
    assert operation.status == "pending"
    token = c.context.web.auth._new_session("second device")
    other = "web:" + c.context.web.auth.authenticate(token).id
    tamper(c, "/intern/recover", lambda answer: {**answer, "purpose": "notion"})
    with pytest.raises(ValueError, match="Anmeldebindung"):
        c.runtime.resume(other, "google", operation.id)
    tamper(c, "", None)
    resumed = c.runtime.resume(other, "google", operation.id)
    assert resumed.status == "validated" and resumed.actor == other
    c.runtime.advance()
    assert c.runtime.engine.operation(operation.id).status == "active"
    assert c.runtime.resume(other, "google", operation.id).status == "active"  # repeated: nothing changes


def test_resume_of_an_already_redeemed_order_reads_its_state_without_recovery(activated):
    c = activated
    _form, location = start(c)
    receipt = parse_qs(urlsplit(c.central.google_return(location)).query)["beleg"][0]
    operation = c.runtime.pending(c.actor, "google")
    c.central.service.redeem("anna", operation.session, receipt)  # redeemed, but the answer was lost
    assert c.runtime.resume(c.actor, "google", operation.id).status == "validated"


@pytest.mark.parametrize("drafted", [True, False])
def test_a_second_profile_is_activated_and_installed_without_touching_profile_one(activated, drafted):
    c = activated
    cfg = c.runtime.settings().model_copy(update={"target_profiles": [TargetProfileSettings(
        id=2, label="Arbeit", google_calendar="familie@group.calendar.google.com", todoist_project="inbox")]})
    (c.context.tmp_path / "config.yaml").write_text(yaml.safe_dump(cfg.model_dump(mode="json")), encoding="utf-8")
    c.context.app.settings = c.context.app.configuration.active = cfg
    c.context.app.profile_writers = ProfileWriters({1: c.context.app.profile_writers})
    setup = c.context.runtime.setup
    draft = [entry.model_dump(mode="json") for entry in cfg.target_profiles]
    if drafted:
        setup.save(c.actor, setup.state().version, "draft-profile-2", 1, {"target_profiles": draft})
    first = c.context.app.calendar
    validated(c, 2)
    c.runtime.advance()
    operation = c.runtime.pending(c.actor, "google")
    assert operation.status == "active", operation
    saved = c.runtime.settings()
    assert saved.target_profiles[0].google_connection == operation.candidate
    assert saved.targets.google_connection == "" and c.context.app.calendar is first
    assert c.context.app.profile_writers.profiles[2].calendar._token_provider.connection == operation.candidate
    assert c.context.app.settings.target_profiles[0].google_connection == operation.candidate
    if drafted:
        assert setup.state().patch["target_profiles"][0]["google_connection"] == operation.candidate
    else:
        assert setup.state().patch == {}


@pytest.mark.parametrize("route,change,match", [
    ("/intern/activation/prepare", lambda answer: {**answer, "connection": "0" * 32}, "prepared"),
    ("/intern/activation/commit", lambda answer: {**answer, "generation": 99}, "committing"),
    ("/intern/activation/finalize", lambda answer: {**answer, "status": "committed"}, "installing"),
])
def test_contradicting_central_answers_never_count_as_activation(activated, route, change, match):
    c = activated
    validated(c)
    tamper(c, route, change)
    c.runtime.advance()
    operation = c.runtime.pending(c.actor, "google")
    assert operation.error == "activation_failed" and operation.status != "active"
    tamper(c, "", None)
    c.runtime.advance()
    assert c.runtime.engine.operation(operation.id).status == "active"


def test_a_lost_commit_answer_is_replayed_without_writing_the_configuration_twice(activated):
    c = activated
    validated(c)
    tamper(c, "/intern/activation/commit", failing(OSError("synthetic outage")))
    c.runtime.advance()
    operation = c.runtime.pending(c.actor, "google")
    assert operation.status == "committing" and operation.error == "activation_failed"
    written = (c.context.tmp_path / "config.yaml").read_bytes()
    version = c.context.runtime.setup.state().version
    c.runtime.advance()
    assert c.runtime.engine.operation(operation.id).status == "active"
    assert (c.context.tmp_path / "config.yaml").read_bytes() == written
    assert c.context.runtime.setup.state().version == version  # the draft marker exists already


def test_changes_between_the_durable_steps_stop_the_activation(activated, monkeypatch):
    c = activated
    _form, operation = validated(c)
    original = c.runtime.engine.event

    def concurrent(event, context):
        original(event, context)
        if context["status"] == "committing":
            cfg = yaml.safe_load((c.context.tmp_path / "config.yaml").read_text(encoding="utf-8"))
            cfg["personal_info"] = "Concurrent edit"
            (c.context.tmp_path / "config.yaml").write_text(yaml.safe_dump(cfg), encoding="utf-8")

    monkeypatch.setattr(c.runtime.engine, "event", concurrent)
    c.runtime.advance()
    assert c.runtime.engine.operation(operation.id).status == "committing"
    assert c.runtime.settings().personal_info == "Concurrent edit"
    assert c.runtime.settings().targets.google_connection == ""


def test_a_changed_saved_generation_or_missing_credentials_block_the_runtime_switch(activated, monkeypatch):
    c = activated
    _form, operation = validated(c)
    original = c.runtime.engine.event

    def edited(event, context):
        original(event, context)
        if context["status"] == "installing":
            path = c.context.tmp_path / "config.yaml"
            path.write_text(path.read_text(encoding="utf-8") + "\n# edited\n", encoding="utf-8")

    monkeypatch.setattr(c.runtime.engine, "event", edited)
    before = c.context.app.calendar
    c.runtime.advance()
    assert c.runtime.engine.operation(operation.id).error == "activation_failed"
    assert c.context.app.calendar is before
    c.runtime.credentials = lambda cfg: None
    with pytest.raises(ValueError, match="Zugangsdaten"):
        c.runtime.install(c.runtime.engine.operation(operation.id).model_copy(update={
            "prepared": {**c.runtime.engine.operation(operation.id).prepared, "after": c.runtime.revision()}}))


def test_a_failed_runtime_switch_closes_the_new_writers_and_keeps_the_old_ones(activated, monkeypatch):
    c = activated
    validated(c)
    closed = []
    import mailhelp.app.oauth_profile_runtime as module
    built = module.build_writers

    def build(*args, **kwargs):
        pair = built(*args, **kwargs)
        monkeypatch.setattr(pair, "close", lambda: closed.append(pair))
        return pair

    def broken(*_args):
        raise RuntimeError("synthetic install failure")

    monkeypatch.setattr(module, "build_writers", build)
    monkeypatch.setattr(c.runtime, "_install_pair", broken)
    before = c.context.app.calendar
    c.runtime.advance()
    assert len(closed) == 1 and c.context.app.calendar is before
    assert c.runtime.pending(c.actor, "google").status == "installing"


def test_the_session_is_checked_again_inside_the_saving_and_switching_steps(activated, monkeypatch):
    c = activated
    _form, operation = validated(c)
    tamper(c, "/intern/activation/commit", failing(OSError("synthetic outage")))
    c.runtime.advance()
    current = c.runtime.engine.operation(operation.id)
    assert current.status == "committing"
    tamper(c, "", None)
    monkeypatch.setattr(c.runtime, "authorize", lambda operation: False)
    with pytest.raises(PermissionError, match="Sitzung"):
        c.runtime.persist(current)
    before = c.context.app.calendar
    with pytest.raises(PermissionError, match="Laufzeitübernahme"):
        c.runtime.install(current)
    assert c.context.app.calendar is before


def test_selection_and_finalisation_check_the_bound_connection(activated):
    c = activated
    _form, location = start(c)
    receipt = parse_qs(urlsplit(c.central.google_return(location)).query)["beleg"][0]
    c.runtime.complete(c.actor, "google", receipt)
    c.runtime.advance()
    version = c.context.runtime.setup.state().version
    with pytest.raises(ValueError, match="Verbindung inzwischen"):
        c.runtime.choose(c.actor, "google", 1, version - 1, "choice-1", {})
    operation = c.runtime.save_choice(c.actor, 1, {"google_calendar": "familie@group.calendar.google.com"},
                                      version, "choice-2")
    assert operation.kind == "selection"
    cfg = yaml.safe_load((c.context.tmp_path / "config.yaml").read_text(encoding="utf-8"))
    cfg["targets"]["google_connection"] = "9" * 32
    (c.context.tmp_path / "config.yaml").write_text(yaml.safe_dump(cfg), encoding="utf-8")
    stale = c.runtime.engine.operation(operation.id).model_copy(update={"revision": c.runtime.revision()})
    with pytest.raises(ValueError, match="Zugang inzwischen"):
        c.runtime.prepare(stale)
    assert c.runtime.save_choice(c.actor, 1, {"timezone": "x"}, version, "choice-3") is None
    posted = []
    c.runtime.hub = lambda: NS(post=lambda path, data: posted.append((path, data)) or {"status": "active"})
    direct = stale.model_copy(update={"mode": "direct", "previous": "8" * 32, "kind": "sign_in"})
    c.runtime.finalize(direct)
    assert posted == [("/intern/disconnect", {"connection": "8" * 32})]


def test_calendar_choices_are_read_with_the_new_hosted_access(activated):
    c = activated
    validated(c)
    c.runtime.advance()
    choices = c.runtime.google_choices(1, False)
    assert ("familie@group.calendar.google.com", "Familie") in [tuple(item) for item in choices]


def test_a_direct_sign_in_in_the_running_app_switches_at_the_next_cycle(activated):
    from mailhelp.external.oauth import google_scopes
    from mailhelp.runtime.oauth_web import BrowserOAuth, OAuthConfig
    from tests.fakes.oauth_providers_90 import ProviderApi

    c = activated
    api = ProviderApi()
    c.runtime.transport = api.transport
    scopes = google_scopes(c.runtime.settings().targets) + " openid"
    service = BrowserOAuth(c.context.tmp_path, c.context.web.store, lambda actor: True,
                           lambda profile, provider: OAuthConfig("synthetic-client", "synthetic-secret", "common",
                               "http://localhost:8765/auth/google/callback", scopes), lambda value: "s" + value)
    service.transport = api.transport
    service.activation, c.runtime.direct = c.runtime, service
    job = service.start("google", c.actor, 1, "direct-1", service.revision(1, "google"))
    receipt = service.defer_callback(job.id, "google", "private-code")
    before = c.context.app.calendar
    assert service.finish_callback(job.id, c.actor, "google", receipt).status == "committing"
    service.tick(job.id)  # the running app switches only at its next safe cycle boundary
    assert c.runtime.engine.operation(job.id).status == "validated" and c.context.app.calendar is before
    c.runtime.advance()
    assert c.runtime.engine.operation(job.id).status == "active"
    assert c.context.app.calendar is not before
    service.tick(job.id)
    assert service.job(job.id, c.actor).status == "done"


@pytest.mark.parametrize("kind", ["topics", "senders"])
def test_a_foreign_kind_of_draft_is_only_marked_not_merged(activated, kind):
    c = activated
    setup = c.context.runtime.setup
    state = setup.state()
    state.kind, state.patch = kind, {"topics": ["synthetic"]} if kind == "topics" else {}
    setup._save(state)
    validated(c)
    c.runtime.advance()
    operation = c.runtime.pending(c.actor, "google")
    assert operation.status == "active"
    assert setup.state().operations["oauth:" + operation.id] == operation.id
    assert setup.state().patch == state.patch


def test_a_hosted_first_run_sign_in_is_bound_to_this_installation(initial, central):
    from tests.fakes.hosted_google import settings as hosted_settings

    h = initial
    h.advance()
    state = h.setup.state()
    state.config["hosted_auth"] = hosted_settings().model_dump()
    h.setup._save(state)
    runtime = h.oauth.activation
    runtime.hub = lambda: central.client()
    url = runtime.start(h.actor, "google", 1, *runtime.snapshot(1, "google")[1:], "first-run-1")
    job = next(iter(central.service.state.read().jobs.values()))
    assert job.target == runtime._remote_target(runtime.pending(h.actor, "google")) and job.target.startswith("draft:")
    assert url.startswith("https://")
