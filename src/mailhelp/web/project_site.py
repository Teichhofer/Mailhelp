"""10.4.1 (Planung 10.4, AP 31): projects – cases of one mailbox that share a reference, on one page.

``/projekte`` lists the projects and offers new ones: two or more cases with the same unique reference, with the
mails it was found in as sources and shared senders and topics as supporting evidence. ``/projekte/<id>`` shows
one project: its cases, the next deadline and event across them, its sources, and free cases with the same
reference. Users name, confirm, decline, add and take out; a declined suggestion and a case taken out stay away
while their evidence is unchanged.

Every change is a POST with session and CSRF token, the revision of the project state the form was shown with
and an idempotency key. A project only bundles cases: it changes no case, no proposal and no entry, sends no
reminder and never holds a case of another mailbox.
"""
from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from zoneinfo import ZoneInfo

from ..domain.cases import Case, CaseState
from ..domain.projects import MAX_PROJECT_CASES, MAX_PROJECT_DISMISSED, MAX_PROJECTS, Project, ProjectState
from ..i18n import msg, tr
from ..notifications import follow_ups
from ..persistence.storage import JsonStore
from ..review import cases, projects
from ..review.cases import MemberView
from ..review.projects import Addition, ProjectSuggestion, ProjectView, Source
from .auth import WebSession
from .case_site import PATH as CASES
from .case_site import when_text
from .forms import field, post_form
from .http import Request, Response
from .pages import e, layout, notice, page_head

if TYPE_CHECKING:
    from .site import MailhelpSite

PATH = "/projekte"
ACTION = PATH + "/aktion"
PROJECT = PATH + r"/(?P<project_id>[a-f0-9]{32})"
HANDLED = 50
TITLE = msg("Projekte")
LEAD = msg("Vorgänge eines Postfachs mit derselben Projektnummer oder demselben Aktenzeichen.")
EMPTY = msg("Noch keine Projekte. Vorgänge mit derselben Projektnummer werden hier vorgeschlagen.")
OFFERED = msg("Vorgänge desselben Postfachs mit derselben Referenz. Gleiche Absender und Themen allein ergeben "
              "keinen Vorschlag.")
BOUNDS = msg("Ein Projekt bündelt nur Vorgänge eines Postfachs. Es ändert keinen Vorgang, keinen Vorschlag und "
             "keinen Termin und verschickt keine Erinnerung. Abgelehnte Vorschläge und gelöste Zuordnungen "
             "erscheinen erst wieder, wenn sich ihre Belege ändern.")
MORE = msg("Vorgänge ohne Projekt mit der Referenz dieses Projekts.")
STALE = msg("Die Projekte wurden inzwischen geändert, etwa auf einem anderen Gerät. Bitte die Angaben prüfen und "
            "erneut wählen.")
TOO_MANY = msg("Zu viele Projekte; bitte nicht mehr benötigte auflösen.")


def sources_list(items: tuple[Source, ...]) -> str:
    rows = "".join(f'<li><a href="/mail/{item.mail_id}">{e(item.title)}</a></li>' for item in items)
    return f'<ul class="case-members">{rows}</ul>' if rows else f'<p class="meta">{e(tr("keine Quellen mehr"))}</p>'


def support(participants: tuple[str, ...], topics: tuple[str, ...]) -> str:
    """Shared senders and topics – shown as supporting evidence, never the reason of a suggestion."""
    parts = []
    if participants:
        parts.append(tr("Gemeinsame Absender: {names}", names=", ".join(participants)))
    if topics:
        parts.append(tr("Gemeinsame Themen: {names}", names=", ".join(topics)))
    return f'<p class="meta">{e(" · ".join(parts))}</p>' if parts else ""


