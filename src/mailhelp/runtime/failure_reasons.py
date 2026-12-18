"""9.4: a typed, content-free reason for a failed OAuth activation, with cause and next step.

The reason is derived only from exception types and structured attributes: the HTTP status, the host
of the request and an allow-listed error reason from Google's JSON body. Provider texts, tokens and
exception messages never become part of the reason, the journal, the log or the page (Planung 9.4).
"""
from __future__ import annotations

import imaplib
import socket
import ssl
from typing import Literal

import httpx
from pydantic import BaseModel, ConfigDict, ValidationError

from ..config.configuration import ConfigurationConflict
from ..external.contracts import (
    AuthenticationError,
    ExternalUnavailable,
    OAuthTokenError,
    TargetAccessError,
    TargetPending,
)
from ..external.hosted_oauth import HostedRefused, HostedUnavailable

REASON_PATTERN = r"^[a-z_.]{0,40}$"
GOOGLE_REASONS = frozenset({"accessNotConfigured", "SERVICE_DISABLED", "serviceDisabled", "apiDisabled",
                            "insufficientPermissions", "ACCESS_TOKEN_SCOPE_INSUFFICIENT", "forbidden",
                            "rateLimitExceeded", "userRateLimitExceeded", "quotaExceeded"})
DISABLED = frozenset({"accessNotConfigured", "SERVICE_DISABLED", "serviceDisabled", "apiDisabled"})
SCOPE = frozenset({"insufficientPermissions", "ACCESS_TOKEN_SCOPE_INSUFFICIENT"})
LIMIT = frozenset({"rateLimitExceeded", "userRateLimitExceeded", "quotaExceeded"})
RECONNECT = frozenset({"reconnect_required", "disconnected", "missing_scopes"})
OPERATOR = frozenset({"client_refused", "unsupported_scope"})

Audience = Literal["customer", "operator"]


class Reason(BaseModel):
    """Cause and steps for everyone; *operator* adds where the operator fixes it (never shown to customers)."""

    model_config = ConfigDict(frozen=True)
    cause: str
    steps: tuple[str, ...] = ()
    operator: tuple[str, ...] = ()
    retry: bool = False


