"""9.9.2 (AP 04): one diagnosis per error code – affected function, effect and next step, German and English.

Notices, the status page and the report of a failed mail name a problem by a stable code. This catalogue
turns each code into the same four parts everywhere: the code, the affected function, the effect and the
next step. ``operator`` adds where the operator repairs it; customers never see it. A code without an
entry gets a neutral diagnosis that claims no cause.

The texts are fixed; nothing here quotes a provider answer, an exception text, an address or a token, so
neither the customer view nor a copied report can carry a technical secret.
"""
from __future__ import annotations

from dataclasses import dataclass

import httpx

from ..domain.processing import ProcessingErrorCode, ProcessingStage
from ..i18n import msg


@dataclass(frozen=True)
class Diagnosis:
    code: str
    function: str
    effect: str
    remedy: str
    operator: str = ""

    def steps(self, *, operator: bool) -> str:
        """The next step; for the operator also where it is repaired."""
        return f"{self.remedy} {self.operator}" if operator and self.operator else self.remedy


_SIGN_IN = msg("Anmeldung beim Anbieter")
_TARGET = msg("Gewähltes Ziel (Kalender oder Aufgabenliste)")
_ANALYSIS = msg("KI-Auswertung der Mail")
_MAIL = msg("Verarbeitung der Mail")
_TARGETS_STOPPED = msg("Abgleich und Änderungen der damit verbundenen Kalender und Aufgabenlisten sind nicht möglich.")
_MAIL_STOPPED = msg("Diese Mail wird nicht weiter ausgewertet; andere Mails laufen weiter.")


def _d(code: str, function: str, effect: str, remedy: str, operator: str = "") -> tuple[str, Diagnosis]:
    return code, Diagnosis(code, function, effect, remedy, operator)


DIAGNOSES: dict[str, Diagnosis] = dict((
    # Sign-in (9.9.0)
    _d("refresh_denied", _SIGN_IN, _TARGETS_STOPPED,
       msg("Die Freigabe gilt nicht mehr. Erneut verbinden und dasselbe Konto wählen.")),
    _d("auth_reconnect", _SIGN_IN, _TARGETS_STOPPED,
       msg("Die Freigabe gilt nicht mehr. Erneut verbinden und dasselbe Konto wählen.")),
    _d("login_rejected", _SIGN_IN, _TARGETS_STOPPED,
       msg("Zugangsdaten prüfen oder erneut verbinden.")),
    _d("scope_missing", _SIGN_IN, _TARGETS_STOPPED,
       msg("Erneut verbinden und auf der Zustimmungsseite alle angefragten Berechtigungen erteilen.")),
    _d("api_disabled", _SIGN_IN, _TARGETS_STOPPED, msg("Den Betreiber informieren."),
       msg("Im Projekt des Anbieters die benötigte Schnittstelle aktivieren und nach einigen Minuten erneut prüfen.")),
    # Target (9.9.1)
    _d("target_pending", _TARGET, _TARGETS_STOPPED, msg("Unter Zielprofile ein Ziel auswählen.")),
    _d("target_missing", _TARGET, _TARGETS_STOPPED,
       msg("Das gewählte Ziel wurde gelöscht oder ist nicht mehr sichtbar. Ein vorhandenes Ziel auswählen.")),
    _d("read_only", _TARGET, _TARGETS_STOPPED, msg("Ein Ziel auswählen, in das dieses Konto schreiben darf.")),
    _d("permission", _TARGET, _TARGETS_STOPPED,
       msg("Ein Ziel wählen, in das dieses Konto schreiben darf, oder mit einem anderen Konto verbinden.")),
    _d("permission_denied", _TARGET, _TARGETS_STOPPED,
       msg("Ein Ziel wählen, in das dieses Konto schreiben darf, oder mit einem anderen Konto verbinden.")),
    # AI requests (9.9.2): the provider's HTTP status tells apart what a retry cannot fix.
    _d("llm_request_invalid", _ANALYSIS, msg("Diese Mail wird nicht ausgewertet; eine Wiederholung allein ändert "
                                             "nichts. Andere Mails laufen weiter."),
       msg("Den Betreiber informieren; die Mail bleibt erhalten."),
       msg("Der KI-Anbieter hat die Anfrage als ungültig abgelehnt. Modell und Parameter des genannten Schritts in "
           "prompts.yaml prüfen, etwa ein nicht unterstütztes Antwortschema, dann erneut versuchen.")),
    _d("llm_credentials_refused", _ANALYSIS, msg("Keine Mail wird ausgewertet, bis der Zugang wieder gilt."),
       msg("Den Betreiber informieren."),
       msg("Den KI-Schlüssel (OPENROUTER_API_KEY) prüfen oder erneuern, dann erneut versuchen.")),
    _d("llm_credit_exhausted", _ANALYSIS, msg("Keine Mail wird ausgewertet, bis wieder Guthaben vorhanden ist."),
       msg("Den Betreiber informieren."), msg("Guthaben beim KI-Anbieter aufladen, dann erneut versuchen.")),
    # Processing codes (7.3): the advice of the failure report, with function and effect.
    _d(ProcessingErrorCode.MESSAGE_NOT_FOUND.value, _MAIL, _MAIL_STOPPED,
       msg("Die Mail wurde gelöscht oder verschoben. Vorhandene Vorschläge bleiben erhalten; bei Bedarf manuell "
           "prüfen.")),
    _d(ProcessingErrorCode.ANALYSIS_DATA_REMOVED.value, _MAIL, _MAIL_STOPPED,
       msg("Die Mail kann nicht fortgesetzt werden; bei Bedarf ablegen und den Vorgang von Hand erledigen.")),
    _d(ProcessingErrorCode.MIME_LIMIT_EXCEEDED.value, _MAIL, _MAIL_STOPPED,
       msg("Grenzen unter Einstellungen → Aufrufbudget und Mailgrenzen prüfen oder die Mail ablegen.")),
    _d(ProcessingErrorCode.LLM_SCHEMA_VALIDATION_EXHAUSTED.value, _ANALYSIS, _MAIL_STOPPED,
       msg("Später erneut versuchen; bleibt es dabei, das Modell des genannten Schritts prüfen.")),
    _d(ProcessingErrorCode.PROVIDER_RESPONSE_INVALID.value, _ANALYSIS, _MAIL_STOPPED,
       msg("Später erneut versuchen; der Anbieter war vermutlich vorübergehend gestört.")),
    _d(ProcessingErrorCode.INVALID_JSON.value, _ANALYSIS, _MAIL_STOPPED,
       msg("Später erneut versuchen; bleibt es dabei, das Modell des genannten Schritts prüfen.")),
    _d(ProcessingErrorCode.SCHEMA_VALIDATION_FAILED.value, _ANALYSIS, _MAIL_STOPPED,
       msg("Später erneut versuchen; bleibt es dabei, das Modell des genannten Schritts prüfen.")),
    _d(ProcessingErrorCode.PERMANENT_ADAPTER_ERROR.value, _MAIL, _MAIL_STOPPED,
       msg("Zugangsdaten und Kontostand beim Anbieter prüfen (Diagnose), dann erneut versuchen.")),
    _d(ProcessingErrorCode.LLM_RATE_LIMITED.value, _ANALYSIS, msg("Die Auswertung wartet auf das Abfragelimit."),
       msg("Mailhelp versucht es automatisch erneut, sobald das Abfragelimit es zulässt.")),
    _d(ProcessingErrorCode.INTERNAL_ERROR.value, _MAIL, _MAIL_STOPPED,
       msg("Erneut versuchen; bleibt der Fehler, den kopierten Bericht für die Fehlersuche verwenden.")),
))

