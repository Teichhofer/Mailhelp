"""Web interface, worker and instance-mode wiring helpers for ``composition.py`` (Planung 9.1)."""
from __future__ import annotations

from contextlib import ExitStack
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ..config import PromptConfig, Secrets, Settings
from ..config.configuration import ConfigurationService, effective_models
from ..external.roles import writer_for
from ..helpdocs.chat import ChatSessions, HelpChat, redactor, secret_values
from ..llm.ollama import LocalLlm
from ..mailbox import sent_messages
from ..notifications.notification_runtime import NotificationRuntime
from ..persistence.storage import JsonStore
from ..processing import conversation
from ..processing.instructions import active_steps
from ..rule_learning.service import DecisionRuleLearning
from ..runtime import experience
from ..runtime.diagnostics import DiagnosticResult, error_code
from ..runtime.experience import ExperienceRuntime
from ..runtime.instance_mode import InstanceMode, load_instance_mode
from ..runtime.learning_worker import LearningWorker
from ..runtime.lifecycle import Lifecycle
from ..runtime.reanalysis_worker import ReanalysisWorker, mailbox_readers
from ..support.connection_health import used_connections
from ..web.calendar_day_site import bound_calendar, bound_reader
from ..web.factory import create_web
from ..web.learning_site import LearningSite
from ..web.reanalysis_site import ReanalysisSite
from ..web.reload_site import ReloadSite
from .application import Application
from .browser_accounts import attach_accounts
from .oauth_local_runtime import local_runtime
from .setup_runtime import SetupRuntime


class _FailedAccessAdapter:
    """Expose an adapter construction failure to the aggregated access check."""

    def __init__(self, error: Exception, mailbox_id: str = "0" * 24) -> None:
        self.error = error
        self.account_id, self.last_uidvalidity = mailbox_id, None

    def check_access(self, *_args: object) -> None:
        raise self.error

    def discover_since(self, *_args: object, **_kwargs: object) -> None:
        raise RuntimeError("IMAP nicht bereit; Zugang unter /diagnose prüfen und Mailhelp neu starten.")

    fetch_uid = discover_since
    list_folders = discover_since
    fetch_since = discover_since
    determine_start_uid = discover_since


def _web_components(application: Application, settings: Settings, secrets: Secrets) -> Any:
    """Web server, authentication and site, wired to the Telegram dialog."""
    store, logger, dialog = application.store, application.logger, application.dialog
    # build_application always creates the dialog and its command inbox before the web interface.
    assert dialog is not None and dialog.commands is not None
    telegram = application.telegram
    secret = secrets.mailhelp_web_secret
    if settings.telegram.enabled:
        def notify(text: str) -> None:
            telegram.send(settings.telegram.chat_id, text)
    else:
        # Standalone: pairing codes appear only in the console of the PC, never in a log file.
        def notify(text: str) -> None:
            print(text, flush=True)
    components = create_web(
        settings, secret.get_secret_value() if secret is not None else None, store,
        notify, logger, dialog.commands)
    if not settings.telegram.enabled:
        components.auth.channel = "console"
    dialog.review.web_authorizer = components.authorize
    dialog.web_logout = components.auth.revoke_all
    dialog.web_invite = components.invite
    application.web = components.server
    return components


def configured_accounts(application: Application) -> dict[str, tuple[int, str]]:
    """Every configured source with its mailbox; IServ letters belong to the mailbox of their account.

    Whatever is missing here counts as withdrawn: its mails, documents and proposals are no longer shown.
    """
    boxes = {source.mailbox.id: source.mailbox.label for source in application.sources}
    accounts = {source.account_id: (source.mailbox.id, source.mailbox.label) for source in application.sources}
    # Read on every call: reloading the IServ settings replaces the sources.
    letters = application.iserv.sources if application.iserv is not None else []
    return accounts | {source.reader.account_id: (source.account.mailbox, boxes.get(source.account.mailbox,
                                                                                    source.account.label))
                       for source in letters}


def _apply_instance_mode(application: Application, components: Any, mode: InstanceMode) -> None:
    """8.7: in customer mode sessions carry roles; Telegram is a customer channel."""
    if not mode.customer_mode:
        return
    revoked = components.auth.enter_customer_mode(mode.instance)
    components.site.learning_price = mode.learning_usd_per_million_tokens
    application.logger.event("INFO", "web", "customer_mode_active", instance=mode.instance,
                             revoked_sessions=revoked)
    assert application.dialog is not None
    application.dialog.web_logout = lambda: components.auth.revoke_all(customers_only=True)


