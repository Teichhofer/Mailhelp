"""9.11.4 (Planung 9.11, AP 32): sender rules learned from repeated decisions, offered for review.

``/lernen/absenderregeln`` lists each candidate with its sample size, counterexamples and the effect it
would have had in the separate test period. **Regel aktivieren** submits the same idempotent sender-rule
change as the rules page (``origin="learned"``); the configuration records the activation once the rule
file is saved. **Ablehnen** only remembers the candidate – the rules stay untouched. Learned rules can be
withdrawn here; the journal lists activations, withdrawals and rejections.
"""
from __future__ import annotations

from datetime import UTC, datetime
from typing import TYPE_CHECKING

from ..config.configuration import AdminCommand, AdminKind, ConfigurationService, RuleChange
from ..domain.learned_rules import LearnedRuleEvent, LearnedRuleState
from ..domain.relevance import SenderRule
from ..i18n import msg, tr
from ..persistence import learned_rules
from ..review.learning_log import records
from ..rule_learning.sender_patterns import Candidate, candidates
from .actions import new_key
from .auth import WebSession
from .http import Request, Response
from .pages import e, layout, notice, page_head

if TYPE_CHECKING:
    from .site import MailhelpSite

PATH = "/lernen/absenderregeln"
JOURNAL_ROWS = 20
EVENTS = {"activated": msg("aktiviert"), "withdrawn": msg("zurückgenommen"), "dismissed": msg("abgelehnt")}
ACTIONS = {"ignore": msg("künftig ohne KI-Aufruf aussortieren"), "vip": msg("künftig immer als relevant behandeln")}


def note(candidate: Candidate) -> str:
    return f"Gelernt aus {candidate.support} Entscheidungen, {candidate.counter} Gegenbeispiele"


