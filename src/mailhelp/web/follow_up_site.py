"""10.2.0 (Planung 10.2, AP 22): the follow-up page – rules, own stages, done markers and mail follow-ups.

``/wiedervorlage`` lists every item that is not done with its rule, its stages and the next trigger
(preview), the done items and the rules by kind and importance. ``/wiedervorlage/mail/<id>`` puts a mail
on follow-up. Every change is a POST with session and CSRF token; the form carries the revision of the
follow-up state it was shown with, so a change made meanwhile on another device is reported instead of
overwritten, and its idempotency key, so a repeated submission changes nothing. All of it is local: no
form here creates, changes or removes an entry at a calendar or task service.
"""
from __future__ import annotations

from datetime import UTC, date, datetime, time
from typing import TYPE_CHECKING
from zoneinfo import ZoneInfo

from ..config.follow_ups import IMPORTANCES, KINDS, FollowUpSettings, Importance
from ..domain.mail import MailState
from ..i18n import msg, tr
from ..i18n.formatting import clock_suffix, day, day_time
from ..notifications import follow_ups
from ..notifications.follow_ups import FollowUpState, MailFollowUp, Planned
from .auth import WebSession
from .forms import field, post_form, select
from .http import Request, Response
from .pages import e, layout, notice, page_head

if TYPE_CHECKING:
    from .site import MailhelpSite

PATH = "/wiedervorlage"
ACTION = PATH + "/aktion"
MAIL = PATH + r"/mail/(?P<mail_id>[a-f0-9]{24})"
HANDLED = 50
KIND_LABELS = {"mail": msg("Mail"), "task": msg("Aufgabe"), "event": msg("Termin")}
IMPORTANCE_LABELS = {"normal": msg("normal"), "high": msg("wichtig")}


def stage_text(stage: str) -> str:
    """``2d@09:00`` → „2 Tage vorher, 09:00 Uhr“; negative days remind afterwards."""
    days, clock = follow_ups.parse_stage(stage)
    if days == 0:
        when = tr("am Fälligkeitstag")
    elif days > 0:
        when = tr("1 Tag vorher") if days == 1 else tr("{count} Tage vorher", count=days)
    else:
        when = tr("1 Tag danach") if days == -1 else tr("{count} Tage danach", count=-days)
    return tr("{when}, {clock}", when=when, clock=clock + clock_suffix())


def stages_text(stages: list[str]) -> str:
    return " · ".join(stage_text(stage) for stage in stages) or tr("keine Erinnerung")


def subject(mail: MailState) -> str:
    headers = mail.display_headers
    return headers.subject if headers and headers.subject else tr("Mail ohne Betreff")


def due_text(value: date | datetime, zone: ZoneInfo) -> str:
    return day_time(value.astimezone(zone)) if isinstance(value, datetime) else day(value)


