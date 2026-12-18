"""Kommandozeileneinstieg und kontrollierter Signal-Shutdown."""

from __future__ import annotations

import argparse
import json
import os
import secrets as token_secrets
import shutil
import signal
import subprocess
import sys
from collections.abc import Callable, Set
from contextlib import ExitStack
from pathlib import Path
from typing import Any

from .app import bootstrap, demo
from .app.cli_parser import (
    ALL_MAILBOXES as ALL_MAILBOXES,
)
from .app.cli_parser import (
    CONFIGURATION_FILES as CONFIGURATION_FILES,
)
from .app.cli_parser import (
    LanguageParser as LanguageParser,
)
from .app.cli_parser import (
    _add_access_arguments as _add_access_arguments,
)
from .app.cli_parser import (
    _add_learning_arguments as _add_learning_arguments,
)
from .app.cli_parser import (
    _check_decision_test_options as _check_decision_test_options,
)
from .app.cli_parser import (
    _check_demo_options as _check_demo_options,
)
from .app.cli_parser import (
    _check_mode_options as _check_mode_options,
)
from .app.cli_parser import (
    _check_oauth_options as _check_oauth_options,
)
from .app.cli_parser import (
    _mailbox_choice as _mailbox_choice,
)
from .app.cli_parser import (
    _ollama_address as _ollama_address,
)
from .app.cli_parser import (
    _parser as _build_parser,
)
from .app.cli_parser import (
    _positive_int as _positive_int,
)
from .app.cli_parser import (
    _profile_choice as _profile_choice,
)
from .app.composition import build_application, build_logger
from .app.instance_check import Online, check_instance
from .app.oauth_local_runtime import local_runtime
from .config import LOCAL_NUM_CTX, MailboxSettings, PromptConfig, Secrets, Settings, Topic, load_all, read_yaml
from .config.loader import MissingConfiguration
from .external import providers
from .external.contracts import OAuthTokenError
from .external.oauth import google_scopes
from .external.oauth_grants import grant_path, save_grant
from .i18n import LOCALE, Locale, tr, use_locale
from .llm.decision_test import run_decision_test
from .llm.decisions import load_relevance_prompts
from .llm.learning import LearningMode, LearningSource
from .llm.ollama import LocalLlm, parse_address
from .logging import JsonlLogger
from .mailbox.mailbox_settings import target_profiles
from .paths import runtime_path
from .persistence.storage import AlreadyRunning, JsonStore
from .processing.write_verification import prepare_rollback
from .runtime import google_login
from .runtime.oauth_cli import CliActivationResult
from .runtime.oauth_cli import order as oauth_order
from .runtime.oauth_cli import submit as submit_oauth
from .runtime.web_password import WebPassword
from .usage.operator_cli import set_valuation
from .web.local_pairing import request_local_code
from .web.server import WebServerError

CLEAR_CONFIRMATION = "ALLE DATEN LOESCHEN"
RESTART_EXIT_CODE = 75


class _SignalShutdown:
    """Route signals to a running service or abort the current one-shot mode."""

    def __init__(self) -> None:
        self.stop: Callable[[], None] | None = None

    def __call__(self, _signum: int, _frame: object) -> None:
        if self.stop is None:
            raise KeyboardInterrupt
        self.stop()



def _state_directory(config_directory: Path) -> Path:
    """Where setup and service keep their state: data/production before the first setup (8.7.2)."""
    config = config_directory / "config.yaml"
    if not config.exists():
        return config_directory / "data" / "production"
    settings = Settings.model_validate(read_yaml(config))
    namespace = "test" if settings.test_mode else "production"
    return runtime_path(settings.data_directory, config_directory) / namespace


def _default_config_directory() -> Path:
    """Prefer a complete configuration in cwd, then an editable checkout root."""
    working_directory = Path.cwd()
    if all((working_directory / name).is_file() for name in CONFIGURATION_FILES):
        return working_directory
    checkout_directory = Path(__file__).resolve().parents[2]
    if all((checkout_directory / name).is_file() for name in CONFIGURATION_FILES):
        return checkout_directory
    return working_directory


def _parser() -> argparse.ArgumentParser:
    return _build_parser(parser_cls=LanguageParser, default_config=_default_config_directory)


