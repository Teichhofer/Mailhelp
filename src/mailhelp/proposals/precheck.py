"""Vollautomatischer Vorab-Dubletten- und Aktualisierungsabgleich vor der Entscheidungsvorlage."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

from ..domain.proposal import (
    DuplicateMatchInfo,
    DuplicateSource,
    Proposal,
    ProposalClassification,
    ProposalKind,
    ProposalStatus,
)
from ..external.calendar import CalendarOperations
from ..external.contracts import MATCHER_EXCLUDED, CalendarOverlapEvent, ExternalWriter, TargetWriter
from ..external.roles import CALENDAR_SLOT, TASK_SLOT, profile_slot, provider_key, slot
from ..logging import EventLogger, NullLogger
from ..persistence.ledger import ActionLedgerPort
from . import conference_supplement, similar_events
from .calendar_target import TARGETED, CalendarTargetFinder, keep_calendar_end


class DuplicatePreCheckService:
    """Pre-check extracted proposals against local ledger, calendar, and task manager."""

    def __init__(
        self,
        writer: ExternalWriter | TargetWriter | None = None,
        ledger: ActionLedgerPort | None = None,
        logger: EventLogger | None = None,
        writers: dict[str, ExternalWriter] | None = None,
        thread_events: similar_events.ThreadEvents | None = None,
    ) -> None:
        self.writer = writer
        self.writers: dict[str, ExternalWriter] = dict(writers) if writers is not None else {}
        if isinstance(writer, TargetWriter):
            self.writers[slot(writer)] = writer
        self.ledger = ledger
        self.logger = logger or NullLogger()
        # 9.12.1: which of the day's entries Mailhelp created from mails of the same thread.
        self.thread_events = thread_events

    def check_proposal(
        self, proposal: Proposal, mail_context: dict[str, Any] | None = None
    ) -> Proposal:
        """Inspect proposal against local and external sources, returning updated proposal."""
        bound = self.writers.get(profile_slot(
            CALENDAR_SLOT if proposal.kind == ProposalKind.EVENT else TASK_SLOT, proposal.target_profile))
        if proposal.target_profile != 1 and bound is None:
            return self._failed(proposal, "target", LookupError("Zielprofil nicht mehr konfiguriert"))
        if isinstance(bound, TargetWriter) and (proposal.target != bound.target or
                proposal.target_provider and proposal.target_provider != provider_key(bound)):
            return self._failed(proposal, "target", ValueError("Zielbindung geändert"))
        # Stufe 1: Lokales ActionLedger
        if self.ledger is not None:
            try:
                priors = self.ledger.prior_actions(proposal)
                if priors:
                    entry = priors[0]
                    # 7.9: "created earlier" does not mean the link of a later mail is there already.
                    supplemented = self._ledger_supplement(proposal, entry.external_id)
                    if supplemented is not None:
                        return supplemented
                    self.logger.event(
                        "INFO", "precheck", "duplicate_found_ledger",
                        proposal_id=proposal.id, action_key=entry.action_key,
                    )
                    return proposal.model_copy(update={
                        "status": ProposalStatus.ALREADY_EXISTS,
                        "duplicate_match": DuplicateMatchInfo(
                            source=DuplicateSource.ACTION_LEDGER,
                            external_id=entry.external_id,
                            external_link=entry.external_link,
                            matched_title=entry.title,
                            details="Bereits erfolgreich über Mailhelp angelegt "
                                    f"({entry.created_at.date().isoformat()})",
                        ),
                    })
            except Exception as exc:
                return self._failed(proposal, "ledger", exc)

        # Stufe 2: Kalender (Google, CalDAV oder Outlook)
        cal_writer = self.writers.get(profile_slot(CALENDAR_SLOT, proposal.target_profile))
        if (proposal.kind == ProposalKind.EVENT and proposal.classification in TARGETED
                and isinstance(cal_writer, CalendarOperations) and cal_writer.role == "calendar"):
            # 4.6: a change or cancellation refers to an existing entry, possibly on
            # another day, and may lack the times the window check needs.
            try:
                return CalendarTargetFinder(cal_writer, self.logger).check(proposal)
            except Exception as exc:
                return self._failed(proposal, "calendar", exc)
        if (
            proposal.kind == ProposalKind.EVENT
            and isinstance(cal_writer, CalendarOperations)
            and cal_writer.role == "calendar"
            and proposal.start is not None
            and proposal.end is not None
        ):
            try:
                return self._check_calendar(proposal, cal_writer, mail_context)
            except Exception as exc:
                return self._failed(proposal, "calendar", exc)

        # Stufe 3: Aufgaben (Todoist, Microsoft To Do oder CalDAV)
        todo_writer = self.writers.get(profile_slot(TASK_SLOT, proposal.target_profile))
        if (
            proposal.kind == ProposalKind.TASK
            and isinstance(todo_writer, TargetWriter)
            and todo_writer.role == "tasks"
        ):
            try:
                result = self._check_todoist(proposal, todo_writer)
                if result is not None:
                    return result
            except Exception as exc:
                return self._failed(proposal, "todoist", exc)

        return proposal

    def choose_calendar_event(self, proposal: Proposal, candidate: int) -> Proposal:
        """Bind a change or cancellation to the offered candidate the user picked (4.6, 17.4)."""
        writer = self.writers.get(profile_slot(CALENDAR_SLOT, proposal.target_profile))
        if not isinstance(writer, CalendarOperations) or not 0 <= candidate < len(proposal.calendar_candidates):
            raise ValueError("Dieser Kalendertermin wird nicht mehr angeboten")
        return CalendarTargetFinder(writer, self.logger).choose(
            proposal, proposal.calendar_candidates[candidate].event_id)

    def _failed(self, proposal: Proposal, service: str, exc: Exception) -> Proposal:
        self.logger.event("WARNING", "precheck", f"{service}_check_failed", error=type(exc).__name__)
        return proposal.model_copy(update={"duplicate_check_failed": True,
            "status": ProposalStatus.NEEDS_CLARIFICATION,
            "open_questions": list(dict.fromkeys([*proposal.open_questions,
                "Dublettenprüfung nicht verfügbar; vor einer Anlage erneut prüfen."]))})

    def _check_calendar(self, proposal: Proposal, writer: CalendarOperations,
                        mail_context: dict[str, Any] | None = None) -> Proposal:
        assert proposal.start is not None and proposal.end is not None

        start_dt = (proposal.start if isinstance(proposal.start, datetime)
                    else datetime.combine(proposal.start, datetime.min.time(), UTC))
        end_dt = (proposal.end if isinstance(proposal.end, datetime)
                  else datetime.combine(proposal.end, datetime.min.time(), UTC))

        if proposal.duplicate_match is not None and proposal.duplicate_match.similarity_score is not None:
            # 9.12.1: a possible match is found anew each time; an earlier one may be gone.
            proposal = proposal.model_copy(update={"duplicate_match": None})
        search_start = start_dt - timedelta(days=1)
        search_end = end_dt + timedelta(days=1)

        events = writer.fetch_events_in_window(search_start, search_end, strict=True)
        for item in events:
            is_match = False
            if writer.calendar_matcher is not None:
                safe = item.model_dump(mode="json", exclude=set(MATCHER_EXCLUDED))
                matching = proposal.model_copy(update={"title": proposal.base_title or proposal.title})
                _call_id, decision = writer.calendar_matcher(matching, safe)
                is_match = decision.same_event
            else:
                is_match = (
                    item.summary.strip().casefold() == (proposal.base_title or proposal.title).strip().casefold()
                )

            if is_match:
                proposal = keep_calendar_end(proposal, item)
                changes, _interval = writer.time_changes(proposal, item)
                is_reschedule_or_cancel = bool(changes) or proposal.classification in {
                    ProposalClassification.CHANGE,
                    ProposalClassification.CANCELLATION,
                }
                supplement = conference_supplement.plan(proposal, item)
                conference_supplement.log(self.logger, proposal, item, supplement)
                if is_reschedule_or_cancel or supplement.supplement is not None:
                    self.logger.event(
                        "INFO", "precheck", "reschedule_detected" if is_reschedule_or_cancel else "supplement_detected",
                        proposal_id=proposal.id, existing_event_id=item.id,
                    )
                    return self._supplemented(proposal.model_copy(update={
                        "target_event_id": item.id,
                        "time_changes": changes,
                        "is_cancellation": proposal.classification == ProposalClassification.CANCELLATION,
                    }), supplement)
                else:
                    self.logger.event(
                        "INFO", "precheck", "duplicate_found_calendar",
                        proposal_id=proposal.id, existing_event_id=item.id,
                    )
                    return proposal.model_copy(update={
                        "status": ProposalStatus.ALREADY_EXISTS, "calendar_supplement": None,
                        "duplicate_match": DuplicateMatchInfo(
                            source=DuplicateSource.GOOGLE_CALENDAR,
                            external_id=item.id,
                            external_link=item.htmlLink,
                            matched_title=item.summary or proposal.title,
                            details=f"Bereits im Kalender eingetragen ({writer.label})",
                        ),
                    })
        return self._possible(proposal, writer, events, mail_context)

    def _possible(self, proposal: Proposal, writer: CalendarOperations, events: list[CalendarOverlapEvent],
                  mail_context: dict[str, Any] | None) -> Proposal:
        """9.12.1: no identity found; the most similar entry of the same day, for the user to decide."""
        ids = frozenset(item.id for item in events)
        thread = self.thread_events(mail_context, ids) if self.thread_events is not None and ids else frozenset()
        found = similar_events.best(proposal, events, writer.calendar_timezone or "UTC",
                                    people=similar_events.sender(mail_context), thread_events=thread)
        if found is None:
            return proposal
        self.logger.event("INFO", "precheck", "possible_duplicate_found", proposal_id=proposal.id,
                          existing_event_id=found.event.id, reasons=",".join(found.reasons))
        return proposal.model_copy(update={"duplicate_match": similar_events.match_info(found, proposal.title)})

    def _ledger_supplement(self, proposal: Proposal, external_id: str | None) -> Proposal | None:
        """A supplement of the entry Mailhelp created earlier; None when nothing is missing there."""
        writer = self.writers.get(profile_slot(CALENDAR_SLOT, proposal.target_profile))
        if (proposal.kind != ProposalKind.EVENT or proposal.video_link is None or external_id is None
                or not isinstance(writer, CalendarOperations) or writer.role != "calendar"):
            return None
        existing = writer.existing_event(external_id)
        if existing is None:
            return None
        supplement = conference_supplement.plan(proposal, existing)
        conference_supplement.log(self.logger, proposal, existing, supplement)
        if supplement.supplement is None:
            return None
        return self._supplemented(proposal.model_copy(update={
            "target_event_id": existing.id, "time_changes": [], "is_cancellation": False}), supplement)

    @staticmethod
    def _supplemented(proposal: Proposal, supplement: conference_supplement.SupplementPlan) -> Proposal:
        # Only a new link conflict changes the status (it asks which link applies).
        return conference_supplement.apply(proposal, supplement)

    def _check_todoist(self, proposal: Proposal, writer: TargetWriter) -> Proposal | None:
        tasks = writer.fetch_active_tasks(strict=True)
        norm_title = proposal.title.strip().casefold()
        for task in tasks:
            if task.content.strip().casefold() == norm_title:
                self.logger.event(
                    "INFO", "precheck", "duplicate_found_todoist",
                    proposal_id=proposal.id, task_id=str(task.id),
                )
                return proposal.model_copy(update={
                    "status": ProposalStatus.ALREADY_EXISTS,
                    "duplicate_match": DuplicateMatchInfo(
                        source=DuplicateSource.TODOIST,
                        external_id=str(task.id),
                        external_link=task.url,
                        matched_title=task.content or proposal.title,
                        details=f"Bereits als Aufgabe vorhanden ({writer.label})",
                    ),
                })
        return None
