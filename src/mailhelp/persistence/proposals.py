"""Named, crash-safe persistence operations for Telegram proposals."""
from __future__ import annotations

from collections.abc import Callable
from typing import Protocol

from .. import state_names
from ..domain.mail import MailState, next_updated_at
from ..domain.processing import ProposalNotification, WriteAttemptReference
from ..domain.proposal import Proposal, ProposalStatus
from ..domain.run import MailRunCounters, MailRunEntryStatus, MailRunState
from .archive import record_event
from .revision_origin import ORIGIN
from .storage import CorruptState, JsonStore


def proposal_name(mail_id: str, proposal_id: str) -> str:
    return state_names.proposal(mail_id, proposal_id)


def proposal_version_name(mail_id: str, proposal_id: str, version: int) -> str:
    return state_names.proposal(mail_id, proposal_id, version)


def clarification_name(mail_id: str, proposal_id: str, version: int) -> str:
    return state_names.clarification(mail_id, proposal_id, version)


def _bound(value: object, mail_id: str, proposal_id: str, version: int | None = None) -> bool:
    """A stored proposal is only actionable under the identity its file name claims."""
    return (isinstance(value, Proposal)
            and (value.source_mail_id, value.id) == (mail_id, proposal_id)
            and version in {None, value.version})


class ProposalPersistence(Protocol):
    """Port consumed by write and revision services."""

    def persist(self, proposal: Proposal) -> None: ...
    def send_proposal(self, proposal: Proposal) -> None: ...


class ProposalIndex:
    """10.6.4: every stored current proposal that *keep* accepts; a file is read again only after a change."""

    def __init__(self, store: JsonStore, keep: Callable[[Proposal], bool]) -> None:
        self.store, self.keep = store, keep
        # State name -> (change signature, the proposal or None when it is damaged or not kept).
        self._known: dict[str, tuple[object, Proposal | None]] = {}

    def current(self) -> list[Proposal]:
        listing = self.store.scan(state_names.PROPOSAL_PREFIX)
        entries: dict[str, tuple[object, Proposal | None]] = {}
        with self.store.locked():
            for name, signature in listing.items():
                if state_names.is_proposal_snapshot(name):
                    continue
                cached = self._known.get(name)
                if cached is None or cached[0] != signature:
                    try:
                        found = self.store.peek_model(name, Proposal)
                    except CorruptState:
                        found = None
                    cached = (signature, found if found is not None and self.keep(found) else None)
                entries[name] = cached
        self._known = entries
        return [proposal for _signature, proposal in entries.values() if proposal is not None]


