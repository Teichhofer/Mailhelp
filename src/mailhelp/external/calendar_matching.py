"""Calendar duplicate matching, merge payloads and interval helpers (Planung 9.1)."""
from __future__ import annotations

from collections.abc import Iterator
from datetime import UTC, date, datetime, timedelta
from typing import TYPE_CHECKING, Any
from zoneinfo import ZoneInfo

from pydantic import Field, ValidationError

from ..domain.conference import with_link
from ..domain.event_titles import titles_related
from ..domain.extraction import CalendarDuplicateDecision
from ..domain.proposal import Proposal
from ..llm.adapter import uncertain_write
from .contracts import (
    MATCHER_EXCLUDED,
    CalendarEventResponse,
    CalendarOverlapEvent,
    IntegrationModel,
    WindowRead,
    validation_path,
)
from .reminders import for_new_entry, plan_payload
from .transport import HttpTransport


class CalendarEventRead(IntegrationModel):
    """One event as read for verification; unknown fields are ignored."""

    id: str = Field(min_length=1)
    summary: str = ""
    description: str = ""
    location: str | None = None
    htmlLink: str | None = None
    start: dict[str, str]
    end: dict[str, str]
    reminders: dict[str, Any] | None = None


class CalendarResource(IntegrationModel):
    id: str = Field(min_length=1)


def _point(raw: dict[str, str]) -> str | None:
    return raw.get("dateTime") or raw.get("date")


# 5.2: after a cancellation the entry must no longer be active at the bound target.
CANCELLED: dict[str, Any] = {"kind": "event", "status": "cancelled"}


def _raise(error: Exception) -> dict[str, Any]:
    """A prepared write whose outcome is already known to be a refusal."""
    raise error


def _now(configured_timezone: str | None) -> datetime:
    """Current local time for change notes; separate so tests can fix it."""
    return datetime.now(ZoneInfo(configured_timezone or "UTC"))




