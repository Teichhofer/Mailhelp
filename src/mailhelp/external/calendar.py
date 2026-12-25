"""Calendar lookup, duplicate matching, merge payloads and event updates."""
from __future__ import annotations

import re
from datetime import UTC, date, datetime
from functools import partial
from typing import Any
from urllib.parse import quote

import httpx
from pydantic import ValidationError

from ..domain.conference import assess, normalized, with_link
from ..domain.proposal import CalendarSupplement, Proposal, ProposalKind
from ..llm.adapter import PermanentError, UncertainWriteError, uncertain_write
from .calendar_matching import (
    CANCELLED as CANCELLED,
)
from .calendar_matching import (
    CalendarEventRead as CalendarEventRead,
)
from .calendar_matching import (
    CalendarMatchingMixin,
)
from .calendar_matching import (
    CalendarResource as CalendarResource,
)
from .calendar_matching import (
    _now as _now,
)
from .calendar_matching import (
    _point as _point,
)
from .calendar_matching import (
    _raise as _raise,
)
from .contracts import (
    CalendarEventResponse,
    CalendarListResponse,
    CalendarOverlapEvent,
    EntryModifiedError,
    PreparedWrite,
    validation_path,
)
from .reminders import reminder_fact_from_google
from .verification import EntryRead, compare, event_facts


