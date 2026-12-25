"""Trusted construction of proposals from schema-validated LLM facts."""
from __future__ import annotations

import hashlib
import json
from collections import Counter
from collections.abc import Sequence
from typing import Any

from ..config import EventDefaultsSettings, TargetSettings
from ..domain.event_series import dated_title
from ..domain.extraction import ExtractedEvent, ExtractedTask, ExtractionCountConflict, ParsedCalendarEvent
from ..domain.proposal import (
    InvitationIdentity,
    KnownTemporalFacts,
    Proposal,
    ProposalCertainty,
    ProposalClassification,
    ProposalKind,
    ProposalResponsibility,
    ProposalStatus,
)
from .action_normalization import (
    MailDateContext,
    NormalizationResult,
    TemporalValue,
    normalize_task_due,
    recover_task_due,
    resolve_day,
)
from .event_defaults import normalized_event
from .task_steps import subtasks

_RESPONSIBILITY_QUESTION = "Ist die Nutzerin oder der Nutzer für diesen Eintrag zuständig?"
_CERTAINTY_QUESTIONS = {
    "uncertain": "Ist die extrahierte Information sicher belegt?",
    "contradictory": "Wie soll der Widerspruch in den Angaben aufgelöst werden?",
}
_CLASSIFICATION_QUESTIONS = {
    "non_binding": "Soll der nicht bindende Hinweis dennoch als neuer Eintrag angelegt werden?",
    "already_completed": "Der Eintrag ist bereits abgeschlossen und nicht direkt ausführbar.",
    "change": "Welcher bestehende Eintrag soll geändert werden?",
    "cancellation": "Welcher bestehende Eintrag soll storniert werden?",
    "recurring": "Wiederkehrende Einträge werden nicht automatisch angelegt.",
    "unsupported": "Diese Art von Eintrag wird nicht unterstützt.",
}
_DESCRIPTION_LIMIT = 4000


