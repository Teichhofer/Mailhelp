"""Read-only account inventory and rendering from configuration and observed contacts."""

from dataclasses import dataclass
from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

from ..config import Settings
from ..external.providers import CALENDAR_LABELS, TASK_LABELS
from ..formatting import format_datetime_local
from ..i18n import msg, stored, tr
from ..mailbox.mailbox_settings import active_profiles, profile_label, target_profiles
from ..runtime.failure_reasons import ACCESS_CAUSES

CALENDAR_SERVICES = {"google": "google_calendar", "caldav": "caldav_calendar", "outlook": "outlook_calendar"}
TASK_SERVICES = {"todoist": "todoist", "caldav": "caldav_tasks", "microsoft_todo": "microsoft_todo",
                 "apple_reminders": "apple_reminders", "google_tasks": "google_tasks", "notion": "notion"}


@dataclass(frozen=True)
class AccountInfo:
    key: str
    label: str
    enabled: bool
    inactive: str = msg("deaktiviert")
    connection: str = ""
    pending_restart: bool = False


def configured_accounts(settings: Settings) -> tuple[AccountInfo, ...]:
    accounts = [AccountInfo(f"imap:{box.id}", f"IMAP {box.id} · {box.label}", box.enabled,
                            connection=repr((box.host, box.port, box.connection_mode, box.folders)))
                for box in settings.imap.configured_mailboxes()]
    accounts += [AccountInfo(f"iserv:{account.id}", f"IServ {account.id} · {account.label}", account.enabled,
                             connection=repr((account.server, account.mailbox, account.historical_start)))
                 for account in settings.iserv.accounts]
    active = active_profiles(settings)
    for number, target in target_profiles(settings).items():
        label = f"{profile_label(settings, number)} ({number})"
        accounts += [
            AccountInfo(
                f"{CALENDAR_SERVICES[target.calendar_provider]}:{number}",
                tr("Kalender · {p0} · {p1}", p0=f"{label}", p1=stored(CALENDAR_LABELS[target.calendar_provider])),
                number in active,
                msg("nicht verwendet"),
                connection=target.model_dump_json(exclude={"id", "label"}),
            ),
            AccountInfo(
                f"{TASK_SERVICES[target.task_provider]}:{number}",
                tr("Aufgaben · {p0} · {p1}", p0=label, p1=stored(TASK_LABELS[target.task_provider])),
                number in active,
                msg("nicht verwendet"),
                connection=target.model_dump_json(exclude={"id", "label"}),
            ),
        ]
    accounts.append(AccountInfo("telegram", "Telegram", settings.telegram.enabled))
    return tuple(accounts)


# 9.9.1: what the read-only target check proved; a provider that names no right leaves it unchecked.
_RIGHTS = {"writable": msg("Schreibrecht geprüft"), "unchecked": msg("Schreibrecht ungeprüft")}


def account_rows(accounts: tuple[AccountInfo, ...], runtime: dict[str, Any], zone: ZoneInfo) -> list[tuple[str, str]]:
    rows = []
    for account in accounts:
        observed = runtime.get("accounts", {}).get(account.key, {})
        folder_failed = any(account.key == f'imap:{error["mailbox"]}' for error in runtime.get("imap_errors", []))
        if account.pending_restart:
            status = tr("Neustart erforderlich ({p0})", p0=f"{('aktiv' if account.enabled else account.inactive)}")
        elif not account.enabled:
            status = account.inactive
        elif folder_failed or observed.get("status") == "failed":
            status = msg("Fehler beim letzten Verbindungsversuch")
            if observed.get("cause") in ACCESS_CAUSES:
                status = f"{tr(status)}: {tr(ACCESS_CAUSES[observed['cause']])}"
        elif observed.get("status") == "ready":
            when = format_datetime_local(datetime.fromisoformat(observed["checked_at"]), zone)
            status = msg("zuletzt erfolgreich ") + when
            if observed.get("rights") in _RIGHTS:
                status = status + " · " + _RIGHTS[observed["rights"]]
        else:
            status = msg("noch nicht geprüft (seit Dienststart kein belegter Kontakt)")
        rows.append((account.label, status))
    return rows
