"""Construction of the configured calendar and task writers (Planung 2.3, 3.4)."""
from __future__ import annotations

from collections.abc import Callable
from contextlib import ExitStack
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx

from ..config import Secrets, Settings, TargetSettings
from ..llm.adapter import RetryPolicy
from ..logging import EventLogger, NullLogger
from .caldav import AppleReminders, CalDavCalendar, CalDavTasks
from .connection_logger import ConnectionLogger
from .contracts import TargetWriter
from .google_tasks import GoogleTasks
from .hosted_oauth import HostedAuthClient, HostedTokenProvider
from .http_writer import HttpWriter
from .microsoft import MicrosoftTodo, MicrosoftTokenProvider, OutlookCalendar, TokenFile
from .no_tasks import NoTasks
from .notion import NotionTasks
from .notion_oauth import NotionTokenFile, NotionTokenProvider, token_path
from .oauth import GoogleOAuthTokenProvider
from .oauth_grants import grant_path, load_grant
from .pending_target import PendingTarget
from .roles import CALENDAR_SLOT, TASK_SLOT

TOKEN_FILE = "microsoft-token.json"


@dataclass
class Writers:
    """Both writers plus the token providers they share; ``close`` releases everything."""

    calendar: TargetWriter
    tasks: TargetWriter
    resources: list[Any] = field(default_factory=list)

    @property
    def slots(self) -> dict[str, TargetWriter]:
        return {TASK_SLOT: self.tasks, CALENDAR_SLOT: self.calendar}

    def close(self) -> None:
        for item in (self.tasks, self.calendar, *self.resources):
            item.close()


CALENDAR_LABELS = {"google": "Google Kalender", "caldav": "CalDAV-Kalender", "outlook": "Outlook-Kalender"}
TASK_LABELS = {"todoist": "Todoist", "microsoft_todo": "Microsoft To Do", "caldav": "CalDAV-Aufgaben",
               "apple_reminders": "Apple Erinnerungen", "google_tasks": "Google Tasks", "notion": "Notion",
               "none": "Kein Aufgabendienst"}


def provider_services(targets: TargetSettings) -> list[str]:
    """Display names for the connection status: both targets and the sign-ins they need."""
    names = [TASK_LABELS[targets.task_provider]] if targets.has_tasks else []
    names += [CALENDAR_LABELS[targets.calendar_provider]]
    names += ["Google-Anmeldung"] if targets.uses_google else []
    names += ["Microsoft-Anmeldung"] if targets.uses_microsoft else []
    return names


def microsoft_tokens(settings: Settings, secrets: Secrets, base_directory: Path, timeout: float,
                     transport: httpx.BaseTransport | None = None,
                     logger: EventLogger | None = None, profile_id: int = 1) -> MicrosoftTokenProvider:
    provider = MicrosoftTokenProvider(
        secrets.microsoft_client_id.get_secret_value(), secrets.microsoft_client_secret.get_secret_value(),
        "" if "microsoft" in settings.targets.oauth_grants else secrets.microsoft_refresh_token.get_secret_value(),
        settings.targets.microsoft_tenant,
        TokenFile(grant_path(base_directory, settings.targets.oauth_grants["microsoft"])
                  if "microsoft" in settings.targets.oauth_grants else
                  base_directory / (TOKEN_FILE if profile_id == 1 else f"microsoft-token-{profile_id}.json")),
        timeout, transport, logger=logger)
    if "microsoft" in settings.targets.oauth_grants:
        provider.scope += " User.Read"
    return provider


def notion_tokens(settings: Settings, secrets: Secrets, base_directory: Path, timeout: float,
                  transport: httpx.BaseTransport | None, logger: EventLogger | None,
                  profile_id: int) -> str | NotionTokenProvider | HostedTokenProvider:
    if settings.targets.notion_connection:
        return HostedTokenProvider(HostedAuthClient(settings.hosted_auth, transport, timeout),
                                   settings.targets.notion_connection, logger, purpose="notion")
    generation = settings.targets.oauth_grants.get("notion")
    if generation:
        return NotionTokenProvider(secrets.notion_client_id.get_secret_value(),
            secrets.notion_client_secret.get_secret_value(), NotionTokenFile(grant_path(base_directory, generation)),
            timeout, transport, logger)
    token = secrets.notion_token.get_secret_value()
    if token:
        return token
    return NotionTokenProvider(secrets.notion_client_id.get_secret_value(),
                               secrets.notion_client_secret.get_secret_value(),
                               NotionTokenFile(token_path(base_directory, profile_id)), timeout,
                               transport, logger)


