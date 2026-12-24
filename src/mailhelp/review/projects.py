"""10.4.1 (Planung 10.4, AP 31): projects – cases of one mailbox that share a unique reference.

A reference is a labelled number in the subject or text of a mail of a case: "Projekt-Nr. 2026-117",
"Az. 4 C 12/26", "Auftragsnummer A-5521". Only a value with a digit counts, so a sender, a word or a greeting is
never a reference; a shared sender or topic only supports a suggestion and never makes one. Two or more cases of
one mailbox with the same reference are offered as a project, with the mails the reference was found in as its
sources. A declined suggestion, and a case taken out of a project, stay away while that evidence is unchanged.

Everything shown is derived from the current cases: a mail taken out of a case, a deleted mail or a dissolved case
disappears from the project's sources, deadlines and counts at once. Mail content is untrusted: it is only
searched with a fixed pattern, never interpreted.
"""
from __future__ import annotations

import hashlib
import re
from collections import Counter
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import datetime
from email.utils import parseaddr
from zoneinfo import ZoneInfo

from ..domain.cases import Case, CaseState
from ..domain.mail import MailState
from ..domain.projects import Project, ProjectState
from ..notifications.follow_ups import FollowUpState
from ..persistence.storage import JsonStore
from . import cases
from .cases import CaseView, MemberView

STATE = "projects"
# Only the beginning of a long text is searched; a reference stands near the top.
MAX_TEXT = 20_000
MAX_REFERENCES = 10
_NUMBER = r"(?:nummer|[- ]?nr\.?)"
_LABEL = (r"(?:projekt" + _NUMBER + r"?|proj\.?" + _NUMBER + r"|aktenzeichen|az\.?|geschäftszeichen"
          r"|auftrags?" + _NUMBER + r"?|vorgangs" + _NUMBER + r"|project(?:\s+(?:no\.?|number))?"
          r"|ref(?:erence)?\.?(?:\s+no\.?)?|order\s+(?:no\.?|number)|file\s+(?:no\.?|number))")
# A value is one token, or several separated by single spaces where each further token begins with a digit or
# is a short capital court or register mark ("4 C 12/26"); the label must end where a word ends.
_TOKEN = r"[A-Za-z0-9][A-Za-z0-9./-]{0,38}"
_MORE = r"(?: (?:\d[A-Za-z0-9./-]{0,20}|(?-i:[A-Z]{1,3})(?= \d)))"
REFERENCE = re.compile(r"(?<!\w)" + _LABEL + r"(?![^\W\d_])\s*[:#]?\s*(?P<value>" + _TOKEN + _MORE + r"{0,4})",
                       re.IGNORECASE)


def load(store: JsonStore) -> ProjectState:
    return store.load_model(STATE, ProjectState, ProjectState())


def save(store: JsonStore, state: ProjectState) -> None:
    state.revision += 1
    store.save(STATE, state.model_dump(mode="json"))


def references(text: str) -> list[str]:
    """The labelled references of *text*, normalized (upper case, single spaces), in order and once each."""
    found: list[str] = []
    for match in REFERENCE.finditer(text[:MAX_TEXT]):
        value = match.group("value").rstrip("./-").upper()[:40]
        if len(value) < 3 or not any(char.isdigit() for char in value) or value in found:
            continue
        found.append(value)
        if len(found) == MAX_REFERENCES:
            break
    return found


def _text(mail: MailState) -> str:
    prepared = mail.prepared
    body = prepared.text if prepared is not None and prepared.text else ""
    headers = mail.display_headers
    return (headers.subject if headers else "") + "\n" + body


def _mails(store: JsonStore, case: Case) -> list[MailState]:
    """The mails of *case* that still exist; a task or event alone is no source of its mail."""
    ids = dict.fromkeys(member.mail_id for member in case.members if member.kind == "mail")
    return [mail for mail_id in ids if (mail := cases._mail(store, mail_id)) is not None]


def evidence(store: JsonStore, case: Case) -> dict[str, tuple[str, ...]]:
    """Reference -> the mails of *case* it was found in."""
    found: dict[str, list[str]] = {}
    for mail in _mails(store, case):
        for reference in references(_text(mail)):
            found.setdefault(reference, []).append(mail.id)
    return {reference: tuple(mail_ids) for reference, mail_ids in found.items()}


def evidence_key(account: str, reference: str, pairs: Iterable[tuple[str, str]]) -> str:
    """The key of a piece of evidence: the mailbox, the reference and which mail of which case carries it."""
    text = "|".join([account, reference, *sorted(f"{case_id}:{mail_id}" for case_id, mail_id in pairs)])
    return hashlib.sha256(text.encode()).hexdigest()[:32]


def _sender(mail: MailState) -> str:
    headers = mail.display_headers
    return parseaddr(headers.sender)[1].casefold() if headers else ""


