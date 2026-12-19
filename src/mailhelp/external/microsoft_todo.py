"""Microsoft To Do writer over Microsoft Graph (Planung 9.1)."""
from __future__ import annotations

from datetime import UTC, datetime
from typing import Any
from urllib.parse import quote

from pydantic import ValidationError

from ..domain.proposal import Proposal, ProposalKind
from ..llm.adapter import uncertain_write
from .contracts import (
    CalendarAccessError,
    PreparedWrite,
    Rights,
    TodoistTaskResponse,
    validation_path,
)
from .provider import ProviderWriter
from .subtasks import flat_text
from .verification import EntryRead, task_facts

GRAPH = "https://graph.microsoft.com/v1.0"
LOGIN = "https://login.microsoftonline.com"
SCOPES = "offline_access Calendars.ReadWrite Tasks.ReadWrite"
# Named MAPI property that carries the idempotency key on every Outlook event.
KEY_PROPERTY = "String {6b1c9a0e-4f43-4c9a-9d55-6d61696c6865} Name mailhelpKey"
_EVENT_FIELDS = ("id,subject,body,location,start,end,isAllDay,isCancelled,webLink,onlineMeeting,"
                 "isReminderOn,reminderMinutesBeforeStart")
DEVICE_GRANT = "urn:ietf:params:oauth:grant-type:device_code"


from .microsoft_graph import GraphResource, GraphTask, _todo_day


class MicrosoftTodo(GraphResource, ProviderWriter):
    """Tasks in a Microsoft To Do list; ``default`` is the built-in list „Aufgaben“."""

    service, label, role = "microsoft_todo", "Microsoft To Do", "tasks"
    _list_id: str | None = None

    def _list(self) -> str:
        if self.target != "default":
            return self.target
        if self._list_id is None:
            for item in self._pages("/me/todo/lists"):
                if item.get("wellknownListName") == "defaultList" and isinstance(item.get("id"), str):
                    self._list_id = item["id"]
                    break
            else:
                raise CalendarAccessError(f"{self.label}: Standardliste nicht gefunden")
        return self._list_id

    def _tasks(self) -> str:
        return f"/me/todo/lists/{quote(self._list(), safe='')}/tasks"

    def check_access(self) -> None:
        self.policy.run(lambda: self._send("GET", f"/me/todo/lists/{quote(self._list(), safe='')}"))

    def check_target(self) -> Rights:
        """9.9.1: an own list is writable; for a list shared with this account Microsoft names no right."""
        response = self.policy.run(lambda: self._send("GET", f"/me/todo/lists/{quote(self._list(), safe='')}"))
        try:
            body = response.json()
        except ValueError:
            return "unchecked"
        return "writable" if isinstance(body, dict) and body.get("isOwner") is True else "unchecked"

    def _task(self, item: dict[str, Any]) -> GraphTask:
        try:
            return GraphTask.model_validate(item)
        except ValidationError as exc:
            raise ValueError(f"{self.label}: ungültige Antwort am Schlüsselpfad {validation_path(exc)}") from exc

    def reconcile(self, key: str) -> dict[str, Any] | None:
        self.logger.event("INFO", self.service, "reconcile_started", call_id=key)
        for item in self._pages(self._tasks(), {"$expand": "linkedResources", "$top": "100"}):
            task = self._task(item)
            text = str((task.body or {}).get("content") or "")
            if f"[{key}]" in text or any(link.get("externalId") == key for link in task.linkedResources):
                return {"id": task.id}
        return None

    def _prepare(self, proposal: Proposal, key: str) -> PreparedWrite:
        if proposal.kind != ProposalKind.TASK:
            raise ValueError(f"{self.label} akzeptiert nur Aufgaben")
        payload: dict[str, Any] = {
            "title": proposal.title,
            "body": {"contentType": "text", "content": f"{flat_text(proposal)}\n\n[{key}]".strip()},
            "linkedResources": [{"applicationName": "Mailhelp", "displayName": "Mailhelp", "externalId": key}]}
        if isinstance(proposal.due, datetime):
            payload["dueDateTime"] = {"dateTime": proposal.due.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S"),
                                      "timeZone": "UTC"}
        elif proposal.due is not None:
            payload["dueDateTime"] = {"dateTime": f"{proposal.due}T00:00:00", "timeZone": "UTC"}
        tasks = self._tasks()
        return PreparedWrite(lambda: self._logged(proposal, key, lambda: {"id": self._task(uncertain_write(
            lambda: self._send("POST", tasks, body=payload, key=key)).json()).id}),
            expected=self.expected_facts(proposal, key))

    def expected_facts(self, proposal: Proposal, key: str) -> dict[str, Any] | None:
        if proposal.kind != ProposalKind.TASK:
            return None
        return task_facts(proposal.title, f"{flat_text(proposal)}\n\n[{key}]".strip(), _todo_day(proposal.due),
                          self.target)

    def read_entry(self, external_id: str) -> EntryRead | None:
        """5.2: the task read freshly in the bound list; a completed task still exists."""
        item = self._read_by_id(f"{self._tasks()}/{quote(external_id, safe='')}")
        if item is None:
            return None
        task = self._task(item)
        due = (task.dueDateTime or {}).get("dateTime")
        facts = task_facts(task.title, str((task.body or {}).get("content") or ""), None, self.target)
        return EntryRead({**facts, "due": None if not due else due[:10]}, completed=task.status == "completed")

    def fetch_active_tasks(self, *, strict: bool = False) -> list[TodoistTaskResponse]:
        cache_key = (self.service, self.target, "tasks")
        cached = None if strict else self._get_cached(cache_key)
        if cached is not None:
            return cached
        try:
            tasks = [TodoistTaskResponse(id=task.id, content=task.title[:500],
                                         description=str((task.body or {}).get("content") or "")[:4000])
                     for task in map(self._task, self._pages(self._tasks(), {"$filter": "status ne 'completed'",
                                                                             "$top": "100"}))]
        except Exception as exc:
            self.logger.event("WARNING", self.service, "fetch_tasks_failed", error=str(exc))
            if strict:
                raise
            return []
        self._set_cached(cache_key, tasks)
        return tasks
