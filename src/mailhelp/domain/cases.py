"""10.4.0 (Planung 10.4, AP 19): a case – the mails, tasks, events and proposals of one concrete occasion.

A case only names its members. Each member keeps its own state, its own decisions and its own rights: a case
never confirms, changes or removes a proposal, a calendar entry or a task, and it never sends a reminder. All
members of a case belong to the same mailbox account, so a case never shows what the session could not see
anyway. Title, open points, the next deadline and the responsibility are derived from the members whenever
the case is shown.
"""
from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import Field

from ._base import StrictModel

MAX_CASES = 500
MAX_MEMBERS = 200
MAX_DISMISSED = 500
MemberKind = Literal["mail", "task", "event"]


class CaseMember(StrictModel):
    kind: MemberKind
    mail_id: str = Field(pattern=r"^[a-f0-9]{24}$")
    # Empty for a mail; the proposal for a task or event.
    proposal_id: str = Field(default="", max_length=64, pattern=r"^[A-Za-z0-9_-]*$")
    added_at: datetime

    @property
    def key(self) -> str:
        """The same key as a follow-up item (``notifications.follow_ups.item_key``)."""
        return f"{self.kind}:{self.mail_id}" + (f":{self.proposal_id}" if self.proposal_id else "")


class Case(StrictModel):
    id: str = Field(pattern=r"^[a-f0-9]{32}$")
    title: str = Field(min_length=1, max_length=200)
    # The mailbox account of every member.
    account: str = Field(min_length=1, max_length=200)
    members: list[CaseMember] = Field(default_factory=list, max_length=MAX_MEMBERS)
    created_at: datetime
    updated_at: datetime


class CaseState(StrictModel):
    schema_version: int = Field(default=1, ge=1, le=1)
    # Raised by every change; a web form sends it back to detect a change from another device.
    revision: int = Field(default=0, ge=0)
    cases: dict[str, Case] = Field(default_factory=dict, max_length=MAX_CASES)
    # Suggestions the user declined, by key; a suggestion with other members has another key.
    dismissed: dict[str, datetime] = Field(default_factory=dict, max_length=MAX_DISMISSED)
    # Idempotency keys of the latest web changes: a repeated submission changes nothing.
    handled: list[str] = Field(default_factory=list, max_length=50)


__all__ = ["MAX_CASES", "MAX_DISMISSED", "MAX_MEMBERS", "Case", "CaseMember", "CaseState", "MemberKind"]
