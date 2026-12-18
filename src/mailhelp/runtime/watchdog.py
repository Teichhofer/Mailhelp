"""9.9.7 (AP 10): find stalled workers, resume from a safe state and report repeated stalls.

Every ``CHECK_SECONDS`` the watchdog asks :class:`~mailhelp.support.worker_watch.WorkerWatch` for stalled
workers. Each stall is one incident: it is logged (``worker_stalled``) and kept in ``worker-health.json``.

A stalled thread cannot be stopped from outside, and a second worker beside it could repeat its step once
it wakes. Mailhelp therefore resumes by restarting the whole process from its durable states: pending mails
continue where their stored steps end, and an external write that may already have been sent stays
``uncertain`` until it is reconciled (:func:`mailhelp.external.confirmed.execute_confirmed`). The restart
waits for the store lock, so no other thread is inside a store transaction. It happens at most once an
hour and three times a day, and only where something starts Mailhelp again (Linux replaces the process,
the Windows restart supervisor starts a new child). Otherwise, and beyond the limits, the stall is only
reported. Planned pauses, a slow provider within its timeout and a rate limit are no stalls.
"""
from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from threading import Event, Thread
from typing import Any, Literal

from pydantic import Field, ValidationError

from ..domain._base import StrictModel
from ..logging import log_and_continue
from ..persistence.storage import CorruptState
from ..support.worker_watch import Stall, WorkerWatch

STATE = "worker-health"
CHECK_SECONDS = 15.0
RESUME_INTERVAL = timedelta(hours=1)
RESUMES_PER_DAY = 3
# The longest wait for a store transaction of another thread before a restart.
LOCK_SECONDS = 30.0
KEEP = 50
# An incident before this process started was ended by that start.
OPEN = frozenset({"limit", "unsupervised", "blocked"})

Outcome = Literal["resumed", "limit", "unsupervised", "blocked", "ended"]


class Incident(StrictModel):
    worker: Literal["mail", "commands"]
    activity: Literal["fetch", "analysis", "commands"]
    detected_at: datetime
    silent_seconds: int = Field(ge=0)
    allowed_seconds: int = Field(ge=0)
    outcome: Outcome


class WorkerHealth(StrictModel):
    schema_version: Literal[1] = 1
    incidents: list[Incident] = Field(default_factory=list)
    resumes: list[datetime] = Field(default_factory=list)


def load(store: Any) -> WorkerHealth:
    """The stored incidents; a damaged file counts as none (it is isolated as ``.corrupt``)."""
    try:
        return WorkerHealth.model_validate(store.load(STATE, {}))
    except (CorruptState, ValueError, ValidationError, OSError):
        return WorkerHealth()


def recent(store: Any, now: datetime) -> tuple[Incident, ...]:
    """The incidents of the last 24 hours, oldest first."""
    return tuple(item for item in load(store).incidents if now - item.detected_at < timedelta(days=1))


class Watchdog:
    def __init__(self, watch: WorkerWatch, store: Any, logger: Callable[[], Any],
                 restart: Callable[[], bool] | None, clock: Callable[[], datetime] = lambda: datetime.now(UTC),
                 check_seconds: float = CHECK_SECONDS) -> None:
        self.watch, self.store, self.logger, self.restart = watch, store, logger, restart
        self.clock, self.check_seconds = clock, check_seconds
        self.stopped = Event()
        self.thread: Thread | None = None
        self._seen: set[tuple[str, float]] = set()

    def start(self) -> None:
        """Close the open incidents of the previous process, then check beside the workers."""
        with self.store.locked():
            health = load(self.store)
            if any(item.outcome in OPEN for item in health.incidents):
                health.incidents = [item.model_copy(update={"outcome": "ended"}) if item.outcome in OPEN else item
                                    for item in health.incidents]
                self.store.save(STATE, health.model_dump(mode="json"))
        self.thread = Thread(target=self.run, name="mailhelp-watchdog", daemon=True)
        self.thread.start()

    def stop(self) -> None:
        self.stopped.set()
        if self.thread is not None:
            self.thread.join(timeout=5)

    def run(self) -> None:
        while not self.stopped.wait(self.check_seconds):
            try:
                self.check()
            except Exception as exc:
                log_and_continue(self.logger(), "watchdog", "watchdog_failed", exc)

    def check(self) -> None:
        """Report every new stall once and resume if the limits allow it."""
        for stall in self.watch.stalled():
            key = (stall.worker, stall.since)
            if key in self._seen:
                continue
            self._seen.add(key)
            self._incident(stall)

    def _incident(self, stall: Stall) -> None:
        now = self.clock()
        silent = int(self.watch.clock() - stall.progress)
        with self.store.locked():
            health = load(self.store)
            outcome = self._decision(health, now)
            health.incidents = [*health.incidents, Incident(
                worker=stall.worker, activity=stall.activity, detected_at=now, silent_seconds=max(0, silent),
                allowed_seconds=int(stall.allowed), outcome=outcome)][-KEEP:]
            if outcome == "resumed":
                health.resumes = [*(item for item in health.resumes if now - item < timedelta(days=1)), now]
            # Kept before the restart: the next process must know what happened.
            self.store.save(STATE, health.model_dump(mode="json"))
        self.logger().event("ERROR", "watchdog", "worker_stalled", worker=stall.worker, activity=stall.activity,
                            silent_seconds=max(0, silent), allowed_seconds=int(stall.allowed), outcome=outcome)
        if outcome == "resumed":
            assert self.restart is not None  # _decision resumes only with a way to restart
            if not self.restart():
                self._blocked(now)

    def _decision(self, health: WorkerHealth, now: datetime) -> Outcome:
        if self.restart is None:
            return "unsupervised"
        resumes = [item for item in health.resumes if now - item < timedelta(days=1)]
        if len(resumes) >= RESUMES_PER_DAY or (resumes and now - max(resumes) < RESUME_INTERVAL):
            return "limit"
        return "resumed"

    def _blocked(self, now: datetime) -> None:
        """The store stayed locked or the restart failed: the process keeps running and says so."""
        with self.store.locked():
            health = load(self.store)
            health.incidents = [item.model_copy(update={"outcome": "blocked"}) if item.detected_at == now else item
                                for item in health.incidents]
            health.resumes = [item for item in health.resumes if item != now]
            self.store.save(STATE, health.model_dump(mode="json"))
        self.logger().event("ERROR", "watchdog", "worker_resume_blocked")


def restart_from_safe_state(store: Any, replace_process: Callable[[], None],
                            seconds: float = LOCK_SECONDS) -> bool:
    """Replace the process once no other thread is inside a store transaction; ``False`` if that fails."""
    with store.locked_within(seconds) as acquired:
        if not acquired:
            return False
        replace_process()  # returns only if the replacement failed
    return False


__all__ = ["CHECK_SECONDS", "KEEP", "LOCK_SECONDS", "RESUMES_PER_DAY", "RESUME_INTERVAL", "STATE", "Incident",
           "Watchdog", "WorkerHealth", "load", "recent", "restart_from_safe_state"]
