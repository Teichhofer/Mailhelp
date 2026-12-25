"""10.5.0 (Planung 10.5, AP 29): how well each recognized field of a proposal is backed by its mail.

For date, time and place of an event and the deadline of a task the card distinguishes:

- **explicit** – the value stands in the mail text (``15.10.``, ``10 Uhr``, the place itself),
- **derived** – the value is set, but not literally in the text (``nächsten Dienstag``),
- **conflict** – the text names another value as well (two times), or merged sources disagree,
- **missing** – the field is empty,
- **user** – the user entered or chose the value, and the text does not back it alone,
- **unreadable** – the mail text is no longer stored, so nothing can be checked.

The mail text is untrusted: it is only searched with fixed patterns and a few literal phrases (the places and date
expressions the analysis named), once per stored mail; only short passages are kept. No passage is shown once its
source is gone (removed text, or a sent message whose release was revoked) – the state remains, the passage does
not. No percentage is ever shown: a state is a checked statement, not an estimate.

10.5.6, after a real model run on the evaluation corpus found only false contradictions: the end of a range
("von 13:00 bis 14:00 Uhr") belongs to the event that starts at its beginning, also while the event has no date
yet; a time with seconds ("08:00:00" in a forwarded header) is a time stamp, no time of day; and a time the text
replaces ("statt um 09:30 Uhr", "instead of 9 am") is no second value.
"""
from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Literal
from zoneinfo import ZoneInfo

from ..domain.proposal import Proposal, ProposalKind
from ..i18n import msg

Field = Literal["date", "time", "location", "due"]
State = Literal["explicit", "derived", "conflict", "missing", "user", "unreadable"]
MAX_TEXT = 40_000
MAX_MENTIONS = 40
SNIPPET = 50
FIELD_LABELS: dict[Field, str] = {"date": msg("Datum"), "time": msg("Uhrzeit"), "location": msg("Ort"),
                                  "due": msg("Frist")}
# A symbol always comes with its words (5.0.7: never a mark alone).
STATE_LABELS: dict[State, str] = {
    "explicit": msg("✓ ausdrücklich genannt"),
    "derived": msg("≈ abgeleitet, nicht wörtlich im Text"),
    "conflict": msg("⚠ widersprüchlich"),
    "missing": msg("– nicht genannt"),
    "user": msg("✎ von dir eingetragen"),
    "unreadable": msg("Quelle nicht mehr lesbar"),
}
# The proposal fields a user change marks (``protected_fields``) per shown field.
_PROTECTED: dict[Field, frozenset[str]] = {"date": frozenset({"start", "known_temporal_facts"}),
                                           "time": frozenset({"start", "known_temporal_facts"}),
                                           "location": frozenset({"location"}), "due": frozenset({"due"})}

_MONTHS = {
    "jan": 1, "januar": 1, "january": 1, "feb": 2, "februar": 2, "february": 2, "mär": 3, "märz": 3, "mar": 3,
    "march": 3, "apr": 4, "april": 4, "mai": 5, "may": 5, "jun": 6, "juni": 6, "june": 6, "jul": 7, "juli": 7,
    "july": 7, "aug": 8, "august": 8, "sep": 9, "sept": 9, "september": 9, "okt": 10, "oktober": 10, "oct": 10,
    "october": 10, "nov": 11, "november": 11, "dez": 12, "dezember": 12, "dec": 12, "december": 12,
}
_MONTH = "(?P<month>" + "|".join(sorted(_MONTHS, key=len, reverse=True)) + r")\.?"
_DATES = (
    re.compile(r"(?<![\d.])(?P<day>\d{1,2})\.(?P<num>\d{1,2})\.(?:\d{2,4})?(?![\d])"),
    re.compile(r"(?<![\d-])\d{4}-(?P<num>\d{2})-(?P<day>\d{2})(?![\d])"),
    re.compile(r"(?<![\d.])(?P<day>\d{1,2})\.?\s*(?:of\s+)?" + _MONTH + r"(?![a-zäöü])", re.IGNORECASE),
    re.compile(r"(?<![a-zäöü])" + _MONTH + r"\s+(?P<day>\d{1,2})(?:st|nd|rd|th)?(?![\d])", re.IGNORECASE),
)
_TIMES = (
    # Not followed by seconds: "08:00:00" is a time stamp (a forwarded header), no time of day.
    re.compile(r"(?<![\d.:])(?P<hour>[01]?\d|2[0-3]):(?P<minute>[0-5]\d)(?!\d|:\d)"),
    re.compile(r"(?<![\d.:])(?P<hour>[01]?\d|2[0-3])(?:\.(?P<minute>[0-5]\d))?\s*Uhr(?![a-zäöü])", re.IGNORECASE),
    # The first time of a range: "von 14 bis 18 Uhr", "9–12 Uhr".
    re.compile(r"(?<![\d.:])(?P<hour>[01]?\d|2[0-3])(?:[:.](?P<minute>[0-5]\d))?"
               r"(?=\s*(?:bis|-|–)\s*\d{1,2}(?:[:.]\d{2})?\s*Uhr)", re.IGNORECASE),
    re.compile(r"(?<![\d.:])(?P<hour>1[0-2]|0?[1-9])(?::(?P<minute>[0-5]\d))?\s*(?P<half>[ap])\.?\s?m\.?(?![a-z])",
               re.IGNORECASE),
)


