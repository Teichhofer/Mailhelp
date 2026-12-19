"""9.12.1 (Planung 9.12, AP 44): an existing calendar entry that may be the proposed event in other words.

Exact identities come first and stay unchanged: the ledger of Mailhelp's own entries, the invitation UID and the
calendar matcher (or, without one, the identical title). Only when none of them finds the entry does this module
compare the entries of the same day deterministically – normalized title, time, place, the mail's sender among
the entry's participants and the mail thread – and name every reason that counted. Such a likeness never closes
a proposal by itself: it is shown as a possible match, and the user decides whether the event is created anyway
or is already in the calendar. Entries of another day are never compared, so equally named events of different
weeks stay apart.
"""
from __future__ import annotations

import re
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from email.utils import parseaddr
from typing import Any
from zoneinfo import ZoneInfo

from ..domain.event_titles import normalized, titles_related
from ..domain.proposal import DuplicateMatchInfo, DuplicateSource, Proposal
from ..external.contracts import CalendarOverlapEvent
from ..i18n import msg

# Points of each finding; a possible match needs MATCH points and a title or thread reason.
SAME_TITLE, RELATED_TITLE, SAME_THREAD = 3, 2, 3
SAME_TIME, NEAR_TIME, SAME_PLACE, SHARED_PEOPLE, SAME_CODE = 2, 1, 1, 1, 1
MATCH = 4
MAXIMUM = SAME_TITLE + SAME_THREAD + SAME_TIME + SAME_PLACE + SHARED_PEOPLE + SAME_CODE
NEAR = timedelta(hours=2)
_CODE = re.compile(r"(?<![\w])(\d{1,2}[a-z])(?![\w])")

REASONS = {
    "same_title": msg("gleicher Titel"),
    "related_title": msg("ähnlicher Titel"),
    "same_code": msg("gleiche Klasse oder Gruppe"),
    "same_time": msg("gleiche Uhrzeit"),
    "near_time": msg("Uhrzeit höchstens zwei Stunden entfernt"),
    "all_day": msg("beide ganztägig"),
    "same_place": msg("gleicher Ort"),
    "shared_people": msg("Absender der Mail nimmt teil"),
    "same_thread": msg("aus einer früheren Mail desselben Verlaufs angelegt"),
}
HEADING = msg("Möglicherweise schon im Kalender – bitte selbst entscheiden.")


@dataclass(frozen=True)
class Likeness:
    event: CalendarOverlapEvent
    score: int
    reasons: tuple[str, ...]


def _moment(raw: dict[str, str], zone: ZoneInfo) -> datetime | date | None:
    if "dateTime" in raw:
        return datetime.fromisoformat(raw["dateTime"]).astimezone(zone)
    return date.fromisoformat(raw["date"]) if "date" in raw else None


def _day(value: datetime | date) -> date:
    return value.date() if isinstance(value, datetime) else value


def _codes(title: str) -> frozenset[str]:
    return frozenset(_CODE.findall(normalized(title)))


def _place(left: str | None, right: str | None) -> bool:
    if not left or not right:
        return False
    return normalized(left) == normalized(right) or titles_related(left, right)


# The mail's thread as the application resolves it: (mail, ids of the day's entries) → ids Mailhelp created
# from mails of the same thread.
ThreadEvents = Callable[[Mapping[str, Any] | None, frozenset[str]], frozenset[str]]


def sender(mail: Mapping[str, Any] | None) -> tuple[str, ...]:
    """The sender's address of the analysed mail; none without one."""
    headers = (mail or {}).get("headers")
    raw = headers.get("from") if isinstance(headers, Mapping) else None
    address = parseaddr(raw)[1].casefold() if isinstance(raw, str) else ""
    return (address,) if "@" in address else ()


def likeness(proposal: Proposal, event: CalendarOverlapEvent, zone: str, *,
             people: Iterable[str] = (), thread_events: Iterable[str] = ()) -> Likeness | None:
    """The reasons *event* may be *proposal*; None for another day or too little in common."""
    assert proposal.start is not None
    local = ZoneInfo(zone)
    start = proposal.start.astimezone(local) if isinstance(proposal.start, datetime) else proposal.start
    existing = _moment(event.start, local)
    if existing is None or _day(existing) != _day(start):
        return None
    title = proposal.base_title or proposal.title
    found: list[tuple[str, int]] = []
    if normalized(title) == normalized(event.summary):
        found.append(("same_title", SAME_TITLE))
    elif titles_related(title, event.summary):
        found.append(("related_title", RELATED_TITLE))
    codes, other = _codes(title), _codes(event.summary)
    if codes and other and not codes & other:
        # "Elternabend 5b" and "Elternabend 7a" are two events, however similar the rest.
        return None
    if codes & other:
        found.append(("same_code", SAME_CODE))
    if isinstance(start, datetime) and isinstance(existing, datetime):
        if start == existing:
            found.append(("same_time", SAME_TIME))
        elif abs(start - existing) <= NEAR:
            found.append(("near_time", NEAR_TIME))
    elif not isinstance(start, datetime) and not isinstance(existing, datetime):
        found.append(("all_day", NEAR_TIME))
    if _place(proposal.location, event.location):
        found.append(("same_place", SAME_PLACE))
    if {person.casefold() for person in people} & set(event.attendees):
        found.append(("shared_people", SHARED_PEOPLE))
    if event.id in set(thread_events):
        found.append(("same_thread", SAME_THREAD))
    names = {name for name, _points in found}
    score = sum(points for _name, points in found)
    if score < MATCH or not names & {"same_title", "related_title", "same_thread"}:
        return None
    return Likeness(event, score, tuple(name for name, _points in found))


def best(proposal: Proposal, events: Iterable[CalendarOverlapEvent], zone: str, *,
         people: Iterable[str] = (), thread_events: Iterable[str] = ()) -> Likeness | None:
    """The most similar entry; on a tie the earlier one in the calendar's order."""
    people, thread_events = tuple(people), tuple(thread_events)
    found = [item for event in events
             if (item := likeness(proposal, event, zone, people=people, thread_events=thread_events)) is not None]
    return max(found, key=lambda item: item.score, default=None)


def match_info(found: Likeness, title: str) -> DuplicateMatchInfo:
    """The possible match as shown on the card: one line per reason, the score as share of the maximum."""
    lines = [str(HEADING), *(str(REASONS[name]) for name in found.reasons)]
    return DuplicateMatchInfo(source=DuplicateSource.GOOGLE_CALENDAR, external_id=found.event.id,
                              external_link=found.event.htmlLink, matched_title=found.event.summary or title,
                              similarity_score=round(found.score / MAXIMUM, 2), details="\n".join(lines))


def is_possible(proposal: Proposal) -> bool:
    """A possible match the user has not decided for this version yet."""
    match = proposal.duplicate_match
    return (match is not None and match.similarity_score is not None
            and proposal.explicit_duplicate_create_confirmed_version != proposal.version)


__all__ = ["Likeness", "ThreadEvents", "best", "is_possible", "likeness", "match_info", "sender"]
