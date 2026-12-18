"""9.9.5 (AP 02): after a connection recovers, recheck the mails it affected – safely and once.

``ConnectionHealthRecorder`` keeps every change from a problem to a confirmed contact. The main loop
calls ``RecoveryService.run``, which compares each failed mail's cause with the repaired connection:

* a calendar or task service (or its sign-in) matches mails that failed at the duplicate check of the
  same target profile; a mailbox (IMAP) matches mails of that account that failed while being prepared;
* such a mail is queued again only if its next step is safe and due: an automatic retry was pending,
  no analysis data is missing and nothing was requested yet. Its round and key make the request
  happen at most once, also after a restart or a second success;
* a mail whose attempts were given up, a mail that would need a new, paid analysis, a proposal whose
  duplicate check failed (rechecking it may ask the AI matcher) and an unclear write are only listed
  for review – nothing about them changes on its own.

A recovered calendar therefore never starts an AI analysis. Other services (IServ, the sign-in of a
mailbox) record their recovery but match no mail. The outcome of each recovery is kept for the
failure list, with mail ids and proposal names only.
"""
from __future__ import annotations

import hashlib
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from .. import state_names
from ..domain.mail import MailState
from ..domain.processing import ProcessingStage
from ..domain.proposal import Proposal, ProposalStatus
from ..logging import EventLogger
from ..persistence.archive import HistoryEvent, append_event
from ..persistence.storage import CorruptState, JsonStore
from ..proposals.proposal_reconciliation import OPEN
from ..state_names import mail_state_names
from ..support.connection_health import (
    OAUTH,
    RECOVERY_STATE,
    SIGN_IN,
    WRITERS,
    Recoveries,
    Recovery,
    load_recoveries,
)

OUTCOMES = "recovery-outcomes"
OUTCOME_LIMIT = 10
SHOWN_FOR = timedelta(days=1)
MailReason = Literal["abandoned", "reanalysis"]
ProposalReason = Literal["recheck", "uncertain"]


class RecoveryOutcome(BaseModel):
    """What one recovery did: queued mails and the mails and proposals it leaves for review."""

    model_config = ConfigDict(extra="forbid")
    key: str = Field(max_length=120)
    service: str = Field(pattern=r"^[a-z_]{2,40}$")
    number: int | None = Field(default=None, ge=1, le=99)
    at: datetime
    queued: list[str] = Field(default_factory=list)
    review: dict[str, MailReason] = Field(default_factory=dict)
    proposals: dict[str, ProposalReason] = Field(default_factory=dict)