# A range of times: its end belongs to the event that starts at its beginning.
_RANGE = re.compile(r"(?<![\d.:])(?P<hour>[01]?\d|2[0-3])(?:[:.](?P<minute>[0-5]\d))?\s*(?:Uhr\s*)?"
                    r"(?:bis|-|–|to|until)\s*(?P<end_hour>[01]?\d|2[0-3])(?:[:.](?P<end_minute>[0-5]\d))?(?![\d])",
                    re.IGNORECASE)
# The words before a time the text replaces.
_REPLACED = re.compile(r"(?:statt|anstatt|anstelle von|nicht mehr|instead of|rather than|no longer)\s+"
                       r"(?:um\s+|at\s+|ab\s+|from\s+)?$", re.IGNORECASE)


def fold(text: str) -> str:
    return " ".join(text.casefold().split())


@dataclass(frozen=True)
class Mention:
    kind: Literal["date", "time"]
    # (month, day) for a date, (hour, minute) for a time.
    value: tuple[int, int]
    snippet: str


@dataclass(frozen=True)
class TextFacts:
    """What the stored text of one mail says, kept small: mentions and the passages of known phrases."""

    readable: bool
    mentions: tuple[Mention, ...] = ()
    # Folded phrase (a place or a date expression the analysis named) -> its passage.
    phrases: Mapping[str, str] = field(default_factory=dict)
    # Proposal id -> the start and end of its event; such a time is no contradiction of another proposal.
    claimed: Mapping[str, tuple[datetime, ...]] = field(default_factory=dict)
    # The start of a range of times in the text -> the ends of its ranges.
    ranges: Mapping[tuple[int, int], frozenset[tuple[int, int]]] = field(default_factory=dict)


UNREADABLE = TextFacts(False)


def _snippet(text: str, start: int, end: int) -> str:
    left, right = max(0, start - SNIPPET), min(len(text), end + SNIPPET)
    passage = " ".join(text[left:right].split())
    return ("…" if left else "") + passage + ("…" if right < len(text) else "")


def _date(match: re.Match[str]) -> tuple[int, int] | None:
    groups = match.groupdict()
    month = int(groups["num"]) if groups.get("num") else _MONTHS[groups["month"].casefold()]
    day = int(groups["day"])
    return (month, day) if 1 <= month <= 12 and 1 <= day <= 31 else None


def _time(match: re.Match[str]) -> tuple[int, int]:
    hour, minute = int(match["hour"]), int(match["minute"] or 0)
    half = match.groupdict().get("half")
    if half:
        hour = hour % 12 + (12 if half.casefold() == "p" else 0)
    return hour, minute


def _local(value: date | datetime, zone: ZoneInfo) -> datetime | date:
    return value.astimezone(zone) if isinstance(value, datetime) else value


