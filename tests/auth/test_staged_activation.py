"""9.0: a replacement never destroys the old access before the runtime acknowledgement."""
from datetime import timedelta
from urllib.parse import parse_qs, urlsplit

import pytest

from inboxstride_auth.models import AuthState
from inboxstride_auth.service import AuthService, Refused
from tests.fakes.auth_service import ANNA, BERT, receipt_of, service, sign_in  # noqa: F401


def ready(service, key, protocol=2):
    _, url = service.start("anna", ANNA, "profile:1", "connect", key, activation_protocol=protocol)
    oauth_state = parse_qs(urlsplit(url).query)["state"][0]
    returned = service.callback(oauth_state, "good", None)
    return service.redeem("anna", ANNA, receipt_of(returned))


def test_regression_replacement_keeps_previous_secret_until_runtime_acknowledges(service):
    first = ready(service, "old", protocol=1)
    old = service.activate("anna", ANNA, first.id, first.version)
    job = ready(service, "replacement")
    prepared = service.prepare_activation("anna", ANNA, job.id, job.version, old.id)
    assert prepared.status == "prepared"
    new = service.commit_activation("anna", ANNA, job.id, job.version)
    assert new.generation == 2 and new.id == job.candidate
    assert service.store.get(old.secret) is not None  # the previous implementation deleted this here
    assert service.access_token("anna", old.id)[0].startswith("access-")
    service.finalize_activation("anna", ANNA, job.id, job.version, new.generation)
    assert service.store.get(old.secret) is None
    with pytest.raises(Refused, match="disconnected"):
        service.access_token("anna", old.id)
    assert service.access_token("anna", new.id)[0].startswith("access-")


def test_first_access_and_all_phases_resume_after_a_restart(service):
    job = ready(service, "first")
    prepared = service.prepare_activation("anna", ANNA, job.id, job.version, "")
    restarted = AuthService(service.state, service.store, service.google, service.clock,
                            monotonic=service.monotonic)
    assert restarted.prepare_activation("anna", ANNA, job.id, job.version, "") == prepared
    new = restarted.commit_activation("anna", ANNA, job.id, job.version)
    assert restarted.commit_activation("anna", ANNA, job.id, job.version) == new
    restarted.finalize_activation("anna", ANNA, job.id, job.version, new.generation)
    restarted.finalize_activation("anna", ANNA, job.id, job.version, new.generation)
    assert restarted.activation_status("anna", ANNA, job.id, job.version).status == "active"
    assert AuthState.model_validate_json(service.state.path.read_text()).activations[job.id].status == "active"


@pytest.mark.parametrize("phase", ["prepare", "commit", "finalize", "status"])
@pytest.mark.parametrize("owner,session", [("bert", ANNA), ("anna", BERT)])
def test_every_phase_rejects_a_foreign_instance_or_session(service, phase, owner, session):
    job = ready(service, "first")
    service.prepare_activation("anna", ANNA, job.id, job.version, "")
    method = getattr(service, phase + "_activation" if phase != "status" else "activation_status")
    extra = {"prepare": [""], "commit": [], "finalize": [1], "status": []}[phase]
    before = service.state.read()
    with pytest.raises(Refused, match="unknown_job"):
        method(owner, session, job.id, job.version, *extra)
    assert service.state.read() == before


def test_wrong_revisions_and_previous_references_cannot_prepare_or_commit(service):
    job = ready(service, "first")
    for version, previous in ((job.version - 1, ""), (job.version, "a" * 32)):
        with pytest.raises(Refused):
            service.prepare_activation("anna", ANNA, job.id, version, previous)
    with pytest.raises(Refused, match="not_prepared"):
        service.commit_activation("anna", ANNA, job.id, job.version)
    with pytest.raises(Refused, match="not_prepared"):
        service.activation_status("anna", ANNA, job.id, job.version)
    service.prepare_activation("anna", ANNA, job.id, job.version, "")
    with pytest.raises(Refused, match="activation_changed"):
        service.prepare_activation("anna", ANNA, job.id, job.version, "a" * 32)
    with pytest.raises(Refused, match="activation_changed"):
        service.commit_activation("anna", ANNA, job.id, job.version - 1)
    with pytest.raises(Refused, match="runtime_not_active"):
        service.finalize_activation("anna", ANNA, job.id, job.version, 1)
    new = service.commit_activation("anna", ANNA, job.id, job.version)
    with pytest.raises(Refused, match="runtime_not_active"):
        service.finalize_activation("anna", ANNA, job.id, job.version, new.generation + 1)