class ProjectSite:
    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        site.app.route("GET", PATH, site.signed_in(self.page))
        site.app.route("POST", ACTION, site.signed_in(self.action))
        site.app.route("GET", PROJECT, site.signed_in(self.project_page))

    # --- reading ----------------------------------------------------------------------------------

    @property
    def store(self) -> JsonStore:
        return self.site.views.store

    def zone(self) -> ZoneInfo:
        return ZoneInfo(self.site.configured_timezone)

    def state(self) -> ProjectState:
        return projects.load(self.store)

    def view(self, project: Project, case_state: CaseState) -> ProjectView:
        return projects.view(self.store, project, case_state, follow_ups.load(self.store), self.zone(),
                             self.site.clock())

    def line(self, case: Case) -> str:
        """The project of *case* on its page, if any."""
        project = projects.project_of(self.state(), case.id)
        if project is None or project.account != case.account:
            return ""
        return (f'<p>{e(tr("Gehört zum Projekt"))} '
                f'<a href="{PATH}/{project.id}">{e(project.name)}</a>.</p>')

    # --- pages ------------------------------------------------------------------------------------

    def page(self, request: Request, session: WebSession, problem: str = "", status: int = 200) -> Response:
        state, case_state = self.state(), cases.load(self.store)
        csrf = self.site.auth.csrf_token(session.id)
        parts = [page_head(tr(TITLE), tr("Vorgänge und Fristen"), tr(LEAD), back=(CASES, tr("Alle Vorgänge")))]
        if problem:
            parts.append(notice(problem, "warn"))
        parts.append(f'<p class="meta">{e(tr(BOUNDS))}</p>')
        views = sorted((self.view(project, case_state) for project in state.projects.values()),
                       key=lambda item: (item.project.name.casefold(), item.project.reference, item.project.id))
        rows = "".join(self._summary(item) for item in views)
        parts.append(f'<section class="card"><h2>{e(tr("Laufende Projekte"))}</h2>'
                     + (f'<ul class="case-list">{rows}</ul>' if rows else f'<p class="meta">{e(tr(EMPTY))}</p>')
                     + "</section>")
        offered, _ = projects.suggestions(self.store, state, case_state)
        if offered:
            items = "".join(self._suggestion(item, case_state, csrf, state.revision) for item in offered)
            parts.append(f'<section class="card" id="vorschlaege"><h2>{e(tr("Projektvorschläge"))}</h2>'
                         f'<p class="meta">{e(tr(OFFERED))}</p><ul class="case-list">{items}</ul></section>')
        return Response.html(status, layout(tr(TITLE), "".join(parts), active="/"))

    def _summary(self, view: ProjectView) -> str:
        zone = self.zone()
        deadline = view.deadline
        due = (tr("nächste Frist: {when}", when=when_text(deadline[0].due, zone))
               if deadline is not None and deadline[0].due is not None else tr("keine offene Frist"))
        reference = (tr("Referenz {reference}", reference=view.project.reference) + " · "
                     if view.project.reference else "")
        return (f'<li class="case" id="projekt-{view.project.id}">'
                f'<a href="{PATH}/{view.project.id}">{e(view.project.name)}</a>'
                f'<p class="meta">{e(reference)}{e(due)} · '
                f'{e(tr("{count} Vorgänge", count=len(view.cases)))}</p></li>')

    def _suggestion(self, item: ProjectSuggestion, case_state: CaseState, csrf: str, revision: int) -> str:
        names = "".join(f'<li><a href="{CASES}/{case_id}">{e(case_state.cases[case_id].title)}</a></li>'
                        for case_id in item.case_ids)
        name = field("name", tr("Name des Projekts"), tr("Projekt {reference}", reference=item.reference))
        return (f'<li class="case-suggestion"><strong>{e(tr("Referenz {reference}", reference=item.reference))}'
                f'</strong><ul class="case-members">{names}</ul>'
                f'<p class="meta">{e(tr("Gefunden in:"))}</p>{sources_list(item.sources)}'
                + support(item.participants, item.topics)
                + post_form(ACTION, csrf, name, tr("Als Projekt bestätigen"), primary=True, action="accept",
                            suggestion=item.key, revision=revision)
                + post_form(ACTION, csrf, "", tr("Nicht vorschlagen"), action="dismiss", suggestion=item.key,
                            revision=revision) + "</li>")

    def project_page(self, request: Request, session: WebSession, project_id: str, problem: str = "",
                     status: int = 200) -> Response:
        state = self.state()
        project = state.projects.get(project_id)
        if project is None:
            return self.site._reply(request, 404, msg("Dieses Projekt gibt es nicht (mehr)."))
        case_state, zone = cases.load(self.store), self.zone()
        view = self.view(project, case_state)
        csrf = self.site.auth.csrf_token(session.id)
        parts = [page_head(project.name, tr(TITLE), tr("{count} Vorgänge", count=len(view.cases)),
                           back=(PATH, tr(TITLE)))]
        if problem:
            parts.append(notice(problem, "warn"))
        parts.append(f'<section class="card">{self._facts(view, zone)}<p class="meta">{e(tr(BOUNDS))}</p></section>')
        rows = "".join(
            f'<li id="projektvorgang-{index}"><a href="{CASES}/{item.case.id}">{e(item.case.title)}</a>'
            f'<p class="meta">{e(self._case_due(item.deadline, zone))}</p>'
            + post_form(ACTION, csrf, "", tr("Aus Projekt lösen"), action="remove", project=project.id,
                        case=item.case.id, revision=state.revision) + "</li>"
            for index, item in enumerate(view.cases))
        parts.append(f'<section class="card"><h2>{e(tr("Vorgänge des Projekts"))}</h2>'
                     + (f'<ul class="case-members">{rows}</ul>' if rows
                        else f'<p class="meta">{e(tr("Keine Vorgänge mehr."))}</p>') + "</section>")
        parts.append(f'<section class="card"><h2>{e(tr("Quellen"))}</h2>{sources_list(view.sources)}'
                     + support(view.participants, view.topics) + "</section>")
        _, additions = projects.suggestions(self.store, state, case_state)
        mine = [item for item in additions if item.project_id == project.id]
        if mine:
            items = "".join(self._addition(item, case_state, csrf, state.revision) for item in mine)
            parts.append(f'<section class="card" id="weitere"><h2>{e(tr("Weitere Vorgänge mit dieser Referenz"))}'
                         f'</h2><p class="meta">{e(tr(MORE))}</p><ul class="case-list">{items}</ul></section>')
        parts.append(self._changes(project, state, case_state, csrf))
        return Response.html(status, layout(project.name, "".join(parts), active="/"))

    def _facts(self, view: ProjectView, zone: ZoneInfo) -> str:
        deadline = (tr("{title} – {when}", title=view.deadline[0].title, when=when_text(view.deadline[0].due, zone))
                    + f" ({view.deadline[1].title})"
                    if view.deadline is not None and view.deadline[0].due is not None else tr("keine offene Frist"))
        event = (tr("{title} – {when}", title=view.next_event[0].title,
                    when=when_text(view.next_event[0].start, zone)) + f" ({view.next_event[1].title})"
                 if view.next_event is not None and view.next_event[0].start is not None
                 else tr("kein anstehender Termin"))
        rows = ((msg("Referenz"), view.project.reference or tr("keine")), (msg("Nächste Frist"), deadline),
                (msg("Nächster Termin"), event), (msg("Offene Punkte"), str(view.open_points)))
        cells = "".join(f"<dt>{e(tr(name))}</dt><dd>{e(value)}</dd>" for name, value in rows)
        return f'<dl class="facts">{cells}</dl>'

    def _case_due(self, deadline: MemberView | None, zone: ZoneInfo) -> str:
        if deadline is None or deadline.due is None:
            return tr("keine offene Frist")
        return tr("nächste Frist: {when}", when=when_text(deadline.due, zone))

    def _addition(self, item: Addition, case_state: CaseState, csrf: str, revision: int) -> str:
        case = case_state.cases[item.case_id]
        return (f'<li class="case-suggestion"><a href="{CASES}/{case.id}">{e(case.title)}</a>'
                f'<p class="meta">{e(tr("Gefunden in:"))}</p>{sources_list(item.sources)}'
                + post_form(ACTION, csrf, "", tr("Zum Projekt hinzufügen"), primary=True, action="add",
                            project=item.project_id, case=case.id, revision=revision)
                + post_form(ACTION, csrf, "", tr("Nicht zuordnen"), action="decline", project=item.project_id,
                            case=case.id, evidence=item.key, revision=revision) + "</li>")

    def _changes(self, project: Project, state: ProjectState, case_state: CaseState, csrf: str) -> str:
        rename = post_form(ACTION, csrf, field("name", tr("Name"), project.name), tr("Name speichern"),
                           action="rename", project=project.id, revision=state.revision)
        assigned = {case_id for item in state.projects.values() for case_id in item.case_ids}
        free = sorted((case for case in case_state.cases.values()
                       if case.account == project.account and case.id not in assigned),
                      key=lambda case: case.title.casefold())
        add = ""
        if free:
            options = "".join(f'<option value="{case.id}">{e(case.title)}</option>' for case in free)
            add = post_form(ACTION, csrf, f'<label>{e(tr("Vorgang wählen"))}<select name="case">{options}</select>'
                            "</label>", tr("Vorgang hinzufügen"), action="add", project=project.id,
                            revision=state.revision)
        dissolve = post_form(ACTION, csrf, "", tr("Projekt auflösen"), action="dissolve", project=project.id,
                             revision=state.revision)
        return (f'<section class="card"><details><summary>{e(tr("Projekt ändern"))}</summary>'
                f"{rename}{add}{dissolve}</details></section>")

    # --- changes ----------------------------------------------------------------------------------

    def action(self, request: Request, session: WebSession, form: dict[str, str]) -> Response:
        store = self.store
        with store.locked():
            state = self.state()
            if form.get("key", "") in state.handled:
                return Response.redirect(PATH)
            raw = form.get("revision", "")
            if not raw.isdigit() or int(raw) != state.revision:
                problem: str | None = tr(STALE)
                target = PATH
            else:
                problem, target = self._apply(state, cases.load(store), form)
            if problem is None:
                if form.get("key"):
                    state.handled = [*state.handled, form["key"]][-HANDLED:]
                projects.save(store, state)
        if problem is not None:
            project_id = form.get("project", "")
            if project_id in state.projects:
                return self.project_page(request, session, project_id, problem, 409)
            return self.page(request, session, problem, 409)
        return Response.redirect(target)

    def _apply(self, state: ProjectState, case_state: CaseState, form: dict[str, str]) -> tuple[str | None, str]:
        action, now = form.get("action", ""), self.site.clock()
        if action in {"accept", "dismiss"}:
            return self._suggested(state, case_state, form, action, now)
        project = state.projects.get(form.get("project", ""))
        if project is None:
            return tr("Dieses Projekt gibt es nicht (mehr)."), PATH
        here = f"{PATH}/{project.id}"
        if action == "rename":
            name = " ".join(form.get("name", "").split())[:200]
            if not name:
                return tr("Bitte einen Namen angeben."), here
            project.name = name
        elif action == "add":
            case = case_state.cases.get(form.get("case", ""))
            if case is None or case.account != project.account:
                # A project never holds a case of another mailbox: that would show it where it does not belong.
                return tr("Dieser Vorgang lässt sich diesem Projekt nicht zuordnen."), here
            if projects.project_of(state, case.id) is not None:
                return tr("Dieser Vorgang gehört schon zu einem Projekt."), here
            if len(project.case_ids) >= MAX_PROJECT_CASES:
                return tr("Zu viele Vorgänge in diesem Projekt."), here
            project.case_ids = [*project.case_ids, case.id]
            project.rejected.pop(case.id, None)
        elif action == "remove":
            case_id = form.get("case", "")
            if case_id not in project.case_ids:
                return tr("Dieser Vorgang gehört nicht (mehr) zum Projekt."), here
            project.case_ids = [item for item in project.case_ids if item != case_id]
            self._reject(project, case_state, case_id)
        elif action == "decline":
            case_id = form.get("case", "")
            if case_id in project.case_ids or case_id not in case_state.cases:
                return tr("Dieser Vorschlag gilt nicht mehr."), here
            self._reject(project, case_state, case_id)
        elif action == "dissolve":
            del state.projects[project.id]
            return None, PATH
        else:
            return tr("Unbekannte Aktion."), here
        project.updated_at = now
        return None, here

    def _reject(self, project: Project, case_state: CaseState, case_id: str) -> None:
        """Keep *case_id* out of *project* until the evidence for it changes."""
        case = case_state.cases.get(case_id)
        mail_ids = projects.evidence(self.store, case).get(project.reference, ()) if case is not None else ()
        key = projects.evidence_key(project.account, project.reference, ((case_id, mail) for mail in mail_ids))
        project.rejected = dict(list({**project.rejected, case_id: key}.items())[-200:])

    def _suggested(self, state: ProjectState, case_state: CaseState, form: dict[str, str], action: str,
                   now: datetime) -> tuple[str | None, str]:
        key = form.get("suggestion", "")
        offered, _ = projects.suggestions(self.store, state, case_state)
        item = next((suggestion for suggestion in offered if suggestion.key == key), None)
        if item is None:
            return tr("Dieser Vorschlag gilt nicht mehr."), PATH
        if action == "dismiss":
            state.dismissed[key] = now
            state.dismissed = dict(sorted(state.dismissed.items(), key=lambda pair: pair[1])[-MAX_PROJECT_DISMISSED:])
            return None, PATH + "#vorschlaege"
        if len(state.projects) >= MAX_PROJECTS:
            return tr(TOO_MANY), PATH
        name = (" ".join(form.get("name", "").split()) or tr("Projekt {reference}", reference=item.reference))[:200]
        project = Project(id=cases.new_id(), name=name, account=item.account, reference=item.reference,
                          case_ids=list(item.case_ids), created_at=now, updated_at=now)
        state.projects[project.id] = project
        return None, f"{PATH}/{project.id}"


__all__ = ["ACTION", "PATH", "ProjectSite", "sources_list", "support"]
