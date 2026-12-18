"""9.9.7 (AP 10): the progress and allowed waits of the background workers.

Two workers run beside the web server: the mail loop (activities ``fetch`` and ``analysis``) and the
command thread (``commands``: Telegram input and queued web actions). Every event a worker's thread logs
counts as progress. A busy worker without progress for longer than its activity allows (the provider's
timeout for every attempt, its backoff and a margin, at least ten minutes) is stalled.

Planned waits never count: the pause between mail cycles, the wait for a user's decision and a deferral
after a rate limit are pauses. A slow provider stays within its timeout and thus within the allowance.
The records live in memory; :mod:`mailhelp.runtime.watchdog` keeps what it found in a state file.
"""
from __future__ import annotations

import threading
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, replace
from typing import Any, Literal

Worker = Literal["mail", "commands"]
Activity = Literal["fetch", "analysis", "commands"]
# The shortest allowance: maintenance and long batches log rarely, and a restart is no light step.
MINIMUM_SECONDS = 600.0
# A deferred call waits for the next minute of the shared call budget.
RATE_SECONDS = 60.0
WRITER_TIMEOUTS = ("todoist", "google_calendar", "caldav", "microsoft", "google_tasks", "notion")


def budget(policy: Any) -> float:
    """The longest a provider may take: every attempt to its timeout and every backoff in between."""
    return float(policy.timeout_seconds * (policy.retries + 1) + policy.max_backoff_seconds * policy.retries)


def allowances(timeouts: Any, local: bool) -> dict[str, float]:
    """The allowed silence of each activity from the configured timeouts (``timeouts`` in config.yaml)."""
    llm = budget(timeouts.ollama if local else timeouts.openrouter) + RATE_SECONDS
    writers = max(budget(getattr(timeouts, name)) for name in WRITER_TIMEOUTS)
    return {"fetch": max(budget(timeouts.imap), llm), "analysis": llm,
            "commands": max(llm, writers, budget(timeouts.telegram))}


@dataclass(frozen=True)
class Beat:
    worker: Worker
    activity: Activity
    since: float  # monotonic: when the activity began
    progress: float  # monotonic: the latest event of the thread
    paused_until: float | None = None  # a planned wait; ``inf`` while waiting for a user
    reason: str = ""


@dataclass(frozen=True)
class Stall:
    worker: Worker
    activity: Activity
    since: float
    progress: float
    allowed: float


class WorkerWatch:
    """Thread-safe; one record per worker thread."""

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self.clock = clock
        self._lock = threading.Lock()
        self._beats: dict[int, Beat] = {}
        self._allowed: dict[str, float] = {}

    def allow(self, allowances: dict[str, float]) -> None:
        """The allowed silence per activity, from the configured timeouts (never below the minimum)."""
        with self._lock:
            self._allowed = {name: max(MINIMUM_SECONDS, float(seconds)) for name, seconds in allowances.items()}

    def allowed(self, activity: str) -> float:
        with self._lock:
            return self._allowed.get(activity, MINIMUM_SECONDS)

    def busy(self, worker: Worker, activity: Activity) -> None:
        """The calling thread starts *activity*; a planned wait ends."""
        now = self.clock()
        with self._lock:
            current = self._beats.get(threading.get_ident())
            since = current.since if current is not None and current.activity == activity and \
                current.paused_until is None else now
            self._beats[threading.get_ident()] = Beat(worker, activity, since, now)

    def pause(self, seconds: float | None, reason: str) -> None:
        """A planned wait of the calling thread; ``None`` waits for a user without limit."""
        now = self.clock()
        with self._lock:
            current = self._beats.get(threading.get_ident())
            if current is None:
                return
            until = float("inf") if seconds is None else now + max(0.0, seconds)
            self._beats[threading.get_ident()] = replace(current, progress=now, paused_until=until, reason=reason)

    @contextmanager
    def paused(self, seconds: float | None, reason: str) -> Iterator[None]:
        """A planned wait; afterwards the thread continues its activity with fresh progress."""
        with self._lock:
            before = self._beats.get(threading.get_ident())
        self.pause(seconds, reason)
        try:
            yield
        finally:
            if before is not None:
                self.busy(before.worker, before.activity)

    def progress(self) -> None:
        """An event of the calling thread; threads of no worker are ignored."""
        now = self.clock()
        with self._lock:
            current = self._beats.get(threading.get_ident())
            if current is not None and current.paused_until is None:
                self._beats[threading.get_ident()] = replace(current, progress=now)

    def current(self) -> Beat | None:
        """The record of the calling thread."""
        with self._lock:
            return self._beats.get(threading.get_ident())

    def workers(self) -> frozenset[str]:
        """9.9.8: the workers that reported an activity and are still running."""
        with self._lock:
            return frozenset(beat.worker for beat in self._beats.values())

    def leave(self) -> None:
        with self._lock:
            self._beats.pop(threading.get_ident(), None)

    def stalled(self) -> tuple[Stall, ...]:
        """Busy workers whose silence exceeds the allowance; a pause counts from its planned end."""
        now = self.clock()
        found = []
        with self._lock:
            for beat in self._beats.values():
                allowed = self._allowed.get(beat.activity, MINIMUM_SECONDS)
                start = beat.progress if beat.paused_until is None else beat.paused_until
                if now - start > allowed:
                    found.append(Stall(beat.worker, beat.activity, beat.since, beat.progress, allowed))
        return tuple(sorted(found, key=lambda stall: (stall.worker, stall.since)))


__all__ = ["MINIMUM_SECONDS", "RATE_SECONDS", "Activity", "Beat", "Stall", "Worker", "WorkerWatch", "allowances",
           "budget"]