def test_a_prepared_slot_blocks_legacy_activation_and_competing_sign_ins(service):
    job = ready(service, "first")
    service.prepare_activation("anna", ANNA, job.id, job.version, "")
    with pytest.raises(Refused, match="activation_in_progress"):
        service.activate("anna", ANNA, job.id, job.version)
    with pytest.raises(Refused, match="activation_in_progress"):
        service.start("anna", ANNA, "profile:1", "connect", "competing")
    assert service.start("anna", ANNA, "profile:2", "connect", "independent")[0].target == "profile:2"
    service.clock_.now += timedelta(minutes=11)
    service.sweep()
    # Once prepared, expiry never destroys a candidate that may already be committed locally.
    assert service.store.get("refresh:" + job.candidate) is not None
    assert service.commit_activation("anna", ANNA, job.id, job.version).status == "active"


def test_migration_does_not_activate_old_jobs(service):
    job = ready(service, "legacy", protocol=1)
    raw = service.state.read().model_dump(mode="json")
    raw.pop("activations", None)
    raw["schema_version"] = 2
    migrated = AuthState.model_validate(raw)
    assert migrated.schema_version == 3 and migrated.activations == {}
    assert migrated.jobs[job.id].state == "awaiting_local_confirmation"
    with pytest.raises(Refused, match="job_changed"):
        service.prepare_activation("anna", ANNA, job.id, job.version, "")


def test_abort_releases_only_an_uncommitted_candidate_and_is_repeatable(service):
    job = ready(service, "cancel")
    service.prepare_activation("anna", ANNA, job.id, job.version, "")
    service.abort_activation("anna", ANNA, job.id, job.version)
    service.abort_activation("anna", ANNA, job.id, job.version)
    assert service.store.get("refresh:" + job.candidate) is None
    with pytest.raises(Refused, match="activation_aborted"):
        service.commit_activation("anna", ANNA, job.id, job.version)
    with pytest.raises(Refused, match="runtime_not_active"):
        service.finalize_activation("anna", ANNA, job.id, job.version, 1)
    next_job = ready(service, "next")
    service.prepare_activation("anna", ANNA, next_job.id, next_job.version, "")
    service.commit_activation("anna", ANNA, next_job.id, next_job.version)
    with pytest.raises(Refused, match="already_committed"):
        service.abort_activation("anna", ANNA, next_job.id, next_job.version)
    service.sweep()


def test_cleanup_after_acknowledgement_resumes_after_a_disk_error(service, monkeypatch):
    first = ready(service, "old", protocol=1)
    old = service.activate("anna", ANNA, first.id, first.version)
    job = ready(service, "new")
    service.prepare_activation("anna", ANNA, job.id, job.version, old.id)
    connection = service.commit_activation("anna", ANNA, job.id, job.version)
    original = service.store.delete

    def fail(name):
        raise OSError("synthetic disk failure")

    monkeypatch.setattr(service.store, "delete", fail)
    with pytest.raises(OSError):
        service.finalize_activation("anna", ANNA, job.id, job.version, connection.generation)
    assert service.store.get(old.secret) is not None
    monkeypatch.setattr(service.store, "delete", original)
    service.finalize_activation("anna", ANNA, job.id, job.version, connection.generation)
    assert service.store.get(old.secret) is None