class CalendarOperations(CalendarMatchingMixin):
    calendar_reminder_enabled: bool = True
    calendar_reminder_minutes: int = 5

    def _reconcile_calendar(self, key: str) -> dict[str, Any] | None:
        query = {"privateExtendedProperty": f"mailhelp_key={key}"}
        response = self.policy.run(lambda: self._get(f"/calendars/{self.target}/events", query))
        try: items = CalendarListResponse.model_validate(response.json()).items
        except (ValueError, ValidationError) as exc:
            raise ValueError("Google Calendar events: ungültige Antwort am Schlüsselpfad "
                             f"{validation_path(exc)}") from exc
        return items[0].model_dump() if items else None

    def _prepare_remove_calendar(self, proposal: Proposal, key: str) -> PreparedWrite:
        if proposal.external_id is None:
            raise ValueError("Vorschlag hat keine externe ID")
        event_id = proposal.external_id
        existing = self.existing_event(event_id)
        if existing is None:
            return PreparedWrite(lambda: {"id": event_id, "operation": "already_removed"},
                                 requires_write=False, expected=CANCELLED, kind="remove")
        expected = self._calendar_expected(proposal, key)
        if expected is not None:
            # 9.12.2: the reminder is recomputed from today's rules and settings, so an entry created earlier with
            # another reminder is not a changed one; title, times, place and text decide.
            expected.pop("reminder", None)
            actual = self._read_calendar(event_id)
            if actual is not None:
                diffs = compare(expected, actual.facts)
                if diffs:
                    raise EntryModifiedError(
                        f"{self.label}: Termin wurde beim Anbieter geändert; nicht entfernt.",
                        differences=diffs,
                        link=existing.htmlLink,
                    )
        body: dict[str, Any] = {"status": "cancelled", "extendedProperties": {"private": {"mailhelp_key": key}}}

        def remove_op() -> dict[str, Any]:
            result = self._update_calendar_event(event_id, body, key, proposal)
            return {**result, "operation": "removed"}

        return PreparedWrite(remove_op, expected=CANCELLED, kind="remove")

    def _reconcile_remove_calendar(self, proposal: Proposal, key: str) -> dict[str, Any] | None:
        if proposal.external_id is None:
            return None
        existing = self.existing_event(proposal.external_id)
        if existing is None:
            return {"id": proposal.external_id, "operation": "removed"}
        return None


    def _prepare_calendar(self, proposal: Proposal, key: str) -> PreparedWrite:
        if proposal.kind != ProposalKind.EVENT: raise ValueError("Kalender akzeptiert nur Termine")
        if proposal.target_event_id is not None:
            return self._prepare_target(proposal, key, proposal.target_event_id)
        duplicate = (None if proposal.explicit_duplicate_create_confirmed_version == proposal.version
                     else self._matching_calendar_event(proposal))
        if duplicate is not None:
            existing, decision = duplicate
            changes, interval = self.time_changes(proposal, existing)
            if decision.missing_fields or changes:
                body = self._calendar_merge_body(proposal, key, existing, decision)
                if changes:
                    # The user confirmed exactly these times; the existing
                    # event takes them over and records what changed when.
                    body.update(interval)
                    note = (f"[Mailhelp {_now(self.calendar_timezone):%d.%m.%Y %H:%M}] "
                            f"Zeit aktualisiert: {'; '.join(changes)} "
                            f"(bestätigte Vorschlagsversion {proposal.version}).")
                    base = body.get("description", existing.description)
                    body["description"] = f"{base}\n\n{note}" if base else note
                return PreparedWrite(lambda: self._update_calendar_event(
                    existing.id, body, key, proposal, changes),
                    expected=self._existing_expected(existing, body), kind="append")
            return PreparedWrite(lambda: {"id": existing.id, "htmlLink": existing.htmlLink,
                    "operation": "duplicate_skipped"}, requires_write=False,
                    expected=self._existing_expected(existing, {}), kind="duplicate")
        body = self._calendar_event_body(proposal, key)
        return PreparedWrite(lambda: self._insert_calendar_event(proposal, key, body),
                             expected=self._event_expected(proposal, body))

    def _calendar_expected(self, proposal: Proposal, key: str) -> dict[str, Any] | None:
        """The facts of a plain new event; a change or cancellation has none here."""
        if proposal.kind != ProposalKind.EVENT or proposal.target_event_id is not None:
            return None
        return self._event_expected(proposal, self._calendar_event_body(proposal, key))

    def _event_expected(self, proposal: Proposal, body: dict[str, Any]) -> dict[str, Any]:
        reminder = reminder_fact_from_google(body.get("reminders"))
        return event_facts(body["summary"], body["description"], proposal.start, proposal.end, proposal.all_day,
                           body.get("location"), self.target, reminder=reminder)

    def _calendar_account(self) -> str:
        """The calendar's own id; for ``primary`` that is the account, never the alias."""
        response = self._get(f"/calendars/{self.target}", {})
        try: return CalendarResource.model_validate(response.json()).id
        except (ValueError, ValidationError) as exc:
            raise ValueError("Google Calendar: ungültige Antwort am Schlüsselpfad "
                             f"{validation_path(exc)}") from exc

    def _read_calendar(self, external_id: str) -> EntryRead | None:
        """A fresh read by id in the bound calendar; cancelled or gone counts only there."""
        url = f"/calendars/{self.target}/events/{quote(external_id, safe='')}"
        self.logger.event("DEBUG", self.service, "http_request", method="GET", url=url)
        response = self.client.get(url, headers=self._auth_headers())
        if response.status_code in {404, 410}:
            self.check_access()
            return None
        self._raise_for_status(response)
        try:
            data = response.json()
            if isinstance(data, dict) and data.get("status") == "cancelled":
                return None
            event = CalendarEventRead.model_validate(data)
        except (ValueError, ValidationError) as exc:
            raise ValueError("Google Calendar events: ungültige Antwort am Schlüsselpfad "
                             f"{validation_path(exc)}") from exc
        all_day = "dateTime" not in event.start
        # 9.12.2: an all-day event has a reminder of its own as well.
        reminder = reminder_fact_from_google(event.reminders)
        facts = event_facts(event.summary, event.description, None, None, all_day, event.location, self.target,
                            reminder=reminder)
        return EntryRead({**facts, "start": _point(event.start), "end": _point(event.end)}, link=event.htmlLink)

    def _prepare_target(self, proposal: Proposal, key: str, event_id: str) -> PreparedWrite:
        """Change or cancel the confirmed existing entry (Planung 4.6, 17.5/17.6).

        The entry is read again before the write: its title and description stay the
        user's, only the confirmed times and place change, and a note records what
        changed. A deleted entry is never recreated by a change.
        """
        try:
            existing = self.existing_event(event_id)
        except PermanentError as exc:
            # Like any refused change (series, unreadable entry) this ends as a failed write.
            return PreparedWrite(partial(_raise, exc))
        if existing is None and proposal.is_cancellation:
            # Already deleted or cancelled (by hand or by an earlier, unclear attempt): done, no second write.
            return PreparedWrite(lambda: {"id": event_id, "operation": "already_cancelled"}, requires_write=False,
                                 expected=CANCELLED, kind="cancel")
        if existing is None:
            # A change never recreates an entry the user deleted.
            return PreparedWrite(partial(_raise, PermanentError(
                f"{self.label}: Der zugeordnete Termin existiert nicht mehr; bitte erneut prüfen")))
        supplement = None if proposal.is_cancellation else proposal.calendar_supplement
        if supplement is not None:
            try:
                state = self._supplement_state(proposal, supplement, existing, event_id)
            except PermanentError as exc:
                # Like a deleted target: the confirmed version fails and is checked again, never overwritten.
                return PreparedWrite(partial(_raise, exc))
            if state == "present" and not proposal.time_changes:
                # The confirmed link is there already (added by hand or by an earlier unclear write).
                self.logger.event("INFO", self.service, "video_link_already_present", call_id=key,
                                  proposal_id=proposal.id, existing_event_id=event_id)
                return PreparedWrite(lambda: {"id": event_id, "htmlLink": existing.htmlLink,
                                              "operation": "supplement_present"},
                                     requires_write=False, expected=self._existing_expected(existing, {}),
                                     kind="update")
        if proposal.is_cancellation:
            # Only the status changes; Outlook deletes, Google and CalDAV mark it cancelled.
            body: dict[str, Any] = {"status": "cancelled", "extendedProperties": {"private": {"mailhelp_key": key}}}
            operation = "event_cancelled"
            expected = CANCELLED
        else:
            body, operation = self._change_body(proposal, key, existing), "event_changed"
            expected = self._existing_expected(existing, body)
        changes = proposal.time_changes

        def change() -> dict[str, Any]:
            if (self.service == "google_calendar" and existing._revision and not proposal.is_cancellation
                    and event_id == existing.id):
                return self._tracked_change(existing, body, key)
            result = self._update_calendar_event(event_id, body, key, proposal, changes)
            return {**result, "operation": operation}

        return PreparedWrite(change, expected=expected,
                             kind="cancel" if proposal.is_cancellation else "update")

    def _tracked_change(self, event: CalendarOverlapEvent, body: dict[str, Any], key: str) -> dict[str, Any]:
        response = uncertain_write(lambda: self.conditional_change(event.id, event._revision, body, key))
        try:
            data = response.json()
            result = CalendarEventResponse.model_validate(data).model_dump()
        except ValueError as exc:
            raise UncertainWriteError("Google Calendar: Änderung nicht bestätigt") from exc
        before = {field: getattr(event, field) for field in ("start", "end", "location", "description")
                  if field in body}
        if result["id"] == event.id and re.fullmatch(r'"[!#-~]+"', str(data.get("etag"))):
            result["_correction"] = dict(before=before, after={k: body[k] for k in before}, etag=data["etag"])
        return {**result, "operation": "event_changed"}

    def conditional_change(self, uid: str, tag: str, body: dict[str, Any], key: str) -> httpx.Response:
        url = f"/calendars/{self.target}/events/{quote(uid, safe='')}"
        if not re.fullmatch(r'"[!#-~]+"', tag):
            raise PermanentError("Google Calendar: ungültige Terminfassung")
        headers = {**self._auth_headers(), "If-Match": tag, "X-Request-Id": key}
        response = self.client.patch(url, json=body, headers=headers)
        self._raise_for_status(response)
        self._read_cache.clear()
        return response

    def change_state(self, uid: str) -> tuple[str, str, dict[str, Any]]:
        url = f"/calendars/{self.target}/events/{quote(uid, safe='')}"
        data = self._get(url, {}).json()
        if data["id"] != uid or data.get("status") == "cancelled":
            raise ValueError("Termin nicht mehr vorhanden")
        return data["etag"], data.get("extendedProperties", {}).get("private", {}).get("mailhelp_key", ""), data

    def _existing_expected(self, existing: CalendarOverlapEvent, body: dict[str, Any]) -> dict[str, Any]:
        """The existing entry with exactly the confirmed changes; its own title always stays."""
        start, end = body.get("start", existing.start), body.get("end", existing.end)
        reminder = reminder_fact_from_google(body.get("reminders"))
        facts = event_facts(existing.summary, body.get("description", existing.description), None, None,
                            "dateTime" not in start, body.get("location", existing.location), self.target,
                            reminder=reminder)
        return {**facts, "start": _point(start), "end": _point(end)}

    def _supplement_state(self, proposal: Proposal, supplement: CalendarSupplement, existing: CalendarOverlapEvent,
                          event_id: str) -> str:
        """7.9: compare the confirmed supplement with the entry as it is right now.

        ``present`` ends without a write; ``open`` writes. A different link that appeared after the
        confirmation, or a supplement bound to another entry, is refused instead of overwritten.
        """
        if supplement.target_event_id != event_id:
            raise PermanentError(f"{self.label}: Ergänzung gehört zu einem anderen Termin; bitte erneut prüfen")
        found = assess(supplement.proposed, [existing.description, existing.location], existing.conference_links)
        if found.state == "same":
            return "present"
        if found.state == "conflict" and (supplement.previous is None
                                          or normalized(supplement.previous) != found.previous):
            self.logger.event("WARNING", self.service, "video_link_conflict_at_write", proposal_id=proposal.id,
                              existing_event_id=event_id)
            raise PermanentError(
                f"{self.label}: Der Termin hat inzwischen einen anderen Videolink; bitte erneut prüfen")
        return "open"

    def _change_body(self, proposal: Proposal, key: str, existing: CalendarOverlapEvent) -> dict[str, Any]:
        # Revalidate at the external trust boundary, as for a new event.
        validated = Proposal.model_validate(proposal.model_dump())
        supplement = validated.calendar_supplement
        stamp = f"[Mailhelp {_now(self.calendar_timezone):%d.%m.%Y %H:%M}]"
        if supplement is not None and not validated.time_changes:
            # 7.9: a pure supplement writes only the description: times, title, place stay untouched.
            note = (f"{stamp} Videolink {'ersetzt' if supplement.operation == 'replace' else 'ergänzt'} "
                    f"(bestätigte Vorschlagsversion {validated.version}).")
            description = with_link(existing.description, supplement.proposed, supplement.previous)
            return {"description": f"{description}\n\n{note}",
                    "extendedProperties": {"private": {"mailhelp_key": key}}}
        interval = self._all_day_interval(validated) if validated.all_day else self._timed_interval(validated)
        what = "; ".join(validated.time_changes) or "Angaben bestätigt"
        note = f"{stamp} Termin geändert: {what} (bestätigte Vorschlagsversion {validated.version})."
        description = (existing.description if supplement is None
                       else with_link(existing.description, supplement.proposed, supplement.previous))
        body: dict[str, Any] = {
            **interval, "description": f"{description}\n\n{note}" if description else note,
            "extendedProperties": {"private": {"mailhelp_key": key}}}
        if validated.location is not None:
            body["location"] = validated.location
        # 9.12.2: a change keeps the reminders the entry has; none is added a second time.
        return body

    def _insert_calendar_event(self, proposal: Proposal, key: str, body: dict[str, Any]) -> dict[str, Any]:
        """Create a new event from the provider-neutral body (Google format)."""
        return self._create_prepared(proposal, key, f"/calendars/{self.target}/events", body)

    def fetch_events_in_window(
        self, start: datetime | date, end: datetime | date, *, strict: bool = False
    ) -> list[CalendarOverlapEvent]:
        """Fetch existing Google Calendar events in the given window with caching and fallback."""
        if self.role != "calendar":
            return []
        if isinstance(start, date) and not isinstance(start, datetime):
            time_min = datetime.combine(start, datetime.min.time(), UTC).isoformat()
        else:
            time_min = start.isoformat()
        if isinstance(end, date) and not isinstance(end, datetime):
            time_max = datetime.combine(end, datetime.min.time(), UTC).isoformat()
        else:
            time_max = end.isoformat()

        cache_key = (self.service, self.target, time_min, time_max)
        cached = None if strict else self._get_cached(cache_key)
        if cached is not None:
            return cached

        if strict:
            # 10.6.1: a malformed page or a repeated page token is an error here, never a complete answer.
            found = list(self._calendar_candidates(time_min, time_max))
            self._set_cached(cache_key, found)
            return found

        params = {
            "timeMin": time_min,
            "timeMax": time_max,
            "singleEvents": "true",
            "maxResults": "50",
        }
        events: list[CalendarOverlapEvent] = []
        seen_tokens: set[str] = set()
        try:
            while True:
                response = self.policy.run(lambda: self._get(
                    f"/calendars/{self.target}/events", params
                ))
                page = response.json()
                raw_items = page.get("items", [])
                if not isinstance(raw_items, list):
                    break
                items = [CalendarOverlapEvent.model_validate(item) for item in raw_items]
                events.extend(items)
                next_token = page.get("nextPageToken")
                if next_token is None or not isinstance(next_token, str) or next_token in seen_tokens:
                    break
                seen_tokens.add(next_token)
                params["pageToken"] = next_token
            self._set_cached(cache_key, events)
            return events
        except Exception as exc:
            self.logger.event("WARNING", self.service, "fetch_events_failed", error=str(exc))
            return []


    def existing_event(self, event_id: str) -> CalendarOverlapEvent | None:
        """The event as it is now; ``None`` once it is deleted or cancelled (4.6).

        Google keeps a cancelled event readable by id with ``status: cancelled`` and
        answers 404 or 410 for one that is gone.
        """
        url = f"/calendars/{self.target}/events/{quote(event_id, safe='')}"

        def read() -> httpx.Response | None:
            self.logger.event("DEBUG", self.service, "http_request", method="GET", url=url)
            response = self.client.get(url, headers=self._auth_headers())
            if response.status_code in {404, 410}:
                return None
            self._raise_for_status(response)
            return response

        response = self.policy.run(read)
        if response is None:
            return None
        try:
            data = response.json()
            event = CalendarOverlapEvent.model_validate(data)
            event._revision = str(data.get("etag") or "")
        except (ValueError, ValidationError) as exc:
            raise ValueError("Google Calendar events: ungültige Antwort am Schlüsselpfad "
                             f"{validation_path(exc)}") from exc
        return None if data.get("status") == "cancelled" else event

