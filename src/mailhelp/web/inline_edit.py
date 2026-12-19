"""9.10.9 (Planung 9.10, AP 21): edit title, date, time and target directly on a card in the list.

Saving queues the existing version-bound EDIT command: it makes a new unconfirmed version and never writes to a
calendar or task service, and a confirmation of the older version is refused afterwards. The form's address
carries the version it was opened with. app.js finds a draft again by its form's address, so a live update never
moves a draft onto a newer version unseen: a change from Telegram or a second window meanwhile is shown as a
conflict before anything is saved.
"""
from __future__ import annotations

import secrets
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import date, datetime, time
from typing import TYPE_CHECKING
from urllib.parse import parse_qs
from zoneinfo import ZoneInfo

from pydantic import ValidationError

from .. import state_names
from ..domain.proposal import Proposal, ProposalKind, ProposalStatus
from ..i18n import de, msg, tr
from ..mailbox.mailbox_settings import profile_label
from ..proposals.profile_binding import choices
from ..review.commands import CommandKind, CommandSource, ReviewCommand
from ..review.editing import ProposalEditPatch, local_time
from ..review.inbox import CommandConflict, CommandInboxFull
from ..review.view_models import ProposalView
from ..review.views import STATUS_LABELS
from .auth import WebSession
from .history_site import PROPOSAL_PATH
from .http import Request, Response
from .pages import e, layout, notice

if TYPE_CHECKING:
    from .site import MailhelpSite

OPEN = frozenset({ProposalStatus.PENDING_CONFIRMATION, ProposalStatus.NEEDS_CLARIFICATION})
SUFFIX = "/schnell"
TITLE_LIMIT = 500


@dataclass(frozen=True)
class Values:
    """What the form shows or what was sent, as text."""

    title: str
    day: str
    clock: str
    profile: str = ""
    # 9.12.2: "auto", "none" or minutes before the start; empty where the form has no such field.
    reminder: str = ""


# 9.12.2: the reminders on offer; a choice of the user outside these stays selectable as it is.
TIMED_REMINDERS = (("0", msg("Zum Beginn")), ("10", msg("10 Minuten vorher")), ("30", msg("30 Minuten vorher")),
                   ("60", msg("1 Stunde vorher")), ("120", msg("2 Stunden vorher")), ("180", msg("3 Stunden vorher")),
                   ("1440", msg("1 Tag vorher")))
ALL_DAY_REMINDERS = (("360", msg("Am Vortag um 18:00 Uhr")), ("900", msg("Am Vortag um 9:00 Uhr")),
                     ("1800", msg("2 Tage vorher um 18:00 Uhr")), ("0", msg("Zum Beginn des Tages")))


def reminder_value(proposal: Proposal) -> str:
    choice = proposal.reminder
    if choice is None:
        return "auto"
    return "none" if choice.minutes is None else str(choice.minutes)


def has_reminder(proposal: Proposal) -> bool:
    """A new event has a reminder to choose; a change keeps the entry's own."""
    return (proposal.kind == ProposalKind.EVENT and proposal.target_event_id is None
            and not proposal.is_cancellation)


def reminder_options(proposal: Proposal) -> list[tuple[str, str]]:
    options = [("auto", tr("Vorschlag von Mailhelp")), ("none", tr("Keine Erinnerung"))]
    options += [(value, tr(label)) for value, label in (ALL_DAY_REMINDERS if proposal.all_day else TIMED_REMINDERS)]
    current = reminder_value(proposal)
    if current not in {value for value, _label in options}:
        options.append((current, tr("{minutes} Minuten vorher", minutes=current)))
    return options


def shown(proposal: Proposal, zone: str) -> Values:
    """The card's current values in the configured time zone."""
    moment = proposal.start if proposal.kind == ProposalKind.EVENT else proposal.due
    reminder = reminder_value(proposal) if has_reminder(proposal) else ""
    if isinstance(moment, datetime):
        local = moment.astimezone(ZoneInfo(zone))
        return Values(proposal.title, local.date().isoformat(), local.strftime("%H:%M"), reminder=reminder)
    return Values(proposal.title, moment.isoformat() if moment is not None else "", "", reminder=reminder)


