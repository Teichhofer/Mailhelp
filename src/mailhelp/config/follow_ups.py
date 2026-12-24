"""10.2.0 (Planung 10.2, AP 22): personal lead times and escalation stages for follow-ups.

A stage ``Nd@HH:MM`` reminds N local calendar days before the due day at that local time; a negative N
reminds after the due day (escalation while nothing is done). Each kind (open mail, task, event) has a rule
for normal and for important items. The rules only plan local reminders in Mailhelp: they never create
or change an entry at a calendar or task service.
"""
from __future__ import annotations

import re
from typing import Annotated, Literal

from pydantic import Field, field_validator

from .base import ConfigModel

STAGE_PATTERN = r"^-?[0-9]{1,2}d@(?:[01][0-9]|2[0-3]):[0-5][0-9]$"
MAX_STAGES = 4
MIN_DAYS, MAX_DAYS = -7, 30
Kind = Literal["mail", "task", "event"]
Importance = Literal["normal", "high"]
KINDS: tuple[Kind, ...] = ("mail", "task", "event")
IMPORTANCES: tuple[Importance, ...] = ("normal", "high")
RULE_FIELDS = tuple(f"{kind}_{importance}" for kind in KINDS for importance in IMPORTANCES)
_STAGE = re.compile(STAGE_PATTERN)

Stage = Annotated[str, Field(pattern=STAGE_PATTERN)]


def parse_stage(stage: str) -> tuple[int, str]:
    """``"2d@09:00"`` → ``(2, "09:00")``; raises ``ValueError`` for anything else."""
    if not _STAGE.match(stage):
        raise ValueError(f"Ungültige Stufe: {stage}")
    days, _, clock = stage.partition("@")
    number = int(days[:-1])
    if not MIN_DAYS <= number <= MAX_DAYS:
        raise ValueError(f"Stufe außerhalb von {MIN_DAYS} bis {MAX_DAYS} Tagen: {stage}")
    return number, clock


def ordered(stages: list[str]) -> list[str]:
    """Validated, unique stages from the earliest reminder to the latest."""
    parsed = [parse_stage(stage) for stage in stages]
    if len(set(parsed)) != len(parsed):
        raise ValueError("Jede Stufe darf nur einmal vorkommen")
    if len(parsed) > MAX_STAGES:
        raise ValueError(f"Höchstens {MAX_STAGES} Stufen je Regel")
    return [f"{days}d@{clock}" for days, clock in sorted(parsed, key=lambda item: (-item[0], item[1]))]


class FollowUpSettings(ConfigModel):
    enabled: bool = False
    mail_normal: list[Stage] = Field(default_factory=lambda: ["0d@09:00"], max_length=MAX_STAGES)
    mail_high: list[Stage] = Field(default_factory=lambda: ["2d@09:00", "0d@09:00", "-1d@09:00"],
                                   max_length=MAX_STAGES)
    task_normal: list[Stage] = Field(default_factory=lambda: ["1d@09:00", "0d@09:00"], max_length=MAX_STAGES)
    task_high: list[Stage] = Field(default_factory=lambda: ["3d@09:00", "1d@09:00", "0d@09:00", "-1d@09:00"],
                                   max_length=MAX_STAGES)
    event_normal: list[Stage] = Field(default_factory=lambda: ["1d@18:00"], max_length=MAX_STAGES)
    event_high: list[Stage] = Field(default_factory=lambda: ["2d@09:00", "1d@18:00"], max_length=MAX_STAGES)

    @field_validator(*RULE_FIELDS)
    @classmethod
    def valid_stages(cls, stages: list[str]) -> list[str]:
        return ordered(stages)

    def rule(self, kind: Kind, importance: Importance) -> list[str]:
        stages: list[str] = getattr(self, f"{kind}_{importance}")
        return stages


__all__ = ["IMPORTANCES", "KINDS", "MAX_STAGES", "RULE_FIELDS", "FollowUpSettings", "Importance", "Kind",
           "ordered", "parse_stage"]
