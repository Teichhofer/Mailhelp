"""Compatible construction and dispatch for the two HTTP integration adapters."""
from __future__ import annotations

import time
import traceback
from collections.abc import Callable
from typing import Any
from urllib.parse import quote
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import httpx
from pydantic import ValidationError

from ..domain.extraction import CalendarDuplicateDecision
from ..domain.proposal import Proposal
from ..llm.adapter import RetryPolicy, uncertain_write
from ..logging import EventLogger, NullLogger
from .calendar import CalendarOperations
from .contracts import (
    AccessTokenProvider,
    CalendarEventResponse,
    PreparedWrite,
    Rights,
    TargetWriter,
    TodoistTaskResponse,
    proposal_is_writable,
    read_only,
    validation_path,
)
from .todoist import TodoistOperations
from .transport import HttpTransport
from .verification import EntryRead


def _json_field(response: httpx.Response, name: str) -> str | None:
    """One string field of an untrusted JSON object; anything else counts as unknown."""
    try:
        body = response.json()
    except ValueError:
        return None
    value = body.get(name) if isinstance(body, dict) else None
    return value if isinstance(value, str) else None


class HttpWriter(CalendarOperations, TodoistOperations, HttpTransport, TargetWriter):
    """Google Kalender (Kalenderrolle) or Todoist (Aufgabenrolle)."""

    def __init__(self, service: str, token: str | AccessTokenProvider, target: str, timeout: float = 30,
                 transport: httpx.BaseTransport | None = None, policy: RetryPolicy | None = None,
                 logger: EventLogger | None = None, calendar_timezone: str | None = None,
                 calendar_matcher: Callable[[Proposal, dict[str, Any]],
                                            tuple[str, CalendarDuplicateDecision]] | None = None) -> None:
        if service not in {"todoist", "google_calendar"}: raise ValueError("Unbekannter Dienst")
        if service == "google_calendar":
            if calendar_timezone is None: raise ValueError("Google Kalender benötigt die konfigurierte IANA-Zeitzone")
            try: ZoneInfo(calendar_timezone)
            except (ZoneInfoNotFoundError, ValueError) as exc:
                raise ValueError("Unbekannte IANA-Zeitzone für Google Kalender") from exc
        base = "https://api.todoist.com/api/v1" if service == "todoist" else "https://www.googleapis.com/calendar/v3"
        self.service, self.target, self.calendar_timezone = service, target, calendar_timezone
        self.role = "tasks" if service == "todoist" else "calendar"
        self.label = "Todoist" if service == "todoist" else "Google Kalender"
        self.calendar_matcher = calendar_matcher
        self._token_provider = token if service == "google_calendar" and not isinstance(token, str) else None
        self._static_token = token if isinstance(token, str) else None
        self.client = httpx.Client(base_url=base, timeout=timeout, transport=transport)
        self.policy = policy or RetryPolicy(0, 0, 0, lambda _delay: False)
        self.logger = logger or NullLogger()
        self._read_cache: dict[tuple[Any, ...], tuple[float, Any]] = {}
        self._cache_ttl: float = 60.0


    def check_access(self) -> None:
        """Verify access to the configured target using only a GET request."""
        url = (f"/projects/{self.target}" if self.service == "todoist"
               else f"/calendars/{self.target}")
        self.policy.run(lambda: self._get(url, {}))

    def check_target(self) -> Rights:
        """9.9.1: for Google Calendar the account's role from its calendar list; by id, so a rename is fine.

        Without the calendar-list right (403) or for a calendar not in the list (404) the right stays
        unchecked; only ``reader`` and ``freeBusyReader`` prove a read-only calendar.
        """
        self.check_access()
        if self.service != "google_calendar":
            return "unchecked"
        url = f"/users/me/calendarList/{quote(self.target, safe='')}"
        self.logger.event("DEBUG", self.service, "http_request", method="GET", url="/users/me/calendarList")
        response = self.policy.run(lambda: self.client.get(url, headers=self._auth_headers()))
        role = _json_field(response, "accessRole") if response.status_code == 200 else None
        if role in {"reader", "freeBusyReader"}:
            raise read_only(self.label, self.logger, self.service)
        return "writable" if role in {"owner", "writer"} else "unchecked"


    def reconcile(self, key: str) -> dict[str, Any] | None:
        self.logger.event("INFO", self.service, "reconcile_started", call_id=key)
        if self.service == "todoist":
            return self._reconcile_todoist(key)
        return self._reconcile_calendar(key)

    def create(self, proposal: Proposal, key: str) -> dict[str, Any]:
        return self.prepare(proposal, key).operation()

    @property
    def supports_steps(self) -> bool:
        """9.12.3: Todoist keeps steps below a task (``parent_id``); a calendar has none."""
        return self.service == "todoist"

    def create_step(self, parent_id: str, title: str, key: str, previous: str | None) -> dict[str, Any]:
        """One Todoist step below the created task; Todoist keeps the order of creation."""
        if self.service != "todoist":
            raise ValueError("Google Kalender kennt keine Teilschritte")
        body = {"content": title, "description": f"[{key}]", "project_id": self.target, "parent_id": parent_id}
        self.logger.event("INFO", self.service, "step_create_started", call_id=key)
        response = uncertain_write(lambda: self._post("/tasks", body, key))
        try:
            result = TodoistTaskResponse.model_validate(response.json())
        except (ValueError, ValidationError) as exc:
            raise ValueError(f"todoist: ungültige Antwort am Schlüsselpfad {validation_path(exc)}") from exc
        self._read_cache.clear()
        return {"id": str(result.id)}

    # 5.2: the read contract (``EntryReader``); every call is a fresh request, never the cache.
    def account_binding(self) -> str:
        return self._todoist_account() if self.service == "todoist" else self._calendar_account()

    def expected_facts(self, proposal: Proposal, key: str) -> dict[str, Any] | None:
        if self.service == "todoist":
            return self._todoist_expected(proposal, key)
        return self._calendar_expected(proposal, key)

    def read_entry(self, external_id: str) -> EntryRead | None:
        if self.service == "todoist":
            return self._read_todoist(external_id)
        return self._read_calendar(external_id)


    def prepare(self, proposal: Proposal, key: str) -> PreparedWrite:
        """Perform read-only checks and return the actual write operation."""
        if not proposal_is_writable(proposal):
            raise ValueError("Dieser Vorschlag darf nicht extern angelegt werden")
        if proposal.target != self.target:
            raise ValueError("Konfiguriertes Ziel weicht vom bestätigten Vorschlagsziel ab")
        self.logger.event("INFO", self.service, "create_started", call_id=key, mail_id=proposal.source_mail_id,
                          proposal_id=proposal.id)
        if self.service == "todoist":
            return self._prepare_todoist(proposal, key)
        return self._prepare_calendar(proposal, key)

    def prepare_remove(self, proposal: Proposal, key: str) -> PreparedWrite:
        if proposal.external_id is None:
            raise ValueError("Vorschlag hat keine externe ID")
        if proposal.target != self.target:
            raise ValueError("Konfiguriertes Ziel weicht vom bestätigten Vorschlagsziel ab")
        self.logger.event("INFO", self.service, "remove_started", call_id=key,
                          mail_id=proposal.source_mail_id, proposal_id=proposal.id,
                          external_id=proposal.external_id)
        if self.service == "todoist":
            return self._prepare_remove_todoist(proposal, key)
        return self._prepare_remove_calendar(proposal, key)

    def reconcile_remove(self, proposal: Proposal, key: str) -> dict[str, Any] | None:
        if proposal.external_id is None:
            return None
        self.logger.event("INFO", self.service, "reconcile_remove_started", call_id=key,
                          external_id=proposal.external_id)
        if self.service == "todoist":
            return self._reconcile_remove_todoist(proposal, key)
        return self._reconcile_remove_calendar(proposal, key)

    def _create_prepared(self, proposal: Proposal, key: str, url: str,
                         body: dict[str, Any]) -> dict[str, Any]:
        started = time.perf_counter()
        try:
            response = uncertain_write(lambda: self._post(url, body, key))
        except Exception as exc:
            self.logger.event("ERROR", self.service, "create_failed", call_id=key, mail_id=proposal.source_mail_id,
                              proposal_id=proposal.id, error=exc, stacktrace=traceback.format_exc(),
                              duration_ms=round((time.perf_counter()-started)*1000, 3))
            raise
        model = TodoistTaskResponse if self.service == "todoist" else CalendarEventResponse
        try: result = model.model_validate(response.json())
        except (ValueError, ValidationError) as exc:
            raise ValueError(f"{self.service}: ungültige Antwort am Schlüsselpfad {validation_path(exc)}") from exc
        self.logger.event("INFO", self.service, "create_completed", call_id=key, mail_id=proposal.source_mail_id,
                          proposal_id=proposal.id, duration_ms=round((time.perf_counter()-started)*1000, 3),
                          status=response.status_code)
        self._read_cache.clear()
        return result.model_dump()

