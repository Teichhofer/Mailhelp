"""10.4.0 (Planung 10.4, AP 19): cases from the stored state – members, open points, deadline and suggestions.

Everything is derived from what is stored: proposals (with their own status), the mails and the follow-up
state (mail reply deadlines and done markers of 10.2.0). A case changes none of them. A conversation of at
least two stored mails of one mailbox that is not yet part of a case is offered as a suggestion; declining it
keeps it away until its mails change.
"""
from __future__ import annotations

import hashlib
import secrets
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date, datetime, time
from zoneinfo import ZoneInfo

from .. import state_names
from ..domain.cases import Case, CaseMember, CaseState, MemberKind
from ..domain.mail import MailState
from ..domain.proposal import Proposal, ProposalStatus
from ..notifications.follow_ups import ACTIVE, OPEN, FollowUpState, item_key
from ..persistence.proposals import ProposalRepository
from ..persistence.storage import CorruptState, JsonStore
from .threads import Thread, bare_subject

STATE = "cases"
# Shown as part of a case, but no longer anything to do.
SETTLED = frozenset({ProposalStatus.REJECTED, ProposalStatus.REMOVED, ProposalStatus.ALREADY_EXISTS,
                     ProposalStatus.FAILED})
_SETTLED_VALUES = frozenset(status.value for status in SETTLED)


def load(store: JsonStore) -> CaseState:
    return store.load_model(STATE, CaseState, CaseState())


def save(store: JsonStore, state: CaseState) -> None:
    state.revision += 1
    store.save(STATE, state.model_dump(mode="json"))


def new_id() -> str:
    return secrets.token_hex(16)


def _mail(store: JsonStore, mail_id: str) -> MailState | None:
    try:
        return store.peek_model(state_names.mail(mail_id), MailState)
    except CorruptState:
        return None


def account_of(mail: MailState) -> str:
    return mail.imap.account_id


def subject_of(mail: MailState) -> str:
    headers = mail.display_headers
    return bare_subject(headers.subject) if headers and headers.subject else ""


def _current(store: JsonStore, mail_id: str, proposal_id: str) -> Proposal | None:
    """The current version; a proposal merged into another one is shown as that one."""
    repository = ProposalRepository(store)
    try:
        proposal = repository.load_current(mail_id, proposal_id)
        if proposal is not None and proposal.status == ProposalStatus.MERGED and proposal.canonical_ref is not None:
            proposal = repository.load_current(proposal.canonical_ref.mail_id, proposal.canonical_ref.proposal_id)
    except CorruptState:
        return None
    return proposal


def members_of_mail(store: JsonStore, mail: MailState, now: datetime) -> list[CaseMember]:
    """A mail and its proposals that are still active (open or written), as new members."""
    found = [CaseMember(kind="mail", mail_id=mail.id, added_at=now)]
    for item in mail.proposals:
        proposal = _current(store, mail.id, item.id)
        if proposal is None or proposal.status not in ACTIVE or proposal.source_mail_id != mail.id:
            continue
        kind: MemberKind = "event" if proposal.kind == "event" else "task"
        found.append(CaseMember(kind=kind, mail_id=mail.id, proposal_id=proposal.id, added_at=now))
    return found


def case_of(state: CaseState, key: str) -> Case | None:
    return next((case for case in state.cases.values() if any(member.key == key for member in case.members)), None)


def titles(state: CaseState) -> dict[str, str]:
    """Member key -> title of its case, for the week overview."""
    return {member.key: case.title for case in state.cases.values() for member in case.members}


def add(case: Case, members: Iterable[CaseMember], now: datetime) -> int:
    """Add the members not yet in *case*; returns how many were added."""
    known = {member.key for member in case.members}
    added = [member for member in members if member.key not in known]
    case.members = [*case.members, *added]
    if added:
        case.updated_at = now
    return len(added)


# --- the view of a case ----------------------------------------------------------------------------------------

@dataclass(frozen=True)
class MemberView:
    key: str
    kind: MemberKind
    title: str
    href: str
    # A ProposalStatus value, "mail" for a mail and "missing" for a member that no longer exists.
    status: str
    responsibility: str = ""
    due: date | datetime | None = None
    start: date | datetime | None = None
    end: date | datetime | None = None
    done: bool = False
    # Something is still to be done: a decision, a task or a reply deadline.
    open: bool = False
    questions: int = 0


@dataclass(frozen=True)
class CaseView:
    case: Case
    members: tuple[MemberView, ...]
    open_points: tuple[MemberView, ...]
    # The earliest open task or reply deadline – the case's next deadline.
    deadline: MemberView | None
    # The next event that has not yet ended.
    next_event: MemberView | None
    responsibility: tuple[str, ...]


def moment(value: date | datetime, zone: ZoneInfo) -> datetime:
    return value if isinstance(value, datetime) else datetime.combine(value, time(23, 59), zone)


