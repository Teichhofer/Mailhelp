"""9.11.4 (Planung 9.11, AP 32): rejected rule candidates and the journal of learned sender rules."""
from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import Field

from ._base import StrictModel

MAX_DISMISSED = 500
MAX_JOURNAL = 200


class LearnedRuleEvent(StrictModel):
    """One activation, withdrawal or rejection; activation and withdrawal only after the rule file changed."""

    at: datetime
    event: Literal["activated", "withdrawn", "dismissed"]
    kind: Literal["address", "domain"]
    value: str = Field(min_length=1, max_length=320)
    action: Literal["ignore", "vip"]
    note: str = Field(default="", max_length=200)
    actor: str = Field(default="", max_length=40)


class LearnedRuleState(StrictModel):
    schema_version: Literal[1] = 1
    dismissed: list[str] = Field(default_factory=list, max_length=MAX_DISMISSED)
    journal: list[LearnedRuleEvent] = Field(default_factory=list, max_length=MAX_JOURNAL)


__all__ = ["MAX_DISMISSED", "MAX_JOURNAL", "LearnedRuleEvent", "LearnedRuleState"]
