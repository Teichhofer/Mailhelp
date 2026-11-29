"""Explicit local administration orders, authenticated with a private key, never a fabricated web session."""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import secrets
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from ..config import Settings
from ..config.configuration import file_hash
from ..mailbox.mailbox_settings import target_profiles
from ..persistence.storage import AlreadyRunning, JsonStore, atomic_replace
from .oauth_activation import ActivationJournal, ActivationOperation
from .setup import SetupState


class LocalOAuthOrder(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: Literal[1] = 1
    id: str = Field(pattern=r"^[a-f0-9]{32}$")
    provider: Literal["google", "microsoft", "notion"]
    profile: int = Field(ge=1, le=99)
    revision: str = Field(pattern=r"^[a-f0-9]{64}$")
    version: int = Field(ge=0)
    expires: float
    signature: str = ""


def admin_key(directory: Path) -> bytes:
    path = directory / ".oauth-admin-key"
    try:
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        for _ in range(20):
            value = path.read_bytes()
            if len(value) == 64:
                return value
            time.sleep(0.01)
        raise ValueError("Lokaler Administrationsschlüssel beschädigt") from None
    with os.fdopen(descriptor, "wb") as stream:
        value = secrets.token_bytes(64)
        stream.write(value)
        stream.flush()
        os.fsync(stream.fileno())
    return value


def _signature(directory: Path, order: LocalOAuthOrder) -> str:
    payload = order.model_dump(exclude={"signature"})
    return hmac.new(admin_key(directory), json.dumps(payload, sort_keys=True).encode(), hashlib.sha256).hexdigest()


def state_directory(directory: Path, cfg: Settings) -> Path:
    return (directory / cfg.data_directory).resolve() / ("test" if cfg.test_mode else "production")


def order(directory: Path, cfg: Settings, provider: str, profile: int, identity: str) -> LocalOAuthOrder:
    target_profiles(cfg)[profile]
    state = state_directory(directory, cfg) / "setup-state.json"
    version = SetupState.model_validate_json(state.read_text(encoding="utf-8")).version if state.exists() else 0
    result = LocalOAuthOrder(id=identity, provider=provider, profile=profile,
                            revision=file_hash(directory / "config.yaml"), version=version, expires=time.time() + 600)
    return result.model_copy(update={"signature": _signature(directory, result)})


def request_path(state: Path, identity: str) -> Path:
    # Validate before using an external identifier as a filename.
    if len(identity) != 32 or any(char not in "0123456789abcdef" for char in identity):
        raise ValueError("Ungültiger lokaler Anmeldeauftrag")
    return state / "oauth-cli" / (identity + ".json")


def read_order(directory: Path, state: Path, identity: str) -> LocalOAuthOrder:
    path = request_path(state, identity)
    if path.stat().st_size > 16384:
        raise ValueError("Ungültiger lokaler Anmeldeauftrag")
    result = LocalOAuthOrder.model_validate_json(path.read_text(encoding="utf-8"))
    if result.id != identity or not hmac.compare_digest(result.signature, _signature(directory, result)):
        raise ValueError("Lokaler Anmeldeauftrag nicht autorisiert")
    return result


def authorized_request(directory: Path, state: Path, operation: ActivationOperation) -> bool:
    try:
        result = read_order(directory, state, operation.id)
        return ((result.provider, f"profile:{result.profile}", result.revision, result.version, "cli:" + result.id)
                == (operation.provider, operation.target, operation.revision, operation.version, operation.actor)
                and (time.time() < result.expires or operation.status in {"prepared", "committing", "installing"}))
    except (ValueError, OSError):
        return False


def has_requests(runtime: Any) -> bool:
    return any(path.stem not in runtime.cli_seen for path in (runtime.store.directory / "oauth-cli").glob("*.json"))


def import_requests(runtime: Any) -> None:
    for path in (runtime.store.directory / "oauth-cli").glob("*.json"):
        if path.stem in runtime.cli_seen:
            continue
        runtime.cli_seen.add(path.stem)
        try:
            result = read_order(runtime.directory, runtime.store.directory, path.stem)
            operation = ActivationOperation(id=result.id, actor="cli:" + result.id, provider=result.provider,
                owner="local-admin", target=f"profile:{result.profile}", key=result.id, revision=result.revision,
                version=result.version, candidate=result.id, status="validated", mode="direct")
            runtime.engine.begin(operation)
        except (ValueError, OSError, PermissionError):
            runtime.site.logger.event("WARNING", "oauth", "cli_activation_refused")


@dataclass(frozen=True)
class CliActivationResult:
    status: str
    running: bool


def submit(directory: Path, cfg: Settings, signed: LocalOAuthOrder, *, runtime_factory: Callable[..., Any],
           wait_seconds: float = 30) -> CliActivationResult:
    state = state_directory(directory, cfg)
    atomic_replace(request_path(state, signed.id), signed.model_dump_json(indent=2) + "\n")
    try:
        with JsonStore(state) as store:
            runtime = runtime_factory(directory, store)
            runtime.advance()
            operation = runtime.engine.journal().operations.get(signed.id)
            runtime.close()
            return CliActivationResult(operation.status if operation is not None and not operation.error else "failed",
                                       False)
    except AlreadyRunning:
        deadline = time.monotonic() + wait_seconds
        while time.monotonic() < deadline:
            path = state / "oauth-activations.json"
            if path.exists():
                journal = ActivationJournal.model_validate_json(path.read_text(encoding="utf-8"))
                operation = journal.operations.get(signed.id)
                if operation is not None and (operation.error or operation.status in {"active", "needs_target"}):
                    return CliActivationResult(operation.status if not operation.error else "failed", True)
            time.sleep(0.1)
        return CliActivationResult("installing", True)