def _member(store: JsonStore, member: CaseMember, follow: FollowUpState) -> MemberView:
    if member.kind == "mail":
        mail = _mail(store, member.mail_id)
        if mail is None:
            return MemberView(member.key, "mail", "", f"/mail/{member.mail_id}", "missing")
        deadline = follow.mails.get(member.mail_id)
        done = member.key in follow.done
        return MemberView(member.key, "mail", subject_of(mail) or member.mail_id, f"/mail/{member.mail_id}", "mail",
                          due=deadline.due if deadline else None, done=done,
                          open=deadline is not None and not done)
    proposal = _current(store, member.mail_id, member.proposal_id)
    if proposal is None:
        return MemberView(member.key, member.kind, "", f"/vorschlag/{member.mail_id}/{member.proposal_id}", "missing")
    key = item_key(member.kind, proposal.source_mail_id, proposal.id)
    done = key in follow.done or member.key in follow.done
    live = proposal.status not in SETTLED
    # Marked done (10.2.0 follow-ups), nothing is left to do – also no decision about a task already done.
    decision = proposal.status in OPEN and not done
    task = member.kind == "task" and live and not done
    return MemberView(member.key, member.kind, proposal.title, f"/vorschlag/{proposal.source_mail_id}/{proposal.id}",
                      proposal.status.value, proposal.responsibility, due=proposal.due, start=proposal.start,
                      end=proposal.end, done=done, open=decision or task, questions=len(proposal.open_questions))


def views_of_mail(store: JsonStore, mail: MailState, follow: FollowUpState, now: datetime) -> list[MemberView]:
    """10.6.4: a mail and its active proposals as they would appear in a case, without one."""
    return [_member(store, member, follow) for member in members_of_mail(store, mail, now)]


def view(store: JsonStore, case: Case, follow: FollowUpState, zone: ZoneInfo, now: datetime) -> CaseView:
    # A merged proposal is shown as the one it was merged into; a member appears once.
    shown: dict[str, MemberView] = {}
    for member in case.members:
        item = _member(store, member, follow)
        shown.setdefault(item.key if item.status == "missing" else item.href, item)
    members = tuple(shown.values())
    open_points = tuple(item for item in members if item.open)
    dated = [(moment(item.due, zone), item.title, item) for item in open_points
             if item.due is not None and item.kind in {"task", "mail"}]
    deadline = min(dated, key=lambda entry: entry[:2])[2] if dated else None
    events = [(moment(item.start, zone), item.title, item) for item in members
              if item.kind == "event" and item.start is not None and item.status not in _SETTLED_VALUES
              and moment(item.end or item.start, zone) >= now]
    next_event = min(events, key=lambda entry: entry[:2])[2] if events else None
    responsible = [item.responsibility for item in (open_points or members) if item.responsibility]
    return CaseView(case, members, open_points, deadline, next_event, tuple(dict.fromkeys(sorted(responsible))))


# --- suggestions -----------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Suggestion:
    key: str
    title: str
    account: str
    mail_ids: tuple[str, ...]
    members: tuple[CaseMember, ...]


def suggestion_key(account: str, mail_ids: Iterable[str]) -> str:
    return hashlib.sha256("|".join([account, *sorted(mail_ids)]).encode()).hexdigest()[:32]


def suggestions(store: JsonStore, state: CaseState, threads: Mapping[str, Thread], now: datetime) -> list[Suggestion]:
    """Every conversation of at least two stored mails none of which is part of a case yet, unless declined."""
    taken = {member.mail_id for case in state.cases.values() for member in case.members}
    seen: set[tuple[str, ...]] = set()
    found = []
    for thread in threads.values():
        mail_ids = tuple(mail_id for mail_id in thread.mail_ids if not mail_id.startswith("sent-"))
        if mail_ids in seen:
            continue
        seen.add(mail_ids)
        mails = [mail for mail_id in mail_ids if (mail := _mail(store, mail_id)) is not None]
        if len(mails) < 2 or any(mail.id in taken for mail in mails):
            continue
        # A conversation never spans two mailboxes (``review.threads``), so its first mail names the account.
        account = account_of(mails[0])
        key = suggestion_key(account, (mail.id for mail in mails))
        if key in state.dismissed:
            continue
        members = tuple(member for mail in mails for member in members_of_mail(store, mail, now))
        title = next((subject for mail in mails if (subject := subject_of(mail))), mails[0].id)
        found.append(Suggestion(key, title[:200], account, tuple(mail.id for mail in mails), members))
    return sorted(found, key=lambda item: item.title.casefold())


# --- retention -------------------------------------------------------------------------------------------------

def prune(store: JsonStore, state: CaseState, exists: Iterable[str]) -> bool:
    """Drop members of mails that no longer exist and cases left empty; ``True`` when anything changed."""
    present = set(exists)
    changed = False
    for case_id, case in list(state.cases.items()):
        kept = [member for member in case.members if member.mail_id in present]
        if len(kept) != len(case.members):
            changed = True
            case.members = kept
        if not case.members:
            del state.cases[case_id]
            changed = True
    if changed:
        save(store, state)
    return changed


__all__ = ["SETTLED", "STATE", "CaseView", "MemberView", "Suggestion", "account_of", "add", "case_of", "load",
           "members_of_mail", "moment", "new_id", "prune", "save", "subject_of", "suggestion_key", "suggestions",
           "titles", "view", "views_of_mail"]
