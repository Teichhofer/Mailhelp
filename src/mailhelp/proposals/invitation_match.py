"""9.11.1: a revised invitation belongs to the event it revises, never to a new one.

A calendar invitation carries a stable UID, a SEQUENCE that grows with every revision and, for one instance
of a series, a RECURRENCE-ID naming that instance's original start (RFC 5545). Before the pre-check, a new
event proposal from an invitation is compared with the stored proposals of earlier mails:

* An earlier mail already holds a newer revision (higher SEQUENCE): the older invitation changes nothing and
  is shown as already known.
* Mailhelp created the event of an earlier revision: the new revision becomes a change of exactly that
  entry; several such entries are offered for selection.
* The invitation changes one instance of a series Mailhelp did not create: it becomes a change whose target
  the pre-check looks for by that instance's original start, never the whole series.

9.11.2: a cancelled invitation (``STATUS:CANCELLED``) of an event Mailhelp created becomes a cancellation of
exactly that entry – but only when it comes from the sender of the invitation; otherwise it asks. An event
that is already cancelled or removed is settled without a second cancellation.

Nothing is written here; every change still needs the user's confirmation of its version.
"""
from __future__ import annotations

from datetime import date, datetime
from email.utils import parseaddr

from .. import state_names
from ..domain.mail import MailState
from ..domain.proposal import (
    CalendarCandidate,
    DuplicateMatchInfo,
    DuplicateSource,
    InvitationIdentity,
    Proposal,
    ProposalClassification,
    ProposalKind,
    ProposalStatus,
    required_revision_questions,
)
from ..persistence.storage import CorruptState, JsonStore
from .calendar_target import AMBIGUOUS, TARGET_QUESTIONS

STALE = "Eine neuere Fassung dieser Einladung liegt bereits vor (Fassung {newer}, diese: {older}); sie ändert nichts."
SETTLED = "Der Termin ist bereits abgesagt oder entfernt; die Absage ändert nichts mehr."
SENDER = ("Die Absage kommt von {sender}, die Einladung kam von {invited}. Ist der Termin wirklich abgesagt?")
WRITTEN = {ProposalStatus.CREATED, ProposalStatus.VERIFYING}
INVITED = {ProposalClassification.NEW, ProposalClassification.CHANGE, ProposalClassification.CANCELLATION}


def same_sender(first: str, second: str) -> bool:
    """The same address or the same mail domain; an unknown address is never the same sender."""
    a, b = parseaddr(first)[1].casefold(), parseaddr(second)[1].casefold()
    return bool(a) and bool(b) and (a == b or a.rpartition("@")[2] == b.rpartition("@")[2])


def same_instance(first: date | datetime | None, second: date | datetime | None) -> bool:
    """Both name the whole invitation, or both the same instance (instants compared across zones)."""
    if first is None or second is None:
        return first is second
    if isinstance(first, datetime) != isinstance(second, datetime):
        return False
    return first == second


