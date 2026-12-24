"""10.5.4 (Planung 10.5, AP 32): how often the user corrects a field the AI proposed.

For every decided proposal the first stored version (``…-v1``, as the analysis made it) is compared with the
decided one. Per field – date, time and place of an event, the deadline of a task, the title of both – the
outcome is one of:

- ``same``: unchanged;
- ``corrected``: changed by the user (the field is among ``protected_fields``);
- ``format``: changed by the user, but the same after folding case, spaces and punctuation;
- ``new_facts``: changed without the user – by a later mail, a correction or a move of the entry;
- ``missing``: the first version had no value to compare.

A field counts once however often it was changed: only the first and the decided version are compared. The rate
is corrected out of comparable fields (``same``, ``corrected``, ``format``); new facts, missing values, rejected
proposals and proposals without a first version are shown apart and never enter it. Without comparable fields
there is no rate. Nothing is stored: the evaluation is derived from the stored versions whenever it is shown.
"""
from __future__ import annotations

import re
from collections import Counter
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import date, datetime
from typing import Literal
from zoneinfo import ZoneInfo

from .. import state_names
from ..domain.mail import MailState
from ..domain.proposal import Proposal, ProposalKind, ProposalStatus
from ..i18n import msg
from ..persistence.storage import JsonStore
from .proposal_evaluation import ACCEPTED_STATUSES

Outcome = Literal["same", "corrected", "format", "new_facts", "missing"]
FIELDS: dict[str, str] = {"date": msg("Datum"), "time": msg("Uhrzeit"), "location": msg("Ort"),
                          "due": msg("Frist"), "title": msg("Titel")}
KINDS: dict[str, str] = {"event": msg("Termin"), "task": msg("Aufgabe")}
# The fields of each kind and the protected field names that make a change the user's own.
_OWN: dict[str, frozenset[str]] = {
    "date": frozenset({"start", "end", "all_day", "interval", "known_temporal_facts"}),
    "time": frozenset({"start", "end", "all_day", "interval", "known_temporal_facts"}),
    "location": frozenset({"location"}), "due": frozenset({"due"}), "title": frozenset({"title"}),
}
_OF_KIND = {"event": ("date", "time", "location", "title"), "task": ("due", "title")}
_PUNCTUATION = re.compile(r"[\W_]+")


def _day(value: date | datetime | None, zone: ZoneInfo) -> str | None:
    if value is None:
        return None
    return (value.astimezone(zone).date() if isinstance(value, datetime) else value).isoformat()


def value(proposal: Proposal, field: str, zone: ZoneInfo) -> str | None:
    """The compared value of *field*, in a form that is equal exactly when the meaning is."""
    if field == "date":
        return _day(proposal.start, zone)
    if field == "time":
        start = proposal.start
        return (start.astimezone(zone).strftime("%H:%M") if isinstance(start, datetime) and not proposal.all_day
                else None)
    if field == "due":
        return _day(proposal.due, zone)
    text = proposal.location if field == "location" else proposal.title
    return " ".join(text.split()) if text and text.strip() else None


def _folded(text: str) -> str:
    return _PUNCTUATION.sub(" ", text.casefold()).strip()


def compare(first: Proposal, decided: Proposal, zone: ZoneInfo) -> dict[str, Outcome]:
    """The outcome of every field of the proposal's kind."""
    kind = "event" if decided.kind == ProposalKind.EVENT else "task"
    found: dict[str, Outcome] = {}
    for field in _OF_KIND[kind]:
        before, after = value(first, field, zone), value(decided, field, zone)
        if before is None:
            found[field] = "missing"
        elif before == after:
            found[field] = "same"
        elif not _OWN[field] & set(decided.protected_fields):
            found[field] = "new_facts"
        elif after is not None and field in {"location", "title"} and _folded(before) == _folded(after):
            found[field] = "format"
        else:
            found[field] = "corrected"
    return found


@dataclass(frozen=True)
class Record:
    """One field of one decided proposal."""

    field: str
    kind: str
    outcome: Outcome
    month: str
    model: str


@dataclass(frozen=True)
class Evaluation:
    records: tuple[Record, ...]
    # Decided proposals apart from the rate: rejected ones, and accepted ones without a first version.
    rejected: int
    without_first: int


def evaluate(store: JsonStore, zone: ZoneInfo, cutoff: datetime | None = None) -> Evaluation:
    """Every field of every decided proposal, from the stored versions; with *cutoff* only those decided since."""
    records: list[Record] = []
    rejected = without_first = 0
    for name in store.names(state_names.PROPOSAL_PREFIX):
        if state_names.is_proposal_snapshot(name):
            continue
        decided = store.peek_model(name, Proposal)
        if decided is None or decided.status not in {*ACCEPTED_STATUSES, ProposalStatus.REJECTED}:
            continue
        mail = store.peek_model(state_names.mail(decided.source_mail_id), MailState)
        when = mail.updated_at if mail is not None else decided.created_at
        if cutoff is not None and (when is None or when < cutoff):
            continue
        if decided.status == ProposalStatus.REJECTED:
            rejected += 1
            continue
        first = store.peek_model(state_names.proposal(decided.source_mail_id, decided.id, 1), Proposal)
        if first is None:
            without_first += 1
            continue
        month = when.astimezone(zone).strftime("%Y-%m") if when is not None else ""
        model = mail.config_fingerprint[:8] if mail is not None else ""
        kind = "event" if decided.kind == ProposalKind.EVENT else "task"
        records += [Record(field, kind, outcome, month, model)
                    for field, outcome in compare(first, decided, zone).items()]
    return Evaluation(tuple(records), rejected, without_first)


@dataclass(frozen=True)
class Rate:
    group: str
    field: str
    corrected: int
    comparable: int
    format_only: int
    new_facts: int
    missing: int

    @property
    def percent(self) -> int | None:
        """The corrected share in whole percent, half up; none without comparable fields."""
        if not self.comparable:
            return None
        return (self.corrected * 200 + self.comparable) // (self.comparable * 2)


def rates(records: Iterable[Record], group: Callable[[Record], str] = lambda record: "") -> list[Rate]:
    """One rate per group and field, in the order of ``FIELDS`` and then of the groups."""
    counts: Counter[tuple[str, str, str]] = Counter((group(item), item.field, item.outcome) for item in records)
    keys = sorted({(name, field) for name, field, _outcome in counts},
                  key=lambda key: (list(FIELDS).index(key[1]), key[0]))
    found = []
    for name, field in keys:
        def count(outcome: str, name: str = name, field: str = field) -> int:
            return counts[(name, field, outcome)]
        found.append(Rate(name, field, count("corrected"), count("same") + count("corrected") + count("format"),
                          count("format"), count("new_facts"), count("missing")))
    return found


__all__ = ["FIELDS", "KINDS", "Evaluation", "Outcome", "Rate", "Record", "compare", "evaluate", "rates", "value"]
