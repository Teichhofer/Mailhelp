"""Read-only account and target validation. Display names never establish account identity."""
from __future__ import annotations

import hashlib
import json
from typing import Any
from urllib.parse import urlsplit

import httpx

from ..config import NotionProperties, TargetSettings
from ..config.target_settings import NOTION_REQUIRED
from ..external.notion import VERSION, check_mapping
from .google_calendars import listed_targets
from .notion_sources import data_sources, schema

GRAPH = "https://graph.microsoft.com/v1.0"


def _read(client: httpx.Client, url: str) -> dict[str, Any]:
    response = client.get(url)
    response.raise_for_status()
    if len(response.content) > 1_000_000:
        raise ValueError("Antwort zu groß")
    try:
        result = response.json()
    except ValueError:
        raise ValueError("Ungültige Antwort") from None
    if not isinstance(result, dict):
        raise ValueError("Ungültige Antwort")
    return result


def _graph_choices(client: httpx.Client, path: str) -> list[tuple[str, str]]:
    url, seen, choices = GRAPH + path, set[str](), list[tuple[str, str]]()
    for _ in range(20):
        if url in seen or not url.startswith(GRAPH + "/") or urlsplit(url).netloc != "graph.microsoft.com":
            raise ValueError("Ungültige Folgeseite")
        seen.add(url)
        body = _read(client, url)
        for item in body["value"]:
            identity, name = item["id"], item.get("name", item.get("displayName"))
            if not isinstance(identity, str) or not identity or not isinstance(name, str):
                raise ValueError("Ungültige Zielliste")
            if item.get("canEdit", True):
                choices.append((identity, name))
        url = body.get("@odata.nextLink", "")
        if not url:
            return choices
    raise ValueError("Zielliste unvollständig")


def inspect_targets(provider: str, token: str, current: TargetSettings,
                    transport: httpx.BaseTransport | None = None,
                    selected: dict[str, Any] | None = None, *, calendar_access: bool = True) -> dict[str, Any]:
    """Return public, verified account metadata and the roles still waiting for a choice."""
    selected = selected or {}
    headers = {"Authorization": "Bearer " + token, "Notion-Version": VERSION}
    with httpx.Client(transport=transport, timeout=15, trust_env=False, follow_redirects=False,
                      headers=headers) as client:
        identity_url = {"google": "https://openidconnect.googleapis.com/v1/userinfo",
                        "microsoft": GRAPH + "/me?$select=id", "notion": "https://api.notion.com/v1/users/me"}[provider]
        identity = _read(client, identity_url).get("sub" if provider == "google" else "id")
        if not isinstance(identity, str) or not 1 <= len(identity) <= 500:
            raise ValueError("Kontokennung fehlt")
        digest = hashlib.sha256((provider + ":" + identity).encode()).hexdigest()
        same = current.oauth_accounts.get(provider) == digest
        choices = _choices(provider, token, current, client, transport, calendar_access)
        patch: dict[str, Any] = {"oauth_accounts": {**current.oauth_accounts, provider: digest}}
        pending: list[str] = [role for role in current.oauth_pending if role not in choices]
        for role, (field, values) in choices.items():
            chosen = selected.get(field, "")
            if chosen and chosen not in dict(values):
                raise ValueError("Ziel nicht verfügbar")
            if not chosen and same and getattr(current, field) in dict(values):
                chosen = getattr(current, field)
            if not chosen and len(values) == 1:
                chosen = values[0][0]
            if chosen:
                patch[field] = chosen
            else:
                pending.append(role)
        if provider == "google" and "calendar" in choices:
            patch["calendar_provider"] = "google"
        if provider == "notion":
            patch["task_provider"] = "notion"
            _notion_mapping(patch, current, same, token, transport, pending, selected)
        patch["oauth_pending"] = sorted(set(pending))
        material = {"account": digest, "calendar": patch.get("calendar_provider", current.calendar_provider),
                    "tasks": patch.get("task_provider", current.task_provider), "purpose": provider,
                    "notion_properties": patch.get("notion_properties", current.notion_properties.model_dump()),
                    "notion_open_status": patch.get("notion_open_status", current.notion_open_status)}
        binding = hashlib.sha256(json.dumps(material, sort_keys=True).encode()).hexdigest()
        patch["oauth_bindings"] = {**current.oauth_bindings, provider: binding}
        return {"patch": patch, "choices": choices, "identity": digest, "needs_target": bool(pending)}


def _choices(provider: str, token: str, current: TargetSettings, client: httpx.Client,
             transport: httpx.BaseTransport | None, calendar_access: bool
             ) -> dict[str, tuple[str, list[tuple[str, str]]]]:
    if provider == "google":
        result = {"calendar": ("google_calendar", listed_targets(token, transport))} if calendar_access else {}
        if current.task_provider == "google_tasks":
            result["tasks"] = ("google_tasks_list", listed_targets(token, transport, tasks=True))
        return result
    if provider == "notion":
        return {"tasks": ("notion_data_source_id", data_sources(token, transport))}
    result = {}
    roles = (("calendar", "outlook_calendar", "/me/calendars", current.calendar_provider == "outlook"),
             ("tasks", "microsoft_todo_list", "/me/todo/lists", current.task_provider == "microsoft_todo"))
    for role, field, path, enabled in roles:
        if enabled:
            try:
                result[role] = (field, _graph_choices(client, path))
            except httpx.HTTPStatusError as error:
                if error.response.status_code not in {403, 404}:
                    raise
                result[role] = (field, [])
    return result


def _notion_mapping(patch: dict[str, Any], current: TargetSettings, same: bool, token: str,
                    transport: httpx.BaseTransport | None, pending: list[str], selected: dict[str, Any]) -> None:
    source = patch.get("notion_data_source_id", "")
    properties = NotionProperties.model_validate(selected.get("notion_properties", {}))
    if source and all(getattr(properties, field) for field in NOTION_REQUIRED):
        open_status = selected.get("notion_open_status", "")
        done_statuses = selected.get("notion_done_statuses", [])
        check_mapping(schema(token, source, transport), properties, open_status, frozenset(done_statuses))
        patch.update(notion_properties=properties.model_dump(), notion_open_status=open_status,
                     notion_done_statuses=done_statuses)
    elif (same and source == current.notion_data_source_id
          and all(getattr(current.notion_properties, field) for field in NOTION_REQUIRED)):
        check_mapping(schema(token, source, transport), current.notion_properties, current.notion_open_status,
                      frozenset(current.notion_done_statuses))
    else:
        patch.update(notion_properties={}, notion_open_status="", notion_done_statuses=[])
        pending.append("tasks")
