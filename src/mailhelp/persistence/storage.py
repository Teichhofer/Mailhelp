"""Atomare, menschenlesbare JSON-Ablage mit Einzelinstanz-Sperre."""
from __future__ import annotations

import errno
import json
import os
import re
import tempfile
import time
from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager, contextmanager
from pathlib import Path
from threading import RLock
from typing import Any, Protocol, overload, runtime_checkable

from pydantic import BaseModel, ValidationError

# Re-exported for existing callers; the name patterns live in state_names.
from ..state_names import mail_state_names  # noqa: F401
from ..support.lock_metrics import measured_lock
from .migrations import migrate_document


class CorruptState(RuntimeError): pass
class AlreadyRunning(RuntimeError):
    """Another process holds the lock of this data directory."""

    def __init__(self, directory: Path) -> None:
        super().__init__(f"Datenverzeichnis wird bereits verwendet: {directory}")
        self.directory = directory


def atomic_replace(path: Path, content: str) -> None:
    """Durably replace one user-editable text file (configuration, topics, metrics) without partial writes."""
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        replace_path(Path(temporary), path)
    except BaseException:
        Path(temporary).unlink(missing_ok=True)
        raise


def replace_path(source: Path, target: Path, *, attempts: int = 8,
                 pause: Callable[[float], None] = time.sleep) -> None:
    """8.7.11: put a freshly written file or directory in place under its final name.

    On Windows a virus scanner, the indexer or a concurrent reader briefly holds the new entry or the
    target open and ``os.replace`` fails with PermissionError ("[WinError 5]"). The retry is bounded
    (about 1.3 s of pauses); the last attempt reports a persistent block unchanged.
    """
    for attempt in range(attempts - 1):
        try:
            os.replace(source, target)
            return
        except PermissionError:
            pause(0.01 * (2 ** attempt))
    os.replace(source, target)


@runtime_checkable
class StateStore(Protocol):
    """What Mailhelp's services need from the state store; ``JsonStore`` in production.

    Test doubles implement the whole protocol (usually by delegating to a real
    ``JsonStore``), so production code never has to check for missing methods.
    """

    directory: Path

    def load(self, name: str, default: Any = None) -> Any: ...
    def save(self, name: str, value: Any) -> None: ...
    # With a default the result is never None.
    @overload
    def load_model[M: BaseModel](self, name: str, model: type[M], default: None = None) -> M | None: ...
    @overload
    def load_model[M: BaseModel](self, name: str, model: type[M], default: M) -> M: ...
    @overload
    def peek_model[M: BaseModel](self, name: str, model: type[M], default: None = None) -> M | None: ...
    @overload
    def peek_model[M: BaseModel](self, name: str, model: type[M], default: M) -> M: ...
    def names(self, prefix: str = "") -> list[str]: ...
    def delete(self, name: str) -> None: ...
    def locked(self) -> AbstractContextManager[Any]: ...


