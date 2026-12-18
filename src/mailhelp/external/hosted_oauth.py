"""8.0: the instance side of the central Inboxstride OAuth service (Planung 8.0, sections 3 and 6).

The instance talks to the service over mTLS with its own client certificate. It holds only an
opaque connection reference; the refresh token and the shared Google client secret stay in the
central service. Access tokens are kept in memory for their short lifetime and never stored.
"""
from __future__ import annotations

import ssl
import threading
import time
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any, NoReturn

import httpx

from ..config.target_settings import HostedAuthSettings
from ..logging import EventLogger, NullLogger
from .contracts import ExternalUnavailable, OAuthTokenError

MARGIN_SECONDS = 30
# 9.9.0: refusals of the central service that a new sign-in of the same profile repairs; ``missing_scopes`` is a
# missing right and ``temporarily_unavailable`` an outage. Other codes are refusals as before.
OUTAGE = frozenset({"temporarily_unavailable"})
SCOPE = frozenset({"missing_scopes"})
# Connections disconnected in this process; the central service refuses them anyway after a restart.
_disconnected: set[str] = set()
_disconnected_lock = threading.RLock()


def forget_locally(connection: str) -> None:
    """Every provider of this process stops using *connection*, even with a token still cached."""
    with _disconnected_lock:
        _disconnected.add(connection)


def is_disconnected(connection: str) -> bool:
    """9.3.7: *connection* was disconnected in this process; the profile keeps its reference by design."""
    with _disconnected_lock:
        return connection in _disconnected


def _provider_label(purpose: str) -> str:
    if purpose == "notion":
        return "Notion"
    if purpose in {"microsoft", "microsoft_targets"}:
        return "Microsoft"
    return "Google"