def _instants(proposal: Proposal) -> tuple[datetime, ...]:
    return tuple(value for value in (proposal.start, proposal.end) if isinstance(value, datetime))


def _clock(values: Iterable[datetime], zone: ZoneInfo) -> frozenset[tuple[int, int]]:
    return frozenset(value.astimezone(zone).timetuple()[3:5] for value in values)  # (hour, minute)


def text_facts(text: str | None, proposals: Iterable[Proposal]) -> TextFacts:
    """Read *text* once: its dates and times, and where the places and date expressions of *proposals* stand."""
    if not text:
        return UNREADABLE
    text = text[:MAX_TEXT]
    mentions: list[Mention] = []
    seen: set[tuple[str, tuple[int, int]]] = set()
    kinds: tuple[tuple[Literal["date", "time"], tuple[re.Pattern[str], ...]], ...] = (
        ("date", _DATES), ("time", _TIMES))
    for kind, patterns in kinds:
        for pattern in patterns:
            for match in pattern.finditer(text):
                value = _date(match) if kind == "date" else _time(match)
                if value is None or (kind, value) in seen or len(mentions) == MAX_MENTIONS:
                    continue
                if kind == "time" and _REPLACED.search(text[max(0, match.start() - 20):match.start()]):
                    continue
                seen.add((kind, value))
                mentions.append(Mention(kind, value, _snippet(text, match.start(), match.end())))
    phrases: dict[str, str] = {}
    claimed: dict[str, tuple[datetime, ...]] = {}
    for proposal in proposals:
        claimed[proposal.id] = _instants(proposal)
        raw = proposal.temporal_fact.raw_text if proposal.temporal_fact is not None else None
        for phrase in (proposal.location, raw):
            key = fold(phrase or "")
            if len(key) < 3 or key in phrases:
                continue
            passage = _passage(text, key) or _parts(text, phrase or "")
            if passage:
                phrases[key] = passage
    ranges: dict[tuple[int, int], set[tuple[int, int]]] = {}
    for match in _RANGE.finditer(text):
        start = (int(match["hour"]), int(match["minute"] or 0))
        ranges.setdefault(start, set()).add((int(match["end_hour"]), int(match["end_minute"] or 0)))
    return TextFacts(True, tuple(mentions), phrases, claimed,
                     {start: frozenset(ends) for start, ends in ranges.items()})


def _parts(text: str, phrase: str) -> str:
    """A phrase in parts ("Grundschule am Park, Raum 12"): the passage of its first part if every part stands in
    *text*, in any order; otherwise nothing."""
    parts = [fold(part) for part in phrase.split(",") if len(fold(part)) >= 3]
    if len(parts) < 2:
        return ""
    passages = [_passage(text, part) for part in parts]
    return passages[0] if all(passages) else ""


def _passage(text: str, key: str) -> str:
    """The passage around the first occurrence of the folded phrase *key*, whatever the spacing in *text*."""
    pattern = r"\s+".join(re.escape(part) for part in key.split())
    match = re.search(pattern, text, re.IGNORECASE)
    return _snippet(text, match.start(), match.end()) if match else ""


@dataclass(frozen=True)
class FieldEvidence:
    field: Field
    state: State
    # The passages that back (or contradict) the value; empty when the source may not be shown.
    snippets: tuple[str, ...] = ()


def _found(facts: TextFacts, kind: str, value: tuple[int, int]) -> list[Mention]:
    return [mention for mention in facts.mentions if mention.kind == kind and mention.value == value]


def _day_field(name: Field, value: date | datetime | None, proposal: Proposal, facts: TextFacts,
               zone: ZoneInfo) -> FieldEvidence:
    if value is None:
        return FieldEvidence(name, "missing")
    local = _local(value, zone)
    found = _found(facts, "date", (local.month, local.day))
    # Merged sources that disagree (5.9.2): a date belongs to the interval of an event.
    conflict = any(item.field == ("due" if name == "due" else "interval") for item in proposal.field_conflicts)
    if conflict:
        return FieldEvidence(name, "conflict", tuple(item.snippet for item in found))
    if _protected(proposal, name) and not found:
        return FieldEvidence(name, "user")
    if not facts.readable:
        return FieldEvidence(name, "unreadable")
    if found:
        return FieldEvidence(name, "explicit", (found[0].snippet,))
    return FieldEvidence(name, "derived", _expression(proposal, facts))


