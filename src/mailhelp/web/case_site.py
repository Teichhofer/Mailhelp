"""10.4.0 (Planung 10.4, AP 19): cases – the mails, tasks, events and proposals of one occasion on one page.

``/vorgaenge`` lists the cases with their next deadline and open points, and offers conversations of several
mails as suggestions. ``/vorgaenge/<id>`` shows one case: open points, next deadline, next event, who is
responsible and every member with its own state and link. The mail page names the case of a mail or offers to
start one or to add the mail to one.

Every change is a POST with session and CSRF token, the revision of the case state the form was shown with (a
change from another device is reported, not overwritten) and an idempotency key (a repeated submission changes
nothing). A case only bundles: confirming, changing and finishing happen at the member itself. Removing a
member, splitting, merging or dissolving a case deletes no entry, changes no proposal and sends no reminder.
"""
from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING
from zoneinfo import ZoneInfo

from ..domain.cases import MAX_CASES, MAX_DISMISSED, Case, CaseMember, CaseState
from ..domain.mail import MailState
from ..domain.proposal import ProposalStatus
from ..i18n import msg, tr
from ..i18n.formatting import day, day_time
from ..notifications import follow_ups
from ..persistence.storage import JsonStore
from ..review import cases
from ..review.cards import RESPONSIBILITY
from ..review.cases import CaseView, MemberView, Suggestion
from ..review.view_models import STATUS_LABELS
from .auth import WebSession
from .forms import field, post_form
from .http import Request, Response
from .pages import e, layout, notice, page_head

if TYPE_CHECKING:
    from .site import MailhelpSite

PATH = "/vorgaenge"
ACTION = PATH + "/aktion"
CASE = PATH + r"/(?P<case_id>[a-f0-9]{32})"
HANDLED = 50
TITLE = msg("Vorgänge und Fristen")
KINDS = {"mail": msg("Mail"), "task": msg("Aufgabe"), "event": msg("Termin")}
LEAD = msg("Mails, Aufgaben, Termine und Vorschläge eines Anlasses mit offenen Punkten und Fristen.")
EMPTY = msg("Noch keine Vorgänge. Auf der Seite einer Mail lässt sich einer anlegen.")
OFFERED = msg("Mails desselben Gesprächs, die noch zu keinem Vorgang gehören.")
UNASSIGNED = msg("Diese Mail gehört noch zu keinem Vorgang. Ein Vorgang bündelt sie mit ihren Aufgaben und Terminen.")
BOUNDS = msg("Ein Vorgang bündelt nur. Bestätigen, Ändern und Erledigen geschieht beim jeweiligen Vorschlag, "
             "Termin oder unter Wiedervorlage. Zuordnung lösen, Trennen und Auflösen löschen keinen Termin, ändern "
             "keinen Vorschlag und verschicken keine Erinnerung.")


def when_text(value: date | datetime, zone: ZoneInfo) -> str:
    return day_time(value.astimezone(zone)) if isinstance(value, datetime) else day(value)


def status_text(item: MemberView) -> str:
    if item.status == "missing":
        return tr("nicht mehr vorhanden")
    if item.status == "mail":
        if item.due is None:
            return ""
        return tr("Rückmeldung erledigt") if item.done else tr("Rückmeldung offen")
    label = tr(STATUS_LABELS[ProposalStatus(item.status)])
    return tr("{status} · erledigt", status=label) if item.done else label


def member_line(item: MemberView, zone: ZoneInfo) -> str:
    """Kind, title, own state and date of one member."""
    title = item.title or tr("nicht mehr vorhanden")
    status = status_text(item)
    parts = [f'<a href="{e(item.href)}">{e(title)}</a>' if item.status != "missing" else e(title),
             f' <span class="badge">{e(tr(KINDS[item.kind]))}</span>',
             f' <span class="badge{" info" if item.open else ""}">{e(status)}</span>' if status else ""]
    meta = []
    if item.kind == "event" and item.start is not None:
        meta.append(tr("Termin: {when}", when=when_text(item.start, zone)))
    if item.due is not None:
        meta.append(tr("Frist: {when}", when=when_text(item.due, zone)))
    if item.responsibility:
        meta.append(tr("Zuständig: {who}", who=tr(RESPONSIBILITY[item.responsibility])))
    if item.questions:
        meta.append(tr("{count} offene Rückfrage", count=item.questions) if item.questions == 1
                    else tr("{count} offene Rückfragen", count=item.questions))
    return "".join(parts) + (f'<p class="meta">{e(" · ".join(meta))}</p>' if meta else "")


