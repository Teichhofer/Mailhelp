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

Nothing is written here; every change still needs the user's confirmation of its version.
"""
from __future__ import annotations

from datetime import date, datetime

from .. import state_names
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
from .calendar_target import AMBIGUOUS

STALE = "Eine neuere Fassung dieser Einladung liegt bereits vor (Fassung {newer}, diese: {older}); sie ändert nichts."
WRITTEN = {ProposalStatus.CREATED, ProposalStatus.VERIFYING}
INVITED = {ProposalClassification.NEW, ProposalClassification.CHANGE}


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

    def assign(self, proposal: Proposal) -> Proposal:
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
        written = {other.external_id: other for _theirs, other in related
                   if other.status in WRITTEN and other.external_id}
        if len(written) == 1:
            ((event_id, _other),) = written.items()
            return self._change(proposal, {"target_event_id": event_id})
        if len(written) > 1:
            candidates = [CalendarCandidate(event_id=event_id, title=other.title, start=other.start, end=other.end)
                          for event_id, other in sorted(written.items())
                          if other.start is not None and other.end is not None][:10]
            return self._change(proposal, {"calendar_candidates": candidates}, AMBIGUOUS)
        if identity.recurrence_id is not None:
            moment = identity.recurrence_id
            return self._change(proposal, {"original_date": moment.date() if isinstance(moment, datetime) else moment})
        return proposal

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
        changed = proposal.model_copy(update={"classification": ProposalClassification.CHANGE, **update})
        questions = list(dict.fromkeys([*([question] if question else []), *proposal.open_questions,
                                        *required_revision_questions(changed)]))
        status = ProposalStatus.NEEDS_CLARIFICATION if questions else proposal.status
        return Proposal.model_validate({**changed.model_dump(mode="json"), "open_questions": questions,
                                        "status": status})


__all__ = ["INVITED", "STALE", "WRITTEN", "InvitationMatcher", "same_instance"]
