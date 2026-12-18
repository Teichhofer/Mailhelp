"""9.9.8 (AP 05): the self-test of a new version, run before its first message or worker.

:mod:`mailhelp.runtime.update_check` keeps the result and reads the stored states; this module adds the
checks that need the built application: the packaged help index and the status page, rendered in the
process for a synthetic operator session that no browser can use. Nothing here calls a provider.
"""
from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from .. import __version__, helpdocs
from ..i18n import Locale, tr
from ..runtime import update_check
from ..runtime.update_check import CheckResult, VersionResult
from ..web.auth import WebSession
from ..web.http import Request


def check_help(directory: Path = helpdocs.DIRECTORY) -> CheckResult:
    """The help index of every language belongs to this version; without it only the help chat is missing."""
    missing = []
    for locale in Locale:
        try:
            helpdocs.load(directory, locale=locale)
        except helpdocs.HelpUnavailable:
            missing.append(locale.value)
    if not missing:
        return CheckResult(name="help", status="passed")
    return CheckResult(name="help", status="limited",
                       cause=tr("Hilfechat nicht verfügbar ({languages})", languages=", ".join(missing)))


def check_status(site: Any, now: datetime) -> CheckResult:
    """The status page renders from the stored states; a page error does not stop the processing."""
    if site is None:
        return CheckResult(name="status", status="skipped")
    probe = WebSession(id="0" * 16, token_hash="0" * 64, device="self-test", created_at=now, last_used_at=now,
                       expires_at=now + timedelta(minutes=1), role="operator")
    try:
        response = site.status(Request("GET", "/status"), probe)
    except Exception as exc:
        return CheckResult(name="status", status="limited",
                           cause=tr("Statusseite nicht darstellbar ({error})", error=type(exc).__name__))
    if response.status != 200:
        return CheckResult(name="status", status="limited",
                           cause=tr("Statusseite antwortet mit {status}", status=response.status))
    return CheckResult(name="status", status="passed")


def run(app: Any, clock: Callable[[], datetime] = lambda: datetime.now(UTC),
        help_directory: Path = helpdocs.DIRECTORY) -> VersionResult | None:
    """Check a version that has no passed or limited result yet; ``None`` when nothing was due."""
    store = app.store
    if not update_check.due(store, __version__):
        return None
    now = clock()
    states = update_check.check_states(store)
    critical = states.status == "failed"
    # A damaged state is not read by the status page either: reading would isolate it.
    checks = [CheckResult(name="config", status="passed"), states, check_help(help_directory),
              CheckResult(name="status", status="skipped") if critical else check_status(app.web_site, now),
              CheckResult(name="workers", status="skipped" if critical else "pending")]
    result = VersionResult(version=__version__, previous=update_check.previous(update_check.load(store), __version__),
                           checked_at=now, checks=checks)
    update_check.save(store, result)
    found = {check.status for check in checks}
    level = "ERROR" if critical else "WARNING" if "limited" in found else "INFO"
    app.logger.event(level, "update_check", "update_check_completed", version=result.version,
                     previous=result.previous, status=result.status,
                     checks={check.name: check.status for check in checks})
    return result


def start_probe(app: Any, result: VersionResult | None) -> update_check.WorkerProbe | None:
    """After the workers started: the mail loop and, with Telegram, the command thread report activity."""
    if result is None or result.status != "pending":
        return None
    expected = {"mail"} | ({"commands"} if app.dialog is not None else set())
    probe = update_check.WorkerProbe(app.store, app.workers, expected)
    probe.start()
    return probe


__all__ = ["check_help", "check_status", "run", "start_probe"]
