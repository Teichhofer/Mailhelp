"""10.6.1 (Planung 10.6, AP 42b): the calendars bound to the target profiles, read for one visible period.

Only reading. Every distinct calendar is asked once for the whole window, however many profiles share it and
however many days are visible; the requests run beside each other, outside any state lock, so a slow calendar never
hides the others. Each calendar reports for itself whether its answer is complete: only then does an empty list
mean that nothing is there. Mailhelp never switches to another calendar on its own.

After the answers arrived the binding is resolved again. What an exchanged calendar delivered late is dropped.
"""
from __future__ import annotations

from collections.abc import Callable, Iterable
from concurrent.futures import Future, ThreadPoolExecutor
from concurrent.futures import TimeoutError as DeadlineExceeded
from dataclasses import dataclass, field, replace
from datetime import date, datetime
from time import monotonic
from typing import Any, Literal, Protocol, cast
from weakref import WeakKeyDictionary

from ..external.contracts import (
    AuthenticationError,
    CalendarOverlapEvent,
    SeriesUnresolved,
    TargetAccessError,
    TargetPending,
    WindowRead,
)
from ..logging import NullLogger
from .calendar_period import CalendarItem, CalendarPeriod, CalendarSourceResult, item_of, period

# How long a page waits for all calendars together; the adapters keep their own limits and repetitions.
DEADLINE_SECONDS = 20.0
MAX_PARALLEL = 8

Missing = Literal["", "no_target", "disconnected", "unreadable"]


class EventLog(Protocol):
    def event(self, level: str, module: str, event: str, **context: Any) -> None:
        """Record one event without contents."""


class EntrySource(Protocol):
    def existing_event(self, event_id: str) -> CalendarOverlapEvent | None:
        """One entry of the bound calendar by its id; ``None`` once it is deleted or cancelled."""


class WindowReader(Protocol):
    def read_window(self, start: datetime, end: datetime) -> WindowRead:
        """Every entry of the window, or the proven ones with the reason why more may exist."""

    def account_binding(self) -> str:
        """A stable identity of the signed-in account."""


@dataclass(frozen=True)
class CalendarBinding:
    """The calendar a target profile is bound to right now, or why it cannot be read."""

    profile: int
    provider: str = ""
    target: str = ""
    reader: WindowReader | None = None
    missing: Missing = ""


@dataclass(frozen=True)
class EntryCheck:
    """10.6.5: one entry read again; without an item it is gone or could not be checked."""

    status: Literal["found", "gone", "unreachable"]
    checked_at: datetime
    item: CalendarItem | None = None
    reason: str = ""
    account: str = field(default="", repr=False)


@dataclass
class _Group:
    bindings: list[CalendarBinding]

    @property
    def first(self) -> CalendarBinding:
        return self.bindings[0]

    @property
    def reader(self) -> WindowReader:
        assert self.first.reader is not None  # only readable bindings are grouped
        return self.first.reader

    @property
    def profiles(self) -> tuple[int, ...]:
        return tuple(item.profile for item in self.bindings)


