"""Pure Telegram message splitting and proposal rendering.

Proposals are rendered as a compact card built from the channel-neutral card
content (:mod:`mailhelp.review.cards`), so Telegram and the web show the same
information.  The complete data stays in the stored proposal and is written to
Todoist or Google Calendar unchanged.
"""

from __future__ import annotations

import re
from zoneinfo import ZoneInfo

from ..domain.proposal import Proposal, ProposalKind
from ..i18n import stored, tr
from ..proposals import conflicts
from ..review.calendar_display import candidate_label, change_parts
from ..review.cards import (
    CERTAINTY,
    CLASSIFICATION,
    DESCRIPTION_LIMIT,
    EVIDENCE_LIMIT,
    QUESTION_DISPLAY,
    RESPONSIBILITY,
    SUBJECT_LIMIT,
    answer_example,
    card_content,
    display_date,
    display_question,
    event_time,
    sender_name,
    shorten,
)
from ..review.cards import mail_line as mail_line

_VERSION = re.compile(r" \(Version \d+\)")


def split_message(text: str, limit: int = 4000) -> list[str]:
    if limit < 1:
        raise ValueError("limit muss positiv sein")
    return [text[index : index + limit] for index in range(0, len(text), limit)] or [""]


def numbered_message_parts(
    sender: str, subject: str, text: str, limit: int = 4000, mailbox: str = ""
) -> list[str]:
    """Split text and repeat a one-line mail context on every part.

    The part counter is shown only when the text really needs several messages.
    """
    if not sender or not subject:
        raise ValueError("Absender und Betreff werden benötigt")
    if limit < 32:
        raise ValueError("limit ist zu klein für eine sichere Zuordnung")
    header = mail_line(sender, subject, mailbox)
    count = 1
    while True:
        prefix = f"{header} · Teil {count}/{count}\n" if count > 1 else f"{header}\n"
        chunks = split_message(text, limit - len(prefix))
        if len(chunks) == count:
            break
        count = len(chunks)
    if count == 1:
        return [f"{header}\n{chunks[0]}"]
    return [f"{header} · Teil {index}/{count}\n{part}" for index, part in enumerate(chunks, 1)]


def _calendar_lines(proposal: Proposal, configured_timezone: str) -> list[str]:
    """The change against the calendar and the entries offered for a choice (4.6, 17.4)."""
    lines = []
    match = proposal.duplicate_match
    if match is not None and match.similarity_score is not None:
        # 9.12.1: a possible match and its reasons; the confirmation asks before creating anything.
        lines.append(tr("🔁 Möglicherweise schon im Kalender: „{title}“", title=match.matched_title))
        lines.extend(f"- {stored(reason)}" for reason in match.details.splitlines()[1:])
    if proposal.target_event_id is not None:
        if proposal.is_cancellation:
            lines.append(tr("❌ Termin im Kalender stornieren: Der bestehende Eintrag wird nach Bestätigung abgesagt"))
        elif proposal.time_changes:
            # Telegram messages are plain text: "bisher … → neu …" instead of strike-through.
            lines.append(tr("🔄 Terminänderung gegenüber Kalender:"))
            for change in proposal.time_changes:
                parts = change_parts(change)
                lines.append(tr("- {field}: bisher {before} → neu {after}", field=parts[0], before=parts[1],
                                after=parts[2]) if parts else f"- {change}")
        elif proposal.calendar_supplement is None:
            lines.append(tr("🔄 Terminänderung gegenüber Kalender"))
        supplement = None if proposal.is_cancellation else proposal.calendar_supplement
        if supplement is not None:
            # 7.9: the concrete addition to the existing entry, old value named on a replacement.
            lines.append(tr("🔗 Bestehenden Termin aktualisieren: Videolink ergänzen") if supplement.previous is None
                         else tr("🔗 Bestehenden Termin aktualisieren: Videolink ersetzen"))
            if supplement.previous is not None:
                lines.append(tr("- bisher: {link}", link=supplement.previous))
            lines.append(tr("- neu: {link}", link=supplement.proposed))
    if proposal.calendar_candidates:
        lines.append(tr("📅 Passende Kalendertermine:"))
        lines.extend(f"{index}. {candidate_label(item, configured_timezone)}"
                     for index, item in enumerate(proposal.calendar_candidates, 1))
    return lines


def _conflict_lines(proposal: Proposal, configured_timezone: str) -> list[str]:
    """5.9.4: each field conflict with every value and its origin; buttons follow below."""
    zone = ZoneInfo(configured_timezone)
    lines = []
    for conflict in proposal.field_conflicts:
        lines.append(tr("⚠️ Widerspruch: {field} – welcher Wert soll gelten?", field=tr(conflicts.label(conflict))))
        lines.extend(f"• {conflicts.origin_text(variant, proposal.sources)}: "
                     f"{conflicts.value_text(conflict, variant, zone)}" for variant in conflict.variants)
    return lines


