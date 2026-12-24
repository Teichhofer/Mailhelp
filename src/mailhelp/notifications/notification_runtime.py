"""Bridge existing decision, briefing and result services to the shared queue."""
from __future__ import annotations

import hashlib
from datetime import UTC, datetime
from threading import Event, Thread
from types import SimpleNamespace
from typing import Any
from zoneinfo import ZoneInfo

from ..config import Settings
from ..config.notifications import Category, NotificationSettings, effective_profile
from ..domain.mail import MailState
from ..mailbox.mailbox_briefing import configure
from ..mailbox.mailbox_settings import effective_settings
from ..review import cases, projects
from ..review.commands import CommandSource, ReviewCommand
from ..review.inbox import COMMAND_INBOX, CommandInbox, CommandInboxState
from ..review.results import ReviewResult
from ..review.views import ProposalView, ReviewViews
from ..state_names import is_mail_state
from . import follow_ups, outages
from .briefing import DailyBriefingService
from .draft_preview import summary as draft_summary
from .draft_preview import visible as draft_visible
from .notifications import Delivery, NotificationService, QueueFull
from .push_events import PushDecisionEvents


class NotificationRuntime:
    # app and site are the assembled application and web site; lower layers do not know their classes.
    def __init__(self, app: Any, site: Any) -> None:
        self.app, self.site = app, site
        if app.dialog.commands is None:
            app.dialog.commands = CommandInbox(app.store)
            site.commands = app.dialog.commands
        app.dialog.review.completed = self.completed
        app.telegram.route_background = True

        self.push_events = PushDecisionEvents(app.store, lambda: datetime.now(UTC), self.decisions())
        self.stop_event = Event()
        self.thread: Thread | None = None
        self.queue = NotificationService(app.store, lambda: app.settings, self.destinations,
                                         self.relevant, self.send, logger=app.logger,
                                         settings_for_mailbox=self.settings_for_mailbox,
                                         eligible=self.push_eligible)
        self.briefing = DailyBriefingService(app.store, app.settings.daily_briefing, app.settings.timezone,
            app.calendar, app.todoist, site.views, {"local": lambda text: None})
        configure(app, self.briefing, site.views)
        self._migrate()
        self._migrate_mailboxes()
        app.dialog.outbox.background = self.background
        # Old queued references are transferred before the old outbox is drained.
        old = app.dialog.outbox.load()
        for entry in old.entries:
            if entry.status == "queued":
                try:
                    self.background(entry.model_dump())
                except QueueFull:
                    break
        old.entries = []
        app.store.save("telegram-outbox", old.model_dump(mode="json"))

    @classmethod
    def without_web(cls, app: Any) -> NotificationRuntime:
        site = SimpleNamespace(views=ReviewViews(app.store, app.settings.timezone, app.settings.test_mode),
                               commands=app.dialog.commands, experience=SimpleNamespace(push=None))
        return cls(app, site)

    def decisions(self) -> dict[tuple[str, int], Any]:
        overview = self.site.views.overview()
        return {(f"{row.mail_id}:{row.proposal_id}", row.version): row for row in overview.open} | {
            (f"{row.mail_id}:relevance", row.version): row for row in overview.relevance}

    def follow_ups(self) -> dict[str, tuple[follow_ups.FollowUpItem, follow_ups.Trigger]]:
        """10.2.0: the follow-up stages due now; empty while follow-ups are switched off."""
        settings = self.app.settings
        if not settings.follow_ups.enabled:
            return {}
        state = follow_ups.load(self.app.store)
        planned = follow_ups.plan(self.site.views.overview(), state, settings.follow_ups, ZoneInfo(settings.timezone))
        return follow_ups.due(planned, self.queue.clock())

    def _follow_ups(self) -> None:
        state = follow_ups.load(self.app.store)
        if state.mails or state.stages or state.done:
            with self.app.store.locked():
                follow_ups.prune(self.app.store, follow_ups.load(self.app.store),
                                 (name[5:] for name in self.app.store.names("mail-") if is_mail_state(name)))
        self._cases()
        for reference, (item, _trigger) in self.follow_ups().items():
            self.queue.enqueue("follow_ups", reference, mailbox_id=self.mailbox_of(item.mail_id))

    def _cases(self) -> None:
        """10.4.0: a case forgets members of mails that retention deleted; 10.4.1: a project forgets cases gone."""
        store = self.app.store
        if cases.load(store).cases:
            with store.locked():
                mails = (name[5:] for name in store.names("mail-") if is_mail_state(name))
                cases.prune(store, cases.load(store), mails)
        if projects.load(store).projects:
            with store.locked():
                projects.prune(store, projects.load(store), cases.load(store).cases)

    def settings_for_mailbox(self, number: int) -> Settings:
        return (effective_settings(self.app.settings, number) if self.app.settings.imap.mailbox(number) is not None
                else self.app.settings)

    def mailbox_of(self, reference: str) -> int:
        mail = self.app.store.peek_model("mail-" + reference.split(":", 1)[0], MailState)
        if mail is None:
            return 1
        return ((mail.proposal_policy or {}).get("mailbox_id")
                or self.app.orchestrator.mailbox_number(mail.imap.account_id))

    def _migrate_mailboxes(self) -> None:
        if self.app.store.load("notifications-mailboxes") is not None:
            return
        with self.app.store.locked():
            state = self.queue.state()
            self.app.store.save("notifications-mailboxes-backup", state.model_dump(mode="json"))
            for item in state.entries.values():
                if item.category == "decisions":
                    item.mailbox_id = self.mailbox_of(item.reference)
                elif item.category == "action_results":
                    entry = self.site.commands.get(item.reference)
                    if entry is not None and isinstance(entry.command, ReviewCommand):
                        item.mailbox_id = self.mailbox_of(entry.command.mail_id)
            self.app.store.save("notification-queue", state.model_dump(mode="json"))
            self.app.store.save("notifications-mailboxes", {"schema_version": 1})

    def destinations(self, category: Category, mailbox_id: int = 1) -> list[tuple[str, str]]:
        cfg = self.settings_for_mailbox(mailbox_id)
        channels = getattr(effective_profile(cfg).categories, category)
        result: list[tuple[str, str]] = []
        if "telegram" in channels and cfg.telegram.enabled:
            result.append(("telegram", ""))
        push = self.site.experience.push
        if "web_push" in channels and cfg.push.enabled and push is not None:
            result.extend(("web_push", device) for device in push.destinations())
        return result

    def push_eligible(self, category: str, reference: str, version: int, channel: str, device: str) -> bool:
        if channel != "web_push" or category != "decisions":
            return True
        return self.push_events.eligible(reference, version, self.site.experience.push, device)

    def relevant(self, item: Delivery) -> bool:
        if item.category == "decisions":
            return (item.reference, item.version) in self.decisions()
        if item.category == "daily_briefing":
            if ":" in item.reference:
                box = self.app.settings.imap.mailbox(item.mailbox_id)
                if box is None or not box.enabled or not box.daily_briefing:
                    return False
            now = self.queue.clock().astimezone(ZoneInfo(self.app.settings.timezone))
            return (
                self.app.settings.daily_briefing.enabled
                and item.reference.split(":", 1)[0] == now.date().isoformat()
                and (self.briefing.mailboxes is None or ":" in item.reference)
            )
        if item.category == "action_results":
            if item.reference.startswith("draft:"):
                draft = self.app.store.load("draft-" + item.reference.removeprefix("draft:"), {})
                return draft_visible(draft) and draft["version"] == item.version
            entry = self.site.commands.get(item.reference)
            return entry is not None and entry.result is not None
        if item.category == "follow_ups":
            return item.reference in self.follow_ups()
        health = self.app.store.load("service-health", {"errors": {}, "version": 0})
        if item.reference.startswith("outage:"):
            return item.reference in outages.due(self)
        if item.reference.startswith("service:"):
            return item.reference.removeprefix("service:") in health["errors"] and item.version == health["version"]
        return any(row.reference == item.reference for row in self.site.views.system(self.queue.clock()).errors)

    def send(self, items: list[Delivery], profile: NotificationSettings) -> None:
        first = items[0]
        if first.channel == "web_push":
            self.site.experience.push.deliver(first.device, first.category)
            return
        text = {"decisions": "Entscheidungen warten in Mailhelp. Öffne /offen oder die Weboberfläche.",
                "daily_briefing": "Der Tagesüberblick ist in Mailhelp verfügbar.",
                "action_results": "Ein Aktionsergebnis ist in Mailhelp verfügbar.",
                "system_errors": "Betriebsproblem in Mailhelp. Bitte Diagnose prüfen.",
                "follow_ups": "Eine Wiedervorlage ist in Mailhelp fällig. Öffne /wiedervorlage."}[first.category]
        if profile.telegram_content == "summary":
            if first.category == "daily_briefing":
                latest = self.app.store.load("briefing-latest", {})
                text = latest.get("sections", {}).get(str(first.mailbox_id), latest.get("text", text))
            elif first.category == "decisions":
                rows = self.decisions()
                text = "Entscheidungen in Mailhelp:\n" + "\n".join(
                    str(rows[(item.reference, item.version)].subject) for item in items)[:3500]
            elif first.category == "action_results":
                text = "\n".join(self._result_text(item) for item in items)[:3500]
            elif first.category == "follow_ups":
                due = self.follow_ups()
                text = "Wiedervorlage in Mailhelp:\n" + "\n".join(
                    due[item.reference][0].title for item in items if item.reference in due)[:3500]
        self.app.telegram.send(self.app.settings.telegram.chat_id, text)

    def _result_text(self, item: Delivery) -> str:
        if item.reference.startswith("draft:"):
            draft = self.app.store.load("draft-" + item.reference.removeprefix("draft:"), {})
            return draft_summary(draft)
        return self.site.commands.get(item.reference).result.message

    def background(self, reference: dict[str, Any]) -> str:
        kind = reference["kind"]
        if kind != "message":
            proposal = reference.get("proposal_id") or "relevance"
            self.enqueue_decision(f"{reference['mail_id']}:{proposal}", reference["version"])
        # Summary-only mail messages are visible in the authenticated mail view;
        # they never gain a second identity beside their decisions.
        return hashlib.sha256(str(reference).encode()).hexdigest()[:32]

    def completed(self, command: Any, result: ReviewResult) -> None:
        if isinstance(command, ReviewCommand) and command.source == CommandSource.TELEGRAM:
            self.site.commands.record_completed(command, result)

    def _migrate(self) -> None:
        if self.app.store.load("notifications-migration") is not None:
            return
        if self.app.store.load("notifications-backup") is None:
            markers = {}
            old = self.app.dialog.outbox.load()
            interrupted = {(entry.mail_id, entry.proposal_id, entry.version) for entry in old.entries
                           if entry.status == "sending"}
            previous = set(self.app.store.load("push-decisions", []))
            for (reference, version), row in self.decisions().items():
                statuses = {}
                if f"{reference}:{version}" in previous:
                    statuses["web_push"] = "sent"
                if isinstance(row, ProposalView):
                    proposal = self.app.dialog.repository.load_current(row.mail_id, row.proposal_id)
                    marker = self.app.dialog.repository.notification_status(proposal)
                    if (row.mail_id, row.proposal_id, row.version) in interrupted or marker == "sending":
                        statuses["telegram"] = "uncertain"
                    elif marker == "completed":
                        statuses["telegram"] = "sent"
                elif (row.mail_id, row.version) not in self.app.dialog.outbox.queued_relevance():
                    statuses["telegram"] = "uncertain"
                markers[f"{reference}:{version}"] = statuses
            self.app.store.save("notifications-backup", {
                "schema_version": 1, "decision_markers": markers,
                "push_decisions": self.app.store.load("push-decisions", []),
                "daily_briefing": self.app.store.load("daily-briefing", {}),
                "outbox": old.model_dump(mode="json", exclude={"entries": {
                    "__all__": {"text", "sender", "subject"}}}),
                "queue": self.app.store.load("notification-queue", None)})
        self.app.store.save("notifications-migration", {"schema_version": 1})
        commands = self.app.store.load_model(COMMAND_INBOX, CommandInboxState, CommandInboxState())
        self.app.store.save("notification-results", [entry.id for entry in commands.entries
                                                      if entry.result is not None])

    def tick(self) -> None:
        try:
            self._produce()
        except QueueFull:
            # Sources remain durable. Drain existing items before trying to add more.
            pass
        finally:
            self.queue.tick()

    def _produce(self) -> None:
        for reference, version in self.decisions():
            try:
                self.enqueue_decision(reference, version)
            except QueueFull:
                break
        self._draft_results()
        self._follow_ups()
        commands = self.app.store.load_model(COMMAND_INBOX, CommandInboxState, CommandInboxState())
        marked = set(self.app.store.load("notification-results", []))
        current = {entry.id for entry in commands.entries}
        for entry in commands.entries:
            if entry.id not in marked and entry.result is not None and isinstance(entry.command, ReviewCommand):
                exclude = ("telegram",) if entry.command.source == CommandSource.TELEGRAM else ()
                self.queue.enqueue("action_results", entry.id, exclude_channels=exclude,
                                   mailbox_id=self.mailbox_of(entry.command.mail_id))
                marked.add(entry.id)
        self.app.store.save("notification-results", sorted(marked & current))
        for row in self.site.views.system(self.queue.clock()).errors:
            self.queue.enqueue("system_errors", row.reference, mailbox_id=self.mailbox_of(row.mail_id))
        health = self.app.store.load("service-health", {"errors": {}, "version": 0})
        for reference, mailbox in outages.due(self).items():
            self.queue.enqueue("system_errors", reference, mailbox_id=mailbox)
        for name in health["errors"]:
            number = next((box.id for box in self.app.settings.imap.enabled_mailboxes()
                if name.rsplit(":", 1)[-1] == str(box.target_profile)), 1)
            self.queue.enqueue("system_errors", "service:" + name, health["version"], mailbox_id=number)
        self.briefing.settings = self.app.settings.daily_briefing
        self.briefing.zone = ZoneInfo(self.app.settings.timezone)
        previous = self.app.store.load("daily-briefing", {})
        self.briefing.tick()
        latest = self.app.store.load("briefing-latest")
        if latest is not None and self.app.settings.daily_briefing.enabled:
            if self.briefing.mailboxes is not None and "sections" not in latest:
                latest["text"] = self.briefing.build(self.queue.clock().astimezone(self.briefing.zone))
                latest["sections"] = self.briefing.sections
                self.app.store.save("briefing-latest", latest)
            if "sections" in latest:
                for number in latest["sections"]:
                    self.queue.enqueue("daily_briefing", f"{latest['day']}:{number}", mailbox_id=int(number))
            else:
                self.queue.enqueue("daily_briefing", latest["day"])
            # Existing 2.x markers survive an upgrade before today's briefing.
            if previous.get("day") == latest["day"]:
                state = self.queue.state()
                for item in state.entries.values():
                    old = "push" if item.channel == "web_push" else "telegram"
                    if (item.category == "daily_briefing" and item.reference.split(":", 1)[0] == latest["day"]
                            and item.status == "pending" and old in previous.get("channels", {})):
                        item.status = previous["channels"][old]
                self.app.store.save("notification-queue", state.model_dump(mode="json"))

    def _draft_results(self) -> None:
        for name in self.app.store.names("draft-"):
            draft = self.app.store.load(name, {})
            if draft_visible(draft):
                mail_id = name.removeprefix("draft-")
                self.queue.enqueue("action_results", "draft:" + mail_id, draft["version"],
                                   mailbox_id=self.mailbox_of(mail_id))

    def enqueue_decision(self, reference: str, version: int) -> None:
        self.push_events.observe(reference, version)
        try:
            self.queue.enqueue("decisions", reference, version, mailbox_id=self.mailbox_of(reference))
        finally:
            markers = self.app.store.load("notifications-backup", {}).get("decision_markers", {})
            statuses = markers.get(f"{reference}:{version}", {})
            with self.app.store.locked():
                state = self.queue.state()
                for item in state.entries.values():
                    if ((item.category, item.reference, item.version) == ("decisions", reference, version)
                            and item.status == "pending" and item.attempts == 0 and item.channel in statuses):
                        item.status = statuses[item.channel]
                self.app.store.save("notification-queue", state.model_dump(mode="json"))

    def run(self) -> None:
        while not self.stop_event.is_set():
            try:
                self.tick()
            except Exception as exc:
                self.app.logger.event("WARNING", "notifications", "background_failed",
                                      error_class=type(exc).__name__)
            self.stop_event.wait(5)

    def start(self) -> None:
        self.thread = Thread(target=self.run, name="mailhelp-notifications", daemon=True)
        self.thread.start()

    def stop(self) -> None:
        self.stop_event.set()
        if self.thread is not None:
            self.thread.join(timeout=15)
