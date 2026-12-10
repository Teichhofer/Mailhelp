"""Composition and minute scheduler for the optional 2.0 services."""

from __future__ import annotations

import imaplib
from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager, contextmanager
from functools import partial
from threading import Event, Thread
from typing import TYPE_CHECKING, Any

from ..activity.llm import ActivityAnalyzer
from ..activity.runner import ActivityRunner, available_report_folders, default_report_folders
from ..activity.service import ActivityService
from ..activity.store import ActivityReportStore
from ..config import MailboxSettings, Secrets, Settings
from ..mailbox.imap import ImapReader, mailbox_account_id, reader_arguments
from ..mailbox.mailbox_briefing import configure
from ..mailbox.mailbox_settings import effective_settings
from ..notifications.briefing import DailyBriefingService
from ..notifications.briefing_drafts import BriefingDraftService
from ..notifications.briefing_scheduler import BriefingScheduler
from ..notifications.drafts import DraftService, DraftTarget
from ..notifications.webpush import PushService
from ..reports.source import ReportReader

ACTIVITY_PROMPTS = {"activity_relevance", "activity_events"}
if TYPE_CHECKING:
    from ..notifications.notification_runtime import NotificationRuntime


@contextmanager
def _reader(settings: Settings, secrets: Secrets, mailbox: MailboxSettings) -> Iterator[ImapReader]:
    """One IMAP session of *mailbox*; closed again on every exit."""
    address, options = reader_arguments(mailbox, secrets.imap_credentials(mailbox.id), settings.hosted_auth)
    reader = ImapReader(*address, settings.timeouts.imap.timeout_seconds, **options)
    try:
        yield reader
    finally:
        reader.close()


def _draft_targets(settings: Settings, secrets: Secrets) -> dict[str, DraftTarget]:
    """Drafts go to the mailbox the mail came from, keyed by its account id (3.1)."""
    def target(mailbox: MailboxSettings) -> DraftTarget:
        @contextmanager
        def connection() -> Iterator[imaplib.IMAP4]:
            with _reader(settings, secrets, mailbox) as reader:
                yield reader.connection
        return DraftTarget(connection, secrets.imap_credentials(mailbox.id).username, mailbox.drafts_folder)
    return {mailbox_account_id(mailbox, secrets.imap_credentials(mailbox.id)): target(mailbox)
            for mailbox in settings.imap.enabled_mailboxes()}