class RecoveryOutcomes(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: Literal[1] = 1
    items: list[RecoveryOutcome] = Field(default_factory=list, max_length=OUTCOME_LIMIT)


def load_outcomes(store: Any) -> RecoveryOutcomes:
    try:
        return RecoveryOutcomes.model_validate(store.load(OUTCOMES, {}))
    except (ValueError, ValidationError, OSError):
        return RecoveryOutcomes()


def targets_of(recovery: Recovery) -> frozenset[str]:
    """The calendar and task services a recovered connection serves; empty for a mailbox."""
    if recovery.service in WRITERS:
        return frozenset({recovery.service})
    if recovery.service in OAUTH and ":mailbox-" not in recovery.key:
        return frozenset(writer for writer, sign_in in SIGN_IN.items() if sign_in == recovery.service)
    return frozenset()


def affected(state: MailState, recovery: Recovery, targets: frozenset[str]) -> bool:
    """Whether the failure of *state* is explained by the recovered connection."""
    error = state.error
    if error is None or state.processing_filed:
        return False
    if targets:
        profile = (state.proposal_policy or {}).get("target_profile", 1)
        providers = {item.target_provider for item in state.proposals if item.target_provider}
        return (error.stage == ProcessingStage.DUPLICATE_PRECHECK
                and (recovery.number is None or profile == recovery.number)
                and (not providers or bool(providers & targets)))
    if recovery.service == "imap":
        return error.stage == ProcessingStage.PREPARATION and recovery.key == f"imap:{state.imap.account_id}"
    return False


def decide(state: MailState) -> Literal["queue", "requested"] | MailReason:
    """Queue only a safe, due step; everything else is left to the user."""
    if state.retry_requested:
        return "requested"
    if state.missing_analysis_steps or not state.can_retry_processing:
        return "reanalysis"  # the restart fetches and analyses the mail again, which costs
    if state.processing_retry is not None and state.processing_retry.abandoned:
        return "abandoned"
    return "queue"


class RecoveryService:
    def __init__(self, store: JsonStore, logger: EventLogger,
                 clock: Callable[[], datetime] = lambda: datetime.now(UTC)) -> None:
        self.store, self.logger, self.clock = store, logger, clock

    def run(self) -> int:
        """Handle every recorded recovery once; returns the number of queued mails."""
        pending = load_recoveries(self.store).pending
        queued = 0
        for recovery in pending:
            outcome = self._recover(recovery)
            queued += len(outcome.queued)
            with self.store.locked():
                stored = load_outcomes(self.store)
                items = [*stored.items, outcome][-OUTCOME_LIMIT:]
                self.store.save(OUTCOMES, RecoveryOutcomes(items=items).model_dump(mode="json"))
                rest = [item for item in load_recoveries(self.store).pending if item.sequence != recovery.sequence
                        or item.key != recovery.key]
                self.store.save(RECOVERY_STATE, Recoveries(pending=rest).model_dump(mode="json"))
            self.logger.event("INFO", "recovery", "recovery_checked", service=recovery.service,
                              number=recovery.number, queued_count=len(outcome.queued),
                              review_count=len(outcome.review), proposal_count=len(outcome.proposals))
        return queued

    def _recover(self, recovery: Recovery) -> RecoveryOutcome:
        targets = targets_of(recovery)
        outcome = RecoveryOutcome(key=recovery.key, service=recovery.service, number=recovery.number,
                                  at=self.clock())
        for name in mail_state_names(self.store):
            state = self._peek(name, MailState)
            if not isinstance(state, MailState) or not affected(state, recovery, targets):
                continue
            decision = decide(state)
            if decision == "queue":
                if self._queue(name, state, recovery):
                    outcome.queued.append(state.id)
            elif decision != "requested":
                outcome.review[state.id] = decision
        if targets:
            outcome.proposals.update(self._proposals(recovery, targets))
        return outcome

    def _peek(self, name: str, model: type[MailState] | type[Proposal]) -> object:
        try:
            return self.store.peek_model(name, model)
        except CorruptState:
            return None  # a damaged record is never acted on; the cleanup reports it

    def _proposals(self, recovery: Recovery, targets: frozenset[str]) -> dict[str, ProposalReason]:
        found: dict[str, ProposalReason] = {}
        for name in self.store.names("proposal-"):
            proposal = None if state_names.is_proposal_snapshot(name) else self._peek(name, Proposal)
            if not isinstance(proposal, Proposal) or proposal.target_provider not in targets or (
                    recovery.number is not None and proposal.target_profile != recovery.number):
                continue
            if proposal.status == ProposalStatus.UNCERTAIN:
                found[name] = "uncertain"
            elif proposal.duplicate_check_failed and proposal.status in OPEN:
                found[name] = "recheck"
        return found

    def _queue(self, name: str, seen: MailState, recovery: Recovery) -> bool:
        """Make the pending automatic retry due now, unless the mail changed meanwhile."""
        key = f"recovery-{recovery.sequence}-{seen.id}"
        with self.store.locked():
            state = self.store.load_model(name, MailState)
            if (state is None or state.analysis_round != seen.analysis_round or state.error is None
                    or decide(state) != "queue"):
                return False
            state.processing_retry = None
            state.deferred_until = None
            state.error.notification_marked_at = None
            state.analysis_round += 1
            state.processing_operation = key
            state.updated_at = max(self.clock(), state.updated_at)  # never before an earlier change
            self.store.save(name, state.model_dump(mode="json"))
            append_event(self.store, state.id, HistoryEvent(
                id=hashlib.sha256(key.encode()).hexdigest()[:32], version=seen.analysis_round, kind="retry_mail",
                status="retrying", source="system", actor=f"recovery:{recovery.service}", at=state.updated_at))
        return True


def open_items(store: Any, outcome: RecoveryOutcome) -> tuple[list[str], list[str]]:
    """The mails and proposals of *outcome* that still wait for the user."""
    mails = []
    for mail_id in outcome.review:
        try:
            state = store.peek_model(state_names.mail(mail_id), MailState)
        except CorruptState:
            continue
        if state is not None and state.error is not None and not state.processing_filed \
                and not state.retry_requested:
            mails.append(mail_id)
    proposals = []
    for name, reason in outcome.proposals.items():
        try:
            proposal = store.peek_model(name, Proposal)
        except CorruptState:
            continue
        if proposal is not None and (proposal.status == ProposalStatus.UNCERTAIN if reason == "uncertain"
                                     else proposal.duplicate_check_failed and proposal.status in OPEN):
            proposals.append(name)
    return mails, proposals


__all__ = ["OUTCOMES", "SHOWN_FOR", "RecoveryOutcome", "RecoveryOutcomes", "RecoveryService", "affected", "decide",
           "load_outcomes", "open_items", "targets_of"]
