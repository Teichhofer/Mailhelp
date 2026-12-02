"""Provider choice: configuration, secrets, writer factory and Microsoft sign-in (Planung 2.3, 3.4/4.6/7)."""
import sys

import httpx
import pytest
from pydantic import SecretStr, ValidationError

from mailhelp import cli
from mailhelp.config import Secrets, TargetSettings, load_all, provider_secret_names
from mailhelp.external.caldav import AppleReminders, CalDavCalendar, CalDavTasks
from mailhelp.external.contracts import OAuthTokenError
from mailhelp.external.google_tasks import GoogleTasks
from mailhelp.external.http_writer import HttpWriter
from mailhelp.external.microsoft import MicrosoftTodo, MicrosoftTokenProvider, OutlookCalendar
from mailhelp.external.notion import NotionTasks
from mailhelp.external.notion_oauth import NotionTokenProvider
from mailhelp.external.oauth import google_scopes
from mailhelp.external.providers import Writers, build_writers, provider_services
from mailhelp.external.roles import CALENDAR_SLOT, TASK_SLOT, slot
from tests.fakes.shared_application import settings
from tests.fakes.shared_core import shipped_configuration

DAV = "https://dav.example.test/calendars/anna/"
SECRETS = Secrets(imap={1: {"username": "u", "password": "p"}}, openrouter_api_key="o", todoist_token="t",
                  google_oauth_client_id="gi", google_oauth_client_secret="gs", google_oauth_refresh_token="gr",
                  caldav_username="anna", caldav_password="app", microsoft_client_id="mi")


def configured(tmp_path, **targets):
    cfg = settings(tmp_path)
    data = {**cfg.targets.model_dump(), **targets}
    cfg.targets = TargetSettings.model_validate(data)
    return cfg


def test_google_and_todoist_remain_the_default(tmp_path):
    cfg = configured(tmp_path)
    assert (cfg.targets.calendar_provider, cfg.targets.task_provider) == ("google", "todoist")
    assert (cfg.targets.calendar_target, cfg.targets.task_target) == ("c", "p")
    built = build_writers(cfg, SECRETS, tmp_path)
    assert isinstance(built.calendar, HttpWriter) and built.calendar.service == "google_calendar"
    assert isinstance(built.tasks, HttpWriter) and built.tasks.service == "todoist"
    assert built.slots == {TASK_SLOT: built.tasks, CALENDAR_SLOT: built.calendar}
    assert [slot(built.calendar), slot(built.tasks)] == [CALENDAR_SLOT, TASK_SLOT]
    assert (built.calendar.label, built.tasks.label) == ("Google Kalender", "Todoist")
    assert provider_services(cfg.targets) == ["Todoist", "Google Kalender", "Google-Anmeldung"]
    built.close()


def test_caldav_writers_share_the_app_password_and_respect_the_timeout_cap(tmp_path):
    cfg = configured(tmp_path, calendar_provider="caldav", task_provider="caldav", caldav_calendar_url=DAV + "p/",
                     caldav_task_url=DAV + "t/")
    policies = []
    built = build_writers(cfg, SECRETS, tmp_path, timeout_cap=5,
                          policy=lambda name: policies.append(name) or None)
    assert isinstance(built.calendar, CalDavCalendar) and isinstance(built.tasks, CalDavTasks)
    assert built.calendar.target == DAV + "p/" and built.tasks.target == DAV + "t/"
    assert built.calendar.client.timeout.read == 5 and built.calendar.client.auth is not None
    assert policies == ["caldav", "caldav"] and built.resources == []
    assert built.calendar.fetch_active_tasks() == []
    assert provider_services(cfg.targets) == ["CalDAV-Aufgaben", "CalDAV-Kalender"]
    built.close()


def test_microsoft_writers_share_one_token_provider(tmp_path):
    cfg = configured(tmp_path, calendar_provider="outlook", task_provider="microsoft_todo",
                     microsoft_tenant="organizations")
    built = build_writers(cfg, SECRETS, tmp_path)
    assert isinstance(built.calendar, OutlookCalendar) and isinstance(built.tasks, MicrosoftTodo)
    assert built.calendar.token is built.tasks.token and isinstance(built.resources[0], MicrosoftTokenProvider)
    assert str(built.resources[0]._client.base_url).startswith(
        "https://login.microsoftonline.com/organizations/oauth2/v2.0")
    assert (built.calendar.target, built.tasks.target) == ("default", "default")
    assert provider_services(cfg.targets) == ["Microsoft To Do", "Outlook-Kalender", "Microsoft-Anmeldung"]
    built.close()


