"""A verified OAuth access whose selected folders still need attention; no provider calls are made."""
from typing import NoReturn

from ..external.contracts import ExternalUnavailable


class PendingMailboxReader:
    def __init__(self, account: str) -> None:
        self.account_id, self.last_uidvalidity = account, None

    def check_access(self, *args: object, **kwargs: object) -> NoReturn:
        raise ExternalUnavailable("Angemeldet – bitte Postfachordner auswählen")

    discover_since = check_access
    fetch_uid = check_access
    list_folders = check_access
    fetch_since = check_access
    determine_start_uid = check_access

    def close(self) -> None:
        pass
