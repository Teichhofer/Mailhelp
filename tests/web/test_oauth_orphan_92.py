"""9.2.3: a central access the instance lost track of no longer blocks every new sign-in.

On the VPS (30.11.2026) the sign-in service still held an active Google calendar access for profile 1 from the
pilot, while the production configuration referenced none. Every new activation then failed at
``/intern/activation/prepare`` with ``connection_changed`` and the page asked to "start again", forever.
"""
import pytest
import yaml

from tests.fakes.hosted_web import central, fields  # noqa: F401
from tests.fakes.oauth_paths import activated, forget, tamper, validated  # noqa: F401


def connections(c, profile=1):
    state = c.central.service.state.read()
    return {item.id: item.status for item in state.connections.values() if item.target == f"profile:{profile}"}


def test_an_orphaned_central_access_is_replaced_instead_of_blocking_every_sign_in(activated):
    c = activated
    _form, first = validated(c)
    c.runtime.advance()
    assert c.runtime.engine.operation(first.id).status == "active"
    forget(c)  # the drift found on the VPS: the configuration no longer references the active access
    _form, second = validated(c)
    assert second.previous == first.candidate
    c.runtime.advance()
    assert c.runtime.engine.operation(second.id).status == "active", c.runtime.engine.operation(second.id)
    assert connections(c) == {first.candidate: "disconnected", second.candidate: "active"}
    assert c.runtime.settings().targets.google_connection == second.candidate
    events = [entry for entry in c.context.web.site.logger.events if "orphaned_connection_replaced" in repr(entry)]
    assert len(events) == 1 and first.candidate not in repr(events)


def test_a_known_active_access_keeps_the_normal_reauthorisation(activated):
    """9.3.5: the slot is asked also for a known access, to tell an active from a disconnected one."""
    c = activated
    _form, first = validated(c)
    c.runtime.advance()
    asked = []
    hub = tamper(c, "", None)
    original = hub.post
    hub.post = lambda path, data: (asked.append(path), original(path, data))[1]
    _form, second = validated(c)
    assert second.previous == first.candidate and "/intern/slot" in asked
    c.runtime.advance()
    assert c.runtime.engine.operation(second.id).status == "active"
    assert connections(c) == {first.candidate: "disconnected", second.candidate: "active"}


@pytest.mark.parametrize("case", ["old_service", "two_accesses", "referenced"])
def test_an_access_that_may_still_be_in_use_is_never_taken_over(activated, case):
    c = activated
    _form, first = validated(c)
    c.runtime.advance()
    forget(c)
    if case == "old_service":
        tamper(c, "/intern/providers", lambda answer: {key: value for key, value in answer.items() if key != "features"})
    elif case == "two_accesses":
        tamper(c, "/intern/slot", lambda answer: {"connections": [*answer["connections"], "f" * 32]})
    else:
        cfg = yaml.safe_load((c.context.tmp_path / "config.yaml").read_text(encoding="utf-8"))
        cfg["personal_info"] = "Notiz " + first.candidate
        (c.context.tmp_path / "config.yaml").write_text(yaml.safe_dump(cfg), encoding="utf-8")
    _form, second = validated(c)
    assert second.previous == ""
    c.runtime.advance()
    operation = c.runtime.engine.operation(second.id)
    assert operation.status != "active" and operation.error == "activation_failed"
    assert connections(c)[first.candidate] == "active"


def test_regression_reconnecting_after_a_disconnect_replaces_the_disconnected_access(activated):
    """9.3.5 – 01.12.2026 on kunde: after "Verbindung trennen" the profile keeps its reference by design, the
    instance named that disconnected access as previous, and the service refused every new sign-in with
    ``connection_changed`` ("Aktivierung fehlgeschlagen")."""
    c = activated
    _form, first = validated(c)
    c.runtime.advance()
    c.central.service.disconnect(c.runtime.settings().hosted_auth.instance_id, first.candidate)
    assert c.runtime.settings().targets.google_connection == first.candidate
    _form, second = validated(c)
    assert second.previous == ""
    c.runtime.advance()
    assert c.runtime.engine.operation(second.id).status == "active", c.runtime.engine.operation(second.id)
    assert connections(c) == {first.candidate: "disconnected", second.candidate: "active"}
    assert c.runtime.settings().targets.google_connection == second.candidate
