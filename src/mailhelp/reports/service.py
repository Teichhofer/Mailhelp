"""Authenticated snapshots, bounded isolated conversion, restart-safe downloads and cleanup."""
from __future__ import annotations

import base64
import re
import subprocess
import sys
from collections.abc import Callable
from contextlib import AbstractContextManager
from datetime import date, datetime, time, timedelta
from threading import Lock
from typing import Protocol
from zoneinfo import ZoneInfo

from ..i18n import current
from ..persistence.storage import JsonStore
from .models import PdfReportSettings, PdfSnapshot
from .source import ReportReader, collect

PREFIX = "web-pdf-report-"


class ReportAuthorization(Protocol):
    store: JsonStore
    instance: str | None
    clock: Callable[[], datetime]

    def active(self, session_id: str) -> bool: ...
    def _mac(self, purpose: str, value: str) -> str: ...


class PdfReports:
    def __init__(self, auth: ReportAuthorization, timezone: str) -> None:
        self.auth, self.timezone = auth, timezone
        self.settings = PdfReportSettings()
        self.sources: Callable[[], list[tuple[str, Callable[[], AbstractContextManager[ReportReader]]]]] = lambda: []
        self._work = Lock()

    def cleanup(self) -> None:
        with self.auth.store.locked():
            for name in self.auth.store.names(PREFIX):
                snapshot = self.auth.store.load_model(name, PdfSnapshot)
                if snapshot is not None and snapshot.expires_at <= self.auth.clock():
                    self.auth.store.delete(name)

    def load(self, report_id: str, actor: str) -> PdfSnapshot:
        if not re.fullmatch(r"[a-f0-9]{32}", report_id):
            raise ValueError("id")
        self.cleanup()
        with self.auth.store.locked():
            snapshot = self.auth.store.load_model(PREFIX + report_id, PdfSnapshot)
            if (snapshot is None or snapshot.owner != actor or snapshot.instance != self.auth.instance
                    or not self.auth.active(actor)):
                raise PermissionError("report")
            return snapshot

    def search(self, actor: str, sender: str, since: str, key: str) -> PdfSnapshot:
        if (not re.fullmatch(r"[^\s<>@,;\x00-\x1f]+@[^\s<>@,;\x00-\x1f]+", sender)
                or len(sender) > 254 or not re.fullmatch(r"[a-f0-9]{32}", key)):
            raise ValueError("input")
        start = datetime.combine(date.fromisoformat(since), time.min, ZoneInfo(self.timezone))
        report_id = self.auth._mac("pdf-request", actor + key)[:32]
        if not self._work.acquire(blocking=False):
            raise RuntimeError("busy")
        try:
            self.cleanup()
            with self.auth.store.locked():
                if not self.auth.active(actor):
                    raise PermissionError("session")
                existing = self.auth.store.load_model(PREFIX + report_id, PdfSnapshot)
                if existing is not None:
                    if existing.sender != sender or existing.since != since:
                        raise ValueError("key conflict")
                    return self.load(report_id, actor)
            snapshot = PdfSnapshot(id=report_id, owner=actor, instance=self.auth.instance,
                                   expires_at=self.auth.clock() + timedelta(minutes=self.settings.retention_minutes),
                                   sender=sender, since=since)
            sources = self.sources()
            if not sources:
                snapshot.warnings.append("IMAP")
            collect(snapshot, start, self.settings, sources)
            with self.auth.store.locked():
                if not self.auth.active(actor):
                    raise PermissionError("session")
                self.auth.store.save(PREFIX + report_id, snapshot.model_dump(mode="json"))
            return snapshot
        finally:
            self._work.release()

    def build(self, actor: str, report_id: str, version: int) -> PdfSnapshot:
        if not self._work.acquire(blocking=False):
            raise RuntimeError("busy")
        try:
            snapshot = self.load(report_id, actor)
            if version != snapshot.version:
                raise ValueError("version")
            if snapshot.pdf:
                return snapshot
            if not snapshot.mails:
                raise ValueError("empty")
            result = subprocess.run([sys.executable, "-m", "mailhelp.reports", str(self.settings.max_pages),
                                     current().value], input=snapshot.model_dump_json().encode("utf-8"),
                                    stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                    timeout=self.settings.timeout_seconds, check=True)
            if len(result.stdout) > self.settings.max_bytes * 6 or not result.stdout.startswith(b"%PDF-"):
                raise ValueError("output limit")
            snapshot.pdf = base64.b64encode(result.stdout).decode("ascii")
            with self.auth.store.locked():
                # Revalidate ownership, expiry and the live session after slow conversion, before committing.
                self.load(report_id, actor)
                self.auth.store.save(PREFIX + report_id, snapshot.model_dump(mode="json"))
            return snapshot
        finally:
            self._work.release()
