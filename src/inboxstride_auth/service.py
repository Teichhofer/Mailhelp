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
import time
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Literal
from urllib.parse import urlencode

from pydantic import ValidationError

from .activation import ActivationCoordinator, same_slot, slot_available
from .google import ClientRefused, GoogleTokens, GrantRefused, UnclearResult
from .models import (
    JOB_LIFETIME,
    MAIL_SCOPES,
    RECEIPT_LIFETIME,
    TASKS_SCOPE,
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
from .tokens import REFRESH_MARGIN, TokenIssuer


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

    def __init__(self, state: StateFile, store: SecretStore, google: GoogleTokens,
                 clock: Callable[[], datetime] = lambda: datetime.now(UTC),
                 token: Callable[[int], str] = secrets.token_urlsafe,
                 monotonic: Callable[[], float] = time.monotonic,
                 mail_providers: dict[str, GoogleTokens] | None = None) -> None:
        self.state, self.store, self.google = state, store, google
        self.clock, self.token, self.monotonic = clock, token, monotonic
        self.mail_providers = mail_providers or {}
        self._issuer = TokenIssuer(state, store, self._provider, monotonic, self._mark, Refused)
        self._tokens = self._issuer.tokens
        self._renewals = self._issuer._renewals
        self._activations = ActivationCoordinator(state, store, clock, digest, self._issuer.drop, Refused)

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

    @staticmethod
    def _return_url(instance: Instance, job: AuthJob) -> str:
        path = AuthService.RETURN_PATHS.get(job.purpose, "/einrichtung/postfach/abschluss")
        return f"https://{instance.host}{path}"

    @staticmethod
    def _scopes(purpose: str, protocol: int) -> tuple[str, ...]:
        extra = {"calendar": ("openid",), "microsoft_targets": ("https://graph.microsoft.com/User.Read",)}
        return (*MAIL_SCOPES[purpose], *(extra.get(purpose, ()) if protocol == 2 else ()))

    # Start ---------------------------------------------------------------------------------

    def start(self, instance_id: str, session: str, target: str,
              operation: Literal["connect", "reauthorize", "replace"], key: str,
              purpose: Purpose = "calendar", activation_protocol: Literal[1, 2] = 1,
              extras: tuple[str, ...] = ()) -> tuple[AuthJob, str]:
        """A new sign-in, or the same one again for the same idempotency key, and its provider URL.

        9.3.8: *extras* ``("tasks",)`` asks Google additionally for Google Tasks (calendar, protocol 2 only).
        """
        now = self.clock()
        state = self.state.read()
        if type(activation_protocol) is not int or activation_protocol not in {1, 2}:
            raise Refused("unsupported_activation_protocol")
        if not isinstance(extras, tuple) or set(extras) - {"tasks"} or extras and (
                purpose != "calendar" or activation_protocol != 2):
            raise Refused("unsupported_scope")
        instance = state.instances.get(instance_id)
        if instance is None or not instance.enabled:
            raise Refused("unknown_instance")
        slot_available(state, instance_id, target, purpose, Refused)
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
            slot_available(current, instance_id, target, purpose, Refused)
            jobs = dict(current.jobs)
            for other in current.jobs.values():
                # A newly started sign-in for the same target slot makes older open ones stale.
                if other.instance == instance_id and same_slot(target, purpose, other.target, other.purpose) \
                        and other.id != job.id and other.state not in TERMINAL and other.state != "activating":
                    jobs[other.id] = (other.advance("cancelled", now) if "cancelled" in TRANSITIONS[other.state]
                                      else other)
            jobs[job.id] = job
            return current.model_copy(update={"jobs": jobs})
        self.state.update(change)
        scopes = (*self._scopes(purpose, activation_protocol), *((TASKS_SCOPE,) if extras else ()))
        return job, provider.authorize(oauth_state, _challenge(verifier), scopes)

    # Provider's return --------------------------------------------------------------------------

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
        self._issuer.cache(connection.id, answer.access_token, answer.expires_in, answer.refresh_token_expires_in)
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
        job = self._activations.job(state, instance, session, job_id)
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
        slot_available(self.state.read(), instance_id, job.target, job.purpose, Refused)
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
            slot_available(current, job.instance, job.target, job.purpose, Refused)
            if job.activation_protocol != 1:
                raise Refused("staged_activation_required")
            assert job.candidate is not None  # validated for this state
            candidate = current.connections[job.candidate]
            if job.state == "active":
                return current
            connections = dict(current.connections)
            previous = [item for item in connections.values()
                        if item.instance == job.instance
                        and same_slot(job.target, job.purpose, item.target, item.purpose)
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
            self._issuer.drop(secret.removeprefix("refresh:"))
        connection_id = state.jobs[job_id].candidate
        assert connection_id is not None
        return state.connections[connection_id]

    # Protocol 2 delegation ----------------------------------------------------------------------

    def _activation_job(self, state: AuthState, instance: str, session: str, job_id: str) -> AuthJob:
        return self._activations.job(state, instance, session, job_id)

    def activation_status(self, instance: str, session: str, job_id: str, version: int) -> Activation:
        return self._activations.status(instance, session, job_id, version)

    def prepare_activation(self, instance: str, session: str, job_id: str, version: int,
                           previous: str) -> Activation:
        return self._activations.prepare(instance, session, job_id, version, previous)

    def commit_activation(self, instance: str, session: str, job_id: str, version: int) -> Connection:
        return self._activations.commit(instance, session, job_id, version)

    def finalize_activation(self, instance: str, session: str, job_id: str, version: int, generation: int) -> None:
        self._activations.finalize(instance, session, job_id, version, generation)

    def abort_activation(self, instance: str, session: str, job_id: str, version: int) -> None:
        self._activations.abort(instance, session, job_id, version)

    # Tokens delegation --------------------------------------------------------------------------

    def access_token(self, instance_id: str, connection_id: str, purpose: str = "calendar") -> tuple[str, int]:
        return self._issuer.access_token(instance_id, connection_id, purpose)

    def grant_remaining(self, connection_id: str) -> int | None:
        """9.9.0: seconds until a time-limited Google grant ends; None while unknown."""
        return self._issuer.grant_remaining(connection_id)

    def disconnect(self, instance_id: str, connection_id: str) -> None:
        self._issuer.disconnect(instance_id, connection_id)

    def slot_connections(self, instance_id: str, target: str, purpose: str) -> list[str]:
        """9.2.3: the accesses that occupy one target slot, so an instance can find one it lost track of."""
        return sorted(item.id for item in self.state.read().connections.values() if item.instance == instance_id
                      and same_slot(target, purpose, item.target, item.purpose)
                      and item.status in {"active", "reconnect_required"})

    # Housekeeping -------------------------------------------------------------------------------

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
                slot_available(current, job.instance, job.target, job.purpose, Refused)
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
