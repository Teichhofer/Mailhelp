"""Bounded, content-free provenance and references for a canonical proposal."""
from datetime import datetime
from typing import Any, Literal

from pydantic import Field, SerializerFunctionWrapHandler, model_serializer

from ._base import StrictModel


class ProposalReference(StrictModel):
    mail_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,64}$")
    proposal_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,64}$")


class ProposalSource(ProposalReference):
    sent_at: datetime | None = None
    subject: str = Field(default="", max_length=500)
    anchors: list[str] = Field(default_factory=list, max_length=100)
    # 10.3.2: SHA-256 of the sender address, so a correction is recognised as coming from the same sender; left
    # out of the stored form while empty, so earlier sources keep their form.
    sender: str = Field(default="", pattern=r"^(?:[a-f0-9]{64})?$")

    @model_serializer(mode="wrap")
    def _omit_empty_sender(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        if not data.get("sender"):
            data.pop("sender", None)
        return data


class ProposalMatchDecision(StrictModel):
    candidate: int | None = Field(default=None, ge=0)
    relation: Literal["same_occurrence", "related_action", "different", "unclear"]
    reason: str = Field(min_length=1, max_length=1000)


class ProposalRelation(StrictModel):
    schema_version: Literal[1] = 1
    source: ProposalReference
    target: ProposalReference
    kind: Literal["related", "rsvp_for"]
