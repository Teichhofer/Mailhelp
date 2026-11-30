"""8.7.9 (AP5): the operator's setup check of a customer instance – at the host, before and after setup.

``mailhelp --check-instance`` lists what a customer instance still needs: customer mode, valuation,
the price assumption for learning runs, the operator's AI access and central sign-in (9.3), the
finished first setup and an operator access. It reads files and the environment only; it never prints
keys, tokens, codes or session ids and changes nothing. 9.3: ``--online`` additionally checks the AI
access at OpenRouter and the mTLS connection to the central sign-in.
"""

from __future__ import annotations

import json
import os
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx
import yaml
from pydantic import ValidationError

from ..config import PromptConfig
from ..config.loader import _dotenv
from ..config.target_settings import HostedAuthSettings
from ..external.hosted_oauth import HostedAuthClient, HostedRefused, HostedUnavailable
from ..i18n import tr
from ..runtime.initial_setup import default_file, hosted_auth_from_env
from ..runtime.instance_mode import FILE, InstanceModeError, load_instance_mode
from ..runtime.setup_checks import SetupChecks
from ..runtime.setup_messages import SetupProblem
from ..usage.points import current
from ..usage.valuations import USAGE_DIRECTORY, ValuationError, Valuations
from ..web.auth import SESSIONS, SessionState

OK, MISSING, NOTE = "OK", "FEHLT", "HINWEIS"


def _sessions(state_directory: Path, instance: str, now: datetime) -> tuple[int, int]:
    """Valid operator and customer sessions of this instance; unreadable state counts as none."""
    path = state_directory / f"{SESSIONS}.json"
    try:  # read directly: neither a lock, a directory nor a quarantine copy is created
        state = SessionState.model_validate(json.loads(path.read_text(encoding="utf-8"))) if path.exists() else None
    except (OSError, ValueError):
        state = None
    sessions = [item for item in (state.sessions if state else []) if item.expires_at > now
                and item.instance == instance]
    return (sum(item.role == "operator" for item in sessions), sum(item.role == "customer" for item in sessions))


def _prompts(config_directory: Path) -> PromptConfig:
    path = config_directory / "prompts.yaml"
    return PromptConfig.model_validate(yaml.safe_load(
        path.read_text(encoding="utf-8") if path.exists() else default_file("prompts.yaml")))


def check_llm(config_directory: Path, env: dict[str, str], transport: httpx.BaseTransport | None = None) -> None:
    """9.3 online: the operator's OpenRouter key and the image's models; raises SetupProblem."""
    SetupChecks(config_directory, transport).openrouter(env, _prompts(config_directory))


def check_hosted(settings: HostedAuthSettings, transport: httpx.BaseTransport | None = None) -> None:
    """9.3 online: one mTLS call to the central sign-in; raises HostedUnavailable or HostedRefused."""
    try:
        client = HostedAuthClient(settings, transport)
    except (OSError, ValueError) as error:  # unusable certificate files (ssl.SSLError is an OSError)
        raise HostedUnavailable("Zertifikat oder Schlüssel nicht nutzbar") from error
    try:
        client.post("/intern/providers", {})
    finally:
        client.close()


@dataclass(frozen=True)
class Online:
    """The two network checks of ``--online``; tests replace them with synthetic ones."""

    llm: Callable[[Path, dict[str, str]], None] = check_llm
    hosted: Callable[[HostedAuthSettings], None] = check_hosted


def _hosted_settings(config_directory: Path, env: dict[str, str]) -> HostedAuthSettings | None:
    """The central sign-in of config.yaml after the setup, otherwise from the operator's environment."""
    path = config_directory / "config.yaml"
    try:
        raw: Any = yaml.safe_load(path.read_text(encoding="utf-8")) if path.exists() else None
        configured = raw.get("hosted_auth") if isinstance(raw, dict) else None
        value = configured if isinstance(configured, dict) and configured.get("enabled") else hosted_auth_from_env(env)
        return HostedAuthSettings.model_validate(value) if value else None
    except (OSError, yaml.YAMLError, ValidationError):
        return None


def _online_rows(config_directory: Path, env: dict[str, str], hosted: HostedAuthSettings | None,
                 online: Online) -> list[tuple[str, str]]:
    rows = []
    if env.get("OPENROUTER_API_KEY"):
        try:
            online.llm(config_directory, env)
            rows.append((OK, tr("Online: OpenRouter nimmt den Schlüssel an, Modelle verfügbar")))
        except SetupProblem as problem:
            rows.append((MISSING, tr("Online: KI-Zugang nicht nutzbar ({code})", code=problem.code)))
    if hosted is not None:
        try:
            online.hosted(hosted)
            rows.append((OK, tr("Online: zentrale Anmeldung über mTLS erreichbar")))
        except (HostedUnavailable, HostedRefused) as error:
            rows.append((MISSING, tr("Online: zentrale Anmeldung nicht erreichbar ({reason})",
                                     reason=type(error).__name__)))
    return rows