# Unknown cause: name no cause that was not found, say what is certain and how to go on.
UNKNOWN = Diagnosis("unknown", msg("Mailhelp"),
                    msg("Der betroffene Vorgang ist angehalten; Mailhelp hat dabei nichts geschrieben."),
                    msg("Die Ursache ließ sich nicht eindeutig zuordnen. Erneut versuchen; bleibt es dabei, den "
                        "kopierten Bericht an den Betreiber geben."),
                    msg("Im Anwendungsprotokoll die Zeile zu diesem Zeitpunkt prüfen."))

# 9.9.2: the HTTP status of a refused AI request; every other status keeps the generic code.
LLM_CAUSES = {400: "llm_request_invalid", 404: "llm_request_invalid", 413: "llm_request_invalid",
              422: "llm_request_invalid", 401: "llm_credentials_refused", 403: "llm_credentials_refused",
              402: "llm_credit_exhausted"}
LLM_STAGES = frozenset({ProcessingStage.RELEVANCE, ProcessingStage.SUMMARY, ProcessingStage.ACTION_DETECTION,
                        ProcessingStage.ACTION_ROUTER, ProcessingStage.TASK_EXTRACTION,
                        ProcessingStage.EVENT_EXTRACTION})


def diagnose(code: str) -> Diagnosis:
    return DIAGNOSES.get(code, UNKNOWN)


def llm_cause(error: BaseException, stage: ProcessingStage) -> str | None:
    """The typed cause of a permanently refused AI request, from the HTTP status alone."""
    if stage not in LLM_STAGES:
        return None
    cause = error.__cause__
    if isinstance(cause, httpx.HTTPStatusError):
        return LLM_CAUSES.get(cause.response.status_code)
    return None


__all__ = ["DIAGNOSES", "LLM_CAUSES", "LLM_STAGES", "UNKNOWN", "Diagnosis", "diagnose", "llm_cause"]
