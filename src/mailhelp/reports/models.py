"""Bounded, expiring report snapshots in readable JSON."""
from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from ..config.runtime_settings import PdfReportSettings as PdfReportSettings


class SnapshotMail(BaseModel):
    received_at: datetime
    source: str
    raw: str


class PdfSnapshot(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: Literal[1] = 1
    id: str
    owner: str
    instance: str | None
    expires_at: datetime
    sender: str
    since: str
    version: int = 1
    sources: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    mails: list[SnapshotMail] = Field(default_factory=list)
    attachments: int = 0
    pdf: str = ""