def _operator_rows(config_directory: Path, env: dict[str, str], online: Online | None) -> list[tuple[str, str]]:
    """9.3: the AI access and the central sign-in the operator provides before a customer starts."""
    rows = [(OK, tr("KI-Zugang des Betreibers gesetzt (OPENROUTER_API_KEY)")) if env.get("OPENROUTER_API_KEY") else
            (MISSING, tr("KI-Zugang fehlt: OPENROUTER_API_KEY in operator.env bereitstellen"))]
    hosted = _hosted_settings(config_directory, env)
    unreadable = [name for name in ("certificate", "key", "ca")
                  if hosted and not os.access(getattr(hosted, name), os.R_OK)]
    if hosted is None:
        rows.append((MISSING, tr("Zentrale Anmeldung fehlt: MAILHELP_HOSTED_AUTH_* in operator.env bereitstellen")))
    elif unreadable:
        rows.append((MISSING, tr("Zentrale Anmeldung: Datei nicht lesbar ({files})", files=", ".join(unreadable))))
        hosted = None
    else:
        rows.append((OK, tr("Zentrale Anmeldung konfiguriert, Instanz {instance}", instance=hosted.instance_id)))
    return rows + (_online_rows(config_directory, env, hosted, online) if online else [])


def check_instance(config_directory: Path, state_directory: Path, *, out: Callable[[str], None] = print,
                   clock: Callable[[], datetime] = lambda: datetime.now(UTC), env: dict[str, str] | None = None,
                   online: Online | None = None) -> int:
    """0 when the instance is ready for customers, 1 when a step is missing, 2 for an invalid operator.yaml."""
    try:
        mode = load_instance_mode(config_directory)
    except InstanceModeError as exc:
        out(tr("{status}: {error}", status=MISSING, error=exc))
        return 2
    if not mode.customer_mode:
        out(tr("{status}: selbst betriebene Instanz ohne Kundenmodus ({file} fehlt oder customer_mode: false); "
               "nichts weiter zu prüfen.", status=NOTE, file=FILE))
        return 0
    now = clock()
    rows: list[tuple[str, str]] = [(OK, tr("Kundenmodus aktiv, Instanz {instance}", instance=mode.instance))]
    try:
        valuation = current(Valuations(state_directory / USAGE_DIRECTORY).revisions(), now)
    except ValuationError:
        valuation = None
    rows.append((OK, tr("Bewertungsstand {revision}: {rate} USD je EUR, Aufschlag {markup} %",
                        revision=valuation.revision, rate=valuation.usd_per_eur, markup=valuation.markup_percent))
                if valuation else
                (MISSING, tr("Bewertungsstand fehlt: mailhelp --set-valuation USD_JE_EUR AUFSCHLAG_PROZENT")))
    price = mode.learning_usd_per_million_tokens
    rows.append((OK, tr("Preisannahme für Lernläufe: {price} USD je Million Tokens", price=price)) if price else
                (MISSING, tr("Preisannahme für Lernläufe fehlt: learning_usd_per_million_tokens in {file}",
                             file=FILE)))
    environment = {**_dotenv(config_directory / ".env"), **os.environ} if env is None else env
    rows += _operator_rows(config_directory, environment, online)
    configured = (config_directory / "config.yaml").exists()
    rows.append((OK, tr("Ersteinrichtung abgeschlossen")) if configured else
                (MISSING, tr("Ersteinrichtung offen: Code aus dem Protokoll des Dienstes im Browser eingeben")))
    operators, customers = _sessions(state_directory, mode.instance, now)
    rows.append((OK, tr("{count} gültige Betreibersitzung(en)", count=operators)) if operators else
                (MISSING, tr("Kein Betreiberzugang: mailhelp --pair --operator am Host")))
    rows.append((NOTE, tr("{count} gültige Kundensitzung(en); Kundenzugang mit mailhelp --pair", count=customers)))
    for status, text in rows:
        out(f"{status}: {text}")
    missing = sum(status == MISSING for status, _text in rows)
    out(tr("Bereit für die Abnahme.") if not missing else tr("{count} Schritt(e) offen.", count=missing))
    return 1 if missing else 0


__all__ = ["Online", "check_hosted", "check_instance", "check_llm"]
