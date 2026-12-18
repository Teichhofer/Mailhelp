"""9.8.9: every problem that needs attention, as a notice at the top of every signed-in page.

Until 9.8.8 only a pending restart used the page-wide notices (8.8.3). Refused sign-ins stood above the
open decisions and the mail list only (7.9.2, formerly ``connection_warnings``), and a signed-in access
without a chosen target, unreadable mail folders, failed mails and damaged records were named on the
status page alone: the production calendar could not be written for days without a visible hint.

Each notice names what is affected, the effect and the page that repairs it. Nothing here signs in,
reads a mail or calls a provider; the facts come from the stored connection status, the latest access
check, the published overview and the configuration. Customers get the notices about their own mails
and connections; damaged records, isolated web inputs and push keys are the operator's. Links a
session may not open are removed by the page frame.

9.9.0: a known end of a time-limited grant is announced three days before; a refused sign-in of a profile
is one notice, not a second one for each calendar or task list that uses it.

9.10.2 (Planung 9.10, AP 15): every notice leads to the place that solves it, for the affected profile: a
refused sign-in to connecting again (hosted) or to the card of this connection on the connections page, a
missing calendar to the calendar choice, a single group of failed mails to exactly those mails. A link a
customer may not open is replaced by a plain alternative ("only the operator can repair this"), so no notice
ends at a refusal. Links to the connections page carry the page the notice was shown on as the way back.
"""
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

from ..i18n import msg, tr
from ..i18n.formatting import day_time
from ..runtime.update_check import CHECK_LABELS
from ..support.access_problems import AccessProblem
from ..support.connection_health import OAUTH, SIGN_IN, WRITERS, ConnectionExpiry, ConnectionProblem
from ..support.diagnosis import diagnose
from .banners import SystemBanner, digest
from .labels import count_text
from .permissions import customer_may_link

if TYPE_CHECKING:
    from ..runtime.update_check import VersionResult
    from ..runtime.watchdog import Incident

CONNECTIONS = "/einstellungen/verbindungen"
_OPERATOR_ONLY = msg("Das kann nur der Betreiber beheben; bitte ihn informieren.")
_TASKS = {"todoist", "google_tasks", "caldav_tasks", "apple_reminders", "microsoft_todo", "notion"}
_SIGN_IN_EFFECT = msg("Abgleich und Änderungen der damit verbundenen Kalender und Aufgabenlisten sind derzeit "
                      "nicht möglich.")
_CALENDAR_EFFECT = msg("Kalenderabgleich und Kalenderänderungen sind derzeit nicht möglich.")
_TASK_EFFECT = msg("Abgleich und Anlage von Aufgaben sind derzeit nicht möglich.")
_MAIL_EFFECT = msg("Neue Mails dieses Postfachs werden derzeit nicht abgerufen.")
_ISERV_EFFECT = msg("Neue Elternbriefe werden derzeit nicht abgerufen.")
_LLM_EFFECT = msg("Neue Mails können derzeit nicht ausgewertet werden.")
_TELEGRAM_EFFECT = msg("Nachrichten und Freigaben über Telegram sind derzeit nicht möglich.")
# A refused renewal or sign-in is named as such; whether a token expired or was revoked is not known.
_CODES = {"refresh_denied": msg("Anmeldung fehlgeschlagen."), "login_rejected": msg("Anmeldung abgelehnt."),
          "permission_denied": msg("Zugriff verweigert – eine nötige Berechtigung fehlt.")}
# The causes of the access check that only the user can repair (support.access_problems.ACTIONABLE).
_CAUSES = {"target_pending": msg("Angemeldet, aber noch kein Ziel gewählt."),
           "api_disabled": msg("Die Schnittstelle ist im Projekt des Anbieters nicht aktiviert."),
           "permission": _CODES["permission_denied"],
           "target_missing": msg("Das gewählte Ziel wurde nicht gefunden."),
           "auth_reconnect": msg("Die Freigabe ist nicht mehr gültig."),
           "login_rejected": _CODES["login_rejected"],
           "scope_missing": msg("Eine nötige Berechtigung fehlt."),
           "read_only": msg("Das gewählte Ziel ist schreibgeschützt.")}
_EXPIRY_EFFECT = msg("Danach sind Abgleich und Änderungen der damit verbundenen Kalender und Aufgabenlisten nicht "
                     "mehr möglich. Vorher erneut verbinden.")
_RECONNECT = {"google": ({"google_oauth", "google_calendar", "google_tasks"}, msg("Google erneut verbinden")),
              "microsoft": ({"microsoft_oauth", "outlook_calendar", "microsoft_todo"},
                            msg("Microsoft erneut verbinden")),
              "notion": ({"notion", "notion_oauth"}, msg("Notion erneut verbinden"))}


