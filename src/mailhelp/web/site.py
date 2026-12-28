"""Mailhelp pages and actions on top of the checked router.

Authentication and CSRF are enforced here for every page except the login
flow, ``/health`` and static files.  Review state is only read through the
read models; changes are submitted to the command inbox and executed by the
main thread.
"""

from __future__ import annotations

import hashlib
import json
import secrets
from collections.abc import Callable
from dataclasses import astuple, replace
from decimal import Decimal
from typing import TYPE_CHECKING, Any, Protocol
from urllib.parse import parse_qs
from zoneinfo import ZoneInfo

from .. import __version__
from ..config import Settings, WebSettings, read_yaml
from ..domain.personal_view import ProfileView
from ..i18n import current, msg, tr
from ..processing.instructions import Instructions
from ..review.inbox import CommandInbox
from ..review.views import Overview, ReviewViews, SystemStatus
from ..runtime import update_check, watchdog
from ..runtime.diagnostics import DiagnosticResult
from ..support import connection_health
from . import gap_report, home_cards, personal_view
from .activity_site import ActivitySite
from .app import WebApp
from .archive_questions_site import ArchiveQuestionsSite
from .archive_site import ArchiveSite
from .auth import WebAuth, WebSession
from .banners import PAGE_BANNERS, SystemBanner
from .calendar_day_site import CalendarDaySite
from .calendar_site import CalendarSite
from .case_site import CaseSite
from .command_site import CommandSite
from .connection_state import ConnectionStates
from .connections_site import ConnectionsSite
from .context_site import ContextSite
from .documents import Documents
from .event_context_site import EventContextSite
from .experience import ExperienceSite
from .follow_up_site import FollowUpSite
from .global_search import GlobalSearch
from .http import Request, Response
from .inline_edit import InlineEditing
from .instructions_site import InstructionsSite
from .invitation_site import InvitationSite
from .iserv_site import IServSite
from .learned_rules_site import LearnedRulesSite
from .learning_overview import LearningOverviewSite
from .login_site import PAIR_COOKIE, SESSION_COOKIE, LoginSite
from .mail_threads import MailThreads
from .mailbox_add_site import MailboxAddSite
from .mailbox_site import MailboxSite
from .pages import (
    CUSTOMER_VIEW,
    HELP_BUTTON,
    HELP_WINDOW,
    OPEN_DECISIONS,
    PAGE_REVISION,
    error_page,
    shows_help_button,
)
from .pdf_report_site import PdfReportSite
from .permissions import customer_may
from .privacy_site import PrivacySite
from .problem_banners import ProblemFacts, digest, problem_banners
from .problem_site import ProblemSite
from .project_site import ProjectSite
from .proposal_evaluation_site import ProposalEvaluationSite
from .reconciliation_site import ReconciliationSite
from .review_site import ReviewSite
from .rule_learning_site import RuleLearningSite
from .secrets_site import SecretsSite
from .sender_site import SenderSite
from .series_site import SeriesSite
from .setup_site import SetupSite
from .site_registry import WebSiteOptions, register_core_routes
from .status_accounts import AccountInfo, account_rows, configured_accounts
from .status_details import StatusDetails
from .status_pages import ServiceInfo, status_page
from .task_steps_site import TaskStepsSite
from .usage_site import UsageSite
from .view_site import ViewSite
from .week_overview import WeekSite

FORM_TYPE = "application/x-www-form-urlencoded"
class EventLogger(Protocol):
    def event(self, level: str, module: str, event: str, **fields: object) -> None: ...


Handler = Callable[..., Response]
if TYPE_CHECKING:
    from ..notifications.notification_runtime import NotificationRuntime
    from .reanalysis_site import ReanalysisSite


