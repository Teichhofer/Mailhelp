"""Read models: open decisions, proposal cards, recent results and run status.

Views only read.  They use ``JsonStore.peek_model``, so no migration is saved,
no damaged file is moved and nothing is written; a damaged record is skipped
and counted.  Each view is built under the store's thread lock and therefore
reflects one consistent moment, even while the main thread keeps working.
"""

from __future__ import annotations

import hashlib
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from typing import Any, TypeVar
from zoneinfo import ZoneInfo

from pydantic import BaseModel

from .. import state_names
from ..domain.context import Hint
from ..domain.mail import DisplayHeaders, MailState
from ..domain.prepared import PreparedAttachment
from ..domain.proposal import (
    CalendarSupplement,
    FieldConflict,
    Proposal,
    ProposalKind,
    ProposalStatus,
)
from ..domain.relevance import RelevanceDialog
from ..i18n import msg, tr
from ..i18n.formatting import number
from ..persistence.storage import CorruptState, JsonStore
from ..processing.attachments import OriginalFile
from ..proposals import conflicts
from .cards import CardContent
from .commands import CommandKind
from .field_evidence import UNREADABLE, FieldEvidence, TextFacts, text_facts
from .verification_texts import VerificationSummary

_OPEN = {ProposalStatus.PENDING_CONFIRMATION, ProposalStatus.NEEDS_CLARIFICATION}
_CHANGE_QUESTION = "Was soll geändert werden?"
_CHANGE_EXAMPLE = "„Titel: Elternabend“ oder „Ort: Raum 3“"
RECENT_LIMIT = 8
# A cached overview is rebuilt at least this often (changes from outside the process).
OVERVIEW_MAX_AGE_SECONDS = 60
_EPOCH = datetime(1970, 1, 1, tzinfo=UTC)
STATUS_LABELS = {
    ProposalStatus.PENDING_CONFIRMATION: "Wartet auf Bestätigung",
    ProposalStatus.NEEDS_CLARIFICATION: "Klärung nötig",
    ProposalStatus.CONFIRMED: "Bestätigt – wird angelegt",
    ProposalStatus.WRITING: "Wird angelegt",
    ProposalStatus.CREATED: "Angelegt",
    ProposalStatus.REMOVED: "Wieder entfernt",
    ProposalStatus.VERIFYING: "Gespeichert – Eintrag wird geprüft",
    ProposalStatus.SIMULATED: "Simuliert (Testmodus)",
    ProposalStatus.REJECTED: "Verworfen",
    ProposalStatus.FAILED: "Anlage fehlgeschlagen",
    ProposalStatus.UNCERTAIN: "Wird abgeglichen",
    ProposalStatus.ALREADY_EXISTS: "Bereits vorhanden",
    ProposalStatus.MERGED: "Zusammengeführt",
}
# 7.8.1: marked labels are translated wherever they are rendered (also in joins of f-strings and e()).
STATUS_LABELS = {status: msg(label) for status, label in STATUS_LABELS.items()}
Model = TypeVar("Model", bound=BaseModel)


@dataclass(frozen=True)
class ConflictOption:
    """One value of a field conflict as shown: origin, value and a short button text (5.9.3)."""
    id: str
    origin: str
    value: str
    button: str
    keep: bool


@dataclass(frozen=True)
class ConflictChoice:
    id: str
    label: str
    # The question in the configured zone, and the stored question it stands for.
    question: str
    stored_question: str
    options: tuple[ConflictOption, ...]


@dataclass(frozen=True)
class ProposalView:
    mail_id: str
    proposal_id: str
    version: int
    status: ProposalStatus
    card: CardContent
    sender: str
    subject: str
    state: str
    editing: bool
    answer_saved: bool
    paused: bool
    current: bool
    queued: bool
    question: str | None
    example: str | None
    yes_no: bool
    actions: frozenset[CommandKind]
    confirm_label: str
    external_link: str | None
    updated_at: datetime | None
    duplicate_match: Any | None = None
    target_event_id: str | None = None
    time_changes: list[str] | None = None
    # 9.11.1: the entry's zone and (label, before, after) rows of a change; None without a known previous state.
    comparison: tuple[str, tuple[tuple[str, str, str], ...]] | None = None
    # 9.11.2: what a cancellation affects: the entry's title, its time with zone, whether it is a series instance.
    cancellation: tuple[str, str, bool] | None = None
    is_cancellation: bool = False
    calendar_supplement: CalendarSupplement | None = None
    series_key: str | None = None
    base_title: str | None = None
    # Display labels of Proposal.calendar_candidates, in the same order (4.6).
    calendar_candidates: tuple[str, ...] = ()
    # 5.0.3: only the reconciliation is open; the card links to the Vorschlagsabgleich.
    reconciliation_required: bool = False
    # 4.7: opens the source mail in the mail program (validated Proposal.mail_link).
    mail_link: str | None = None
    # 5.2: the check of a written entry, if there is one.
    verification: VerificationSummary | None = None
    # 5.9.3: contradicting source values, each with its options.
    conflicts: tuple[ConflictChoice, ...] = ()
    # 6.0.6: sort keys – arrival of the mail at Mailhelp and the start or due date (aware).
    arrived_at: datetime | None = None
    due_at: datetime | None = None
    reject_reason: str | None = None
    can_remove: bool = False
    # 10.3.1: the earlier message of the conversation the evidence quotes, as (text, link).
    conversation_source: tuple[str, str] | None = None
    # 10.3.2: values an explicit correction replaced: (label, before, its source, after, its source).
    corrections: tuple[tuple[str, str, str, str, str], ...] = ()
    # 10.5.0: how well date, time, place or deadline are backed by the mail, each with its passages.
    field_evidence: tuple[FieldEvidence, ...] = ()
    # 10.5.2: what released context adds for the aliases the proposal uses, or asks when it is not unique.
    context_hints: tuple[Hint, ...] = ()
    sender_check: str = ""


