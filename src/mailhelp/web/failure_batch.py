"""7.3.3: retry or ignore every failed mail at once, after a confirmation that names the count.

The confirmation page binds the batch to exactly the mails and analysis rounds the user saw. Each
mail then gets its own version-bound command through the normal queue: a mail changed or processed
meanwhile is skipped as stale, a repeated submission is recognised by its key, and nothing new is
needed at the execution boundary.

9.9.3: above the failure list, the failures appear grouped by service, mailbox, stage and cause
(``review.failure_groups``). A group link filters the single list, and the batch actions then apply
to that group only.

9.10.7: besides all (or a group), the batch takes the mails chosen by checkbox or the whole visible page
(``failure_selection``). The confirmation names count and scope and lists every chosen mail that cannot
run, with its reason; after the run the list names each mail that was skipped or not queued.
"""

from __future__ import annotations

import re
from datetime import datetime
from typing import TYPE_CHECKING, Any
from urllib.parse import parse_qs, urlencode

from ..formatting import format_datetime_local
from ..i18n import msg, stored, tr
from ..review.commands import CommandKind, CommandSource, ReviewCommand
from ..review.failure_groups import CAUSE_LABELS
from ..review.inbox import CommandConflict, CommandInboxFull
from ..review.queries import ArchiveQuery
from ..review.views import ERROR_LABELS, STAGE_LABELS
from .auth import WebSession
from .failure_selection import MAX_SELECTION, parse
from .forms import post_form
from .http import Request, Response
from .labels import count_text
from .pages import e, layout, notice
from .rows import row

if TYPE_CHECKING:
    from .archive_site import ArchiveSite

PATH = "/mails/fehler/alle"
MAX_BATCH = 200
ACTIONS = {
    "retry": (
        CommandKind.RETRY_MAIL,
        msg("Alle erneut versuchen"),
        msg("Möchtest du alle {n} fehlgeschlagenen Mails erneut zur Verarbeitung einreihen?"),
    ),
    "ignore": (
        CommandKind.FILE_MAIL,
        msg("Alle ignorieren"),
        msg("Möchtest du alle {n} fehlgeschlagenen Mails als nicht verarbeitet ablegen?"),
    ),
}
_ENTRY = re.compile(r"^([a-f0-9]{24}):(\d{1,9})$")
_GROUP = re.compile(r"[a-f0-9]{12}")
LIST = "/mails?state=failed"
# 9.10.7: title and question for the marked mails (``umfang=auswahl``).
MARKED = {
    "retry": (msg("Markierte erneut versuchen"),
              msg("Möchtest du die {n} markierten Mails erneut zur Verarbeitung einreihen?")),
    "ignore": (msg("Markierte ignorieren"), msg("Möchtest du die {n} markierten Mails als nicht verarbeitet ablegen?")),
}


def blocked_reason(action: str, item: dict[str, Any] | None, analysis_round: int) -> str:
    """Why a chosen mail cannot run now; empty if it can."""
    if item is None or not item["failed"]:
        return tr("nicht mehr fehlgeschlagen")
    if item["analysis_round"] != analysis_round:
        return tr("inzwischen geändert")
    if action == "retry" and item["retry_pending"]:
        return tr("erneuter Versuch bereits angefordert")
    if action == "retry" and not item["retryable"]:
        return tr("nur Ignorieren möglich")
    return ""


def _back(values: dict[str, list[str]], chosen: list[tuple[str, int]]) -> str:
    """Back to the list the marks were made on, with the marks kept."""
    filters = [(key, value[0]) for key, value in values.items()
               if key in ArchiveQuery.model_fields and key != "page" and len(value) == 1]
    return "/mails?" + urlencode(filters + [("mail", f"{mail_id}:{number}") for mail_id, number in chosen])


def _group_link(group: str) -> str:
    return f"{LIST}&{urlencode({'gruppe': group})}" if group else LIST