def google_tokens(settings: Settings, secrets: Secrets, timeout: float, transport: httpx.BaseTransport | None,
                  logger: EventLogger | None, base_directory: Path | None = None
                  ) -> GoogleOAuthTokenProvider | HostedTokenProvider | None:
    """The Google sign-in of a profile: hosted through Inboxstride (8.0), direct (7.2) or none."""
    targets = settings.targets
    if targets.google_connection:
        # The access is held by the central Inboxstride service; the instance has no Google secret.
        return HostedTokenProvider(HostedAuthClient(settings.hosted_auth, transport, timeout),
                                   targets.google_connection, logger)
    if targets.uses_google:
        # One sign-in for the calendar and Google Tasks of this profile (7.2).
        refresh = secrets.google_oauth_refresh_token.get_secret_value()
        if "google" in targets.oauth_grants:
            if base_directory is None:
                raise ValueError("Zugangsspeicher fehlt")
            refresh = load_grant(base_directory, targets.oauth_grants["google"])["refresh_token"]
        return GoogleOAuthTokenProvider(
            secrets.google_oauth_client_id.get_secret_value(), secrets.google_oauth_client_secret.get_secret_value(),
            refresh, timeout, transport, logger=logger)
    return None


def _google_tasks_token(settings: Settings, google: GoogleOAuthTokenProvider | HostedTokenProvider, timeout: float,
                        transport: httpx.BaseTransport | None, logger: EventLogger | None, resources: list[Any],
                        stack: ExitStack) -> GoogleOAuthTokenProvider | HostedTokenProvider:
    """9.3.8: hosted, the same central access with its own purpose – the service checks the granted Tasks scope."""
    if not settings.targets.google_connection:
        return google
    token = HostedTokenProvider(HostedAuthClient(settings.hosted_auth, transport, timeout),
                                settings.targets.google_connection, logger, purpose="google_tasks")
    resources.append(token)
    stack.callback(token.close)
    return token


def build_writers(settings: Settings, secrets: Secrets, base_directory: Path, *,
                  policy: Callable[[str], RetryPolicy] | None = None, logger: EventLogger | None = None,
                  calendar_matcher: Callable[..., Any] | None = None, timeout_cap: float | None = None,
                  transport: httpx.BaseTransport | None = None, profile_id: int = 1) -> Writers:
    """Create each adapter once; close partial constructions on any failure."""
    with ExitStack() as stack:
        logger = ConnectionLogger(logger or NullLogger(), settings.targets, profile_id)
        writers = _build_writers(settings, secrets, base_directory, policy=policy, logger=logger,
            calendar_matcher=calendar_matcher, timeout_cap=timeout_cap, transport=transport,
            profile_id=profile_id, stack=stack)
        stack.pop_all()
        return writers


