"""Fachmodelle für den Kontext vollständige Mailzustände."""
from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Literal

from pydantic import Field, SerializerFunctionWrapHandler, model_serializer, model_validator

from ._base import StrictModel
from .conversation import ConversationUse
from .duplicate import DuplicateDecision, MailImapIdentity
from .extraction import ActionRoute, EventExtraction, ExtractionCountConflict, Summary, TaskExtraction
from .instructions import InstructionPin
from .prepared import PreparedMail
from .processing import ProcessingError, ProcessingSteps, ProposalNotification, ValidationIssue, WriteAttemptReference
from .proposal import Proposal
from .relevance import ListSignals, Relevance, RelevanceDialog, RelevanceDialogStatus
from .retry import ProcessingRetry


class DisplayHeaders(StrictModel):
    """Sanitized, bounded headers retained for user-facing notifications."""

    sender: str = Field(max_length=500)
    subject: str = Field(max_length=500)


class ForwardedHeaders(StrictModel):
    """Untrusted, cleaned header lines of a forwarded original message (4.5)."""

    sender: str = Field(default="", max_length=500)
    date: str = Field(default="", max_length=500)
    subject: str = Field(default="", max_length=500)
    recipients: str = Field(default="", max_length=500)


class MailState(StrictModel):
    schema_version: Literal[9] = 9
    id: str = Field(pattern=r"^[a-f0-9]{24}$")
    imap: MailImapIdentity
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    config_fingerprint: str = Field(pattern=r"^[a-f0-9]{64}$")
    # Counts deliberate re-checks; the version a re-check request refers to (3.6.2).
    analysis_round: int = Field(default=1, ge=1)
    steps: ProcessingSteps = Field(default_factory=ProcessingSteps)
    mail: dict[str, Any] | None = None
    display_headers: DisplayHeaders | None = None
    # 7.7: list and automation headers for the prefilter; beside the mail, so no model input changes.
    list_signals: ListSignals | None = None
    # 7.7: the prefilter rule that decided the relevance without a model call, if any.
    prefilter_rule: str | None = Field(default=None, min_length=1, max_length=32)
    # 4.5: sent from one of the user's own addresses; user_note holds their own words.
    # A hint for reading the mail only; it never authorizes an external write.
    self_mail: bool = False
    user_note: str | None = Field(default=None, min_length=1, max_length=2000)
    # 4.5: a forwarded message; the user's note above it is separated from the original.
    is_forwarding: bool = False
    forwarded_headers: ForwardedHeaders | None = None
    relevance: Relevance | None = None
    summary: Summary | None = None
    action_route: ActionRoute | None = None
    action_router_call_id: str | None = Field(default=None, min_length=1, max_length=500)
    task_extraction: TaskExtraction | None = None
    event_extraction: EventExtraction | None = None
    extraction_count_conflicts: list[ExtractionCountConflict] = Field(default_factory=list)
    normalized_proposals: list[Proposal] = Field(default_factory=list)
    proposal_policy: dict[str, Any] | None = None
    proposals: list[Proposal] = Field(default_factory=list)
    proposal_notifications: list[ProposalNotification] = Field(default_factory=list)
    llm_call_ids: list[str] = Field(default_factory=list)
    validation_errors: list[ValidationIssue] = Field(default_factory=list)
    write_attempts: list[WriteAttemptReference] = Field(default_factory=list)
    awaiting_relevance: bool = False
    relevance_dialog: RelevanceDialog | None = None
    error: ProcessingError | None = None
    deferred_until: datetime | None = None
    processing_retry: ProcessingRetry | None = None
    processing_filed: bool = False
    processing_operation: str | None = None
    duplicate: DuplicateDecision | None = None
    # 9.11.3: the personal instruction versions this analysis started with; left out of the stored form while
    # empty, so states without them keep their form and earlier releases can still read them.
    instructions: InstructionPin | None = None
    # 10.3.1: the conversation sources the analysis received (no content); left out while empty, like above.
    conversation: ConversationUse | None = None

    @model_validator(mode="before")
    @classmethod
    def one_creation_instant(cls, data: Any) -> Any:
        """A new state takes both missing timestamps from one reading of the clock.

        Two separate readings could straddle a backward clock correction and
        produce ``updated_at`` before ``created_at`` in a brand-new state.
        """
        if isinstance(data, dict) and "updated_at" not in data:
            data = {**data, "updated_at": data.get("created_at") or datetime.now(UTC)}
            data.setdefault("created_at", data["updated_at"])
        return data

    @model_serializer(mode="wrap")
    def _omit_empty_instructions(self, handler: SerializerFunctionWrapHandler) -> dict[str, Any]:
        data: dict[str, Any] = handler(self)
        for key in ("instructions", "conversation"):
            if data.get(key) is None:
                data.pop(key, None)
        return data

    @property
    def safe_to_refetch(self) -> bool:
        """9.9.4: nothing of this mail left Mailhelp or waits for the user, so a fresh fetch may restart it.

        No proposal, notification of a proposal, reply draft, write attempt or open question exists, and no
        summary is being sent (``sending`` is an unclear send that must not be repeated).
        """
        return (self.steps.auto_draft == "pending" and self.steps.proposal_notification == "pending"
                and self.steps.summary_notification != "sending"
                and not any((self.proposals, self.normalized_proposals, self.proposal_notifications,
                             self.write_attempts, self.awaiting_relevance, self.relevance_dialog)))

    @property
    def can_retry_processing(self) -> bool:
        """Only rebuild expired results before any proposal or external write.

        9.9.4: besides a completed mail whose action detection failed, a failed mail whose content was
        removed after its retention period may restart from a fresh fetch.
        """
        if not self.missing_analysis_steps:
            return True
        if not self.safe_to_refetch:
            return False
        if self.steps.completion == "completed":
            return (self.steps.summary_notification == "completed"
                    and self.steps.action_detection in {"failed", "skipped"})
        return self.error is not None

    @property
    def retry_requested(self) -> bool:
        """7.3: a failed mail whose next attempt is already due – retried by hand or waiting for the
        rate limit; a failure records its retry counter, a manual retry clears it."""
        return (self.error is not None and not self.processing_filed and self.processing_retry is None
                and (self.processing_operation is not None or self.error.code == "llm_rate_limited"))

    @property
    def missing_analysis_steps(self) -> tuple[str, ...]:
        """Completed prerequisites whose retained result is no longer available."""
        return tuple(step for step, result in (
            ("preparation", self.mail), ("relevance", self.relevance), ("summary", self.summary)
        ) if getattr(self.steps, step) == "completed" and result is None)

    @property
    def prepared(self) -> PreparedMail | None:
        """Typed read view of ``mail``; the stored dict itself stays unchanged."""
        return None if self.mail is None else PreparedMail.model_validate(self.mail)

    @model_validator(mode="after")
    def consistent_relevance_dialog(self) -> MailState:
        """Keep a dialog bound to this mail and its explicit waiting state."""
        if self.created_at.tzinfo is None or self.updated_at.tzinfo is None:
            raise ValueError("Zeitstempel müssen eine Zeitzone enthalten")
        if self.updated_at < self.created_at:
            raise ValueError("updated_at darf nicht vor created_at liegen")
        write_keys = [(item.proposal_id, item.proposal_version, item.service) for item in self.write_attempts]
        if len(write_keys) != len(set(write_keys)):
            raise ValueError("Schreibversuche dürfen nicht doppelt referenziert werden")
        if any(item.mail_id != self.id for item in self.write_attempts):
            raise ValueError("Schreibversuche müssen zur Mail gehören")
        conflict_keys = [(item.category, item.router_call_id, item.extractor_call_id)
                         for item in self.extraction_count_conflicts]
        if len(conflict_keys) != len(set(conflict_keys)):
            raise ValueError("Zählerkonflikte dürfen nicht doppelt vorkommen")
        notification_keys = [(item.proposal_id, item.proposal_version)
                             for item in self.proposal_notifications]
        if len(notification_keys) != len(set(notification_keys)):
            raise ValueError("Vorschlagsmeldungen dürfen nicht doppelt vorkommen")
        proposal_keys = {(item.id, item.version) for item in self.proposals}
        if any(key not in proposal_keys for key in notification_keys):
            raise ValueError("Vorschlagsmeldungen müssen zu einer Vorschlagsversion gehören")
        if self.relevance_dialog is None:
            if self.awaiting_relevance:
                raise ValueError("Wartende Relevanz benötigt einen Dialog")
            return self
        if self.relevance_dialog.mail_id != self.id:
            raise ValueError("Relevanzdialog gehört nicht zu dieser Mail")
        is_open = self.relevance_dialog.status == RelevanceDialogStatus.OPEN
        if self.awaiting_relevance != is_open:
            raise ValueError("Dialogstatus und wartender Relevanzzustand widersprechen sich")
        return self


def next_updated_at(state: MailState) -> datetime:
    """The ``updated_at`` for the next save: now, but never earlier than before.

    A wall clock corrected backwards (NTP, VM time sync) must not produce a state
    with ``updated_at`` before ``created_at``; such a state no longer validates.
    """
    return max(datetime.now(UTC), state.updated_at)