def _remove_directory_contents(directory: Path, *, keep: Set[str] = frozenset()) -> None:
    """Remove entries without following directory symlinks."""
    if not directory.exists():
        return
    for entry in directory.iterdir():
        if entry.name in keep:
            continue
        if entry.is_symlink() or entry.is_file():
            entry.unlink()
        else:
            shutil.rmtree(entry)


def clear_runtime_data(settings: Settings, log_directory: Path | None = None,
                       base_directory: Path = Path(".")) -> None:
    """Delete all state namespaces, decision-test reports and logs while holding state locks.

    Decision-test reports contain complete raw mails and model contents, so they
    are runtime data like the state itself.
    """
    data_root = runtime_path(settings.data_directory, base_directory)
    reports = data_root / "decision-tests"
    logs = runtime_path(log_directory if log_directory is not None else settings.logging.directory,
                        base_directory)
    namespaces = [data_root / "test", data_root / "production"]
    existing = [path for path in namespaces if path.exists()]
    logs_contain_state = any(logs == path or logs in path.parents for path in existing)
    with ExitStack() as stack:
        for path in existing:
            stack.enter_context(JsonStore(path))
        for path in existing:
            _remove_directory_contents(path, keep={".lock"})
        if not logs_contain_state:
            _remove_directory_contents(logs)
    for path in existing:
        (path / ".lock").unlink(missing_ok=True)
        path.rmdir()
    if reports.exists() and not reports.is_symlink():
        shutil.rmtree(reports)
    elif reports.is_symlink():
        reports.unlink()
    if data_root.exists() and not any(data_root.iterdir()):
        data_root.rmdir()
    if logs_contain_state:
        _remove_directory_contents(logs)
    if logs.exists() and not any(logs.iterdir()):
        logs.rmdir()


ALREADY_RUNNING = ("Mailhelp läuft bereits mit diesem Datenverzeichnis: {directory}\n"
                   "Die laufende Instanz zuerst beenden (Weboberfläche: Beenden, oder Strg+C in "
                   "ihrem Terminal) und Mailhelp dann erneut starten.")

DEMO_DIRECTORY = ("{directory} ist ein Demo-Verzeichnis. Die Demo mit mailhelp --demo starten; "
                  "für den normalen Betrieb ein eigenes Konfigurationsverzeichnis verwenden.")


MISSING_CONFIGURATION = ("Konfigurationsdatei fehlt: {path}\n"
                         "Mailhelp erwartet config.yaml und prompts.yaml im Konfigurationsverzeichnis "
                         "{directory}.\nAls Vorlage config.example.yaml aus dem Mailhelp-Verzeichnis nach "
                         "config.yaml kopieren und anpassen; prompts.yaml liegt dem Projekt bei. Ein anderes "
                         "Verzeichnis wählt --config-directory.")


# Windows has no exec: os.execv neither quotes arguments nor keeps the console.
_WINDOWS = os.name == "nt"
# Marks a child of the Windows restart supervisor; it hands restarts back instead of nesting.
RESTART_CHILD = "MAILHELP_RESTART_CHILD"


def _command() -> list[str]:
    return [sys.executable, "-c", "from mailhelp.cli import main; raise SystemExit(main())", *sys.argv[1:]]


def _replace_process() -> Callable[[], None] | None:
    """9.9.7: how the watchdog restarts a stalled Mailhelp; ``None`` where nothing would start it again.

    Linux replaces the process image with the same arguments. Under Windows only a child of the restart
    supervisor may end with the restart code; a first process in the terminal has no one to restart it.
    """
    if _WINDOWS and not os.environ.get(RESTART_CHILD):
        return None

    def replace() -> None:
        for stream in (sys.stdout, sys.stderr):
            stream.flush()
        if _WINDOWS:
            os._exit(RESTART_EXIT_CODE)
            return
        try:
            os.execv(sys.executable, _command())
        except OSError as exc:
            print(tr("Neustart fehlgeschlagen: {error}", error=exc), file=sys.stderr)
    return replace


def _restart() -> int:
    """Start Mailhelp again with the same interpreter and arguments."""
    command = _command()
    if not _WINDOWS:
        try:
            os.execv(sys.executable, command)
        except OSError as exc:
            print(tr("Neustart fehlgeschlagen: {error}", error=exc), file=sys.stderr)
        return 1
    if os.environ.get(RESTART_CHILD):
        return RESTART_EXIT_CODE
    # The first process stays in the terminal and restarts its child until it ends.
    result = RESTART_EXIT_CODE
    while result == RESTART_EXIT_CODE:
        try:
            child = subprocess.Popen(command, env={**os.environ, RESTART_CHILD: "1"})
        except OSError as exc:
            print(tr("Neustart fehlgeschlagen: {error}", error=exc), file=sys.stderr)
            return 1
        result = _wait(child)
    return result


