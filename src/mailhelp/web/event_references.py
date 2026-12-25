"""10.6.5 (Planung 10.6, AP 45b): opaque links to one entry of a calendar.

The address of an entry holds a random reference and nothing else: no provider id, no title, no mail. What it stands
for is kept in memory only, belongs to one session and to the calendar bound at that moment, and expires. After a
restart, a sign-out, another target or the expiry the calendar has to be opened anew. Entries shown only as busy
never get a reference. The number of references is limited; the oldest go first.
"""
from __future__ import annotations

import secrets
from collections import OrderedDict
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from threading import Lock

from ..review.calendar_period import CalendarItem
from ..review.calendar_sources import CalendarBinding

LIFETIME = timedelta(hours=2)
MAX_REFERENCES = 5000


@dataclass(frozen=True)
class EventReference:
    session: str
    # The bindings of every target profile that shares the calendar, as they were when the link was made.
    bindings: tuple[CalendarBinding, ...] = field(repr=False)
    item: CalendarItem = field(repr=False)
    # A day the entry was shown on, to look for it there again.
    on: date = field(repr=False)


class EventReferences:
    def __init__(self, limit: int = MAX_REFERENCES) -> None:
        self.limit, self._lock = limit, Lock()
        self._known: OrderedDict[str, tuple[EventReference, datetime]] = OrderedDict()
        self._tokens: dict[tuple[str, tuple[int, ...], str], str] = {}

    @staticmethod
    def _place(reference: EventReference) -> tuple[str, tuple[int, ...], str]:
        return reference.session, tuple(item.profile for item in reference.bindings), reference.item.key

    def issue(self, reference: EventReference, now: datetime) -> str:
        """The token of an entry for this session; showing it again renews its time."""
        place = self._place(reference)
        with self._lock:
            token = self._tokens.get(place) or secrets.token_hex(16)
            self._known[token] = (reference, now + LIFETIME)
            self._known.move_to_end(token)
            self._tokens[place] = token
            while len(self._known) > self.limit:
                _token, (oldest, _until) = self._known.popitem(last=False)
                del self._tokens[self._place(oldest)]
            return token

    def find(self, token: str, session: str, now: datetime) -> EventReference | None:
        """What a token stands for; unknown, foreign and expired tokens are all the same ``None``."""
        with self._lock:
            reference, until = self._known.get(token, (None, now))
        if reference is None or reference.session != session or now >= until:
            return None
        return reference


__all__ = ["LIFETIME", "EventReference", "EventReferences"]
