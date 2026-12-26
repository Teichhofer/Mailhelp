"""10.6.4 (Planung 10.6, AP 45a): which stored mails belong to one entry of a calendar, and why.

Only reading: no write service, no AI and no provider is called, and nothing is assigned. A mail belongs to an entry

* because a proposal from it created, changes or cancels exactly this entry - same target profile, provider, calendar
  and entry id. A write receipt must name the same account; an equal id in another account proves nothing;
* because its invitation carries the UID of the entry and names the same occurrence by its *original* start, or the
  whole series. A moved occurrence therefore keeps its mails, and its neighbours keep theirs.

What is not certain is a candidate for the user to choose: an entry the calendar search only found similar, or an
invitation with the same UID from another sender. A similar title alone is nothing. Choosing opens the mail for this
view and stores nothing.

The case and the conversation of a certain mail follow as context, without their documents: those may belong to
another event of the same case. Every mail is looked at again before it is returned; a mail that is gone, or a sent
message whose release was withdrawn, leaves neither its subject nor a file name behind.
"""
from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass, replace
from datetime import date, datetime
from typing import Literal
from zoneinfo import ZoneInfo

from .. import state_names
from ..domain.cases import CaseState
from ..domain.mail import MailState
from ..domain.proposal import InvitationIdentity, Proposal, ProposalKind, ProposalStatus
from ..domain.verification import OPERATIONS, WriteVerification, operation_id
from ..notifications import follow_ups
from ..persistence.proposals import ProposalIndex
from ..persistence.storage import CorruptState, JsonStore
from ..processing.attachments import AttachmentCache
from ..proposals.invitation_match import same_instance, same_sender
from . import cases
from .calendar_day import Interval, interval
from .calendar_merge import CHECKING, OPEN
from .threads import Thread

Reason = Literal["created", "change", "cancellation", "invitation", "series", "similar", "other_sender", "case",
                 "thread"]
ChangeState = Literal["confirmed", "open", "checking", "newer_invitation", "older_invitation", "moved", "deviation"]
MAX_CONTEXT = 20
_WRITTEN = frozenset({ProposalStatus.VERIFYING, ProposalStatus.CREATED})
_DEAD = frozenset({ProposalStatus.MERGED, ProposalStatus.SIMULATED})


@dataclass(frozen=True)
class EventIdentity:
    """One occurrence in one calendar of one account; internal, never shown and never part of an address."""

    provider: str
    account: str
    target: str
    event_id: str
    profiles: tuple[int, ...]
    span: Interval
    uid: str = ""
    # Entry of a series: the id of the series and the start this occurrence had originally.
    series: str = ""
    original: date | datetime | None = None


@dataclass(frozen=True)
class Document:
    """An attachment that can be opened right now; the file itself is checked again when it is."""

    index: int
    filename: str
    preview: bool
    original: bool


@dataclass(frozen=True)
class MailSource:
    mail_id: str
    sender: str
    subject: str
    received: datetime
    reason: Reason
    documents: tuple[Document, ...] = ()


@dataclass(frozen=True)
class Change:
    """One step in the history of the entry; ``before`` and ``after`` as far as they are known."""

    state: ChangeState
    before: Interval | None = None
    after: Interval | None = None
    mail_id: str = ""
    href: str = ""
    at: datetime | None = None


@dataclass(frozen=True)
class OpenPoint:
    title: str
    href: str
    due: date | datetime | None = None
    case_id: str = ""


@dataclass(frozen=True)
class EventContext:
    sources: tuple[MailSource, ...] = ()
    candidates: tuple[MailSource, ...] = ()
    related: tuple[MailSource, ...] = ()
    changes: tuple[Change, ...] = ()
    open_points: tuple[OpenPoint, ...] = ()
    # Id and title of the cases the certain mails belong to.
    cases: tuple[tuple[str, str], ...] = ()
    targets: tuple[tuple[str, str, int], ...] = ()


def _evidence(proposal: Proposal) -> bool:
    """Whether a proposal can say anything about an entry of a calendar."""
    return proposal.kind == ProposalKind.EVENT and proposal.status not in _DEAD and bool(
        proposal.external_id or proposal.target_event_id or proposal.invitation or proposal.calendar_candidates
        or proposal.duplicate_match)


@dataclass(frozen=True)
class _Match:
    proposal: Proposal
    reason: Reason
    record: WriteVerification | None = None

    @property
    def certain(self) -> bool:
        return self.reason not in {"similar", "other_sender"}


