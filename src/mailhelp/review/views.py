"""Read models: open decisions, proposal cards, recent results and run status.

Views only read.  They use ``JsonStore.peek_model``, so no migration is saved,
no damaged file is moved and nothing is written; a damaged record is skipped
and counted.  Each view is built under the store's thread lock and therefore
reflects one consistent moment, even while the main thread keeps working.
"""

from __future__ import annotations

import hashlib
import time
from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from .. import state_names
from ..domain.context import Hint
from ..domain.mail import MailState
from ..domain.prepared import PreparedMail
from ..domain.processing import (
    AnswerStatus,
    ProposalClarificationState,
    ProposalRevisionStatus,
    TelegramDialogState,
    TelegramOutboxState,
)
from ..domain.proposal import (
    UNVERIFIED_LEGACY_ACTOR,
    Proposal,
    ProposalKind,
    ProposalStatus,
    answerable_questions,
    reconciliation_only,
)
from ..domain.relevance import RelevanceDialogStatus
from ..domain.run import MailRunState
from ..domain.verification import OPERATIONS, VerificationState, WriteVerification, operation_id
from ..external.reminders import is_important
from ..formatting import format_datetime_local
from ..i18n import current, stored, tr
from ..persistence.storage import JsonStore
from ..processing.attachments import AttachmentCache
from . import context, field_evidence, sender_check, sent_release
from .calendar_display import affected, candidate_label, compared
from .cards import answer_example, card_content, display_question, sender_name, yes_no_question
from .commands import CommandKind
from .service import proposal_creation_time
from .verification_texts import VerificationSummary, summary
from .view_models import (
    _CHANGE_EXAMPLE as _CHANGE_EXAMPLE,
)
from .view_models import (
    _CHANGE_QUESTION as _CHANGE_QUESTION,
)
from .view_models import (
    _EPOCH as _EPOCH,
)
from .view_models import (
    _OPEN as _OPEN,
)
from .view_models import (
    _SHOWN_PREFIXES as _SHOWN_PREFIXES,
)
from .view_models import (
    ERROR_LABELS as ERROR_LABELS,
)
from .view_models import (
    ERROR_LIMIT as ERROR_LIMIT,
)
from .view_models import (
    OVERVIEW_MAX_AGE_SECONDS as OVERVIEW_MAX_AGE_SECONDS,
)
from .view_models import (
    RECENT_LIMIT as RECENT_LIMIT,
)
from .view_models import (
    STAGE_LABELS as STAGE_LABELS,
)
from .view_models import (
    STATUS_LABELS as STATUS_LABELS,
)
from .view_models import (
    AgendaEntry as AgendaEntry,
)
from .view_models import (
    ConflictChoice as ConflictChoice,
)
from .view_models import (
    ConflictOption as ConflictOption,
)
from .view_models import (
    ErrorView as ErrorView,
)
from .view_models import (
    MailboxProgress,
    correction_rows,
    facts_of,
)
from .view_models import (
    MailView as MailView,
)
from .view_models import (
    Model as Model,
)
from .view_models import (
    Overview as Overview,
)
from .view_models import (
    ProposalView as ProposalView,
)
from .view_models import (
    RelevanceView as RelevanceView,
)
from .view_models import (
    RunStatus as RunStatus,
)
from .view_models import (
    SystemStatus as SystemStatus,
)
from .view_models import (
    _confirm_target as _confirm_target,
)
from .view_models import (
    _fingerprint as _fingerprint,
)
from .view_models import (
    _mail_position as _mail_position,
)
from .view_models import (
    _MailSummary as _MailSummary,
)
from .view_models import (
    _moment as _moment,
)
from .view_models import (
    _open_actions as _open_actions,
)
from .view_models import (
    _Reader as _Reader,
)
from .view_models import (
    _same as _same,
)
from .view_models import (
    _shown as _shown,
)
from .view_models import (
    _summary as _summary,
)
from .view_models import (
    conflict_choices as conflict_choices,
)
from .view_models import (
    count_processed as count_processed,
)
from .view_models import (
    german_number as german_number,
)
from .view_models import (
    processed as processed,
)