def test_apple_reminders_with_google_calendar(tmp_path):
    url = "https://p52-caldav.icloud.com/123/calendars/erinnerungen/"
    cfg = configured(tmp_path, task_provider="apple_reminders", caldav_task_url=url)
    built = build_writers(cfg, SECRETS, tmp_path)
    assert isinstance(built.tasks, AppleReminders) and built.tasks.target == url == cfg.targets.task_target
    assert provider_services(cfg.targets) == ["Apple Erinnerungen", "Google Kalender", "Google-Anmeldung"]
    built.close()


def test_google_tasks_and_the_google_calendar_share_one_sign_in(tmp_path):
    """7.2: one Google sign-in per profile; its rights decide what the profile can do."""
    cfg = configured(tmp_path, task_provider="google_tasks", google_tasks_list="L-7")
    policies = []
    built = build_writers(cfg, SECRETS, tmp_path, policy=lambda name: policies.append(name) or None)
    assert isinstance(built.tasks, GoogleTasks) and built.tasks.target == "L-7" == cfg.targets.task_target
    assert built.tasks.token is built.calendar._token_provider and built.resources == [built.tasks.token]
    assert policies == ["google_tasks", "google_calendar"]
    assert provider_services(cfg.targets) == ["Google Tasks", "Google Kalender", "Google-Anmeldung"]
    assert built.tasks.supports_remove is False and built.calendar.supports_remove is True
    assert str(built.tasks.zone) == cfg.timezone
    built.close()


def test_google_tasks_alone_needs_the_google_sign_in(tmp_path):
    cfg = configured(tmp_path, calendar_provider="caldav", caldav_calendar_url=DAV + "p/", task_provider="google_tasks")
    built = build_writers(cfg, SECRETS, tmp_path, timeout_cap=4)
    assert isinstance(built.tasks, GoogleTasks) and built.tasks.target == "@default"
    assert built.tasks.token._client.timeout.read == 4 and isinstance(built.calendar, CalDavCalendar)
    assert provider_services(cfg.targets) == ["Google Tasks", "CalDAV-Kalender", "Google-Anmeldung"]
    assert provider_secret_names(cfg.targets) == ["GOOGLE_OAUTH_CLIENT_ID", "GOOGLE_OAUTH_CLIENT_SECRET",
                                                  "GOOGLE_OAUTH_REFRESH_TOKEN", "CALDAV_USERNAME", "CALDAV_PASSWORD"]
    assert cfg.targets.uses_google and not configured(tmp_path, calendar_provider="outlook",
                                                      task_provider="microsoft_todo").targets.uses_google
    built.close()


@pytest.mark.parametrize(("calendar", "tasks", "expected"), [
    ("google", "todoist", "calendar.events calendar.calendars.readonly calendar.calendarlist.readonly"),
    ("google", "google_tasks", "calendar.events calendar.calendars.readonly calendar.calendarlist.readonly tasks"),
    ("caldav", "google_tasks", "tasks"),
    ("outlook", "microsoft_todo", ""),
])
def test_a_profile_asks_exactly_the_google_rights_it_uses(calendar, tasks, expected):
    targets = TargetSettings.model_validate({"todoist_project": "p", "google_calendar": "c",
                                             "caldav_calendar_url": DAV, "calendar_provider": calendar,
                                             "task_provider": tasks})
    prefix = "https://www.googleapis.com/auth/"
    assert google_scopes(targets) == " ".join(prefix + name for name in expected.split())
    assert "calendarlist" not in google_scopes(targets, calendar_list=False)


NOTION = {"task_provider": "notion", "notion_data_source_id": "1" * 32,
          "notion_properties": {"title": "title", "description": "d", "due": "f", "source": "u",
                                "operation_key": "k", "status": "s"},
          "notion_open_status": "o", "notion_done_statuses": ["x", "y"]}


def test_a_notion_data_source_with_its_own_token(tmp_path):
    """7.2: an internal connection needs only its token; no Google or Todoist secret."""
    cfg = configured(tmp_path, **NOTION)
    policies = []
    built = build_writers(cfg, SECRETS.model_copy(update={"notion_token": SecretStr("nt")}), tmp_path,
                          policy=lambda name: policies.append(name) or None)
    assert isinstance(built.tasks, NotionTasks) and built.tasks.target == "1" * 32 == cfg.targets.task_target
    assert built.tasks.token == "nt" and built.resources == [built.calendar._token_provider]
    assert (built.tasks.open_status, built.tasks.done_statuses) == ("o", frozenset({"x", "y"}))
    assert policies == ["notion", "google_calendar"]
    assert provider_services(cfg.targets)[0] == "Notion"
    # 7.2.5: either the internal token or an OAuth sign-in serves; the access check names what is missing.
    assert not any(name.startswith(("NOTION", "TODOIST")) for name in provider_secret_names(cfg.targets))
    built.close()


