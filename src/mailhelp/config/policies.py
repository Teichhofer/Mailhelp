"""Pure configuration policy and profile-secret helpers (config layer, Planung 9.1)."""
from __future__ import annotations

import hashlib
from typing import TYPE_CHECKING, Any

from pydantic import SecretStr, ValidationError
from pydantic_core import InitErrorDetails

from .notifications import NotificationSettings, effective_profile
from .runtime_settings import RetentionPeriod
from .target_settings import EventDefaultsSettings, TargetSettings

if TYPE_CHECKING:
    from .models import Secrets, Settings

PROVIDER_FIELDS = (
    "todoist_token",
    "todoist_client_id",
    "todoist_client_secret",
    "google_oauth_client_id",
    "google_oauth_client_secret",
    "google_oauth_refresh_token",
    "caldav_username",
    "caldav_password",
    "microsoft_client_id",
    "microsoft_client_secret",
    "microsoft_refresh_token",
    "notion_token",
    "notion_client_id",
    "notion_client_secret",
)


def merge_policy(base: dict[str, Any], patch: dict[str, Any]) -> dict[str, Any]:
    result = dict(base)
    for key, value in patch.items():
        if value is not None:
            result[key] = merge_policy(result[key], value) if isinstance(value, dict) else value
    return result


def target_profiles(settings: Settings) -> dict[int, TargetSettings]:
    return {1: settings.targets, **{item.id: item for item in settings.target_profiles}}


def active_profiles(settings: Settings) -> dict[int, TargetSettings]:
    ids = {mailbox.target_profile for mailbox in settings.imap.enabled_mailboxes()}
    return {key: value for key, value in target_profiles(settings).items() if key in ids}


def effective_settings(settings: Settings, mailbox_id: int) -> Settings:
    mailbox = settings.imap.mailbox(mailbox_id)
    if mailbox is None:
        raise LookupError("Postfach nicht mehr konfiguriert")
    target = target_profiles(settings)[mailbox.target_profile]
    patch: dict[str, Any] = {
        "targets": TargetSettings.model_validate(target.model_dump(exclude={"id", "label"})),
        "notifications": effective_profile(settings),
    }
    for key in ("personal_info", "smart_reply", "auto_draft"):
        value = getattr(mailbox, key)
        if value is not None:
            patch[key] = value
    if mailbox.notifications is not None:
        patch["notifications"] = NotificationSettings.model_validate(
            merge_policy(effective_profile(settings).model_dump(), mailbox.notifications.model_dump(exclude_none=True))
        )
    if mailbox.event_defaults is not None:
        patch["event_defaults"] = EventDefaultsSettings.model_validate(
            merge_policy(settings.event_defaults.model_dump(), mailbox.event_defaults.model_dump(exclude_none=True))
        )
    if mailbox.retention is not None:
        patch["retention"] = settings.retention.model_copy(update={"full_mail_days": mailbox.retention.full_mail_days})
    return settings.model_copy(update=patch)


def _days(period: RetentionPeriod) -> float:
    if period == "disabled":
        return 0
    if period == "unlimited":
        return float("inf")
    return float(period)


def validate_policies(settings: Settings) -> None:
    ids = [item.id for item in settings.target_profiles]
    if len(ids) != len(set(ids)):
        raise ValueError("Zielprofilnummern dürfen nicht doppelt vorkommen")
    profiles = target_profiles(settings)
    for index, mailbox in enumerate(settings.imap.configured_mailboxes()):
        path = ("imap", "mailboxes", index)
        error = None
        key = "target_profile"
        if mailbox.target_profile not in profiles:
            error = "Zielprofil ist nicht konfiguriert"
        elif mailbox.retention is not None:
            local = mailbox.retention.full_mail_days
            global_period = settings.retention.full_mail_days
            if _days(local) > _days(global_period):
                error, key = "Aufbewahrung darf nur kürzer als global sein", "retention"
        if error is not None:
            raise ValidationError.from_exception_data(
                "Settings",
                [{"type": "value_error", "loc": (*path, key), "input": None, "ctx": {"error": ValueError(error)}}],
            )
        try:
            effective_settings(settings, mailbox.id)
        except ValidationError as exc:
            errors: list[InitErrorDetails] = [
                {
                    "type": item["type"],
                    "input": item.get("input"),
                    "ctx": item.get("ctx", {}),
                    "loc": (*path, "notifications", *item["loc"]),
                }
                for item in exc.errors(include_url=False)
            ]
            raise ValidationError.from_exception_data("Settings", errors) from exc


def account_id(host: str, port: int, username: str) -> str:
    """Return a stable, non-secret identifier for one configured mailbox."""
    normalized = f"{host.strip().rstrip('.').lower()}\n{port}\n{username.strip().lower()}"
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:24]


def secret_name(name: str, number: int) -> str:
    prefix = "GOOGLE_OAUTH" if name.startswith("GOOGLE_OAUTH_") else name.split("_", 1)[0]
    return f"{prefix}_{number}{name[len(prefix) :]}"


def profile_secrets(secrets: Secrets, number: int) -> Secrets:
    if number == 1:
        return secrets
    if number not in secrets.profiles:
        raise LookupError("Geheimnisse des Zielprofils fehlen")
    values = {name: SecretStr("") for name in PROVIDER_FIELDS}
    values.update(secrets.profiles[number])
    return secrets.model_copy(update=values)


__all__ = [
    "PROVIDER_FIELDS",
    "account_id",
    "active_profiles",
    "effective_settings",
    "merge_policy",
    "profile_secrets",
    "secret_name",
    "target_profiles",
    "validate_policies",
]
