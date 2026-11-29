"""Provider credentials and adapter lifetime for stable target profile numbers."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, NoReturn

from ..config import Secrets, Settings, provider_secret_names
from ..config.loader import load_profile_secrets as load_profile_secrets
from ..config.policies import (
    PROVIDER_FIELDS as PROVIDER_FIELDS,
)
from ..config.policies import (
    active_profiles,
    target_profiles,
)
from ..config.policies import (
    profile_secrets as profile_secrets,
)
from ..config.policies import (
    secret_name as secret_name,
)
from ..domain.proposal import Proposal
from ..external.contracts import ExternalUnavailable, TargetWriter
from ..external.providers import Writers, build_writers
from ..external.roles import profile_slot
from ..logging import redact


class ProfileLogger:
    """Provider events contain identifiers and error codes, never target URLs or addresses."""

    def __init__(self, logger: Any, secrets: Secrets, number: int) -> None:
        self.logger, self.secrets, self.number = logger, secrets.known_values(), number

    def event(self, level: str, module: str, event: str, **context: Any) -> None:
        def clean(value: Any) -> Any:
            if isinstance(value, dict):
                return {key: clean(item) for key, item in value.items()}
            if isinstance(value, list):
                return [clean(item) for item in value]
            if isinstance(value, str):
                return re.sub(r"https?://[^\s]+|[^\s<>]+@[^\s<>]+", "[privat]", value)
            return value

        self.logger.event(level, module, event, **{**clean(redact(context, self.secrets)), "profile": self.number})


class UnavailableWriter(TargetWriter):
    def __init__(self, role: str, target: str, number: int) -> None:
        self.role, self.target, self.target_profile = role, target, number
        self.service, self.label = "unavailable", "Zielprofil nicht verfügbar"

    def check_access(self) -> NoReturn:
        raise ExternalUnavailable("Zielprofil nicht verfügbar")

    def reconcile(self, key: str) -> NoReturn:
        self.check_access()

    def prepare(self, proposal: Proposal, key: str) -> NoReturn:
        self.check_access()

    def close(self) -> None:
        pass

    def fetch_events_in_window(self, start: Any, end: Any, *, strict: bool = False) -> NoReturn:
        self.check_access()

    def fetch_active_tasks(self, *, strict: bool = False) -> NoReturn:
        self.check_access()


@dataclass
class ProfileWriters:
    profiles: dict[int, Writers]
    default_profile: int = 1

    @property
    def slots(self) -> dict[str, TargetWriter]:
        return {
            profile_slot(role, number): writer
            for number, pair in self.profiles.items()
            for role, writer in pair.slots.items()
        }

    @property
    def first(self) -> Writers:
        return self.profiles[self.default_profile]

    @property
    def calendar(self) -> TargetWriter:
        return self.first.calendar

    @property
    def tasks(self) -> TargetWriter:
        return self.first.tasks

    def close(self) -> None:
        for pair in self.profiles.values():
            pair.close()


def build_profile_writers(settings: Settings, secrets: Secrets, directory: Path, **kwargs: Any) -> ProfileWriters:
    pairs: dict[int, Writers] = {}
    configured = target_profiles(settings)
    numbers = set(active_profiles(settings)) | {item.id for item in settings.target_profiles}
    for number, targets in configured.items():
        if number not in numbers:
            continue
        cfg = settings.model_copy(update={"targets": targets})
        try:
            credentials = secrets.for_profile(number)
            if any(
                not getattr(credentials, name.lower()).get_secret_value() for name in provider_secret_names(targets)
            ):
                raise LookupError("Geheimnisse des Zielprofils fehlen")
            options = dict(kwargs)
            if options.get("logger") is not None:
                options["logger"] = ProfileLogger(options["logger"], secrets, number)
            pairs[number] = build_writers(cfg, credentials, directory, profile_id=number, **options)
        except Exception as exc:
            logger = kwargs.get("logger")
            if logger is not None:
                logger.event("WARNING", "profiles", "profile_unavailable", profile=number, error=type(exc).__name__)
            pairs[number] = Writers(
                UnavailableWriter("calendar", targets.calendar_target, number),
                UnavailableWriter("tasks", targets.task_target, number),
            )
    return ProfileWriters(pairs, settings.imap.enabled_mailboxes()[0].target_profile)
