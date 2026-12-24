"""9.9.8 (AP 05): the self-test on the first start of a new version.

Before the first start of a version sends a message or starts a worker, Mailhelp checks the loaded
configuration, reads every stored state with the current models (migrations in memory only), loads the
packaged help index and renders the status page in the process. Once the workers run, it checks that
the mail loop and the command thread report their activity. The result is kept per version in
``update-check.json``; a passed or limited version is not checked again.

The self-test only reads: a damaged file is named, never moved, no queue is consumed, and nothing goes
to an AI provider, to Telegram or to a calendar or task list. A state the version cannot read is
critical: the start stops before any processing, names the files and the way back. A missing help
index, a status page that fails or a worker without activity limit the version and are shown to the
operator, while the mail processing continues.
"""
from __future__ import annotations

from collections.abc import Callable, Iterable
from datetime import datetime
from threading import Event, Thread
from typing import Any, Literal

from pydantic import BaseModel, Field, ValidationError

from .. import __version__
from ..activity.models import ActivityReport
from ..domain._base import StrictModel
from ..domain.duplicate import DuplicateIndex
from ..domain.mail import MailState
from ..domain.processing import ProposalClarificationState, TelegramDialogState, TelegramOutboxState
from ..domain.proposal import Proposal
from ..domain.proposal_models import ActionLedger
from ..domain.proposal_sources import ProposalRelation
from ..domain.reconciliation import ProposalMatchCache, ProposalMergeJournal
from ..domain.relevance import IrrelevantSenders
from ..domain.run import ImapCheckpoint, MailRunState, TelegramOffset
from ..domain.verification import WriteVerification
from ..i18n import msg, tr
from ..mailbox.sent_messages import SentArchive
from ..notifications.follow_ups import FollowUpState
from ..notifications.notifications import NotificationQueue
from ..persistence.archive import AnalysisSnapshot, HistorySnapshot
from ..persistence.storage import CorruptState
from ..review.inbox import CommandInboxState
from ..support.worker_watch import WorkerWatch
from .setup import SetupState

STATE = "update-check"
KEEP = 20
# File names in a cause; the log names the count.
SHOWN = 5
# How long the workers may take to report their first activity after the start.
WORKER_SECONDS = 120.0
CAUSE_LENGTH = 500

CheckName = Literal["config", "states", "help", "status", "workers"]
CheckStatus = Literal["passed", "limited", "failed", "skipped", "pending"]

# Longest prefix first: "mail-run-" files are no mails.
_MODELS: dict[str, type[BaseModel]] = {
    "mail-": MailState, "mail-run-": MailRunState, "proposal-": Proposal, "history-": HistorySnapshot,
    "analysis-": AnalysisSnapshot, "imap-": ImapCheckpoint, "clarification-": ProposalClarificationState,
    "reconciliation-cache-": ProposalMatchCache, "reconciliation-relation-": ProposalRelation,
    "reconciliation-merge-": ProposalMergeJournal, "write-verification-": WriteVerification,
    "activity-report-": ActivityReport, "sent-": SentArchive,
}
_PREFIXES: dict[str, type[BaseModel]] = dict(sorted(_MODELS.items(), key=lambda item: -len(item[0])))
_NAMES: dict[str, type[BaseModel]] = {
    "action-ledger": ActionLedger, "command-inbox": CommandInboxState, "duplicate-index": DuplicateIndex,
    "irrelevant-senders": IrrelevantSenders, "telegram-dialog": TelegramDialogState,
    "telegram-offset": TelegramOffset, "telegram-outbox": TelegramOutboxState,
    "notification-queue": NotificationQueue, "setup-state": SetupState, "follow-ups": FollowUpState,
}
CHECK_LABELS = {"config": msg("Konfiguration"), "states": msg("Gespeicherte Zustände"),
                "help": msg("Hilfeindex"), "status": msg("Statusseite"), "workers": msg("Hintergrundprozesse")}
WORKER_LABELS = {"mail": msg("Mailabruf und Mailanalyse"), "commands": msg("Befehlsverarbeitung")}


class CheckResult(StrictModel):
    name: CheckName
    status: CheckStatus
    cause: str = Field(default="", max_length=CAUSE_LENGTH)


class VersionResult(StrictModel):
    version: str = Field(min_length=1, max_length=40)
    previous: str | None = Field(default=None, max_length=40)
    checked_at: datetime
    checks: list[CheckResult]

    @property
    def status(self) -> CheckStatus:
        found = {check.status for check in self.checks}
        for status in ("failed", "pending", "limited"):
            if status in found:
                return status  # type: ignore[return-value]
        return "passed"


class UpdateCheckState(StrictModel):
    schema_version: Literal[1] = 1
    results: list[VersionResult] = Field(default_factory=list)


def model_for(name: str) -> type[BaseModel] | None:
    """The model of a stored state, or ``None`` where only its JSON is checked."""
    if name in _NAMES:
        return _NAMES[name]
    return next((model for prefix, model in _PREFIXES.items() if name.startswith(prefix)), None)