class InvitationMatcher:
    def __init__(self, store: JsonStore) -> None:
        self.store = store
        # State name -> (change signature, proposal with an invitation or None); read again only after a change.
        self._known: dict[str, tuple[object, Proposal | None]] = {}

    def known(self) -> list[Proposal]:
        """Every stored current proposal that comes from an invitation."""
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
                    cached = (signature, found if found is not None and found.invitation is not None else None)
                entries[name] = cached
        self._known = entries
        return [proposal for _signature, proposal in entries.values() if proposal is not None]

    def sender_of(self, mail_id: str) -> str:
        """The stored sender of a mail; empty if the mail or its headers are gone."""
        try:
            state = self.store.peek_model(state_names.mail(mail_id), MailState)
        except CorruptState:
            return ""
        return state.display_headers.sender if state is not None and state.display_headers is not None else ""

    def assign(self, proposal: Proposal, sender: str = "") -> Proposal:
        """The proposal, bound to the event its invitation revises where that is certain."""
        identity = proposal.invitation
        if identity is None or proposal.kind != ProposalKind.EVENT or proposal.classification not in INVITED:
            return proposal
        related = [(theirs, other) for other in self.known()
                   if (theirs := self._related(other, proposal, identity)) is not None]
        newer = [(theirs.sequence, other) for theirs, other in related if theirs.sequence > identity.sequence]
        if newer:
            sequence, latest = max(newer, key=lambda pair: pair[0])
            return self._stale(proposal, latest, sequence)
        if proposal.classification == ProposalClassification.CANCELLATION:
            return self._cancellation(proposal, [other for _theirs, other in related], sender)
        written = {other.external_id: other for _theirs, other in related
                   if other.status in WRITTEN and other.external_id}
        if len(written) == 1:
            ((event_id, _other),) = written.items()
            return self._change(proposal, {"target_event_id": event_id})
        if len(written) > 1:
            return self._change(proposal, {"calendar_candidates": self._candidates(written)}, AMBIGUOUS)
        if identity.recurrence_id is not None:
            moment = identity.recurrence_id
            return self._change(proposal, {"original_date": moment.date() if isinstance(moment, datetime) else moment})
        return proposal

    def _cancellation(self, proposal: Proposal, related: list[Proposal], sender: str) -> Proposal:
        """A cancelled invitation: settled, bound to the one entry Mailhelp created, offered, or asked."""
        if any(other.status == ProposalStatus.REMOVED or (other.classification == ProposalClassification.CANCELLATION
                                                          and other.status in WRITTEN) for other in related):
            return self._settled(proposal)
        written = {other.external_id: other for other in related if other.status in WRITTEN and other.external_id}
        if len(written) > 1:
            return self._change(proposal, {"calendar_candidates": self._candidates(written)}, AMBIGUOUS)
        if not written:
            return proposal
        ((event_id, invitation),) = written.items()
        invited = self.sender_of(invitation.source_mail_id)
        if not same_sender(sender, invited):
            question = SENDER.format(sender=sender or "unbekannt", invited=invited or "unbekannt")
            return Proposal.model_validate({
                **proposal.model_dump(mode="json"), "status": ProposalStatus.NEEDS_CLARIFICATION,
                "open_questions": list(dict.fromkeys([question, *proposal.open_questions]))})
        return self._change(proposal, {"target_event_id": event_id, "is_cancellation": True})

    @staticmethod
    def _candidates(written: dict[str, Proposal]) -> list[CalendarCandidate]:
        return [CalendarCandidate(event_id=event_id, title=other.title, start=other.start, end=other.end)
                for event_id, other in sorted(written.items())
                if other.start is not None and other.end is not None][:10]

    @staticmethod
    def _settled(proposal: Proposal) -> Proposal:
        return Proposal.model_validate({**proposal.model_dump(mode="json"), "status": ProposalStatus.ALREADY_EXISTS,
                                        "open_questions": [], "duplicate_match": DuplicateMatchInfo(
                                            source=DuplicateSource.ACTION_LEDGER, matched_title=proposal.title,
                                            details=SETTLED).model_dump(mode="json")})

    @staticmethod
    def _related(other: Proposal, proposal: Proposal, identity: InvitationIdentity) -> InvitationIdentity | None:
        """The other proposal's invitation if it is another mail's revision of the same event instance."""
        theirs = other.invitation
        if (theirs is None or other.source_mail_id == proposal.source_mail_id
                or other.status == ProposalStatus.MERGED or other.target_profile != proposal.target_profile
                or theirs.uid.casefold() != identity.uid.casefold()
                or not same_instance(theirs.recurrence_id, identity.recurrence_id)):
            return None
        return theirs

    @staticmethod
    def _stale(proposal: Proposal, newer: Proposal, sequence: int) -> Proposal:
        assert proposal.invitation is not None
        details = STALE.format(newer=sequence, older=proposal.invitation.sequence)
        return Proposal.model_validate({**proposal.model_dump(mode="json"), "status": ProposalStatus.ALREADY_EXISTS,
                                        "open_questions": [], "duplicate_match": DuplicateMatchInfo(
                                            source=DuplicateSource.ACTION_LEDGER, external_id=newer.external_id,
                                            external_link=newer.external_link, matched_title=newer.title,
                                            matched_time=newer.start, details=details).model_dump(mode="json")})

    @staticmethod
    def _change(proposal: Proposal, update: dict[str, object], question: str | None = None) -> Proposal:
        """A change of an existing entry; a cancellation stays one. Questions for the target are asked anew."""
        classification = (proposal.classification if proposal.classification == ProposalClassification.CANCELLATION
                          else ProposalClassification.CHANGE)
        changed = proposal.model_copy(update={"classification": classification, **update})
        kept = [item for item in proposal.open_questions if item not in TARGET_QUESTIONS]
        questions = list(dict.fromkeys([*([question] if question else []), *kept,
                                        *required_revision_questions(changed)]))
        status = ProposalStatus.NEEDS_CLARIFICATION if questions else proposal.status
        return Proposal.model_validate({**changed.model_dump(mode="json"), "open_questions": questions,
                                        "status": status})


__all__ = ["INVITED", "SENDER", "SETTLED", "STALE", "WRITTEN", "InvitationMatcher", "same_instance", "same_sender"]
