"""Google access-token renewal, isolated from Calendar resource requests."""
from __future__ import annotations

import time
from collections.abc import Callable
from datetime import UTC, datetime

import httpx
from pydantic import Field, ValidationError

from ..config import TargetSettings
from ..logging import EventLogger, NullLogger
from .contracts import ExternalUnavailable, IntegrationModel, OAuthTokenError

CALENDAR_SCOPES = ("https://www.googleapis.com/auth/calendar.events",
                   "https://www.googleapis.com/auth/calendar.calendars.readonly")
CALENDAR_LIST_SCOPE = "https://www.googleapis.com/auth/calendar.calendarlist.readonly"
TASKS_SCOPE = "https://www.googleapis.com/auth/tasks"


def google_scopes(targets: TargetSettings, *, calendar_list: bool = True) -> str:
    """7.2: the rights a profile's Google sign-in needs – calendar, Google Tasks or both.

    A calendar-only profile asks exactly what it asked before. With ``include_granted_scopes``
    a later sign-in keeps rights granted earlier; it never trades one right for another.
    """
    scopes: list[str] = []
    if targets.calendar_provider == "google":
        scopes += [*CALENDAR_SCOPES, *([CALENDAR_LIST_SCOPE] if calendar_list else [])]
    if targets.task_provider == "google_tasks":
        scopes.append(TASKS_SCOPE)
    return " ".join(scopes)


class OAuthTokenResponse(IntegrationModel):
    access_token: str = Field(min_length=1)
    expires_in: int = Field(gt=0)
    token_type: str
    # 9.9.0: only set by Google for a time-limited grant; otherwise the lifetime of the grant is unknown.
    refresh_token_expires_in: int | None = Field(default=None, gt=0)


# 9.9.0: these answers refuse the grant itself (invalid_grant, invalid_client, ...); a new sign-in helps.
REFUSED_STATUS = frozenset({400, 401, 403})


class GoogleOAuthTokenProvider:
    """Hält kurzlebige Google-Tokens ausschließlich im Arbeitsspeicher.

    9.9.0: nur eine abgelehnte Erneuerung ist ein ``OAuthTokenError``. Zeitüberschreitung, Netzfehler,
    Ratenlimit, Serverfehler und eine unlesbare Antwort sind vorübergehend und verlangen keine neue Anmeldung.
    """

    def __init__(self, client_id: str, client_secret: str, refresh_token: str, timeout: float = 30,
                 transport: httpx.BaseTransport | None = None, clock: Callable[[], float] = time.time,
                 refresh_margin_seconds: float = 60, logger: EventLogger | None = None) -> None:
        self._client_id, self._client_secret, self._refresh_token = client_id, client_secret, refresh_token
        self._clock, self._margin = clock, refresh_margin_seconds
        self._token: str | None = None
        self._expires_at = 0.0
        self._client = httpx.Client(base_url="https://oauth2.googleapis.com", timeout=timeout, transport=transport)
        self._logger = logger or NullLogger()

    def _unavailable(self, status: int | None, cause: str) -> ExternalUnavailable:
        self._logger.event("WARNING", "google_oauth", "token_refresh_failed", status=status, cause=cause)
        return ExternalUnavailable("Google-Anmeldedienst vorübergehend nicht erreichbar; später erneut versuchen.")

    def access_token(self) -> str:
        if self._token is not None and self._clock() < self._expires_at - self._margin:
            return self._token
        self._logger.event("INFO", "google_oauth", "token_refresh_started")
        try:
            response = self._client.post("/token", data={
                "client_id": self._client_id, "client_secret": self._client_secret,
                "refresh_token": self._refresh_token, "grant_type": "refresh_token",
            })
        except httpx.TimeoutException:
            raise self._unavailable(None, "timeout") from None
        except httpx.TransportError:
            raise self._unavailable(None, "network") from None
        if response.status_code in REFUSED_STATUS:
            self._logger.event("ERROR", "google_oauth", "token_refresh_denied", status=response.status_code)
            # Never chain or quote the answer: it may contain an untrusted token response.
            raise OAuthTokenError(
                "Google OAuth-Anmeldung abgelehnt: Client-Zugangsdaten oder "
                "Refresh-Zugang sind ungültig. Zugangsdaten erneuern und "
                "'mailhelp --check-access' ausführen."
            )
        if response.status_code != 200:
            raise self._unavailable(response.status_code, "provider_unavailable")
        try:
            value = OAuthTokenResponse.model_validate(response.json())
        except (ValueError, ValidationError):
            raise self._unavailable(200, "provider_unavailable") from None
        if value.token_type.lower() != "bearer":
            raise self._unavailable(200, "provider_unavailable")
        self._token, self._expires_at = value.access_token, self._clock() + value.expires_in
        known = ({"refresh_expires_at": datetime.fromtimestamp(
            self._clock() + value.refresh_token_expires_in, UTC).isoformat()}
            if value.refresh_token_expires_in is not None else {})
        self._logger.event("INFO", "google_oauth", "token_credentials_accepted",
                           expires_in=value.expires_in, **known)
        return self._token

    def invalidate(self) -> None:
        self._token, self._expires_at = None, 0.0

    def close(self) -> None:
        self._client.close()