def has_clock(proposal: Proposal) -> bool:
    return not (proposal.kind == ProposalKind.EVENT and proposal.all_day)


def sent(form: dict[str, str]) -> Values:
    return Values(form.get("title", "").strip(), form.get("datum", "").strip(), form.get("uhrzeit", "").strip(),
                  form.get("zielprofil", "").strip(), form.get("erinnerung", "").strip())


def _date(text: str) -> date | None:
    try:
        return date.fromisoformat(text) if len(text) == 10 else None
    except ValueError:
        return None


def _clock(text: str) -> time | None:
    try:
        return time.fromisoformat(text) if len(text) == 5 else None
    except ValueError:
        return None


def _all_day(proposal: Proposal, day: date) -> dict[str, str]:
    """An all-day event moves by whole days; its length stays."""
    start, end = proposal.start, proposal.end
    changes = {"start": day.isoformat()}
    if type(start) is date and type(end) is date:  # all-day values are plain dates
        changes["end"] = (end + (day - start)).isoformat()
    return changes


def _timed(proposal: Proposal, day: date, clock: time, zone: str, errors: dict[str, str]) -> dict[str, str]:
    """A timed event or task at *clock*; an event keeps its duration."""
    try:
        moment = local_time(datetime.combine(day, clock).isoformat(timespec="minutes"), zone)
    except ValueError:
        errors["uhrzeit"] = msg("Diese Uhrzeit gibt es an diesem Tag wegen der Zeitumstellung nicht oder doppelt.")
        return {}
    assert isinstance(moment, datetime)
    if proposal.kind == ProposalKind.TASK:
        return {"due": moment.isoformat()}
    changes = {"start": moment.isoformat()}
    if isinstance(proposal.start, datetime) and isinstance(proposal.end, datetime):
        changes["end"] = (proposal.end + (moment - proposal.start)).isoformat()
    return changes


def moment_changes(values: Values, proposal: Proposal, zone: str, errors: dict[str, str]) -> dict[str, str]:
    """The patch fields for a changed date or time; an error is recorded at its field."""
    current = shown(proposal, zone)
    clock_shown = has_clock(proposal)
    if values.day == current.day and (not clock_shown or values.clock == current.clock):
        return {}
    event = proposal.kind == ProposalKind.EVENT
    day = _date(values.day)
    if values.day and day is None:
        errors["datum"] = msg("Bitte ein gültiges Datum eingeben.")
        return {}
    clock = _clock(values.clock) if clock_shown and values.clock else None
    if clock_shown and values.clock and clock is None:
        errors["uhrzeit"] = msg("Bitte eine Uhrzeit im Format HH:MM eingeben.")
        return {}
    if day is None:
        if event:
            errors["datum"] = msg("Ein Termin braucht ein Datum.")
        elif clock is not None:
            errors["uhrzeit"] = msg("Zur Uhrzeit fehlt das Datum.")
        return {} if event or clock is not None else {"due": ""}
    if event and not clock_shown:
        return _all_day(proposal, day)
    if clock is None:
        if event:
            errors["uhrzeit"] = msg("Bitte eine Uhrzeit angeben.")
            return {}
        return {"due": day.isoformat()}
    return _timed(proposal, day, clock, zone, errors)


def read(values: Values, proposal: Proposal, zone: str,
         offered: dict[int, tuple[str, str]]) -> tuple[dict[str, str], int | None, dict[str, str]]:
    """Patch, chosen target profile and the errors by field."""
    errors: dict[str, str] = {}
    patch: dict[str, str] = {}
    if not values.title:
        errors["title"] = msg("Bitte einen Titel eingeben.")
    elif len(values.title) > TITLE_LIMIT:
        errors["title"] = msg("Der Titel darf höchstens 500 Zeichen lang sein.")
    elif values.title != proposal.title:
        patch["title"] = values.title
    patch.update(moment_changes(values, proposal, zone, errors))
    if values.reminder and has_reminder(proposal) and values.reminder != reminder_value(proposal):
        if values.reminder not in {value for value, _label in reminder_options(proposal)}:
            errors["erinnerung"] = msg("Diese Erinnerung steht nicht zur Wahl.")
        else:
            patch["reminder"] = values.reminder
    profile = None
    if values.profile:
        if not values.profile.isdigit() or int(values.profile) not in offered:
            errors["zielprofil"] = msg("Dieses Ziel steht nicht mehr zur Wahl.")
        else:
            profile = int(values.profile)
    return patch, profile, errors


