"""9.11.5 (Planung 9.11, AP 33): answers to questions about the own mail archive, from evidence only.

A question is answered from the mails the user allowed (``ArchiveSources``: mailboxes, months back and ahead),
never from the product help. Evidence are the events recognised in mails – grouped with their later moves and
cancellations (9.11.1, 9.11.2), so the latest valid information wins – and matching mails. Each piece of
evidence names its mail, its date and what makes it uncertain. Without evidence the question stays open.

Only these excerpts may reach the configured model (step ``archive_question``, once the operator released its
template); its answer must cite them and is shown above them, never instead of them. Nothing here writes.
"""
from __future__ import annotations

import calendar
import hashlib
import re
from collections.abc import Callable, Iterable
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta
from typing import TYPE_CHECKING, Any
from zoneinfo import ZoneInfo

from ..domain.archive_questions import ArchiveSources
from ..domain.proposal import Proposal, ProposalKind
from ..i18n import current
from .search import fold

if TYPE_CHECKING:
    from ..processing.analysis import Analyzer

MAX_QUESTION = 300
MAX_EVENTS = 8
MAX_MAILS = 5
EXCERPT = 300
CACHE = 10
STEM = 5
_HIDDEN = frozenset({"rejected", "merged", "removed"})
# Words of a question that say nothing about what is looked for (folded).
_STOP = frozenset(fold(word) for word in """
welche welcher welches wann wo wer was wie gibt gibts es habe hat haben ist sind war waren der die das den dem
des ein eine einen einem einer im in am an auf aus bei mit von vom zu zum zur für und oder noch schon mir mich
mein meine meinen ich wir uns unser unsere du dir dein deine alle alles kommenden kommende nächsten nächste
nächster diesen diese dieser diesem letzten vergangenen monat monats woche heute morgen jahr stehen steht
which what when where who how is are was were the a an in on at for of to and or my me we our us you your all
next this last month week today tomorrow year any there do does did have has mail mails email emails nachricht
schrieb schreibt geschrieben wrote write written message
""".split())
_EVENTS = ("termin", "veranstaltung", "event", "appointment", "treffen", "meeting")


@dataclass(frozen=True)
class Period:
    start: date
    end: date
    named: bool  # the question named it ("nächsten Monat"); otherwise the whole allowed window


def _month(day: date, offset: int) -> tuple[date, date]:
    years, month = divmod(day.month - 1 + offset, 12)
    first = date(day.year + years, month + 1, 1)
    return first, first.replace(day=calendar.monthrange(first.year, first.month)[1])


def _named(text: str, today: date) -> tuple[date, date] | None:
    monday = today - timedelta(days=today.weekday())
    patterns: list[tuple[str, Callable[[], tuple[date, date]]]] = [
        (r"\b(naechsten|kommenden) monat|\bnext month", lambda: _month(today, 1)),
        (r"\b(diesen|diesem) monat|\bthis month", lambda: _month(today, 0)),
        (r"\b(letzten|vergangenen) monat|\blast month", lambda: _month(today, -1)),
        (r"\b(naechste|kommende|naechsten) woche|\bnext week",
         lambda: (monday + timedelta(days=7), monday + timedelta(days=13))),
        (r"\b(diese|dieser) woche|\bthis week", lambda: (monday, monday + timedelta(days=6))),
        (r"\bmorgen\b|\btomorrow", lambda: (today + timedelta(days=1), today + timedelta(days=1))),
        (r"\bheute\b|\btoday", lambda: (today, today)),
    ]
    return next((span() for pattern, span in patterns if re.search(pattern, text)), None)


def period(question: str, today: date, sources: ArchiveSources) -> Period:
    """The time span a question names, limited to the allowed window; without one, the whole window."""
    earliest = today - timedelta(days=31 * sources.months_back)
    latest = today + timedelta(days=31 * sources.months_ahead)
    named = _named(fold(question), today)
    if named is None:
        return Period(earliest, latest, False)
    return Period(max(named[0], earliest), min(named[1], latest), True)


def _topic(word: str) -> str:
    """A word without the event word in it: "schultermine" looks for "schul", "termine" for nothing."""
    for event in _EVENTS:
        if event in word:
            return word[:word.index(event)]
    return word


def words(question: str) -> list[str]:
    """What the question looks for: its words without question words, time phrases and event words."""
    found = (_topic(word) for word in re.findall(r"\w+", fold(question)) if word not in _STOP)
    return [word for word in found if len(word) > 2 and not word.isdigit()]


def asks_for_events(question: str) -> bool:
    text = fold(question)
    return any(word in text for word in _EVENTS)


def _match(word: str, text: str) -> bool:
    """A word matches a word of the text containing its first five letters, also inside a compound
    ("Schultermine" – "Grundschule"), or one whose first five letters it contains."""
    stem = word[:STEM]
    return any(stem in token or (len(token) >= STEM and token[:STEM] in word) for token in re.findall(r"\w+", text))


