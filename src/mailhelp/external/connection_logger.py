"""Tag OAuth outcomes with the actual profile and credential generation, including token-cache events."""
from __future__ import annotations

from typing import Any

from ..config import MailboxSettings, TargetSettings
from ..logging import EventLogger


class ConnectionLogger:
    def __getattr__(self, name: str) -> Any:
        return getattr(self.logger, name)

    def __init__(self, logger: EventLogger, target: TargetSettings, profile: int) -> None:
        self.logger, self.target, self.profile = logger, target, profile
        services = []
        if target.uses_google:
            services += ["google_oauth"]
            services += ["google_calendar"] if target.calendar_provider == "google" else []
            services += ["google_tasks"] if target.task_provider == "google_tasks" else []
        if target.uses_microsoft:
            services += ["microsoft_oauth"]
            services += ["outlook_calendar"] if target.calendar_provider == "outlook" else []
            services += ["microsoft_todo"] if target.task_provider == "microsoft_todo" else []
        if target.task_provider == "notion":
            services += ["notion_oauth", "notion"]
        for service in services:
            self.event("INFO", service, "binding_selected")

    def event(self, level: str, module: str, event: str, **context: Any) -> None:
        provider = {"google_oauth": "google", "google_calendar": "google", "google_tasks": "google",
                    "microsoft_oauth": "microsoft", "outlook_calendar": "microsoft", "microsoft_todo": "microsoft",
                    "notion_oauth": "notion", "notion": "notion"}.get(module, "")
        generation = (getattr(self.target, provider + "_connection", "") or self.target.oauth_grants.get(provider, ""))
        extra = {"binding_generation": generation, "profile": self.profile} if generation else {}
        self.logger.event(level, module, event, **{**context, **extra})


class ActivationLogger:
    """New adapters are checked before installation; their probes must not announce an active runtime."""

    def __init__(self, logger: EventLogger) -> None:
        self.logger, self.active = logger, False

    def __getattr__(self, name: str) -> Any:
        return getattr(self.logger, name)

    def event(self, level: str, module: str, event: str, **context: Any) -> None:
        if self.active:
            self.logger.event(level, module, event, **context)


class MailboxConnectionLogger:
    def __init__(self, logger: EventLogger, mailbox: MailboxSettings, account: str) -> None:
        self.logger, self.mailbox, self.account = logger, mailbox, account
        if mailbox.oauth_connection:
            self.event("INFO", "imap", "binding_selected")

    def __getattr__(self, name: str) -> Any:
        return getattr(self.logger, name)

    def event(self, level: str, module: str, event: str, **context: Any) -> None:
        extra = ({"binding_generation": self.mailbox.oauth_connection, "account_id": self.account,
                  "mailbox": self.mailbox.id} if self.mailbox.oauth_connection else {})
        self.logger.event(level, module, event, **{**context, **extra})