@dataclass(frozen=True)
class ProblemFacts:
    """What the page frame knows about problems; gathered by the site for each rendered page."""

    connections: tuple[ConnectionProblem, ...] = ()
    access: tuple[AccessProblem, ...] = ()
    imap_errors: tuple[dict[str, Any], ...] = ()
    failed_mails: int = 0
    damaged: int = 0
    quarantined: int = 0
    push_warnings: tuple[str, ...] = ()
    restart_pending: bool = False
    hosted: bool = False
    mailbox_auth: dict[int, str] = field(default_factory=dict)
    expiring: tuple[ConnectionExpiry, ...] = ()
    # 9.9.7: stalled workers of the last 24 hours, oldest first.
    stalls: tuple[Incident, ...] = ()
    # 9.9.8: the self-test of the running version.
    update_check: VersionResult | None = None
    # 9.10.2: the one group all failed mails share (``review.failure_groups``); empty for several groups.
    failure_group: str = ""


_ACTIVITIES = {"fetch": msg("Der Mailabruf"), "analysis": msg("Die Mailanalyse"),
               "commands": msg("Die Befehlsverarbeitung")}


def _stall(incidents: tuple[Incident, ...], zone: ZoneInfo) -> SystemBanner:
    """9.9.7: the latest stall and whether Mailhelp resumed by itself; repeated stalls are named."""
    last = incidents[-1]
    when = day_time(last.detected_at.astimezone(zone))
    title = tr("{activity} kam nicht weiter.", activity=_ACTIVITIES[last.activity])
    repeated = len(incidents) > 1
    suffix = tr(" {count}-mal in 24 Stunden; bitte die Protokolle prüfen.", count=len(incidents)) if repeated else ""
    if last.outcome == "resumed":
        text = tr("Mailhelp hat sich am {when} neu gestartet und setzt beim gespeicherten Stand fort.", when=when)
        return SystemBanner(f"stall:resumed:{int(repeated)}", "warn" if repeated else "info", text + suffix,
                            title=title)
    if last.outcome == "ended":
        text = tr("Seit dem {when} ohne Fortschritt; Mailhelp wurde danach neu gestartet.", when=when)
        return SystemBanner(f"stall:ended:{int(repeated)}", "warn" if repeated else "info", text + suffix,
                            title=title)
    text = tr("Seit dem {when} ohne Fortschritt. Mailhelp konnte sich nicht selbst neu starten.", when=when)
    return SystemBanner(f"stall:open:{int(repeated)}", "error", text + suffix, "/einstellungen/neustarten",
                        tr("Mailhelp neu starten"), title=title)


def _operator_notes(facts: ProblemFacts) -> list[SystemBanner]:
    """Push key warnings and, since 9.9.8, the limits the self-test found in this version."""
    notes = [SystemBanner(f"push:{index}", "warn", str(text), "/einstellungen/benachrichtigungen",
                          tr("Benachrichtigungen öffnen")) for index, text in enumerate(facts.push_warnings)]
    result = facts.update_check
    limited = [check for check in result.checks if check.status == "limited"] if result is not None else []
    if result is not None and limited:
        text = "; ".join(f"{tr(CHECK_LABELS[check.name])}: {check.cause}" for check in limited)
        notes.append(SystemBanner("update-check:limited", "warn", text, title=tr(
            "Selbsttest nach dem Update auf {version} eingeschränkt.", version=result.version)))
    return notes


def _profile_name(name: str, number: int | None) -> str:
    return tr("{service} (Zielprofil {number})", service=name, number=number) if number and number > 1 else name


def _reconnect(service: str, number: int | None, hosted: bool) -> tuple[str, str] | None:
    """8.0: with the hosted sign-in, a refused access leads straight to connecting again."""
    if not hosted:
        return None
    for provider, (services, label) in _RECONNECT.items():
        if service in services:
            return f"/{provider}/verbinden?profile={number or 1}", str(label)
    return None


def _connection(problem: ConnectionProblem, zone: ZoneInfo, facts: ProblemFacts) -> SystemBanner:
    """A refused sign-in or missing permission (7.9.2) with its effect and setup page."""
    link = connection_link(problem.service, problem.key, problem.number)
    if problem.service == "imap":
        name = tr("Postfach {number}", number=problem.number) if problem.number else tr("Postfach")
        effect = str(_MAIL_EFFECT)
    elif problem.service == "iserv":
        name, effect = tr("IServ-Konto {number}", number=problem.number), str(_ISERV_EFFECT)
    elif problem.service in OAUTH:
        name, effect = _sign_in_name(problem.service, problem.key, problem.number), str(_SIGN_IN_EFFECT)
    else:
        name = _profile_name(tr(WRITERS[problem.service]), problem.number)
        effect = str(_TASK_EFFECT if problem.service in _TASKS else _CALENDAR_EFFECT)
    link, action = _repair(problem.service, problem.key, problem.number, facts, link)
    when = tr("Zuletzt fehlgeschlagen: {when}.", when=day_time(problem.last_seen.astimezone(zone)))
    # 9.9.2: the next step from the shared diagnosis catalogue.
    return SystemBanner(f"connection:{problem.key}:{problem.code}", "warn",
                        f"{effect} {diagnose(problem.code).remedy} {when}", link, action,
                        title=f"{name}: {_CODES[problem.code]}")


