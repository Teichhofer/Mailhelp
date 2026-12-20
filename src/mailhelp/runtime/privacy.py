"""Read-only, content-free counts for the active instance. Never load or migrate a state here."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path

from ..config import RetentionPeriod, Settings
from ..domain.mail import MailState
from ..persistence.archive import AnalysisSnapshot, HistorySnapshot
from ..persistence.storage import JsonStore
from ..review.learning_log import _recent, records
from ..state_names import mail_state_names
from .retention import RetentionService


@dataclass
class Count:
    total: int = 0
    due: int = 0
    protected: int = 0

    def add(self, amount: int, expired: bool, protected: bool = False) -> None:
        self.total += amount
        if expired:
            if protected:
                self.protected += amount
            else:
                self.due += amount


@dataclass
class Box:
    number: int
    label: str
    period: RetentionPeriod
    texts: Count = field(default_factory=Count)
    attachments: Count = field(default_factory=Count)
    files: Count = field(default_factory=Count)
    analyses: Count = field(default_factory=Count)
    history: Count = field(default_factory=Count)
    diagnostics: Count = field(default_factory=Count)
    decisions: Count = field(default_factory=Count)

    def collect(self, store: JsonStore, state: MailState, settings: Settings, now: datetime) -> None:
        policy = settings.retention
        protected = RetentionService._protected(state)

        def due(period: RetentionPeriod) -> bool:
            return RetentionService._expired(period, state.updated_at, now)

        mail = state.mail
        self.texts.add(int(mail is not None), due(self.period), protected)
        self.attachments.add(len((mail or {}).get("extracted_attachments", [])), due(self.period), protected)
        directory = store.directory / "attachments" / state.id
        if directory.is_dir() and not directory.is_symlink():
            files = sum(1 for path in directory.iterdir()
                        if re.fullmatch(r"(?:original-\d+\.bin|\d+\.jpg)", path.name)
                        and not path.is_symlink() and path.is_file())
            self.files.add(files, due(self.period), protected or mail is None)
        analysis = store.peek_model(f"analysis-{state.id}", AnalysisSnapshot)
        history = store.peek_model(f"history-{state.id}", HistorySnapshot)
        self.analyses.add(int(analysis is not None and not analysis.removed),
                          due(policy.analysis_days or policy.debug_llm_days), protected)
        self.history.add(len(history.events) if history and not history.removed else 0,
                         due(policy.history_days), protected)
        debug = any((state.relevance, state.summary, state.llm_call_ids, state.validation_errors))
        self.diagnostics.add(int(debug), due(policy.debug_llm_days), protected)


def inventory(store: JsonStore, settings: Settings, accounts: dict[str, tuple[int, str]],
              now: datetime, operator: bool) -> list[Box]:
    boxes: dict[tuple[int, RetentionPeriod], Box] = {}
    owners: dict[str, Box] = {}

    def box(number: int, label: str, policy_id: int) -> Box:
        mailbox = settings.imap.mailbox(policy_id)
        period = (mailbox.retention.full_mail_days if mailbox and mailbox.retention
                  else settings.retention.full_mail_days)
        return boxes.setdefault((number, period), Box(number, label, period))

    for number, label in sorted(accounts.values()):
        box(number, label, number)
    for name in mail_state_names(store):
        state = store.peek_model(name, MailState)
        if state is None:
            continue
        account = accounts.get(state.imap.account_id)
        if account is None and not operator:
            continue
        number, label = account or (0, "")
        policy_id = (state.proposal_policy or {}).get("mailbox_id", number or 1)
        owner = box(number, label, policy_id)
        owners[state.id] = owner
        owner.collect(store, state, settings, now)

    period = settings.retention.decision_learning_days
    for record in records(store):
        learner = owners.get(str(record.get("mail_id")))
        if learner is None:
            if not operator:
                continue
            learner = box(0, "", 1)
        expired = period == "disabled" or (isinstance(period, int)
                                           and not _recent(record, now - timedelta(days=period)))
        learner.decisions.add(1, expired)
    return list(boxes.values())


def log_files(path: Path, days: int, now: datetime) -> Count:
    """Same file set and strict mtime cutoff as JsonlLogger._prune. Never read lines."""
    count = Count()
    cutoff = (now - timedelta(days=days)).timestamp()
    if path.parent.exists():
        for item in path.parent.iterdir():
            if (re.fullmatch(re.escape(path.name) + r"(?:\.\d+)?", item.name)
                    and not item.is_symlink() and item.is_file()):
                count.add(1, item.stat().st_mtime < cutoff)
    return count