def _field(ident: str, name: str, label: str, control: str, error: str | None) -> str:
    message = f'<p class="field-error" id="{ident}-{name}-fehler">{e(tr(error))}</p>' if error else ""
    return f'<div class="field"><label for="{ident}-{name}">{e(tr(label))}</label>{control}{message}</div>'


def _invalid(ident: str, name: str, error: str | None) -> str:
    return f' aria-invalid="true" aria-describedby="{ident}-{name}-fehler"' if error else ""


@dataclass(frozen=True)
class Editor:
    """The editor of one card: the proposal, the version it is bound to and the profiles on offer."""

    proposal: Proposal
    version: int
    current_profile: str
    offered: dict[int, tuple[str, str]]

    @property
    def ident(self) -> str:
        return f"schnell-{self.proposal.source_mail_id}-{self.proposal.id}"

    def render(self, csrf: str, zone: str, values: Values | None = None, errors: dict[str, str] | None = None,
               *, opened: bool = False) -> str:
        # Field ids name the version: app.js finds a draft again by its field's id, so after a change meanwhile
        # the draft keeps the version it was begun on, and saving shows the conflict.
        proposal, ident, errors = self.proposal, f"{self.ident}-v{self.version}", errors or {}
        values = values or shown(proposal, zone)
        event = proposal.kind == ProposalKind.EVENT
        parts = [_field(ident, "title", msg("Titel"),
                        f'<input id="{ident}-title" name="title" type="text" value="{e(values.title)}" required '
                        f'maxlength="{TITLE_LIMIT}"{_invalid(ident, "title", errors.get("title"))}>',
                        errors.get("title")),
                 _field(ident, "datum", msg("Datum") if event else msg("Fällig am"),
                        f'<input id="{ident}-datum" name="datum" type="date" value="{e(values.day)}"'
                        f'{" required" if event else ""}{_invalid(ident, "datum", errors.get("datum"))}>',
                        errors.get("datum"))]
        if has_clock(proposal):
            parts.append(_field(ident, "uhrzeit", msg("Uhrzeit"),
                                f'<input id="{ident}-uhrzeit" name="uhrzeit" type="time" value="{e(values.clock)}"'
                                f'{_invalid(ident, "uhrzeit", errors.get("uhrzeit"))}>', errors.get("uhrzeit")))
        if has_reminder(proposal):
            chosen = values.reminder or reminder_value(proposal)
            items = "".join(f'<option value="{e(value)}"{" selected" if value == chosen else ""}>{e(label)}</option>'
                            for value, label in reminder_options(proposal))
            parts.append(_field(ident, "erinnerung", msg("Erinnerung"),
                                f'<select id="{ident}-erinnerung" name="erinnerung"'
                                f'{_invalid(ident, "erinnerung", errors.get("erinnerung"))}>{items}</select>',
                                errors.get("erinnerung")))
        if self.offered:
            options = [("", tr("{name} (bisher)", name=self.current_profile))]
            options += [(str(number), name) for number, (name, _digest) in sorted(self.offered.items())]
            items = "".join(f'<option value="{e(value)}"{" selected" if value == values.profile else ""}>'
                            f'{e(label)}</option>' for value, label in options)
            parts.append(_field(ident, "zielprofil", msg("Ziel"),
                                f'<select id="{ident}-zielprofil" name="zielprofil"'
                                f'{_invalid(ident, "zielprofil", errors.get("zielprofil"))}>{items}</select>',
                                errors.get("zielprofil")))
        action = f"/vorschlag/{proposal.source_mail_id}/{proposal.id}{SUFFIX}?version={self.version}"
        # 9.12.0: the target calendar's day, read before anything is saved or confirmed.
        day_link = (f'<p><a href="/vorschlag/{e(proposal.source_mail_id)}/{e(proposal.id)}/kalendertag'
                    f'?version={self.version}">{e(tr("Kalendertag ansehen"))}</a></p>'
                    if event and proposal.start is not None else "")
        # 9.12.3: the steps of a task and their sources, each edited on its own page.
        day_link += (f'<p><a href="/vorschlag/{e(proposal.source_mail_id)}/{e(proposal.id)}/teilschritte">'
                     f'{e(tr("Teilschritte bearbeiten"))}</a></p>' if not event else "")
        return (f'<details class="inline-edit" id="{self.ident}"{" open" if opened else ""}>'
                f'<summary>{e(tr("Bearbeiten"))}</summary>'
                f'<form method="post" action="{e(action)}" class="inline-edit-form">'
                f'<input type="hidden" name="csrf" value="{e(csrf)}">'
                f'<input type="hidden" name="key" value="{secrets.token_hex(16)}">{"".join(parts)}'
                + day_link +
                f'<p class="meta">{e(tr("Speichern legt eine neue Version an. In Kalender oder Aufgabenliste kommt "
                                        "sie erst nach deiner Bestätigung."))}</p>'
                f'<button class="button primary" type="submit">{e(tr("Änderung speichern"))}</button>'
                f'</form></details>')


