"""Authenticated command submission and progress endpoints."""
from __future__ import annotations

import time
from typing import TYPE_CHECKING

from pydantic import ValidationError

from ..config.configuration import AdminCommand, AdminKind
from ..domain.mail import MailState
from ..domain.proposal import ProposalStatus
from ..i18n import msg, tr
from ..review.commands import CommandKind, CommandSource, ReviewCommand
from ..review.inbox import CommandConflict, CommandEntry, CommandInboxFull
from .actions import command_page, needs_choice, result_kind, stale_page
from .auth import WebSession
from .command_cards import anchor, visible
from .http import Request, Response
from .pages import layout, notice
from .sender_site import LIST_PATH as SENDERS_PATH

if TYPE_CHECKING:
    from .site import MailhelpSite

SETTLE_SECONDS = 1.5


class CommandSite:
    def __init__(self, site: MailhelpSite) -> None:
        self.site = site

    def act(self, request: Request, session: WebSession, form: dict[str, str]) -> Response:
        """Queue a version-bound command for the main thread; answer at once."""
        started = time.perf_counter()
        try:
            command = ReviewCommand(
                kind=CommandKind(form.get("kind", "")), source=CommandSource.WEB,
                actor=f"web:{session.id}", mail_id=form.get("mail_id", ""),
                proposal_id=form.get("proposal_id") or None,
                version=int(form.get("version", "")), idempotency_key=form.get("key", ""),
                text=form.get("text") or None, decision=form.get("decision") or None,
                candidate=int(form["candidate"]) if form.get("candidate") else None,
                conflict_id=form.get("conflict_id") or None, variant=form.get("variant") or None,
                proposal_hash=form.get("correction") or None, reason=form.get("reason") or None)
        except (ValueError, ValidationError):
            return self.site._reply(request, 422, msg("Die Aktion ist unvollständig oder ungültig."))
        stale = self.stale(command)
        try:
            existing = self.site.commands.existing(command)
        except CommandConflict:
            return self.site._reply(request, 422, tr("Diese Aktion wurde bereits mit anderen Angaben gesendet."))
        if stale is not None and existing is None:
            current = next((view for view in self.site.overview().open + self.site.overview().recent
                            if (view.mail_id, view.proposal_id) == (command.mail_id, command.proposal_id)), None)
            if request.wants_json():
                return Response.json(409, {"error": stale,
                                           "current_version": current.version if current else None})
            return Response.html(409, stale_page(stale, current))
        try:
            entry, new = self.site.commands.submit(command)
        except CommandConflict:
            return self.site._reply(request, 422, tr("Diese Aktion wurde bereits mit anderen Angaben gesendet."))
        except CommandInboxFull:
            return self.site._reply(request, 503, tr("Mailhelp ist gerade ausgelastet. Bitte gleich erneut versuchen."))
        except OSError:
            return self.site._reply(request, 503, tr("Die Aktion konnte nicht sicher gespeichert werden. "
                               "Bitte denselben Versuch erneut senden."))
        self.site.commands.note_acceptance(entry, (time.perf_counter() - started) * 1000, new)
        location = '/aktion/{p0}'.format(p0=f'{entry.id}')
        if request.wants_json():
            response = Response.json(202, {"id": entry.id, "status": entry.status.value,
                                           "status_url": location})
            response.headers["Location"] = location
            return response
        anchor = f"v-{command.mail_id}-{command.proposal_id}" if command.proposal_id else f"r-{command.mail_id}"
        if command.kind in {CommandKind.RETRY_MAIL, CommandKind.FILE_MAIL}:
            # 7.3: from the failure list, the result leads back to it (a fixed value, never a path).
            back = msg("?zurueck=fehlerliste") if form.get("zurueck") == "fehlerliste" else ""
            return Response.redirect(location + back)
        return Response.redirect('/?aktion={p0}#{p1}'.format(p0=f'{entry.id}', p1=f'{anchor}'))

    def stale(self, command: ReviewCommand) -> str | None:
        """Refuse an outdated version before it is queued (checked again when it runs)."""
        if command.kind in {CommandKind.RETRY_MAIL, CommandKind.FILE_MAIL}:
            state = self.site.views.store.peek_model("mail-" + command.mail_id, MailState)
            if state is None or state.analysis_round != command.version or state.processing_filed:
                return tr("Die Mail wurde inzwischen geändert oder verarbeitet.")
            return None
        if command.kind == CommandKind.RECHECK_MAIL:
            return None
        if command.kind == CommandKind.RELEVANCE:
            current_relevance = next((view for view in self.site.overview().relevance
                                      if view.mail_id == command.mail_id), None)
            if current_relevance is not None and command.version < current_relevance.version:
                return tr("Diese Relevanzfrage ist bereits beantwortet oder veraltet.")
            return None
        assert command.proposal_id is not None
        current = next((view for view in self.site.overview().open + self.site.overview().recent
                        if (view.mail_id, view.proposal_id) == (command.mail_id, command.proposal_id)), None)
        if command.kind == CommandKind.VERIFY_ENTRY:
            # 5.2: a recheck belongs to exactly the written, not yet verified version.
            if current is not None and (command.version != current.version
                                        or CommandKind.VERIFY_ENTRY not in current.actions):
                return tr("Dieser Eintrag wird bereits geprüft oder wurde inzwischen geändert.")
            return None
        if command.kind == CommandKind.REJECT_REASON:
            if current is not None and (command.version != current.version
                                        or current.status != ProposalStatus.REJECTED):
                return tr("Dieser Vorschlag wurde inzwischen geändert oder ist nicht verworfen.")
            return None
        if (command.kind == CommandKind.RECHECK and current is not None
                and current.status == ProposalStatus.ALREADY_EXISTS):
            # 7.9: the explicit re-evaluation of exactly the offered closed version.
            if command.version != current.version or CommandKind.RECHECK not in current.actions:
                return tr("Dieser Vorschlag wurde inzwischen geändert oder entschieden.")
            return None
        if command.kind in {CommandKind.REMOVE_CREATED, CommandKind.UNDO_CHANGE}:
            if current is not None and (
                command.version != current.version
                or current.status not in {ProposalStatus.CREATED, ProposalStatus.REMOVED}
            ):
                return tr("Dieser Vorschlag wurde inzwischen geändert oder ist nicht angelegt.")
            return None
        if (current is not None and (command.version < current.version
                or (command.version == current.version and current.status not in {ProposalStatus.PENDING_CONFIRMATION,
                                          ProposalStatus.NEEDS_CLARIFICATION}))):
            return tr("Dieser Vorschlag wurde inzwischen geändert oder entschieden.")
        return None

    def progress(self, request: Request, session: WebSession, entry_id: str) -> Response:
        entry = self.site.commands.get(entry_id)
        if entry is None or entry.command.actor != f"web:{session.id}":
            return self.site._reply(request, 404, tr("Diese Aktion ist nicht (mehr) bekannt."))
        if request.wants_json():
            return Response.json(200, {
                "id": entry.id, "status": entry.status.value,
                "result": entry.result.model_dump(mode="json") if entry.result else None})
        entry = self._settled(entry)
        command = entry.command
        if isinstance(command, AdminCommand):
            if entry.result is None:
                return Response.html(
                    200, layout(tr("Einstellungen werden gespeichert"), f"<h1>{tr('Wird verarbeitet')}</h1>", refresh=1)
                )
            if command.kind == AdminKind.SENDERS:
                # Back to where the change was made; that page shows the result.
                mail_id = command.patch.get("mail_id")
                target = f"/mail/{mail_id}" if mail_id else SENDERS_PATH
                return Response.redirect('{p0}?ergebnis={p1}'.format(p0=f'{target}', p1=f'{entry.id}'))
            return Response.html(
                200,
                layout(
                    msg("Ergebnis"),
                    notice(entry.result.message, result_kind(entry.result.status))
                    + f'<a href="/einstellungen">{tr("Zurück")}</a>',
                ),
            )
        if entry.result is not None and command.kind in {
            CommandKind.RECHECK_MAIL,
            CommandKind.RETRY_MAIL,
            CommandKind.FILE_MAIL,
        }:
            if "zurueck=fehlerliste" in request.query.split("&"):
                return Response.redirect('/mails?state=failed&ergebnis={p0}'.format(p0=f'{entry.id}'))
            return Response.redirect('/mail/{p0}?ergebnis={p1}'.format(p0=f'{command.mail_id}', p1=f'{entry.id}'))
        current = (self.site.views.proposal(command.mail_id, command.proposal_id)
                   if command.proposal_id else None)
        if entry.result is not None and not needs_choice(entry, current):
            # Done: back to the overview; the anchor selects the card that shows the result.
            return Response.redirect('/?ergebnis={p0}#{p1}'.format(p0=f'{entry.id}', p1=f'{anchor(entry)}'))
        return Response.html(200, command_page(entry, self.site.auth.csrf_token(session.id), current))

    def command_status(self, request: Request, session: WebSession, entry_id: str) -> Response:
        """Only the authenticated browser's durable command, without rebuilding views."""
        entry = self.site.commands.get(entry_id)
        if entry is None or not visible(entry, f"web:{session.id}"):
            return Response.json(404, {"error": tr("Diese Aktion ist nicht (mehr) bekannt.")})
        return Response.json(
            200,
            {
                "status": entry.status.value,
                "target": '/aktion/{p0}'.format(p0=f'{entry.id}') if entry.result is not None else None,
            },
        )

    def acknowledge(self, request: Request, session: WebSession, form: dict[str, str], entry_id: str) -> Response:
        entry = self.site.commands.get(entry_id)
        if entry is None or entry.result is None or not visible(entry, f"web:{session.id}"):
            return self.site._reply(request, 404, tr("Diese abgeschlossene Aktion ist nicht bekannt."))
        self.site.commands.incoming.acknowledge(entry, f"web:{session.id}")
        return Response.redirect("/")

    def _settled(self, entry: CommandEntry) -> CommandEntry:
        """Wait briefly for a quick result so the page usually needs no reload."""
        deadline = time.monotonic() + (SETTLE_SECONDS if self.site.settle_seconds is None else self.site.settle_seconds)
        while entry.result is None and time.monotonic() < deadline:
            time.sleep(0.05)
            entry = self.site.commands.get(entry.id) or entry
        return entry