class HostedRefused(RuntimeError):
    """The service refused the request; ``code`` is its content-free reason."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


class HostedUnavailable(ExternalUnavailable):
    """The central service is not reachable; Google actions stay open, nothing else is affected."""


def mtls_transport(settings: HostedAuthSettings) -> httpx.HTTPTransport:
    context = ssl.create_default_context(cafile=settings.ca)
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    return httpx.HTTPTransport(verify=context, cert=(settings.certificate, settings.key))


class HostedAuthClient:
    def __init__(self, settings: HostedAuthSettings, transport: httpx.BaseTransport | None = None,
                 timeout: float = 15) -> None:
        self._http = httpx.Client(base_url=settings.service_url, timeout=timeout, trust_env=False,
                                  transport=transport or mtls_transport(settings))
        self._lock = threading.RLock()
        self._in_flight = 0
        self._close_requested = False
        self._closed = False

    def _finish_close(self) -> None:
        if self._close_requested and self._in_flight == 0 and not self._closed:
            self._closed = True
            self._http.close()

    def post(self, path: str, data: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            self._in_flight += 1
        try:
            try:
                response = self._http.post(path, json=data)
            except httpx.HTTPError:
                raise HostedUnavailable("Inboxstride-Anmeldedienst nicht erreichbar") from None
            try:
                body = response.json()
            except ValueError:
                raise HostedUnavailable("Antwort des Anmeldedienstes nicht lesbar") from None
            if response.status_code == 200 and isinstance(body, dict):
                return body
            error = body.get("error") if isinstance(body, dict) else None
            if response.status_code in {403, 409} and isinstance(error, str):
                raise HostedRefused(error)
            raise HostedUnavailable("Anmeldedienst antwortete unerwartet")
        finally:
            with self._lock:
                self._in_flight -= 1
                self._finish_close()

    def close(self) -> None:
        with self._lock:
            self._close_requested = True
            self._finish_close()


def cached_client(read: Callable[[], HostedAuthSettings],
                  transport: httpx.BaseTransport | None = None) -> Callable[[], HostedAuthClient | None]:
    """One client per effective settings; None while the hosted sign-in is not configured."""
    cache: dict[str, Any] = {}
    lock = threading.RLock()

    def client() -> HostedAuthClient | None:
        settings = read()
        if not settings.enabled:
            return None
        key = settings.model_dump_json()
        stale: HostedAuthClient | None = None
        with lock:
            if cache.get("key") != key:
                stale = cache.get("client")
                cache.update(key=key, client=HostedAuthClient(settings, transport))
            result: HostedAuthClient = cache["client"]
        if stale is not None:
            stale.close()
        return result
    return client


class HostedTokenProvider:
    """``AccessTokenProvider`` for a hosted OAuth connection; reports sign-in outcomes per provider."""

    def __init__(self, client: HostedAuthClient, connection: str, logger: EventLogger | None = None,
                 clock: Callable[[], float] = time.monotonic, purpose: str = "calendar",
                 wall: Callable[[], datetime] = lambda: datetime.now(UTC)) -> None:
        self.client, self.connection, self.clock, self.wall = client, connection, clock, wall
        self.purpose = purpose
        self._logger = logger or NullLogger()
        self._lock = threading.RLock()
        self._token: str | None = None
        self._until = 0.0
        self._label = _provider_label(purpose)
        self.service = "notion_oauth" if purpose == "notion" else (
            "microsoft_oauth" if purpose in {"microsoft", "microsoft_targets"} else "google_oauth")

    def access_token(self) -> str:
        with self._lock:
            if is_disconnected(self.connection):
                # Planung 8.0, section 6: a disconnect also ends the local use of a token still cached.
                self.invalidate()
                raise OAuthTokenError(
                    f"{self._label}-Verbindung über Inboxstride getrennt; {self._label} erneut verbinden."
                )
            if self._token is not None and self.clock() < self._until:
                return self._token
            self._logger.event("INFO", self.service, "token_refresh_started", mode="hosted", purpose=self.purpose)
            try:
                data = {"connection": self.connection}
                if self.purpose != "calendar":
                    data["purpose"] = self.purpose
                answer = self.client.post("/intern/token", data)
            except HostedRefused as exc:
                self._refused(exc.code)
            token, valid = answer.get("access_token"), answer.get("expires_in")
            if not isinstance(token, str) or not token or not isinstance(valid, int) or valid <= 0:
                raise HostedUnavailable("Antwort des Anmeldedienstes unvollständig")
            self._token, self._until = token, self.clock() + max(0, valid - MARGIN_SECONDS)
            # 9.9.0: the end of the grant only when the service knows it; an unknown date is never invented.
            grant = answer.get("refresh_expires_in")
            known = ({"refresh_expires_at": (self.wall() + timedelta(seconds=grant)).isoformat()}
                     if isinstance(grant, int) and not isinstance(grant, bool) and grant > 0 else {})
            self._logger.event("INFO", self.service, "token_credentials_accepted", mode="hosted", purpose=self.purpose,
                               **known)
            return token

    def _refused(self, code: str) -> NoReturn:
        """9.9.0: an outage, a missing right and a refused renewal are three different outcomes."""
        if code in OUTAGE:
            self._logger.event("WARNING", self.service, "token_refresh_failed", mode="hosted", reason=code,
                               purpose=self.purpose)
            raise HostedUnavailable("Inboxstride-Anmeldedienst vorübergehend nicht verfügbar")
        if code in SCOPE:
            self._logger.event("ERROR", self.service, "token_scope_missing", mode="hosted", reason=code,
                               purpose=self.purpose)
            raise OAuthTokenError(
                f"{self._label}-Zugang über Inboxstride ohne nötige Berechtigung; {self._label} erneut verbinden "
                "und alle Berechtigungen erteilen.", reason="scope")
        # The same event as a refused direct renewal: the warning of 7.9.2 names the provider sign-in.
        self._logger.event("ERROR", self.service, "token_refresh_denied", mode="hosted", reason=code,
                           purpose=self.purpose)
        if code == "disconnected":
            forget_locally(self.connection)  # 9.3.7: also after a restart the setup shows the disconnect
        raise OAuthTokenError(f"{self._label}-Zugang über Inboxstride nicht nutzbar; {self._label} erneut verbinden.")

    def invalidate(self) -> None:
        with self._lock:
            self._token, self._until = None, 0.0

    def close(self) -> None:
        self.client.close()


__all__ = ["MARGIN_SECONDS", "OUTAGE", "SCOPE", "HostedAuthClient", "HostedRefused", "HostedTokenProvider",
           "HostedUnavailable", "cached_client", "forget_locally", "is_disconnected", "mtls_transport"]