# reason -> what happened, what the user can do and, for the operator, where it is fixed.
REASONS: dict[str, Reason] = {
    "api_disabled.google_tasks": Reason(
        cause="Google Tasks ist für diese Anmeldung noch nicht freigeschaltet.",
        steps=("Den Betreiber informieren; die bisherige Einstellung bleibt unverändert.",),
        operator=("Im Google-Cloud-Projekt der Anmeldung die Google Tasks API aktivieren (APIs und Dienste) und nach "
                  "einigen Minuten erneut verbinden.",), retry=True),
    "api_disabled.google_calendar": Reason(
        cause="Google Kalender ist für diese Anmeldung noch nicht freigeschaltet.",
        steps=("Den Betreiber informieren; die bisherige Einstellung bleibt unverändert.",),
        operator=("Im Google-Cloud-Projekt der Anmeldung die Google Calendar API aktivieren und nach einigen "
                  "Minuten erneut verbinden.",), retry=True),
    "api_disabled": Reason(
        cause="Eine benötigte Schnittstelle des Anbieters ist für diese Anmeldung nicht freigeschaltet.",
        steps=("Den Betreiber informieren; die bisherige Einstellung bleibt unverändert.",),
        operator=("Im Projekt des Anbieters die benötigte API aktivieren und erneut verbinden.",), retry=True),
    "scope_missing": Reason(
        cause="Bei der Anmeldung wurden nicht alle benötigten Berechtigungen erteilt.",
        steps=("Erneut verbinden und auf der Zustimmungsseite alle angefragten Berechtigungen auswählen.",),
        operator=("Prüfen, ob alle Scopes auf dem Zustimmungsbildschirm des OAuth-Clients eingetragen sind.",)),
    "provider_rejected": Reason(
        cause="Der Anbieter hat die neue Anmeldung abgelehnt.",
        steps=("Erneut verbinden; dabei das richtige Konto wählen.",)),
    "permission": Reason(
        cause="Das Konto hat keine Berechtigung für das gewählte Ziel.",
        steps=("Ein Ziel wählen, in das dieses Konto schreiben darf, oder mit einem anderen Konto verbinden.",)),
    "target_missing": Reason(
        cause="Das gewählte Ziel gibt es in diesem Konto nicht.",
        steps=("Erneut verbinden und ein vorhandenes Ziel auswählen.",)),
    "rate_limited": Reason(
        cause="Der Anbieter begrenzt gerade die Zahl der Anfragen.",
        steps=("Einige Minuten warten und dann fortsetzen.",), retry=True),
    "provider_unavailable": Reason(
        cause="Der Anbieter hat mit einem Fehler geantwortet.",
        steps=("Später fortsetzen; bleibt es dabei, erneut verbinden.",), retry=True),
    "auth_reconnect": Reason(
        cause="Die Freigabe beim Anbieter ist nicht mehr gültig oder unvollständig.",
        steps=("Erneut verbinden und alle angefragten Berechtigungen erteilen.",)),
    "auth_unavailable": Reason(
        cause="Der Inboxstride-Anmeldedienst ist gerade nicht erreichbar.",
        steps=("In einigen Minuten fortsetzen.",),
        operator=("Zustand des Anmeldedienstes prüfen (Container, nginx, Zertifikate der Instanz).",), retry=True),
    "auth_client": Reason(
        cause="Die Anmeldung ist beim Betreiber noch nicht vollständig eingerichtet.",
        steps=("Den Betreiber informieren.",),
        operator=("OAuth-Client und Fähigkeiten des Anmeldedienstes prüfen; gegebenenfalls den Anmeldedienst "
                  "aktualisieren.",)),
    "auth_refused": Reason(
        cause="Der Anmeldedienst hat diese Verbindung nicht angenommen.",
        steps=("Erneut verbinden.",),
        operator=("Im Ereignisprotokoll des Anmeldedienstes den Ablehnungsgrund zur Instanz prüfen.",)),
    "mailbox_refused": Reason(
        cause="Das Postfach hat die Anmeldung abgelehnt.",
        steps=("Beim Mailanbieter IMAP-Zugriff erlauben und erneut verbinden.",)),
    "config_changed": Reason(
        cause="Die Einrichtung wurde inzwischen an anderer Stelle geändert.",
        steps=("Die Seite neu laden und erneut verbinden.",)),
    "config_invalid": Reason(
        cause="Mit dieser Anmeldung wäre die Konfiguration nicht gültig.",
        steps=("Die übrigen Angaben der Einrichtung prüfen und speichern, dann erneut verbinden.",)),
    "session": Reason(
        cause="Die Sitzung ist abgelaufen oder gehört zu einem anderen Gerät.",
        steps=("Neu anmelden und den Vorgang fortsetzen.",)),
    "network": Reason(
        cause="Der Anbieter war über das Netzwerk nicht erreichbar.",
        steps=("Später fortsetzen.",), retry=True),
    "timeout": Reason(
        cause="Der Anbieter hat nicht rechtzeitig geantwortet.",
        steps=("Später fortsetzen.",), retry=True),
    "unknown": Reason(
        cause="Die Aktivierung ist aus einem nicht eingeordneten Grund gescheitert.",
        steps=("Fortsetzen oder erneut verbinden; die bisherige Einstellung bleibt unverändert.",),
        operator=("Im Anwendungsprotokoll die Zeile activation_transition mit dieser Auftragsnummer prüfen.",)),
}


def google_reason(response: httpx.Response) -> str | None:
    """Only an allow-listed reason from an untrusted Google error body (``errors`` or ``details``)."""
    try:
        body = response.json()
    except ValueError:
        return None
    error = body.get("error") if isinstance(body, dict) else None
    if not isinstance(error, dict):
        return None
    for key in ("errors", "details"):
        items = error.get(key)
        for item in items if isinstance(items, list) else ():
            if isinstance(item, dict) and item.get("reason") in GOOGLE_REASONS:
                return str(item["reason"])
    return None


def google_service(request: httpx.Request) -> str:
    host, path = request.url.host, request.url.path
    if host == "tasks.googleapis.com":
        return "google_tasks"
    if host == "www.googleapis.com" and path.startswith("/calendar/"):
        return "google_calendar"
    return ""