def connection_link(service: str, key: str, number: int | None) -> str:
    """9.10.2: the card of a connection on the connections page; a sign-in leads to its profile or mailbox."""
    if service == "imap" or ":mailbox-" in key:
        anchor = f"imap-{number}" if number else "postfaecher"
    elif service == "iserv":
        anchor = f"iserv-{number}"
    elif service in OAUTH:
        anchor = f"profil-{number or 1}"
    else:
        anchor = f"{service}-{number or 1}"
    return f"{CONNECTIONS}#{anchor}"


def _sign_in_name(service: str, key: str, number: int | None) -> str:
    name = tr(OAUTH[service])
    if number is None:
        return name
    return (name + " · " + tr("Postfach {number}", number=number) if ":mailbox-" in key else
            tr("{service} (Zielprofil {number})", service=name, number=number))


def _repair(service: str, key: str, number: int | None, facts: ProblemFacts, link: str) -> tuple[str, str]:
    """Where a sign-in of this connection is repaired: connecting again where possible, else its setup page."""
    action = tr("Verbindung prüfen")
    reconnect = _reconnect(service, number, facts.hosted)
    if reconnect is not None:
        link, action = reconnect
    method = facts.mailbox_auth.get(number or 0)
    if (service == "imap" or ":mailbox-" in key) and method in {"gmail", "microsoft"}:
        link, action = f"/postfach/oauth?provider={method}&mailbox={number}", tr("Postfach erneut verbinden")
    return link, action


def _expiry(item: ConnectionExpiry, zone: ZoneInfo, facts: ProblemFacts) -> SystemBanner:
    """9.9.0: the provider named the end of the grant; connecting again before it keeps everything working."""
    link = connection_link(item.service, item.key, item.number)
    link, action = _repair(item.service, item.key, item.number, facts, link)
    title = tr("Die Freigabe läuft am {when} ab.", when=day_time(item.expires.astimezone(zone)))
    return SystemBanner(f"expiry:{item.key}", "warn", str(_EXPIRY_EFFECT), link, action,
                        title=f"{_sign_in_name(item.service, item.key, item.number)}: {title}")


def _access(problem: AccessProblem, zone: ZoneInfo, facts: ProblemFacts) -> SystemBanner | None:
    """A cause of the latest access check that needs a choice or a new sign-in (9.8.9)."""
    action = tr("Verbindung prüfen")
    if problem.service == "llm":
        name, effect, link, action = (tr("KI-Zugang"), str(_LLM_EFFECT), "/einstellungen/zugangsdaten",
                                      tr("Zugangsdaten prüfen"))
    elif problem.service == "telegram":
        name, effect, link, action = (tr("Telegram"), str(_TELEGRAM_EFFECT), "/einstellungen/zugangsdaten",
                                      tr("Zugangsdaten prüfen"))
    elif problem.service == "iserv":
        name, effect = tr("IServ-Konto {number}", number=problem.number), str(_ISERV_EFFECT)
        link = connection_link("iserv", "", problem.number)
    elif problem.service in WRITERS:
        name = _profile_name(tr(WRITERS[problem.service]), problem.number)
        effect = str(_TASK_EFFECT if problem.service in _TASKS else _CALENDAR_EFFECT)
        link = connection_link(problem.service, "", problem.number)
        reconnect = _reconnect(problem.service, problem.number, facts.hosted)
        if problem.cause in {"target_pending", "target_missing", "read_only"}:
            # 9.10.2: the calendar choice itself; other hosted services choose their target after connecting,
            # the rest on the page where the target of the profile is entered.
            action = tr("Ziel auswählen")
            if problem.service == "google_calendar":
                link = f"/google/kalender/wechseln?profile={problem.number or 1}"
            else:
                link = reconnect[0] if reconnect is not None else "/einstellungen/zielprofile"
        elif reconnect is not None:
            link, action = reconnect
    else:
        return None  # a service without a page to repair it (e.g. an unavailable placeholder)
    when = tr("Zuletzt geprüft: {when}.", when=day_time(problem.seen.astimezone(zone)))
    return SystemBanner(f"access:{problem.service}:{problem.number}:{problem.cause}", "warn",
                        f"{effect} {diagnose(problem.cause).remedy} {when}", link, action,
                        title=f"{name}: {_CAUSES[problem.cause]}")