def shared(store: JsonStore, items: Iterable[Case]) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Senders and topics that occur in at least two of the cases – supporting evidence only."""
    senders: Counter[str] = Counter()
    topics: Counter[str] = Counter()
    for case in items:
        mails = _mails(store, case)
        senders.update({address for mail in mails if (address := _sender(mail))})
        topics.update({topic for mail in mails if mail.relevance for topic in mail.relevance.topic_ids})
    return (tuple(sorted(name for name, count in senders.items() if count >= 2)),
            tuple(sorted(name for name, count in topics.items() if count >= 2)))


@dataclass(frozen=True)
class Source:
    case_id: str
    mail_id: str
    title: str


def _sources(store: JsonStore, found: Iterable[tuple[str, str]]) -> tuple[Source, ...]:
    return tuple(Source(case_id, mail_id, cases.subject_of(mail) or mail_id)
                 for case_id, mail_id in found if (mail := cases._mail(store, mail_id)) is not None)


def project_of(state: ProjectState, case_id: str) -> Project | None:
    return next((project for project in state.projects.values() if case_id in project.case_ids), None)


# --- suggestions -----------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class ProjectSuggestion:
    key: str
    account: str
    reference: str
    case_ids: tuple[str, ...]
    sources: tuple[Source, ...]
    participants: tuple[str, ...]
    topics: tuple[str, ...]


@dataclass(frozen=True)
class Addition:
    """A case outside every project that carries the reference of *project*."""

    project_id: str
    case_id: str
    key: str
    sources: tuple[Source, ...]


def suggestions(store: JsonStore, state: ProjectState,
                case_state: CaseState) -> tuple[list[ProjectSuggestion], list[Addition]]:
    """New projects (a reference in two or more free cases) and free cases that carry a project's reference."""
    assigned = {case_id for project in state.projects.values() for case_id in project.case_ids}
    groups: dict[tuple[str, str], list[tuple[Case, tuple[str, ...]]]] = {}
    for case in sorted(case_state.cases.values(), key=lambda item: (item.created_at, item.id)):
        if case.id in assigned:
            continue
        for reference, mail_ids in evidence(store, case).items():
            groups.setdefault((case.account, reference), []).append((case, mail_ids))
    owners = {(project.account, project.reference): project
              for project in sorted(state.projects.values(), key=lambda item: item.id, reverse=True)
              if project.reference}
    offered: list[ProjectSuggestion] = []
    additions: list[Addition] = []
    for (account, reference), found in sorted(groups.items()):
        owner = owners.get((account, reference))
        if owner is not None:
            for case, mail_ids in found:
                pairs = [(case.id, mail_id) for mail_id in mail_ids]
                key = evidence_key(account, reference, pairs)
                if owner.rejected.get(case.id) != key:
                    additions.append(Addition(owner.id, case.id, key, _sources(store, pairs)))
            continue
        if len(found) < 2:
            continue
        pairs = [(case.id, mail_id) for case, mail_ids in found for mail_id in mail_ids]
        key = evidence_key(account, reference, pairs)
        if key in state.dismissed:
            continue
        participants, topics = shared(store, (case for case, _ in found))
        offered.append(ProjectSuggestion(key, account, reference, tuple(case.id for case, _ in found),
                                         _sources(store, pairs), participants, topics))
    return offered, additions


# --- the view of a project -------------------------------------------------------------------------------------

@dataclass(frozen=True)
class ProjectView:
    project: Project
    cases: tuple[CaseView, ...]
    # The mails of the current cases that carry the project's reference.
    sources: tuple[Source, ...]
    # The earliest next deadline of its cases, with the case it belongs to.
    deadline: tuple[MemberView, Case] | None
    next_event: tuple[MemberView, Case] | None
    open_points: int
    participants: tuple[str, ...]
    topics: tuple[str, ...]


def _earliest(found: Iterable[tuple[MemberView, Case, datetime]]) -> tuple[MemberView, Case] | None:
    first = min(found, key=lambda entry: (entry[2], entry[0].title, entry[1].id), default=None)
    return (first[0], first[1]) if first is not None else None


def view(store: JsonStore, project: Project, case_state: CaseState, follow: FollowUpState, zone: ZoneInfo,
         now: datetime) -> ProjectView:
    # Only cases of the project's own mailbox are shown, whatever the stored list says.
    members = [case for case_id in project.case_ids
               if (case := case_state.cases.get(case_id)) is not None and case.account == project.account]
    views = tuple(cases.view(store, case, follow, zone, now) for case in members)
    found: list[tuple[str, str]] = []
    if project.reference:
        for case in members:
            found.extend((case.id, mail_id) for mail_id in evidence(store, case).get(project.reference, ()))
    deadline = _earliest((item.deadline, item.case, cases._moment(item.deadline.due, zone))
                         for item in views if item.deadline is not None and item.deadline.due is not None)
    event = _earliest((item.next_event, item.case, cases._moment(item.next_event.start, zone))
                      for item in views if item.next_event is not None and item.next_event.start is not None)
    participants, topics = shared(store, members)
    return ProjectView(project, views, _sources(store, found), deadline, event,
                       sum(len(item.open_points) for item in views), participants, topics)


def names(state: ProjectState) -> Mapping[str, str]:
    """Case id -> name of its project."""
    return {case_id: project.name for project in state.projects.values() for case_id in project.case_ids}


# --- retention -------------------------------------------------------------------------------------------------

def prune(store: JsonStore, state: ProjectState, exists: Iterable[str]) -> bool:
    """Drop cases that no longer exist and projects left empty; ``True`` when anything changed."""
    present = set(exists)
    changed = False
    for project_id, project in list(state.projects.items()):
        kept = [case_id for case_id in project.case_ids if case_id in present]
        rejected = {case_id: key for case_id, key in project.rejected.items() if case_id in present}
        if kept != project.case_ids or rejected != project.rejected:
            project.case_ids, project.rejected = kept, rejected
            changed = True
        if not project.case_ids:
            del state.projects[project_id]
            changed = True
    if changed:
        save(store, state)
    return changed


__all__ = ["REFERENCE", "STATE", "Addition", "ProjectSuggestion", "ProjectView", "Source", "evidence",
           "evidence_key", "load", "names", "project_of", "prune", "references", "save", "shared", "suggestions",
           "view"]
