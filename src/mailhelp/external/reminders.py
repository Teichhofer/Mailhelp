"""8.4: Provider-neutral calendar reminder calculation, payloads, facts and previews.

9.12.2 (Planung 9.12, AP 39): the lead of a new event follows its kind – travel, a doctor, an office or exam,
school, a video call – and is longer for an event the mail calls important; it is never shorter than the user's
own setting. An all-day event is reminded on the evening before (18:00 local time). Reminders switched off in the
settings stay off. The user's own choice for one proposal wins; a change of an existing entry keeps the reminders
the entry has, so none is added twice. Google Calendar, Outlook and CalDAV all offer one reminder shown on the
device (Google ``popup``, Outlook ``isReminderOn``, CalDAV ``VALARM`` with ``ACTION:DISPLAY``), for all-day events
as well; Google accepts at most four weeks, which every offered choice stays below.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Literal

from mailhelp.domain.proposal import Proposal, ProposalKind
from mailhelp.domain.proposal_models import MAX_REMINDER_MINUTES
from mailhelp.i18n import msg, tr

_ISO_DURATION = re.compile(r"^-?PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$")


# Minutes before midnight of an all-day event: 18:00 local time on the day before. The clock changes in the early
# morning, so these six hours never contain one.
ALL_DAY_EVENING = 6 * 60
ReminderSource = Literal["user", "suggested", "off", "existing"]
# (kind, words, lead in minutes); the first kind whose word occurs in title or place counts.
KINDS: tuple[tuple[str, tuple[str, ...], int], ...] = (
    ("travel", ("flug", "abflug", "flughafen", "zug", "bahnhof", "abfahrt", "reise", "check-in", "fähre"), 180),
    ("medical", ("arzt", "ärztin", "zahnarzt", "kinderarzt", "hausarzt", "augenarzt", "frauenarzt", "hautarzt",
                 "tierarzt", "praxis", "klinik", "krankenhaus", "untersuchung", "impfung", "physio", "therapie",
                 "vorsorge", "zahnreinigung"), 60),
    ("office", ("amt", "behörde", "bürgerbüro", "gericht", "notar", "prüfung", "klausur", "vorstellungsgespräch"),
     60),
    ("school", ("elternabend", "elternsprechtag", "schule", "kita", "klasse", "lehrer"), 30),
)
VIDEO_LEAD = 10
_IMPORTANT = re.compile(r"\b(?:wichtig|dringend|unbedingt|pflicht|verbindlich|nicht vergessen)", re.IGNORECASE)
KIND_LABELS = {
    "travel": msg("Vorlauf für Reisen"), "medical": msg("Vorlauf für Arzttermine"),
    "office": msg("Vorlauf für Ämter und Prüfungen"), "school": msg("Vorlauf für Schultermine"),
    "video": msg("Vorlauf für Videotermine"), "user": msg("von dir gewählt"),
}


@dataclass(frozen=True)
class ReminderPlan:
    """The reminder of one event: minutes before the start (None: none), why, and whether it may be changed."""

    minutes: int | None
    source: ReminderSource
    kind: str = ""
    important: bool = False


def _words(proposal: Proposal) -> str:
    return " ".join((proposal.base_title or proposal.title, proposal.location or "")).casefold()


def event_kind(proposal: Proposal) -> tuple[str, int] | None:
    """The kind of a timed event and its lead; None for an ordinary one."""
    text = _words(proposal)
    for kind, words, lead in KINDS:
        if any(re.search(r"(?<![^\W\d_])" + re.escape(word), text) for word in words):
            return kind, lead
    if proposal.meeting_mode == "video":
        return "video", VIDEO_LEAD
    return None


def plan(proposal: Proposal, enabled: bool, configured: int) -> ReminderPlan | None:
    """The reminder for a new event (None for anything else): the user's choice, else the suggestion."""
    if proposal.kind != ProposalKind.EVENT:
        return None
    if proposal.target_event_id is not None or proposal.is_cancellation:
        return ReminderPlan(None, "existing")
    return for_new_entry(proposal, enabled, configured)


def is_important(proposal: Proposal) -> bool:
    """The mail calls the event or task important (also used for follow-ups since 10.2.0)."""
    return bool(_IMPORTANT.search(" ".join((proposal.title, proposal.description, proposal.evidence))))


def for_new_entry(proposal: Proposal, enabled: bool, configured: int) -> ReminderPlan:
    """The reminder of an event entered now – also one replacing a changed entry that is gone."""
    if proposal.reminder is not None:
        return ReminderPlan(proposal.reminder.minutes, "user", "user")
    if not enabled:
        return ReminderPlan(None, "off")
    if proposal.all_day:
        return ReminderPlan(ALL_DAY_EVENING, "suggested", "all_day")
    kind, lead = event_kind(proposal) or ("setting", configured)
    important = is_important(proposal)
    if important:
        lead = max(lead * 2, 60)
    if lead < configured:
        # The user's own setting asks for more time than the kind of event.
        kind, lead = "setting", configured
    return ReminderPlan(min(lead, MAX_REMINDER_MINUTES), "suggested", kind, important)