def test_disconnection_during_preparation_cannot_be_undone_by_commit(service):
    first = ready(service, "old", protocol=1)
    old = service.activate("anna", ANNA, first.id, first.version)
    job = ready(service, "new")
    service.prepare_activation("anna", ANNA, job.id, job.version, old.id)
    service.disconnect("anna", old.id)
    with pytest.raises(Refused, match="connection_changed"):
        service.commit_activation("anna", ANNA, job.id, job.version)
    service.abort_activation("anna", ANNA, job.id, job.version)


def test_a_disconnected_candidate_never_counts_as_an_active_runtime(service):
    job = ready(service, "first")
    service.prepare_activation("anna", ANNA, job.id, job.version, "")
    connection = service.commit_activation("anna", ANNA, job.id, job.version)
    service.disconnect("anna", connection.id)
    with pytest.raises(Refused, match="connection_changed"):
        service.commit_activation("anna", ANNA, job.id, job.version)
    with pytest.raises(Refused, match="runtime_not_active"):
        service.finalize_activation("anna", ANNA, job.id, job.version, connection.generation)


def test_protocol_two_cannot_fall_back_to_legacy_activation(service):
    job = ready(service, "first")
    with pytest.raises(Refused, match="staged_activation_required"):
        service.activate("anna", ANNA, job.id, job.version)
    with pytest.raises(Refused, match="staged_activation_required"):
        service.resume(job.id)


def test_an_expired_unprepared_job_is_not_promoted_to_a_durable_operation(service):
    job = ready(service, "first")
    service.clock_.now += timedelta(minutes=11)
    with pytest.raises(Refused, match="job_changed"):
        service.prepare_activation("anna", ANNA, job.id, job.version, "")
    assert service.sweep() == 1


def test_state_validation_rejects_unknown_activation_references(service):
    from pydantic import ValidationError

    job = ready(service, "first")
    service.prepare_activation("anna", ANNA, job.id, job.version, "")
    raw = service.state.read().model_dump(mode="json")
    for field, value in (("job", "f" * 32), ("candidate", "f" * 32), ("previous", "f" * 32)):
        changed = {**raw, "activations": {job.id: {**raw["activations"][job.id], field: value}}}
        with pytest.raises(ValidationError, match="Aktivierungsbezug"):
            AuthState.model_validate(changed)


def test_internal_api_exposes_versioned_stages_without_secrets(service):
    import json

    from inboxstride_auth.http_api import internal

    events = []

    def call(route, data, peer="1" * 64):
        return internal(service, "POST", "/intern/" + route, json.dumps(data).encode(), peer,
                        lambda event, context: events.append((event, context)))

    assert json.loads(call("providers", {}).body)["activation_protocols"] == [1, 2]
    job = ready(service, "first")
    data = {"session": ANNA, "job": job.id, "version": job.version, "previous": ""}
    for route in ("prepare", "status", "commit", "finalize", "status"):
        result = call("activation/" + route, {**data, "generation": 1})
        assert result.status == 200
        assert json.loads(result.body)["connection"] == job.candidate
        assert json.loads(result.body)["protocol"] == 2
    assert json.loads(result.body)["status"] == "active"
    assert call("activation/status", data, peer="2" * 64).status == 409
    assert call("activation/status", data, peer=None).status == 403
    assert call("activation/prepare", {}).status == 400
    assert call("activation/status", {**data, "version": "bad"}).status == 400
    job = ready(service, "abort")
    data = {"session": ANNA, "job": job.id, "version": job.version, "previous": data.get("connection", "")}
    # The new prepare must name the actual previous connection, not an empty reference.
    data["previous"] = service.state.read().activations[next(iter(service.state.read().activations))].candidate
    assert call("activation/prepare", data).status == 200
    assert json.loads(call("activation/abort", data).body)["status"] == "aborted"
    assert all(word not in json.dumps(events) for word in ("refresh-for", "access-", "synthetic-client-secret"))


