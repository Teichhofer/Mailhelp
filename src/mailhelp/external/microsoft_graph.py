"""Microsoft Graph base resource and wire models (Planung 9.1)."""
from __future__ import annotations

from collections.abc import Callable, Iterator
from datetime import UTC, date, datetime
from functools import partial
from typing import Any

import httpx
from pydantic import Field, ValidationError

from ..llm.adapter import RetryPolicy
from ..logging import EventLogger, NullLogger
from .contracts import (
    AccessTokenProvider,
    AuthenticationError,
    CalendarAccessError,
    IntegrationModel,
    validation_path,
)
from .microsoft_auth import _error_code as _error_code

GRAPH = "https://graph.microsoft.com/v1.0"
LOGIN = "https://login.microsoftonline.com"
SCOPES = "offline_access Calendars.ReadWrite Tasks.ReadWrite"
# Named MAPI property that carries the idempotency key on every Outlook event.
KEY_PROPERTY = "String {6b1c9a0e-4f43-4c9a-9d55-6d61696c6865} Name mailhelpKey"
_EVENT_FIELDS = ("id,subject,body,location,start,end,isAllDay,isCancelled,webLink,onlineMeeting,"
                 "isReminderOn,reminderMinutesBeforeStart")
DEVICE_GRANT = "urn:ietf:params:oauth:grant-type:device_code"


class GraphEvent(IntegrationModel):
    id: str = Field(min_length=1)
    subject: str | None = ""
    body: dict[str, Any] | None = None
    location: dict[str, Any] | None = None
    start: dict[str, str]
    end: dict[str, str]
    isAllDay: bool = False
    isCancelled: bool = False
    webLink: str | None = None
    # 7.9: the Teams (or other provider) join link of an online meeting.
    onlineMeeting: dict[str, Any] | None = None
    isReminderOn: bool | None = None
    reminderMinutesBeforeStart: int | None = None
    sensitivity: str | None = None
    isOrganizer: bool | None = None
    # 9.12.1: participants, only for the likeness of an existing entry.
    attendees: list[Any] | None = None
    organizer: dict[str, Any] | None = None
    # 10.6.1: the series of an occurrence and the start it had there; read only for the calendar page.
    iCalUId: str | None = None
    seriesMasterId: str | None = None
    originalStart: str | None = None


class GraphTask(IntegrationModel):
    id: str = Field(min_length=1)
    title: str = ""
    body: dict[str, Any] | None = None
    status: str = "notStarted"
    linkedResources: list[dict[str, Any]] = Field(default_factory=list)
    dueDateTime: dict[str, str] | None = None


class GraphUser(IntegrationModel):
    id: str = Field(min_length=1)


def _todo_day(value: date | datetime | None) -> date | None:
    """Microsoft To Do keeps the day a task is due, not a time: compare at that precision (5.2)."""
    if isinstance(value, datetime):
        return value.astimezone(UTC).date()
    return value


class GraphResource:
    """Authenticated Graph requests with Mailhelp's error classification."""

    service: str
    label: str
    logger: EventLogger
    policy: RetryPolicy
    check_access: Callable[[], None]

    def __init__(self, token: AccessTokenProvider, target: str, timeout: float = 30,
                 transport: httpx.BaseTransport | None = None, policy: RetryPolicy | None = None,
                 logger: EventLogger | None = None) -> None:
        self.token, self.target = token, target
        self.client = httpx.Client(base_url=GRAPH, timeout=timeout, transport=transport, follow_redirects=False)
        self.policy = policy or RetryPolicy(0, 0, 0, lambda _delay: False)
        self.logger = logger or NullLogger()
        self._read_cache: dict[tuple[Any, ...], tuple[float, Any]] = {}

    def close(self) -> None:
        self.client.close()

    def _send(self, method: str, url: str, *, body: dict[str, Any] | None = None,
              params: dict[str, str] | None = None, key: str | None = None,
              allowed: frozenset[int] = frozenset()) -> httpx.Response:
        self.logger.event("DEBUG", self.service, "http_request", method=method, url=url.split("?")[0],
                          call_id=key)
        headers = {"Authorization": f"Bearer {self.token.access_token()}",
                   "Prefer": 'outlook.timezone="UTC", outlook.body-content-type="text"'}
        response = self.client.request(method, url, json=body, params=params, headers=headers)
        if response.status_code in allowed:
            return response
        if response.status_code == 401:
            self.token.invalidate()
            self.logger.event("ERROR", self.service, "authentication_failed", status=401)
            raise AuthenticationError(f"{self.label}: Microsoft hat den Zugriffstoken abgelehnt")
        if response.status_code in {403, 404}:
            self.logger.event("ERROR", self.service, "target_access_failed", status=response.status_code)
            raise CalendarAccessError(f"{self.label}: Ziel nicht gefunden oder Berechtigung fehlt",
                                      "forbidden" if response.status_code == 403 else "not_found")
        response.raise_for_status()
        return response

    def _pages(self, url: str, params: dict[str, str] | None = None) -> Iterator[dict[str, Any]]:
        """Every item of a paged collection; nextLinks must stay on Microsoft Graph."""
        seen: set[str] = set()
        while True:
            response = self.policy.run(partial(self._send, "GET", url, params=params))
            try:
                page = response.json()
                items, following = page["value"], page.get("@odata.nextLink")
                if not isinstance(items, list) or not all(isinstance(item, dict) for item in items):
                    raise ValueError("value")
                if following is not None and (not isinstance(following, str) or not following.startswith(GRAPH + "/")
                                              or following in seen):
                    raise ValueError("@odata.nextLink")
            except (ValueError, KeyError, TypeError, AttributeError) as exc:
                raise ValueError(f"{self.label}: ungültige Antwort am Schlüsselpfad {exc}") from exc
            yield from items
            if following is None:
                return
            seen.add(following)
            url, params = following, None

    def account_binding(self) -> str:
        """5.2: the signed-in Microsoft account (Graph user id), read freshly."""
        response = self._send("GET", "/me", params={"$select": "id"})
        try:
            return GraphUser.model_validate(response.json()).id
        except (ValueError, ValidationError) as exc:
            raise ValueError(f"{self.label}: ungültige Antwort am Schlüsselpfad {validation_path(exc)}") from exc

    def _read_by_id(self, url: str, params: dict[str, str] | None = None) -> dict[str, Any] | None:
        """One fresh read; 404/410 count as missing only while the bound target is reachable."""
        response = self._send("GET", url, params=params, allowed=frozenset({404, 410}))
        if response.status_code in {404, 410}:
            self.check_access()
            return None
        try:
            item = response.json()
        except ValueError as exc:
            raise ValueError(f"{self.label}: ungültige Antwort am Schlüsselpfad <json>") from exc
        if not isinstance(item, dict):
            raise ValueError(f"{self.label}: ungültige Antwort am Schlüsselpfad <root>")
        return item


