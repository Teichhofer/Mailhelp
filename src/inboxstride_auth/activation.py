"""Protocol-2 staged activation transitions for the central OAuth service (Planung 9.1)."""
from __future__ import annotations

from collections.abc import Callable
from datetime import datetime

from .models import Activation, AuthJob, AuthState, Connection
from .secret_store import SecretStore
from .state_file import StateFile


def same_slot(target: str, purpose: str, other_target: str, other_purpose: str) -> bool:
    return target == other_target and (target.startswith("mailbox:") or purpose == other_purpose)


def slot_available(state: AuthState, instance: str, target: str, purpose: str,
                   refused: type[Exception]) -> None:
    for activation in state.activations.values():
        job = state.jobs[activation.job]
        if (activation.status in {"prepared", "committed"} and job.instance == instance
                and same_slot(target, purpose, job.target, job.purpose)):
            raise refused("activation_in_progress")


class ActivationCoordinator:
    """Prepare, commit, finalize and abort protocol-2 activations on ``StateFile`` + ``SecretStore``."""

    def __init__(self, state: StateFile, store: SecretStore, clock: Callable[[], datetime],
                 digest_fn: Callable[[str], str], drop_token: Callable[[str], None],
                 refused: type[Exception]) -> None:
        self.state, self.store, self.clock = state, store, clock
        self._digest, self._drop_token, self._refused = digest_fn, drop_token, refused

    def job(self, state: AuthState, instance: str, session: str, job_id: str) -> AuthJob:
        item = state.jobs.get(job_id)
        if item is None or item.instance != instance or item.session != self._digest(session):
            raise self._refused("unknown_job")
        return item

    def get(self, state: AuthState, instance: str, session: str, job_id: str, version: int) -> Activation:
        self.job(state, instance, session, job_id)
        activation = state.activations.get(job_id)
        if activation is None:
            raise self._refused("not_prepared")
        if activation.request_version != version:
            raise self._refused("activation_changed")
        return activation

    def status(self, instance: str, session: str, job_id: str, version: int) -> Activation:
        return self.get(self.state.read(), instance, session, job_id, version)

    def prepare(self, instance: str, session: str, job_id: str, version: int, previous: str) -> Activation:
        def change(state: AuthState) -> AuthState:
            job = self.job(state, instance, session, job_id)
            if job_id in state.activations:
                existing = self.get(state, instance, session, job_id, version)
                if existing.previous != previous:
                    raise self._refused("activation_changed")
                return state
            slot_available(state, instance, job.target, job.purpose, self._refused)
            if (job.activation_protocol != 2 or job.version != version or job.state != "awaiting_local_confirmation"
                    or self.clock() >= job.expires):
                raise self._refused("job_changed")
            old = [item for item in state.connections.values() if item.instance == instance
                   and same_slot(job.target, job.purpose, item.target, item.purpose)
                   and item.status in {"active", "reconnect_required"}]
            if [item.id for item in old] != ([previous] if previous else []):
                raise self._refused("connection_changed")
            assert job.candidate is not None  # awaiting_local_confirmation requires a candidate
            activation = Activation(job=job_id, request_version=version, candidate=job.candidate,
                                    previous=previous, generation=old[0].generation + 1 if old else 1)
            return state.model_copy(update={"activations": {**state.activations, job_id: activation}})
        return self.state.update(change).activations[job_id]

    def commit(self, instance: str, session: str, job_id: str, version: int) -> Connection:
        def change(state: AuthState) -> AuthState:
            activation = self.get(state, instance, session, job_id, version)
            candidate = state.connections[activation.candidate]
            if activation.status == "aborted":
                raise self._refused("activation_aborted")
            if activation.status != "prepared":
                if candidate.status != "active":
                    raise self._refused("connection_changed")
                return state
            job = state.jobs[job_id]
            old = state.connections.get(activation.previous)
            if (job.state != "awaiting_local_confirmation" or candidate.status != "candidate"
                    or old is not None and old.status not in {"active", "reconnect_required"}):
                raise self._refused("connection_changed")
            # Preparation is the durable authorization boundary. Expiry cannot erase a locally committed access.
            done = AuthJob.model_validate({**job.model_dump(), "state": "active", "version": job.version + 2})
            return state.model_copy(update={
                "connections": {**state.connections, candidate.id: candidate.model_copy(
                    update={"status": "active", "generation": activation.generation})},
                "jobs": {**state.jobs, job_id: done},
                "activations": {**state.activations, job_id: activation.model_copy(update={"status": "committed"})}})
        state = self.state.update(change)
        return state.connections[state.activations[job_id].candidate]

    def finalize(self, instance: str, session: str, job_id: str, version: int, generation: int) -> None:
        def change(state: AuthState) -> AuthState:
            activation = self.get(state, instance, session, job_id, version)
            candidate = state.connections[activation.candidate]
            if (activation.status not in {"committed", "active"} or generation != activation.generation
                    or candidate.status != "active" or candidate.generation != generation):
                raise self._refused("runtime_not_active")
            connections = dict(state.connections)
            if activation.previous:
                old = connections[activation.previous]
                connections[old.id] = old.model_copy(update={"status": "disconnected"})
            return state.model_copy(update={"connections": connections, "activations": {
                **state.activations, job_id: activation.model_copy(update={"status": "active"})}})
        state = self.state.update(change)
        previous = state.activations[job_id].previous
        if previous:
            # Repeating finalize also completes cleanup after a crash between the state write and deletion.
            self.store.delete(state.connections[previous].secret)
            self._drop_token(previous)

    def abort(self, instance: str, session: str, job_id: str, version: int) -> None:
        def change(state: AuthState) -> AuthState:
            activation = self.get(state, instance, session, job_id, version)
            if activation.status not in {"prepared", "aborted"}:
                raise self._refused("already_committed")
            job = state.jobs[job_id]
            candidate = state.connections[activation.candidate]
            return state.model_copy(update={
                "jobs": {**state.jobs, job_id: job.model_copy(update={"state": "cancelled"})},
                "connections": {**state.connections, candidate.id: candidate.model_copy(
                    update={"status": "disconnected"})},
                "activations": {**state.activations, job_id: activation.model_copy(update={"status": "aborted"})}})
        state = self.state.update(change)
        candidate = state.activations[job_id].candidate
        self.store.delete(state.connections[candidate].secret)
        self._drop_token(candidate)