class CalendarSources:
    def __init__(self, resolve: Callable[[int], CalendarBinding], clock: Callable[[], datetime],
                 logger: EventLog | None = None, deadline: float = DEADLINE_SECONDS) -> None:
        self.resolve, self.clock, self.logger, self.deadline = resolve, clock, logger or NullLogger(), deadline
        self._executor: ThreadPoolExecutor | None = None
        # The account of a connection never changes during its life; a reload builds new ones.
        self._accounts: WeakKeyDictionary[Any, str] = WeakKeyDictionary()

    def _submit[T](self, call: Callable[[], T]) -> Future[T]:
        if self._executor is None:
            self._executor = ThreadPoolExecutor(MAX_PARALLEL, thread_name_prefix="calendar-window")
        return self._executor.submit(call)

    def account(self, reader: WindowReader) -> str:
        """The account behind a calendar; asked once per connection."""
        known = self._accounts.get(reader)
        if known is None:
            known = self._accounts[reader] = reader.account_binding()
        return known

    def read(self, profiles: Iterable[int], shown: CalendarPeriod) -> tuple[CalendarSourceResult, ...]:
        """One result per distinct calendar, in the order of the profiles; unreadable targets are named too."""
        until = monotonic() + self.deadline
        bindings = [self.resolve(profile) for profile in dict.fromkeys(profiles)]
        groups = self._groups([item for item in bindings if item.reader is not None], until)
        pending = [(group, self._submit(lambda reader=group.reader: reader.read_window(  # type: ignore[misc]
            shown.lower, shown.upper))) for group in groups]
        results = [CalendarSourceResult((item.profile,), "no_calendar", reason=item.missing)
                   for item in bindings if item.reader is None]
        for group, future in pending:
            try:
                answer = future.result(max(0.0, until - monotonic()))
            except DeadlineExceeded as exc:
                future.cancel()
                answer = WindowRead(error=exc)
            results.append(self._result(group, answer, shown.zone))
        return tuple(sorted(results, key=lambda result: result.profiles))

    def entry(self, binding: CalendarBinding, known: CalendarItem, on: date, zone: str) -> EntryCheck:
        """10.6.5: an entry as the calendar has it now, with the account behind it.

        The week of the day it was shown on is read first; an entry no longer there is asked for by its id,
        because it may have been moved.
        """
        (result,) = self.read((binding.profile,), period("week", on, zone))
        now = result.checked_at or self.clock()
        if result.status in {"unreachable", "no_calendar"}:
            return EntryCheck("unreachable", now, reason=result.reason)
        if known.key in result.hidden:
            return EntryCheck("gone", now)  # it became private in the meantime
        reader = binding.reader
        assert reader is not None  # its window was just read
        item = next((item for item in result.items if item.key == known.key), None)
        until = monotonic() + self.deadline
        try:
            account = self._submit(lambda: self.account(reader)).result(self.deadline)
            if item is None:
                event = self._submit(lambda: cast(EntrySource, reader).existing_event(known.key)).result(
                    max(0.0, until - monotonic()))
                if event is None:
                    return EntryCheck("gone", now)
                if event.id != known.key:
                    raise ValueError("another entry")
                item = item_of(event, zone, key=event.id, profiles=(binding.profile,))
        except Exception as exc:
            self._log(binding.profile, "calendar_entry_unresolved", exc)
            return EntryCheck("unreachable", now, reason="timeout" if isinstance(exc, TimeoutError) else "failed")
        if item.busy_only:
            return EntryCheck("gone", now)
        return EntryCheck("found", now, item, account=account)

    def _groups(self, bindings: list[CalendarBinding], until: float) -> list[_Group]:
        """Profiles bound to the same calendar of the same account share one read.

        ``primary`` names another calendar in every account, so an equal target alone proves nothing. An account
        that cannot be determined is read on its own.
        """
        places: dict[tuple[str, str], list[CalendarBinding]] = {}
        for item in bindings:
            places.setdefault((item.provider, item.target), []).append(item)
        groups: list[_Group] = []
        shared = [(items, [self._submit(lambda reader=item.reader: self.account(reader))  # type: ignore[misc]
                           for item in items]) for items in places.values() if len(items) > 1]
        for items in places.values():
            if len(items) == 1:
                groups.append(_Group(items))
        for items, futures in shared:
            accounts: dict[str, _Group] = {}
            for item, future in zip(items, futures, strict=True):
                try:
                    account = future.result(max(0.0, until - monotonic()))
                except Exception as exc:
                    self._log(item.profile, "calendar_account_unknown", exc)
                    groups.append(_Group([item]))
                    continue
                accounts.setdefault(account, _Group([])).bindings.append(item)
            groups.extend(accounts.values())
        return groups

    def _result(self, group: _Group, answer: WindowRead, zone: str) -> CalendarSourceResult:
        now, profiles = self.clock(), group.profiles
        # Bindings that changed while the calendar was read; their answer belongs to the past.
        if any(self.resolve(item.profile) != item for item in group.bindings):
            return CalendarSourceResult(profiles, "unreachable", now, reason="changed")
        error, provider, target = answer.error, group.first.provider, group.first.target
        if error is not None:
            self._log(profiles[0], "calendar_window_incomplete", error)
        if isinstance(error, TargetPending):
            return CalendarSourceResult(profiles, "no_calendar", now, reason="no_target")
        if isinstance(error, (AuthenticationError, TargetAccessError)):
            # Without permission nothing of this calendar is shown, not even what arrived before.
            return CalendarSourceResult(profiles, "unreachable", now, reason="forbidden")
        items: list[CalendarItem] = []
        hidden: set[str] = set()
        damaged = False
        for event in answer.events:
            try:
                item = item_of(event, zone, key=event.id, profiles=profiles, busy_only=answer.busy_only)
            except ValueError as exc:
                damaged = True
                self._log(profiles[0], "calendar_entry_unreadable", exc)
                continue
            items.append(item)
            if item.busy_only:
                hidden.add(event.id)
        found = CalendarSourceResult(profiles, "complete", now, tuple(items), provider=provider, target=target,
                                     hidden=frozenset(hidden))
        if error is None and not damaged:
            return found
        if isinstance(error, SeriesUnresolved):
            return replace(found, status="incomplete", reason="series")
        if answer.events:
            return replace(found, status="incomplete", reason="partial")
        reason = "timeout" if isinstance(error, TimeoutError) else "failed"
        return CalendarSourceResult(profiles, "unreachable", now, reason=reason, provider=provider, target=target)

    def _log(self, profile: int, event: str, error: Exception) -> None:
        """Only the kind of error: provider messages may carry addresses, titles or tokens."""
        self.logger.event("WARNING", "calendar", event, profile=profile, error=type(error).__name__)


__all__ = ["DEADLINE_SECONDS", "CalendarBinding", "CalendarSources", "EntryCheck", "WindowReader"]