@dataclass(frozen=True)
class Evidence:
    """One source of an answer: a mail, what it says and how sure that is."""

    id: str
    mail_id: str
    kind: str  # "event" or "mail"
    title: str
    when: date | datetime | None
    received: datetime | None
    state: str = "valid"  # valid | moved | cancelled
    previous: date | datetime | None = None
    excerpt: str = ""
    uncertain: tuple[str, ...] = ()
    # Every mail this rests on (the invitation, its move, its cancellation).
    mails: tuple[str, ...] = ()
    # 10.5.3: found by meaning (``review.meaning``); the excerpt is then the statement of the mail.
    by_meaning: bool = False

    @property
    def href(self) -> str:
        return f"/mail/{self.mail_id}"

    def payload(self) -> dict[str, Any]:
        """What the model may see of it: no addresses, no full text."""
        return {"id": self.id, "kind": self.kind, "title": self.title[:200], "state": self.state,
                "date": self.when.isoformat() if self.when else None,
                "previous_date": self.previous.isoformat() if self.previous else None,
                "received": self.received.date().isoformat() if self.received else None,
                "excerpt": self.excerpt, "uncertain": list(self.uncertain)}


def _day(value: date | datetime | None, zone: ZoneInfo) -> date | None:
    if isinstance(value, datetime):
        return value.astimezone(zone).date()
    return value


def _keys(item: Proposal) -> set[str]:
    keys = {f"entry:{value}" for value in (item.external_id, item.target_event_id) if value}
    if item.invitation is not None:
        keys.add(f"uid:{item.invitation.uid}|{item.invitation.recurrence_id}")
    return keys


def groups(items: list[Proposal]) -> list[list[Proposal]]:
    """Proposals of one event: the same invitation, or a change aimed at the entry another one created."""
    parent = list(range(len(items)))

    def root(index: int) -> int:
        while parent[index] != index:
            index = parent[index]
        return index

    owner: dict[str, int] = {}
    for index, item in enumerate(items):
        for key in sorted(_keys(item)):
            if key in owner:
                parent[root(index)] = root(owner[key])
            else:
                owner[key] = index
    grouped: dict[int, list[Proposal]] = {}
    for index, item in enumerate(items):
        grouped.setdefault(root(index), []).append(item)
    return list(grouped.values())


def _received(mail: dict[str, Any]) -> datetime:
    return datetime.fromisoformat(mail["received"] or mail["updated"])


def _state(group: list[Proposal]) -> tuple[str, date | datetime | None, date | datetime | None]:
    """State, valid date and earlier date of an event from its newest proposal."""
    latest = group[-1]
    earlier = [item.start for item in group[:-1] if item.start is not None]
    before = latest.previous_interval.start if latest.previous_interval else earlier[-1] if earlier else None
    if latest.is_cancellation:
        return "cancelled", before or latest.start, None
    if before is not None and before != latest.start:
        return "moved", latest.start, before
    return "valid", latest.start, None


def _doubts(latest: Proposal) -> tuple[str, ...]:
    found = []
    if latest.status.value in {"pending_confirmation", "needs_clarification"}:
        found.append("open")
    if latest.certainty.value != "certain" or latest.calendar_candidates:
        found.append("ambiguous")
    return tuple(found)


def events(proposals: Iterable[Proposal], mails: dict[str, dict[str, Any]], wanted: list[str], span: Period,
           zone: ZoneInfo) -> list[Evidence]:
    """The latest valid state of every matching event in the period; a later mail wins over an earlier one."""
    known = [item for item in proposals if item.kind == ProposalKind.EVENT and item.source_mail_id in mails
             and item.status.value not in _HIDDEN]
    found = []
    for group in groups(known):
        group.sort(key=lambda item: (_received(mails[item.source_mail_id]),
                                     item.invitation.sequence if item.invitation else 0))
        text = fold(" ".join(
            part for item in group for part in (item.title, item.description, item.location or "",
                                                mails[item.source_mail_id]["subject"],
                                                " ".join(mails[item.source_mail_id]["topics"]))))
        if not all(_match(word, text) for word in wanted):
            continue
        state, when, previous = _state(group)
        day = _day(when, zone)
        if day is None or not span.start <= day <= span.end:
            continue
        latest = group[-1]
        found.append(Evidence(
            id="", mail_id=latest.source_mail_id, kind="event", title=latest.title, when=when,
            received=_received(mails[latest.source_mail_id]), state=state, previous=previous,
            excerpt=" ".join(latest.evidence.split())[:EXCERPT], uncertain=_doubts(latest),
            mails=tuple(dict.fromkeys(item.source_mail_id for item in group))))
    found.sort(key=lambda item: (_day(item.when, zone), item.title))
    return found[:MAX_EVENTS]