def _attach_configuration(application: Application, components: Any, settings: Settings, base_directory: Path,
                          sender_store: JsonStore) -> ConfigurationService:
    """Confirmed configuration changes and the lifecycle of the running process."""
    store, logger, dialog = application.store, application.logger, application.dialog
    stop_event = application.stop_event
    assert dialog is not None
    configuration = ConfigurationService(base_directory, store, settings, components.authorize,
                                          application.request_settings, application.request_topics,
                                          senders=sender_store)
    application.configuration = configuration
    dialog.review.configuration = configuration
    lifecycle = Lifecycle(
        application.stop, components.authorize_operator,
        lambda state, process: logger.event("INFO", "lifecycle", state, process=process),
        authorize_restart=components.authorize)  # 8.8.3: customers restart, only the operator stops
    components.site.lifecycle = application.lifecycle = components.site.archive.lifecycle = lifecycle
    dialog.stop_requested = lambda: lifecycle.state != "running" or stop_event.is_set()
    components.site.archive.configuration = configuration
    return configuration


def _attach_views(application: Application, components: Any, configuration: ConfigurationService,
                  prompts: PromptConfig, jev_prompts: Any, local_llm: LocalLlm | None) -> None:
    """What the pages show: profiles, mailboxes, metrics and the models in use."""
    dialog, logger = application.dialog, application.logger
    assert dialog is not None
    components.site.views.profile_label = dialog.presenter.profile_of
    components.site.views.profile_available = dialog.presenter.profile_available
    components.site.views.reminder_setting = dialog.presenter.reminder_of
    # 10.3.3: a passage of a sent message only while its release is in force, checked on every view.
    components.site.views.sent_available = lambda source: source in sent_messages.shown(
        application.store, configuration.active)
    components.site.views.sent_scope = lambda: sent_messages.scope(configuration.active)
    components.site.views.removal_window_minutes = lambda: configuration.active.targets.removal_window_minutes
    components.site.views.removable = lambda proposal: getattr(
        writer_for(dialog.writers, proposal), "supports_remove", True)
    if len(application.sources) > 1:
        # Labels and the mailbox filter appear only with several mailboxes (3.1).
        labels = {source.account_id: (source.mailbox.id, source.mailbox.label) for source in application.sources}
        components.site.views.mailboxes = components.site.archive.queries.mailboxes = labels
    components.site.archive.metrics = logger.metrics
    components.site.privacy.accounts = lambda: configured_accounts(application)
    components.site.privacy.last_cleanup = lambda: application.last_cleanup
    components.site.privacy.logger = logger
    # 9.11.3: the steps whose prompt templates explain personal instructions; the analyzer may be reloaded.
    components.site.instructions_page.steps = lambda: active_steps(application.analyzer.prompts)
    # 10.3.1: likewise the steps whose templates explain the conversation.
    components.site.mailbox_page.conversation_steps = lambda: conversation.active_steps(application.analyzer.prompts)
    # 9.11.5: archive questions use the active analyzer only if its prompts carry the released step.
    components.site.archive_questions.analyzer = lambda: application.analyzer
    # 9.12.0: the day preview reads the calendar bound to a target profile (the writers may be reloaded).
    components.site.calendar_day.reader = bound_reader(lambda: dialog.writers)
    components.site.calendar.resolve = bound_calendar(lambda: dialog.writers)
    # _attach_metrics always gives the recorder its sign-in status (7.9.2).
    assert logger.metrics is not None and logger.metrics.health is not None
    # 7.9.2: a removed or deactivated connection leaves no warning behind.
    iserv = getattr(application, "iserv", None)
    services = [getattr(writer, "service", "") for writer in application._active_writers()]
    logger.metrics.health.retain(*used_connections(
        [service for service in services if service],
        [getattr(source, "account_id", "") for source in application.sources],
        [source.account.id for source in iserv.sources] if iserv else []))
    components.site.archive.models = effective_models(
        prompts, jev_prompts.model if jev_prompts else None, local_llm.model if local_llm else None)


