"""10.4.1 (Planung 10.4, AP 31): a project – several cases of one mailbox that share a reference.

A project only names its cases. Each case keeps its members and each member its own state and rights. All
cases of a project belong to the same mailbox account: a project never shows a case of another mailbox, so it
never widens what a member may see. Deadlines, events, sources, participants and topics are derived from the
current cases whenever the project is shown, so a source that is gone disappears from every summary.
"""
from __future__ import annotations

from datetime import datetime

from pydantic import Field

from ._base import StrictModel

MAX_PROJECTS = 200
MAX_PROJECT_CASES = 200
MAX_REJECTED = 200
MAX_PROJECT_DISMISSED = 500
CASE_ID = r"^[a-f0-9]{32}$"


class Project(StrictModel):
    id: str = Field(pattern=CASE_ID)
    name: str = Field(min_length=1, max_length=200)
    # The mailbox account of every case.
    account: str = Field(min_length=1, max_length=200)
    # The reference the project was suggested by, in its normalized form; empty for none.
    reference: str = Field(default="", max_length=40)
    case_ids: list[str] = Field(default_factory=list, max_length=MAX_PROJECT_CASES)
    # Cases the user took out of this project or declined for it, with the evidence they were declined on: the
    # same case is offered again only once that evidence changed.
    rejected: dict[str, str] = Field(default_factory=dict, max_length=MAX_REJECTED)
    created_at: datetime
    updated_at: datetime


class ProjectState(StrictModel):
    schema_version: int = Field(default=1, ge=1, le=1)
    # Raised by every change; a web form sends it back to detect a change from another device.
    revision: int = Field(default=0, ge=0)
    projects: dict[str, Project] = Field(default_factory=dict, max_length=MAX_PROJECTS)
    # Declined project suggestions by the key of their evidence; other evidence gives another key.
    dismissed: dict[str, datetime] = Field(default_factory=dict, max_length=MAX_PROJECT_DISMISSED)
    # Idempotency keys of the latest web changes: a repeated submission changes nothing.
    handled: list[str] = Field(default_factory=list, max_length=50)


__all__ = ["MAX_PROJECTS", "MAX_PROJECT_CASES", "MAX_PROJECT_DISMISSED", "MAX_REJECTED", "Project", "ProjectState"]