class InlineEditing:
    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        site.app.route("POST", PROPOSAL_PATH + SUFFIX, site.signed_in(self.save))

    def editor(self, proposal: Proposal, version: int | None = None) -> Editor:
        runtime = getattr(self.site.mailbox_page, "runtime", None)
        settings = runtime.app.settings if runtime is not None else None
        if settings is None or not settings.target_profiles:
            return Editor(proposal, version or proposal.version, "", {})
        offered = {number: (name, digest) for number, name, digest in choices(settings, proposal)}
        return Editor(proposal, version or proposal.version, profile_label(settings, proposal.target_profile),
                      offered)

    def card(self, stored: Mapping[tuple[str, str], Proposal | None], csrf: str) -> Callable[[ProposalView], str]:
        """The card addition for the list: an editor for every open proposal it can find."""
        zone = self.site.configured_timezone

        def addition(view: ProposalView) -> str:
            proposal = stored.get((view.mail_id, view.proposal_id))
            if proposal is None or proposal.status not in OPEN or proposal.version != view.version:
                return ""
            return self.editor(proposal).render(csrf, zone)
        return addition

    def save(self, request: Request, session: WebSession, form: dict[str, str], mail_id: str,
             proposal_id: str) -> Response:
        raw = parse_qs(request.query, max_num_fields=3).get("version", [""])[0]
        current = self.site.views.store.peek_model(state_names.proposal(mail_id, proposal_id), Proposal)
        if current is None:
            return self.site._reply(request, 404, msg("Vorschlag nicht gefunden."))
        if not raw.isdigit():
            return self.site._reply(request, 422, msg("Die Aktion ist unvollständig oder ungültig."))
        values, key, actor = sent(form), form.get("key", ""), f"web:{session.id}"
        earlier = next((entry for entry in self.site.commands._entries()
                        if isinstance(entry.command, ReviewCommand) and entry.command.idempotency_key == key
                        and entry.command.actor == actor and entry.command.mail_id == mail_id
                        and entry.command.proposal_id == proposal_id), None)
        if earlier is not None:  # the same form sent twice: show the first submission's result
            return Response.redirect(f"/?aktion={earlier.id}#v-{mail_id}-{proposal_id}")
        if current.version != int(raw) or current.status not in OPEN:
            return self.conflict(session, current, values)
        editor = self.editor(current)
        patch, profile, errors = read(values, current, self.site.configured_timezone, editor.offered)
        if errors or (not patch and profile is None):
            return self.again(session, editor, values, errors)
        try:
            command = ReviewCommand(kind=CommandKind.EDIT, source=CommandSource.WEB, actor=actor,
                                    idempotency_key=key, mail_id=mail_id, proposal_id=proposal_id,
                                    version=current.version, patch=ProposalEditPatch.model_validate(patch),
                                    target_profile=profile,
                                    proposal_hash=editor.offered[profile][1] if profile is not None else None)
        except (ValueError, ValidationError):
            return self.site._reply(request, 422, msg("Die Aktion ist unvollständig oder ungültig."))
        try:
            entry, _new = self.site.commands.submit(command)
        except CommandConflict:
            return self.site._reply(request, 422, tr("Diese Aktion wurde bereits mit anderen Angaben gesendet."))
        except CommandInboxFull:
            return self.site._reply(request, 503, tr("Mailhelp ist gerade ausgelastet. Bitte gleich erneut versuchen."))
        except OSError:
            return self.site._reply(request, 503, tr("Die Aktion konnte nicht sicher gespeichert werden. "
                                                     "Bitte denselben Versuch erneut senden."))
        return Response.redirect(f"/?aktion={entry.id}#v-{mail_id}-{proposal_id}")

    def again(self, session: WebSession, editor: Editor, values: Values, errors: dict[str, str]) -> Response:
        """The editor again with each error at its field (or the note that nothing changed)."""
        csrf, zone = self.site.auth.csrf_token(session.id), self.site.configured_timezone
        body = (f'<h1>{e(tr("Vorschlag bearbeiten"))}</h1><p class="lead">{e(editor.proposal.title)}</p>'
                + (notice("Bitte die markierten Felder prüfen.", "warn") if errors
                   else notice("Du hast nichts geändert."))
                + editor.render(csrf, zone, values, errors, opened=True)
                + f'<p><a href="/#v-{e(editor.proposal.source_mail_id)}-{e(editor.proposal.id)}">'
                  f'{e(tr("Zurück zur Übersicht"))}</a></p>')
        return Response.html(422, layout(tr("Vorschlag bearbeiten"), body))

    def conflict(self, session: WebSession, current: Proposal, values: Values) -> Response:
        """A change since the form was opened: nothing is saved; current values beside the entered ones."""
        zone = self.site.configured_timezone
        now = shown(current, zone)
        back = (f'<p><a href="/#v-{e(current.source_mail_id)}-{e(current.id)}">'
                f'{e(tr("Zurück zur Übersicht"))}</a></p>')
        body = f'<h1>{e(tr("Vorschlag inzwischen geändert"))}</h1>'
        if current.status not in OPEN:
            body += notice(de("Dieser Vorschlag ist inzwischen entschieden ({status}). Deine Änderung wurde nicht "
                              "gespeichert.", status=str.__str__(STATUS_LABELS[current.status])), "warn")
            return Response.html(409, layout(tr("Vorschlag inzwischen geändert"), body + back))
        body += notice(de("Dieser Vorschlag wurde geändert, während du ihn bearbeitet hast – etwa über Telegram "
                          "oder in einem anderen Fenster. Jetzt gilt Version {version}. Deine Eingaben sind nicht "
                          "gespeichert.", version=current.version), "warn")
        rows = [(msg("Titel"), now.title, values.title), (msg("Datum"), now.day, values.day)]
        if has_clock(current):
            rows.append((msg("Uhrzeit"), now.clock, values.clock))
        body += (f'<table class="conflict-table"><thead><tr><th>{e(tr("Feld"))}</th><th>{e(tr("Jetzt"))}</th>'
                 f'<th>{e(tr("Deine Eingabe"))}</th></tr></thead><tbody>'
                 + "".join(f'<tr><th scope="row">{e(tr(label))}</th><td>{e(old)}</td><td>{e(new)}</td></tr>'
                           for label, old, new in rows) + "</tbody></table>")
        body += f'<p>{e(tr("Prüfe die neue Version. Mit „Änderung speichern“ gelten deine Eingaben für sie."))}</p>'
        editor = self.editor(current)
        body += editor.render(self.site.auth.csrf_token(session.id), zone,
                              Values(values.title, values.day, values.clock, reminder=values.reminder), opened=True)
        return Response.html(409, layout(tr("Vorschlag inzwischen geändert"), body + back))


__all__ = ["InlineEditing", "Editor", "Values", "read", "shown"]