def plan_payload(reminder: ReminderPlan) -> dict[str, Any]:
    """The Google-format ``reminders`` of a new entry; no minutes means none."""
    if reminder.minutes is None:
        return {"useDefault": False, "overrides": []}
    return {"useDefault": False, "overrides": [{"method": "popup", "minutes": reminder.minutes}]}


def _before_midnight(minutes: int) -> str:
    """When an all-day event's reminder comes, in local time: *minutes* before the midnight it begins with."""
    days, moment = -(-minutes // 1440), (-minutes) % 1440
    clock = f"{moment // 60}:{moment % 60:02d}"
    if days == 0:
        return tr("Erinnerung: zum Beginn des Tages")
    if days == 1:
        return tr("Erinnerung: am Vortag um {clock} Uhr", clock=clock)
    return tr("Erinnerung: {days} Tage vorher um {clock} Uhr", days=days, clock=clock)


def plan_text(reminder: ReminderPlan | None, *, all_day: bool) -> str | None:
    """The card line: when the reminder comes and why; None where no reminder is written."""
    if reminder is None:
        return None
    if reminder.source == "existing":
        return tr("Erinnerung: bleibt wie im Kalender")
    if reminder.minutes is None:
        return tr("Erinnerung: keine")
    text = (_before_midnight(reminder.minutes) if all_day
            else reminder_preview_text(True, reminder.minutes, all_day=False))
    assert text is not None
    reasons = [tr(KIND_LABELS[reminder.kind])] if reminder.kind in KIND_LABELS else []
    if reminder.important:
        reasons.append(tr("als wichtig genannt"))
    return text + (f" ({', '.join(reasons)})" if reasons else "")


def effective_reminder(enabled: bool, minutes: int, *, all_day: bool) -> int | None:
    """Return the effective reminder offset in minutes, or ``None`` when no alarm applies."""
    if all_day or not enabled:
        return None
    return minutes


def google_reminders_payload(enabled: bool, minutes: int, *, all_day: bool) -> dict[str, Any] | None:
    """Return the Google-format ``reminders`` dict for timed events, or ``None`` for all-day."""
    if all_day:
        return None
    if not enabled:
        return {"useDefault": False, "overrides": []}
    return {"useDefault": False, "overrides": [{"method": "popup", "minutes": minutes}]}


def reminder_fact_from_google(reminders: dict[str, Any] | None) -> str | None:
    """Normalize a Google ``reminders`` object into a comparable verification fact."""
    if not isinstance(reminders, dict):
        return None
    if reminders.get("useDefault") is True:
        return "default"
    if reminders.get("useDefault") is not False:
        return None
    overrides = reminders.get("overrides")
    if not overrides:
        return "none"
    if isinstance(overrides, list):
        for item in overrides:
            if isinstance(item, dict) and item.get("method") == "popup" and isinstance(item.get("minutes"), int):
                return str(item["minutes"])
    return "other"


def reminder_fact_from_microsoft(is_reminder_on: bool | None, minutes: int | None) -> str | None:
    """Normalize Microsoft Graph ``isReminderOn`` / ``reminderMinutesBeforeStart`` into a fact."""
    if is_reminder_on is None:
        return None
    if not is_reminder_on:
        return "none"
    if minutes is None:
        return "other"
    return str(minutes)


def trigger_for_minutes(minutes: int) -> str:
    """Return the RFC 5545 VALARM TRIGGER value for ``minutes`` before start."""
    return "PT0S" if minutes == 0 else f"-PT{minutes}M"


def minutes_from_trigger(trigger: str) -> int | None:
    """Parse an RFC 5545 relative TRIGGER duration into whole minutes."""
    match = _ISO_DURATION.fullmatch(trigger.strip().upper())
    if match is None:
        return None
    hours = int(match.group(1) or 0)
    mins = int(match.group(2) or 0)
    secs = int(match.group(3) or 0)
    if secs != 0:
        return None
    return hours * 60 + mins


def reminder_preview_text(
    enabled: bool,
    minutes: int,
    *,
    all_day: bool,
    operation: str = "create",
    duplicate_skipped: bool = False,
) -> str | None:
    """Return the localized preview line for Web and Telegram, or ``None`` if not applicable."""
    if all_day or operation == "cancel" or duplicate_skipped:
        return None
    if not enabled:
        return tr("Erinnerung: keine")
    if minutes == 0:
        return tr("Erinnerung: zum Beginn")
    if minutes == 1:
        return tr("Erinnerung: 1 Minute vor Beginn")
    return tr("Erinnerung: {minutes} Minuten vor Beginn", minutes=minutes)
