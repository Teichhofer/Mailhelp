"""A changed access invalidates old consent and cached target facts at the runtime boundary."""
from typing import Any

from .. import state_names
from ..config import Settings
from ..domain.proposal import Proposal, invalidate_creation_permissions, required_revision_questions
from ..mailbox.mailbox_settings import target_profiles
from ..persistence.storage import CorruptState


def invalidate(store: Any, settings: Settings, number: int, roles: set[str]) -> None:
    target = target_profiles(settings)[number]
    for name in store.names("proposal-"):
        if state_names.is_proposal_snapshot(name):
            continue
        try:
            proposal = store.peek_model(name, Proposal)
        except CorruptState:
            continue  # damaged proposals are never executable; do not block another profile's access
        if proposal is None or proposal.target_profile != number or proposal.status not in {
                "pending_confirmation", "needs_clarification", "confirmed"}:
            continue
        role = "tasks" if proposal.kind == "task" else "calendar"
        binding = target.task_binding if role == "tasks" else target.calendar_binding
        destination = target.task_target if role == "tasks" else target.calendar_target
        if role not in roles or (proposal.target_provider, proposal.target) == (binding, destination):
            continue
        if not (proposal.status == "confirmed" or proposal.confirmed_web_actor or proposal.target_event_id
                or proposal.duplicate_match or proposal.matching_candidates or proposal.time_changes
                or proposal.is_cancellation or proposal.duplicate_check_failed
                or proposal.explicit_create_fallback_confirmed or proposal.explicit_non_binding_create_confirmed
                or proposal.explicit_duplicate_create_confirmed_version is not None):
            continue
        changed = invalidate_creation_permissions(proposal.model_copy(update={
            "version": proposal.version + 1, "status": "pending_confirmation", "target_event_id": None,
            "duplicate_match": None, "matching_candidates": [], "time_changes": [], "is_cancellation": False,
            "duplicate_check_failed": False}))
        questions = list(dict.fromkeys([*changed.open_questions, *required_revision_questions(changed)]))
        changed = Proposal.model_validate({**changed.model_dump(), "open_questions": questions,
            "status": "needs_clarification" if questions else "pending_confirmation"})
        store.save(name, changed.model_dump(mode="json"))
        store.save(state_names.proposal(changed.source_mail_id, changed.id, changed.version),
                   changed.model_dump(mode="json"))
