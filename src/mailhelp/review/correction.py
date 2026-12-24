"""Version-bound Google Calendar correction. A lost response only allows reconciliation."""
from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any

from .. import state_names
from ..domain.proposal import Proposal, ProposalStatus
from ..domain.verification import VerificationState, WriteVerification, operation_id
from ..external.http_writer import HttpWriter
from ..external.roles import provider_key
from ..i18n import de
from ..persistence.archive import record_event
from ..persistence.storage import JsonStore
from .commands import ReviewCommand
from .errors import StaleCommand
from .results import ResultStatus, ReviewResult

if TYPE_CHECKING:
    from .service import ReviewService


def offer(store: JsonStore, proposal: Proposal, minutes: int) -> dict[str, Any] | None:
    uid = operation_id(proposal.source_mail_id, proposal.id, proposal.version, "update")
    record = store.peek_model(state_names.write_verification(uid), WriteVerification)
    data = store.peek("correction-" + uid)
    if (proposal.status != ProposalStatus.CREATED or not data or not record
            or record.state != VerificationState.VERIFIED or not record.receipt
            or record.receipt.external_id != proposal.external_id or proposal.target_event_id != proposal.external_id
            or datetime.now(UTC) > record.receipt.written_at + timedelta(minutes=minutes)):
        return None
    digest = hashlib.sha256(json.dumps([uid, data["before"], data["after"], data["etag"]],
                                       sort_keys=True).encode()).hexdigest()
    return dict(data, digest=digest, record=record)


def execute(service: ReviewService, command: ReviewCommand) -> ReviewResult:
    controller = service.controller
    store = controller.store
    assert command.proposal_id is not None
    proposal = controller.repository.load_current(command.mail_id, command.proposal_id)
    if not proposal or proposal.version != command.version or controller.test_mode:
        raise StaleCommand(de("Vorschlag inzwischen geändert oder nicht gefunden"))
    data = offer(store, proposal, service._removal_window_minutes())
    if not data or data["digest"] != command.proposal_hash:
        raise StaleCommand(de("Korrektur nicht mehr verfügbar."))
    record = data.pop("record")
    key = "undo-" + data.pop("digest")
    name = "correction-" + record.id
    writer = service._writer_for(proposal)
    if (not isinstance(writer, HttpWriter) or writer.service != "google_calendar"
            or writer.target != record.target.container or writer.target_profile != record.target.profile
            or provider_key(writer) != record.target.provider):
        raise StaleCommand(de("Ziel geändert."))
    uid = record.receipt.external_id
    uncertain = ReviewResult(status=ResultStatus.WRITE_UNCERTAIN, message=de("Korrektur beim Anbieter prüfen."))
    try:
        if writer.account_binding() != record.target.account:
            raise StaleCommand(de("Ziel geändert."))
        tag, marker, actual = writer.change_state(uid)
        if marker != key:
            if data.get("sent"):
                return uncertain
            if tag != data["etag"] or marker != record.idempotency_key:
                raise StaleCommand(de("Termin inzwischen geändert."))
            body = {**data["before"], "extendedProperties": {"private": {"mailhelp_key": key}}}
            with store.locked():
                if not service._authorized(command):
                    return ReviewResult(status=ResultStatus.UNAUTHORIZED, message=de("Nicht autorisiert."))
                if (controller.repository.load_current(command.mail_id, command.proposal_id) != proposal
                        or not offer(store, proposal, service._removal_window_minutes())
                        or store.load(name) != data):
                    raise StaleCommand(de("Korrektur nicht mehr verfügbar."))
                store.save(name, dict(data, sent=True))
            writer.conditional_change(uid, tag, body, key)
            tag, marker, actual = writer.change_state(uid)
        if marker != key or any(actual.get(field) != value for field, value in data["before"].items()):
            return uncertain
    except StaleCommand:
        raise
    except Exception:
        return uncertain
    record_event(store, proposal, "undo_change", command.source.value, key)
    store.delete(name)
    return ReviewResult(status=ResultStatus.DONE, message=de("Terminänderung zurückgenommen."))