def _build_writers(settings: Settings, secrets: Secrets, base_directory: Path, *,
                  policy: Callable[[str], RetryPolicy] | None = None, logger: EventLogger | None = None,
                  calendar_matcher: Callable[..., Any] | None = None, timeout_cap: float | None = None,
                  transport: httpx.BaseTransport | None = None, profile_id: int = 1, stack: ExitStack) -> Writers:
    """The writers of ``targets.calendar_provider`` and ``targets.task_provider``."""
    targets, resources = settings.targets, list[Any]()

    def timeout(name: str) -> float:
        value = getattr(settings.timeouts, name).timeout_seconds
        return value if timeout_cap is None else min(timeout_cap, value)

    def retry(name: str) -> RetryPolicy | None:
        return policy(name) if policy is not None else None

    caldav = (secrets.caldav_username.get_secret_value(), secrets.caldav_password.get_secret_value())
    microsoft: MicrosoftTokenProvider | HostedTokenProvider | None = None
    if targets.uses_microsoft:
        microsoft = (
            HostedTokenProvider(HostedAuthClient(settings.hosted_auth, transport, timeout("microsoft")),
                                targets.microsoft_connection, logger, purpose="microsoft_targets")
            if targets.microsoft_connection
            else microsoft_tokens(
                settings, secrets, base_directory, timeout("microsoft"), transport, logger, profile_id
            )
        )
        resources.append(microsoft)
        stack.callback(microsoft.close)

    google = google_tokens(settings, secrets, timeout("google_calendar" if targets.calendar_provider == "google"
                                                      else "google_tasks"), transport, logger, base_directory)
    if google is not None:
        resources.append(google)
        stack.callback(google.close)

    tasks: TargetWriter
    if not targets.has_tasks:
        tasks = NoTasks(profile_id)  # 9.10.4: nothing to sign in to or reach
    elif "tasks" in targets.oauth_pending:
        tasks = PendingTarget("tasks", targets.task_target, profile_id, targets.task_provider)
    elif targets.task_provider == "todoist":
        tasks = HttpWriter("todoist", secrets.todoist_token.get_secret_value(), targets.todoist_project,
                           timeout("todoist"), transport, policy=retry("todoist"), logger=logger)
    elif targets.task_provider == "microsoft_todo":
        assert microsoft is not None
        tasks = MicrosoftTodo(microsoft, targets.microsoft_todo_list, timeout("microsoft"), transport,
                              retry("microsoft"), logger)
    elif targets.task_provider == "google_tasks":
        assert google is not None
        access = _google_tasks_token(settings, google, timeout("google_tasks"), transport, logger, resources, stack)
        tasks = GoogleTasks(access, targets.google_tasks_list, timeout("google_tasks"), transport,
                            retry("google_tasks"), logger, settings.timezone)
    elif targets.task_provider == "notion":
        token = notion_tokens(settings, secrets, base_directory, timeout("notion"), transport, logger, profile_id)
        tasks = _notion_writer(targets, token, timeout("notion"), transport, retry("notion"), logger, resources, stack)
    else:
        kind = AppleReminders if targets.task_provider == "apple_reminders" else CalDavTasks
        tasks = kind(targets.caldav_task_url, *caldav, timeout("caldav"), transport, retry("caldav"), logger)

    stack.callback(tasks.close)
    calendar: TargetWriter
    if "calendar" in targets.oauth_pending:
        calendar = PendingTarget("calendar", targets.calendar_target, profile_id, targets.calendar_provider)
    elif targets.calendar_provider == "google":
        assert google is not None
        calendar = HttpWriter("google_calendar", google, targets.google_calendar, timeout("google_calendar"), transport,
                              policy=retry("google_calendar"), logger=logger, calendar_timezone=settings.timezone,
                              calendar_matcher=calendar_matcher)
    elif targets.calendar_provider == "outlook":
        assert microsoft is not None
        calendar = OutlookCalendar(microsoft, targets.outlook_calendar, timeout("microsoft"), transport,
                                   retry("microsoft"), logger, settings.timezone, calendar_matcher)
    else:
        calendar = CalDavCalendar(targets.caldav_calendar_url, *caldav, timeout("caldav"), transport,
                                  retry("caldav"), logger, settings.timezone, calendar_matcher)
    _bind_writers(targets, calendar, tasks, profile_id)
    stack.callback(calendar.close)
    return Writers(calendar, tasks, resources)


def _notion_writer(targets: TargetSettings, token: Any, timeout: float, transport: httpx.BaseTransport | None,
                   policy: RetryPolicy | None, logger: EventLogger | None, resources: list[Any],
                   stack: ExitStack) -> NotionTasks:
    """A Notion writer; a refreshing token source is closed with the other resources."""
    if not isinstance(token, str):
        resources.append(token)
        stack.callback(token.close)
    return NotionTasks(token, targets.notion_data_source_id, targets.notion_properties, targets.notion_open_status,
                       tuple(targets.notion_done_statuses), timeout, transport, policy, logger)


def _bind_writers(targets: TargetSettings, calendar: HttpWriter | OutlookCalendar | CalDavCalendar | PendingTarget,
                  tasks: TargetWriter, profile: int) -> None:
    calendar.binding, tasks.binding = targets.calendar_binding, targets.task_binding
    calendar.calendar_reminder_enabled = targets.calendar_reminder_enabled
    calendar.calendar_reminder_minutes = targets.calendar_reminder_minutes
    calendar.target_profile = tasks.target_profile = profile
