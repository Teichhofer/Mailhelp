"""9.10.1 (Planung 9.10, AP 13): every connection of the instance on one page.

Mailboxes, IServ accounts and the calendar and task list of every target profile appear per account and
profile with their state (``connection_state``), the time of the last contact or check, the target, what
Mailhelp does with them and the actions that already exist for them: a read-only check of exactly this
connection, connecting again, choosing a target and the page where it is set up. The page links only to
existing flows; it calls no provider and changes nothing.

Customers see their own connections; operator connections (Telegram) and operator pages (IServ setup,
credentials, ``/diagnose``) are left out for them, and those routes stay refused on a direct call
(``permissions``).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from ..config import Settings
from ..formatting import format_datetime_local
from ..i18n import msg, tr
from ..mailbox.mailbox_settings import profile_label, target_profiles
from . import own_checks
from .auth import WebSession
from .connection_state import CALENDAR_SERVICES, TASK_SERVICES, ConnectionStates, badge, checks_of
from .forms import post_form
from .http import Request, Response
from .pages import e, layout, notice, page_head
from .permissions import customer_may
from .status_accounts import AccountInfo

if TYPE_CHECKING:
    from .site import MailhelpSite

PATH = "/einstellungen/verbindungen"
CHECK = "/einstellungen/postfaecher/pruefen"
_CALENDARS, _TASKS = frozenset(CALENDAR_SERVICES.values()), frozenset(TASK_SERVICES.values())
# 8.0: with the hosted sign-in a connection of these services is connected again per profile.
_RECONNECT = {"google_calendar": ("google", msg("Google erneut verbinden")),
              "google_tasks": ("google", msg("Google erneut verbinden")),
              "outlook_calendar": ("microsoft", msg("Microsoft erneut verbinden")),
              "microsoft_todo": ("microsoft", msg("Microsoft erneut verbinden")),
              "notion": ("notion", msg("Notion erneut verbinden"))}
_SCOPES = {"imap": msg("Mails lesen"), "iserv": msg("Elternbriefe lesen"),
           "calendar": msg("Termine nach Bestätigung eintragen"), "tasks": msg("Aufgaben nach Bestätigung anlegen"),
           "telegram": msg("Nachrichten senden und Freigaben empfangen")}


@dataclass(frozen=True)
class Row:
    """One connection: its account, what it is used for, its target and the links that repair it."""

    account: AccountInfo
    scope: str
    target: str
    actions: tuple[tuple[str, str], ...]


def _place(value: str) -> str:
    """A target without credentials: an address shows only its host, an id is shown as it is."""
    if value.startswith("https://"):
        return urlsplit(value).hostname or ""
    return value


def _mailbox(settings: Settings, number: int) -> tuple[str, tuple[tuple[str, str], ...]]:
    box = next(item for item in settings.imap.configured_mailboxes() if item.id == number)
    target = f"{box.host} · {', '.join(box.folders)}"
    actions: list[tuple[str, str]] = []
    if box.auth_method in {"gmail", "microsoft"}:
        actions.append((f"/postfach/oauth?provider={box.auth_method}&mailbox={number}",
                        tr("Postfach erneut verbinden")))
    actions.append((f"/einstellungen/postfaecher/{number}", tr("Postfach bearbeiten")))
    return target, tuple(actions)


def _writer(settings: Settings, service: str, number: int) -> tuple[str, tuple[tuple[str, str], ...]]:
    target = target_profiles(settings)[number]
    chosen = _place(target.calendar_target if service in _CALENDARS else target.task_target)
    actions: list[tuple[str, str]] = []
    if settings.hosted_auth.enabled and service in _RECONNECT:
        provider, label = _RECONNECT[service]
        actions.append((f"/{provider}/verbinden?profile={number}", tr(label)))
        if service == "google_calendar":
            actions.append((f"/google/kalender/wechseln?profile={number}", tr("Ziel auswählen")))
    actions.append(("/einstellungen/zielprofile", tr("Zielprofil bearbeiten")))
    return chosen or tr("noch nicht gewählt"), tuple(actions)


def rows(settings: Settings, accounts: tuple[AccountInfo, ...]) -> list[Row]:
    """Every configured connection in the order of the status page, with its own repair links."""
    result = []
    for account in accounts:
        service, _, raw = account.key.partition(":")
        number = int(raw) if raw.isdigit() else 0
        if service == "imap":
            target, actions = _mailbox(settings, number)
            scope = _SCOPES["imap"]
        elif service == "iserv":
            server = next(item.server for item in settings.iserv.accounts if item.id == number)
            target, actions, scope = _place(server), (("/einstellungen/iserv", tr("IServ-Konto bearbeiten")),), \
                _SCOPES["iserv"]
        elif service == "telegram":
            target, actions = "", (("/einstellungen?bereich=zugangsdaten", tr("Zugangsdaten prüfen")),)
            scope = _SCOPES["telegram"]
        else:
            target, actions = _writer(settings, service, number)
            scope = _SCOPES["calendar" if service in _CALENDARS else "tasks"]
        result.append(Row(account, tr(scope), target, actions))
    return result


def _group(settings: Settings, key: str) -> str:
    service, _, raw = key.partition(":")
    if service == "imap":
        return tr("Postfächer")
    if service == "iserv":
        return tr("IServ-Konten")
    if service == "telegram":
        return tr("Betrieb")
    return tr("Zielprofil {label} ({number})", label=profile_label(settings, int(raw)), number=raw)


class ConnectionsSite:
    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        site.app.route("GET", PATH, site.signed_in(self.index))

    def index(self, _request: Request, session: WebSession) -> Response:
        operator = self.site.auth.is_operator(session)
        configuration = self.site.archive.configuration
        head = page_head(tr("Verbindungen"), tr("Einstellungen"),
                         tr("Postfächer, Kalender und Aufgabenlisten je Konto und Profil an einem Ort."))
        if configuration is None:
            body = head + notice(tr("Konfigurationsdienst nicht verfügbar."), "warn")
            return Response.html(200, layout(tr("Verbindungen"), body, active="/einstellungen"))
        accounts = self.site.status_accounts()
        if not operator:
            accounts = tuple(account for account in accounts if account.key != "telegram")
        states = self.site.connection_states(accounts)
        body = head + self._sections(configuration.active, accounts, states, session, operator)
        runtime = getattr(self.site.setup_page, "runtime", None)
        if runtime is not None:
            body += own_checks.section(runtime, self.site.auth.csrf_token(session.id), PATH, states)
        return Response.html(200, layout(tr("Verbindungen"), body, active="/einstellungen"))

    def _checks(self) -> tuple[set[str], int]:
        runtime = getattr(self.site.setup_page, "runtime", None)
        if runtime is None:
            return set(), 0
        runtime.update_profile_checks()
        return set(runtime.diagnostics.checks), runtime.diagnostics.state().version

    def _sections(self, settings: Settings, accounts: tuple[AccountInfo, ...], states: ConnectionStates,
                  session: WebSession, operator: bool) -> str:
        zone = ZoneInfo(self.site.configured_timezone)
        checks, version = self._checks()
        csrf = self.site.auth.csrf_token(session.id)
        groups: dict[str, str] = {}
        for row in rows(settings, accounts):
            groups.setdefault(_group(settings, row.account.key), "")
            groups[_group(settings, row.account.key)] += self._card(row, states, zone, checks, version, csrf,
                                                                    operator)
        return "".join(f'<section class="settings-section"><h2>{e(title)}</h2>{cards}</section>'
                       for title, cards in groups.items())

    @staticmethod
    def _card(row: Row, states: ConnectionStates, zone: ZoneInfo, checks: set[str], version: int, csrf: str,
              operator: bool) -> str:
        account = row.account
        if account.enabled:
            state = states.account(account.key)
            shown = badge(state)
            when = format_datetime_local(state.at, zone) if state.at is not None else tr("noch nicht geprüft")
        else:
            shown, when = e(tr(account.inactive)), "–"
        facts = [(tr("Zustand"), shown), (tr("Letzte Prüfung"), e(when)), (tr("Umfang"), e(row.scope))]
        if row.target:
            facts.append((tr("Ziel"), e(row.target)))
        allowed = [(href, label) for href, label in row.actions
                   if operator or customer_may("GET", href.partition("?")[0])]
        links = "".join(f'<a class="button" href="{e(href)}">{e(label)}</a>' for href, label in allowed)
        name = next((name for name in checks_of(account.key) if name in checks), None)
        check = ""
        if account.enabled and name is not None and own_checks.OWN_CHECKS.fullmatch(name):
            check = post_form(CHECK, csrf, "", tr("Jetzt prüfen"), name=name, version=version, zurueck=PATH)
        return (f'<article class="card connection-card" id="{e(account.key.replace(":", "-"))}">'
                f"<h3>{e(account.label)}</h3>"
                '<dl class="facts-table">' + "".join(f"<dt>{e(label)}</dt><dd>{value}</dd>" for label, value in facts)
                + f'</dl><div class="actions">{links}{check}</div></article>')


__all__ = ["CHECK", "PATH", "ConnectionsSite", "Row", "rows"]