def _attach_workers(application: Application, components: Any, configuration: ConfigurationService,
                    settings: Settings, secrets: Secrets, base_directory: Path) -> None:
    """Setup, learning, rule learning, re-analysis and the help chat, each in its own worker."""
    store, logger, dialog = application.store, application.logger, application.dialog
    assert dialog is not None
    application.experience = ExperienceRuntime(application, components, secrets)
    components.site.setup_page.runtime = SetupRuntime(application, components.site, secrets)
    application.services.diagnostics = components.site.setup_page.runtime.diagnostics
    application.web_site = components.site
    application.services.learning = LearningWorker(application, components.site, secrets)
    LearningSite(components.site, application.services.learning)
    rules = DecisionRuleLearning(configuration, lambda: application.analyzer,
                                 lambda actor: not application.stop_event.is_set() and components.authorize(actor),
                                 redactor(secret_values(secrets)),
                                 payload_limit=lambda: application.settings.limits.max_llm_payload_bytes,
                                 logger=logger)
    application.services.learning.rules = components.site.rule_learning.service = rules
    # 5.1.5: "Aufgabe oder Termin übersehen?" – bounded re-analysis in its own thread.
    application.services.reanalysis = ReanalysisWorker(
        store, settings.reanalysis, application.orchestrator, logger,
        mailbox_readers(settings, secrets, experience._reader), dialog.send_proposal,
        lambda actor: actor.startswith("web:") and components.site.auth.active(actor.removeprefix("web:")))
    ReanalysisSite(components.site, application.services.reanalysis)
    # 5.3: the help chat explains with the packaged documentation over the active model path.
    help_site = components.site.archive.help
    help_site.chat = application.services.help_chat = HelpChat(
        store, lambda: application.settings.help_chat, help_site.base, lambda: application.analyzer,
        ChatSessions(components.site.auth.active, lambda: [s.id for s in components.site.auth.sessions()],
                     customer=lambda session_id: not components.site.auth.is_operator(session_id)),
        redactor(secret_values(secrets)), logger=logger, cleanup_extra=help_site.window.cleanup)
    help_site.chat.recover()
    attach_accounts(application, components.site, base_directory)


def _record_service_health(application: Application, components: Any) -> None:
    """A mailbox that could not connect at start appears as a failed check on the setup page."""
    store = application.store
    health = store.load("service-health", {"schema_version": 1, "version": 0, "errors": {}})
    failed = [source.reader for source in application.sources if isinstance(source.reader, _FailedAccessAdapter)]
    errors: dict[str, Any] = {"imap": error_code(failed[0].error)} if failed else {}
    health["version"] += int(errors != health["errors"])
    health["errors"] = errors
    store.save("service-health", health)
    if errors:
        service = components.site.setup_page.runtime.diagnostics
        state = service.state()
        state.results["imap"] = DiagnosticResult(status="failed", code=errors["imap"], checked_at=service.clock(),
            config_revision=components.site.setup_page.runtime.setup.fingerprint())
        service._save(state)


def _attach_web(application: Application, settings: Settings, secrets: Secrets, prompts: PromptConfig,
                jev_prompts: Any, local_llm: LocalLlm | None, base_directory: Path, sender_store: JsonStore) -> None:
    components = _web_components(application, settings, secrets)
    _apply_instance_mode(application, components, load_instance_mode(base_directory))
    components.site.usage.meter = application.usage_meter
    configuration = _attach_configuration(application, components, settings, base_directory, sender_store)
    configuration.restricted = lambda actor: not components.authorize_operator(actor)
    _attach_views(application, components, configuration, prompts, jev_prompts, local_llm)
    _attach_workers(application, components, configuration, settings, secrets, base_directory)
    _record_service_health(application, components)
    assert application.experience is not None  # set by _attach_workers
    notifications = NotificationRuntime(application, components.site)
    application.experience.notifications = notifications
    components.site.notification_runtime = notifications
    application.notifications = notifications




@dataclass(frozen=True)
class _InterfaceOptions:
    stack: ExitStack
    reload_service: Any
    use_jev_relevance: bool
    web_enabled: bool
    access_diagnostics: bool


def _attach_interfaces(application: Application, settings: Settings, secrets: Secrets, prompts: PromptConfig,
                       jev_prompts: Any, local_llm: LocalLlm | None, base_directory: Path, sender_store: JsonStore,
                       options: _InterfaceOptions) -> None:
    """Web interface with reload, or the notifications of a process without web interface."""
    stack, reload_service, use_jev_relevance = options.stack, options.reload_service, options.use_jev_relevance
    web_enabled, access_diagnostics = options.web_enabled, options.access_diagnostics
    if web_enabled:
        _attach_web(application, settings, secrets, prompts, jev_prompts, local_llm, base_directory, sender_store)
        # Late: reload imports the assembly at load time.
        from .reload import ReloadService
        application.resources = stack
        application.reload = reload_service or ReloadService(
            application, base_directory, secrets, local_llm, use_jev_relevance)
        ReloadSite(application.web_site, application.reload)
        stack.callback(application.oauth_activation.close)
    elif not access_diagnostics:
        application.notifications = NotificationRuntime.without_web(application)
        application.oauth_activation = local_runtime(base_directory, application.store, application)
        stack.callback(application.oauth_activation.close)