class ReviewViews:
    """Build read models from the persisted state without changing it."""

    def __init__(self, store: JsonStore, configured_timezone: str, test_mode: bool = False) -> None:
        self.store, self.configured_timezone, self.test_mode = store, configured_timezone, test_mode
        # Account id -> (number, label) of every enabled mailbox; empty with a single mailbox (3.1).
        self.mailboxes: dict[str, tuple[int, str]] = {}
        self.profile_label: Callable[[Proposal], str] = lambda proposal: ""
        self.profile_available: Callable[[Proposal], bool] = lambda proposal: True
        self.reminder_setting: Callable[[Proposal], tuple[bool, int]] = lambda proposal: (True, 5)
        self.removal_window_minutes: Callable[[], int] = lambda: 10
        # 7.2: whether the target of a proposal can remove an entry (``TargetWriter.supports_remove``).
        self.removable: Callable[[Proposal], bool] = lambda proposal: True
        # 10.3.3: whether a sent message (conversation source) may still be shown, and the releases in force.
        self.sent_available: Callable[[str], bool] = lambda source: True
        self.sent_scope: Callable[[], str] = lambda: ""
        # (cache key, monotonic time, overview): reading every state took up to seconds per page view.
        self._overview: tuple[tuple[Any, ...], float, Overview] | None = None
        self.clock: Callable[[], float] = time.monotonic

    def overview(self) -> Overview:
        """Rebuilt after a state change; the overview depends on stored state alone.

        File metadata and a maximum age also catch files changed outside this
        process, including an in-place repair or damage to an existing record.
        """
        with self.store.locked():
            now = self.clock()
            listing = self.store.scan()
            # Only states shown in the overview count; mailbox polls and queues do not.
            relevant = tuple(item for item in listing.items() if _shown(item[0]))
            # The views hold texts of the reader's language (7.5.4): one cached overview per language.
            key = (self.store.settings_revision, relevant,
                   tuple(sorted(self.mailboxes.items())), self.profile_label, self.profile_available, current(),
                   self.sent_scope())
            cached = self._overview
            if cached is not None and cached[0] == key and now - cached[1] < OVERVIEW_MAX_AGE_SECONDS:
                return cached[2]
            reader = _Reader(self.store, listing=listing)
            agenda: list[AgendaEntry] = []
            proposals = self._proposals(reader, agenda)
            relevance = self._relevance(reader)
            failed = self._failed(reader)
            run = self._run(reader)
        open_views = [view for view, _ in sorted(
            (item for item in proposals if item[0].status in _OPEN),
            key=lambda item: (not item[0].current, item[1], item[0].mail_id, item[0].proposal_id))]
        recent = sorted((view for view, _ in proposals if view.status not in _OPEN),
                        key=lambda view: view.updated_at or _EPOCH, reverse=True)[:RECENT_LIMIT]
        overview = Overview(
            relevance=tuple(relevance), open=tuple(open_views), recent=tuple(recent),
            run=run, damaged=len(reader.damaged), failed=failed, agenda=tuple(agenda),
            fingerprint=_fingerprint(relevance, open_views, recent) + "-" + hashlib.sha256(
                repr(key[:2]).encode()).hexdigest()[:8],
        )
        self._overview = (key, now, overview)
        return overview

    def proposal(self, mail_id: str, proposal_id: str, version: int | None = None) -> ProposalView | None:
        """Resolve by identity, independently of the recent-results window."""
        with self.store.locked():
            reader = _Reader(self.store)
            item = reader.model(state_names.proposal(mail_id, proposal_id, version), Proposal)
            if item is None or (item.source_mail_id, item.id) != (mail_id, proposal_id):
                return None
            mail = reader.model(state_names.mail(mail_id), MailState)
            pointer = reader.model("telegram-dialog", TelegramDialogState) or TelegramDialogState()
            clarification = reader.model(state_names.clarification(mail_id, proposal_id, item.version),
                                         ProposalClarificationState)
            outbox = reader.model("telegram-outbox", TelegramOutboxState) or TelegramOutboxState()
            gate = outbox.active
            current = gate is not None and (gate.mail_id, gate.proposal_id) == (mail_id, proposal_id)
            queued = any((entry.mail_id, entry.proposal_id, entry.version) ==
                         (mail_id, proposal_id, item.version) for entry in outbox.entries)
            return self._view(item, mail, clarification, pointer, current, queued, self._verification(reader, item),
                              context.resolver(self.store), sender_check.resolver(context.index(self.store).known))

    def system(self, now: datetime | None = None) -> SystemStatus:
        """Operating figures from the stored state; nothing is changed."""
        now = now or datetime.now(UTC)
        with self.store.locked():
            reader = _Reader(self.store)
            mails = [state for name in state_names.mail_state_names(self.store)
                     if (state := reader.model(name, MailState)) is not None]
            runs = [run for name in self.store.names(state_names.MAIL_RUN_PREFIX)
                    if (run := reader.model(name, MailRunState)) is not None]
            outbox = reader.model("telegram-outbox", TelegramOutboxState) or TelegramOutboxState()
            inbox = reader.raw("telegram-inbox")
            budget = reader.raw("llm-budget")
            proposals = [proposal for name in self.store.names(state_names.PROPOSAL_PREFIX)
                         if not state_names.is_proposal_snapshot(name)
                         if (proposal := reader.model(name, Proposal)) is not None]
        analysis: dict[str, int] = {}
        for run in runs:
            for entry in run.entries:
                if entry.analysis_terminal is not None:
                    analysis[entry.analysis_terminal] = analysis.get(entry.analysis_terminal, 0) + 1
        counts: dict[ProposalStatus, int] = {}
        for proposal in proposals:
            counts[proposal.status] = counts.get(proposal.status, 0) + 1
        failed = sorted(((state, state.error) for state in mails
                         if state.error is not None and not state.processing_filed),
                        key=lambda pair: pair[1].occurred_at, reverse=True)
        calls = budget.get("calls")
        entries = inbox.get("entries")
        return SystemStatus(
            already_done=sum(proposal.resolution == "already_done" for proposal in proposals),
            mails_total=len(mails),
            mails_failed=len(failed),
            mails_processed=sum(processed(state) for state in mails),
            mails_deferred=sum(state.deferred_until is not None and state.deferred_until > now
                               for state in mails),
            mails_waiting_relevance=sum(state.awaiting_relevance for state in mails),
            last_processed=max((state.updated_at for state in mails), default=None),
            analysis=analysis,
            run_total=sum(len(run.entries) for run in runs),
            run_finished=sum(entry.analysis_terminal is not None for run in runs for entry in run.entries),
            proposals=counts,
            errors=tuple(ErrorView(
                mail_id=state.id,
                subject=state.display_headers.subject if state.display_headers else "Mail ohne Betreff",
                stage=STAGE_LABELS[error.stage.value], cause=ERROR_LABELS[error.code.value],
                occurred_at=error.occurred_at, retryable=error.retryable,
                next_attempt=state.deferred_until,
                attempts=state.processing_retry.attempts if state.processing_retry else 0,
                abandoned=state.processing_retry.abandoned if state.processing_retry else False,
                first_failed_at=state.processing_retry.first_failed_at if state.processing_retry else None,
                stage_code=error.stage.value, cause_code=error.code.value,
            ) for state, error in failed[:ERROR_LIMIT]),
            telegram_held=len(outbox.entries),
            telegram_unprocessed=len(entries) if isinstance(entries, list) else 0,
            llm_calls_last_minute=(sum(isinstance(value, (int, float)) and now.timestamp() - value < 60
                                       for value in calls) if isinstance(calls, list) else 0),
        )

    def mailbox_label(self, account: str) -> str:
        """The configured label, "Entferntes Postfach" for an unknown account; empty with one mailbox."""
        if not self.mailboxes:
            return ""
        return self.mailboxes.get(account, (0, "Entferntes Postfach"))[1]

    def mail(self, mail_id: str) -> MailView | None:
        """The mail with its complete text, or None if no such mail is known."""
        with self.store.locked():
            state = _Reader(self.store).model(state_names.mail(mail_id), MailState)
        if state is None:
            return None
        content = state.prepared or PreparedMail()
        display = state.display_headers
        sender = display.sender if display else content.headers.sender or "—"
        subject = display.subject if display else content.headers.subject or "—"
        received = None
        stamp = content.received
        if stamp is not None:
            try:
                received = format_datetime_local(datetime.fromisoformat(stamp), self.configured_timezone)
            except ValueError:
                received = None
        omitted = content.metadata.get("attachments_omitted")
        originals = AttachmentCache(self.store).originals(mail_id) if content.text is not None else {}
        return MailView(
            mail_id=mail_id, sender=sender, subject=subject, received=received, text=content.text,
            attachments_omitted=omitted if isinstance(omitted, int) else 0,
            text_shortened=content.metadata.get("text_shortened") is True,
            extracted_attachments=tuple(content.extracted_attachments),
            calendar_events=tuple(content.calendar_events), originals=originals,
            mailbox=self.mailbox_label(state.imap.account_id))

    def _relevance(self, reader: _Reader) -> list[RelevanceView]:
        result = []
        for name in reader.names(state_names.MAIL_PREFIX):
            if not state_names.is_mail_state(name):
                continue
            mail = reader.project(name, MailState, _summary)
            dialog = mail.relevance_dialog if mail is not None else None
            if dialog is None or dialog.status != RelevanceDialogStatus.OPEN:
                continue
            headers = mail.display_headers  # type: ignore[union-attr]
            result.append(RelevanceView(
                mail_id=dialog.mail_id, version=dialog.version,
                sender=sender_name(headers.sender) if headers else "—",
                subject=headers.subject if headers else "Mail ohne Betreff",
                arrived_at=mail.created_at))  # type: ignore[union-attr]
        return result

    @staticmethod
    def _failed(reader: _Reader) -> int:
        """9.8.9: from the same cached mail summaries as the relevance questions, so no page reads every mail."""
        return sum(1 for name in reader.names(state_names.MAIL_PREFIX) if state_names.is_mail_state(name)
                   and (mail := reader.mail_summary(name)) is not None and mail.failed)

    def _run(self, reader: _Reader) -> RunStatus:
        counters: dict[str, int] = {}
        progress = []
        complete, started = True, None
        for name in reader.names(state_names.MAIL_RUN_PREFIX):
            run = reader.model(name, MailRunState)
            if run is None:
                continue
            for key, value in run.counters.model_dump().items():
                counters[key] = counters.get(key, 0) + value
            account = name.removeprefix(state_names.MAIL_RUN_PREFIX)
            progress.append(MailboxProgress(self.mailbox_label(account), run.run_id.hex[:8],
                                            run.created_at, run.counters.model_dump()))
            complete = complete and run.run_complete
            started = run.created_at if started is None else max(started, run.created_at)
        return RunStatus(counters=counters, run_complete=complete, started_at=started, mailboxes=tuple(progress))

    def _proposals(self, reader: _Reader, agenda: list[AgendaEntry]) -> list[tuple[ProposalView, tuple[int, int]]]:
        pointer = reader.model("telegram-dialog", TelegramDialogState) or TelegramDialogState()
        outbox = reader.model("telegram-outbox", TelegramOutboxState) or TelegramOutboxState()
        queued = {(entry.mail_id, entry.proposal_id, entry.version)
                  for entry in outbox.entries if entry.kind == "proposal"}
        gate = outbox.active
        mails: dict[str, _MailSummary | None] = {}
        result = []
        # 10.5.2: context, cases and projects are read once for all proposals.
        hints = context.resolver(self.store)
        check = sender_check.resolver(context.index(self.store).known)
        for name in reader.names(state_names.PROPOSAL_PREFIX):
            if state_names.is_proposal_snapshot(name):
                continue
            proposal = reader.model(name, Proposal)
            if proposal is None:
                continue
            mail_id = proposal.source_mail_id
            if mail_id not in mails:
                mails[mail_id] = reader.mail(mail_id)
            mail = mails[mail_id]
            clarification = reader.model(
                state_names.clarification(mail_id, proposal.id, proposal.version),
                ProposalClarificationState)
            current = (gate is not None and gate.kind == "proposal"
                       and (gate.mail_id, gate.proposal_id) == (mail_id, proposal.id))
            view = self._view(proposal, mail, clarification, pointer, current,
                              (mail_id, proposal.id, proposal.version) in queued, self._verification(reader, proposal),
                              hints, check)
            result.append((view, _mail_position(mail, proposal)))
            if proposal.start is not None or proposal.due is not None:
                agenda.append(AgendaEntry(mail_id, proposal.id, proposal.kind.value, view.card.title, proposal.status,
                                          proposal.start, proposal.end, proposal.due, is_important(proposal),
                                          proposal.external_id or proposal.target_event_id or ""))
        return result

    def _verification(self, reader: _Reader, proposal: Proposal) -> VerificationSummary | None:
        if proposal.status not in {ProposalStatus.VERIFYING, ProposalStatus.CREATED}:
            return None
        for operation in OPERATIONS:
            record = reader.model(state_names.write_verification(operation_id(
                proposal.source_mail_id, proposal.id, proposal.version, operation)), WriteVerification)
            if record is not None:
                return summary(record, ZoneInfo(self.configured_timezone))
        return None

    def _view(self, proposal: Proposal, mail: MailState | _MailSummary | None,
              clarification: ProposalClarificationState | None,
              pointer: TelegramDialogState, current: bool, queued: bool,
              verification: VerificationSummary | None,
              hints: Callable[[Proposal], tuple[Hint, ...]], check: Callable[[str, bool], str]) -> ProposalView:
        # 10.5.0: a passage of a sent message whose release was revoked is not shown as the backing of a field.
        shown = not sent_release.blocked(proposal, self.sent_available)
        proposal = sent_release.visible(proposal, self.sent_available)
        open_ = proposal.status in _OPEN
        editing = open_ and (pointer.mail_id, pointer.proposal_id, pointer.version) == (
            proposal.source_mail_id, proposal.id, proposal.version)
        answer_saved = (clarification is not None and clarification.authorized_answer is not None
                        and clarification.answer_status != AnswerStatus.INVALID) or (
            editing and pointer.retry_required)
        paused = clarification is not None and ProposalRevisionStatus.PAUSED in {
            clarification.interpretation_status, clarification.proposal_revision_status}
        card = card_content(proposal, self.configured_timezone, self.test_mode,
                            reminder_setting=self.reminder_setting(proposal))
        label = self.profile_label(proposal)
        if label:
            card = replace(card, profile_label=label, target=proposal.target)
        question = example = None
        answerable = answerable_questions(proposal)
        # 5.0.3: a reconciliation block is decided in the Vorschlagsabgleich, not answered.
        blocked = open_ and reconciliation_only(proposal)
        if open_ and answerable:
            question = display_question(answerable[0])
            example = answer_example(answerable[0])
        elif open_ and (editing or not card.writable):
            question, example = tr(_CHANGE_QUESTION), tr(_CHANGE_EXAMPLE)
        state, actions = self._state_and_actions(proposal, open_, editing, answer_saved, paused, blocked,
                                                 verification)
        headers = mail.display_headers if mail is not None else None
        target = _confirm_target(proposal)
        can_remove = self._can_remove(proposal, verification)
        return ProposalView(
            mail_id=proposal.source_mail_id, proposal_id=proposal.id,
            version=proposal.version, status=proposal.status, card=card,
            sender=sender_name(headers.sender) if headers else "—",
            subject=headers.subject if headers else "—",
            state=state, editing=editing, answer_saved=answer_saved, paused=paused,
            current=current and open_, queued=queued and open_,
            question=question, example=example,
            yes_no=bool(open_ and answerable) and yes_no_question(answerable[0]),
            reconciliation_required=blocked,
            actions=frozenset(actions),
            confirm_label=tr("Simulieren") if self.test_mode else target,
            external_link=proposal.external_link if proposal.status == ProposalStatus.CREATED else None,
            updated_at=mail.updated_at if mail is not None else None,
            duplicate_match=proposal.duplicate_match,
            target_event_id=proposal.target_event_id,
            time_changes=proposal.time_changes,
            comparison=(compared(proposal.previous_interval, proposal.start, proposal.end, self.configured_timezone)
                        if proposal.previous_interval is not None and not proposal.is_cancellation else None),
            cancellation=(affected(proposal.previous_interval, proposal.title, self.configured_timezone)
                          if proposal.previous_interval is not None and proposal.is_cancellation else None),
            is_cancellation=proposal.is_cancellation,
            calendar_supplement=None if proposal.is_cancellation else proposal.calendar_supplement,
            series_key=proposal.series_key, base_title=proposal.base_title,
            calendar_candidates=tuple(candidate_label(item, self.configured_timezone)
                                      for item in proposal.calendar_candidates),
            mail_link=proposal.mail_link,
            verification=verification,
            conflicts=conflict_choices(proposal, self.configured_timezone),
            arrived_at=mail.created_at if mail is not None else None,
            due_at=_moment(proposal.start or proposal.due, self.configured_timezone),
            reject_reason=proposal.reject_reason,
            can_remove=can_remove,
            conversation_source=conversation_source(proposal, self.configured_timezone),
            corrections=correction_rows(proposal, self.configured_timezone),
            field_evidence=field_evidence.evidence(
                proposal, mail.facts if isinstance(mail, _MailSummary) else
                facts_of(mail) if mail is not None else field_evidence.UNREADABLE,
                ZoneInfo(self.configured_timezone), shown=shown),
            context_hints=hints(proposal),
            sender_check=check(headers.sender, proposal.is_cancellation) if headers else "",
        )

    def _state_and_actions(self, proposal: Proposal, open_: bool, editing: bool, answer_saved: bool, paused: bool,
                           blocked: bool, verification: VerificationSummary | None) -> tuple[str, set[CommandKind]]:
        """The status line of the card and the actions it offers."""
        actions = (_open_actions(proposal, editing, blocked)
                   if open_ and not answer_saved and not paused else set())
        if paused:
            state = tr("Verarbeitung pausiert – bitte Betreiber prüfen lassen")
        elif answer_saved:
            state = tr("Antwort gespeichert – wird verarbeitet")
        elif editing:
            state = tr("Rückfrage offen")
        else:
            done = proposal.resolution == "already_done"
            state = tr("Schon erledigt" if done else STATUS_LABELS[proposal.status])
        if not self.profile_available(proposal):
            actions.discard(CommandKind.CONFIRM)
            state = tr("Zielprofil nicht verfügbar – Zugriff prüfen oder Ziel umstellen")
        if proposal.status == ProposalStatus.CONFIRMED and proposal.confirmed_web_actor == UNVERIFIED_LEGACY_ACTOR:
            state = tr("Freigabe des Altbestands nicht prüfbar – Anlage gesperrt")
        if verification is not None:
            state = stored(verification.title)
            if verification.recheckable and proposal.status == ProposalStatus.VERIFYING:
                actions.add(CommandKind.VERIFY_ENTRY)
        if (proposal.status == ProposalStatus.ALREADY_EXISTS and proposal.kind == ProposalKind.EVENT
                and proposal.video_link is not None and not paused):
            # 7.9: only on request: compare the received link with the calendar entry again.
            actions.add(CommandKind.RECHECK)
        return state, actions

    def _can_remove(self, proposal: Proposal, verification: VerificationSummary | None) -> bool:
        """A created entry can be removed while its removal window is open and the provider supports it."""
        return (
            proposal.status == ProposalStatus.CREATED
            and not self.test_mode
            and proposal.external_id is not None
            and (verification is None or verification.creation and verification.state != VerificationState.UNSUPPORTED)
            and proposal.target_event_id is None
            and self.removable(proposal)
            and self._is_within_removal_window(proposal)
        )

    def _is_within_removal_window(self, proposal: Proposal) -> bool:
        created = proposal_creation_time(self.store, proposal)
        if created is None:
            return True
        now = datetime.now(UTC)
        window = timedelta(minutes=self.removal_window_minutes())
        return now <= created + window


def conversation_source(proposal: Proposal, zone: str) -> tuple[str, str] | None:
    """10.3.1: who wrote the earlier passage the evidence quotes, and where it is shown.

    A sent message has no page of its own; its link leads to the conversation on the page of the mail.
    """
    ref = proposal.conversation_source
    if ref is None:
        return None
    when = format_datetime_local(ref.sent_at, zone)
    text = (tr("Eigene Nachricht vom {when}", when=when) if ref.speaker == "self"
            else tr("Nachricht einer anderen Person vom {when}", when=when))
    link = (f"/mail/{ref.source}" if ref.kind == "mail" else f"/mail/{proposal.source_mail_id}") + "#verlauf-titel"
    return text, link
