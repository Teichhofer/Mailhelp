"""Microsoft OAuth / device-code token provider and token file (Planung 9.1)."""
from __future__ import annotations

import json
import os
import time
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

import httpx
from pydantic import Field, ValidationError

from ..llm.adapter import RETRYABLE_STATUS
from ..logging import EventLogger, NullLogger
from ..persistence.storage import atomic_replace
from .contracts import (
    AccessTokenProvider,
    ExternalUnavailable,
    IntegrationModel,
    OAuthTokenError,
)

GRAPH = "https://graph.microsoft.com/v1.0"
LOGIN = "https://login.microsoftonline.com"
SCOPES = "offline_access Calendars.ReadWrite Tasks.ReadWrite"
# Named MAPI property that carries the idempotency key on every Outlook event.
KEY_PROPERTY = "String {6b1c9a0e-4f43-4c9a-9d55-6d61696c6865} Name mailhelpKey"
_EVENT_FIELDS = ("id,subject,body,location,start,end,isAllDay,isCancelled,webLink,onlineMeeting,"
                 "isReminderOn,reminderMinutesBeforeStart")
DEVICE_GRANT = "urn:ietf:params:oauth:grant-type:device_code"


def _error_code(response: httpx.Response) -> str | None:
    try:
        body = response.json()
    except ValueError:
        return None
    return body.get("error") if isinstance(body, dict) and isinstance(body.get("error"), str) else None


class MicrosoftTokenResponse(IntegrationModel):
    access_token: str = Field(min_length=1)
    expires_in: int = Field(gt=0)
    token_type: str
    refresh_token: str | None = None
    scope: str = ""


class DeviceCodeResponse(IntegrationModel):
    device_code: str = Field(min_length=1)
    user_code: str = Field(min_length=1, max_length=50)
    verification_uri: str = Field(pattern=r"^https://")
    expires_in: int = Field(gt=0, le=3600)
    interval: int = Field(default=5, ge=1, le=60)


class TokenFile:
    """The newest Microsoft refresh token as readable JSON, readable only by the owner."""

    def __init__(self, path: Path) -> None:
        self.path = path

    def load(self) -> str | None:
        try:
            value = json.loads(self.path.read_text(encoding="utf-8")).get("refresh_token")
        except (OSError, ValueError, AttributeError):
            return None
        return value if isinstance(value, str) and value else None

    def save(self, token: str) -> None:
        atomic_replace(self.path, json.dumps({"schema_version": 1, "refresh_token": token,
                                              "updated_at": datetime.now(UTC).isoformat()}, indent=2) + "\n")
        os.chmod(self.path, 0o600)


class MicrosoftTokenProvider(AccessTokenProvider):
    """Short-lived access tokens in memory; rotated refresh tokens persisted at once."""

    def __init__(self, client_id: str, client_secret: str, seed: str, tenant: str, tokens: TokenFile,
                 timeout: float = 30, transport: httpx.BaseTransport | None = None,
                 clock: Callable[[], float] = time.time, logger: EventLogger | None = None) -> None:
        self._client_id, self._client_secret, self._seed, self._tokens = client_id, client_secret, seed, tokens
        self._clock = clock
        self._token: str | None = None
        self._expires_at = 0.0
        self._client = httpx.Client(base_url=f"{LOGIN}/{tenant}/oauth2/v2.0", timeout=timeout, transport=transport)
        self._logger = logger or NullLogger()
        self.scope = SCOPES

    def _form(self, **values: str) -> dict[str, str]:
        form = {"client_id": self._client_id, "scope": self.scope, **values}
        if self._client_secret:
            form["client_secret"] = self._client_secret
        return form

    def access_token(self) -> str:
        if self._token is not None and self._clock() < self._expires_at - 60:
            return self._token
        refresh = self._tokens.load() or self._seed
        if not refresh:
            raise OAuthTokenError("Microsoft: keine Anmeldung vorhanden. 'mailhelp --microsoft-login' ausführen.")
        self._logger.event("INFO", "microsoft_oauth", "token_refresh_started")
        response = self._client.post("/token", data=self._form(grant_type="refresh_token", refresh_token=refresh))
        if response.status_code in RETRYABLE_STATUS:
            raise ExternalUnavailable("Microsoft-Anmeldedienst vorübergehend nicht erreichbar")
        try:
            response.raise_for_status()
            value = MicrosoftTokenResponse.model_validate(response.json())
            if value.token_type.lower() != "bearer":
                raise ValueError("unerwarteter Token-Typ")
        except (httpx.HTTPStatusError, ValueError, ValidationError):
            self._logger.event("ERROR", "microsoft_oauth", "token_refresh_denied", status=response.status_code)
            raise OAuthTokenError("Microsoft-Anmeldung abgelehnt oder abgelaufen. "
                                  "'mailhelp --microsoft-login' erneut ausführen.") from None
        if value.refresh_token:
            self._tokens.save(value.refresh_token)
        self._token, self._expires_at = value.access_token, self._clock() + value.expires_in
        self._logger.event("INFO", "microsoft_oauth", "token_credentials_accepted", expires_in=value.expires_in,
                           rotated=bool(value.refresh_token))
        return self._token

    def invalidate(self) -> None:
        self._token, self._expires_at = None, 0.0

    def device_login(self, show: Callable[[str], None], sleep: Callable[[float], None] = time.sleep,
                     clock: Callable[[], float] = time.monotonic) -> None:
        """Sign in with a device code; only the user code and address are shown, never tokens."""
        response = self._client.post("/devicecode", data={"client_id": self._client_id, "scope": SCOPES})
        try:
            response.raise_for_status()
            device = DeviceCodeResponse.model_validate(response.json())
        except (httpx.HTTPStatusError, ValueError, ValidationError):
            raise OAuthTokenError("Microsoft: Gerätecode-Anmeldung nicht möglich (Client-ID und "
                                  "'Öffentliche Clientflows zulassen' prüfen)") from None
        show(f"Öffne {device.verification_uri} und gib den Code {device.user_code} ein.")
        interval, deadline = device.interval, clock() + device.expires_in
        while clock() < deadline:
            sleep(interval)
            answer = self._client.post("/token", data=self._form(grant_type=DEVICE_GRANT,
                                                                 device_code=device.device_code))
            if answer.status_code == 200:
                try:
                    value = MicrosoftTokenResponse.model_validate(answer.json())
                except (ValueError, ValidationError):
                    break
                if not value.refresh_token:
                    break
                self._tokens.save(value.refresh_token)
                self.invalidate()
                show("Microsoft-Anmeldung gespeichert.")
                return
            error = _error_code(answer)
            if error == "authorization_pending":
                continue
            if error == "slow_down":
                interval += 5
                continue
            break
        raise OAuthTokenError("Microsoft-Anmeldung nicht abgeschlossen (abgelehnt oder abgelaufen)")

    def close(self) -> None:
        self._client.close()


