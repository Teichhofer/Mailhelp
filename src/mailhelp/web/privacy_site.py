"""9.14.0: signed-in inventory. Only counts, policy labels and timestamps cross into the page."""
from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from typing import TYPE_CHECKING
from zoneinfo import ZoneInfo

from ..config import RetentionPeriod, Settings
from ..domain.cases import MAX_DISMISSED
from ..domain.projects import MAX_PROJECT_DISMISSED
from ..domain.relevance import SenderRule
from ..formatting import format_datetime_local
from ..helpdocs.chat import KEEP, ChatState, chat_name
from ..i18n import Locale, tr
from ..logging import JsonlLogger
from ..mailbox import sent_messages
from ..notifications import follow_ups
from ..persistence.storage import CorruptState
from ..review import cases, context, projects
from ..runtime.privacy import Box, Count, inventory, log_files
from ..usage.ledger import Purpose
from . import personal_export, transfers
from .auth import WebSession
from .http import Request, Response
from .pages import e, layout, page_head

if TYPE_CHECKING:
    from .site import MailhelpSite


def period(value: RetentionPeriod) -> str:
    if value == "disabled":
        return tr("Beim nächsten Löschlauf")
    if value == "unlimited":
        return tr("Keine automatische Löschung")
    return tr("{n} Tage", n=value)


def row(name: str, purpose: str, count: Count | None, term: str) -> str:
    amount = tr("Unbekannt") if count is None else str(count.total)
    extra = ""
    if count and count.due:
        extra += '<strong class="badge">' + tr("Löschung fällig: {n}", n=count.due) + "</strong> "
    if count and count.protected:
        extra += tr("Geschützt trotz Fristablauf: {n}", n=count.protected)
    return (f'<dt>{e(name)} · {amount}</dt><dd>{e(term)}<br><span class="meta">{e(purpose)}</span>'
            f'<br>{extra}</dd>')


def card(title: str, rows: list[str]) -> str:
    return f'<section class="card"><h2>{e(title)}</h2><dl class="facts-table">' + "".join(rows) + "</dl></section>"


def mailbox(box: Box, settings: Settings, rules: list[SenderRule]) -> str:
    policy = settings.retention
    title = tr("Postfach Nr. {n}", n=box.number) if box.number else tr("Ohne aktives Postfach")
    learned = sum(rule.origin == "learned" and rule.mailbox in (None, box.number) for rule in rules)
    return card((title + " · " + box.label).rstrip(" ·"), [
        row(tr("Mailtexte"), tr("Postfach · Nachrichten lesen und erneut prüfen"), box.texts, period(box.period)),
        row(tr("Anhänge"), tr("Postfach · erfasste Anhänge für die Analyse"), box.attachments, period(box.period)),
        row(tr("Anhangsdateien"), tr("Lokale Dateien · Originale und Vorschauen"), box.files, period(box.period)),
        row(tr("Analysen"), tr("Archiv · Relevanz und Zusammenfassung"), box.analyses,
            period(policy.analysis_days or policy.debug_llm_days)),
        row(tr("KI-Diagnosen"), tr("Mailzustand · Ergebnisse und Aufrufverweise"), box.diagnostics,
            period(policy.debug_llm_days)),
        row(tr("Verlauf"), tr("Archiv · Entscheidungen nachvollziehen"), box.history, period(policy.history_days)),
        row(tr("Lernbeispiele"), tr("Lernprotokoll · manuelle Entscheidungen"), box.decisions,
            period(policy.decision_learning_days)),
        row(tr("Lernregeln"), tr("Einstellungen · auch übergreifende Absenderregeln"), Count(learned),
            tr("Bis zur Entfernung der Regel")),
    ])


