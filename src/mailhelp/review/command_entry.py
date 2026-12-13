"""Durable command records shared by admission and execution."""
from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from ..config.configuration import AdminCommand
from .commands import ReviewCommand
from .results import REJECTED_STATUSES, ResultStatus, ReviewResult


class CommandStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    DONE = "done"
    REJECTED = "rejected"
    FAILED = "failed"


FINISHED = frozenset({CommandStatus.DONE, CommandStatus.REJECTED, CommandStatus.FAILED})


def finished_status(result: ReviewResult) -> CommandStatus:
    return (CommandStatus.FAILED if result.status == ResultStatus.FAILED
            else CommandStatus.REJECTED if result.status in REJECTED_STATUSES else CommandStatus.DONE)


class CommandEntry(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(pattern=r"^[a-f0-9]{32}$")
    command: ReviewCommand | AdminCommand
    received_at: datetime
    status: CommandStatus = CommandStatus.QUEUED
    result: ReviewResult | None = None
    finished_at: datetime | None = None
    timings: dict[str, float] = Field(default_factory=dict)
    acknowledged: bool = False


def command_payload(command: ReviewCommand | AdminCommand) -> dict[str, Any]:
    """Preserve the distinction between omitted edit fields and explicit deletion."""
    value = command.model_dump(mode="json")
    if isinstance(command, ReviewCommand) and command.patch is not None:
        value["patch"] = command.patch.model_dump(mode="json", exclude_unset=True)
    return value


def entry_payload(entry: CommandEntry) -> dict[str, Any]:
    value = entry.model_dump(mode="json")
    value["command"] = command_payload(entry.command)
    return value


class CommandInboxState(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: Literal[1] = 1
    entries: list[CommandEntry] = Field(default_factory=list)


class CommandConflict(ValueError):
    """The idempotency key was already used for a different command."""


class CommandInboxFull(RuntimeError):
    """Too many commands are waiting; the main thread is busy or stopped."""