def test_a_public_notion_connection_uses_the_profile_grant(tmp_path):
    cfg = configured(tmp_path, **NOTION)
    secrets = SECRETS.model_copy(update={"notion_client_id": SecretStr("ci"), "notion_client_secret": SecretStr("cs")})
    built = build_writers(cfg, secrets, tmp_path, profile_id=3)
    assert isinstance(built.tasks.token, NotionTokenProvider) and built.tasks.token in built.resources
    assert built.tasks.token._tokens.path == tmp_path / "notion-token-3.json"
    built.close()


@pytest.mark.parametrize(("changes", "message"), [
    ({"notion_data_source_id": ""}, "notion_data_source_id"),
    ({"notion_properties": {"title": "t"}}, "description, due, source, operation_key"),
    ({"notion_open_status": ""}, "notion_open_status"),
    ({"notion_data_source_id": "kein-uuid"}, "notion_data_source_id"),
])
def test_incomplete_notion_targets_are_rejected(changes, message):
    with pytest.raises(ValidationError, match=message):
        TargetSettings.model_validate({"todoist_project": "p", "google_calendar": "c", **NOTION, **changes})


def test_notion_without_status_needs_no_status_option():
    values = {**NOTION, "notion_properties": {**NOTION["notion_properties"], "status": ""}, "notion_open_status": ""}
    dashed = "12345678-1234-1234-1234-123456789abc"
    assert TargetSettings.model_validate({"google_calendar": "c", **values,
                                          "notion_data_source_id": dashed}).task_target == dashed


def test_ms_todo_and_caldav_task_lists_offer_no_removal(tmp_path):
    """Regression 7.2: their remove raised NotImplementedError inside the command; now it is not offered."""
    built = build_writers(configured(tmp_path, calendar_provider="outlook", task_provider="microsoft_todo"),
                          SECRETS, tmp_path)
    assert built.tasks.supports_remove is False and built.calendar.supports_remove is True
    built.close()


def test_writers_close_every_resource():
    closed = []

    class Closing:
        def __init__(self, name):
            self.name = name

        def close(self):
            closed.append(self.name)

    Writers(Closing("calendar"), Closing("tasks"), [Closing("token")]).close()
    assert closed == ["tasks", "calendar", "token"]


@pytest.mark.parametrize(("changes", "message"), [
    ({"google_calendar": ""}, "google_calendar wird"),
    ({"todoist_project": ""}, "todoist_project wird"),
    ({"calendar_provider": "caldav"}, "caldav_calendar_url"),
    ({"calendar_provider": "caldav", "caldav_calendar_url": "http://dav.example.test/x/"}, "caldav_calendar_url"),
    ({"calendar_provider": "caldav", "caldav_calendar_url": "ftp://x/"}, "caldav_calendar_url"),
    ({"task_provider": "caldav", "caldav_task_url": "https://dav example/"}, "caldav_task_url"),
    ({"task_provider": "apple_reminders", "caldav_task_url": DAV}, "caldav.icloud.com"),
    ({"outlook_calendar": "a b"}, "outlook_calendar"),
    ({"microsoft_tenant": "../x"}, "microsoft_tenant"),
    ({"calendar_provider": "exchange"}, "calendar_provider")])
def test_invalid_targets_are_rejected(changes, message):
    with pytest.raises(ValidationError, match=message):
        TargetSettings.model_validate({"todoist_project": "p", "google_calendar": "c", **changes})


def test_local_plain_http_is_allowed_for_a_local_server():
    targets = TargetSettings.model_validate({"todoist_project": "p", "calendar_provider": "caldav",
                                             "caldav_calendar_url": "http://localhost:5232/anna/k/"})
    assert targets.calendar_target == "http://localhost:5232/anna/k/" and not targets.uses_microsoft
    assert TargetSettings.model_validate({"google_calendar": "c", "task_provider": "caldav",
                                          "caldav_task_url": "http://127.0.0.1/a/"}).uses_caldav