def mail_hits(mails: dict[str, dict[str, Any]], wanted: list[str], span: Period, skip: set[str],
              zone: ZoneInfo) -> list[Evidence]:
    """Mails received in the period whose subject, summary or text contain every word."""
    if not wanted:
        return []
    found = []
    for item in mails.values():
        if item["id"] in skip or not item["received"]:
            continue
        received = datetime.fromisoformat(item["received"])
        if not span.start <= received.astimezone(zone).date() <= span.end:
            continue
        if all(_match(word, item["meta_folded"] + " " + item["content_folded"]) for word in wanted):
            text = " ".join(item["summary"].split()) or item["subject"]
            found.append(Evidence(id="", mail_id=item["id"], kind="mail", title=item["subject"], when=None,
                                  received=received, excerpt=text[:EXCERPT], mails=(item["id"],)))
    found.sort(key=lambda item: (item.received, item.mail_id), reverse=True)
    return found[:MAX_MAILS]


def numbered(items: list[Evidence]) -> tuple[Evidence, ...]:
    return tuple(replace(item, id=f"q{index}") for index, item in enumerate(items, start=1))


@dataclass(frozen=True)
class Answer:
    """A question with its evidence and, if the model answered, its cited text."""

    question: str
    span: Period
    evidence: tuple[Evidence, ...]
    text: str = ""
    cited: tuple[str, ...] = ()
    uncertain: tuple[str, ...] = ()
    failed: bool = False
    source_digest: bytes = b""
    # 10.5.2: names from released context the question was also asked with.
    context: tuple[str, ...] = ()
    # 10.5.3: the search by meaning failed; the evidence is that of the word search alone.
    meaning_failed: bool = False

    @property
    def open(self) -> bool:
        return not self.evidence

    @property
    def sources(self) -> set[str]:
        return {mail for item in self.evidence for mail in item.mails}


def with_model(answer: Answer, model: Analyzer, before_call: Callable[[], None]) -> Answer:
    """The model's answer from the excerpts only; any failure keeps the evidence and says so."""
    payload = {"question": answer.question, "language": current().value,
               "period": {"start": answer.span.start.isoformat(), "end": answer.span.end.isoformat()},
               "evidence": [item.payload() for item in answer.evidence]}
    try:
        _call, reply = model.archive_question(payload, before_call=before_call)
    except Exception:  # every failure keeps the evidence; the page says the AI answer is missing
        return replace(answer, failed=True)
    return replace(answer, text=reply.answer, cited=tuple(reply.source_ids), uncertain=tuple(reply.uncertain))


class AnswerCache:
    """The last answers of each session, in memory only; shown again only while all their sources are allowed."""

    def __init__(self) -> None:
        self._answers: dict[str, list[Answer]] = {}
        self._keys: dict[str, list[str]] = {}

    def count(self, session_id: str) -> int:
        return len(self._answers.get(session_id, []))

    def seen(self, session_id: str, key: str) -> bool:
        """Whether *key* was used already; a repeated form never asks (or pays) twice."""
        keys = self._keys.setdefault(session_id, [])
        if key in keys:
            return True
        keys[:] = [*keys, key][-CACHE * 2:]
        return False

    def add(self, session_id: str, answer: Answer) -> None:
        self._answers[session_id] = [answer, *self._answers.get(session_id, [])][:CACHE]

    @staticmethod
    def digest(answer: Answer, mails: dict[str, dict[str, Any]], scope: str = "") -> bytes:
        # Retention keeps the mail identity. Bind excerpts to the actual searchable fields as well.
        # 10.3.3: and to the releases of sent messages, whose passages an excerpt may quote.
        return hashlib.sha256(repr([scope, *[(key, mails[key]["meta_folded"], mails[key]["content_folded"],
                                              mails[key]["received"], mails[key]["summary"])
                                             for key in sorted(answer.sources)]]).encode()).digest()

    def visible(self, session_id: str, allowed: Callable[[str], bool],
                mails: dict[str, dict[str, Any]] | None = None, scope: str = "") -> list[Answer]:
        """Answers whose sources are all still allowed; any other is dropped for good."""
        kept = [answer for answer in self._answers.get(session_id, []) if all(map(allowed, answer.sources))
                and (mails is None or answer.source_digest == self.digest(answer, mails, scope))]
        self._answers[session_id] = kept
        return kept

    def forget(self, active: Callable[[str], bool]) -> None:
        """Drop everything of sessions that ended."""
        for session_id in [name for name in {*self._answers, *self._keys} if not active(name)]:
            self._answers.pop(session_id, None)
            self._keys.pop(session_id, None)


__all__ = ["CACHE", "MAX_QUESTION", "Answer", "AnswerCache", "Evidence", "Period", "asks_for_events", "events",
           "groups", "mail_hits", "numbered", "period", "with_model", "words"]