def load(store: Any) -> UpdateCheckState:
    """The stored results; a damaged file counts as none, so the next start checks again."""
    try:
        return UpdateCheckState.model_validate(store.load(STATE, {}))
    except (CorruptState, ValueError, ValidationError, OSError):
        return UpdateCheckState()


def latest(store: Any, version: str = __version__) -> VersionResult | None:
    return next((item for item in reversed(load(store).results) if item.version == version), None)


def due(store: Any, version: str = __version__) -> bool:
    """A version is checked until it passed or is limited; a failed or unfinished check runs again."""
    result = latest(store, version)
    return result is None or result.status in {"failed", "pending"}


def previous(state: UpdateCheckState, version: str) -> str | None:
    """The latest other version that started: the way back."""
    return next((item.version for item in reversed(state.results)
                 if item.version != version and item.status != "failed"), None)


def check_states(store: Any) -> CheckResult:
    """Every stored state reads with the current models; nothing is moved or rewritten."""
    damaged = []
    for name in sorted(store.scan()):
        if name == STATE:
            continue
        model = model_for(name)
        try:
            if model is None:
                store.peek(name)
            else:
                store.peek_model(name, model)
        except (CorruptState, ValueError):
            damaged.append(name)
    if not damaged:
        return CheckResult(name="states", status="passed")
    names = ", ".join(f"{name}.json" for name in damaged[:SHOWN]) + (" …" if len(damaged) > SHOWN else "")
    cause = tr("{count} gespeicherte Zustände sind nicht lesbar: {names}", count=len(damaged), names=names)
    return CheckResult(name="states", status="failed", cause=cause[:CAUSE_LENGTH])


def save(store: Any, result: VersionResult) -> None:
    """Replace the result of the same version and keep the latest versions."""
    with store.locked():
        state = load(store)
        state.results = [item for item in state.results if item.version != result.version][-(KEEP - 1):]
        state.results.append(result)
        store.save(STATE, state.model_dump(mode="json"))


def record(store: Any, version: str, check: CheckResult) -> None:
    """Set one check of the stored result of *version*, e.g. the workers after the start."""
    with store.locked():
        state = load(store)
        for item in state.results:
            if item.version == version:
                item.checks = [check if entry.name == check.name else entry for entry in item.checks]
        store.save(STATE, state.model_dump(mode="json"))


def report(result: VersionResult) -> str:
    """Cause and way back of a failed self-test, for the terminal and the log."""
    causes = " ".join(f"{tr(CHECK_LABELS[check.name])}: {check.cause}" for check in result.checks
                      if check.status == "failed")
    back = (tr("Rückkehr: Mailhelp {version} wieder installieren", version=result.previous)
            if result.previous else tr("Rückkehr: die zuvor installierte Version wieder installieren"))
    return tr("Selbsttest nach dem Update auf {version} fehlgeschlagen. {causes} Mailhelp verarbeitet nichts, "
              "bis der Fehler behoben ist. {back} oder die genannten Dateien aus der Sicherung zurückspielen; "
              "der Selbsttest hat nichts verändert.", version=result.version, causes=causes, back=back)


class WorkerProbe:
    """After the start: every expected worker reports an activity within ``seconds``."""

    def __init__(self, store: Any, watch: WorkerWatch, expected: Iterable[str], version: str = __version__,
                 seconds: float = WORKER_SECONDS, interval: float = 1.0,
                 clock: Callable[[], float] | None = None) -> None:
        self.store, self.watch, self.expected, self.version = store, watch, frozenset(expected), version
        self.seconds, self.interval = seconds, interval
        self.clock = clock if clock is not None else watch.clock
        self.stopped = Event()
        self.thread: Thread | None = None

    def start(self) -> None:
        self.thread = Thread(target=self.run, name="mailhelp-update-check", daemon=True)
        self.thread.start()

    def stop(self) -> None:
        self.stopped.set()
        if self.thread is not None:
            self.thread.join(timeout=5)

    def run(self) -> None:
        """Ends with a result, or without one when Mailhelp stops first (the next start checks again)."""
        deadline = self.clock() + self.seconds
        while not self.stopped.wait(self.interval):
            missing = self.expected - self.watch.workers()
            if not missing:
                record(self.store, self.version, CheckResult(name="workers", status="passed"))
                return
            if self.clock() >= deadline:
                names = ", ".join(tr(WORKER_LABELS[name]) for name in sorted(missing))
                record(self.store, self.version, CheckResult(
                    name="workers", status="limited",
                    cause=tr("Ohne Aktivität nach dem Start: {names}", names=names)))
                return


__all__ = ["STATE", "CheckResult", "UpdateCheckState", "VersionResult", "WorkerProbe", "check_states", "due",
           "latest", "load", "model_for", "previous", "record", "report", "save"]