class ProposalRepository:
    """Keep proposal snapshots, current records, and mail projections in sync.

    ``save_revision`` deliberately writes the immutable snapshot first, the
    authoritative current record second, and the denormalized mail projection
    last.  Repeating the operation after any interruption repairs the latter
    records without modifying an existing snapshot.
    """

    def __init__(self, store: JsonStore) -> None:
        self.store = store

    def load_current(self, mail_id: str, proposal_id: str) -> Proposal | None:
        value = self.store.load_model(proposal_name(mail_id, proposal_id), Proposal)
        return value if _bound(value, mail_id, proposal_id) else None

    def load_version(self, mail_id: str, proposal_id: str,
                     version: int) -> Proposal | None:
        value = self.store.load_model(
            proposal_version_name(mail_id, proposal_id, version), Proposal)
        return value if _bound(value, mail_id, proposal_id, version) else None

    def load_mail(self, mail_id: str) -> MailState | None:
        value = self.store.load_model(state_names.mail(mail_id), MailState)
        return value if isinstance(value, MailState) else None

    def save_revision(self, proposal: Proposal) -> None:
        value = proposal.model_dump(mode="json")
        version = proposal_version_name(
            proposal.source_mail_id, proposal.id, proposal.version)
        if self.store.load(version) is None:
            self.store.save(version, value)
        record_event(self.store, proposal, "state", source=ORIGIN.get())
        # Provenance is durable before publishing the current pointer to the push producer.
        self.store.save(proposal_name(proposal.source_mail_id, proposal.id), value)
        state = self.load_mail(proposal.source_mail_id)
        if state is None:
            return
        proposals = [proposal if item.id == proposal.id else item
                     for item in state.proposals]
        notifications: list[ProposalNotification] = []
        for item in proposals:
            previous = next((entry for entry in state.proposal_notifications
                             if (entry.proposal_id, entry.proposal_version) ==
                             (item.id, item.version)), None)
            if previous is not None:
                notifications.append(previous)
            elif item.id == proposal.id and any(
                    old.id == proposal.id for old in state.proposals):
                notifications.append(ProposalNotification(
                    proposal_id=item.id, proposal_version=item.version,
                    status="completed" if item.status in {ProposalStatus.ALREADY_EXISTS, ProposalStatus.MERGED}
                    else "pending"))
        attempts = self._write_attempts(state, proposal)
        if (proposals, notifications, attempts) == (
                state.proposals, state.proposal_notifications,
                state.write_attempts):
            self._sync_run(state)
            return
        changed = state.model_copy(update={
            "proposals": proposals,
            "proposal_notifications": notifications,
            "write_attempts": attempts,
            "updated_at": next_updated_at(state),
        })
        self.store.save(state_names.mail(proposal.source_mail_id),
                        changed.model_dump(mode="json"))
        self._sync_run(changed)

    def _sync_run(self, state: MailState) -> None:
        """Repair the run's user-action projection after persisting the mail."""
        name = state_names.mail_run(state.imap.account_id)
        run = self.store.load_model(name, MailRunState)
        if run is None:
            return
        for entry in run.entries:
            if ((entry.folder, entry.uidvalidity, entry.uid) !=
                    (state.imap.folder, state.imap.uidvalidity, state.imap.uid)
                    or entry.status not in {MailRunEntryStatus.COMPLETED,
                                            MailRunEntryStatus.WAITING_FOR_USER}):
                continue
            pending = any(item.status in {ProposalStatus.PENDING_CONFIRMATION,
                                          ProposalStatus.NEEDS_CLARIFICATION}
                          for item in state.proposals)
            if entry.user_action_open == pending:
                return
            entry.user_action_open = pending
            entry.status = (MailRunEntryStatus.WAITING_FOR_USER if pending
                            else MailRunEntryStatus.COMPLETED)
            run.counters = MailRunCounters(**{
                status.value: sum(item.status == status for item in run.entries)
                for status in MailRunEntryStatus})
            self.store.save(name, run.model_dump(mode="json"))
            return

    def record_write_attempt(self, proposal: Proposal) -> None:
        """Add the stable write reference to the mail projection, once."""
        state = self.load_mail(proposal.source_mail_id)
        if state is None:
            return
        attempts = self._write_attempts(state, proposal, force=True)
        if attempts == state.write_attempts:
            return
        changed = state.model_copy(update={
            "write_attempts": attempts,
            "updated_at": next_updated_at(state),
        })
        self.store.save(state_names.mail(proposal.source_mail_id),
                        changed.model_dump(mode="json"))

    def mark_notification_sending(self, proposal: Proposal) -> bool:
        return self._mark_notification(proposal, "pending", "sending")

    def mark_notification_queued(self, proposal: Proposal) -> bool:
        return self._mark_notification(proposal, "pending", "queued")

    def mark_queued_notification_sending(self, proposal: Proposal) -> bool:
        return self._mark_notification(proposal, "queued", "sending")

    def mark_notification_completed(self, proposal: Proposal) -> bool:
        return self._mark_notification(proposal, "sending", "completed")

    def notification_status(self, proposal: Proposal) -> str | None:
        state = self.load_mail(proposal.source_mail_id)
        if state is None:
            return None
        entry = next((item for item in state.proposal_notifications
                      if (item.proposal_id, item.proposal_version) ==
                      (proposal.id, proposal.version)), None)
        return entry.status if entry is not None else None

    def _mark_notification(self, proposal: Proposal, expected: str,
                           target: str) -> bool:
        state = self.load_mail(proposal.source_mail_id)
        if state is None:
            return False
        changed = False
        notifications = []
        for item in state.proposal_notifications:
            if ((item.proposal_id, item.proposal_version) ==
                    (proposal.id, proposal.version) and item.status == expected):
                item = item.model_copy(update={"status": target})
                changed = True
            notifications.append(item)
        if changed:
            updated = state.model_copy(update={
                "proposal_notifications": notifications,
                "updated_at": next_updated_at(state),
            })
            self.store.save(state_names.mail(proposal.source_mail_id),
                            updated.model_dump(mode="json"))
        return changed

    @staticmethod
    def _write_attempts(state: MailState, proposal: Proposal,
                        force: bool = False) -> list[WriteAttemptReference]:
        tracked = proposal.status in {
            ProposalStatus.WRITING, ProposalStatus.CREATED,
            ProposalStatus.FAILED, ProposalStatus.UNCERTAIN, ProposalStatus.VERIFYING,
        }
        if not tracked and not force:
            return state.write_attempts
        service = ("todoist" if proposal.kind.value == "task"
                   else "google_calendar")
        reference = WriteAttemptReference(
            mail_id=proposal.source_mail_id, proposal_id=proposal.id,
            proposal_version=proposal.version, service=service,
            idempotency_key=(f"mailhelp:{proposal.source_mail_id}:"
                             f"{proposal.id}:v{proposal.version}"),
        )
        attempts = [item for item in state.write_attempts
                    if (item.proposal_id, item.proposal_version, item.service) !=
                    (reference.proposal_id, reference.proposal_version,
                     reference.service)]
        attempts.append(reference)
        return attempts


__all__ = [
    "ProposalPersistence", "ProposalRepository", "clarification_name",
    "proposal_name", "proposal_version_name",
]
