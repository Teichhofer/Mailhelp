"""10.3.1 (Planung 10.3, AP 23): which earlier messages an analysis used, without their content.

A ``ConversationSource`` names one contribution of the conversation: a stored mail or – with the release of
AP 24 – a sent message of the user, who said it and the version of its text. ``ConversationUse`` records on
the mail which sources its analysis received and what had to be left out; a proposal keeps the source its
evidence comes from. Neither holds a passage of the message, so a revoked sent folder leaves nothing to show.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import Field, SerializerFunctionWrapHandler, model_serializer

from ._base import StrictModel

MAX_SOURCES = 30


class ConversationSource(StrictModel):
    """One earlier message of a conversation; ``kind`` "sent" for a message of the sent folder."""

    kind: Literal["mail", "sent"]
    source: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,64}$")
    speaker: Literal["self", "other"]
    version: str = Field(pattern=r"^[a-f0-9]{16}$")
    sent_at: datetime
    # 10.3.2: the analysed mail only quotes the passage; it is no new statement. Left out while False.
    quoted: bool = False

    @model_serializer(mode="wrap")
    def _omit_unquoted(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if not data.get("quoted"):
            data.pop("quoted", None)
        return data


class ConversationUse(StrictModel):
    """What the analysis of a mail received of its conversation."""

    steps: list[str] = Field(default_factory=list, max_length=10)
    sources: list[ConversationSource] = Field(default_factory=list, max_length=MAX_SOURCES)
    # Earlier contributions beyond the bounds for the model context, and messages the conversation names that
    # no available message carries (a gap).
    left_out: int = Field(default=0, ge=0)
    missing: int = Field(default=0, ge=0)


__all__ = ["MAX_SOURCES", "ConversationSource", "ConversationUse"]