@dataclass(frozen=True)
class RelevanceView:
    mail_id: str
    version: int
    sender: str
    subject: str
    # 6.0.6: when the mail arrived at Mailhelp (sorting of the open decisions).
    arrived_at: datetime | None = None


@dataclass(frozen=True)
class MailView:
    """The stored mail behind a proposal or relevance question, for reading."""

    mail_id: str
    sender: str
    subject: str
    received: str | None
    # None once retention removed the full mail (or it was never stored).
    text: str | None
    attachments_omitted: int
    text_shortened: bool
    extracted_attachments: tuple[PreparedAttachment, ...] = ()
    calendar_events: tuple[dict[str, Any], ...] = ()
    # Attachment index → stored original document (2.3); empty for older mails.
    originals: dict[int, OriginalFile] = field(default_factory=dict)
    # Label of its mailbox; empty with a single mailbox (3.1).
    mailbox: str = ""


@dataclass(frozen=True)
class ErrorView:
    """A mail whose processing stopped with an error (no content, only the cause)."""

    mail_id: str
    subject: str
    stage: str
    cause: str
    occurred_at: datetime
    retryable: bool | None
    next_attempt: datetime | None = None
    # Technical codes for identities (notification references); labels are display only.
    stage_code: str = ""
    cause_code: str = ""
    attempts: int = 0
    abandoned: bool = False
    first_failed_at: datetime | None = None

    @property
    def reference(self) -> str:
        return f"{self.mail_id}:{self.stage_code}:{self.cause_code}"


def processed(state: MailState) -> bool:
    """5.9.7: a mail counts as processed once its completion step is done.

    Computed from the stored state on every call: retention only cleans states, so the count
    survives restarts and never counts twice; a mail being analyzed again counts once it is
    completed again.
    """
    return state.steps.completion == "completed" and not state.processing_filed


def count_processed(store: JsonStore) -> int:
    """Read-only count of processed mails (Telegram /status)."""
    with store.locked():
        reader = _Reader(store)
        return sum(processed(state) for name in state_names.mail_state_names(store)
                   if (state := reader.model(name, MailState)) is not None)


def german_number(value: int) -> str:
    """1234 → "1.234" (German thousands separator; 7.5: "1,234" in English)."""
    return number(value)


@dataclass(frozen=True)
class SystemStatus:
    mails_total: int
    mails_failed: int
    mails_deferred: int
    mails_waiting_relevance: int
    last_processed: datetime | None
    # Outcome of the analysis in the current run: completed, irrelevant, duplicate, ...
    analysis: dict[str, int]
    run_total: int
    run_finished: int
    proposals: dict[ProposalStatus, int]
    errors: tuple[ErrorView, ...]
    telegram_held: int
    telegram_unprocessed: int
    llm_calls_last_minute: int
    already_done: int = 0
    # 5.9.7: states whose processing is completed (irrelevant mails and duplicates included).
    mails_processed: int = 0


