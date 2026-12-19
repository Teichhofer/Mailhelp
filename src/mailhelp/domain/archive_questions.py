"""9.11.5 (Planung 9.11, AP 33): which sources archive questions may use, and the model's cited answer."""
from __future__ import annotations

from collections.abc import Callable
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from ._base import StrictModel
from .help_answer import repetitive

KEYS = 20
MAX_EVIDENCE = 13


class ArchiveSources(StrictModel):
    """The mailboxes and the time window archive questions may search; changed only with the page's revision.

    ``all_mailboxes`` includes every configured mailbox; otherwise only ``mailboxes`` are allowed. Withdrawing a
    mailbox also hides every cached answer that used one of its mails.
    """

    schema_version: Literal[1] = 1
    revision: int = Field(default=0, ge=0)
    all_mailboxes: bool = True
    mailboxes: list[Annotated[int, Field(ge=1, le=99)]] = Field(default_factory=list, max_length=99)
    months_back: int = Field(default=12, ge=1, le=60)
    months_ahead: int = Field(default=12, ge=0, le=24)
    keys: list[str] = Field(default_factory=list, max_length=KEYS)

    def allows(self, mailbox: int | None) -> bool:
        return mailbox is not None and (self.all_mailboxes or mailbox in self.mailboxes)


class ArchiveAnswer(BaseModel):
    """The structured answer of the ``archive_question`` step: text plus the evidence it rests on."""

    model_config = ConfigDict(extra="forbid", strict=True)
    answer: str = Field(min_length=1, max_length=2000)
    source_ids: list[str] = Field(default_factory=list, max_length=MAX_EVIDENCE)
    uncertain: list[Annotated[str, Field(max_length=300)]] = Field(default_factory=list, max_length=5)


def answer_validator(offered: list[str]) -> Callable[[Any], ArchiveAnswer]:
    """Only evidence that was sent, at least one of it, and no text caught in a loop."""
    def validate(value: Any) -> ArchiveAnswer:
        answer = ArchiveAnswer.model_validate(value)
        if not answer.source_ids or set(answer.source_ids) - set(offered):
            raise ValueError("Die Antwort nennt keine oder unbekannte Belege")
        if repetitive(answer.answer):
            raise ValueError("Die Antwort wiederholt sich und ist nicht verwendbar")
        return answer
    return validate


__all__ = ["KEYS", "MAX_EVIDENCE", "ArchiveAnswer", "ArchiveSources", "answer_validator"]