class LearnedRulesSite:
    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        site.app.route("GET", PATH, site.signed_in(self.page))
        site.app.route("POST", PATH + "/(?P<step>aktivieren|ablehnen|zuruecknehmen)", site.signed_in(self.change))

    @property
    def configuration(self) -> ConfigurationService | None:
        return self.site.archive.configuration

    def state(self) -> tuple[list[Candidate], list[SenderRule], LearnedRuleState]:
        store = self.site.views.store
        current = learned_rules.load(store)
        if self.configuration is None:
            # Without sender management nothing could be activated, so nothing is proposed.
            return [], [], current
        rules = self.configuration.blocked_senders().rules
        found = candidates(records(store), existing={rule.id for rule in rules}, dismissed=set(current.dismissed))
        return found, [rule for rule in rules if rule.origin == "learned"], current

    def page(self, request: Request, session: WebSession, message: str = "", status: int = 200) -> Response:
        head = page_head(tr("Absender-Regeln aus Entscheidungen"), tr("Lernen"),
                         tr("Wiederkehrende Entscheidungen als Regelvorschlag – mit Stichprobe, Gegenbeispielen "
                            "und der Wirkung in einem getrennten Prüfzeitraum. Aktiv wird nur, was du bestätigst."),
                         back=("/lernen", tr("Zur Lernübersicht")))
        if self.configuration is None:
            # Nothing can be activated here then; the page still answers, like the other learning pages.
            return Response.html(200, layout(tr("Absender-Regeln aus Entscheidungen"), head + notice(
                tr("Absenderverwaltung nicht verfügbar."), "warn"), active="/lernen"))
        found, active, current = self.state()
        csrf = self.site.auth.csrf_token(session.id)
        body = head + (notice(message) if message else "")
        body += f'<section class="card"><h2>{e(tr("Vorschläge"))}</h2>'
        body += "".join(self._candidate(item, csrf) for item in found) if found else (
            f'<p class="meta">{e(tr("Keine Vorschläge: Eine Regel braucht mindestens fünf gleichartige "
                                     "Entscheidungen und muss sich im Prüfzeitraum bewähren."))}</p>')
        body += "</section>" + self._active(active, csrf) + self._journal(current)
        return Response.html(status, layout(tr("Absender-Regeln aus Entscheidungen"), body, active="/lernen"))

    @staticmethod
    def _form(step: str, csrf: str, label: str, style: str, **fields: str) -> str:
        hidden = "".join(f'<input type="hidden" name="{name}" value="{e(value)}">' for name, value in fields.items())
        return (f'<form method="post" action="{PATH}/{step}"><input type="hidden" name="csrf" value="{e(csrf)}">'
                f'<input type="hidden" name="key" value="{new_key()}">{hidden}'
                f'<button type="submit" class="{style}">{e(tr(label))}</button></form>')

    def _candidate(self, item: Candidate, csrf: str) -> str:
        what = tr("„{p0}“ {p1}", p0=item.value, p1=tr(ACTIONS[item.action]))
        examples = "".join(f"<li>{e(subject or tr('ohne Betreff'))}</li>" for subject in item.examples)
        counter = ("".join(f"<li>{e(subject or tr('ohne Betreff'))}</li>" for subject in item.counterexamples)
                   or f"<li>{e(tr('keine'))}</li>")
        effect = tr("Im Prüfzeitraum hätte die Regel {p0} von {p1} Mails dieses Absenders richtig eingeordnet und "
                    "keine wichtige Mail falsch behandelt.", p0=item.fixed, p1=item.tested)
        return (f'<article class="learned-rule" id="vorschlag-{e(item.id)}"><h3>{e(what)}</h3><dl>'
                f'<dt>{e(tr("Stichprobe"))}</dt><dd>{e(tr("{p0} gleichartige Entscheidungen", p0=item.support))}</dd>'
                f'<dt>{e(tr("Gegenbeispiele"))}</dt><dd>{item.counter}</dd>'
                f'<dt>{e(tr("Erwartete Wirkung"))}</dt><dd>{e(effect)}</dd></dl>'
                f'<p>{e(tr("Beispiele"))}</p><ul>{examples}</ul><p>{e(tr("Gegenbeispiele"))}</p><ul>{counter}</ul>'
                '<div class="actions">'
                + self._form("aktivieren", csrf, msg("Regel aktivieren"), "button primary", vorschlag=item.id)
                + self._form("ablehnen", csrf, msg("Ablehnen"), "button", vorschlag=item.id)
                + "</div></article>")

    def _active(self, rules: list[SenderRule], csrf: str) -> str:
        if not rules:
            return ""
        rows = "".join(
            f"<li>{e(rule.value)} – {e(tr(ACTIONS.get(rule.action, rule.action)))} · {e(rule.note)}"
            + self._form("zuruecknehmen", csrf, msg("Zurücknehmen"), "button", regel=rule.id) + "</li>"
            for rule in rules)
        return (f'<section class="card"><h2>{e(tr("Aktive gelernte Regeln"))}</h2>'
                f'<ul class="learned-rules">{rows}</ul></section>')

    @staticmethod
    def _journal(current: LearnedRuleState) -> str:
        if not current.journal:
            return ""
        rows = "".join(
            f"<tr><td>{e(item.at.strftime('%d.%m.%Y %H:%M'))}</td><td>{e(tr(EVENTS[item.event]))}</td>"
            f"<td>{e(item.value)}</td><td>{e(tr(ACTIONS[item.action]))}</td></tr>"
            for item in reversed(current.journal[-JOURNAL_ROWS:]))
        return (f'<section class="card"><h2>{e(tr("Protokoll"))}</h2><table class="instructions-versions"><thead>'
                f'<tr><th>{e(tr("Zeit"))}</th><th>{e(tr("Ereignis"))}</th><th>{e(tr("Absender"))}</th>'
                f'<th>{e(tr("Regel"))}</th></tr></thead><tbody>{rows}</tbody></table></section>')

    def change(self, request: Request, session: WebSession, form: dict[str, str], step: str) -> Response:
        if self.configuration is None:
            return self.site._reply(request, 503, msg("Absenderverwaltung nicht verfügbar."))
        found, active, _current = self.state()
        actor = f"web:{session.id}"
        if step == "zuruecknehmen":
            rule = next((item for item in active if item.id == form.get("regel")), None)
            if rule is None:
                return self.page(request, session, msg("Diese gelernte Regel gibt es nicht mehr."), 409)
            return self._submit(request, actor, form, RuleChange(rule_action="remove", rule_id=rule.id))
        candidate = next((item for item in found if item.id == form.get("vorschlag")), None)
        if candidate is None:
            return self.page(request, session, msg("Dieser Vorschlag ist nicht mehr aktuell."), 409)
        if step == "aktivieren":
            return self._submit(request, actor, form, RuleChange(
                rule_action="add", kind=candidate.kind, value=candidate.value, action=candidate.action,
                note=note(candidate), origin="learned"))
        if not self.site.auth.active(session.id):
            return self.site._forbidden()
        learned_rules.record(self.site.views.store, LearnedRuleEvent(
            at=datetime.now(UTC), event="dismissed", kind=candidate.kind, value=candidate.value,
            action=candidate.action, note=note(candidate), actor=actor[:40]), dismiss=candidate.id)
        return Response.redirect(PATH)

    def _submit(self, request: Request, actor: str, form: dict[str, str], change: RuleChange) -> Response:
        try:
            command = AdminCommand(kind=AdminKind.SENDERS, actor=actor, idempotency_key=form.get("key", ""),
                                   patch=change.model_dump(exclude_none=True), acknowledged=True)
        except ValueError:
            return self.site._reply(request, 422, msg("Die Aktion ist unvollständig oder ungültig."))
        return self.site.archive.queue(request, command)