def _wait(child: subprocess.Popen[bytes]) -> int:
    while True:
        try:
            return child.wait()
        except KeyboardInterrupt:
            # The child received the same Ctrl+C and shuts down by itself.
            continue


def main() -> int:
    early = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    early.add_argument("--language", choices=["de", "en"])
    language, _unknown = early.parse_known_args()
    with use_locale(Locale(language.language or "de")):
        return _localized_main()


def _localized_main() -> int:
    """Run the CLI; Ctrl+C and a second instance end quietly instead of with a traceback."""
    try:
        result = _main()
        return _restart() if result == RESTART_EXIT_CODE else result
    except KeyboardInterrupt:
        print(tr("\nBeenden angefordert."))
        return 130
    except AlreadyRunning as exc:
        # An expected operating situation, not a crash.
        print(tr(ALREADY_RUNNING, directory=exc.directory), file=sys.stderr)
        return 1
    except MissingConfiguration as exc:
        print(tr(MISSING_CONFIGURATION, path=exc.path, directory=exc.path.parent), file=sys.stderr)
        return 2
    except WebServerError as exc:
        print(str(exc), file=sys.stderr)
        return 1


def _early_mode(args: argparse.Namespace, shutdown: _SignalShutdown) -> int | None:
    if demo.is_demo_directory(args.config_directory):
        # 7.1: a demo directory is never opened as a production installation.
        print(tr(DEMO_DIRECTORY, directory=args.config_directory), file=sys.stderr)
        return 2
    if args.pair:
        if args.operator:
            request_local_code(args.config_directory, operator=True)
        else:
            request_local_code(args.config_directory)
        return 0
    if args.prepare_rollback:
        settings = Settings.model_validate(read_yaml(args.config_directory / "config.yaml"))
        namespace = "test" if settings.test_mode else "production"
        with JsonStore(runtime_path(settings.data_directory, args.config_directory) / namespace) as store:
            converted, waiting = prepare_rollback(store)
        if waiting:
            print(
                tr(
                    (
                        "Rückkehr nicht vorbereitet: {p0} „Erneut prüfen“-Aktion(en) warten noch. "
                        "Mailhelp kurz laufen lassen und erneut versuchen."
                    ),
                    p0=f"{waiting}",
                ),
                file=sys.stderr,
            )
            return 1
        print(
            tr(
                (
                    "Rückkehr vorbereitet: {p0} Eintrag/Einträge von „wird geprüft“ auf "
                    "„angelegt“ umgestellt (externe ID bleibt; nichts wird erneut angelegt)."
                ),
                p0=f"{converted}",
            )
        )
        return 0
    if args.set_valuation is not None:
        # 8.7: works while the service runs; the file is replaced atomically and read before each attempt.
        return set_valuation(_state_directory(args.config_directory), *args.set_valuation)
    if args.check_instance:
        # 8.7.9: read-only, before and after the first setup.
        return check_instance(args.config_directory, _state_directory(args.config_directory),
                              online=Online() if args.online else None)
    if args.reset_web_password:
        settings = Settings.model_validate(read_yaml(args.config_directory / "config.yaml"))
        namespace = "test" if settings.test_mode else "production"
        with JsonStore(runtime_path(settings.data_directory, args.config_directory) / namespace) as store:
            WebPassword(store).reset()
        print(tr("Web-Passwort zurückgesetzt; alle Websitzungen abgemeldet. Neuen Code mit mailhelp --pair anfordern."))
        return 0
    one_shot = any((args.check, args.check_access, args.google_auth, args.microsoft_login, args.clear,
                    args.max_mails is not None, args.ollama is not None, args.ollama_model is not None,
                    args.yes, args.show_imap_credentials, args.ignore_historical_start,
                    args.learn is not None, args.decision_test is not None))
    if not (args.config_directory / "config.yaml").exists() and not one_shot:
        result = bootstrap.run_initial_setup(args.config_directory, shutdown)
        return None if result == RESTART_EXIT_CODE else result
    return None