def batch_links(items: list[dict[str, Any]], group: str = "") -> str:
    """The two batch actions above a non-empty failure list; with a group, for that group only."""
    if not any(item["failed"] for item in items):
        return ""
    scope = f"&gruppe={group}" if group else ""
    return ('<p class="actions">' + "".join(
        f'<a class="button small" href="{PATH}?aktion={action}{scope}">{label}</a>'
        for action, (_kind, label, _question) in ACTIONS.items()) + "</p>")


def cause_label(cause: str) -> str:
    """The cause in words; a code without a label is named as not assigned, never as another cause."""
    if cause in CAUSE_LABELS:
        return tr(CAUSE_LABELS[cause])
    return stored(ERROR_LABELS[cause]) if cause in ERROR_LABELS else tr("Ursache nicht zugeordnet")


def group_panel(groups: list[dict[str, Any]], mailboxes: dict[str, tuple[int, str]], zone: str,
                selected: str = "") -> str:
    """9.9.3: one line per group – cause, stage, service, mailbox, count and last time – with its list link."""
    if not groups and not selected:
        return ""
    rows = []
    for group in groups:
        parts = [tr("Stufe: {p0}", p0=stored(STAGE_LABELS.get(group["stage"], group["stage"]))),
                 tr("Dienst: {p0}", p0=tr(group["service"]))]
        if mailboxes:
            parts.append(tr("Postfach: {p0}", p0=mailboxes.get(group["account"], (0, tr("Entferntes Postfach")))[1]))
        parts.append(tr("zuletzt {p0}", p0=format_datetime_local(datetime.fromisoformat(group["last"]), zone)))
        badges = f'<span class="badge danger">{e(count_text(group["count"], msg("Mail"), msg("Mails")))}</span>'
        if group["id"] == selected:
            badges += tr('<span class="badge">angezeigt</span>')
        rows.append(row(_group_link(group["id"]), cause_label(group["cause"]), " · ".join(parts), badges))
    back = tr('<p><a href="{p0}">Alle Fehler anzeigen</a></p>', p0=LIST) if selected else ""
    return (tr('<section class="failure-groups" aria-labelledby="fehlergruppen">'
               '<h2 id="fehlergruppen">Fehler nach Ursache</h2>')
            + f'<ul class="row-list">{"".join(rows)}</ul>{back}</section>')


