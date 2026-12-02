"""Durable OAuth activation; provider success alone never means that the runtime has switched."""
from __future__ import annotations

from collections.abc import Callable
from threading import RLock
from typing import Annotated, Any, Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from ..persistence.storage import JsonStore
from .failure_reasons import REASON_PATTERN, activation_reason

STATE = "oauth-activations"
# 9.4: causes live beside the journal, so that a rollback to 9.3 still reads the journal unchanged.
REASONS = "oauth-activation-reasons"
KEPT_REASONS = 200
Status = Literal["pending", "validated", "prepared", "committing", "installing", "active", "needs_target",
                 "failed", "superseded"]
TERMINAL = {"active", "needs_target", "failed", "superseded"}


class ActivationOperation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=r"^[a-f0-9]{32,64}$")
    actor: str = Field(min_length=1, max_length=100)
    provider: Literal["google", "microsoft", "notion", "gmail", "microsoft_mail"]
    target: str = Field(pattern=r"^(profile|mailbox):[1-9][0-9]?$")
    key: str = Field(pattern=r"^[A-Za-z0-9_-]{8,80}$")
    revision: str = Field(min_length=1, max_length=200)
    version: int = Field(ge=0)
    previous: str = ""
    kind: Literal["sign_in", "selection"] = "sign_in"
    mode: Literal["hosted", "direct"] = "hosted"
    session: str = ""
    owner: str = ""
    candidate: str = ""
    job_version: int = 0
    status: Status = "pending"
    # Only checked public configuration and opaque references belong here, never OAuth grants.
    prepared: dict[str, Any] = Field(default_factory=dict)
    error: Literal["", "authorization_required", "activation_failed"] = ""
    sequence: int = 0
    attempts: int = Field(default=0, ge=0)
    order: int = Field(default=0, ge=0)


