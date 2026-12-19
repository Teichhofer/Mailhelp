"""9.11.3 (Planung 9.11, AP 31): versioned personal instructions to the AI and the versions a mail pinned."""
from __future__ import annotations

import re
from datetime import datetime
from typing import Literal

from pydantic import Field

from ._base import StrictModel

MAX_TEXT = 1000
MAX_VERSIONS = 50
KEYS = 20
KEY = re.compile(r"[A-Za-z0-9_-]{8,80}")
# Line breaks are allowed, other control characters are not.
TEXT_PATTERN = r"^[^\x00-\x09\x0b-\x1f\x7f]*$"


class InstructionVersion(StrictModel):
    number: int = Field(ge=1)
    text: str = Field(min_length=1, max_length=MAX_TEXT, pattern=TEXT_PATTERN)
    created_at: datetime


class InstructionSet(StrictModel):
    """The versions of one scope: ``mailbox`` 0 means all mailboxes."""

    schema_version: Literal[1] = 1
    mailbox: int = Field(ge=0, le=99)
    revision: int = Field(default=0, ge=0)
    active: int | None = Field(default=None, ge=1)
    versions: list[InstructionVersion] = Field(default_factory=list, max_length=MAX_VERSIONS)
    # One-time keys of the last changes: a repeated form changes nothing a second time.
    keys: list[str] = Field(default_factory=list, max_length=KEYS)

    def version(self, number: int | None) -> InstructionVersion | None:
        return next((item for item in self.versions if item.number == number), None)

    @property
    def current(self) -> InstructionVersion | None:
        return self.version(self.active)


class InstructionPin(StrictModel):
    """The versions an analysis started with; ``None`` where no instruction was active."""

    all: int | None = Field(default=None, ge=1)
    mailbox: int | None = Field(default=None, ge=1)


__all__ = ["KEY", "KEYS", "MAX_TEXT", "MAX_VERSIONS", "InstructionPin", "InstructionSet", "InstructionVersion"]