def _http(error: httpx.HTTPStatusError) -> str:
    status = error.response.status_code
    reason = google_reason(error.response) if error.request.url.host.endswith("googleapis.com") else None
    if reason in DISABLED:
        service = google_service(error.request)
        return "api_disabled." + service if service else "api_disabled"
    if reason in SCOPE:
        return "scope_missing"
    if status == 429 or reason in LIMIT:
        return "rate_limited"
    return {401: "provider_rejected", 403: "permission", 404: "target_missing"}.get(status, "provider_unavailable")


def activation_reason(error: BaseException) -> str:
    """The catalogue key for *error*, from its type and structured attributes only."""
    if isinstance(error, HostedRefused):
        if error.code in RECONNECT:
            return "auth_reconnect"
        if error.code == "temporarily_unavailable":
            return "auth_unavailable"
        return "auth_client" if error.code in OPERATOR else "auth_refused"
    if isinstance(error, HostedUnavailable):
        return "auth_unavailable"
    if isinstance(error, httpx.HTTPStatusError):
        return _http(error)
    if isinstance(error, (httpx.TimeoutException, TimeoutError)):
        return "timeout"
    if isinstance(error, imaplib.IMAP4.error) and not isinstance(error, imaplib.IMAP4.abort):
        return "mailbox_refused"
    if isinstance(error, (httpx.TransportError, ssl.SSLError, ConnectionError, socket.gaierror, imaplib.IMAP4.abort)):
        return "network"
    if isinstance(error, ConfigurationConflict):
        return "config_changed"
    if isinstance(error, ValidationError):
        return "config_invalid"
    if isinstance(error, PermissionError):
        return "session"
    return "unknown"


# 9.4: short cause of a failed access check of a running service, shown on the status page.
ACCESS_CAUSES: dict[str, str] = {
    "target_pending": "angemeldet, aber noch kein Ziel gewählt – in der Einrichtung das Ziel auswählen",
    "login_rejected": "Anmeldung abgelehnt – Zugangsdaten erneuern oder erneut verbinden",
    "api_disabled": "Schnittstelle im Projekt des Anbieters nicht aktiviert",
    "permission": "keine Berechtigung für das gewählte Ziel",
    "target_missing": "Ziel nicht gefunden – Auswahl prüfen",
    "read_only": "Ziel schreibgeschützt – ein beschreibbares Ziel wählen",
    "auth_reconnect": "Freigabe nicht mehr gültig – erneut verbinden",
    "scope_missing": "Berechtigung fehlt – erneut verbinden und alle Berechtigungen erteilen",
    "auth_unavailable": "Anmeldedienst nicht erreichbar",
    "network": "Dienst nicht erreichbar",
    "timeout": "Zeitüberschreitung",
}


def access_cause(error: BaseException) -> str:
    """A key of ACCESS_CAUSES for a failed access check; empty when the type tells nothing more."""
    if isinstance(error, TargetPending):
        return "target_pending"
    if isinstance(error, OAuthTokenError) and error.reason == "scope":
        return "scope_missing"  # 9.9.0: a missing right, not a refused renewal
    if isinstance(error, AuthenticationError):
        return "login_rejected"
    if isinstance(error, TargetAccessError):
        return {"api_disabled": "api_disabled", "forbidden": "permission",
                "read_only": "read_only"}.get(error.reason, "target_missing")
    if isinstance(error, ExternalUnavailable) and not isinstance(error, HostedUnavailable):
        return "network"
    reason = activation_reason(error)
    return reason if reason in ACCESS_CAUSES else ""


def reason_texts(reason: str, audience: Audience) -> tuple[str, tuple[str, ...]]:
    """German cause and steps for *audience*; unknown or empty reasons read as ``unknown`` (old journals)."""
    entry = REASONS.get(reason) or REASONS["unknown"]
    return entry.cause, entry.steps + (entry.operator if audience == "operator" else ())


__all__ = ["ACCESS_CAUSES", "DISABLED", "REASONS", "REASON_PATTERN", "Reason", "access_cause", "activation_reason",
           "google_reason", "google_service", "reason_texts"]
