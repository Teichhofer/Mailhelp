"""9.12.3 (Planung 9.12, AP 42): the steps of a complex task, written after the task itself.

Google Tasks and Todoist keep steps below a task (``parent``, ``parent_id``); every other task service gets them
as a list in the task's text, written with the task in one operation. Each step written on its own carries the
key of the confirmed version followed by the step's stable key (``mailhelp:<mail>:<proposal>:v<version>:<step>``)
and is recorded on the proposal after the request: ``writing`` before, ``created`` with the entry's id after.

A step is written only while the confirmation is still valid, and an unrecorded step is first looked up by its
key. A step whose request may have reached the service (``writing``, ``uncertain``) is only ever looked up, never
sent again; one found is recorded, one not found stays unclear. A change of the list makes a new version that
needs its own confirmation, so an older confirmation never writes a changed list.
"""
from __future__ import annotations

from collections.abc import Callable
from typing import Any, Protocol, runtime_checkable

import httpx

from ..domain.proposal import Proposal, ProposalKind, ProposalStatus, SubtaskResult
from ..llm.adapter import PermanentError, UncertainWriteError

# The services whose tasks can hold steps below them; the binding a proposal carries (``target_provider``).
HIERARCHICAL = frozenset({"google_tasks", "todoist"})
FLAT_HEADING = "Teilschritte:"


@runtime_checkable
class StepWriter(Protocol):
    """A task service that keeps steps below a task."""

    def reconcile(self, key: str) -> dict[str, Any] | None: ...
    def create_step(self, parent_id: str, title: str, key: str, previous: str | None) -> dict[str, Any]: ...


def version_key(proposal: Proposal) -> str:
    return f"mailhelp:{proposal.source_mail_id}:{proposal.id}:v{proposal.version}"


def step_key(proposal: Proposal, step: str) -> str:
    return f"{version_key(proposal)}:{step}"


def flat_text(proposal: Proposal) -> str:
    """The task's text for a service without steps: the description, then one line per step."""
    if not proposal.subtasks:
        return proposal.description
    lines = "\n".join(f"- {item.title}" for item in proposal.subtasks)
    return "\n\n".join(filter(None, (proposal.description.strip(), f"{FLAT_HEADING}\n{lines}")))


def pending(proposal: Proposal) -> bool:
    """Steps still to write or to look up after the task was created."""
    if proposal.kind != ProposalKind.TASK or proposal.status != ProposalStatus.CREATED or not proposal.subtasks:
        return False
    return any(proposal.subtask_results.get(item.key) is None
               or proposal.subtask_results[item.key].state in {"writing", "uncertain"}
               for item in proposal.subtasks)


def _with(proposal: Proposal, key: str, result: SubtaskResult) -> Proposal:
    return proposal.model_copy(update={"subtask_results": {**proposal.subtask_results, key: result}})


def complete(proposal: Proposal, writer: object, persist: Callable[[Proposal], None],
             authorize: Callable[[Proposal], bool]) -> Proposal:
    """Write the steps still missing below the created task, each at most once."""
    if not isinstance(writer, StepWriter) or not getattr(writer, "supports_steps", False):
        # The steps went into the task's text with the task itself.
        written = proposal.model_copy(update={"subtask_results": {
            item.key: SubtaskResult(state="in_text") for item in proposal.subtasks}})
        persist(written)
        return written
    parent = proposal.external_id
    assert parent is not None  # a created task always carries its id
    previous: str | None = None
    for item in proposal.subtasks:
        recorded, key = proposal.subtask_results.get(item.key), step_key(proposal, item.key)
        if recorded is not None and recorded.state in {"created", "blocked", "failed"}:
            previous = recorded.external_id or previous
            continue
        if recorded is None and not authorize(proposal):
            # The confirmation is no longer valid: nothing more is written for this version.
            proposal = proposal.model_copy(update={"subtask_results": {
                **proposal.subtask_results,
                **{other.key: SubtaskResult(state="blocked") for other in proposal.subtasks
                   if other.key not in proposal.subtask_results}}})
            persist(proposal)
            return proposal
        found = writer.reconcile(key)
        if found is not None:
            previous = str(found["id"])
            proposal = _with(proposal, item.key, SubtaskResult(state="created", external_id=previous))
            persist(proposal)
            continue
        if recorded is not None:
            # The request may have arrived; it is never sent again, only looked up on the next pass.
            if recorded.state != "uncertain":
                proposal = _with(proposal, item.key, SubtaskResult(state="uncertain"))
                persist(proposal)
            continue
        proposal = _with(proposal, item.key, SubtaskResult(state="writing"))
        persist(proposal)
        proposal = _with(proposal, item.key, _send(writer, parent, item.title, key, previous))
        persist(proposal)
        previous = proposal.subtask_results[item.key].external_id or previous
    return proposal


def _send(writer: StepWriter, parent: str, title: str, key: str, previous: str | None) -> SubtaskResult:
    try:
        result = writer.create_step(parent, title, key, previous)
    except (UncertainWriteError, httpx.TimeoutException, httpx.TransportError):
        return SubtaskResult(state="uncertain")
    except (PermanentError, httpx.HTTPStatusError):
        return SubtaskResult(state="failed")
    return SubtaskResult(state="created", external_id=str(result["id"]))


def counts(proposal: Proposal) -> dict[str, int]:
    """How many steps are in each state; a step without a result counts as open."""
    found: dict[str, int] = {}
    for item in proposal.subtasks:
        recorded = proposal.subtask_results.get(item.key)
        state = recorded.state if recorded is not None else "open"
        found[state] = found.get(state, 0) + 1
    return found