def _step_lines(steps: tuple[str, ...], notes: tuple[str, ...] = ()) -> list[str]:
    """9.12.3: the steps of a task, numbered; nothing without steps. 10.5.1: then how the service shows them."""
    if not steps:
        return []
    return [tr("☑️ Teilschritte:"), *(f"{number}. {step}" for number, step in enumerate(steps, 1)),
            *(f"ℹ️ {note}" for note in notes)]


def format_proposal(
    proposal: Proposal,
    configured_timezone: str,
    test_mode: bool = False,
    *,
    reminder_setting: tuple[bool, int] | None = None,
) -> str:
    """Render a compact card: title and time first, deviations and questions after."""
    card = card_content(proposal, configured_timezone, test_mode, reminder_setting=reminder_setting)
    event = card.kind == ProposalKind.EVENT
    version = f" ({tr('Version {number}', number=card.version)})" if card.version > 1 else ""
    lines = [f"{tr('📅 Termin') if event else tr('✅ Aufgabe')}{version}: {card.title}"]
    if card.when:
        lines.append(f"🕒 {card.when}")
    if card.reminder:
        lines.append(f"🔔 {card.reminder}")
    if card.location:
        lines.append(f"📍 {card.location}")
    if card.video_link:
        lines.append(f"🔗 {card.video_link}")
    if card.due:
        lines.append(tr("🕒 Fällig: {due}", due=card.due))
    if card.target_hint:
        lines.append(f"ℹ️ {card.target_hint}")
    lines.extend(_step_lines(card.steps, card.steps_notes))
    if card.responsibility:
        lines.append(tr("Zuständig: {value}", value=card.responsibility))
    if card.certainty:
        lines.append(tr("Sicherheit: {value}", value=card.certainty))
    if card.classification:
        lines.append(tr("Einordnung: {value}", value=card.classification))
    lines.extend(_calendar_lines(proposal, configured_timezone))
    if not card.writable:
        lines.append(tr("⚠️ Kann nicht automatisch angelegt werden – bitte manuell prüfen."))
    elif test_mode:
        lines.append(tr("🧪 Testmodus: Der Eintrag wird nur simuliert, nicht extern angelegt."))
    lines.extend(_conflict_lines(proposal, configured_timezone))
    shown = {conflict.question for conflict in proposal.field_conflicts}
    questions = [question for question in card.questions if question not in shown]
    if questions:
        lines.append(tr("❓ Offen:"))
        lines.extend(f"- {question}" for question in questions)
    if card.description:
        lines.append(f"📝 {card.description}")
    lines.append(tr("Beleg: „{evidence}“", evidence=card.evidence))
    if proposal.mail_link is not None and proposal.mail_link.startswith("message://"):
        # Telegram buttons only open https links; Apple Mail's link stays copyable text.
        lines.append(tr("📧 Original-Mail (Apple Mail): {link}", link=proposal.mail_link))
    return "\n".join(lines)


def clarification_prompt(proposal: Proposal, configured_timezone: str) -> str:
    """Ask exactly one question, with the known time and a fitting example."""
    if proposal.open_questions:
        question = proposal.open_questions[0]
        text = f"❓ {display_question(question)}"
        example = answer_example(question)
    else:
        text = tr("✏️ Was soll an „{title}“ geändert werden?", title=proposal.title)
        example = tr("„Titel: Elternabend“ oder „Ort: Raum 3“")
    if proposal.open_questions:
        context = f"„{proposal.title}“"
        if proposal.kind == ProposalKind.EVENT:
            when = event_time(proposal, configured_timezone)
            if when:
                context += f" · {when}"
        elif proposal.due is not None:
            context += " · " + tr("fällig {date}", date=display_date(proposal.due, configured_timezone))
        text += f"\n{context}"
    hint = tr("z. B. {example} · ", example=example) if example else ""
    return f"{text}\n{hint}" + tr("/abbrechen beendet die Bearbeitung")


def revision_summary(previous: Proposal, current: Proposal, configured_timezone: str) -> str:
    """List what the answer changed; a new version number alone is not an edit."""
    def lines(proposal: Proposal) -> list[str]:
        rendered = format_proposal(proposal, configured_timezone).splitlines()
        # The header carries the title, which can change; only its version is ignored.
        return [_VERSION.sub("", rendered[0]), *rendered[1:]]

    before, after = lines(previous), lines(current)
    if before == after:
        return tr("Übernommen – keine sichtbare Änderung.")
    new_questions = [f"- {display_question(question)}" for question in current.open_questions
                     if question not in previous.open_questions]
    added = [line for line in after if line not in before
             and line != tr("❓ Offen:") and line not in new_questions]
    text = tr("Übernommen") + (":\n" + "\n".join(added) if added else ".")
    if new_questions:
        text += "\n" + tr("Neu offen:") + "\n" + "\n".join(new_questions)
    return text


__all__ = [
    "CERTAINTY", "CLASSIFICATION", "DESCRIPTION_LIMIT", "EVIDENCE_LIMIT",
    "QUESTION_DISPLAY", "RESPONSIBILITY", "SUBJECT_LIMIT", "answer_example",
    "clarification_prompt", "display_date", "display_question", "format_proposal",
    "mail_line", "numbered_message_parts", "revision_summary", "sender_name",
    "shorten", "split_message",
]
