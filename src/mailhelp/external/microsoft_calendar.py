"""Outlook Calendar writer over Microsoft Graph (Planung 9.1)."""
from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, date, datetime
from functools import partial
from typing import Any
from urllib.parse import quote

import httpx
from pydantic import ValidationError

from ..domain.proposal import Proposal
from ..llm.adapter import RetryPolicy, uncertain_write
from ..logging import EventLogger
from .calendar import CalendarOperations
from .contracts import (
    AccessTokenProvider,
    CalendarOverlapEvent,
    PreparedWrite,
    Rights,
    read_only,
    validation_path,
)
from .provider import ProviderWriter
from .reminders import reminder_fact_from_microsoft
from .verification import EntryRead, event_facts

GRAPH = "https://graph.microsoft.com/v1.0"
LOGIN = "https://login.microsoftonline.com"
SCOPES = "offline_access Calendars.ReadWrite Tasks.ReadWrite"
# Named MAPI property that carries the idempotency key on every Outlook event.
KEY_PROPERTY = "String {6b1c9a0e-4f43-4c9a-9d55-6d61696c6865} Name mailhelpKey"
_EVENT_FIELDS = ("id,subject,body,location,start,end,isAllDay,isCancelled,webLink,onlineMeeting,"
                 "isReminderOn,reminderMinutesBeforeStart,sensitivity,isOrganizer,attendees,organizer")
_SERIES_FIELDS = _EVENT_FIELDS + ",iCalUId,seriesMasterId,originalStart"
DEVICE_GRANT = "urn:ietf:params:oauth:grant-type:device_code"


from .microsoft_graph import GraphEvent, GraphResource


def _graph_time(value: dict[str, str]) -> tuple[dict[str, str], bool]:
    """A neutral boundary as Graph dateTimeTimeZone (UTC) and whether it is a whole day."""
    if "dateTime" in value:
        moment = datetime.fromisoformat(value["dateTime"]).astimezone(UTC)
        return {"dateTime": moment.strftime("%Y-%m-%dT%H:%M:%S"), "timeZone": "UTC"}, False
    return {"dateTime": f"{date.fromisoformat(value['date'])}T00:00:00", "timeZone": "UTC"}, True


def _addresses(event: GraphEvent) -> list[str]:
    """9.12.1: the e-mail addresses of organizer and attendees; entries without one are skipped."""
    people = [*(event.attendees or []), event.organizer or {}]
    found = []
    for person in people:
        address = person.get("emailAddress") if isinstance(person, dict) else None
        value = address.get("address") if isinstance(address, dict) else None
        if isinstance(value, str):
            found.append(value)
    return found


def _neutral_time(value: dict[str, str], all_day: bool) -> dict[str, str]:
    """Graph answers in UTC (Prefer header); whole days become ``{"date": …}``."""
    if all_day:
        return {"date": value["dateTime"][:10]}
    moment = datetime.fromisoformat(value["dateTime"][:19]).replace(tzinfo=UTC)
    return {"dateTime": moment.isoformat()}