STAGE_LABELS = {
    "preparation": "Aufbereitung", "relevance": "Relevanzprüfung", "summary": "Zusammenfassung",
    "summary_notification": "Telegram-Zusammenfassung", "action_detection": "Aktionserkennung",
    "action_router": "Aktionszuordnung", "task_extraction": "Aufgabenerkennung",
    "event_extraction": "Terminerkennung", "normalization": "Normalisierung",
    "proposal_building": "Vorschlagserstellung", "duplicate_precheck": "Duplikatprüfung",
    "proposal_notification": "Telegram-Vorschlag",
    "completion": "Abschluss",
}
ERROR_LABELS = {
    "message_not_found": "Ursprüngliche Mail nicht mehr vorhanden",
    "analysis_data_removed": "Aktionserkennung nicht nachholbar – Analyse-Daten nach Aufbewahrung entfernt",
    "mime_limit_exceeded": "Mail zu groß oder zu komplex",
    "llm_schema_validation_exhausted": "KI-Antwort wiederholt ungültig",
    "provider_response_invalid": "Ungültige Antwort des KI-Anbieters",
    "invalid_json": "KI-Antwort war kein gültiges JSON",
    "schema_validation_failed": "KI-Antwort entsprach nicht dem Schema",
    "permanent_adapter_error": "Dienst lehnt dauerhaft ab",
    "llm_rate_limited": "KI-Aufruflimit erreicht",
    "internal_error": "Interner Fehler",
}
ERROR_LIMIT = 5


@dataclass(frozen=True)
class MailboxProgress:
    label: str
    run_id: str
    started: datetime
    counters: dict[str, int]


@dataclass(frozen=True)
class RunStatus:
    counters: dict[str, int]
    run_complete: bool
    started_at: datetime | None
    mailboxes: tuple[MailboxProgress, ...] = ()


@dataclass(frozen=True)
class AgendaEntry:
    """9.10.6: a dated event or task of the stored state, for the day overview; no provider is read."""

    mail_id: str
    proposal_id: str
    kind: str
    title: str
    status: ProposalStatus
    start: date | datetime | None = None
    end: date | datetime | None = None
    due: date | datetime | None = None
    # 10.2.0: the mail calls it important; follow-ups then use the rule for important items.
    important: bool = False
    # 10.6.2: the entry in the calendar this event created, changes or cancels; never shown.
    entry_id: str = ""


@dataclass(frozen=True)
class Overview:
    relevance: tuple[RelevanceView, ...]
    open: tuple[ProposalView, ...]
    recent: tuple[ProposalView, ...]
    run: RunStatus
    damaged: int
    fingerprint: str
    # 9.8.9: mails whose processing stopped with an error (as "Mails mit Fehler" on the status page).
    failed: int = 0
    # 9.10.6: every dated event and task, open or written, for the day overview on the start page.
    agenda: tuple[AgendaEntry, ...] = ()


@dataclass(frozen=True)
class _MailSummary:
    """What the overview needs of a mail; full mail states stay on disk."""
    display_headers: DisplayHeaders | None
    updated_at: datetime
    created_at: datetime
    uid: int
    proposal_ids: tuple[str, ...]
    relevance_dialog: RelevanceDialog | None
    failed: bool = False
    # 10.5.0: what the mail text says about dates, times and places, read once per change of the mail.
    facts: TextFacts = UNREADABLE


def facts_of(mail: MailState) -> TextFacts:
    """10.5.0: the dates, times and places of the stored text of *mail*; unreadable once the text is gone."""
    prepared = mail.prepared
    return text_facts(prepared.text if prepared is not None else None, mail.proposals)


def _same[M](value: M) -> M:
    return value


def _summary(mail: MailState) -> _MailSummary:
    return _MailSummary(mail.display_headers, mail.updated_at, mail.created_at, mail.imap.uid,
                        tuple(item.id for item in mail.proposals), mail.relevance_dialog,
                        mail.error is not None and not mail.processing_filed, facts_of(mail))


@dataclass
class _Reader:
    store: JsonStore
    damaged: set[str] = field(default_factory=set)
    # With a listing (scan), states are read from the store's projection cache.
    listing: dict[str, tuple[int, int, int]] | None = None

    def model(self, name: str, model: type[Model]) -> Model | None:
        return self.project(name, model, _same)

    def project[M: BaseModel, T](self, name: str, model: type[M], project: Callable[[M], T]) -> T | None:
        try:
            if self.listing is None:
                value = self.store.peek_model(name, model)
                return None if value is None else project(value)
            signature = self.listing.get(name)
            if signature is None and not self.store.authoritative(name):
                return None
            return self.store.cached(name, model, project, signature)
        except CorruptState:
            self.damaged.add(name)
            return None

    def mail(self, mail_id: str) -> _MailSummary | None:
        return self.mail_summary(state_names.mail(mail_id))

    def mail_summary(self, name: str) -> _MailSummary | None:
        return self.project(name, MailState, _summary)

    def names(self, prefix: str) -> list[str]:
        assert self.listing is not None  # Only the overview lists states; it always has a listing.
        return [name for name in self.listing if name.startswith(prefix)]

    def raw(self, name: str) -> dict[str, Any]:
        """An unvalidated state object; damaged or missing ones read as empty."""
        try:
            value = self.store.peek(name, {})
        except CorruptState:
            self.damaged.add(name)
            return {}
        return value if isinstance(value, dict) else {}


