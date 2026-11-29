"""Sign-in flow of the central OAuth service (Planung 8.0, sections 4 and 6).

Start, Google's return and the local completion are three separate steps. Google's code is
exchanged exactly once; the browser only ever carries a short one-time receipt back to the
instance that started the sign-in. A new access becomes active only after the instance confirmed
it with the original local session; until then the previous access stays untouched.
"""
from __future__ import annotations

import base64
import hashlib
import secrets
import threading
import time
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Literal
from urllib.parse import urlencode

from pydantic import ValidationError

from .google import ClientRefused, GoogleTokens, GrantRefused, TemporaryFailure, UnclearResult
from .models import (
    JOB_LIFETIME,
    MAIL_SCOPES,
    RECEIPT_LIFETIME,
    TERMINAL,
    TRANSITIONS,
    Activation,
    AuthJob,
    AuthState,
    Connection,
    Instance,
    Purpose,
)
from .secret_store import SecretStore
from .state_file import StateFile

REFRESH_MARGIN = 60


class Refused(RuntimeError):
    """A request that must not change anything; ``code`` is a safe, content-free reason."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def register_instance(states: StateFile, instance: Instance) -> None:
    """Only the operator registers an instance; its host is the only return address."""
    def change(state: AuthState) -> AuthState:
        if any(other.host == instance.host and other.id != instance.id for other in state.instances.values()):
            raise Refused("host_taken")
        return state.model_copy(update={"instances": {**state.instances, instance.id: instance}})
    states.update(change)


def digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _challenge(verifier: str) -> str:
    return base64.urlsafe_b64encode(hashlib.sha256(verifier.encode("ascii")).digest()).decode("ascii").rstrip("=")


class AuthService:
    def __init__(self, state: StateFile, store: SecretStore, google: GoogleTokens,
                 clock: Callable[[], datetime] = lambda: datetime.now(UTC),
                 token: Callable[[int], str] = secrets.token_urlsafe,
                 monotonic: Callable[[], float] = time.monotonic,
                 mail_providers: dict[str, GoogleTokens] | None = None) -> None:
        self.state, self.store, self.google = state, store, google
        self.clock, self.token, self.monotonic = clock, token, monotonic
        self.mail_providers = mail_providers or {}
        # Short-lived access tokens only in memory, per connection: (token, valid until monotonic).
        self._tokens: dict[str, tuple[str, float]] = {}
        # One renewal per connection at a time; parallel requests reuse its result (Planung 8.0, 6).
        self._renewals: dict[str, threading.Lock] = {}
        self._renewals_lock = threading.Lock()

    # Operator ------------------------------------------------------------------------------

    def register(self, instance: Instance) -> None:
        register_instance(self.state, instance)

    def _provider(self, purpose: str) -> GoogleTokens:
        if purpose == "calendar":
            if not self.google.client.client_id:
                raise Refused("provider_not_configured")
            return self.google
        if purpose not in self.mail_providers:
            raise Refused("provider_not_configured")
        return self.mail_providers[purpose]

    RETURN_PATHS = {
        "calendar": "/einrichtung/google/abschluss",
        "microsoft_targets": "/einrichtung/microsoft/abschluss",
        "notion": "/einrichtung/notion/abschluss",
    }
    PROVIDER_NAMES = {
        "calendar": "google", "gmail": "google",
        "microsoft": "microsoft", "microsoft_targets": "microsoft",
        "notion": "notion",
    }

    @staticmethod
    def _return_url(instance: Instance, job: AuthJob) -> str:
        path = AuthService.RETURN_PATHS.get(job.purpose, "/einrichtung/postfach/abschluss")
        return f"https://{instance.host}{path}"

    @staticmethod
    def _same_slot(target: str, purpose: str, other_target: str, other_purpose: str) -> bool:
        return target == other_target and (target.startswith("mailbox:") or purpose == other_purpose)

    @staticmethod
    def _scopes(purpose: str, protocol: int) -> tuple[str, ...]:
        extra = {"calendar": ("openid",), "microsoft_targets": ("https://graph.microsoft.com/User.Read",)}
        return (*MAIL_SCOPES[purpose], *(extra.get(purpose, ()) if protocol == 2 else ()))

    # Start ---------------------------------------------------------------------------------

    def start(self, instance_id: str, session: str, target: str,
              operation: Literal["connect", "reauthorize", "replace"], key: str,
              purpose: Purpose = "calendar", activation_protocol: Literal[1, 2] = 1) -> tuple[AuthJob, str]:
        """A new sign-in, or the same one again for the same idempotency key, and its Google URL."""
        now = self.clock()
        state = self.state.read()
        if type(activation_protocol) is not int or activation_protocol not in {1, 2}:
            raise Refused("unsupported_activation_protocol")
        instance = state.instances.get(instance_id)
        if instance is None or not instance.enabled:
            raise Refused("unknown_instance")
        self._slot_available(state, instance_id, target, purpose)
        provider = self._provider(purpose)
        job_id = digest(f"{instance_id}\n{key}")[:32]
        existing = state.jobs.get(job_id)
        if existing is not None and (existing.session, existing.target, existing.operation, existing.purpose,
                                     existing.activation_protocol) != (
                digest(session), target, operation, purpose, activation_protocol):
            raise Refused("key_reused")
        if existing is not None and existing.state != "awaiting_google":
            raise Refused("job_not_open")
        verifier, oauth_state = self.token(48), self.token(32)
        if existing is None:
            job = AuthJob(id=job_id, instance=instance_id, session=digest(session), target=target,
                          operation=operation, purpose=purpose, client_revision=state.client_revision, created=now,
                          activation_protocol=activation_protocol,
                          expires=now + JOB_LIFETIME).advance("awaiting_google", now, state_hash=digest(oauth_state))
        else:
            # A repeated start (for example after a crash) gets a fresh state; the old one stops working.
            job = AuthJob.model_validate({**existing.model_dump(), "state_hash": digest(oauth_state),
                                          "version": existing.version + 1})
        self.store.put(f"pkce:{job.id}", verifier)

        def change(current: AuthState) -> AuthState:
            self._slot_available(current, instance_id, target, purpose)
            jobs = dict(current.jobs)
            for other in current.jobs.values():
                # A newly started sign-in for the same target slot makes older open ones stale.
                if other.instance == instance_id and self._same_slot(target, purpose, other.target, other.purpose) \
                        and other.id != job.id and other.state not in TERMINAL and other.state != "activating":
                    jobs[other.id] = (other.advance("cancelled", now) if "cancelled" in TRANSITIONS[other.state]
                                      else other)
            jobs[job.id] = job
            return current.model_copy(update={"jobs": jobs})
        self.state.update(change)
        return job, provider.authorize(oauth_state, _challenge(verifier), self._scopes(purpose, activation_protocol))

    # Google's return ----------------------------------------------------------------------------

    def callback(self, oauth_state: str, code: str | None, error: str | None,
                 provider_name: str = "google") -> str:
        """Exchange the code once and send the browser to its instance with a one-time receipt."""
        now = self.clock()
        state = self.state.read()
        job = next((item for item in state.jobs.values() if item.state_hash == digest(oauth_state)), None)
        if job is None:
            raise Refused("unknown_state")
        if provider_name != self.PROVIDER_NAMES[job.purpose]:
            raise Refused("wrong_provider")
        instance = state.instances[job.instance]
        if job.state != "awaiting_google":
            raise Refused("state_used")
        if now >= job.expires:
            self._end(job, "expired", now)
            raise Refused("expired")
        if error is not None or not code:
            self._end(job, "cancelled" if error == "access_denied" else "failed", now,
                      "access_denied" if error == "access_denied" else "provider_error")
            return f"{self._return_url(instance, job)}?{urlencode({'abbruch': '1'})}"
        self._save_job(job.advance("exchanging", now))
        verifier = self.store.get(f"pkce:{job.id}")
        self.store.delete(f"pkce:{job.id}")
        try:
            provider = self._provider(job.purpose)
            answer = (provider.exchange_scoped(code, verifier or "", self._scopes(job.purpose, 2))
                      if job.activation_protocol == 2 else provider.exchange(code, verifier or ""))
        except (UnclearResult, ClientRefused, GrantRefused) as exc:
            reason = {UnclearResult: "exchange_unclear", ClientRefused: "client_refused",
                      GrantRefused: "grant_refused"}[type(exc)]
            self._end(self._current(job.id), "failed", now, reason)
            return f"{self._return_url(instance, job)}?{urlencode({'abbruch': '1'})}"
        connection_id = digest(f"{job.id}:candidate")[:32]
        try:
            if answer.refresh_token is None:
                raise Refused("no_refresh_token")
            connection = Connection(id=connection_id, instance=job.instance, target=job.target, status="candidate",
                                    purpose=job.purpose,
                                    generation=1, scopes=tuple(answer.scope.split()),
                                    secret=f"refresh:{connection_id}", client_revision=job.client_revision,
                                    created=now)
        except (Refused, ValidationError) as exc:
            self._end(self._current(job.id), "failed", now,
                      exc.code if isinstance(exc, Refused) else "missing_scopes")
            return f"{self._return_url(instance, job)}?{urlencode({'abbruch': '1'})}"
        self.store.put(connection.secret, answer.refresh_token)
        receipt = self.token(32)
        ready = self._current(job.id).advance(
            "candidate_ready", now, candidate=connection.id, receipt_hash=digest(receipt),
            receipt_expires=min(now + RECEIPT_LIFETIME, job.expires))

        def change(current: AuthState) -> AuthState:
            return current.model_copy(update={"jobs": {**current.jobs, ready.id: ready},
                                              "connections": {**current.connections, connection.id: connection}})
        self.state.update(change)
        self._tokens[connection.id] = (answer.access_token, self.monotonic() + answer.expires_in - REFRESH_MARGIN)
        return f"{self._return_url(instance, job)}?{urlencode({'beleg': receipt})}"

    # Local completion ----------------------------------------------------------------------------

    def redeem(self, instance_id: str, session: str, receipt: str) -> AuthJob:
        """The instance proves the original session; the receipt works once and only briefly."""
        now = self.clock()
        state = self.state.read()
        job = next((item for item in state.jobs.values() if item.receipt_hash == digest(receipt)
                    or item.activation_protocol == 2 and item.redeemed_receipt_hash == digest(receipt)), None)
        if job is None or job.instance != instance_id or job.session != digest(session):
            raise Refused("unknown_receipt")
        if job.activation_protocol == 2 and job.state in {"awaiting_local_confirmation", "active"}:
            return job
        if job.receipt_expires is None or now >= job.receipt_expires or job.state != "candidate_ready":
            raise Refused("receipt_expired")
        redeemed = job.advance("awaiting_local_confirmation", now, receipt_hash=None, receipt_expires=None,
                               redeemed_receipt_hash=digest(receipt) if job.activation_protocol == 2 else None)
        self._save_job(redeemed)
        return redeemed

    def recover(self, instance: str, session: str, job_id: str, version: int) -> AuthJob:
        """Resume a still-valid protocol-2 order after local reauthentication, never an old draft."""
        state = self.state.read()
        job = self._activation_job(state, instance, session, job_id)
        if job.activation_protocol != 2 or job.version != version:
            raise Refused("job_changed")
        if job.state == "candidate_ready":
            recovered = job.advance("awaiting_local_confirmation", self.clock(), receipt_hash=None,
                                    receipt_expires=None, redeemed_receipt_hash=job.receipt_hash)
            self._save_job(recovered)
            return recovered
        if job.state != "awaiting_local_confirmation":
            raise Refused("job_changed")
        return job

    def activate(self, instance_id: str, session: str, job_id: str, version: int) -> Connection:
        """Make the confirmed candidate the active access of its target, replacing the previous one."""
        now = self.clock()
        job = self.state.read().jobs.get(job_id)
        if job is None or job.instance != instance_id or job.session != digest(session):
            raise Refused("unknown_job")
        self._slot_available(self.state.read(), instance_id, job.target, job.purpose)
        if job.activation_protocol != 1:
            raise Refused("staged_activation_required")
        if job.state != "awaiting_local_confirmation" or job.version != version:
            raise Refused("job_changed")
        self._save_job(job.advance("activating", now))
        return self.resume(job_id)

    def resume(self, job_id: str) -> Connection:
        """Finish an activation; after a crash it is repeated without a second effect."""
        now = self.clock()
        replaced: list[str] = []

        def change(current: AuthState) -> AuthState:
            job = current.jobs[job_id]
            self._slot_available(current, job.instance, job.target, job.purpose)
            if job.activation_protocol != 1:
                raise Refused("staged_activation_required")
            assert job.candidate is not None  # validated for this state
            candidate = current.connections[job.candidate]
            if job.state == "active":
                return current
            connections = dict(current.connections)
            previous = [item for item in connections.values()
                        if item.instance == job.instance
                        and self._same_slot(job.target, job.purpose, item.target, item.purpose)
                        and item.status in {"active", "reconnect_required"}]
            for item in previous:
                connections[item.id] = item.model_copy(update={"status": "disconnected"})
                replaced.append(item.secret)
            generation = max((item.generation for item in previous), default=0) + 1
            connections[candidate.id] = candidate.model_copy(update={"status": "active", "generation": generation})
            return current.model_copy(update={"connections": connections,
                                              "jobs": {**current.jobs, job_id: job.advance("active", now)}})
        state = self.state.update(change)
        for secret in replaced:
            self.store.delete(secret)
            self._tokens.pop(secret.removeprefix("refresh:"), None)
        connection_id = state.jobs[job_id].candidate
        assert connection_id is not None
        return state.connections[connection_id]

    # Protocol 2: prepare, durable local commit, runtime acknowledgement --------------------------

    def _slot_available(self, state: AuthState, instance: str, target: str, purpose: str) -> None:
        for activation in state.activations.values():
            job = state.jobs[activation.job]
            if (activation.status in {"prepared", "committed"} and job.instance == instance
                    and self._same_slot(target, purpose, job.target, job.purpose)):
                raise Refused("activation_in_progress")

    @staticmethod
    def _activation_job(state: AuthState, instance: str, session: str, job_id: str) -> AuthJob:
        job = state.jobs.get(job_id)
        if job is None or job.instance != instance or job.session != digest(session):
            raise Refused("unknown_job")
        return job

    def _activation(self, state: AuthState, instance: str, session: str, job_id: str, version: int) -> Activation:
        self._activation_job(state, instance, session, job_id)
        activation = state.activations.get(job_id)
        if activation is None:
            raise Refused("not_prepared")
        if activation.request_version != version:
            raise Refused("activation_changed")
        return activation

    def activation_status(self, instance: str, session: str, job_id: str, version: int) -> Activation:
        """Reconcile a lost reply without another code exchange or replacement."""
        return self._activation(self.state.read(), instance, session, job_id, version)

    def prepare_activation(self, instance: str, session: str, job_id: str, version: int,
                           previous: str) -> Activation:
        """Reserve exactly one slot, retaining both secrets until a runtime acknowledgement."""
        def change(state: AuthState) -> AuthState:
            job = self._activation_job(state, instance, session, job_id)
            if job_id in state.activations:
                existing = self._activation(state, instance, session, job_id, version)
                if existing.previous != previous:
                    raise Refused("activation_changed")
                return state
            self._slot_available(state, instance, job.target, job.purpose)
            if (job.activation_protocol != 2 or job.version != version or job.state != "awaiting_local_confirmation"
                    or self.clock() >= job.expires):
                raise Refused("job_changed")
            old = [item for item in state.connections.values() if item.instance == instance
                   and self._same_slot(job.target, job.purpose, item.target, item.purpose)
                   and item.status in {"active", "reconnect_required"}]
            if [item.id for item in old] != ([previous] if previous else []):
                raise Refused("connection_changed")
            assert job.candidate is not None  # awaiting_local_confirmation requires a candidate
            activation = Activation(job=job_id, request_version=version, candidate=job.candidate,
                                    previous=previous, generation=old[0].generation + 1 if old else 1)
            return state.model_copy(update={"activations": {**state.activations, job_id: activation}})
        return self.state.update(change).activations[job_id]

    def commit_activation(self, instance: str, session: str, job_id: str, version: int) -> Connection:
        """Make the prepared generation usable; the previous secret is still recoverable."""
        def change(state: AuthState) -> AuthState:
            activation = self._activation(state, instance, session, job_id, version)
            candidate = state.connections[activation.candidate]
            if activation.status == "aborted":
                raise Refused("activation_aborted")
            if activation.status != "prepared":
                if candidate.status != "active":
                    raise Refused("connection_changed")
                return state
            job = state.jobs[job_id]
            old = state.connections.get(activation.previous)
            if (job.state != "awaiting_local_confirmation" or candidate.status != "candidate"
                    or old is not None and old.status not in {"active", "reconnect_required"}):
                raise Refused("connection_changed")
            # Preparation is the durable authorization boundary. Expiry cannot erase a locally committed access.
            done = AuthJob.model_validate({**job.model_dump(), "state": "active", "version": job.version + 2})
            return state.model_copy(update={
                "connections": {**state.connections, candidate.id: candidate.model_copy(
                    update={"status": "active", "generation": activation.generation})},
                "jobs": {**state.jobs, job_id: done},
                "activations": {**state.activations, job_id: activation.model_copy(update={"status": "committed"})}})
        state = self.state.update(change)
        return state.connections[state.activations[job_id].candidate]

    def finalize_activation(self, instance: str, session: str, job_id: str, version: int, generation: int) -> None:
        """Retire the previous access only after the instance reports this exact runtime generation."""
        def change(state: AuthState) -> AuthState:
            activation = self._activation(state, instance, session, job_id, version)
            candidate = state.connections[activation.candidate]
            if (activation.status not in {"committed", "active"} or generation != activation.generation
                    or candidate.status != "active" or candidate.generation != generation):
                raise Refused("runtime_not_active")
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
            self._tokens.pop(previous, None)

    def abort_activation(self, instance: str, session: str, job_id: str, version: int) -> None:
        """Cancel only before commit, once the instance has proved it did not persist the replacement."""
        def change(state: AuthState) -> AuthState:
            activation = self._activation(state, instance, session, job_id, version)
            if activation.status not in {"prepared", "aborted"}:
                raise Refused("already_committed")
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
        self._tokens.pop(candidate, None)

    # Tokens ------------------------------------------------------------------------------------

    def access_token(self, instance_id: str, connection_id: str, purpose: str = "calendar") -> tuple[str, int]:
        """(access token, seconds valid) for a candidate or active access of exactly this instance."""
        self._connection(instance_id, connection_id, purpose)
        with self._renewals_lock:
            renewal = self._renewals.setdefault(connection_id, threading.Lock())
        with renewal:
            connection = self._connection(instance_id, connection_id, purpose)
            cached = self._tokens.get(connection_id)
            if cached is not None and cached[1] > self.monotonic():
                return cached[0], int(cached[1] - self.monotonic())
            return self._renew(connection)

    def _connection(self, instance_id: str, connection_id: str, purpose: str) -> Connection:
        connection = self.state.read().connections.get(connection_id)
        if connection is None or connection.instance != instance_id:
            raise Refused("unknown_connection")
        if connection.purpose != purpose:
            raise Refused("wrong_purpose")
        if connection.status not in {"candidate", "active"}:
            raise Refused(connection.status)
        return connection

    def _renew(self, connection: Connection) -> tuple[str, int]:
        connection_id = connection.id
        refresh = self.store.get(connection.secret)
        if refresh is None:
            raise Refused("reconnect_required")
        try:
            answer = self._provider(connection.purpose).refresh(refresh)
        except GrantRefused:
            self._mark(connection_id, "reconnect_required")
            raise Refused("reconnect_required") from None
        except ClientRefused:
            raise Refused("client_refused") from None
        except TemporaryFailure:
            raise Refused("temporarily_unavailable") from None
        if answer.scope and not set(MAIL_SCOPES[connection.purpose]).issubset(answer.scope.split()):
            self._mark(connection_id, "reconnect_required")
            raise Refused("missing_scopes")
        valid = answer.expires_in - REFRESH_MARGIN

        def commit(current: AuthState) -> AuthState:
            # A disconnect/replacement during the remote request must win over a late refresh.
            self._connection(connection.instance, connection.id, connection.purpose)
            if answer.refresh_token is not None:
                self.store.put(connection.secret, answer.refresh_token)
            self._tokens[connection_id] = (answer.access_token, self.monotonic() + valid)
            return current

        self.state.update(commit)
        return answer.access_token, valid

    def disconnect(self, instance_id: str, connection_id: str) -> None:
        """Stop issuing tokens for this access; Google's grant itself is not revoked."""
        connection = self.state.read().connections.get(connection_id)
        if connection is None or connection.instance != instance_id:
            raise Refused("unknown_connection")
        self._mark(connection_id, "disconnected")
        self.store.delete(connection.secret)
        self._tokens.pop(connection_id, None)

    # Housekeeping ----------------------------------------------------------------------------------

    def sweep(self) -> int:
        """End expired jobs and drop the secrets of candidates that will never become active."""
        now = self.clock()
        ended = 0
        for job in list(self.state.read().jobs.values()):
            if job.id in self.state.read().activations:
                continue  # A prepared candidate may already be committed by its instance.
            if job.state in {"registered", "awaiting_google", "candidate_ready",
                             "awaiting_local_confirmation"} and now >= job.expires:
                self._end(job, "expired", now)
                ended += 1
        state = self.state.read()
        for job in state.jobs.values():
            if job.state in {"expired", "cancelled", "failed"}:
                self.store.delete(f"pkce:{job.id}")
                candidate = state.connections.get(job.candidate or "")
                if candidate is not None and candidate.status == "candidate":
                    self.store.delete(candidate.secret)
                    self._mark(candidate.id, "disconnected")
        return ended

    def _end(self, job: AuthJob, final: Literal["expired", "cancelled", "failed"], now: datetime,
             error: str | None = None) -> None:
        self._save_job(job.advance(final, now, error=error, receipt_hash=None, receipt_expires=None))
        self.store.delete(f"pkce:{job.id}")

    def _current(self, job_id: str) -> AuthJob:
        return self.state.read().jobs[job_id]

    def _save_job(self, job: AuthJob) -> None:
        def change(current: AuthState) -> AuthState:
            if job.state == "activating":
                self._slot_available(current, job.instance, job.target, job.purpose)
            if job.id in current.activations:
                raise Refused("activation_in_progress")
            if current.jobs[job.id].version != job.version - 1:
                raise Refused("job_changed")
            return current.model_copy(update={"jobs": {**current.jobs, job.id: job}})
        self.state.update(change)

    def _mark(self, connection_id: str, status: Literal["reconnect_required", "disconnected"]) -> None:
        def change(current: AuthState) -> AuthState:
            item = current.connections[connection_id]
            return current.model_copy(update={
                "connections": {**current.connections, connection_id: item.model_copy(update={"status": status})}})
        self.state.update(change)


__all__ = ["REFRESH_MARGIN", "AuthService", "Refused", "digest", "register_instance"]