def _selected_mailboxes(parser: argparse.ArgumentParser, args: argparse.Namespace,
                       settings: Settings) -> list[MailboxSettings] | None:
    """The mailboxes --learn and --decision-test read; never guessed among several (3.1)."""
    reads_mail = args.learn is not None or args.decision_test is not None
    if args.mailbox is None and not reads_mail:
        return None
    if not reads_mail:
        parser.error(tr("--mailbox ist nur zusammen mit --learn oder --decision-test zulässig"))
    enabled = settings.imap.enabled_mailboxes()
    if args.mailbox == ALL_MAILBOXES:
        return enabled
    if args.mailbox is None:
        if len(enabled) > 1:
            parser.error(tr("Mehrere Postfächer aktiviert: --mailbox NUMMER oder --mailbox alle angeben"))
        return enabled
    selected = [mailbox for mailbox in enabled if mailbox.id == args.mailbox]
    if not selected:
        parser.error(tr("--mailbox {mailbox}: kein aktiviertes Postfach mit dieser Nummer", mailbox=args.mailbox))
    return selected


def _local_llm(parser: argparse.ArgumentParser, args: argparse.Namespace, prompts: PromptConfig) -> LocalLlm | None:
    local_llm = None
    if args.ollama_model is not None and args.ollama is None:
        parser.error(tr("--ollama-model ist nur zusammen mit --ollama zulässig"))
    if args.ollama is not None:
        model = args.ollama_model or (prompts.ollama.model if prompts.ollama else None)
        if not model:
            parser.error(tr("--ollama benötigt ein Modell: --ollama-model NAME oder ollama.model in prompts.yaml"))
        host, port = args.ollama
        local_llm = LocalLlm(host, port, model=model,
                             num_ctx=prompts.ollama.num_ctx if prompts.ollama else LOCAL_NUM_CTX,
                             num_thread=prompts.ollama.num_thread if prompts.ollama else None,
                             think=prompts.ollama.think if prompts.ollama else None)
    return local_llm


def _clear(args: argparse.Namespace, settings: Settings) -> int:
    if not args.yes:
        answer = input(
            tr(
                (
                    "ACHTUNG: Alle Zustandsdaten, Decision-Test-Berichte und Logs werden "
                    "unwiderruflich gelöscht.\nZum Fortfahren exakt {p0} eingeben: "
                ),
                p0=f"{CLEAR_CONFIRMATION!r}",
            )
        )
        if answer != CLEAR_CONFIRMATION:
            print(tr("Löschen abgebrochen."))
            return 1
    clear_runtime_data(settings, args.log_directory, args.config_directory)
    print(tr("Alle Zustandsdaten, Decision-Test-Berichte und Logs wurden gelöscht."))
    return 0


def _microsoft_login(settings: Settings, secrets: Secrets, directory: Path, profile_id: int = 1) -> int:
    """Device-code sign-in; the terminal shows only the code and address, never a token."""
    original = settings
    identity = token_secrets.token_hex(16)
    signed = oauth_order(directory, original, "microsoft", profile_id, identity)
    target = target_profiles(settings)[profile_id]
    target = target.model_copy(update={"oauth_grants": {**target.oauth_grants, "microsoft": identity},
                                       "microsoft_connection": ""})
    settings = settings.model_copy(update={"targets": target})
    secrets = secrets.for_profile(profile_id)
    if not secrets.microsoft_client_id.get_secret_value():
        print(tr("MICROSOFT_CLIENT_ID fehlt in .env oder der Prozessumgebung."), file=sys.stderr)
        return 1
    options: dict[str, Any] = {"profile_id": profile_id} if profile_id != 1 else {}
    tokens = providers.microsoft_tokens(settings, secrets, directory, settings.timeouts.microsoft.timeout_seconds,
                                       **options)
    try:
        tokens.device_login(print)
        if not grant_path(directory, identity).exists():
            raise OAuthTokenError("Microsoft lieferte keinen dauerhaft gespeicherten Zugang.")
    except OAuthTokenError as exc:
        print(tr("FEHLER: {error}", error=exc), file=sys.stderr)
        return 1
    finally:
        tokens.close()
    return _oauth_result(submit_oauth(directory, original, signed, runtime_factory=local_runtime))