class PrivacySite:
    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        self.exports = personal_export.Exports(site)
        self.accounts: Callable[[], dict[str, tuple[int, str]]] = lambda: site.views.mailboxes
        self.last_cleanup: Callable[[], datetime | None] = lambda: None
        self.logger: JsonlLogger | None = None
        site.app.route("GET", "/datenschutz", site.signed_in(self.page))

    def page(self, request: Request, session: WebSession) -> Response:
        title = tr("Gespeicherte Daten und Löschfristen")
        head = page_head(title, tr("Datenschutz"), tr("Nur lesend · Stand dieser Instanz"))
        configuration = self.site.archive.configuration
        try:
            body = (self.report(configuration.active, configuration.blocked_senders().rules, session)
                    if configuration is not None else tr("Aufbewahrung unbekannt"))
            body += self.exports.form(session) + transfers.overview(self.site)
        except (CorruptState, OSError, ValueError, TypeError):
            body = tr("Der Bestand ist derzeit nicht zuverlässig lesbar.")
        return Response.html(200, layout(title, head + body, active="/einstellungen"))

    def report(self, settings: Settings, rules: list[SenderRule], session: WebSession) -> str:
        operator = self.site.auth.is_operator(session)
        now = self.site.clock()
        boxes = inventory(self.site.views.store, settings, self.accounts(), now, operator)
        last = self.last_cleanup()
        stamp = format_datetime_local(last, ZoneInfo(self.site.configured_timezone)) if last else tr("Unbekannt")
        parts = [
            "<p>" + tr("Letzter erfolgreicher Mail-Löschlauf seit Dienststart: {stamp}", stamp=stamp) + "</p>",
            "<p>" + tr("Fristen ab letzter Änderung. Offene Vorgänge bleiben geschützt.") + " "
            + tr("Kennungen, Kopfzeilen und Aktionsergebnisse können erhalten bleiben.") + "</p>",
            "<p>" + tr("Lernbeispiele zählen ab Entscheidung. Regeln bleiben davon unabhängig.") + "</p>",
        ]
        parts.extend(mailbox(box, settings, rules) for box in boxes)
        parts.append(self.follow_ups())
        parts.append(self.cases())
        parts.append(self.view(session))
        parts.append(self.sent(settings))
        parts.append(self.chats(session, now))
        parts.append(self.operations(settings, now, operator))
        return "".join(parts)

    def follow_ups(self) -> str:
        """10.2.0: mail follow-ups keep the mail subject; own stages and done markers only references."""
        state = follow_ups.load(self.site.views.store)
        return card(tr("Wiedervorlage"), [
            row(tr("Mail-Wiedervorlagen"), tr("Wiedervorlage · Betreff, Fälligkeit und Wichtigkeit"),
                Count(len(state.mails)), tr("Bis zum Entfernen oder mit der gelöschten Mail")),
            row(tr("Eigene Stufen und Erledigt-Vermerke"), tr("Wiedervorlage · nur Verweise und Zeitpunkte"),
                Count(len(state.stages) + len(state.done)), tr("Mit dem zugehörigen Vorgang")),
        ])

    def cases(self) -> str:
        """10.4.0: cases keep a title and references; declined suggestions only their key and time."""
        state, found = cases.load(self.site.views.store), projects.load(self.site.views.store)
        return card(tr("Vorgänge und Fristen"), [
            row(tr("Dokumentenarchiv"), tr("Kategorien, Prüfsummen und interne Verknüpfungen"), None,
                tr("Bis zur Bereinigung der letzten Quelle")),
            row(tr("Vorgänge mit Verweisen"), tr("Vorgänge · Titel und Verweise auf Mails, Aufgaben und Termine"),
                Count(len(state.cases)), tr("Bis zum Auflösen; Verweise auf gelöschte Mails entfallen")),
            row(tr("Abgelehnte Vorschläge"), tr("Vorgänge · nur Kennungen und Zeitpunkte"),
                Count(len(state.dismissed)), tr("Höchstens {count}, die ältesten entfallen", count=MAX_DISMISSED)),
            # 10.4.1: projects only name cases; references are read from the mails whenever they are shown.
            row(tr("Projekte"), tr("Projekte · Name, Referenz und Verweise auf Vorgänge"),
                Count(len(found.projects)), tr("Bis zum Auflösen; Verweise auf aufgelöste Vorgänge entfallen")),
            row(tr("Abgelehnte Projektvorschläge"), tr("Projekte · nur Kennungen und Zeitpunkte"),
                Count(len(found.dismissed) + sum(len(item.rejected) for item in found.projects.values())),
                tr("Höchstens {count}, die ältesten entfallen", count=MAX_PROJECT_DISMISSED)),
            # 10.5.2: only what the user entered; only released entries act.
            row(tr("Kontextwissen"), tr("Kontext · Namen, Aliase, Beziehungen und Geltungsbereich"),
                Count(len(context.load(self.site.views.store).entries)), tr("Bis zum Löschen durch dich")),
        ])

    def view(self, session: WebSession) -> str:
        """10.7.0: the own view only; whether another profile has one is not shown."""
        changed = self.site.personal.view(session).revision > 0
        return card(tr("Persönliche Ansicht"), [
            row(tr("Eigene Ansicht"), tr("Ansicht · Darstellung, Navigation, Startseite und gespeicherte Suchen"),
                Count(int(changed)),
                tr("Bis zur nächsten Änderung")),
        ])

    def sent(self, settings: Settings) -> str:
        """10.3.0: own sent messages read for the conversation, per released mailbox."""
        rows = [row(tr("Gesendete Nachrichten · {label}", label=box.label),
                    tr("Gesendet-Ordner · Kopfzeilen, Empfänger, Betreff und eigener Text"),
                    Count(len(archive.messages)),
                    tr("Bis zum Widerruf, höchstens {count} Nachrichten der letzten 365 Tage",
                       count=sent_messages.MAX_MESSAGES))
                for box in settings.imap.configured_mailboxes()
                for archive in sent_messages.readable(self.site.views.store, settings)
                if archive.mailbox_id == box.id]
        if not rows:
            return ""
        return card(tr("Gesendete Nachrichten"), rows)

    def chats(self, session: WebSession, now: datetime) -> str:
        count = Count()
        for locale in Locale:
            state = self.site.views.store.peek_model(chat_name(session.id, locale), ChatState)
            if state:
                count.add(len(state.turns), state.updated_at < now - KEEP)
        return card(tr("Diese Sitzung"), [
            row(tr("Archivchat"), tr("Arbeitsspeicher · gespeicherte Antworten"),
                Count(self.site.archive_questions.cache.count(session.id)), tr("Sitzungsende oder Quellenentzug")),
            row(tr("Hilfschat"), tr("Sitzungsspeicher · Hilfedialoge"), count, tr("Sitzungsende oder 24 h inaktiv")),
        ])

    def operations(self, settings: Settings, now: datetime, operator: bool) -> str:
        log = settings.logging
        rows = []
        for label, key, policy in [(tr("Anwendung"), "app", log.file), (tr("KI"), "llm", log.llm),
                                   (tr("Telegram"), "telegram", log.telegram)]:
            count = (log_files(getattr(self.logger, key), policy.retention_days, now)
                     if operator and self.logger is not None else None)
            mode = tr("aktiv") if policy.enabled else tr("aus")
            rows.append(row(label, tr("Protokolldateien · Diagnose ab Dateiänderung"), count,
                            mode + " · " + period(policy.retention_days)))
        meter = self.site.usage.meter
        usage = (Count(sum(operator or item.begun.purpose == Purpose.CUSTOMER for item in meter.ledger.attempts()))
                 if meter is not None else None)
        rows.append(row(tr("Nutzungsjournal"), tr("Abrechnung · Aufrufversuche"), usage,
                        tr("Keine automatische Löschung")))
        return card(tr("Protokolle"), rows) + card(tr("Sicherungen"), [
            row(tr("Backups"), tr("Separate Sicherung · Wiederherstellung"), None, tr("Backupfrist unbekannt")),
        ]) + "<p>" + tr("Für Protokolle, Chats und Sicherungen ist der letzte Löschlauf unbekannt.") + "</p>"
