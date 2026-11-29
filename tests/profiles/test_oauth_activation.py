"""Activation replay at every durable boundary, with synthetic providers and no external writes."""
from types import SimpleNamespace

import pytest

from mailhelp.persistence.storage import JsonStore
from mailhelp.runtime.oauth_activation import ActivationOperation, OAuthActivations


@pytest.fixture
def activation(tmp_path):
    with JsonStore(tmp_path / "state") as store:
        calls, events = [], []
        state = SimpleNamespace(authorized=True, runtime_ready=True, needs_target=False, failure="")

        def step(name, result):
            def invoke(operation):
                calls.append((name, operation.id))
                if state.failure == name:
                    raise OSError("private-provider-response-never-log-this")
                return result() if callable(result) else result
            return invoke

        ports = SimpleNamespace(authorize=lambda op: state.authorized,
            prepare=step("prepare", lambda: {"needs_target": state.needs_target, "generation": 2}),
            persist=step("persist", None), install=step("install", lambda: state.runtime_ready),
            finalize=step("finalize", None))
        engine = OAuthActivations(store, ports, lambda event, context: events.append((event, context)))
        operation = ActivationOperation(id="a" * 32, actor="web:session", provider="google", target="profile:1",
                                        key="sign-in-1", revision="revision", version=1)
        yield SimpleNamespace(engine=engine, operation=operation, state=state, calls=calls, events=events, ports=ports,
                              store=store)


def ready(ctx):
    ctx.engine.begin(ctx.operation)
    return ctx.engine.validated(ctx.operation.id, ctx.operation.actor, "candidate", 5)


@pytest.mark.parametrize("needs_target", [False, True])
def test_activation_waits_for_the_exact_runtime_and_never_repeats_completed_work(activation, needs_target):
    c = activation
    c.state.needs_target, c.state.runtime_ready = needs_target, False
    ready(c)
    result = c.engine.advance(c.operation.id)
    assert result.status == "installing" and [name for name, _ in c.calls] == ["prepare", "persist", "install"]
    c.state.runtime_ready = True
    restarted = OAuthActivations(c.store, c.ports, lambda *args: None)
    restarted.resume()
    assert restarted.operation(result.id).status == ("needs_target" if needs_target else "active")
    assert [name for name, _ in c.calls] == ["prepare", "persist", "install", "install", "finalize"]
    restarted.resume()
    assert restarted.advance(result.id).status in {"active", "needs_target"}
    assert c.engine.journal().schema_version == 1


@pytest.mark.parametrize("failure", ["prepare", "persist", "install", "finalize"])
def test_regression_an_unclear_phase_is_reconciled_after_restart_not_reported_as_failed(activation, failure):
    c = activation
    ready(c)
    c.state.failure = failure
    result = c.engine.advance(c.operation.id)
    assert result.status not in {"active", "failed"}
    assert result.error == "activation_failed"
    content = (c.store.directory / "oauth-activations.json").read_text()
    assert "private-provider-response" not in content and "private-provider-response" not in str(c.events)
    c.state.failure = ""
    OAuthActivations(c.store, c.ports, lambda *args: None).resume()
    assert c.engine.operation(result.id).status == "active"


def test_session_is_rechecked_before_every_phase_and_before_receipt_adoption(activation):
    c = activation
    c.state.authorized = False
    with pytest.raises(PermissionError):
        c.engine.begin(c.operation)
    c.state.authorized = True
    c.engine.begin(c.operation)
    with pytest.raises(PermissionError):
        c.engine.validated(c.operation.id, "web:other", "candidate", 5)
    assert c.engine.advance(c.operation.id).status == "pending"
    c.engine.validated(c.operation.id, c.operation.actor, "candidate", 5)
    c.state.authorized = False
    assert c.engine.advance(c.operation.id).error == "authorization_required"
    assert c.calls == []


def test_replays_require_the_same_identity_binding_and_receipt(activation):
    c = activation
    ready(c)
    assert c.engine.begin(c.operation).status == "validated"
    assert c.engine.validated(c.operation.id, c.operation.actor, "candidate", 5).status == "validated"
    for changes in ({"revision": "stale"}, {"target": "profile:2"}, {"provider": "microsoft"}):
        with pytest.raises(ValueError, match="Idempotenzkonflikt"):
            c.engine.begin(c.operation.model_copy(update=changes))
    with pytest.raises(ValueError, match="kennung"):
        c.engine.begin(c.operation.model_copy(update={"key": "different-key"}))
    with pytest.raises(ValueError, match="beleg"):
        c.engine.validated(c.operation.id, c.operation.actor, "other", 5)


def test_concurrent_starts_supersede_only_an_uncommitted_matching_purpose(activation):
    c = activation
    c.engine.begin(c.operation)
    other = c.operation.model_copy(update={"id": "b" * 32, "key": "sign-in-2"})
    c.engine.begin(other)
    assert c.engine.operation(c.operation.id).status == "superseded"
    c.engine.validated(other.id, other.actor, "candidate", 5)
    c.state.runtime_ready = False
    c.engine.advance(other.id)
    with pytest.raises(ValueError, match="abgeglichen"):
        c.engine.begin(c.operation.model_copy(update={"id": "c" * 32, "key": "sign-in-3"}))
    independent = c.operation.model_copy(update={"id": "d" * 32, "key": "sign-in-4", "target": "profile:2"})
    assert c.engine.begin(independent).status == "pending"


def test_a_stale_journal_write_never_overwrites_a_newer_transition(activation):
    c = activation
    original = ready(c)
    c.engine.advance(original.id)
    with pytest.raises(ValueError, match="inzwischen"):
        c.engine._save(original, status="prepared")


def test_a_permanently_failing_phase_stops_after_five_attempts_until_resumed_deliberately(activation):
    c = activation
    ready(c)
    c.state.failure = "prepare"
    for _ in range(7):
        result = c.engine.advance(c.operation.id)
    assert result.attempts == 5 and result.status == "validated"
    assert [name for name, _ in c.calls].count("prepare") == 5