class EventContexts:
    def __init__(self, store: JsonStore, threads: Callable[[str], Thread | None] = lambda mail_id: None) -> None:
        self.store, self.threads = store, threads
        self.index = ProposalIndex(store, _evidence)

    # --- the mails of an entry ---------------------------------------------------------------------------------

    def _record(self, proposal: Proposal) -> WriteVerification | None:
        for operation in OPERATIONS:
            name = state_names.write_verification(
                operation_id(proposal.source_mail_id, proposal.id, proposal.version, operation))
            try:
                record = self.store.peek_model(name, WriteVerification)
            except CorruptState:
                continue
            if record is not None:
                return record
        return None

    def _bound(self, proposal: Proposal, entry: EventIdentity) -> _Match | None:
        """The proposal if it was made for the entry's calendar, still as a mere candidate."""
        if (proposal.target_profile not in entry.profiles or proposal.target != entry.target
                or proposal.target_provider not in {"", entry.provider}):
            return None
        record = self._record(proposal)
        if record is not None and (record.target.provider, record.target.account, record.target.container) != (
                entry.provider, entry.account, entry.target):
            return None  # written to another account or calendar that merely uses the same id
        return _Match(proposal, "similar", record)

    @staticmethod
    def _direct(proposal: Proposal, entry: EventIdentity) -> Reason | None:
        """The proposal names exactly this entry or the series it belongs to."""
        if (proposal.external_id or proposal.target_event_id) not in {entry.event_id, entry.series or entry.event_id}:
            return None
        if proposal.is_cancellation:
            return "cancellation"
        return "created" if proposal.target_event_id is None else "change"

    @staticmethod
    def _invited(invitation: InvitationIdentity | None, known: list[tuple[str, date | datetime | None]]
                 ) -> Reason | None:
        """The invitation names the same occurrence, or the whole series, of a known UID."""
        if invitation is None:
            return None
        starts = [start for uid, start in known if uid.casefold() == invitation.uid.casefold()]
        if any(same_instance(invitation.recurrence_id, start) for start in starts):
            return "invitation"
        return "series" if starts and invitation.recurrence_id is None else None

    @staticmethod
    def _similar(proposal: Proposal, entry: EventIdentity) -> bool:
        """The calendar search once found this entry for a proposal that is not bound to any."""
        found = {item.event_id for item in proposal.calendar_candidates}
        if proposal.duplicate_match is not None:
            found.add(proposal.duplicate_match.external_id or "")
        return not (proposal.external_id or proposal.target_event_id) and entry.event_id in found

    def _state(self, mail_id: str) -> MailState | None:
        try:
            return self.store.peek_model(state_names.mail(mail_id), MailState)
        except CorruptState:
            return None

    def _sender(self, mail_id: str) -> str:
        state = self._state(mail_id)
        return state.display_headers.sender if state is not None and state.display_headers is not None else ""

    def _matches(self, entry: EventIdentity) -> list[_Match]:
        bound = [match for proposal in self.index.current() if (match := self._bound(proposal, entry)) is not None]
        direct = [replace(match, reason=reason) for match in bound
                  if (reason := self._direct(match.proposal, entry)) is not None]
        # An entry Mailhelp created has a UID of its own; its first invitation then names the one of the sender.
        uids = [(entry.uid, entry.original)] if entry.uid else []
        uids += [(match.proposal.invitation.uid, match.proposal.invitation.recurrence_id) for match in direct
                 if match.proposal.invitation is not None]
        taken = {id(match.proposal) for match in direct}
        rest = [match for match in bound if id(match.proposal) not in taken]
        invited = [replace(match, reason=reason) for match in rest
                   if (reason := self._invited(match.proposal.invitation, uids)) is not None]
        taken |= {id(match.proposal) for match in invited}
        similar = [match for match in rest if id(match.proposal) not in taken and self._similar(match.proposal, entry)]
        # An invitation counts for certain only from the sender the entry is already known from.
        known = [sender for match in direct if (sender := self._sender(match.proposal.source_mail_id))]
        if not known and invited:
            senders = [self._sender(match.proposal.source_mail_id) for match in invited]
            if all(same_sender(senders[0], sender) for sender in senders):
                known = senders[:1]
        checked = [match if any(same_sender(self._sender(match.proposal.source_mail_id), sender) for sender in known)
                   else replace(match, reason="other_sender") for match in invited]
        return [*direct, *checked, *similar]

    # --- reading a mail ----------------------------------------------------------------------------------------

    def _documents(self, state: MailState) -> tuple[Document, ...]:
        content = state.prepared
        if content is None or content.text is None:
            return ()  # retention removed the content; nothing of it can be opened any more
        cache = AttachmentCache(self.store)
        originals = cache.originals(state.id)
        found = []
        for index, item in enumerate(content.extracted_attachments):
            preview = item.preview is not None and cache.present(state.id, f"{item.preview.index}.jpg")
            original = index in originals and cache.present(state.id, f"original-{index}.bin")
            if preview or original:
                found.append(Document(index, item.filename, preview, original))
        return tuple(found)

    def _source(self, mail_id: str, reason: Reason, documents: bool) -> MailSource | None:
        state = self._state(mail_id)
        if state is None:
            return None
        headers = state.display_headers
        received = state.created_at
        stamp = state.prepared.received if state.prepared is not None else None
        if stamp is not None:
            try:
                received = datetime.fromisoformat(stamp)
            except ValueError:
                pass  # keeps the time Mailhelp first saw the mail
        if received.tzinfo is None:
            received = received.replace(tzinfo=state.created_at.tzinfo)
        return MailSource(mail_id, headers.sender if headers else "", headers.subject if headers else "", received,
                          reason, self._documents(state) if documents else ())

    def _sources(self, wanted: Iterable[tuple[str, Reason]], *, documents: bool = True) -> tuple[MailSource, ...]:
        """Every readable mail once, newest first; the first reason given for a mail stays."""
        reasons: dict[str, Reason] = {}
        for mail_id, reason in wanted:
            reasons.setdefault(mail_id, reason)
        found = [source for mail_id, reason in reasons.items()
                 if (source := self._source(mail_id, reason, documents)) is not None]
        return tuple(sorted(found, key=lambda item: (item.received, item.mail_id), reverse=True))

    # --- history, open points and context ----------------------------------------------------------------------

    @staticmethod
    def _changes(matches: list[_Match], entry: EventIdentity) -> tuple[Change, ...]:
        """What is known about earlier times: confirmed changes first, then what is open or contradicts."""
        done: list[Change] = []
        waiting: list[Change] = []
        written: list[_Match] = []
        for match in matches:
            proposal = match.proposal
            href = f"/vorschlag/{proposal.source_mail_id}/{proposal.id}"
            after = interval(proposal.start, proposal.end) if proposal.start is not None else None
            previous = proposal.previous_interval
            before = interval(previous.start, previous.end) if previous is not None else None
            if proposal.status in _WRITTEN and match.reason not in {"series", "other_sender"}:
                written.append(match)
                if match.reason == "change" and before is not None and before != after:
                    receipt = match.record.receipt if match.record is not None else None
                    done.append(Change("confirmed", before, after, proposal.source_mail_id, href,
                                       receipt.written_at if receipt is not None else proposal.created_at))
            elif proposal.status in OPEN | CHECKING:
                waiting.append(Change("open" if proposal.status in OPEN else "checking", before, after,
                                      proposal.source_mail_id, href, proposal.created_at))
        revisions = {match.proposal.source_mail_id: match.proposal.invitation.sequence for match in written
                     if match.proposal.invitation is not None}
        if revisions:
            newest = max(revisions.values())
            for match in matches:
                proposal, invitation = match.proposal, match.proposal.invitation
                if (invitation is None or match in written or proposal.status in OPEN | CHECKING
                        or invitation.sequence == newest):
                    continue
                waiting.append(Change("newer_invitation" if invitation.sequence > newest else "older_invitation",
                                      None, interval(proposal.start, proposal.end) if proposal.start else None,
                                      proposal.source_mail_id, f"/vorschlag/{proposal.source_mail_id}/{proposal.id}",
                                      proposal.created_at))
        done.sort(key=lambda item: item.at.timestamp() if item.at is not None else 0.0, reverse=True)
        first = interval(entry.original, entry.original) if entry.original is not None else None
        if first is not None and not done and (first.start, first.first) != (entry.span.start, entry.span.first):
            done.append(Change("moved", first, entry.span))
        latest = max(written, key=_age, default=None)
        if latest is not None and latest.proposal.start is not None and not latest.proposal.is_cancellation:
            stated = interval(latest.proposal.start, latest.proposal.end)
            if stated != entry.span and entry.event_id == (latest.proposal.external_id
                                                           or latest.proposal.target_event_id):
                waiting.append(Change("deviation", stated, entry.span, latest.proposal.source_mail_id,
                                      f"/vorschlag/{latest.proposal.source_mail_id}/{latest.proposal.id}"))
        return (*done, *waiting)

    def _related(self, state: CaseState, mails: tuple[MailSource, ...]) -> list[tuple[str, Reason]]:
        """The other mails of the cases and conversations of *mails*, within the same mailbox."""
        own = {source.mail_id for source in mails}
        found: list[tuple[str, Reason]] = []
        for source in mails:
            mail = self._state(source.mail_id)
            assert mail is not None  # it was just read as a source
            case = cases.case_of(state, follow_ups.item_key("mail", source.mail_id))
            for member in case.members if case is not None else ():
                other = self._state(member.mail_id)
                if other is not None and cases.account_of(other) == cases.account_of(mail):
                    found.append((member.mail_id, "case"))
            thread = self.threads(source.mail_id)
            found.extend((mail_id, "thread") for mail_id in (thread.mail_ids if thread is not None else ())
                         if not mail_id.startswith("sent-"))
        # A mail of the case is named as such, even if it is also part of the conversation.
        return sorted((item for item in found if item[0] not in own), key=lambda item: item[1] != "case")

    def _open_points(self, state: CaseState, mails: tuple[MailSource, ...], zone: ZoneInfo,
                     now: datetime) -> tuple[list[OpenPoint], list[tuple[str, str]]]:
        """Open tasks and reply deadlines of the mails and their cases; each once, the earliest first."""
        follow = follow_ups.load(self.store)
        points: dict[str, OpenPoint] = {}
        named: list[tuple[str, str]] = []
        for source in mails:
            case = cases.case_of(state, follow_ups.item_key("mail", source.mail_id))
            if case is not None and (case.id, case.title) not in named:
                named.append((case.id, case.title))
                for item in cases.view(self.store, case, follow, zone, now).open_points:
                    if item.kind != "event":
                        points.setdefault(item.href, OpenPoint(item.title, item.href, item.due, case.id))
            mail = self._state(source.mail_id)
            assert mail is not None
            for item in cases.views_of_mail(self.store, mail, follow, now):
                if item.open and item.kind != "event":
                    points.setdefault(item.href, OpenPoint(item.title, item.href, item.due))
        ordered = sorted(points.values(), key=lambda item: (
            item.due is None, cases.moment(item.due, zone).timestamp() if item.due is not None else 0.0, item.title))
        return ordered, named

    def of(self, entry: EventIdentity, zone: ZoneInfo, now: datetime, chosen: str = "") -> EventContext:
        """Everything the stored state proves about *entry*; *chosen* is a candidate the user opened."""
        matches = self._matches(entry)
        certain = [match for match in matches if match.certain]
        possible = [match for match in matches if not match.certain]
        picked = [match for match in possible if match.proposal.source_mail_id == chosen]
        used = certain + picked
        wanted: list[tuple[str, Reason]] = [(match.proposal.source_mail_id, match.reason) for match in used]
        wanted += [(source.mail_id, match.reason) for match in used for source in match.proposal.sources]
        sources = self._sources(wanted)
        shown = {source.mail_id for source in sources}
        candidates = self._sources([(match.proposal.source_mail_id, match.reason) for match in possible
                                    if match.proposal.source_mail_id not in shown], documents=False)
        state = cases.load(self.store)
        related = self._sources(self._related(state, sources), documents=False)[:MAX_CONTEXT]
        points, named = self._open_points(state, sources, zone, now)
        readable = [match for match in used if match.proposal.source_mail_id in shown]
        return EventContext(sources, candidates, related, self._changes(readable, entry), tuple(points), tuple(named),
                            tuple((m.proposal.source_mail_id, m.proposal.id, m.proposal.version)
                                  for m in readable if m.certain))


def _age(match: _Match) -> tuple[bool, float, int]:
    """A change was written after the creation it changes; among equals the later one counts."""
    created = match.proposal.created_at
    return (match.proposal.target_event_id is not None, created.timestamp() if created is not None else 0.0,
            match.proposal.version)


__all__ = ["Change", "Document", "EventContext", "EventContexts", "EventIdentity", "MailSource", "OpenPoint"]