def _expression(proposal: Proposal, facts: TextFacts) -> tuple[str, ...]:
    raw = proposal.temporal_fact.raw_text if proposal.temporal_fact is not None else None
    passage = facts.phrases.get(fold(raw or ""))
    return (passage,) if passage else ()


def _protected(proposal: Proposal, name: Field) -> bool:
    return bool(_PROTECTED[name] & set(proposal.protected_fields))


def _known(proposal: Proposal) -> tuple[date | datetime | None, tuple[int, int] | None]:
    """Start day and clock of an event; while its interval is incomplete, what is known of it already."""
    known = proposal.known_temporal_facts
    start = proposal.start or (known.start if known is not None else None)
    day = start if start is not None else (known.date if known is not None else None)
    clock = (known.start_time.hour, known.start_time.minute) if known is not None and known.start_time else None
    return day, clock


def _clock_of(proposal: Proposal, zone: ZoneInfo) -> tuple[int, int] | None:
    day, clock = _known(proposal)
    if isinstance(day, datetime):
        local = day.astimezone(zone)
        return local.hour, local.minute
    return clock


def _time_field(proposal: Proposal, facts: TextFacts, zone: ZoneInfo) -> FieldEvidence:
    value = _clock_of(proposal, zone)
    if value is None:
        return FieldEvidence("time", "missing")
    own = _clock(_instants(proposal), zone) | {value} | facts.ranges.get(value, frozenset())
    others_claimed = _clock((moment for pid, moments in facts.claimed.items() if pid != proposal.id
                             for moment in moments), zone)
    found = _found(facts, "time", value)
    # Another time in the text that is neither this event's end nor the time of another proposal of the mail.
    others = [mention for mention in facts.mentions if mention.kind == "time" and mention.value not in own
              and mention.value not in others_claimed]
    conflict = any(item.field == "interval" for item in proposal.field_conflicts) or bool(others)
    if _protected(proposal, "time") and (not found or conflict):
        return FieldEvidence("time", "user")
    if not facts.readable:
        return FieldEvidence("time", "unreadable")
    if conflict:
        return FieldEvidence("time", "conflict", tuple(item.snippet for item in [*found, *others]))
    if found:
        return FieldEvidence("time", "explicit", (found[0].snippet,))
    return FieldEvidence("time", "derived", _expression(proposal, facts))


def _location_field(proposal: Proposal, facts: TextFacts) -> FieldEvidence:
    if not proposal.location:
        return FieldEvidence("location", "missing")
    passage = facts.phrases.get(fold(proposal.location))
    if any(item.field == "location" for item in proposal.field_conflicts):
        return FieldEvidence("location", "conflict", (passage,) if passage else ())
    if _protected(proposal, "location") and not passage:
        return FieldEvidence("location", "user")
    if not facts.readable:
        return FieldEvidence("location", "unreadable")
    return FieldEvidence("location", "explicit", (passage,)) if passage else FieldEvidence("location", "derived")


def evidence(proposal: Proposal, facts: TextFacts, zone: ZoneInfo, *, shown: bool = True) -> tuple[FieldEvidence, ...]:
    """The state of each field of *proposal*; without passages when *shown* is false (a source that is gone)."""
    if proposal.kind == ProposalKind.EVENT:
        found = [_day_field("date", _known(proposal)[0], proposal, facts, zone)]
        if not proposal.all_day:
            found.append(_time_field(proposal, facts, zone))
        found.append(_location_field(proposal, facts))
    else:
        found = [_day_field("due", proposal.due, proposal, facts, zone)]
    if not shown:
        found = [FieldEvidence(item.field, item.state) for item in found]
    return tuple(found)


__all__ = ["FIELD_LABELS", "STATE_LABELS", "UNREADABLE", "FieldEvidence", "Mention", "TextFacts", "evidence",
           "fold", "text_facts"]