def _oauth_result(result: CliActivationResult) -> int:
    if result.status in {"active", "needs_target"}:
        print(tr("Zugang aktiviert.") if result.status == "active" else tr("Angemeldet – bitte Ziel auswählen."))
        if not result.running:
            print(tr("Keine Mailhelp-Instanz läuft. Der Zugang ist dauerhaft gespeichert."))
        return 0
    print(tr("Aktivierung noch nicht bestätigt. Den Verbindungsstand prüfen; keinen alten Zugang überschreiben."))
    return 1


def _google_login(settings: Settings, credentials: Secrets, directory: Path, profile: int) -> int:
    scopes = google_scopes(target_profiles(settings)[profile])
    if not scopes:
        print(tr("FEHLER: Profil {number} verwendet weder Google Kalender noch Google Tasks.", number=profile),
              file=sys.stderr)
        return 2
    identity = token_secrets.token_hex(16)
    signed = oauth_order(directory, settings, "google", profile, identity)
    results: list[CliActivationResult] = []

    def activate(refresh: str) -> None:
        save_grant(directory, identity, {"refresh_token": refresh})
        results.append(submit_oauth(directory, settings, signed, runtime_factory=local_runtime))

    try:
        google_login.login(credentials.for_profile(profile), directory, profile, scopes=scopes + " openid",
                           activate=activate)
    except OAuthTokenError as exc:
        print(tr("FEHLER: {error}", error=exc), file=sys.stderr)
        return 1
    return _oauth_result(results[0]) if results else 1


def _log_start(logger: JsonlLogger, args: argparse.Namespace, local_llm: LocalLlm | None) -> None:
    logger.event("INFO", "application", "application_started", parameters={
        "config_directory": str(args.config_directory),
        "log_directory": str(args.log_directory) if args.log_directory is not None else None,
        "check": args.check,
        "check_access": args.check_access,
        "show_imap_credentials": args.show_imap_credentials,
        "max_mails": args.max_mails,
        "ignore_historical_start": args.ignore_historical_start,
        "learn": args.learn,
        "clear": args.clear,
        "ollama": local_llm.base_url if local_llm else None,
        "ollama_model": local_llm.model if local_llm else None,
    })


def _show_imap_credentials(secrets: Secrets) -> None:
    # JSON quoting makes control characters visible instead of allowing a
    # secret loaded from the environment to manipulate the terminal.
    print(tr("ACHTUNG: IMAP-Zugangsdaten werden nur in diesem Terminal ausgegeben."))
    for number, credentials in sorted(secrets.imap.items()):
        prefix = "" if len(secrets.imap) == 1 else tr("Postfach {p0} – ", p0=f"{number}")
        print(tr("{prefix}IMAP-Benutzername: {value}", prefix=prefix,
                 value=json.dumps(credentials.username, ensure_ascii=False)))
        print(tr("{prefix}IMAP-Passwort: {value}", prefix=prefix,
                 value=json.dumps(credentials.password.get_secret_value(), ensure_ascii=False)))


def _run(args: argparse.Namespace,
         loaded: tuple[Settings, Secrets, list[Topic], list[Topic], PromptConfig, str],
         logger: JsonlLogger, local_llm: LocalLlm | None, shutdown: _SignalShutdown,
         mailboxes: list[MailboxSettings] | None = None) -> int:
    settings, secrets, topics, irrelevant_topics, prompts, fingerprint = loaded
    with build_application(
        settings, secrets, topics, prompts, fingerprint,
        base_directory=args.config_directory,
        access_diagnostics=args.check_access, logger=logger,
        local_llm=local_llm, use_jev_relevance=args.learn is None,
    ) as application:
        if args.check_access:
            results = application.check_access()
            for name, error in results.items():
                print(f"{'OK' if error is None else tr('FEHLER')}: {name}" + (f" – {error}" if error else ""))
            return 1 if any(error is not None for error in results.values()) else 0
        if args.learn is not None:
            assert mailboxes is not None  # _selected_mailboxes returns the list whenever --learn is set
            readers = {source.mailbox.id: source.reader for source in application.sources}
            configured = settings.imap.configured_mailboxes()
            sources = [LearningSource(readers[mailbox.id], mailbox.folders,
                                      "imap.folders" if settings.imap.legacy_format
                                    else f"imap.mailboxes.{configured.index(mailbox)}.folders", mailbox_id=mailbox.id)
                       for mailbox in mailboxes]
            LearningMode(
                sources[0].imap, application.analyzer, sources[0].folders,
                settings.limits, topics, args.config_directory / "topics.yaml",
                irrelevant_topics, args.config_directory / "irrelevant_topics.yaml",
                application.sender_store,
                decision_store=application.store,
                timezone=settings.timezone,
                parallel_llm_calls=settings.learning.parallel_llm_calls,
                global_newest_first=getattr(settings.imap, "global_newest_first", False),
                config_path=args.config_directory / "config.yaml", sources=sources, scoped_learning=True,
            ).run(args.learn)
            return 0
        shutdown.stop = application.stop
        application.replace_process = _replace_process()
        application.self_test = True
        # Status page: confirm each service at once instead of after its first use.
        application.confirm_access_in_background()
        if args.ignore_historical_start:
            fatal_error = application.run(
                max_mails=args.max_mails,
                ignore_historical_start=True,
            )
        else:
            fatal_error = application.run(max_mails=args.max_mails)
        if fatal_error is not None:
            print(tr("FATALER FEHLER: {error}", error=fatal_error), file=sys.stderr)
            return 1
        lifecycle = getattr(application, "lifecycle", None)
        reload_service = getattr(application, "reload", None)
        if reload_service is not None:
            lifecycle = reload_service.current.lifecycle
        restart = lifecycle is not None and lifecycle.restart_requested
    # All adapters, the HTTP listener and state locks are closed before exec.
    return RESTART_EXIT_CODE if restart else 0


