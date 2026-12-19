"""Shared state of the archive, history, editing, settings and stop pages (Planung 3.3, pillar 2).

Each area has its own site class; this one holds what they share: the configuration
service, metrics, the stop handshake, the model overview, the archive queries and the
command queue.
"""

from __future__ import annotations

from typing import TYPE_CHECKING
from urllib.parse import parse_qs

from ..config.configuration import AdminCommand, ConfigurationService
from ..i18n import msg
from ..review.commands import ReviewCommand
from ..review.inbox import CommandConflict, CommandInboxFull
from ..review.queries import ArchiveQueries
from ..runtime.lifecycle import Lifecycle
from ..support.metrics import MetricsRecorder
from .failure_batch import FailureBatchSite
from .failure_selection import MAX_SELECTION, SELECTION_KEYS
from .help_site import HelpSite
from .history_site import HistorySite
from .http import Request, Response
from .mail_archive_site import MailArchiveSite
from .proposal_edit_site import ProposalEditSite
from .settings_site import SettingsSite
from .shutdown_site import ShutdownSite

if TYPE_CHECKING:
    from .site import MailhelpSite


class ArchiveSite:
    def __init__(self, site: MailhelpSite, configuration: ConfigurationService | None = None,
                 metrics: MetricsRecorder | None = None, lifecycle: Lifecycle | None = None,
                 models: list[tuple[str, str, str, str]] | None = None) -> None:
        self.site, self.configuration, self.metrics, self.lifecycle = site, configuration, metrics, lifecycle
        self.models = models or []
        self.queries = ArchiveQueries(site.views.store, site.configured_timezone)
        self.mail_archive = MailArchiveSite(self)
        self.failure_batch = FailureBatchSite(self)
        self.history = HistorySite(self)
        self.proposal_edit = ProposalEditSite(self)
        self.settings = SettingsSite(self)
        self.help = HelpSite(self.site)
        self.shutdown = ShutdownSite(self)

    def parameters(self, request: Request) -> dict[str, str]:
        values = parse_qs(request.query, max_num_fields=20)
        if any(len(value) != 1 for value in values.values()):
            raise ValueError("Doppelte Filter")
        return {key: value[0] for key, value in values.items()}

    @staticmethod
    def selection_parameters(request: Request) -> tuple[dict[str, str], list[str], bool]:
        """9.10.7: the filters, the marked failed mails and whether to mark the whole page.

        "Alle auf dieser Seite markieren" names its page (``markieren=<n>``); the other values of the
        selection form are set aside.
        """
        values = parse_qs(request.query, max_num_fields=MAX_SELECTION + 40)
        chosen = values.pop("mail", [])
        mark = values.pop("markieren", [])
        for key in SELECTION_KEYS:
            values.pop(key, None)
        if mark:
            values["page"] = mark
        if any(len(value) != 1 for value in values.values()):
            raise ValueError("Doppelte Filter")
        return {key: value[0] for key, value in values.items()}, chosen, bool(mark)

    def queue(self, request: Request, command: ReviewCommand | AdminCommand) -> Response:
        try:
            entry, _ = self.site.commands.submit(command)
        except (CommandConflict, CommandInboxFull):
            return self.site._reply(request, 409, msg("Bereits anders eingereicht oder Warteschlange voll."))
        return Response.redirect('/aktion/{p0}'.format(p0=f'{entry.id}'))
