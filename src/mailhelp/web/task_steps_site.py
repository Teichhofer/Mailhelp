"""9.12.3 (Planung 9.12, AP 42): the main task, its steps and their sources, each edited on its own.

``/vorschlag/<mail>/<proposal>/teilschritte`` shows an open task with one row per step: its text and the passage
of the mail it comes from. A row left empty removes its step; one new row adds a step. Without steps, Mailhelp
offers the list items of the description as steps; only saving takes them over. A target without steps below a
task gets a preview of the single task it will receive. Saving queues the version-bound EDIT command like every
other edit: it makes a new version that needs its own confirmation and never writes to a task service.
"""
from __future__ import annotations

from typing import TYPE_CHECKING
from urllib.parse import parse_qs

from .. import state_names
from ..domain.proposal import MAX_SUBTASKS, Proposal, ProposalKind, Subtask
from ..external.subtasks import HIERARCHICAL, flat_text
from ..i18n import msg, tr
from ..proposals import task_steps
from ..review.commands import CommandKind, CommandSource, ReviewCommand
from ..review.editing import ProposalEditPatch
from .auth import WebSession
from .forms import field, post_form
from .history_site import PROPOSAL_PATH
from .http import Request, Response
from .inline_edit import OPEN
from .pages import e, layout, notice

if TYPE_CHECKING:
    from .site import MailhelpSite

SUFFIX = "/teilschritte"


def suggested(proposal: Proposal) -> list[Subtask]:
    """The steps of the description and the evidence (10.5.1: lists and strung-together actions), from two on."""
    return task_steps.subtasks(proposal.description, proposal.evidence, proposal.title)


def next_key(steps: list[Subtask]) -> str:
    used = {int(item.key[1:]) for item in steps}
    return f"s{max(used, default=0) + 1}"


def read_steps(form: dict[str, str], shown_steps: list[Subtask]) -> tuple[list[Subtask], list[str]]:
    """The steps as sent: every shown row by its key, then the new row; an empty text removes a row."""
    steps: list[Subtask] = []
    problems: list[str] = []
    for item in shown_steps:
        title = form.get(f"schritt-{item.key}", "").strip()
        if title:
            steps.append(Subtask(key=item.key, title=title[:500],
                                 source=form.get(f"quelle-{item.key}", "").strip()[:500]))
    title = form.get("schritt-neu", "").strip()
    if title:
        steps.append(Subtask(key=next_key([*shown_steps, *steps]), title=title[:500],
                             source=form.get("quelle-neu", "").strip()[:500]))
    if len(steps) > MAX_SUBTASKS:
        problems.append(tr("Höchstens {count} Teilschritte.", count=MAX_SUBTASKS))
    return steps, problems


