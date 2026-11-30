"""CLI argument parser and option validation helpers (Planung 9.1)."""
from __future__ import annotations

import argparse
from collections.abc import Callable
from pathlib import Path
from typing import NoReturn

from ..i18n import stored, tr
from ..llm.ollama import parse_address

CONFIGURATION_FILES = ("config.yaml", "prompts.yaml", "topics.yaml", "irrelevant_topics.yaml")


def _ollama_address(value: str) -> tuple[str, int]:
    try:
        return parse_address(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc


def _positive_int(value: str) -> int:
    parsed = int(value)
    if parsed < 1:
        raise argparse.ArgumentTypeError(tr("muss mindestens 1 sein"))
    return parsed




def _check_demo_options(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    """7.1: the demo is a mode of its own; no other mode or option may change it."""
    defaults = vars(parser.parse_args([]))
    others = sorted(
        "--" + name.replace("_", "-")
        for name, value in vars(args).items()
        if name not in {"demo", "config_directory", "language"} and value != defaults[name]
    )
    if others:
        parser.error("--demo lässt sich nicht mit anderen Optionen kombinieren: " + ", ".join(others))




class LanguageParser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        super().error(stored(message))


def _parser(
    *,
    parser_cls: type[argparse.ArgumentParser] = LanguageParser,
    default_config: Callable[[], Path],
) -> argparse.ArgumentParser:
    parser = parser_cls(description=tr("Mailhelp E-Mail-Assistent"))
    parser.add_argument("--language", choices=["de", "en"], help=tr("Sprache für diesen Aufruf (de oder en)"))
    parser.add_argument(
        "--config-directory", type=Path, default=default_config(),
        help=("Verzeichnis mit config.yaml, prompts.yaml, topics.yaml und "
              "irrelevant_topics.yaml"),
    )
    parser.add_argument(
        "--log-directory", type=Path,
        help="Logverzeichnis aus config.yaml für diesen Aufruf überschreiben",
    )
    parser.add_argument("--demo", "-demo", action="store_true",
                        help="Demo-Modus mit vorbereiteten Beispieldaten in einem eigenen, leeren Verzeichnis starten")
    parser.add_argument("--check", action="store_true", help="Konfiguration validieren und beenden")
    parser.add_argument("--pair", action="store_true", help="Lokalen Einmalcode zur Webanmeldung anzeigen")
    parser.add_argument("--operator", action="store_true",
                        help="mit --pair im Kundenmodus: Einmalcode für eine Betreibersitzung")
    parser.add_argument("--prepare-rollback", action="store_true",
                        help=("5.2: vor der Rückkehr zu einer Version vor 5.2.0 alle Einträge „wird geprüft“ "
                              "auf „angelegt“ umstellen; nur bei beendetem Dienst"))
    parser.add_argument("--reset-web-password", action="store_true",
                        help="Am Host Web-Passwort zurücksetzen und alle Websitzungen abmelden")
    parser.add_argument("--set-valuation", nargs=2, metavar=("USD_JE_EUR", "AUFSCHLAG_PROZENT"),
                        help=("Betreiber: neuen Bewertungsstand für den Punkteverbrauch festlegen "
                              "(gilt für danach beginnende KI-Aufrufe)"))
    parser.add_argument("--check-instance", action="store_true",
                        help=("Betreiber: Einrichtung der Kundeninstanz prüfen (Kundenmodus, Bewertungsstand, "
                              "Preisannahme, KI-Zugang, zentrale Anmeldung, Ersteinrichtung, Betreiberzugang); "
                              "ändert nichts"))
    parser.add_argument("--online", action="store_true",
                        help="Mit --check-instance: KI-Zugang und zentrale Anmeldung zusätzlich über das Netz prüfen")
    parser.add_argument("--google-auth", action="store_true", help="Google-Anmeldung im lokalen Browser")
    parser.add_argument("--profile", type=_profile_choice, help="Zielprofil (1–99) für die OAuth-Einrichtung")
    _add_access_arguments(parser)
    _add_learning_arguments(parser)
    for action in parser._actions:
        if action.help is not None:
            action.help = tr(action.help)
    return parser


def _add_access_arguments(parser: argparse.ArgumentParser) -> None:
    """Read-only access checks, credentials and the processing limits of one run."""
    parser.add_argument(
        "--check-access", action="store_true",
        help="Zugänge prüfen, Telegram-Testnachricht senden und beenden",
    )
    parser.add_argument(
        "--show-imap-credentials", action="store_true",
        help=("bei --check-access den tatsächlich verwendeten IMAP-Benutzernamen "
              "und das Passwort im Terminal ausgeben"),
    )
    parser.add_argument(
        "--microsoft-login", action="store_true",
        help=("bei Microsoft (Outlook-Kalender, Microsoft To Do) per Gerätecode anmelden und den "
              "Refresh-Token in microsoft-token.json neben .env speichern"),
    )
    parser.add_argument(
        "--max-mails", type=_positive_int, metavar="ANZAHL",
        help="höchstens ANZAHL Mails in einem einzelnen Abrufdurchlauf bearbeiten und beenden",
    )
    parser.add_argument(
        "--ignore-historical-start", action="store_true",
        help=("konfiguriertes imap.historical_start und den gespeicherten "
              "historischen Startpunkt für diesen Abruf aufheben"),
    )


def _add_learning_arguments(parser: argparse.ArgumentParser) -> None:
    """Learning runs, the local model and the decision test."""
    parser.add_argument(
        "--learn", type=_positive_int, metavar="ANZAHL",
        help="ANZAHL Mails frei klassifizieren und Themen interaktiv im Terminal lernen",
    )
    parser.add_argument(
        "--clear", action="store_true",
        help="alle Zustandsdaten, Decision-Test-Berichte und Logs nach ausdrücklicher Bestätigung löschen",
    )
    parser.add_argument(
        "--yes", action="store_true",
        help="Bestätigungsabfrage für --clear überspringen",
    )
    parser.add_argument(
        "--ollama", type=_ollama_address, metavar="HOST:PORT",
        help=("EXPERIMENTELL: alle LLM-Schritte statt über OpenRouter über den lokalen "
              "Ollama-Server HOST:PORT ausführen (IPv6 als [::1]:11434)"),
    )
    parser.add_argument(
        "--ollama-model", metavar="NAME",
        help="Ollama-Modell für --ollama; überschreibt ollama.model aus prompts.yaml",
    )
    parser.add_argument(
        "--decision-test", type=_positive_int, metavar="ANZAHL",
        help="ANZAHL Mails über Standardpfad und Ollama vergleichen; nur relevante Mails weiter analysieren",
    )
    parser.add_argument(
        "--decision-test-file", type=Path, metavar="DATEI",
        help="neue JSON-Testdatei für --decision-test (relativ zu --config-directory)",
    )
    parser.add_argument(
        "--decision-test-laya", type=_ollama_address, metavar="HOST:PORT",
        help=("EXPERIMENTELL: Relevanzprüfung des Ollama-Pfads im --decision-test mit dem "
              "Entscheidungsmodell Laya auf diesem Ollama-Server (/v1/systemone)"),
    )
    parser.add_argument(
        "--decision-test-laya-model", metavar="NAME",
        help="Laya-Modell für --decision-test-laya; überschreibt model aus laya_prompts.yaml",
    )
    parser.add_argument(
        "--decision-test-relevance-only", action="store_true",
        help="im --decision-test ausschließlich die Relevanzprüfung beider Pfade vergleichen",
    )
    parser.add_argument(
        "--mailbox", type=_mailbox_choice, metavar="NUMMER|alle",
        help="Postfach (imap.mailboxes.id) oder alle aktivierten Postfächer für --learn und "
             "--decision-test; bei mehreren aktivierten Postfächern erforderlich",
    )


def _check_decision_test_options(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    if args.decision_test_file is not None and args.decision_test is None:
        parser.error(tr("--decision-test-file ist nur zusammen mit --decision-test zulässig"))
    if args.decision_test is None and (args.decision_test_laya is not None or args.decision_test_relevance_only):
        parser.error(
            tr("--decision-test-laya und --decision-test-relevance-only sind nur zusammen mit --decision-test zulässig")
        )
    if args.decision_test_laya_model is not None and args.decision_test_laya is None:
        parser.error(tr("--decision-test-laya-model ist nur zusammen mit --decision-test-laya zulässig"))
    if args.decision_test is not None and any(
        (
            args.check,
            args.check_access,
            args.show_imap_credentials,
            args.max_mails is not None,
            args.learn is not None,
            args.clear,
            args.yes,
            args.log_directory is not None,
        )
    ):
        parser.error(tr("--decision-test ist nicht mit anderen Modi, --max-mails oder --log-directory kombinierbar"))
    if args.decision_test is not None and args.ollama is None:
        parser.error(tr("--decision-test benötigt --ollama HOST:PORT"))


def _check_mode_options(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    if args.yes and not args.clear:
        parser.error(tr("--yes ist nur zusammen mit --clear zulässig"))
    if args.show_imap_credentials and not args.check_access:
        parser.error(tr("--show-imap-credentials ist nur zusammen mit --check-access zulässig"))


ALL_MAILBOXES = "alle"


def _profile_choice(value: str) -> int:
    number = int(value)
    if not 1 <= number <= 99:
        raise argparse.ArgumentTypeError(tr("Profilnummer muss zwischen 1 und 99 liegen"))
    return number


def _mailbox_choice(value: str) -> int | str:
    """A mailbox number, or "alle"/"all" for every enabled mailbox."""
    if value.strip().casefold() in {"alle", "all"}:
        return ALL_MAILBOXES
    try:
        return int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(tr("Nummer eines Postfachs oder „alle“ erwartet")) from exc




def _check_oauth_options(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    if args.profile is not None and not (args.microsoft_login or args.google_auth):
        parser.error(tr("--profile benötigt --google-auth oder --microsoft-login"))
    if args.microsoft_login and args.google_auth:
        parser.error(tr("Nur einen OAuth-Einrichtungsmodus wählen"))