@pytest.mark.parametrize("protocol", [0, 3, "2", True, None])
def test_unknown_protocols_are_rejected_before_creating_a_job_or_secret(service, protocol):
    before, secrets = service.state.read(), service.store.names()
    with pytest.raises(Refused, match="unsupported_activation_protocol"):
        service.start("anna", ANNA, "profile:1", "connect", "unsupported", activation_protocol=protocol)
    assert service.state.read() == before and service.store.names() == secrets


def test_an_expiry_result_observed_before_prepare_cannot_destroy_a_prepared_candidate(service):
    job = ready(service, "first")
    service.prepare_activation("anna", ANNA, job.id, job.version, "")
    with pytest.raises(Refused, match="activation_in_progress"):
        service._end(job, "expired", service.clock())
    assert service.state.read().jobs[job.id].state == "awaiting_local_confirmation"


def test_prepare_between_the_start_preflight_and_commit_refuses_the_competitor(service, monkeypatch):
    job = ready(service, "first")
    update = service.state.update
    interposed = []

    def race(change):
        if not interposed:
            interposed.append(True)
            service.prepare_activation("anna", ANNA, job.id, job.version, "")
        return update(change)

    monkeypatch.setattr(service.state, "update", race)
    with pytest.raises(Refused, match="activation_in_progress"):
        service.start("anna", ANNA, "profile:1", "connect", "competitor")
    assert len(service.state.read().jobs) == 1


def test_a_journal_with_a_foreign_binding_or_candidate_is_damaged_not_adopted(service):
    from pydantic import ValidationError

    job = ready(service, "first")
    service.prepare_activation("anna", ANNA, job.id, job.version, "")
    raw = service.state.read().model_dump(mode="json")
    changes = [
        ("connections", job.candidate, "instance", "bert"),
        ("connections", job.candidate, "target", "profile:2"),
        ("jobs", job.id, "activation_protocol", 1),
        ("jobs", job.id, "candidate", "f" * 32),
        ("activations", job.id, "previous", job.candidate),
    ]
    for area, key, field, value in changes:
        changed = {**raw, area: {**raw[area], key: {**raw[area][key], field: value}}}
        with pytest.raises(ValidationError, match="Aktivierungsbindung"):
            AuthState.model_validate(changed)


def test_a_changed_generation_cannot_be_acknowledged(service):
    job = ready(service, "first")
    service.prepare_activation("anna", ANNA, job.id, job.version, "")
    connection = service.commit_activation("anna", ANNA, job.id, job.version)

    def change(state):
        return state.model_copy(update={"connections": {**state.connections, connection.id: connection.model_copy(
            update={"generation": connection.generation + 1})}})

    service.state.update(change)
    with pytest.raises(Refused, match="runtime_not_active"):
        service.finalize_activation("anna", ANNA, job.id, job.version, connection.generation)


def test_split_brain_secret_delete_failure_on_finalize_recovers_idempotently(service, monkeypatch):
    first_job = ready(service, "first")
    service.prepare_activation("anna", ANNA, first_job.id, first_job.version, "")
    old = service.commit_activation("anna", ANNA, first_job.id, first_job.version)
    service.finalize_activation("anna", ANNA, first_job.id, first_job.version, old.generation)

    second_job = ready(service, "second")
    service.prepare_activation("anna", ANNA, second_job.id, second_job.version, old.id)
    new = service.commit_activation("anna", ANNA, second_job.id, second_job.version)

    real_delete = service.store.delete
    fail_once = [True]

    def flaky_delete(name):
        if fail_once[0]:
            fail_once[0] = False
            raise OSError("disk full")
        return real_delete(name)

    monkeypatch.setattr(service.store, "delete", flaky_delete)
    with pytest.raises(OSError, match="disk full"):
        service.finalize_activation("anna", ANNA, second_job.id, second_job.version, new.generation)
    assert service.state.read().connections[old.id].status == "disconnected"
    assert service.store.get(old.secret) is not None

    # Repeating finalize completes cleanup idempotently without losing the active new connection.
    service.finalize_activation("anna", ANNA, second_job.id, second_job.version, new.generation)
    assert service.store.get(old.secret) is None
    assert service.state.read().connections[new.id].status == "active"