class ActivationJournal(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: Literal[1] = 1
    operations: dict[str, ActivationOperation] = Field(default_factory=dict)


class ActivationReasons(BaseModel):
    """9.4: operation id -> typed, content-free cause of its last failure (failure_reasons.REASONS)."""

    model_config = ConfigDict(extra="forbid")
    schema_version: Literal[1] = 1
    reasons: dict[str, Annotated[str, StringConstraints(pattern=REASON_PATTERN)]] = Field(default_factory=dict)


class ActivationPorts(Protocol):
    def authorize(self, operation: ActivationOperation) -> bool: ...
    def prepare(self, operation: ActivationOperation) -> dict[str, Any]: ...
    def persist(self, operation: ActivationOperation) -> None: ...
    def install(self, operation: ActivationOperation) -> bool: ...
    def finalize(self, operation: ActivationOperation) -> None: ...


class OAuthActivations:
    """The same replay contract for hosted, direct, web and local-administration sign-ins."""

    def __init__(self, store: JsonStore, ports: ActivationPorts,
                 event: Callable[[str, dict[str, Any]], None]) -> None:
        self.store, self.ports, self.event = store, ports, event
        self.lock = RLock()

    def journal(self) -> ActivationJournal:
        return self.store.load_model(STATE, ActivationJournal, ActivationJournal())

    def operation(self, identity: str) -> ActivationOperation:
        return self.journal().operations[identity]

    def reason(self, identity: str) -> str:
        """The cause of the operation's failure; empty when unknown (older versions, no failure)."""
        return self.store.load_model(REASONS, ActivationReasons, ActivationReasons()).reasons.get(identity, "")

    def _save(self, operation: ActivationOperation, reason: str | None = None,
              **changes: Any) -> ActivationOperation:
        with self.store.locked():
            state = self.journal()
            current = state.operations[operation.id]
            if current.sequence != operation.sequence:
                raise ValueError("Aktivierung inzwischen geändert")
            updated = ActivationOperation.model_validate({**operation.model_dump(), **changes,
                                                          "sequence": operation.sequence + 1})
            state.operations[operation.id] = updated
            self.store.save(STATE, state.model_dump(mode="json"))
            if reason is not None:
                self._note(updated.id, reason)
        self.event("activation_transition", {"operation": updated.id, "status": updated.status,
                                              "sequence": updated.sequence, "error_code": updated.error,
                                              "reason": reason or ""})
        return updated

    def _note(self, identity: str, reason: str) -> None:
        notes = self.store.load_model(REASONS, ActivationReasons, ActivationReasons())
        if not reason and identity not in notes.reasons:
            return
        notes.reasons.pop(identity, None)
        if reason:
            notes.reasons[identity] = reason
        kept = dict(list(notes.reasons.items())[-KEPT_REASONS:])
        self.store.save(REASONS, ActivationReasons(reasons=kept).model_dump(mode="json"))

    def begin(self, operation: ActivationOperation) -> ActivationOperation:
        if not self.ports.authorize(operation):
            raise PermissionError("Anmeldung nicht autorisiert")
        with self.lock, self.store.locked():
            state = self.journal()
            previous = next((item for item in state.operations.values()
                             if (item.actor, item.key) == (operation.actor, operation.key)), None)
            if previous is not None:
                fields = ("id", "provider", "target", "revision", "version", "previous", "kind")
                if any(getattr(previous, field) != getattr(operation, field) for field in fields):
                    raise ValueError("Idempotenzkonflikt")
                return previous
            if operation.id in state.operations:
                raise ValueError("Aktivierungskennung bereits verwendet")
            for item in state.operations.values():
                if (item.target == operation.target and (item.provider == operation.provider
                        or item.target.startswith("mailbox:"))
                        and item.status in {"prepared", "committing", "installing"}):
                    raise ValueError("Aktivierung noch nicht abgeglichen")
                if ((item.target, item.provider) == (operation.target, operation.provider)
                        and item.status not in TERMINAL):
                    item.status = "superseded"
                    item.sequence += 1
            operation = operation.model_copy(update={"order": max((item.order for item in state.operations.values()),
                                                                 default=0) + 1})
            state.operations[operation.id] = operation
            self.store.save(STATE, state.model_dump(mode="json"))
            return operation

    def validated(self, identity: str, actor: str, candidate: str, job_version: int) -> ActivationOperation:
        with self.lock:
            operation = self.operation(identity)
            if actor != operation.actor or not self.ports.authorize(operation):
                raise PermissionError("Anmeldung gehört zu einer anderen Sitzung")
            if operation.status != "pending":
                if (candidate, job_version) != (operation.candidate, operation.job_version):
                    raise ValueError("Aktivierungsbeleg geändert")
                return operation
            return self._save(operation, candidate=candidate, job_version=job_version, status="validated")

    def advance(self, identity: str) -> ActivationOperation:
        with self.lock:
            operation = self.operation(identity)
            while operation.status not in TERMINAL | {"pending"}:
                if operation.attempts >= 5:
                    return operation
                if not self.ports.authorize(operation):
                    return self._save(operation, error="authorization_required", reason="session")
                try:
                    operation, waiting = self._step(operation)
                    if waiting:
                        return operation
                except Exception as failure:
                    # No provider text, exception text, credential or payload may enter the journal/log.
                    # Once committing was persisted, an error must not claim the old configuration is intact.
                    operation = self.operation(identity)
                    return self._save(operation, error="activation_failed", reason=activation_reason(failure),
                                      attempts=operation.attempts + 1)
            return operation

    def _step(self, operation: ActivationOperation) -> tuple[ActivationOperation, bool]:
        if operation.status == "validated":
            prepared = self.ports.prepare(operation)
            return self._save(operation, prepared=prepared, status="prepared", error="", reason="", attempts=0), False
        if operation.status == "prepared":
            return self._save(operation, status="committing", error="", reason="", attempts=0), False
        if operation.status == "committing":
            self.ports.persist(operation)
            return self._save(operation, status="installing", error="", reason="", attempts=0), False
        if not self.ports.install(operation):
            return operation, True
        self.ports.finalize(operation)
        status = "needs_target" if operation.prepared.get("needs_target") else "active"
        return self._save(operation, status=status, error="", reason="", attempts=0), False

    def resume(self) -> None:
        for operation in self.journal().operations.values():
            if operation.status not in TERMINAL | {"pending"}:
                self.advance(operation.id)