def _main() -> int:
    parser = _parser()
    args = parser.parse_args()
    _check_oauth_options(parser, args)
    _check_decision_test_options(parser, args)
    if args.operator and not args.pair:
        parser.error(tr("--operator ist nur zusammen mit --pair zulässig"))
    shutdown = _SignalShutdown()
    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)
    if args.demo:
        _check_demo_options(parser, args)
        return demo.run_demo(args.config_directory, shutdown)
    early = _early_mode(args, shutdown)
    if early is not None:
        return early
    loaded = (load_all(args.config_directory, oauth_profile=args.profile or 1)
              if args.google_auth else load_all(args.config_directory))
    settings, secrets, topics, irrelevant_topics, prompts, fingerprint = loaded
    # main() owns the locale scope, including its final error messages and restoration.
    LOCALE.set(Locale(args.language or getattr(settings, "language", "de")))
    return _configured_main(parser, args, shutdown, loaded)


def _configured_main(
    parser: argparse.ArgumentParser,
    args: argparse.Namespace,
    shutdown: _SignalShutdown,
    loaded: tuple[Settings, Secrets, list[Topic], list[Topic], PromptConfig, str],
) -> int:
    settings, secrets, topics, irrelevant_topics, prompts, fingerprint = loaded
    if args.google_auth or args.microsoft_login:
        number = args.profile or 1
        if number not in target_profiles(settings):
            parser.error(tr("Zielprofil ist nicht konfiguriert"))
    if args.google_auth:
        return _google_login(settings, secrets, args.config_directory, number)
    if args.microsoft_login:
        return (_microsoft_login(settings, secrets, args.config_directory, args.profile)
                if args.profile is not None else _microsoft_login(settings, secrets, args.config_directory))
    _check_mode_options(parser, args)
    mailboxes = _selected_mailboxes(parser, args, settings)
    if args.ollama is None and settings.llm.provider == "ollama":
        args.ollama = parse_address(settings.llm.ollama_address)
    local_llm = _local_llm(parser, args, prompts)
    if args.decision_test is not None:
        assert local_llm is not None  # _check_mode_options requires --ollama for decision tests
        return run_decision_test(
            settings, secrets, topics, prompts, args.decision_test, args.config_directory,
            args.decision_test_file, local_llm=local_llm,
            ignore_historical_start=args.ignore_historical_start,
            laya=args.decision_test_laya, laya_model=args.decision_test_laya_model,
            relevance_only=args.decision_test_relevance_only, irrelevant_topics=irrelevant_topics,
            mailboxes=mailboxes,
        )
    if args.clear:
        return _clear(args, settings)
    logger = build_logger(settings, secrets, base_directory=args.config_directory,
                          log_directory=args.log_directory)
    _log_start(logger, args, local_llm)
    if args.check:
        if local_llm is None:
            load_relevance_prompts(args.config_directory)
        print(tr("Konfiguration ist gültig."))
        return 0
    if args.show_imap_credentials:
        _show_imap_credentials(secrets)
    return _run(args, loaded, logger, local_llm, shutdown, mailboxes)