class OutlookCalendar(GraphResource, ProviderWriter, CalendarOperations):
    """Events in an Outlook / Microsoft 365 calendar."""

    service, label, role = "outlook_calendar", "Outlook-Kalender", "calendar"

    def __init__(self, token: AccessTokenProvider, target: str, timeout: float = 30,
                 transport: httpx.BaseTransport | None = None, policy: RetryPolicy | None = None,
                 logger: EventLogger | None = None, calendar_timezone: str = "UTC",
                 calendar_matcher: Any = None) -> None:
        super().__init__(token, target, timeout, transport, policy, logger)
        self.calendar_timezone = calendar_timezone
        self.calendar_matcher = calendar_matcher

    @property
    def _base(self) -> str:
        return "/me/calendar" if self.target == "default" else f"/me/calendars/{quote(self.target, safe='')}"

    def check_access(self) -> None:
        self.policy.run(lambda: self._send("GET", self._base))

    def check_target(self) -> Rights:
        """9.9.1: Microsoft names the right to write as ``canEdit`` of the calendar."""
        response = self.policy.run(lambda: self._send("GET", self._base))
        try:
            body = response.json()
        except ValueError:
            return "unchecked"
        can_edit = body.get("canEdit") if isinstance(body, dict) else None
        if can_edit is False:
            raise read_only(self.label, self.logger, self.service)
        return "writable" if can_edit is True else "unchecked"

    def reconcile(self, key: str) -> dict[str, Any] | None:
        self.logger.event("INFO", self.service, "reconcile_started", call_id=key)
        value = key.replace("'", "''")
        query = {"$filter": f"singleValueExtendedProperties/Any(ep: ep/id eq '{KEY_PROPERTY}' "
                            f"and ep/value eq '{value}')", "$select": "id,webLink"}
        for item in self._pages(f"{self._base}/events", query):
            return self._result(item)
        return None

    def _result(self, item: dict[str, Any]) -> dict[str, Any]:
        try:
            event = GraphEvent.model_validate({"start": {}, "end": {}, **item})
        except ValidationError as exc:
            raise ValueError(f"{self.label}: ungültige Antwort am Schlüsselpfad {validation_path(exc)}") from exc
        link = event.webLink if event.webLink and event.webLink.startswith("https://") else None
        return {"id": event.id, "htmlLink": link}

    def _prepare(self, proposal: Proposal, key: str) -> PreparedWrite:
        return self._prepare_calendar(proposal, key)

    def _graph_body(self, body: dict[str, Any], key: str) -> dict[str, Any]:
        result: dict[str, Any] = {"singleValueExtendedProperties": [{"id": KEY_PROPERTY, "value": key}]}
        if "summary" in body:
            result["subject"] = body["summary"]
        if body.get("description"):
            result["body"] = {"contentType": "text", "content": body["description"]}
        if body.get("location"):
            result["location"] = {"displayName": body["location"]}
        for name in ("start", "end"):
            if name in body:
                result[name], all_day = _graph_time(body[name])
                result["isAllDay"] = all_day
        if "reminders" in body:
            overrides = body["reminders"].get("overrides") or []
            if overrides:
                result["isReminderOn"] = True
                result["reminderMinutesBeforeStart"] = overrides[0]["minutes"]
            else:
                result["isReminderOn"] = False
        # 9.12.2: without reminders in the body (a change) the entry keeps its own.
        return result

    def _insert_calendar_event(self, proposal: Proposal, key: str, body: dict[str, Any]) -> dict[str, Any]:
        payload = {**self._graph_body(body, key), "transactionId": key[:255]}
        return self._logged(proposal, key, lambda: self._result(uncertain_write(
            lambda: self._send("POST", f"{self._base}/events", body=payload, key=key)).json()))

    def _update_calendar_event(self, existing_id: str, body: dict[str, Any], key: str, proposal: Proposal,
                               time_changes: list[str] | None = None) -> dict[str, Any]:
        url = f"{self._base}/events/{quote(existing_id, safe='')}"

        def change() -> dict[str, Any]:
            if body.get("status") == "cancelled":
                # Graph lets only the organizer "cancel"; deleting works for every own event.
                uncertain_write(lambda: self._send("DELETE", url, key=key))
                return {"id": existing_id, "operation": "duplicate_updated", "time_changes": time_changes or []}
            answer = uncertain_write(lambda: self._send("PATCH", url, body=self._graph_body(body, key), key=key))
            return {**self._result(answer.json()), "operation": "duplicate_updated",
                    "time_changes": time_changes or []}

        return self._logged(proposal, key, change, "duplicate_updated")

    def _overlap(self, item: dict[str, Any]) -> CalendarOverlapEvent | None:
        """A Graph event in the provider-neutral form; ``None`` for a cancelled one."""
        try:
            event = GraphEvent.model_validate(item)
            if event.isCancelled:
                return None
            return CalendarOverlapEvent.model_validate({
                "id": event.id, "summary": (event.subject or "")[:500],
                "description": str((event.body or {}).get("content") or "")[:4000],
                "location": str((event.location or {}).get("displayName") or "")[:1000] or None,
                "htmlLink": event.webLink if (event.webLink or "").startswith("https://") else None,
                "start": _neutral_time(event.start, event.isAllDay),
                "end": _neutral_time(event.end, event.isAllDay),
                "conference_links": [join] if isinstance(join := (event.onlineMeeting or {}).get("joinUrl"), str)
                else [],
                # 9.12.0: Outlook's "personal" is not hidden; "normal" is the default.
                "visibility": {"normal": "default"}.get(event.sensitivity or "", event.sensitivity),
                "own": event.isOrganizer, "attendees": _addresses(event)})
        except (ValidationError, ValueError, KeyError) as exc:
            raise ValueError(f"{self.label}: ungültige Antwort am Schlüsselpfad {exc}") from None

    def _window_batches(self, time_min: str, time_max: str) -> Iterator[tuple[list[CalendarOverlapEvent], bool]]:
        """10.6.1: the entries with their series identity; the duplicate check keeps reading without it."""
        params = {"startDateTime": time_min, "endDateTime": time_max, "$top": "50", "$select": _SERIES_FIELDS}
        for item in self._pages(f"{self._base}/calendarView", params):
            event = self._overlap(item)
            if event is None:
                continue
            raw = GraphEvent.model_validate(item)
            original = {"dateTime": raw.originalStart} if raw.seriesMasterId and raw.originalStart else None
            yield [event.model_copy(update={"uid": raw.iCalUId, "recurringEventId": raw.seriesMasterId,
                                            "originalStartTime": original})], False

    def _calendar_candidates(self, time_min: str, time_max: str) -> Iterator[CalendarOverlapEvent]:
        params = {"startDateTime": time_min, "endDateTime": time_max, "$top": "50", "$select": _EVENT_FIELDS}
        for item in self._pages(f"{self._base}/calendarView", params):
            event = self._overlap(item)
            if event is not None:
                yield event

    def expected_facts(self, proposal: Proposal, key: str) -> dict[str, Any] | None:
        return self._calendar_expected(proposal, key)

    def read_entry(self, external_id: str) -> EntryRead | None:
        """5.2: the event read freshly in the bound calendar; cancelled or deleted is not visible."""
        item = self._read_by_id(f"{self._base}/events/{quote(external_id, safe='')}", {"$select": _EVENT_FIELDS})
        event = None if item is None else self._overlap(item)
        if event is None:
            return None
        assert item is not None
        raw = GraphEvent.model_validate(item)
        all_day = "date" in event.start
        reminder = reminder_fact_from_microsoft(raw.isReminderOn, raw.reminderMinutesBeforeStart)
        facts = event_facts(event.summary, event.description, None, None, all_day,
                            event.location, self.target, reminder=reminder)
        return EntryRead({**facts, "start": event.start.get("dateTime") or event.start.get("date"),
                          "end": event.end.get("dateTime") or event.end.get("date")}, link=event.htmlLink)

    def existing_event(self, event_id: str) -> CalendarOverlapEvent | None:
        """The event as it is now; ``None`` once it is deleted or cancelled (4.6)."""
        url = f"{self._base}/events/{quote(event_id, safe='')}"
        response = self.policy.run(partial(self._send, "GET", url, params={"$select": _EVENT_FIELDS},
                                           allowed=frozenset({404, 410})))
        if response.status_code in {404, 410}:
            return None
        try:
            item = response.json()
        except ValueError as exc:
            raise ValueError(f"{self.label}: ungültige Antwort am Schlüsselpfad {exc}") from None
        return self._overlap(item)

    def fetch_events_in_window(self, start: datetime | date, end: datetime | date, *,
                               strict: bool = False) -> list[CalendarOverlapEvent]:
        return self._fetch_candidate_window(start, end, strict=strict)