class MailhelpSite:
    """Register the Mailhelp routes on a :class:`WebApp`."""

    def __init__(self, app: WebApp, auth: WebAuth, settings: WebSettings,
                 configured_timezone: str, logger: EventLogger, views: ReviewViews,
                 commands: CommandInbox, *, options: WebSiteOptions | None = None,
                 **kwargs: Any) -> None:
        opt = options or WebSiteOptions(**kwargs)
        self.app, self.auth, self.settings = app, auth, settings
        self.views, self.commands = views, commands
        self.lifecycle = opt.lifecycle
        self.link_base = opt.link_base or (lambda: f"http://127.0.0.1:{settings.port}")
        self.llm_calls_per_minute, self.clock = opt.llm_calls_per_minute, opt.clock
        self.settle_seconds: float | None = None
        # 8.8.5: which of the customer's areas this instance offers; the demo leaves some out.
        self.offered: Callable[[str], bool] | None = None
        self.started_at = opt.clock()
        # 9.10.5: revisions of different processes are never compared; a restart starts a new epoch.
        self.epoch = secrets.token_hex(4)
        self.configured_timezone, self.logger = configured_timezone, logger
        self.local_hosts = {f"127.0.0.1:{settings.port}", f"localhost:{settings.port}"}
        self.login_pages = LoginSite(self)
        self.invitations = InvitationSite(self)
        self.command_site = CommandSite(self)
        self.review = ReviewSite(self)
        self.series = SeriesSite(self)
        register_core_routes(self)
        self.problems = ProblemSite(self)
        self.archive = ArchiveSite(self, opt.configuration, opt.metrics, opt.lifecycle, opt.models)
        self.senders = SenderSite(self)
        self.experience = ExperienceSite(self)
        self.activity = ActivitySite(self)
        self.pdf_reports = PdfReportSite(self)
        self.pdf_reports.service.settings = settings.pdf_reports
        self.setup_page = SetupSite(self)
        self.mailbox_page = MailboxSite(self)
        # 9.10.1: all connections on one page
        self.connections_page = ConnectionsSite(self)
        self.global_search = GlobalSearch(self)
        self.documents = Documents(self)
        # 9.11.5: questions about the own archive, separate from the product help
        self.archive_questions = ArchiveQuestionsSite(self)
        self.inline_editing = InlineEditing(self)
        self.calendar_day = CalendarDaySite(self)
        self.task_steps = TaskStepsSite(self)
        # 10.2.0: follow-ups with lead times and escalation stages (Planung 10.2, AP 22)
        self.follow_ups = FollowUpSite(self)
        self.week = WeekSite(self)
        # 10.6.2: any week of the bound calendars with the stored proposals (Planung 10.6, AP 42)
        self.calendar = CalendarSite(self)
        self.mail_threads = MailThreads(self)
        # 10.6.5: mails, open points and documents of one calendar entry (Planung 10.6, AP 45)
        self.event_context = EventContextSite(self)
        # 10.4.0: cases of mails, tasks, events and proposals (Planung 10.4, AP 19)
        self.cases = CaseSite(self)
        self.projects = ProjectSite(self)
        # 10.5.2: personal context knowledge (Planung 10.5, AP 30)
        self.context = ContextSite(self)
        # 10.7.0: the personal view of each profile (Planung 10.7)
        self.personal = ViewSite(self)
        self.home_cards = home_cards.HomeCards(self)
        # 9.11.3: personal instructions to the AI, versioned per mailbox
        self.instructions_page = InstructionsSite(self, Instructions(views.store))
        self.mailbox_add = MailboxAddSite(self)
        self.iserv_page = IServSite(self)
        self.secrets_page = SecretsSite(self)
        self.reconciliation_page = ReconciliationSite(self)
        self.rule_learning = RuleLearningSite(self)
        self.learning_overview = LearningOverviewSite(self)
        self.learned_rules = LearnedRulesSite(self)
        self.proposal_evaluation = ProposalEvaluationSite(self)
        self.status_details = StatusDetails(self)
        self.usage = UsageSite(self)
        self.privacy = PrivacySite(self)
        # 8.7.4: the operator's price assumption for learning runs in points (operator.yaml).
        self.learning_price: Decimal | None = None
        self.notification_runtime: NotificationRuntime | None = None
        # 5.1.5: set by the runtime when re-analysis is available (web.reanalysis_site).
        self.reanalysis_page: ReanalysisSite | None = None
        self.commands.changed = self.refresh_overview
        self._overview_revision = -1
        self.refresh_overview()

    def refresh_overview(self, *, force: bool = False) -> None:
        """The operator publishes a complete read model before publishing results."""
        if force or self._overview_revision != self.views.store.revision:
            overview = self.views.overview()
            empty = self.experience.inbox_zero() if not overview.open and not overview.relevance else None
            self._overview = overview
            self._empty = empty
            self._overview_locale = current()
            self._overview_revision = self.views.store.revision

    def overview(self) -> Overview:
        """The published overview; a reader of another language gets the same state in their words (7.5.4)."""
        if current() != self._overview_locale:
            return self.views.overview()
        return self._overview

    def empty_state(self) -> str | None:
        """The inbox-zero content of the published overview, in the reader's language."""
        if current() == self._overview_locale:
            return self._empty
        overview = self.overview()
        return self.experience.inbox_zero() if not overview.open and not overview.relevance else None

    # --- helpers ------------------------------------------------------------------

    def _form(self, request: Request) -> dict[str, str] | Response:
        content_type = (request.header("content-type") or "").split(";")[0].strip().lower()
        if content_type != FORM_TYPE:
            return Response.text(415, msg("Nur Formulardaten werden angenommen."))
        try:
            # 8.5: a settings section sends all its values (the timeouts table alone has 40).
            return request.form(max_num_fields=200 if request.path in {"/themen/lernen", "/lernen/entscheidungen"} else
                                120 if request.path.startswith("/serie/")
                                or request.path in {"/einstellungen/speichern", "/einstellungen/allgemein"}
                                # 9.12.3: text and source of up to 20 steps, the new one and the main task.
                                else 60 if request.path.endswith("/teilschritte")
                                else 20)
        except (UnicodeDecodeError, ValueError):
            return Response.text(400, msg("Ungültige Formulardaten."))

    @staticmethod
    def _forbidden() -> Response:
        return Response.html(403, error_page(
            tr("Sicherheitsprüfung fehlgeschlagen"),
            tr("Die Anfrage konnte nicht bestätigt werden. Bitte die Seite neu laden und erneut versuchen.")))

    @staticmethod
    def _operator_only(request: Request) -> Response:
        if request.wants_json() or request.path.startswith("/api/"):
            return Response.json(403, {"code": "operator_only"})
        return Response.html(403, error_page(
            tr("Nur für den Betreiber"),
            tr("Diese Funktion verwaltet der Betreiber deiner Mailhelp-Instanz.")))

    def banners(self, session: WebSession | None = None, back: str = "") -> tuple[SystemBanner, ...]:
        """8.8.3: notices for every page of this request; the frame drops links the session may not open.

        9.8.9: every problem that needs attention, not only a pending restart (``problem_banners``).
        9.10.2: *back* is the page the notices are shown on, the way back from the page that repairs them.
        """
        operator = session is None or self.auth.is_operator(session)
        return problem_banners(self.problem_facts(), self.configured_timezone, operator=operator, back=back)

    def problem_facts(self) -> ProblemFacts:
        """From stored status, the latest access check and the published overview only; no provider call."""
        configuration = getattr(self.archive, "configuration", None)
        metrics = self.archive.metrics
        overview = self.overview()
        restart = (self.lifecycle is not None and self.lifecycle.state == "running" and configuration is not None
                   and configuration.restart_pending())
        quarantine = self.commands.incoming.directory / "quarantine"
        return ProblemFacts(
            connections=connection_health.current(self.views.store),
            access=metrics.access_problems() if metrics is not None else (),
            imap_errors=tuple((metrics.runtime() if metrics is not None else {}).get("imap_errors", ())),
            failed_mails=overview.failed, damaged=overview.damaged,
            quarantined=sum(1 for _ in quarantine.glob("*.invalid")),
            push_warnings=self.experience.push_page.warnings(), restart_pending=restart,
            hosted=configuration is not None and configuration.active.hosted_auth.enabled,
            mailbox_auth=({box.id: box.auth_method for box in configuration.active.imap.configured_mailboxes()}
                          if configuration is not None else {}),
            expiring=connection_health.expiring(self.views.store, self.clock()),
            stalls=watchdog.recent(self.views.store, self.clock()),
            update_check=update_check.latest(self.views.store),
            failure_group=self._failure_group(overview.failed))

    def _failure_group(self, failed: int) -> str:
        """9.10.2: the group all failed mails share, so the notice opens exactly those mails."""
        if not failed:
            return ""
        groups = self.archive.queries.failure_groups()
        return groups[0]["id"] if len(groups) == 1 else ""

    def connection_states(self, accounts: tuple[AccountInfo, ...] | None = None) -> ConnectionStates:
        """9.10.0: the evidence every page uses for the state of a connection; no provider call."""
        metrics = self.archive.metrics
        runtime = metrics.runtime() if metrics is not None else {}
        setup = getattr(self.setup_page, "runtime", None)
        checks: dict[str, DiagnosticResult] = {}
        if setup is not None:
            fingerprint = setup.setup.fingerprint()
            # A check of an older configuration proves nothing about the current one (as on /diagnose).
            checks = {name: result if result.checked_at is None or result.config_revision == fingerprint
                      else DiagnosticResult(status="unchecked", code="configuration")
                      for name, result in setup.diagnostics.state().results.items()}
        shown = self.status_accounts() if accounts is None else accounts
        return ConnectionStates(
            observed=runtime.get("accounts", {}),
            failed_mailboxes=frozenset(f'imap:{error["mailbox"]}' for error in runtime.get("imap_errors", [])),
            problems=connection_health.current(self.views.store),
            access=metrics.access_problems() if metrics is not None else (),
            checks=checks, keys=tuple(account.key for account in shown if account.enabled))

    def setup_return(self, session: WebSession, path: str) -> str:
        """8.8.1: after an own connection step operators continue in the setup, customers on their targets.

        The setup is operator only; a customer approves the saved draft on the target profiles page.
        """
        return path if self.auth.is_operator(session) else "/einstellungen/zielprofile"

    def signed_in(self, handler: Handler) -> Handler:
        """Require a live session; a POST also requires its CSRF token."""

        def guarded(request: Request, **arguments: str) -> Response:
            fast = request.path in {"/", "/offen", "/aktion", "/api/stand"} or request.path.startswith("/api/aktion/")
            authenticate = self.auth.authenticate_fast if fast else self.auth.authenticate
            session = authenticate(request.cookies().get(SESSION_COOKIE))
            if session is None:
                if request.path.startswith("/api/push/"):
                    return Response.json(401, {"code": "session_expired"})
                if request.wants_json():
                    return Response.json(401, {"error": msg("nicht angemeldet")})
                if request.method == "GET":
                    return Response.redirect("/anmelden")
                return self._forbidden()
            if not self.auth.is_operator(session) and not customer_may(request.method, request.path):
                # 8.7: deny by default; checked before any form is read or any draft is created.
                self.logger.event("WARNING", "web", "customer_route_refused", method=request.method)
                return self._operator_only(request)
            if request.method == "POST":
                if (self.lifecycle is not None and self.lifecycle.state != "running"
                        and request.path not in {"/einstellungen/beenden", "/einstellungen/neustarten"}):
                    return self._reply(request, 503, tr("Mailhelp wird beendet; keine neuen Aktionen möglich."))
                form = self._form(request)
                if isinstance(form, Response):
                    return form
                if not self.auth.csrf_valid(session.id, form.get("csrf")):
                    self.logger.event("WARNING", "web", "csrf_rejected", path=request.path)
                    if request.path.startswith("/api/push/"):
                        return Response.json(403, {"code": "csrf_rejected"})
                    return self._forbidden()
                return self._counted(handler, request, session, form, **arguments)
            return self._counted(handler, request, session, **arguments)

        return guarded

    def _counted(self, handler: Handler, request: Request, *values: object, **arguments: str) -> Response:
        """The navigation shows the open decisions of the published overview (5.0.1).

        Settings pages also show the floating help chat button (5.3.12).
        """
        overview = self.overview()
        token = OPEN_DECISIONS.set(len(overview.open) + len(overview.relevance))
        revision = PAGE_REVISION.set(self.revision())
        # 8.8.5: no help chat where the instance does not offer it (the demo)
        helps = shows_help_button(request.path) and (self.offered is None or self.offered("/hilfe"))
        button = HELP_BUTTON.set(helps)
        session = values[0]
        customer = CUSTOMER_VIEW.set(isinstance(session, WebSession) and not self.auth.is_operator(session))
        # 9.8.9: computed only when a page is rendered; JSON answers and actions skip it.
        banners = PAGE_BANNERS.set(lambda: self.banners(session if isinstance(session, WebSession) else None,
                                                        request.path))
        view = personal_view.VIEW.set(lambda: self.personal.view(session) if isinstance(session, WebSession)
                                      else ProfileView())
        window = HELP_WINDOW.set((lambda: self.archive.help.window.frame(
            session, request.path, request.query))
            if helps and isinstance(session, WebSession) else None)
        try:
            return handler(request, *values, **arguments)
        finally:
            HELP_BUTTON.reset(button)
            HELP_WINDOW.reset(window)
            personal_view.VIEW.reset(view)
            CUSTOMER_VIEW.reset(customer)
            PAGE_BANNERS.reset(banners)
            OPEN_DECISIONS.reset(token)
            PAGE_REVISION.reset(revision)

    # --- pairing ------------------------------------------------------------------

    # --- sessions -----------------------------------------------------------------

    def status(self, request: Request, session: WebSession) -> Response:
        overview = self.views.overview()
        now = self.clock()
        info = ServiceInfo(
            version=__version__, test_mode=self.views.test_mode, started_at=self.started_at, now=now,
            address=self.link_base(), devices=len(self.auth.sessions()),
            llm_calls_per_minute=self.llm_calls_per_minute, commands=self.commands.counts(),
            command_latencies=self.commands.latencies(), acceptance_latencies=self.commands.acceptance_latencies(),
            push_warnings=self.experience.push_page.warnings())
        system = self.views.system(now)
        metrics = self.archive.metrics
        runtime = metrics.runtime() if metrics is not None else None
        accounts = self.status_accounts()
        monthly = None
        if metrics is not None:
            monthly = metrics.month_cost(now, self.configured_timezone)
        info = replace(
            info,
            runtime=runtime,
            monthly_cost=monthly,
            delivery_errors=sum(row["reference"].startswith("outage:") and row["status"] in {"uncertain", "failed"}
                                for row in self.views.store.peek("notification-queue", {}).get("entries", {}).values()),
            inventory=gap_report.report(self.archive.configuration.active, self.views.store,
                                        self.configured_timezone)
            if self.archive.configuration else "",
            last_polls=tuple(
                (
                    account.label,
                    (runtime or {})
                    .get("accounts", {})
                    .get(account.key, {})
                    .get("checked_at", msg("Noch nicht geprüft")),
                )
                for account in accounts
                if account.key.startswith("imap:") and account.enabled
            ),
            services=tuple(metrics.expected_services()) if metrics is not None else (),
            accounts=tuple(account_rows(accounts, self.connection_states(accounts),
                                        ZoneInfo(self.configured_timezone))),
            fingerprint=self._status_fingerprint(overview, system, runtime, accounts),
        )
        return Response.html(200, status_page(overview.run, overview, self.configured_timezone, system, info))

    def status_accounts(self) -> tuple[AccountInfo, ...]:
        configuration = self.archive.configuration
        if configuration is None:
            return ()
        running = configured_accounts(configuration.active)
        try:
            saved = configured_accounts(Settings.model_validate(read_yaml(configuration.directory / "config.yaml")))
        except (OSError, ValueError):
            return running
        previous = {account.key: account for account in running}
        return tuple(replace(account, pending_restart=previous.get(account.key) != account) for account in saved)

    @staticmethod
    def _status_fingerprint(overview: Overview, system: SystemStatus, runtime: dict[str, Any] | None,
                            accounts: tuple[AccountInfo, ...] = ()) -> str:
        """Changes when anything the status page shows changes (contact times excluded)."""
        parts = [overview.fingerprint, overview.run.mailboxes, system.run_finished, system.run_total,
                 system.mails_failed,
                 system.mails_waiting_relevance, sorted(system.analysis.items()),
                 sorted((str(key), value) for key, value in system.proposals.items()), accounts]
        if runtime is not None:
            parts += [runtime["stage"], runtime.get("mail_id"), runtime.get("next_poll"),
                      runtime.get("imap_errors", []),
                      sorted((key, value["status"]) for key, value in runtime.get("accounts", {}).items())]
        return hashlib.sha256(json.dumps(parts, default=str).encode("utf-8")).hexdigest()[:16]

    @staticmethod
    def _reply(request: Request, status: int, message: str) -> Response:
        if request.wants_json():
            return Response.json(status, {"error": message})
        return Response.html(status, error_page(tr("Aktion nicht möglich"), message))

    def state(self, request: Request, session: WebSession) -> Response:
        """Fingerprint of the overview (or the status page); the page reloads when it changes.

        9.9.6: every answer also names the notices of the session (``notices``); ``seite=hinweise`` names
        only them, for pages without a refresh signal of their own.
        """
        report_id = parse_qs(request.query, max_num_fields=5).get("bericht")
        if report_id:
            return self.activity.state(report_id[0])
        page = parse_qs(request.query, max_num_fields=5).get("seite")
        # 9.10.5: read before the state, so an answer is never newer than the revision it names.
        revision = self.revision()
        notices = self.problem_digest(session)
        if page == ["hinweise"]:
            return Response.json(200, {"notices": notices, "revision": revision})
        if page in (["mails"], ["verbindungen"]):
            # 9.10.5: the mail list follows its mails; "verbindungen" is the name pages before 9.10.5 ask for.
            return Response.json(200, {"fingerprint": self.mails_fingerprint(session), "notices": notices,
                                       "revision": revision})
        if page == ["zugaenge"]:
            return Response.json(200, {"fingerprint": self.connections_fingerprint(session), "notices": notices,
                                       "revision": revision})
        overview = self.overview()
        if page == ["status"]:
            metrics = self.archive.metrics
            return Response.json(200, {"fingerprint": self._status_fingerprint(
                overview, self.views.system(self.clock()),
                metrics.runtime() if metrics is not None else None, self.status_accounts()), "notices": notices,
                "revision": revision})
        return Response.json(200, {"fingerprint": self.open_fingerprint(overview, session), "notices": notices,
                                   "revision": revision})

    def revision(self) -> str:
        """9.10.5: the state revision of this process; it only grows, so an older answer can be recognised."""
        return f"{self.epoch}.{self.views.store.revision}"

    def mails_fingerprint(self, session: WebSession) -> str:
        """9.10.5: changes when a mail, its analysis, history or proposal changes, or a notice changes."""
        return f"{self.epoch}.{self.views.store.archive_revision}-{self.problem_digest(session)}"

    def connections_fingerprint(self, session: WebSession) -> str:
        """9.10.5: changes when the state, last check or availability of a shown connection changes."""
        accounts = self.status_accounts()
        if not self.auth.is_operator(session):
            accounts = tuple(account for account in accounts if account.key != "telegram")
        states = self.connection_states(accounts)
        shown = [(account.key, account.enabled, *astuple(states.account(account.key))) for account in accounts]
        runtime = getattr(self.setup_page, "runtime", None)
        version = runtime.diagnostics.state().version if runtime is not None else None
        parts = [shown, version, self.problem_digest(session)]
        return hashlib.sha256(json.dumps(parts, default=str).encode("utf-8")).hexdigest()[:16]

    def problem_digest(self, session: WebSession) -> str:
        """9.8.9: changes when a notice of this session appears, changes its kind or disappears."""
        return digest(self.banners(session))

    def open_fingerprint(self, overview: Overview, session: WebSession, cards: str | None = None) -> str:
        """The open decisions or a card of this person (9.10.6, 10.7.2) change, or a notice (dis)appears."""
        if cards is None:
            cards = self.home_cards.build(home_cards.displayed(self.personal.view(session)), overview, session)[1]
        return f"{overview.fingerprint}-{cards}-{self.problem_digest(session)}"


__all__ = ["FORM_TYPE", "MailhelpSite", "PAIR_COOKIE", "SESSION_COOKIE"]
