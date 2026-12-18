"""Short-lived access-token cache, per-connection renewal and disconnect handling (Planung 9.1)."""
from __future__ import annotations

import threading
from collections.abc import Callable
from typing import Literal

from .google import ClientRefused, GoogleTokens, GrantRefused, TemporaryFailure
from .models import MAIL_SCOPES, TASKS_SCOPE, AuthState, Connection
from .secret_store import SecretStore
from .state_file import StateFile

REFRESH_MARGIN = 60


class TokenIssuer:
    """Issues cached or refreshed provider access tokens and handles local disconnect."""

    def __init__(self, state: StateFile, store: SecretStore, provider: Callable[[str], GoogleTokens],
                 monotonic: Callable[[], float],
                 mark: Callable[[str, Literal["reconnect_required", "disconnected"]], None],
                 refused: type[Exception]) -> None:
        self.state, self.store = state, store
        self._provider, self.monotonic, self._mark, self._refused = provider, monotonic, mark, refused
        # Short-lived access tokens only in memory, per connection: (token, valid until monotonic).
        self.tokens: dict[str, tuple[str, float]] = {}
        # 9.9.0: end of a time-limited grant (monotonic), only when Google named it; kept in memory only.
        self.grants: dict[str, float] = {}
        # One renewal per connection at a time; parallel requests reuse its result (Planung 8.0, 6).
        self._renewals: dict[str, threading.Lock] = {}
        self._renewals_lock = threading.Lock()

    def cache(self, connection_id: str, token: str, expires_in: int, grant: int | None = None) -> None:
        self.tokens[connection_id] = (token, self.monotonic() + expires_in - REFRESH_MARGIN)
        self._grant(connection_id, grant)

    def _grant(self, connection_id: str, grant: int | None) -> None:
        if grant is None:
            self.grants.pop(connection_id, None)  # unknown again: no date is passed on
        else:
            self.grants[connection_id] = self.monotonic() + grant

    def grant_remaining(self, connection_id: str) -> int | None:
        """Seconds until a time-limited grant ends; None while unknown or already over."""
        end = self.grants.get(connection_id)
        remaining = None if end is None else int(end - self.monotonic())
        return remaining if remaining is not None and remaining > 0 else None

    def drop(self, connection_id: str) -> None:
        self.tokens.pop(connection_id, None)
        self.grants.pop(connection_id, None)

    def access_token(self, instance_id: str, connection_id: str, purpose: str = "calendar") -> tuple[str, int]:
        """(access token, seconds valid) for a candidate or active access of exactly this instance."""
        self._connection(instance_id, connection_id, purpose)
        with self._renewals_lock:
            renewal = self._renewals.setdefault(connection_id, threading.Lock())
        with renewal:
            connection = self._connection(instance_id, connection_id, purpose)
            cached = self.tokens.get(connection_id)
            if cached is not None and cached[1] > self.monotonic():
                return cached[0], int(cached[1] - self.monotonic())
            return self._renew(connection)

    def _connection(self, instance_id: str, connection_id: str, purpose: str) -> Connection:
        connection = self.state.read().connections.get(connection_id)
        if connection is None or connection.instance != instance_id:
            raise self._refused("unknown_connection")
        # 9.3.8: Google Tasks uses the calendar access, but only with the Tasks scope Google granted to it.
        if connection.purpose != ("calendar" if purpose == "google_tasks" else purpose):
            raise self._refused("wrong_purpose")
        if connection.status not in {"candidate", "active"}:
            raise self._refused(connection.status)
        if purpose == "google_tasks" and TASKS_SCOPE not in connection.scopes:
            raise self._refused("missing_scopes")
        return connection

    def _renew(self, connection: Connection) -> tuple[str, int]:
        connection_id = connection.id
        refresh = self.store.get(connection.secret)
        if refresh is None:
            raise self._refused("reconnect_required")
        try:
            answer = self._provider(connection.purpose).refresh(refresh)
        except GrantRefused:
            self._mark(connection_id, "reconnect_required")
            raise self._refused("reconnect_required") from None
        except ClientRefused:
            raise self._refused("client_refused") from None
        except TemporaryFailure:
            raise self._refused("temporarily_unavailable") from None
        if answer.scope and not set(MAIL_SCOPES[connection.purpose]).issubset(answer.scope.split()):
            self._mark(connection_id, "reconnect_required")
            raise self._refused("missing_scopes")
        valid = answer.expires_in - REFRESH_MARGIN

        def commit(current: AuthState) -> AuthState:
            # A disconnect/replacement during the remote request must win over a late refresh.
            self._connection(connection.instance, connection.id, connection.purpose)
            if answer.refresh_token is not None:
                self.store.put(connection.secret, answer.refresh_token)
            self.tokens[connection_id] = (answer.access_token, self.monotonic() + valid)
            self._grant(connection_id, answer.refresh_token_expires_in)
            return current

        self.state.update(commit)
        return answer.access_token, valid

    def disconnect(self, instance_id: str, connection_id: str) -> None:
        """Stop issuing tokens for this access; the provider's grant itself is not revoked."""
        connection = self.state.read().connections.get(connection_id)
        if connection is None or connection.instance != instance_id:
            raise self._refused("unknown_connection")
        self._mark(connection_id, "disconnected")
        self.store.delete(connection.secret)
        self.drop(connection_id)