def _confirm_target(proposal: Proposal) -> str:
    """Label of the confirm button outside the test mode."""
    target = "Als Aufgabe anlegen" if proposal.kind == ProposalKind.TASK else "Im Kalender anlegen"
    if proposal.target_event_id is not None:
        target = "Termin absagen" if proposal.is_cancellation else "Bestehenden Termin aktualisieren"
    return tr(target)




def _moment(value: date | datetime | None, configured_timezone: str) -> datetime | None:
    """A date as the start of that day in the configured zone, so dates and times compare."""
    if value is None or isinstance(value, datetime):
        return value
    return datetime(value.year, value.month, value.day, tzinfo=ZoneInfo(configured_timezone))


def _open_actions(proposal: Proposal, editing: bool, blocked: bool) -> set[CommandKind]:
    """The actions of an open proposal without a saved answer or pause."""
    actions = {CommandKind.REJECT, CommandKind.ALREADY_DONE}
    if not blocked:
        actions.add(CommandKind.ANSWER)
    if proposal.status == ProposalStatus.PENDING_CONFIRMATION:
        actions.add(CommandKind.CONFIRM)
    if editing:
        actions.add(CommandKind.CANCEL_CLARIFICATION)
    if proposal.duplicate_check_failed:
        actions.add(CommandKind.RECHECK)
    if proposal.calendar_candidates:
        actions.add(CommandKind.CHOOSE_EVENT)
    if proposal.field_conflicts:
        actions.add(CommandKind.CHOOSE_VARIANT)
    return actions


def conflict_choices(proposal: Proposal, configured_timezone: str) -> tuple[ConflictChoice, ...]:
    """Field conflicts with their values in the configured zone (5.9.3)."""
    zone = ZoneInfo(configured_timezone)
    return tuple(ConflictChoice(
        id=item.id, label=tr(conflicts.label(item)), question=conflicts.question(item, proposal.sources, zone),
        stored_question=item.question,
        options=tuple(ConflictOption(id=variant.id, origin=conflicts.origin_text(variant, proposal.sources),
                                     value=conflicts.value_text(item, variant, zone),
                                     button=conflicts.button_text(item, variant, zone),
                                     keep=variant.origin != "source")
                      for variant in item.variants))
        for item in proposal.field_conflicts)


def correction_rows(proposal: Proposal, configured_timezone: str) -> tuple[tuple[str, str, str, str, str], ...]:
    """10.3.2: each corrected value before and after, each with the mail it comes from."""
    zone = ZoneInfo(configured_timezone)
    rows = []
    for item in proposal.corrections:
        shown = FieldConflict(id="korrektur-1", field=item.field, variants=[item.before, item.after], question="-")
        before = item.before.model_copy(update={"origin": "source"})
        rows.append((tr(conflicts.label(shown)), conflicts.value_text(shown, item.before, zone),
                     conflicts.origin_text(before, proposal.sources), conflicts.value_text(shown, item.after, zone),
                     conflicts.origin_text(item.after, proposal.sources)))
    return tuple(rows)


def _mail_position(mail: _MailSummary | None, proposal: Proposal) -> tuple[int, int]:
    if mail is None:
        return (0, 0)
    ids = mail.proposal_ids
    return (mail.uid, ids.index(proposal.id) if proposal.id in ids else 0)


_SHOWN_PREFIXES = (state_names.PROPOSAL_PREFIX, state_names.MAIL_PREFIX, state_names.CLARIFICATION_PREFIX,
                   state_names.WRITE_VERIFICATION_PREFIX)


def _shown(name: str) -> bool:
    # 10.5.2: context hints depend on the context and on the project of a mail's case.
    return name.startswith(_SHOWN_PREFIXES) or name in {"telegram-dialog", "telegram-outbox", "context", "cases",
                                                        "projects"}


def _fingerprint(relevance: list[RelevanceView], open_views: list[ProposalView],
                 recent: list[ProposalView]) -> str:
    """Changes whenever something visible in the overview changes."""
    parts = [f"r:{item.mail_id}:{item.version}" for item in relevance]
    parts += [f"p:{view.mail_id}:{view.proposal_id}:{view.version}:{view.status}:"
              f"{view.state}:{view.current}" for view in open_views]
    parts += [f"d:{view.mail_id}:{view.proposal_id}:{view.version}:{view.status}:{view.state}"
              for view in recent]
    return hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()[:16]


__all__ = ["ERROR_LABELS", "ErrorView", "MailView", "Overview", "ProposalView", "STAGE_LABELS",
           "SystemStatus", "RECENT_LIMIT", "RelevanceView",
           "RunStatus", "STATUS_LABELS"]