class TaskStepsSite:
    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        for method, handler in (("GET", self.page), ("POST", self.save)):
            site.app.route(method, PROPOSAL_PATH + SUFFIX, site.signed_in(handler))

    @staticmethod
    def link(proposal: Proposal) -> str:
        return f"/vorschlag/{proposal.source_mail_id}/{proposal.id}{SUFFIX}"

    def _load(self, request: Request, mail_id: str, proposal_id: str) -> Proposal | Response:
        proposal = self.site.views.store.peek_model(state_names.proposal(mail_id, proposal_id), Proposal)
        if proposal is None:
            return self.site._reply(request, 404, msg("Vorschlag nicht gefunden."))
        if proposal.kind != ProposalKind.TASK:
            return self.site._reply(request, 404, msg("Nur Aufgaben haben Teilschritte."))
        if proposal.status not in OPEN:
            return self.site._reply(request, 409, msg("Nur offene Vorschläge sind bearbeitbar."))
        return proposal

    def page(self, request: Request, session: WebSession, mail_id: str, proposal_id: str) -> Response:
        proposal = self._load(request, mail_id, proposal_id)
        if isinstance(proposal, Response):
            return proposal
        return Response.html(200, layout(tr("Teilschritte"), self._body(session, proposal)))

    def _rows(self, steps: list[Subtask], form: dict[str, str] | None) -> str:
        rows = []
        for number, item in enumerate(steps, start=1):
            title = item.title if form is None else form.get(f"schritt-{item.key}", "")
            source = item.source if form is None else form.get(f"quelle-{item.key}", "")
            rows.append(f'<fieldset class="task-step"><legend>{e(tr("Teilschritt {number}", number=number))}'
                        '</legend>' + field(f"schritt-{item.key}", tr("Text"), title)
                        + field(f"quelle-{item.key}", tr("Quelle in der Mail"), source) + "</fieldset>")
        new_title = "" if form is None else form.get("schritt-neu", "")
        new_source = "" if form is None else form.get("quelle-neu", "")
        rows.append(f'<fieldset class="task-step"><legend>{e(tr("Neuer Teilschritt"))}</legend>'
                    + field("schritt-neu", tr("Text"), new_title)
                    + field("quelle-neu", tr("Quelle in der Mail"), new_source) + "</fieldset>")
        return "".join(rows)

    def _body(self, session: WebSession, proposal: Proposal, form: dict[str, str] | None = None,
              problems: list[str] | None = None, preview: Proposal | None = None) -> str:
        steps = proposal.subtasks or suggested(proposal)
        parts = [f'<h1>{e(tr("Teilschritte"))}</h1><p class="lead">{e(proposal.title)}</p>',
                 f'<p class="meta">{e(tr("Speichern legt nichts an: Es entsteht eine neue Fassung, die du "
                                         "erneut freigibst. Ein leerer Text entfernt den Teilschritt."))}</p>']
        parts += [notice(problem, "warn") for problem in problems or []]
        if not proposal.subtasks and steps:
            parts.append(notice(tr("Vorschlag aus der Beschreibung – erst Speichern übernimmt ihn.")))
        title = proposal.title if form is None else form.get("titel", proposal.title)
        inputs = field("titel", tr("Hauptaufgabe"), title) + self._rows(steps, form)
        route = self.link(proposal) + f"?version={proposal.version}"
        csrf = self.site.auth.csrf_token(session.id)
        parts.append(post_form(route, csrf, inputs))
        if proposal.subtasks:
            # 10.5.1: the steps as a whole can be dropped; the task itself stays as it is.
            parts.append(post_form(route, csrf, "", tr("Alle Teilschritte verwerfen"), verwerfen="1",
                                   titel=proposal.title))
        parts.append(self._preview(preview or proposal))
        return "".join(parts)

    @staticmethod
    def _preview(proposal: Proposal) -> str:
        """For a service without steps below a task: the single task it receives."""
        if proposal.target_provider in HIERARCHICAL or not proposal.subtasks:
            return ""
        return (f'<h2>{e(tr("Vorschau beim Anbieter"))}</h2>'
                f'<p class="meta">{e(tr("Dieser Dienst kennt keine Unteraufgaben. Die Teilschritte stehen als "
                                        "Liste im Text der Aufgabe:"))}</p>'
                f'<pre class="task-flat-preview"><strong>{e(proposal.title)}</strong>\n{e(flat_text(proposal))}'
                '</pre>')

    def save(self, request: Request, session: WebSession, form: dict[str, str], mail_id: str,
             proposal_id: str) -> Response:
        proposal = self._load(request, mail_id, proposal_id)
        if isinstance(proposal, Response):
            return proposal
        raw = parse_qs(request.query, max_num_fields=3).get("version", [""])[0]
        if not raw.isdigit() or int(raw) != proposal.version:
            return self.site._reply(request, 409, msg("Der Vorschlag wurde inzwischen geändert. Bitte neu laden."))
        steps, problems = ([], []) if form.get("verwerfen") == "1" else read_steps(
            form, proposal.subtasks or suggested(proposal))
        title = form.get("titel", "").strip()
        if not title:
            problems.append(tr("Die Hauptaufgabe braucht einen Text."))
        if problems:
            return Response.html(422, layout(tr("Teilschritte"), self._body(session, proposal, form, problems)))
        changes: dict[str, object] = {"subtasks": [item.model_dump() for item in steps]}
        if title != proposal.title:
            changes["title"] = title[:500]
        try:
            command = ReviewCommand(kind=CommandKind.EDIT, source=CommandSource.WEB, actor=f"web:{session.id}",
                                    idempotency_key=form.get("key", ""), mail_id=mail_id, proposal_id=proposal_id,
                                    version=proposal.version, patch=ProposalEditPatch.model_validate(changes))
        except ValueError:
            return self.site._reply(request, 422, msg("Die Aktion ist unvollständig oder ungültig."))
        return self.site.archive.queue(request, command)