class JsonStore:
    """JSON state files guarded against other processes and other threads.

    The file lock excludes a second Mailhelp process.  The re-entrant thread
    lock serializes reads and writes inside this process: the web server reads
    while the main thread writes, and on Windows ``os.replace`` fails while
    another thread holds the target file open.
    """

    def __init__(self, directory: Path) -> None:
        self.directory = directory
        self.lock: int | None = None
        self._thread_lock = RLock()
        self.revision = 0
        self.archive_revision = 0
        # Changed by touch() only: settings that cached views depend on.
        self.settings_revision = 0
        self._observers: dict[str, list[Callable[[Any], None]]] = {}
        # In-process writes per name; with the file signature they make cached reads exact.
        self._generations: dict[str, int] = {}
        self._projections: dict[str, dict[tuple[type[BaseModel], Callable[[Any], Any]],
                                          tuple[tuple[int, int, int], Any]]] = {}

    def observe(self, name: str, callback: Callable[[Any], None]) -> None:
        """Publish committed local state changes to lock-free readers."""
        self._validate_name(name)
        with measured_lock(self._thread_lock, "store"):
            self._observers.setdefault(name, []).append(callback)

    @contextmanager
    def locked(self) -> Iterator[JsonStore]:
        """Hold the thread lock across several reads for a consistent view."""
        with measured_lock(self._thread_lock, "store"):
            yield self

    @contextmanager
    def locked_within(self, seconds: float) -> Iterator[bool]:
        """9.9.7: hold the thread lock if it is free within *seconds*; yields whether it is held.

        The watchdog restarts Mailhelp only while no other thread is inside a store transaction.
        """
        acquired = self._thread_lock.acquire(timeout=seconds)
        try:
            yield acquired
        finally:
            if acquired:
                self._thread_lock.release()

    def __enter__(self) -> JsonStore:
        self.directory.mkdir(parents=True, exist_ok=True)
        path = self.directory / ".lock"
        descriptor = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
        try:
            attempt = 0
            while True:
                try:
                    self._acquire_lock(descriptor)
                    break
                except OSError as exc:
                    if exc.errno not in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                        raise
                    if attempt == 3:
                        raise AlreadyRunning(self.directory) from exc
                    # Windows can report process exit before its byte-range lock
                    # is released. Never delete the lock or trust a stored PID.
                    attempt += 1
                    time.sleep(0.05)
        except BaseException:
            os.close(descriptor)
            raise
        self.lock = descriptor
        # This is diagnostic information only.  The kernel-held lock above, not
        # the PID stored here, determines whether another instance is running.
        try:
            metadata = json.dumps({"pid": os.getpid()}).encode("ascii")
            os.lseek(descriptor, 0, os.SEEK_SET)
            os.write(descriptor, metadata)
            os.ftruncate(descriptor, len(metadata))
            os.fsync(descriptor)
        except BaseException:
            os.close(descriptor)
            self.lock = None
            raise
        return self

    def __exit__(self, *_: object) -> None:
        if self.lock is not None:
            os.close(self.lock)
            self.lock = None

    @staticmethod
    def _acquire_lock(descriptor: int) -> None:
        """Acquire a process-bound, non-blocking lock on an open lock file."""
        # The type stubs of msvcrt and fcntl are complete only on their own platform;
        # each module is used untyped so the check gives the same result everywhere.
        if os.name == "nt":
            # Late: platform-specific module.
            import msvcrt

            windows: Any = msvcrt
            # Windows byte-range locks require a byte to exist in the file.
            if os.fstat(descriptor).st_size == 0:
                os.write(descriptor, b"\0")
            os.lseek(descriptor, 0, os.SEEK_SET)
            windows.locking(descriptor, windows.LK_NBLCK, 1)
        else:
            # Late: platform-specific module.
            import fcntl

            posix: Any = fcntl
            posix.flock(descriptor, posix.LOCK_EX | posix.LOCK_NB)

    def load(self, name: str, default: Any = None) -> Any:
        with measured_lock(self._thread_lock, "store"):
            value = self._read(name, default, quarantine=True)
        return value

    def peek(self, name: str, default: Any = None) -> Any:
        """Read without side effects: a damaged file is reported, never moved."""
        with measured_lock(self._thread_lock, "store"):
            value = self._read(name, default, quarantine=False)
        return value

    def _read(self, name: str, default: Any, *, quarantine: bool) -> Any:
        self._validate_name(name)
        path = self.directory / f"{name}.json"
        if not path.exists():
            copied = path.with_suffix(".corrupt").exists() or path.with_suffix(".invalid").exists()
            if self.authoritative(name) and copied:
                raise CorruptState(f"Isolierter Zustand muss repariert werden: {path.name}")
            return default
        try:
            with path.open(encoding="utf-8") as stream: return json.load(stream)
        except (OSError, json.JSONDecodeError, UnicodeDecodeError) as exc:
            if not quarantine:
                raise CorruptState(f"Beschädigter Zustand: {path.name}") from exc
            isolated = path.with_suffix(".corrupt")
            os.replace(path, isolated)
            raise CorruptState(f"Beschädigter Zustand isoliert: {isolated.name}") from exc

    @staticmethod
    def authoritative(name: str) -> bool:
        """A missing authoritative state is damage if an isolated copy exists."""
        return (name.startswith(("proposal-", "mail-", "reconciliation-merge-"))
                or name in {"action-ledger", "command-inbox", "telegram-inbox"})

    @overload
    def peek_model[M: BaseModel](self, name: str, model: type[M], default: None = None) -> M | None: ...
    @overload
    def peek_model[M: BaseModel](self, name: str, model: type[M], default: M) -> M: ...
    def peek_model[M: BaseModel](self, name: str, model: type[M], default: M | None = None) -> M | None:
        """Validate a state object read-only; migrations apply in memory only."""
        value = self.peek(name, None)
        if value is None:
            return default
        migrate_document(model.__name__, value)
        try:
            return model.model_validate(value)
        except ValidationError as exc:
            raise CorruptState(f"Schemawidriger Zustand: {name}.json") from exc

    @overload
    def load_model[M: BaseModel](self, name: str, model: type[M], default: None = None) -> M | None: ...
    @overload
    def load_model[M: BaseModel](self, name: str, model: type[M], default: M) -> M: ...
    def load_model[M: BaseModel](self, name: str, model: type[M], default: M | None = None) -> M | None:
        """Load and validate a state object, quarantining invalid schemas too."""
        with measured_lock(self._thread_lock, "store"):
            value = self._load_model(name, model, default)
        return value

    def _load_model[M: BaseModel](self, name: str, model: type[M], default: M | None) -> M | None:
        value = self.load(name, None)
        if value is None:
            return default
        migrated = migrate_document(model.__name__, value)
        try:
            result = model.model_validate(value)
        except ValidationError as exc:
            path = self.directory / f"{name}.json"
            quarantine = path.with_suffix(".invalid")
            os.replace(path, quarantine)
            locations = [".".join(str(part) for part in error["loc"]) or "<root>"
                         for error in exc.errors(include_input=False)]
            raise CorruptState(f"Schemawidriger Zustand isoliert: {quarantine.name}; "
                               f"Schlüsselpfad: {', '.join(locations)}") from exc
        if migrated:
            self.save(name, result.model_dump(mode="json"))
        return result

    def scan(self, prefix: str = "") -> dict[str, tuple[int, int, int]]:
        """Current state names with a change signature, from a single directory listing.

        Much cheaper than a stat per file, notably on Windows. The signature combines
        this process's writes with the file's modification time and size, so a change
        by another program is noticed as well.
        """
        return self.inventory(prefix)[1]

    def inventory(self, prefix: str = "") -> tuple[set[str], dict[str, tuple[int, int, int]]]:
        """Like ``scan``, plus every file name with *prefix* (isolated copies too), from the same listing.

        7.6.3: a caller that needs both no longer lists a directory of thousands of files twice.
        """
        with measured_lock(self._thread_lock, "store"):
            try:
                entries = list(os.scandir(self.directory))
            except OSError:
                return set(), {}
            files: set[str] = set()
            result: dict[str, tuple[int, int, int]] = {}
            for entry in entries:
                if not entry.name.startswith(prefix) or not entry.is_file():
                    continue
                files.add(entry.name)
                if entry.name.endswith(".json"):
                    name, stat = entry.name[:-5], entry.stat()
                    result[name] = (self._generations.get(name, 0), stat.st_mtime_ns, stat.st_size)
        return files, dict(sorted(result.items()))

    def cached[M: BaseModel, T](self, name: str, model: type[M], project: Callable[[M], T],
                                signature: tuple[int, int, int] | None = None) -> T | None:
        """A projection of a validated state, recomputed only after its file changed.

        Read-only like ``peek_model``: a damaged file raises ``CorruptState`` and is
        never moved. *project* must be a module-level function, and callers must not
        change the shared result. *signature* comes from ``scan`` and saves a stat call.
        """
        with measured_lock(self._thread_lock, "store"):
            if signature is None:
                try:
                    stat = (self.directory / f"{name}.json").stat()
                except OSError:
                    self.peek_model(name, model)  # Raises for an isolated authoritative state.
                    return None
                signature = (self._generations.get(name, 0), stat.st_mtime_ns, stat.st_size)
            projections = self._projections.setdefault(name, {})
            hit = projections.get((model, project))
            if hit is not None and hit[0] == signature:
                if isinstance(hit[1], CorruptState):
                    raise hit[1]
                return hit[1]  # type: ignore[no-any-return]
            try:
                value = self.peek_model(name, model)
            except CorruptState as exc:
                projections[(model, project)] = (signature, exc)
                raise
            result = None if value is None else project(value)
            projections[(model, project)] = (signature, result)
            return result

    def _changed(self, name: str) -> None:
        self._generations[name] = self._generations.get(name, 0) + 1
        self._projections.pop(name, None)

    def delete(self, name: str) -> None:
        """Remove one state file; a missing file is already the desired state."""
        self._validate_name(name)
        with measured_lock(self._thread_lock, "store"):
            (self.directory / f"{name}.json").unlink(missing_ok=True)
            self._changed(name)
            self.revision += 1
            for callback in self._observers.get(name, ()):
                callback(None)

    def save(self, name: str, value: Any) -> None:
        self._validate_name(name)
        path = self.directory / f"{name}.json"
        temporary = path.with_suffix(".tmp")
        content = (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
        with measured_lock(self._thread_lock, "store"):
            try:
                unchanged = path.stat().st_size == len(content) and path.read_bytes() == content
            except OSError:
                unchanged = False
            if unchanged:
                # Rewriting identical state only costs disk writes and invalidates every cache.
                for callback in self._observers.get(name, ()):
                    callback(value)
                return
            self.directory.mkdir(parents=True, exist_ok=True)
            with temporary.open("wb") as stream:
                stream.write(content)
                stream.flush()
                os.fsync(stream.fileno())
            replace_path(temporary, path)
            self._changed(name)
            self.revision += not name.startswith("web-") and name != "command-inbox"
            self.archive_revision += name.startswith(("mail-", "analysis-", "history-", "proposal-"))
            # Make the directory entry durable as well as the file contents.
            if os.name != "nt":
                descriptor = os.open(self.directory, os.O_RDONLY)
                try: os.fsync(descriptor)
                finally: os.close(descriptor)
            for callback in self._observers.get(name, ()):
                callback(value)

    def touch(self) -> None:
        """Invalidate operational fingerprints without rebuilding mail metadata."""
        with measured_lock(self._thread_lock, "store"):
            self.revision += 1
            self.settings_revision += 1

    def names(self, prefix: str = "") -> list[str]:
        """Return stable state names without exposing temporary/corrupt files."""
        with measured_lock(self._thread_lock, "store"):
            names = sorted(path.stem for path in self.directory.glob(f"{prefix}*.json") if path.is_file())
        return names

    @staticmethod
    def _validate_name(name: str) -> None:
        if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
            raise ValueError("Ungültiger Zustandsname")