class ProposalBuilder:
    """The sole trust boundary for proposal identity, routing, and initial status."""

    def __init__(self, source_mail_id: str, targets: TargetSettings, context: MailDateContext,
                 source_sender: str = "—", source_subject: str = "—",
                 event_defaults: EventDefaultsSettings | None = None, target_profile: int = 1,
                 mail_link: str | None = None) -> None:
        self.source_mail_id = source_mail_id
        self.targets = targets
        self.context = context
        self.source_sender = source_sender
        self.source_subject = source_subject
        self.event_defaults = event_defaults
        self.target_profile = target_profile
        # 4.7: built by domain.deep_links from the Message-ID; never from extracted text.
        self.mail_link = mail_link

    def _description(self, value: str | None, kind: str) -> str:
        """Add bounded, application-owned source details to every external description.

        The link to the original mail (4.7) ends the block: a Markdown link in a task
        (Todoist shows it clickable), the bare link in a calendar description.
        """
        mail_date = self.context.date_header_parsed or self.context.imap_received_at or "—"
        reference = (f"Absender: {self.source_sender}\n"
                     f"Betreff: {self.source_subject}\n"
                     f"Mail-Datum: {mail_date}")
        if self.mail_link is not None:
            reference += (f"\n📧 [Original-E-Mail öffnen]({self.mail_link})" if kind == "task"
                          else f"\n📧 Original-E-Mail öffnen: {self.mail_link}")
        separator = "\n\n" if value else ""
        available = _DESCRIPTION_LIMIT - len(separator) - len(reference)
        description = (value or "")[:max(0, available)]
        return f"{description}{separator}{reference}"

    @staticmethod
    def _questions(item: ExtractedTask | ExtractedEvent, temporal_question: str | None) -> list[str]:
        questions: list[str] = []
        if temporal_question:
            questions.append(temporal_question)
        if item.responsibility != "user":
            questions.append(_RESPONSIBILITY_QUESTION)
        certainty = _CERTAINTY_QUESTIONS.get(item.certainty)
        if certainty:
            questions.append(certainty)
        classification = _CLASSIFICATION_QUESTIONS.get(item.classification)
        if classification:
            questions.append(classification)
        return questions

    def _identity(self, kind: str, item: ExtractedTask | ExtractedEvent, position: int,
                  used: set[str]) -> str:
        facts = item.model_dump(mode="json")
        if facts.get("original_date_text", "") is None:
            # 4.6 field: an extraction without it keeps the identity it had before.
            del facts["original_date_text"]
        evidence = " ".join(item.evidence.split()).casefold()
        material = json.dumps({"mail": self.source_mail_id, "kind": kind,
                               "evidence": evidence, "facts": facts},
                              ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        base = "p_" + hashlib.sha256(material.encode()).hexdigest()[:24]
        candidate = base
        if candidate in used:
            candidate = "p_" + hashlib.sha256(f"{material}\0{position}".encode()).hexdigest()[:24]
        if candidate in used:
            raise ValueError("Vorschlags-ID-Kollision innerhalb einer Mail")
        used.add(candidate)
        return candidate

    def build(self, tasks: list[ExtractedTask], events: list[ExtractedEvent],
              count_conflicts: list[ExtractionCountConflict] | None = None,
              calendar_events: Sequence[ParsedCalendarEvent | dict[str, Any]] | None = None) -> list[Proposal]:
        """Build deterministic proposals without changing the extracted cardinality."""
        used_ids: set[str] = set()
        proposals, ics_summaries = self._calendar_proposals(calendar_events, used_ids)
        filtered_events = [e for e in events if e.title.strip().casefold() not in ics_summaries]
        entries: list[tuple[str, ExtractedTask | ExtractedEvent]] = [
            *(("task", item) for item in tasks), *(("event", item) for item in filtered_events)
        ]
        for position, (kind, item) in enumerate(entries):
            proposals.append(self._extracted_proposal(kind, item, position, used_ids))
        counts = Counter(item.series_key for item in proposals if item.kind == ProposalKind.EVENT)
        proposals = [self._series_title(item, counts) for item in proposals]
        return [
            item.model_copy(update={"schema_version": 3, "target_profile": self.target_profile}) for item in proposals
        ]

    @staticmethod
    def _series_title(item: Proposal, counts: Counter) -> Proposal:
        if item.kind != ProposalKind.EVENT or counts[item.series_key] < 2:
            return item
        facts = item.known_temporal_facts
        day = item.start or (facts.date if facts is not None else None)
        return item.model_copy(update={"title": dated_title(item.base_title or item.title, day)})

    def _calendar_proposals(self, calendar_events: Sequence[ParsedCalendarEvent | dict[str, Any]] | None,
                            used_ids: set[str]) -> tuple[list[Proposal], set[str]]:
        """Complete proposals from calendar attachments and their titles."""
        proposals: list[Proposal] = []
        cal_items: list[ParsedCalendarEvent] = []
        ics_summaries: set[str] = set()
        if calendar_events:
            for item in calendar_events:
                cal = item if isinstance(item, ParsedCalendarEvent) else ParsedCalendarEvent.model_validate(item)
                cal_items.append(cal)
                ics_summaries.add(cal.summary.strip().casefold())

        for pos_offset, cal in enumerate(cal_items):
            evidence = "Aus Kalenderanhang übernommen"
            classification = (
                ProposalClassification.CANCELLATION
                if cal.status == "CANCELLED"
                else ProposalClassification.NEW
            )
            raw_id = hashlib.sha256(
                f"{self.source_mail_id}:cal:{cal.uid or cal.summary}".encode()
            ).hexdigest()[:24]
            cand_id = f"p_{raw_id}"
            if cand_id in used_ids:
                cand_id = f"p_{hashlib.sha256(f'{cand_id}:{pos_offset}'.encode()).hexdigest()[:24]}"
            used_ids.add(cand_id)
            cancelled = classification == ProposalClassification.CANCELLATION
            # A cancellation names no calendar entry yet; the pre-check finds it (4.6).
            # Setting is_cancellation here made every cancelled attachment invalid.
            questions = [_CLASSIFICATION_QUESTIONS["cancellation"]] if cancelled else []
            proposals.append(Proposal(
                schema_version=2,
                id=cand_id,
                version=1,
                kind=ProposalKind.EVENT,
                responsibility=ProposalResponsibility.USER,
                certainty=ProposalCertainty.CERTAIN,
                classification=classification,
                title=cal.summary,
                description=self._description(cal.description, "event"), mail_link=self.mail_link,
                evidence=evidence,
                source_mail_id=self.source_mail_id,
                open_questions=questions,
                location=cal.location,
                video_link=cal.video_link,
                target=self.targets.calendar_target,
                status=ProposalStatus.NEEDS_CLARIFICATION if cancelled else ProposalStatus.PENDING_CONFIRMATION,
                start=cal.start,
                end=cal.end,
                all_day=cal.all_day,
                end_origin="calendar", target_provider=self.targets.calendar_binding,
                # 9.11.1: the invitation's identity lets a later revision find this event again.
                invitation=(InvitationIdentity(uid=cal.uid, sequence=cal.sequence, recurrence_id=cal.recurrence_id)
                            if cal.uid else None),
            ))
        return proposals, ics_summaries

    def _extracted_proposal(self, kind: str, item: ExtractedTask | ExtractedEvent, position: int,
                            used_ids: set[str]) -> Proposal:
        """One proposal from an extracted task or event, with its open questions."""
        # A deadline missing from due_text but unambiguous in the verbatim
        # evidence is recovered; the identity still uses the raw extraction.
        temporal: NormalizationResult | None
        mode, origin, applied = "unknown", "unknown", None
        if isinstance(item, ExtractedTask):
            due_item = recover_task_due(item)
            temporal = normalize_task_due(due_item, self.context) if due_item.due_text is not None else None
        else:
            temporal, mode, origin, applied = normalized_event(item, self.context, self.event_defaults)
        question = temporal.question if temporal is not None else None
        questions = self._questions(item, question)
        values: dict[str, Any] = {}
        values.update(meeting_mode=mode, end_origin=origin, default_duration_minutes=applied,
                      target_provider=self.targets.task_binding if kind == "task" else self.targets.calendar_binding)
        if isinstance(item, ExtractedTask):
            # 10.5.1 (AP 26): steps strung together in the description or the evidence, by fixed rules; a simple
            # task stays undivided. They are part of the first version and confirmed with it.
            values["subtasks"] = subtasks(item.description or "", item.evidence, item.title)
        if temporal is not None and temporal.resolved:
            if kind == "task":
                values["due"] = temporal.value
            else:
                assert isinstance(temporal.value, TemporalValue)
                values.update(start=temporal.value.start, end=temporal.value.end,
                              all_day=temporal.value.all_day)
        elif kind == "event" and temporal is not None and (
                temporal.known_date is not None or temporal.known_start is not None or
                temporal.known_start_time is not None):
            values["known_temporal_facts"] = KnownTemporalFacts(
                date=temporal.known_date, start=temporal.known_start,
                start_time=temporal.known_start_time, end_date=temporal.known_end_date)
        if temporal is not None:
            values["temporal_fact"] = temporal.temporal_fact
        if isinstance(item, ExtractedEvent) and item.classification == "change":
            # 4.6: the earlier day locates the existing calendar entry.
            values["original_date"] = resolve_day(item.original_date_text, self.context, item.evidence)
        target = self.targets.task_target if kind == "task" else self.targets.calendar_target
        status = (ProposalStatus.PENDING_CONFIRMATION
                  if item.classification == "new" and item.responsibility == "user"
                  and item.certainty == "certain" and not questions
                  else ProposalStatus.NEEDS_CLARIFICATION)
        return Proposal(
            schema_version=2, id=self._identity(kind, item, position, used_ids), version=1,
            kind=ProposalKind(kind), responsibility=ProposalResponsibility(item.responsibility),
            certainty=ProposalCertainty(item.certainty),
            classification=ProposalClassification(item.classification), title=item.title,
            description=self._description(item.description, kind), evidence=item.evidence, mail_link=self.mail_link,
            source_mail_id=self.source_mail_id, open_questions=questions,
            location=item.location if isinstance(item, ExtractedEvent) else None,
            video_link=item.video_link if isinstance(item, ExtractedEvent) else None,
            duration_minutes=(item.duration_minutes
                              if isinstance(item, ExtractedEvent) else None),
            duration_is_upper_bound=(item.duration_is_upper_bound
                                     if isinstance(item, ExtractedEvent) else False),
            target=target, status=status, external_id=None, external_link=None,
            uncertain_notified=False, simulation_notified=False, **values,
        )
