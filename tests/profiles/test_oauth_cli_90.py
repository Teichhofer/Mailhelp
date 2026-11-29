"""Signed local requests reach the same activation journal in running and stopped instances."""
import json
import time

import pytest

from mailhelp.app.oauth_local_runtime import LocalAdminAuth, local_runtime
from mailhelp.config import Settings
from mailhelp.external.oauth_grants import save_grant
from mailhelp.runtime import oauth_cli as module
from mailhelp.runtime.oauth_activation import ActivationOperation
from tests.fakes.initial_harness import initial
from tests.fakes.oauth_providers_90 import ProviderApi


def ready(h):
    h.advance()
    h.setup.finish(h.actor, h.setup.state().version, "f" * 32)
    return Settings.model_validate(h.setup.state().config)


def test_cli_order_activates_offline_persistently_and_replays_without_provider_calls(initial):
    h = initial
    cfg = ready(h)
    signed = module.order(h.directory, cfg, "google", 1, "a" * 32)
    save_grant(h.directory, signed.id, {"refresh_token": "private-cli"})
    api = ProviderApi()
    h.close()
    def factory(directory, store):
        runtime = local_runtime(directory, store)
        runtime.transport = api.transport
        return runtime
    result = module.submit(h.directory, cfg, signed, runtime_factory=factory)
    assert (result.status, result.running) == ("active", False)
    count = len(api.requests)
    assert module.submit(h.directory, cfg, signed, runtime_factory=factory) == result
    assert len(api.requests) == count
    raw = json.loads((h.store.directory / "oauth-activations.json").read_text())
    assert raw["operations"][signed.id]["actor"] == "cli:" + signed.id
    assert "private-cli" not in str(raw)
    assert not LocalAdminAuth().active("web:any") and not LocalAdminAuth().is_operator("any")


def test_running_instance_imports_the_order_and_cli_reports_actual_runtime_ack(initial):
    h = initial
    cfg = ready(h)
    signed = module.order(h.directory, cfg, "google", 1, "b" * 32)
    save_grant(h.directory, signed.id, {"refresh_token": "private-cli"})
    result = module.submit(h.directory, cfg, signed, runtime_factory=lambda *args: pytest.fail("second process"),
                           wait_seconds=0)
    assert (result.status, result.running) == ("installing", True)
    runtime = local_runtime(h.directory, h.store)
    runtime.transport = ProviderApi().transport
    assert module.has_requests(runtime)
    runtime.advance()
    assert not module.has_requests(runtime)
    runtime.advance()
    result = module.submit(h.directory, cfg, signed, runtime_factory=lambda *args: pytest.fail("second process"))
    assert (result.status, result.running) == ("active", True)
    operation = runtime.engine.operation(signed.id)
    runtime.engine._save(operation, error="activation_failed")
    result = module.submit(h.directory, cfg, signed, runtime_factory=lambda *args: pytest.fail("second process"))
    assert result.status == "failed"
    runtime.close()


def test_untrusted_expired_or_mismatched_requests_never_authorize_access(initial):
    h = initial
    cfg = ready(h)
    signed = module.order(h.directory, cfg, "google", 1, "c" * 32)
    path = module.request_path(h.store.directory, signed.id)
    path.parent.mkdir(exist_ok=True)
    path.write_text(signed.model_dump_json())
    operation = ActivationOperation(id=signed.id, provider="google", actor="cli:" + signed.id, target="profile:1",
        key=signed.id, revision=signed.revision, version=signed.version)
    assert module.authorized_request(h.directory, h.store.directory, operation)
    assert not module.authorized_request(h.directory, h.store.directory,
        operation.model_copy(update={"provider": "notion"}))
    signed = signed.model_copy(update={"expires": time.time() - 1})
    signed = signed.model_copy(update={"signature": module._signature(h.directory, signed)})
    path.write_text(signed.model_dump_json())
    assert not module.authorized_request(h.directory, h.store.directory, operation)
    assert module.authorized_request(h.directory, h.store.directory, operation.model_copy(update={"status": "prepared"}))
    path.write_text(signed.model_copy(update={"signature": "tampered"}).model_dump_json())
    assert not module.authorized_request(h.directory, h.store.directory, operation)
    runtime = local_runtime(h.directory, h.store)
    module.import_requests(runtime)
    assert runtime.engine.journal().operations == {}
    module.import_requests(runtime)  # refused requests are not retried in a busy loop
    path.write_text("x" * 16385)
    with pytest.raises(ValueError):
        module.read_order(h.directory, h.store.directory, signed.id)
    with pytest.raises(ValueError):
        module.request_path(h.store.directory, "../escape")
    path.unlink()
    assert not module.authorized_request(h.directory, h.store.directory, operation)
    runtime.close()


def test_corrupt_administration_key_is_not_silently_replaced(tmp_path, monkeypatch):
    (tmp_path / ".oauth-admin-key").write_bytes(b"truncated")
    monkeypatch.setattr(module.time, "sleep", lambda seconds: None)
    with pytest.raises(ValueError, match="beschädigt"):
        module.admin_key(tmp_path)
    assert (tmp_path / ".oauth-admin-key").read_bytes() == b"truncated"
