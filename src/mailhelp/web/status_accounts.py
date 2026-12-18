"""Read-only account inventory and rendering from configuration and observed contacts."""

from dataclasses import dataclass
from zoneinfo import ZoneInfo

from ..config import Settings
from ..external.providers import CALENDAR_LABELS, TASK_LABELS
from ..formatting import format_datetime_local
from ..i18n import msg, stored, tr
from ..mailbox.mailbox_settings import active_profiles, profile_label, target_profiles
from .connection_state import CALENDAR_SERVICES, TASK_SERVICES, ConnectionStates, badge
from .pages import e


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
        ]
        if target.has_tasks:  # 9.10.4: a profile without a task service has no task connection
            accounts.append(AccountInfo(
                f"{TASK_SERVICES[target.task_provider]}:{number}",
                tr("Aufgaben · {p0} · {p1}", p0=label, p1=stored(TASK_LABELS[target.task_provider])),
                number in active,
                msg("nicht verwendet"),
                connection=target.model_dump_json(exclude={"id", "label"}),
            ))
    accounts.append(AccountInfo("telegram", "Telegram", settings.telegram.enabled))
    return tuple(accounts)


def account_rows(accounts: tuple[AccountInfo, ...], states: ConnectionStates, zone: ZoneInfo) -> list[tuple[str, str]]:
    """Label and HTML state of each account; 9.10.0: the state is the one every page shows (``connection_state``)."""
    rows = []
    for account in accounts:
        if account.pending_restart:
            status = e(tr("Neustart erforderlich ({p0})", p0=f"{('aktiv' if account.enabled else account.inactive)}"))
        elif not account.enabled:
            status = e(tr(account.inactive))
        else:
            state = states.account(account.key)
            when = ""
            if state.at is not None:
                stamp = tr("Stand: {when}", when=format_datetime_local(state.at, zone))
                when = f' <span class="meta">{e(stamp)}</span>'
            status = badge(state) + when
        rows.append((account.label, status))
    return rows
