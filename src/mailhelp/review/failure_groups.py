"""9.9.3 (AP 07): failed mails grouped by service, mailbox, processing stage and stable cause.

The failure list names many mails that failed for the same reason. A group collects them by the
mailbox (and with it the target profile of 3.2), the processing stage, the service that stage uses and
the stable cause from ``error_reporting.failure_cause``. Each instance keeps its own state, so groups
never mix instances. A cause that was not found stays its own code (``internal_error``,
``permanent_adapter_error``); it is never attached to a group with a known cause.

Groups are computed from the same index entries as the single list, so after a repair the count of a
group and the length of its filtered list are always the same number.
"""
from __future__ import annotations

import hashlib
from typing import Any

from ..domain.processing import ProcessingStage
from ..i18n import msg

# The service a processing stage depends on; a failure there points to that service first.
SERVICES: dict[str, str] = {
    ProcessingStage.PREPARATION.value: msg("Postfach"),
    ProcessingStage.RELEVANCE.value: msg("KI-Dienst"),
    ProcessingStage.SUMMARY.value: msg("KI-Dienst"),
    ProcessingStage.ACTION_DETECTION.value: msg("KI-Dienst"),
    ProcessingStage.ACTION_ROUTER.value: msg("KI-Dienst"),
    ProcessingStage.TASK_EXTRACTION.value: msg("KI-Dienst"),
    ProcessingStage.EVENT_EXTRACTION.value: msg("KI-Dienst"),
    ProcessingStage.DUPLICATE_PRECHECK.value: msg("Kalender und Aufgabenlisten"),
    ProcessingStage.SUMMARY_NOTIFICATION.value: msg("Benachrichtigung"),
    ProcessingStage.PROPOSAL_NOTIFICATION.value: msg("Benachrichtigung"),
}
INTERNAL = msg("Mailhelp")

# Causes that are no processing error code: the typed refusals of an AI request (9.9.2).
CAUSE_LABELS: dict[str, str] = {
    "llm_request_invalid": msg("KI-Anfrage ungültig"),
    "llm_credentials_refused": msg("KI-Zugang abgelehnt"),
    "llm_credit_exhausted": msg("KI-Guthaben aufgebraucht"),
}


def service(stage: str) -> str:
    return SERVICES.get(stage, INTERNAL)


def group_id(stage: str, cause: str, account: str) -> str:
    """A short, stable id for links; it carries no address or other content."""
    return hashlib.sha256(f"{stage}\x1f{cause}\x1f{account}".encode()).hexdigest()[:12]


def failure_groups(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The groups of every failed index entry, largest and most recent first."""
    groups: dict[str, dict[str, Any]] = {}
    for item in items:
        if not item["failed"]:
            continue
        group = groups.setdefault(item["group"], {
            "id": item["group"], "stage": item["error_stage"], "cause": item["error_cause"],
            "account": item["account"], "service": service(item["error_stage"]), "count": 0, "last": ""})
        group["count"] += 1
        group["last"] = max(group["last"], item["error_at"])
    recent = sorted(groups.values(), key=lambda group: (group["last"], group["id"]), reverse=True)
    return sorted(recent, key=lambda group: -group["count"])


__all__ = ["CAUSE_LABELS", "INTERNAL", "SERVICES", "failure_groups", "group_id", "service"]