def _reported(problem: AccessProblem, connections: Iterable[ConnectionProblem]) -> bool:
    """The stored sign-in status already names this connection or its sign-in; one notice is enough."""
    sign_in = SIGN_IN.get(problem.service)
    return any((item.service == problem.service or item.service == sign_in and ":mailbox-" not in item.key)
               and (item.number or 1) == problem.number for item in connections)


def _way_back(href: str, back: str) -> str:
    """9.10.2: a link to the connections page names the page the notice was shown on."""
    if not back or not href.startswith(CONNECTIONS) or back.startswith(CONNECTIONS):
        return href
    path, mark, anchor = href.partition("#")
    return f"{path}?{urlencode({'zurueck': back})}{mark}{anchor}"


def _for_role(banner: SystemBanner, operator: bool, back: str) -> SystemBanner:
    """9.10.2: the way back for every link; for customers an operator link becomes a plain alternative."""
    banner = replace(banner, action_href=_way_back(banner.action_href, back))
    if operator:
        return banner
    if banner.secondary_href and not customer_may_link(banner.secondary_href):
        banner = replace(banner, secondary_href="", secondary_label="")
    if banner.action_href and not customer_may_link(banner.action_href):
        banner = replace(banner, action_href="", action_label="", text=f"{banner.text} {tr(_OPERATOR_ONLY)}")
    return banner


def problem_banners(facts: ProblemFacts, timezone: str, *, operator: bool, back: str = "") -> tuple[SystemBanner, ...]:
    """The notices of *facts*, most severe first; nothing at all while everything works."""
    zone = ZoneInfo(timezone)
    banners: list[SystemBanner] = []
    if operator and facts.damaged:
        banners.append(SystemBanner(
            "damaged", "error", tr("Sie werden übersprungen. Bitte die Protokolle prüfen."), "/status",
            tr("Status öffnen"),
            title=count_text(facts.damaged, tr("beschädigter Datensatz."), tr("beschädigte Datensätze."))))
    if operator and facts.quarantined:
        banners.append(SystemBanner(
            "quarantined", "error", tr("Beschädigte Web-Eingaben wurden isoliert. Bitte die Protokolle prüfen.")))
    if facts.stalls:
        banners.append(_stall(facts.stalls, zone))
    banners += [_connection(problem, zone, facts) for problem in facts.connections]
    banners += [banner for problem in facts.access if not _reported(problem, facts.connections)
                if (banner := _access(problem, zone, facts)) is not None]
    banners += [_expiry(item, zone, facts) for item in facts.expiring]
    refused = {item.key for item in facts.connections}
    folders = [item for item in facts.imap_errors if f"imap:{item.get('account_id', '')}" not in refused]
    if folders:
        required = sum(1 for item in folders if item.get("required"))
        text = (tr("Neue Mails dieser Ordner werden derzeit nicht abgerufen.") if required
                else tr("Nur zusätzlich abgerufene Ordner sind betroffen."))
        link, action = (("/status#imap-fehler", tr("Details anzeigen")) if operator
                        else (f"{CONNECTIONS}#postfaecher", tr("Postfächer prüfen")))
        banners.append(SystemBanner(f"imap:{len(folders)}:{required}", "warn", text, link, action,
                                    title=tr("Mailabruf: {count} Ordner nicht lesbar.", count=len(folders))))
    if facts.failed_mails:
        banners.append(SystemBanner(
            f"failed-mails:{facts.failed_mails}", "warn",
            tr("Die Verarbeitung wurde unterbrochen; behebbare Fehler wiederholt Mailhelp automatisch."),
            # 9.10.2: one shared cause leads straight to exactly these mails.
            f"/mails?{urlencode({'state': 'failed', 'gruppe': facts.failure_group})}" if facts.failure_group
            else "/mails?state=failed",
            tr("Fehler ansehen"),
            secondary_href="/mails/fehler/alle?aktion=retry", secondary_label=tr("Alle erneut versuchen"),
            title=count_text(facts.failed_mails, tr("Mail mit Fehler."), tr("Mails mit Fehler."))))
    if operator:
        banners += _operator_notes(facts)
    if facts.restart_pending:
        banners.append(SystemBanner(
            "restart", "warn", tr("Gespeicherte Änderungen werden erst nach einem Neustart aktiv."),
            "/einstellungen/neustarten", tr("Mailhelp neu starten")))
    return tuple(_for_role(banner, operator, back) for banner in banners)


__all__ = ["CONNECTIONS", "ProblemFacts", "connection_link", "digest", "problem_banners"]