class ExperienceRuntime:
    thread: Thread | None
    mailbox_numbers: dict[str, int]

    # app and components are the assembled application and web components; lower layers do not know their classes.
    def __init__(self, app: Any, components: Any, secrets: Secrets) -> None:
        self.app, self.site = app, components.site
        self.secrets = secrets
        self.notifications: NotificationRuntime | None = None
        self.stop_event, self.thread = Event(), None
        settings = app.settings
        self.site.pdf_reports.service.sources = self.pdf_sources
        feature = self.site.experience
        if settings.push.enabled:
            feature.push = PushService(app.store, components.auth, settings.push.subject, logger=app.logger)
        # Drafts are generated only on request in the web interface; without the
        # draft_reply prompt (prompts.yaml of an earlier release) they stay off.

        self.draft_targets: dict[str, DraftTarget] | None = None
        if (
            any(effective_settings(settings, box.id).smart_reply for box in settings.imap.enabled_mailboxes())
            and "draft_reply" in app.analyzer.prompts.prompts
        ):
            self.mailbox_numbers = {mailbox_account_id(box, secrets.imap_credentials(box.id)): box.id
                                    for box in settings.imap.enabled_mailboxes()}
            targets = self.draft_targets = _draft_targets(settings, secrets)
            first = next(iter(targets.values()))
            feature.drafts = DraftService(app.store, components.auth.active, first.connection, first.sender,
                first.folder, settings.test_mode, app.analyzer, lambda: app.settings.personal_info,
                targets=self.draft_target, mailbox_policy=self.draft_policy)
            # 4.8: automatic drafts per mailbox (auto_draft, off by default); read per mail.
            feature.drafts.auto_policy = self.auto_draft_policy
            orchestrator = getattr(app, "orchestrator", None)
            if orchestrator is not None:  # a web-only runtime processes no mail
                orchestrator.drafts = feature.drafts
        self.activity = None
        # Activity reports only read the mailbox; without both prompts they stay off.
        if settings.activity_report.enabled and ACTIVITY_PROMPTS <= set(app.analyzer.prompts.prompts):
            def open_reader(mailbox: int) -> AbstractContextManager[ImapReader]:
                configured = app.settings.imap.mailbox(mailbox)
                if configured is None or not configured.enabled:
                    raise LookupError("Postfach des Berichts ist nicht mehr eingerichtet")
                return _reader(app.settings, secrets, configured)
            service = ActivityService(ActivityReportStore(app.store))
            service.active = components.auth.active
            service.blocked_senders = lambda: (
                list(self.site.archive.configuration.blocked_senders().addresses),
                list(self.site.archive.configuration.blocked_senders().domains))
            service.mailbox_senders = lambda number: self.site.archive.configuration.blocked_senders()
            self.activity = ActivityRunner(
                service,
                ActivityAnalyzer(
                    app.analyzer,
                    lambda: app.settings.personal_info,
                    mailbox_personal_info=lambda number: effective_settings(app.settings, number).personal_info,
                ),
                open_reader,
                settings,
                app.logger,
                llm_calls_per_minute=lambda: app.settings.limits.llm_calls_per_minute,
            )
            pages = self.site.activity
            pages.service = service
            pages.mailboxes = lambda: [(item.id, item.label) for item in app.settings.imap.enabled_mailboxes()]
            def suggested(mailbox: int) -> list[str]:
                configured = app.settings.imap.mailbox(mailbox)
                if configured.activity_report_folder is not None:
                    return [configured.activity_report_folder]
                return default_report_folders(lambda: open_reader(mailbox), configured.folders)
            pages.suggest_folders = suggested
            pages.available_folders = lambda mailbox: available_report_folders(lambda: open_reader(mailbox))
            pages.with_unscheduled = settings.activity_report.export_mails_without_events
        channels: dict[str, Callable[[str], object]] = {"local": lambda _text: None}
        if settings.telegram.enabled:
            channels["telegram"] = lambda text: app.telegram.send(settings.telegram.chat_id, text)
        if feature.push is not None:
            channels["push"] = lambda _text: feature.push.notify("daily_briefing")
        self.briefing = DailyBriefingService(app.store, settings.daily_briefing, settings.timezone,
            app.calendar, app.todoist, self.site.views, channels)
        configure(app, self.briefing, self.site.views)
        self.briefing_drafts = BriefingDraftService(app.store, lambda: app.settings, self.site.views,
                                                   self.briefing_target, self.site.link_base)
        self.mailbox_briefings = BriefingScheduler(app.store, lambda: app.settings, self.briefing_drafts.deliver,
            report=lambda identity, status: app.logger.event("INFO", "briefings", "run_finished",
                                                             run_id=identity, status=status))

    def briefing_target(self, number: int) -> tuple[str, DraftTarget] | None:
        mailbox = self.app.settings.imap.mailbox(number)
        if mailbox is None or not mailbox.enabled:
            return None
        credentials = self.secrets.imap_credentials(number)
        @contextmanager
        def connection() -> Iterator[imaplib.IMAP4]:
            with _reader(self.app.settings, self.secrets, mailbox) as reader:
                yield reader.connection
        folder = self.app.settings.drafts.folder or mailbox.drafts_folder
        return (mailbox_account_id(mailbox, credentials), DraftTarget(connection, credentials.username, folder))

    def add_mailboxes(self, settings: Settings, secrets: Secrets) -> None:
        """Mailboxes activated while running (3.5): reply drafts and the mailbox filter include them."""
        if self.draft_targets is not None:
            self.mailbox_numbers.update({mailbox_account_id(box, secrets.imap_credentials(box.id)): box.id
                                         for box in settings.imap.enabled_mailboxes()})
            self.draft_targets.update(_draft_targets(settings, secrets))
        if len(self.app.sources) > 1:
            labels = {source.account_id: (source.mailbox.id, source.mailbox.label) for source in self.app.sources}
            self.site.views.mailboxes = self.site.archive.queries.mailboxes = labels

    def draft_target(self, account: str) -> DraftTarget | None:
        """Resolve the current folder only when saving; live overrides never move old drafts."""
        number = self.mailbox_numbers.get(account)
        mailbox = self.app.settings.imap.mailbox(number) if number is not None else None
        if mailbox is None or not mailbox.enabled or self.draft_targets is None:
            return None
        target = self.draft_targets[account]
        return target._replace(folder=self.app.settings.drafts.folder or mailbox.drafts_folder)

    def draft_policy(self, account: str) -> tuple[bool, str]:
        number = self.mailbox_numbers.get(account)
        if number is None:
            # Mail of no configured IMAP mailbox (IServ letters) has no account to reply from.
            return False, ""
        cfg = effective_settings(self.app.settings, number)
        return cfg.smart_reply and cfg.drafts.enabled, cfg.personal_info

    def auto_draft_policy(self, account: str) -> bool:
        """4.8: drafts without a click need smart_reply and auto_draft of the mail's mailbox."""
        number = self.mailbox_numbers.get(account)
        if number is None:
            return False
        cfg = effective_settings(self.app.settings, number)
        return cfg.smart_reply and cfg.drafts.enabled and cfg.auto_draft

    def _section(self, name: str, step: Callable[[], object]) -> None:
        """Push and briefing fail independently of each other."""
        try:
            step()
        except Exception as exc:
            self.app.logger.event("WARNING", "experience", f"{name}_failed", error_class=type(exc).__name__)

    def pdf_sources(self) -> list[tuple[str, Callable[[], AbstractContextManager[ReportReader]]]]:
        return [(box.label, partial(_reader, self.app.settings, self.secrets, box))
                for box in self.app.settings.imap.enabled_mailboxes()]

    def _push(self) -> None:
        overview = self.site.views.overview()
        identities = sorted([f"{v.mail_id}:{v.proposal_id}:{v.version}" for v in overview.open]
                            + [f"{v.mail_id}:relevance:{v.version}" for v in overview.relevance])
        previous = self.app.store.load("push-decisions", [])
        self.app.store.save("push-decisions", identities)
        if set(identities) - set(previous):
            self.site.experience.push.notify()

    def tick(self) -> None:
        self.site.pdf_reports.service.settings = self.app.settings.web.pdf_reports
        self._section("pdf_cleanup", self.site.pdf_reports.service.cleanup)
        feature = self.site.experience
        self._section("mailbox_briefings", self.mailbox_briefings.tick)
        if self.notifications is not None:
            self._section("notifications", self.notifications.tick)
        elif feature.push is not None:
            self._section("push", self._push)
        self.briefing.settings = self.app.settings.daily_briefing
        if self.activity is not None:
            # Limits changed in the settings apply to the next mail of a running report.
            self.activity.settings = self.app.settings
            self.site.activity.with_unscheduled = self.app.settings.activity_report.export_mails_without_events
        if self.notifications is None:
            self._section("briefing", self.briefing.tick)

    def run(self) -> None:
        while not self.stop_event.is_set():
            try:
                self.tick()
            except Exception as exc:
                self.app.logger.event("WARNING", "experience", "background_failed",
                                      error_class=type(exc).__name__)
            self.stop_event.wait(5)

    def start(self) -> None:
        if self.activity is not None:
            self.activity.start()
        self.thread = Thread(target=self.run, name="mailhelp-experience", daemon=True)
        self.thread.start()

    def stop(self) -> None:
        self.stop_event.set()
        if self.activity is not None:
            self.activity.stop()
        if self.thread is not None:
            self.thread.join(timeout=15)

    def wait_stopped(self) -> None:
        """A generation replacement must wait for readers using its old model client."""
        if self.activity is not None and self.activity.thread is not None:
            self.activity.thread.join()
        if self.thread is not None:
            self.thread.join()