class FailureBatchSite:
    def __init__(self, archive: ArchiveSite) -> None:
        self.archive, self.site = archive, archive.site
        self.site.app.route("GET", PATH, self.site.signed_in(self.confirm))
        self.site.app.route("POST", PATH, self.site.signed_in(self.run))

    def _targets(self, action: str, group: str) -> list[dict[str, Any]]:
        """Every failed mail the action applies to: a retry skips requested and non-retryable ones."""
        return [item for item in self.archive.queries.items() if item["failed"] and (
            not group or item["group"] == group) and (
            action == "ignore" or item["retryable"] and not item["retry_pending"])][:MAX_BATCH]

    def _chosen(self, action: str, chosen: list[tuple[str, int]]) -> tuple[list[dict[str, Any]], list[str]]:
        """The chosen mails that can run, and a line with the reason for each that cannot."""
        items = {item["id"]: item for item in self.archive.queries.items()}
        targets, blocked = [], []
        for mail_id, number in chosen:
            item = items.get(mail_id)
            reason = blocked_reason(action, item, number)
            if reason:
                blocked.append(f"„{item['subject'] if item else mail_id}“ – {reason}")
            else:
                targets.append(items[mail_id])
        return targets, blocked

    def confirm(self, request: Request, session: WebSession) -> Response:
        try:
            values = parse_qs(request.query, max_num_fields=MAX_SELECTION + 40)
        except ValueError:
            values = {}
        action, group = values.get("aktion", [""])[0], values.get("gruppe", [""])[0]
        marked = values.get("umfang") == ["auswahl"]
        chosen = parse(values.get("mail", []))
        if action not in ACTIONS or group and not _GROUP.fullmatch(group) or chosen is None:
            return self.site._reply(request, 422, "Unbekannte Sammelaktion.")
        _kind, label, question = ACTIONS[action]
        targets = self._targets(action, group)
        blocked: list[str] = []
        if marked:
            label, question = MARKED[action]
            targets, blocked = self._chosen(action, chosen)
        body = self._question(action, label, question, targets, session) if targets else notice(
            tr("Keine Mail markiert.") if marked and not chosen
            else tr("Keine fehlgeschlagene Mail ist für diese Aktion offen."), "info")
        if blocked:
            body += (f'<h2>{e(tr("Nicht ausführbar"))}</h2><ul class="blocked">'
                     + "".join(f"<li>{e(line)}</li>" for line in blocked) + "</ul>")
        back = _back(values, chosen) if marked else _group_link(group)
        body += tr('<p><a href="{p0}">Zurück zur Fehlerliste</a></p>', p0=e(back))
        return Response.html(200, layout(tr(label), f"<h1>{e(tr(label))}</h1>{body}", active="/mails"))

    def _question(self, action: str, label: str, question: str, targets: list[dict[str, Any]],
                  session: WebSession) -> str:
        """Count, scope and the mails themselves, then the confirming form bound to their analysis rounds."""
        listed = "".join(f"<li>{e(item['subject'])}</li>" for item in targets[:20])
        more = tr('<p class="meta">… und {p0} weitere.</p>', p0=len(targets) - 20) if len(targets) > 20 else ""
        hint = tr("<p>Wenn Analysedaten fehlen, ruft Mailhelp die Originalmail erneut ab. "
                  "Die neue Analyse kann KI-Punkte verbrauchen.</p>") if action == "retry" else ""
        return (f"<p>{e(tr(question, n=len(targets)))}</p>{hint}<ul>{listed}</ul>{more}"
                + post_form(PATH, self.site.auth.csrf_token(session.id), "", tr(label), primary=True,
                            aktion=action,
                            mails=",".join(f"{item['id']}:{item['analysis_round']}" for item in targets)))

    def run(self, request: Request, session: WebSession, form: dict[str, str]) -> Response:
        action, key = form.get("aktion", ""), form.get("key", "")
        entries = [_ENTRY.match(value) for value in form.get("mails", "").split(",") if value]
        if (
            action not in ACTIONS
            or not re.fullmatch(r"[A-Za-z0-9_-]{8,64}", key)
            or not entries
            or len(entries) > MAX_BATCH
            or not all(entries)
        ):
            return self.site._reply(request, 422, msg("Die Sammelaktion ist unvollständig oder ungültig."))
        kind, queued = ACTIONS[action][0], 0
        changed: list[str] = []
        full: list[str] = []
        matches = [entry for entry in entries if entry is not None]
        for index, match in enumerate(matches):
            mail_id, version = match.group(1), int(match.group(2))
            command = ReviewCommand(kind=kind, source=CommandSource.WEB, actor=f"web:{session.id}",
                                    mail_id=mail_id, version=version, idempotency_key=f"{key}-{index}")
            if self.site.command_site.stale(command) is not None:
                changed.append(mail_id)  # changed or already handled since the confirmation
                continue
            try:
                _entry, new = self.site.commands.submit(command)
            except CommandConflict:
                changed.append(mail_id)
                continue
            except CommandInboxFull:
                full = [item.group(1) for item in matches[index:]]  # named on the list, never lost unseen
                break
            queued += new  # a repeated batch finds its commands and queues nothing twice
        named = "".join(f"&{name}={','.join(ids)}" for name, ids in (("geaendert", changed), ("voll", full)) if ids)
        return Response.redirect(f"/mails?state=failed&eingereiht={queued}&von={len(entries)}{named}")
