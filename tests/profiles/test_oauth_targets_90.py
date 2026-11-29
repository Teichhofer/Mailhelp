"""Stable account identity, independent roles, explicit choices and untrusted provider data."""
import hashlib

import httpx
import pytest

from mailhelp.config import TargetSettings
from mailhelp.runtime.oauth_targets import _graph_choices, _read, inspect_targets
from tests.fakes.oauth_providers_90 import MAPPING, SOURCE, ProviderApi


def target(**changes):
    return TargetSettings(google_calendar="calendar-a", todoist_project="inbox", **changes)


@pytest.mark.parametrize("provider", ["google", "microsoft", "notion"])
def test_a_first_sign_in_chooses_only_a_unique_target_and_keeps_other_pending_roles(provider):
    api = ProviderApi()
    cfg = target(calendar_provider="outlook", task_provider="microsoft_todo") if provider == "microsoft" else target()
    result = inspect_targets(provider, "private-access", cfg, api.transport)
    assert result["identity"] == hashlib.sha256((provider + ":synthetic-account").encode()).hexdigest()
    assert result["patch"]["oauth_accounts"][provider] == result["identity"]
    assert result["needs_target"] == (provider == "notion")
    assert all(request.method == "GET" or request.url.path == "/v1/search" for request in api.requests)


def test_same_account_preserves_the_valid_target_among_multiple_options_but_another_account_does_not():
    api = ProviderApi()
    api.calendars.append({"id": "second", "summary": "Zweiter", "accessRole": "writer"})
    cfg = target()
    first = inspect_targets("google", "private", cfg, api.transport)
    assert first["needs_target"] and "google_calendar" not in first["patch"]
    cfg = cfg.model_copy(update={"oauth_accounts": {"google": first["identity"]}})
    same = inspect_targets("google", "private", cfg, api.transport)
    assert not same["needs_target"] and same["patch"]["google_calendar"] == "calendar-a"
    api.identity = "another-account"
    different = inspect_targets("google", "private", cfg, api.transport)
    assert different["needs_target"]
    chosen = inspect_targets("google", "private", cfg, api.transport, {"google_calendar": "second"})
    assert chosen["patch"]["google_calendar"] == "second" and not chosen["needs_target"]
    with pytest.raises(ValueError, match="Ziel"):
        inspect_targets("google", "private", cfg, api.transport, {"google_calendar": "forged"})


def test_google_tasks_only_does_not_expand_into_calendar_access():
    api = ProviderApi()
    cfg = target(calendar_provider="caldav", caldav_calendar_url="https://dav.example.test/calendar",
                 task_provider="google_tasks", oauth_pending=["calendar"])
    result = inspect_targets("google", "private", cfg, api.transport, calendar_access=False)
    assert "calendar" not in result["choices"] and "calendar_provider" not in result["patch"]
    assert result["patch"]["google_tasks_list"] == "list-a"
    assert result["patch"]["oauth_pending"] == ["calendar"]
    assert not any("calendarList" in str(request.url) for request in api.requests)


def test_a_missing_microsoft_list_does_not_turn_a_valid_calendar_into_a_failed_login():
    api = ProviderApi()
    api.overrides["/v1.0/me/todo/lists"] = httpx.Response(403, json={})
    cfg = target(calendar_provider="outlook", task_provider="microsoft_todo")
    result = inspect_targets("microsoft", "private", cfg, api.transport)
    assert result["patch"]["outlook_calendar"] == "calendar-a"
    assert result["patch"]["oauth_pending"] == ["tasks"]
    api.overrides["/v1.0/me/todo/lists"] = httpx.Response(500)
    with pytest.raises(httpx.HTTPStatusError):
        inspect_targets("microsoft", "private", cfg, api.transport)
    assert inspect_targets("microsoft", "private", target(), api.transport)["choices"] == {}


def test_notion_mapping_is_checked_separately_and_preserved_only_for_the_same_account():
    api = ProviderApi()
    first = inspect_targets("notion", "private", target(), api.transport)
    assert first["needs_target"] and first["patch"]["notion_data_source_id"] == SOURCE
    cfg = TargetSettings.model_validate({**target().model_dump(), **first["patch"]})
    selected = inspect_targets("notion", "private", cfg, api.transport,
                              {"notion_properties": MAPPING.model_dump()})
    assert not selected["needs_target"]
    cfg = TargetSettings.model_validate({**cfg.model_dump(), **selected["patch"]})
    assert not inspect_targets("notion", "private", cfg, api.transport)["needs_target"]
    api.identity = "different-workspace-bot"
    assert inspect_targets("notion", "private", cfg, api.transport)["needs_target"]


@pytest.mark.parametrize("body", [{}, {"sub": 1}, {"sub": ""}, {"sub": "x" * 501}])
def test_missing_or_malformed_account_identity_never_activates_an_access(body):
    api = ProviderApi()
    api.overrides["/v1/userinfo"] = httpx.Response(200, json=body)
    with pytest.raises(ValueError, match="Kontokennung"):
        inspect_targets("google", "private", target(), api.transport)


@pytest.mark.parametrize("body", [[], None, "text"])
def test_non_object_provider_answers_are_refused(body):
    with httpx.Client(transport=httpx.MockTransport(lambda request: httpx.Response(200, json=body))) as client:
        with pytest.raises(ValueError, match="Antwort"):
            _read(client, "https://example.test/read")


def test_oversized_answers_are_refused():
    with httpx.Client(transport=httpx.MockTransport(lambda request: httpx.Response(200, content=b" " * 1_000_001))) as client:
        with pytest.raises(ValueError, match="groß"):
            _read(client, "https://example.test/read")


@pytest.mark.parametrize("next_page", ["https://evil.example.test/steal", "https://graph.microsoft.com/v1.0/me/calendars"])
def test_graph_pagination_cannot_escape_the_provider_or_loop(next_page):
    with httpx.Client(transport=httpx.MockTransport(lambda request: httpx.Response(200, json={
            "value": [], "@odata.nextLink": next_page}))) as client:
        with pytest.raises(ValueError, match="Folgeseite"):
            _graph_choices(client, "/me/calendars")


def test_graph_pagination_is_complete_bounded_and_filters_non_writable_calendars():
    count = [0]

    def page(request):
        count[0] += 1
        return httpx.Response(200, json={"value": [{"id": str(count[0]), "name": "Name", "canEdit": False}],
            "@odata.nextLink": "https://graph.microsoft.com/v1.0/me/calendars?page=" + str(count[0])})

    with httpx.Client(transport=httpx.MockTransport(page)) as client:
        with pytest.raises(ValueError, match="unvollständig"):
            _graph_choices(client, "/me/calendars")
    assert count == [20]
    with httpx.Client(transport=httpx.MockTransport(lambda request: httpx.Response(200, json={
            "value": [{"id": "", "name": "Name"}]}))) as client:
        with pytest.raises(ValueError, match="Zielliste"):
            _graph_choices(client, "/me/calendars")
