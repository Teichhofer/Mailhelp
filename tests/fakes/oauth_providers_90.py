"""Read-only synthetic Google, Graph and Notion APIs for account/target activation tests."""
from __future__ import annotations

import httpx

from mailhelp.config import NotionProperties
from mailhelp.external.oauth import CALENDAR_LIST_SCOPE, CALENDAR_SCOPES, TASKS_SCOPE

SOURCE = "0" * 32
MAPPING = NotionProperties(title="t", description="d", due="f", source="u", operation_key="k")
SCHEMA = {"id": SOURCE, "properties": {
    "Titel": {"id": "t", "name": "Titel", "type": "title"},
    "Text": {"id": "d", "name": "Text", "type": "rich_text"},
    "Frist": {"id": "f", "name": "Frist", "type": "date"},
    "Link": {"id": "u", "name": "Link", "type": "url"},
    "Schlüssel": {"id": "k", "name": "Schlüssel", "type": "rich_text"}}}


class ProviderApi:
    def __init__(self):
        self.requests, self.overrides = [], {}
        self.identity = "synthetic-account"
        self.calendars = [{"id": "calendar-a", "summary": "Kalender A", "accessRole": "owner"}]
        self.graph_calendars = [{"id": "calendar-a", "name": "Kalender A", "canEdit": True}]
        self.lists = [{"id": "list-a", "displayName": "Liste A"}]
        self.sources = [{"id": SOURCE, "title": [{"plain_text": "Aufgaben"}]}]

    def __call__(self, request):
        self.requests.append(request)
        path = request.url.path
        if path in self.overrides:
            result = self.overrides[path]
            return result(request) if callable(result) else result
        if request.url.host == "openidconnect.googleapis.com":
            return httpx.Response(200, json={"sub": self.identity})
        if request.url.host == "graph.microsoft.com":
            if path == "/v1.0/me":
                return httpx.Response(200, json={"id": self.identity})
            return httpx.Response(200, json={"value": self.graph_calendars if path.endswith("calendars") else self.lists})
        if path.endswith("/calendarList"):
            return httpx.Response(200, json={"items": self.calendars})
        if request.url.host == "tasks.googleapis.com":
            return httpx.Response(200, json={"items": [{"id": "list-a", "title": "Liste A"}]})
        if path == "/v1/users/me":
            return httpx.Response(200, json={"id": self.identity})
        if path == "/v1/search":
            return httpx.Response(200, json={"results": self.sources, "has_more": False})
        if path.startswith("/v1/data_sources/"):
            return httpx.Response(200, json=SCHEMA)
        if path.endswith("/devicecode"):
            return httpx.Response(200, json={"device_code": "private-device", "user_code": "CODE-9000",
                "verification_uri": "https://microsoft.com/devicelogin", "expires_in": 600, "interval": 1})
        if path.endswith("/token"):
            scopes = ("Calendars.ReadWrite Tasks.ReadWrite User.Read" if "microsoft" in str(request.url) else
                      " ".join((*CALENDAR_SCOPES, CALENDAR_LIST_SCOPE, TASKS_SCOPE, "openid")))
            return httpx.Response(200, json={"access_token": "private-access", "refresh_token": "private-refresh",
                                           "token_type": "Bearer", "expires_in": 3600, "scope": scopes})
        assert request.method == "GET", "activation must never write to an external calendar/task service"
        return httpx.Response(200, json={"id": "calendar-a"})

    @property
    def transport(self):
        return httpx.MockTransport(self)