class FollowUpSite:
    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        site.app.route("GET", PATH, site.signed_in(self.page))
        site.app.route("POST", ACTION, site.signed_in(self.action))
        site.app.route("GET", MAIL, site.signed_in(self.mail_page))
        site.app.route("POST", MAIL, site.signed_in(self.mail_save))

    # --- reading ----------------------------------------------------------------------------------

    def settings(self) -> FollowUpSettings:
        configuration = self.site.archive.configuration
        return configuration.active.follow_ups if configuration is not None else FollowUpSettings()

    def zone(self) -> ZoneInfo:
        return ZoneInfo(self.site.configured_timezone)

    def state(self) -> FollowUpState:
        return follow_ups.load(self.site.views.store)

    def planned(self, state: FollowUpState) -> tuple[Planned, ...]:
        return follow_ups.plan(self.site.views.overview(), state, self.settings(), self.zone())

    # --- page -------------------------------------------------------------------------------------

    def page(self, request: Request, session: WebSession, problem: str = "", status: int = 200) -> Response:
        state, settings, now = self.state(), self.settings(), self.site.clock()
        latest = datetime.max.replace(tzinfo=UTC)
        planned = sorted(self.planned(state), key=lambda entry: (
            getattr(entry.next(now), "at", latest), entry.item.title))
        head = page_head(tr("Wiedervorlage"), tr("Übersicht"),
                         tr("Erinnerungen an offene Mails, Aufgaben und Termine nach deinen Regeln."))
        parts = [head]
        if problem:
            parts.append(notice(problem, "warn"))
        if not settings.enabled:
            parts.append(notice(tr("Wiedervorlagen sind ausgeschaltet. Die Vorschau zeigt, was die Regeln planen "
                                   "würden; einschalten unter Einstellungen → Benachrichtigungen."), "warn"))
        parts.append(f'<p class="meta">{e(tr("Wiedervorlagen sind lokale Erinnerungen über die Kanäle und Ruhezeiten "
                                             "unter Benachrichtigungen. Nichts hier legt einen Eintrag beim Kalender- "
                                             "oder Aufgabendienst an."))}</p>')
        csrf = self.site.auth.csrf_token(session.id)
        rows = "".join(self._row(entry, state, csrf, now) for entry in planned)
        parts.append(f'<section class="card"><h2>{e(tr("Offen"))}</h2>'
                     + (f'<ul class="follow-up-list">{rows}</ul>' if rows else
                        f'<p class="meta">{e(tr("Keine offenen Wiedervorlagen."))}</p>') + "</section>")
        parts.append(self._done(state, csrf, follow_ups.titles(self.site.views.overview(), state)))
        parts.append(self._rules(settings, self.site.auth.is_operator(session)))
        return Response.html(status, layout(tr("Wiedervorlage"), "".join(parts), active="/"))

    def _row(self, entry: Planned, state: FollowUpState, csrf: str, now: datetime) -> str:
        item, zone = entry.item, self.zone()
        upcoming = entry.next(now)
        if upcoming is None:
            next_text = tr("keine weitere Erinnerung geplant")
        else:
            next_text = tr("nächste Erinnerung: {when} (Stufe {number} von {total})",
                           when=day_time(upcoming.at.astimezone(zone)), number=upcoming.number, total=upcoming.total)
        stages, own = follow_ups.stages_of(item, self.settings(), state)
        rule = tr("eigene Stufen") if own else tr("Regel {kind}, {importance}", kind=tr(KIND_LABELS[item.kind]),
                                                 importance=tr(IMPORTANCE_LABELS[item.importance]))
        # A mail follow-up is the user's own: no proposal and no adopted entry, so its kind is its only badge.
        origin = "" if item.kind == "mail" else (
            f' <span class="badge">{e(tr("Vorschlag") if item.proposed else tr("übernommen"))}</span>')
        def form(action: str, label: str, body: str = "") -> str:
            return post_form(ACTION, csrf, body, label, action=action, item=item.key, revision=state.revision)

        forms = (form("done", tr("Erledigt"))
                 + form("stages", tr("Stufen speichern"),
                        field("stages", tr("Eigene Stufen, z. B. 2d@09:00, 0d@09:00"), ", ".join(stages)))
                 + (form("standard", tr("Regel verwenden")) if own else "")
                 + form("off", tr("Keine Erinnerung"))
                 + (form("remove", tr("Wiedervorlage entfernen")) if item.kind == "mail" else ""))
        anchor = item.key.replace(":", "-")
        return (f'<li class="follow-up" id="{e(anchor)}"><a href="{e(item.href)}">{e(item.title)}</a>'
                f' <span class="badge">{e(tr(KIND_LABELS[item.kind]))}</span>'
                + origin
                + (f' <span class="badge warn">{e(tr("wichtig"))}</span>' if item.importance == "high" else "")
                + f'<p class="meta">{e(tr("fällig: {when}", when=due_text(item.due, zone)))} · {e(rule)}: '
                f'{e(stages_text(stages))}</p><p>{e(next_text)}</p>'
                f'<details><summary>{e(tr("Ändern"))}</summary>{forms}</details></li>')

    def _done(self, state: FollowUpState, csrf: str, titles: dict[str, str]) -> str:
        if not state.done:
            return ""
        zone = self.zone()
        rows = "".join(
            f'<li>{e(titles.get(key, tr("nicht mehr vorhanden")))} <span class="meta">'
            f'{e(tr("erledigt am {when}", when=day_time(at.astimezone(zone))))}</span>'
            + post_form(ACTION, csrf, "", tr("Wieder öffnen"), action="reopen", item=key, revision=state.revision)
            + "</li>" for key, at in sorted(state.done.items(), key=lambda pair: pair[1], reverse=True))
        return f'<section class="card"><h2>{e(tr("Erledigt"))}</h2><ul class="follow-up-list">{rows}</ul></section>'

    @staticmethod
    def _rules(settings: FollowUpSettings, operator: bool) -> str:
        rows = "".join(f'<tr><td>{e(tr(KIND_LABELS[kind]))}</td>'
                       + "".join(f"<td>{e(stages_text(settings.rule(kind, importance)))}</td>"
                                 for importance in IMPORTANCES) + "</tr>" for kind in KINDS)
        return (f'<section class="card"><h2>{e(tr("Regeln"))}</h2><div class="table-scroll" tabindex="0" role="region" '
                f'aria-label="{e(tr("Regeln"))}"><table><thead><tr>'
                f'<th>{e(tr("Art"))}</th><th>{e(tr("normal"))}</th><th>{e(tr("wichtig"))}</th></tr></thead>'
                f'<tbody>{rows}</tbody></table></div><p class="meta">'
                # Channels and quiet hours belong to the operator in a customer instance (deny by default).
                + (tr('Regeln und Einschalten unter <a href="/einstellungen?bereich=benachrichtigungen">'
                      'Einstellungen</a>; '
                      'Kanäle und Ruhezeiten unter <a href="/einrichtung/benachrichtigungen">Benachrichtigungen</a>.')
                   if operator else
                   tr('Regeln und Einschalten unter <a href="/einstellungen?bereich=benachrichtigungen">'
                      'Einstellungen</a>.'))
                + "</p></section>")

    # --- changes ----------------------------------------------------------------------------------

    def _check(self, state: FollowUpState, form: dict[str, str]) -> str | None:
        """``None`` when the change may run; otherwise the reason it may not."""
        raw = form.get("revision", "")
        if not raw.isdigit() or int(raw) != state.revision:
            return tr("Die Wiedervorlage wurde inzwischen geändert, etwa auf einem anderen Gerät. "
                      "Bitte die Angaben prüfen und erneut wählen.")
        return None

    @staticmethod
    def _handled(state: FollowUpState, form: dict[str, str]) -> bool:
        return form.get("key", "") in state.handled

    @staticmethod
    def _remember(state: FollowUpState, form: dict[str, str]) -> None:
        key = form.get("key", "")
        if key:
            state.handled = [*state.handled, key][-HANDLED:]

    def action(self, request: Request, session: WebSession, form: dict[str, str]) -> Response:
        store = self.site.views.store
        with store.locked():
            state = self.state()
            if self._handled(state, form):
                return Response.redirect(PATH)
            problem = self._check(state, form)
            if problem is None:
                problem = self._apply(state, form)
            if problem is None:
                self._remember(state, form)
                follow_ups.save(store, state)
        if problem is not None:
            return self.page(request, session, problem, 409)
        return Response.redirect(PATH)

    def _apply(self, state: FollowUpState, form: dict[str, str]) -> str | None:
        key, action = form.get("item", ""), form.get("action", "")
        if action == "reopen":
            if state.done.pop(key, None) is None:
                return tr("Diese Wiedervorlage ist nicht erledigt.")
            return None
        known = {entry.item.key: entry.item for entry in self.planned(state)}
        if key not in known:
            return tr("Diese Wiedervorlage gibt es nicht mehr.")
        if action == "done":
            state.done[key] = self.site.clock()
        elif action == "stages":
            try:
                state.stages[key] = follow_ups.parse_stages(form.get("stages", ""))
            except ValueError:
                return tr("Stufen bitte als Tage und Uhrzeit angeben, z. B. 2d@09:00, 0d@09:00 oder -1d@09:00 "
                          "(höchstens vier, -7 bis 30 Tage).")
        elif action == "standard":
            state.stages.pop(key, None)
        elif action == "off":
            state.stages[key] = []
        elif action == "remove" and known[key].kind == "mail":
            state.mails.pop(known[key].mail_id, None)
            state.stages.pop(key, None)
        else:
            return tr("Unbekannte Aktion.")
        return None

    # --- mail follow-ups --------------------------------------------------------------------------

    def _mail(self, mail_id: str) -> MailState | None:
        return self.site.views.store.peek_model("mail-" + mail_id, MailState)

    def mail_page(self, request: Request, session: WebSession, mail_id: str, problem: str = "",
                  form: dict[str, str] | None = None, status: int = 200) -> Response:
        mail = self._mail(mail_id)
        if mail is None:
            return self.site._reply(request, 404, msg("Mail nicht gefunden."))
        state = self.state()
        saved = state.mails.get(mail_id)
        values = form or {}
        if saved is not None and form is None:
            local = (saved.due.astimezone(self.zone()) if isinstance(saved.due, datetime) else None)
            values = {"datum": (local.date() if local else saved.due).isoformat(),
                      "uhrzeit": local.strftime("%H:%M") if local else "", "wichtigkeit": saved.importance}
        inputs = (f'<label>{e(tr("Fällig am"))}<input type="date" name="datum" value="{e(values.get("datum", ""))}" '
                  'required></label>'
                  f'<label>{e(tr("Uhrzeit (optional)"))}<input type="time" name="uhrzeit" '
                  f'value="{e(values.get("uhrzeit", ""))}"></label>'
                  + select("wichtigkeit", tr("Wichtigkeit"), values.get("wichtigkeit", "normal"),
                           [(name, tr(IMPORTANCE_LABELS[name])) for name in IMPORTANCES]))
        title = subject(mail)
        body = [page_head(tr("Wiedervorlage für eine Mail"), tr("Wiedervorlage"), title,
                          back=(PATH, tr("Wiedervorlage")))]
        if problem:
            body.append(notice(problem, "warn"))
        body.append(f'<p class="meta">{e(tr("Die Erinnerung folgt der Regel für Mails; eigene Stufen lassen sich "
                                            "danach in der Übersicht festlegen."))}</p>')
        body.append(post_form(f"{PATH}/mail/{mail_id}", self.site.auth.csrf_token(session.id), inputs,
                              tr("Wiedervorlage speichern"), primary=True, revision=state.revision))
        return Response.html(status, layout(tr("Wiedervorlage"), "".join(body), active="/"))

    def _due(self, form: dict[str, str]) -> date | datetime:
        on = date.fromisoformat(form.get("datum", ""))
        raw = form.get("uhrzeit", "").strip()
        if not raw:
            return on
        return datetime.combine(on, time.fromisoformat(raw), self.zone())

    def mail_save(self, request: Request, session: WebSession, form: dict[str, str], mail_id: str) -> Response:
        mail = self._mail(mail_id)
        if mail is None:
            return self.site._reply(request, 404, msg("Mail nicht gefunden."))
        try:
            due = self._due(form)
        except ValueError:
            return self.mail_page(request, session, mail_id, tr("Bitte ein gültiges Datum angeben."), form, 422)
        importance: Importance = "high" if form.get("wichtigkeit") == "high" else "normal"
        store = self.site.views.store
        with store.locked():
            state = self.state()
            if self._handled(state, form):
                return Response.redirect(PATH)
            problem = self._check(state, form)
            if problem is None and mail_id not in state.mails and len(state.mails) >= follow_ups.MAX_MAIL_FOLLOW_UPS:
                problem = tr("Zu viele Mail-Wiedervorlagen; bitte erledigte entfernen.")
            if problem is None:
                state.mails[mail_id] = MailFollowUp(mail_id=mail_id, title=subject(mail)[:300],
                                                    due=due, importance=importance, created_at=self.site.clock())
                key = follow_ups.item_key("mail", mail_id)
                state.done.pop(key, None)
                self._remember(state, form)
                follow_ups.save(store, state)
        if problem is not None:
            return self.mail_page(request, session, mail_id, problem, form, 409)
        return Response.redirect(PATH + "#" + follow_ups.item_key("mail", mail_id).replace(":", "-"))


__all__ = ["FollowUpSite", "stage_text", "stages_text"]