class CalendarMatchingMixin(HttpTransport):
    """Lookup, duplicate matching, merge payload and interval building for calendar writers."""

    calendar_reminder_enabled: bool
    calendar_reminder_minutes: int

    if TYPE_CHECKING:
        def fetch_events_in_window(
            self, start: datetime | date, end: datetime | date, *, strict: bool = False,
        ) -> list[CalendarOverlapEvent]: ...

    def _fetch_candidate_window(self, start: datetime | date, end: datetime | date, *,
                                strict: bool = False) -> list[CalendarOverlapEvent]:
        def moment(value: datetime | date) -> str:
            if not isinstance(value, datetime):
                value = datetime.combine(value, datetime.min.time(), UTC)
            return value.isoformat()

        lower, upper = moment(start), moment(end)
        cache_key = (self.service, self.target, lower, upper)
        cached = None if strict else self._get_cached(cache_key)
        if cached is not None:
            return cached
        try:
            events = list(self._calendar_candidates(lower, upper))
        except Exception as exc:
            if strict:
                raise
            self.logger.event("WARNING", self.service, "fetch_events_failed", error=str(exc))
            return []
        self._set_cached(cache_key, events)
        return events

    def search_events(self, title_query: str, start: datetime | date,
                      end: datetime | date) -> list[CalendarOverlapEvent]:
        """Events in the window whose title is related to the query (Planung 4.6, 17.1).

        Uses the provider's own window query (Google, CalDAV and Outlook alike) and
        filters the titles locally, so no search text leaves Mailhelp. Read errors
        propagate: a failed search must never look like "no existing event".
        """
        return [item for item in self.fetch_events_in_window(start, end, strict=True)
                if titles_related(title_query, item.summary)]

    def _matching_calendar_event(self, proposal: Proposal
                                 ) -> tuple[CalendarOverlapEvent, CalendarDuplicateDecision] | None:
        if self.role != "calendar" or self.calendar_matcher is None:
            return None
        assert proposal.start is not None and proposal.end is not None
        if proposal.all_day:
            time_min = datetime.combine(proposal.start, datetime.min.time(), UTC).isoformat()
            time_max = datetime.combine(proposal.end, datetime.min.time(), UTC).isoformat()
        else:
            assert isinstance(proposal.start, datetime) and isinstance(proposal.end, datetime)
            time_min, time_max = proposal.start.isoformat(), proposal.end.isoformat()
        for item in self._calendar_candidates(time_min, time_max):
            safe = item.model_dump(mode="json", exclude=set(MATCHER_EXCLUDED))
            _call_id, decision = self.calendar_matcher(proposal, safe)
            if decision.same_event:
                return item, decision
        return None

    def read_window(self, start: datetime, end: datetime) -> WindowRead:
        """10.6.1: every entry of the window, or what was read before the failure together with its reason.

        Always a fresh read. Unlike ``fetch_events_in_window`` a failure on a later page keeps the proven
        entries of the pages before it, and series carry their identity and original start.
        """
        events: dict[str, CalendarOverlapEvent] = {}
        busy_only = False
        try:
            for batch, restricted in self._window_batches(start.isoformat(), end.isoformat()):
                busy_only = busy_only or restricted
                events.update((event.id, event) for event in batch)
        except Exception as exc:
            return WindowRead(tuple(events.values()), exc, busy_only)
        return WindowRead(tuple(events.values()), busy_only=busy_only)

    def _calendar_candidates(self, time_min: str, time_max: str) -> Iterator[CalendarOverlapEvent]:
        """Existing events overlapping the interval, page by page; invalid answers raise."""
        for batch, _restricted in self._window_batches(time_min, time_max):
            yield from batch

    def _window_batches(self, time_min: str, time_max: str) -> Iterator[tuple[list[CalendarOverlapEvent], bool]]:
        """The entries of each page and whether the account sees only busy times."""
        params = {"timeMin": time_min, "timeMax": time_max, "singleEvents": "true",
                  "maxResults": "50"}
        seen_tokens: set[str] = set()
        while True:
            response = self.policy.run(lambda: self._get(
                f"/calendars/{self.target}/events", params,
            ))
            try:
                page = response.json()
                raw_items = page.get("items", [])
                if not isinstance(raw_items, list):
                    raise ValueError("items")
                # 10.6.1: a cancelled instance of a series may come without any times.
                items = [CalendarOverlapEvent.model_validate(item) for item in raw_items
                         if not (isinstance(item, dict) and item.get("status") == "cancelled")]
                next_token = page.get("nextPageToken")
                if next_token is not None:
                    if not isinstance(next_token, str) or not next_token or next_token in seen_tokens:
                        raise ValueError("nextPageToken")
                    seen_tokens.add(next_token)
            except (AttributeError, ValueError, ValidationError) as exc:
                raise ValueError("Google Calendar events: ungültige Antwort am Schlüsselpfad "
                                 f"{validation_path(exc)}") from exc
            yield items, page.get("accessRole") == "freeBusyReader"
            if next_token is None:
                return
            params["pageToken"] = next_token


    def _calendar_merge_body(self, proposal: Proposal, key: str,
                             existing: CalendarOverlapEvent,
                             decision: CalendarDuplicateDecision) -> dict[str, Any]:
        body: dict[str, Any] = {"extendedProperties": {"private": {"mailhelp_key": key}}}
        if "description" in decision.missing_fields and proposal.description:
            body["description"] = (f"{existing.description}\n\n{proposal.description}"
                                   if existing.description else proposal.description)
        if "location" in decision.missing_fields and proposal.location and not existing.location:
            body["location"] = proposal.location
        if "video_link" in decision.missing_fields and proposal.video_link is not None:
            # 7.9: the same marked, deduplicated section as the confirmed supplement of a change.
            body["description"] = with_link(body.get("description", existing.description), str(proposal.video_link))
        return body


    def time_changes(self, proposal: Proposal,
                     existing: CalendarOverlapEvent) -> tuple[list[str], dict[str, Any]]:
        """Compare start and end deterministically; the LLM only decides identity."""
        validated = Proposal.model_validate(proposal.model_dump())
        interval = (self._all_day_interval(validated) if validated.all_day
                    else self._timed_interval(validated))
        zone = ZoneInfo(self.calendar_timezone or "UTC")

        def parse(raw: dict[str, str]) -> date | datetime | None:
            if "dateTime" in raw:
                return datetime.fromisoformat(raw["dateTime"])
            return date.fromisoformat(raw["date"]) if "date" in raw else None

        def display(value: date | datetime, end: bool) -> str:
            if isinstance(value, datetime):
                return f"{value.astimezone(zone):%d.%m.%Y %H:%M} Uhr"
            # Google stores the exclusive day after an all-day event.
            return f"{value - timedelta(days=1) if end else value:%d.%m.%Y}"

        changes = []
        for label, old_raw, new in (("Beginn", existing.start, validated.start),
                                    ("Ende", existing.end, validated.end)):
            old = parse(old_raw)
            # An unknown existing time cannot be compared and is left alone.
            assert new is not None  # a validated event always has start and end
            if old is not None and not (type(old) is type(new) and old == new):
                changes.append(f"{label} {display(old, label == 'Ende')} → "
                               f"{display(new, label == 'Ende')}")
        return changes, interval


    def _update_calendar_event(self, existing_id: str, body: dict[str, Any], key: str,
                               proposal: Proposal,
                               time_changes: list[str] | None = None) -> dict[str, Any]:
        url = f"/calendars/{self.target}/events/{existing_id}"
        response = uncertain_write(lambda: self._patch(url, body, key))
        try:
            result = CalendarEventResponse.model_validate(response.json()).model_dump()
        except (ValueError, ValidationError) as exc:
            raise ValueError(f"google_calendar: ungültige Antwort am Schlüsselpfad {validation_path(exc)}") from exc
        self.logger.event("INFO", self.service, "duplicate_updated", call_id=key,
                          mail_id=proposal.source_mail_id, proposal_id=proposal.id,
                          existing_event_id=existing_id, time_changed=bool(time_changes))
        self._read_cache.clear()
        return {**result, "operation": "duplicate_updated", "time_changes": time_changes or []}


    def _calendar_event_body(self, proposal: Proposal, key: str) -> dict[str, Any]:
        # Revalidate at the external trust boundary; model_copy() can otherwise
        # construct an inconsistent proposal without running model validators.
        validated = Proposal.model_validate(proposal.model_dump())
        interval = self._all_day_interval(validated) if validated.all_day else self._timed_interval(validated)
        description = validated.description
        if validated.default_duration_minutes is not None:
            description += f"\n\nEndzeit angenommen: Standarddauer {validated.default_duration_minutes} Minuten."
        if validated.video_link is not None:
            video_section = f"[Mailhelp-Videolink]\n{validated.video_link}"
            description = f"{description}\n\n{video_section}" if description else video_section
        body = {"summary": validated.title, "description": description, **interval,
                "extendedProperties": {"private": {"mailhelp_key": key}}}
        if validated.location is not None:
            body["location"] = validated.location
        # 9.12.2: the user's choice or the suggestion by kind of event; all-day events too. The body always makes
        # a new entry, also for a confirmed change whose entry is gone (explicit_create_fallback_confirmed).
        body["reminders"] = plan_payload(for_new_entry(validated, self.calendar_reminder_enabled,
                                                       self.calendar_reminder_minutes))
        return body


    @staticmethod
    def _all_day_interval(proposal: Proposal) -> dict[str, Any]:
        # Google interprets end.date as exclusive: a one-day event therefore
        # has end equal to the calendar day after start.
        assert proposal.start is not None and proposal.end is not None  # validated before the write
        return {"start": {"date": proposal.start.isoformat()}, "end": {"date": proposal.end.isoformat()}}


    def _timed_interval(self, proposal: Proposal) -> dict[str, Any]:
        # dateTime already identifies the instant through its mandatory UTC
        # offset.  Supplying the configured calendar zone as well could make a
        # different zone appear authoritative and reinterpret the wall time.
        assert proposal.start is not None and proposal.end is not None  # validated before the write
        return {
            "start": {"dateTime": proposal.start.isoformat()},
            "end": {"dateTime": proposal.end.isoformat()},
        }