def test_secrets_are_required_only_for_configured_providers(tmp_path):
    env = shipped_configuration(tmp_path)
    assert load_all(tmp_path, env)[1].todoist_token.get_secret_value() == "secret"
    config = tmp_path / "config.yaml"
    text = config.read_text(encoding="utf-8")
    for old, new in (("calendar_provider: google", "calendar_provider: outlook"),
                     ("task_provider: todoist", "task_provider: caldav"),
                     ('caldav_task_url: ""', f"caldav_task_url: {DAV}")):
        assert old in text
        text = text.replace(old, new, 1)
    config.write_text(text, encoding="utf-8")
    without = {key: value for key, value in env.items() if not key.startswith(("GOOGLE", "TODOIST"))}
    with pytest.raises(ValueError, match="CALDAV_USERNAME, CALDAV_PASSWORD, MICROSOFT_CLIENT_ID"):
        load_all(tmp_path, without)
    complete = {**without, "CALDAV_USERNAME": "anna", "CALDAV_PASSWORD": "app", "MICROSOFT_CLIENT_ID": "mi",
                "MICROSOFT_REFRESH_TOKEN": "seed"}
    loaded = load_all(tmp_path, complete)[1]
    assert loaded.microsoft_refresh_token.get_secret_value() == "seed"
    assert loaded.microsoft_client_secret.get_secret_value() == "" and loaded.todoist_token.get_secret_value() == ""
    assert provider_secret_names(TargetSettings(todoist_project="p", google_calendar="c")) == [
        "TODOIST_TOKEN", "GOOGLE_OAUTH_CLIENT_ID",
        "GOOGLE_OAUTH_CLIENT_SECRET", "GOOGLE_OAUTH_REFRESH_TOKEN"]


def test_target_writer_default_create_runs_the_prepared_write(tmp_path):
    from tests.fakes.shared_write_improvements import event
    cfg = configured(tmp_path, calendar_provider="caldav", caldav_calendar_url=DAV)
    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(201)

    built = build_writers(cfg, SECRETS, tmp_path, transport=httpx.MockTransport(handler))
    result = built.calendar.create(event(status="confirmed", target=DAV), "mailhelp:" + "a" * 24 + ":p1:v1")
    assert result["id"].startswith(DAV + "mailhelp-") and requests[-1].method == "PUT"
    built.close()


def run_cli(monkeypatch, tmp_path, secrets):
    loaded = (settings(tmp_path), secrets, [], [], None, "f")
    monkeypatch.setattr(cli, "load_all", lambda directory: loaded)
    monkeypatch.setattr(cli, "build_application", lambda *args, **kwargs: pytest.fail("no application"))
    monkeypatch.setattr(sys, "argv", ["mailhelp", "--microsoft-login", "--config-directory", str(tmp_path)])
    return cli.main()


def test_cli_microsoft_login(monkeypatch, tmp_path, capsys):
    assert run_cli(monkeypatch, tmp_path, Secrets(imap={1: {"username": "u", "password": "p"}},
                                                  openrouter_api_key="o")) == 1
    assert "MICROSOFT_CLIENT_ID fehlt" in capsys.readouterr().err
    logins = []

    def device_login(self, show):
        logins.append(self._tokens.path)
        self._tokens.save("synthetic-new-refresh")
        show("Öffne https://microsoft.com/devicelogin und gib den Code X ein.")

    monkeypatch.setattr(MicrosoftTokenProvider, "device_login", device_login)
    monkeypatch.setattr("mailhelp.cli.submit_oauth", lambda *a, **kw:
        __import__("mailhelp.runtime.oauth_cli", fromlist=["CliActivationResult"]).CliActivationResult("active", False))
    assert run_cli(monkeypatch, tmp_path, SECRETS) == 0
    assert len(logins) == 1 and logins[0].parent == tmp_path / ".oauth-grants"
    assert "Code X" in capsys.readouterr().out

    def refused(self, show):
        raise OAuthTokenError("Microsoft-Anmeldung nicht abgeschlossen")

    monkeypatch.setattr(MicrosoftTokenProvider, "device_login", refused)
    assert run_cli(monkeypatch, tmp_path, SECRETS) == 1
    assert "FEHLER: Microsoft-Anmeldung nicht abgeschlossen" in capsys.readouterr().err


def test_hosted_google_tasks_get_their_own_token_purpose(tmp_path):
    """9.3.8: with the central sign-in, Google Tasks asks the service for a Tasks token of the same access."""
    from mailhelp.external.hosted_oauth import HostedTokenProvider
    from tests.fakes.hosted_google import settings as hosted
    cfg = configured(tmp_path, task_provider="google_tasks", google_tasks_list="L-7", google_connection="c" * 32)
    cfg.hosted_auth = hosted()
    built = build_writers(cfg, SECRETS, tmp_path, transport=httpx.MockTransport(lambda _request: httpx.Response(500)))
    assert isinstance(built.tasks, GoogleTasks) and isinstance(built.tasks.token, HostedTokenProvider)
    assert (built.tasks.token.purpose, built.tasks.token.connection) == ("google_tasks", "c" * 32)
    assert built.calendar._token_provider.purpose == "calendar"
    assert built.tasks.token in built.resources and built.calendar._token_provider in built.resources
    built.close()