def facts(view: CaseView, zone: ZoneInfo) -> str:
    deadline = (tr("{title} – {when}", title=view.deadline.title, when=when_text(view.deadline.due, zone))
                if view.deadline is not None and view.deadline.due is not None else tr("keine offene Frist"))
    event = (tr("{title} – {when}", title=view.next_event.title, when=when_text(view.next_event.start, zone))
             if view.next_event is not None and view.next_event.start is not None else tr("kein anstehender Termin"))
    who = ", ".join(tr(RESPONSIBILITY[name]) for name in view.responsibility) or tr("nicht angegeben")
    rows = ((msg("Nächste Frist"), deadline), (msg("Nächster Termin"), event), (msg("Zuständigkeit"), who),
            (msg("Offene Punkte"), str(len(view.open_points))))
    cells = "".join(f"<dt>{e(tr(name))}</dt><dd>{e(value)}</dd>" for name, value in rows)
    return f'<dl class="facts">{cells}</dl>'


class CaseSite:
    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        site.app.route("GET", PATH, site.signed_in(self.page))
        site.app.route("POST", ACTION, site.signed_in(self.action))
        site.app.route("GET", CASE, site.signed_in(self.case_page))

    # --- reading ----------------------------------------------------------------------------------

    @property
    def store(self) -> JsonStore:
        return self.site.views.store

    def zone(self) -> ZoneInfo:
        return ZoneInfo(self.site.configured_timezone)

    def state(self) -> CaseState:
        return cases.load(self.store)

    def view(self, case: Case) -> CaseView:
        return cases.view(self.store, case, follow_ups.load(self.store), self.zone(), self.site.clock())

    def suggestions(self, state: CaseState) -> list[Suggestion]:
        return cases.suggestions(self.store, state, self.site.mail_threads.threads(), self.site.clock())

    def _mail(self, mail_id: str) -> MailState | None:
        return cases._mail(self.store, mail_id)

    # --- pages ------------------------------------------------------------------------------------

    def page(self, request: Request, session: WebSession, problem: str = "", status: int = 200) -> Response:
        state = self.state()
        csrf = self.site.auth.csrf_token(session.id)
        parts = [page_head(tr(TITLE), tr("Übersicht"),
                           tr(LEAD),
                           back=("/", tr("Zur Übersicht")))]
        if problem:
            parts.append(notice(problem, "warn"))
        parts.append(f'<p class="meta">{e(tr(BOUNDS))} <a href="/projekte">{e(tr("Projekte"))}</a></p>')
        rows = "".join(self.rows(state))
        parts.append(f'<section class="card"><h2>{e(tr("Laufende Vorgänge"))}</h2>'
                     + (f'<ul class="case-list">{rows}</ul>' if rows else
                        f'<p class="meta">{e(tr(EMPTY))}'
                        "</p>") + "</section>")
        offered = self.suggestions(state)
        if offered:
            items = "".join(self._suggestion(item, csrf, state.revision) for item in offered)
            parts.append(f'<section class="card" id="vorschlaege"><h2>{e(tr("Vorschläge zum Zusammenführen"))}</h2>'
                         f'<p class="meta">{e(tr(OFFERED))}</p>'
                         f'<ul class="case-list">{items}</ul></section>')
        return Response.html(status, layout(tr(TITLE), "".join(parts), active="/"))

    def rows(self, state: CaseState | None = None) -> list[str]:
        """Every case as one list item, the most urgent first; also for the start page (10.7.2)."""
        zone = self.zone()
        views = sorted((self.view(case) for case in (state or self.state()).cases.values()), key=_order)
        return [self._summary(item, zone) for item in views]

    def _summary(self, view: CaseView, zone: ZoneInfo) -> str:
        deadline = view.deadline
        due = (tr("nächste Frist: {when}", when=when_text(deadline.due, zone))
               if deadline is not None and deadline.due is not None else tr("keine offene Frist"))
        count = (tr("1 offener Punkt") if len(view.open_points) == 1
                 else tr("{count} offene Punkte", count=len(view.open_points)))
        return (f'<li class="case" id="vorgang-{view.case.id}"><a href="{PATH}/{view.case.id}">{e(view.case.title)}</a>'
                f'<p class="meta">{e(due)} · {e(count)} · '
                f'{e(tr("{count} Elemente", count=len(view.members)))}</p></li>')

    def _suggestion(self, item: Suggestion, csrf: str, revision: int) -> str:
        kinds = [member.kind for member in item.members]
        found = tr("{mails} Mails, {tasks} Aufgaben, {events} Termine", mails=kinds.count("mail"),
                   tasks=kinds.count("task"), events=kinds.count("event"))
        return (f'<li class="case-suggestion"><strong>{e(item.title)}</strong><p class="meta">{e(found)}</p>'
                + post_form(ACTION, csrf, "", tr("Als Vorgang übernehmen"), primary=True, action="accept",
                            suggestion=item.key, revision=revision)
                + post_form(ACTION, csrf, "", tr("Nicht vorschlagen"), action="dismiss", suggestion=item.key,
                            revision=revision) + "</li>")

    def case_page(self, request: Request, session: WebSession, case_id: str, problem: str = "",
                  status: int = 200) -> Response:
        state = self.state()
        case = state.cases.get(case_id)
        if case is None:
            return self.site._reply(request, 404, msg("Diesen Vorgang gibt es nicht (mehr)."))
        view, zone = self.view(case), self.zone()
        csrf = self.site.auth.csrf_token(session.id)
        parts = [page_head(case.title, tr(TITLE), tr("{count} Elemente", count=len(view.members)),
                           back=(PATH, tr(TITLE)))]
        if problem:
            parts.append(notice(problem, "warn"))
        parts.append(f'<section class="card">{facts(view, zone)}{self.site.projects.line(case)}'
                     f'<p class="meta">{e(tr(BOUNDS))}</p></section>')
        open_rows = "".join(f"<li>{member_line(item, zone)}</li>" for item in view.open_points)
        parts.append(f'<section class="card"><h2>{e(tr("Offene Punkte"))}</h2>'
                     + (f'<ul class="case-members">{open_rows}</ul>' if open_rows
                        else f'<p class="meta">{e(tr("Nichts mehr offen."))}</p>') + "</section>")
        rows = "".join(
            f'<li id="element-{index}">{member_line(item, zone)}'
            + post_form(ACTION, csrf, "", tr("Zuordnung lösen"), action="remove", case=case.id, member=item.key,
                        revision=state.revision) + "</li>" for index, item in enumerate(view.members))
        parts.append(f'<section class="card"><h2>{e(tr("Zugehörig"))}</h2>'
                     f'<ul class="case-members">{rows}</ul></section>')
        parts.append(self._changes(case, view, state, csrf))
        return Response.html(status, layout(case.title, "".join(parts), active="/"))

    def _changes(self, case: Case, view: CaseView, state: CaseState, csrf: str) -> str:
        rename = post_form(ACTION, csrf, field("title", tr("Titel"), case.title), tr("Titel speichern"),
                           action="rename", case=case.id, revision=state.revision)
        boxes = "".join(f'<label class="check"><input type="checkbox" name="m{index}" value="{e(item.key)}"> '
                        f'{e(item.title or tr("nicht mehr vorhanden"))}</label>'
                        for index, item in enumerate(view.members))
        split = post_form(ACTION, csrf, f'<fieldset><legend>{e(tr("In einen neuen Vorgang verschieben"))}</legend>'
                          f"{boxes}</fieldset>" + field("title", tr("Titel des neuen Vorgangs"), ""),
                          tr("Trennen"), action="split", case=case.id, revision=state.revision)
        others = [other for other in state.cases.values() if other.id != case.id and other.account == case.account]
        merge = ""
        if others:
            options = "".join(f'<option value="{other.id}">{e(other.title)}</option>'
                              for other in sorted(others, key=lambda other: other.title.casefold()))
            merge = post_form(ACTION, csrf, f'<label>{e(tr("Mit Vorgang zusammenführen"))}'
                              f'<select name="target">{options}</select></label>', tr("Zusammenführen"),
                              action="merge", case=case.id, revision=state.revision)
        dissolve = post_form(ACTION, csrf, "", tr("Vorgang auflösen"), action="dissolve", case=case.id,
                             revision=state.revision)
        return (f'<section class="card"><details><summary>{e(tr("Vorgang ändern"))}</summary>'
                f"{rename}{split}{merge}{dissolve}</details></section>")

    def section(self, mail_id: str, csrf: str) -> str:
        """The card on the mail page: the case of the mail, or a way to start or extend one."""
        mail = self._mail(mail_id)
        if mail is None:
            return ""
        state = self.state()
        case = cases.case_of(state, follow_ups.item_key("mail", mail_id))
        head = '<section class="card" id="vorgang" aria-labelledby="vorgang-titel"><h2 id="vorgang-titel">'
        if case is not None:
            return (head + f'{e(tr("Vorgang dieser Mail"))}</h2><p>{e(tr("Gehört zum Vorgang"))} '
                    f'<a href="{PATH}/{case.id}">{e(case.title)}</a>.</p></section>')
        create = post_form(ACTION, csrf, "", tr("Neuen Vorgang anlegen"), action="create", mail=mail_id,
                           revision=state.revision)
        others = sorted((item for item in state.cases.values() if item.account == cases.account_of(mail)),
                        key=lambda item: item.title.casefold())
        extend = ""
        if others:
            options = "".join(f'<option value="{item.id}">{e(item.title)}</option>' for item in others)
            choice = f'<label>{e(tr("Vorgang wählen"))}<select name="case">{options}</select></label>'
            extend = post_form(ACTION, csrf, choice, tr("Zu Vorgang hinzufügen"), action="add", mail=mail_id,
                               revision=state.revision)
        return (head + f'{e(tr("Vorgang dieser Mail"))}</h2><p class="meta">'
                f'{e(tr(UNASSIGNED))}'
                f"</p>{create}{extend}</section>")

    # --- changes ----------------------------------------------------------------------------------

    def action(self, request: Request, session: WebSession, form: dict[str, str]) -> Response:
        store = self.store
        with store.locked():
            state = self.state()
            if form.get("key", "") in state.handled:
                return Response.redirect(PATH)
            raw = form.get("revision", "")
            if not raw.isdigit() or int(raw) != state.revision:
                problem: str | None = tr("Die Vorgänge wurden inzwischen geändert, etwa auf einem anderen Gerät. "
                                         "Bitte die Angaben prüfen und erneut wählen.")
                target = PATH
            else:
                problem, target = self._apply(state, form)
            if problem is None:
                if form.get("key"):
                    state.handled = [*state.handled, form["key"]][-HANDLED:]
                cases.save(store, state)
        if problem is not None:
            case_id = form.get("case", "")
            if case_id in state.cases:
                return self.case_page(request, session, case_id, problem, 409)
            return self.page(request, session, problem, 409)
        return Response.redirect(target)

    def _apply(self, state: CaseState, form: dict[str, str]) -> tuple[str | None, str]:
        action, now = form.get("action", ""), self.site.clock()
        if action in {"accept", "dismiss"}:
            return self._suggested(state, form, action, now)
        if action in {"create", "add"}:
            return self._from_mail(state, form, action, now)
        case = state.cases.get(form.get("case", ""))
        if case is None:
            return tr("Diesen Vorgang gibt es nicht (mehr)."), PATH
        here = f"{PATH}/{case.id}"
        if action == "rename":
            title = " ".join(form.get("title", "").split())[:200]
            if not title:
                return tr("Bitte einen Titel angeben."), here
            case.title, case.updated_at = title, now
        elif action == "remove":
            kept = [member for member in case.members if member.key != form.get("member", "")]
            if len(kept) == len(case.members):
                return tr("Dieses Element gehört nicht (mehr) zum Vorgang."), here
            case.members, case.updated_at = kept, now
            if not kept:
                del state.cases[case.id]
                return None, PATH
        elif action == "split":
            return self._split(state, case, form, now)
        elif action == "merge":
            target = state.cases.get(form.get("target", ""))
            if target is None or target.id == case.id or target.account != case.account:
                return tr("Diese Vorgänge lassen sich nicht zusammenführen."), here
            cases.add(target, case.members, now)
            del state.cases[case.id]
            return None, f"{PATH}/{target.id}"
        elif action == "dissolve":
            del state.cases[case.id]
            return None, PATH
        else:
            return tr("Unbekannte Aktion."), here
        return None, here

    def _suggested(self, state: CaseState, form: dict[str, str], action: str, now: datetime) -> tuple[str | None, str]:
        key = form.get("suggestion", "")
        offered = next((item for item in self.suggestions(state) if item.key == key), None)
        if offered is None:
            return tr("Dieser Vorschlag gilt nicht mehr."), PATH
        if action == "dismiss":
            state.dismissed[key] = now
            state.dismissed = dict(sorted(state.dismissed.items(), key=lambda pair: pair[1])[-MAX_DISMISSED:])
            return None, PATH + "#vorschlaege"
        if len(state.cases) >= MAX_CASES:
            return tr("Zu viele Vorgänge; bitte erledigte auflösen."), PATH
        case = Case(id=cases.new_id(), title=offered.title, account=offered.account, members=list(offered.members),
                    created_at=now, updated_at=now)
        state.cases[case.id] = case
        return None, f"{PATH}/{case.id}"

    def _from_mail(self, state: CaseState, form: dict[str, str], action: str, now: datetime) -> tuple[str | None, str]:
        mail = self._mail(form.get("mail", ""))
        if mail is None:
            return tr("Diese Mail ist nicht (mehr) vorhanden."), PATH
        here = f"/mail/{mail.id}"
        if cases.case_of(state, follow_ups.item_key("mail", mail.id)) is not None:
            return tr("Diese Mail gehört schon zu einem Vorgang."), here
        members = cases.members_of_mail(self.store, mail, now)
        if action == "create":
            if len(state.cases) >= MAX_CASES:
                return tr("Zu viele Vorgänge; bitte erledigte auflösen."), here
            title = cases.subject_of(mail) or tr("Neuer Vorgang")
            case = Case(id=cases.new_id(), title=title[:200], account=cases.account_of(mail), members=members,
                        created_at=now, updated_at=now)
            state.cases[case.id] = case
            return None, f"{PATH}/{case.id}"
        target = state.cases.get(form.get("case", ""))
        if target is None or target.account != cases.account_of(mail):
            # A case never joins mails of another mailbox: that would show them where they do not belong.
            return tr("Diese Mail lässt sich diesem Vorgang nicht zuordnen."), here
        cases.add(target, members, now)
        return None, f"{PATH}/{target.id}"

    def _split(self, state: CaseState, case: Case, form: dict[str, str], now: datetime) -> tuple[str | None, str]:
        here = f"{PATH}/{case.id}"
        chosen = {value for name, value in form.items() if name[:1] == "m" and name[1:].isdigit()}
        moved: list[CaseMember] = [member for member in case.members if member.key in chosen]
        if not moved or len(moved) == len(case.members):
            return tr("Bitte einige, aber nicht alle Elemente für den neuen Vorgang wählen."), here
        if len(state.cases) >= MAX_CASES:
            return tr("Zu viele Vorgänge; bitte erledigte auflösen."), here
        title = " ".join(form.get("title", "").split())[:200] or tr("{title} (getrennt)", title=case.title)[:200]
        new = Case(id=cases.new_id(), title=title, account=case.account, members=moved, created_at=now, updated_at=now)
        case.members, case.updated_at = [member for member in case.members if member.key not in chosen], now
        state.cases[new.id] = new
        return None, f"{PATH}/{new.id}"


def _order(view: CaseView) -> tuple[int, str, str]:
    deadline = view.deadline
    due = deadline.due if deadline is not None else None
    moment = (due.isoformat() if isinstance(due, datetime) else f"{due.isoformat()}T23:59") if due else "9999"
    return (0 if view.open_points else 1, moment, view.case.title.casefold())


__all__ = ["ACTION", "PATH", "CaseSite", "facts", "member_line", "status_text", "when_text"]
