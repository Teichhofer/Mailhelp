"""9.11.4: read and append the state of learned sender rules; every change holds the store lock."""
from __future__ import annotations

from ..domain.learned_rules import MAX_DISMISSED, MAX_JOURNAL, LearnedRuleEvent, LearnedRuleState
from .storage import JsonStore

STATE = "learned-sender-rules"


def load(store: JsonStore) -> LearnedRuleState:
    return store.peek_model(STATE, LearnedRuleState) or LearnedRuleState()


def record(store: JsonStore, event: LearnedRuleEvent, *, dismiss: str | None = None) -> LearnedRuleState:
    """Append *event* (the newest 200 are kept) and, for a rejection, remember the candidate."""
    with store.locked():
        current = load(store)
        dismissed = current.dismissed if dismiss is None or dismiss in current.dismissed else (
            [*current.dismissed, dismiss][-MAX_DISMISSED:])
        result = LearnedRuleState(dismissed=dismissed, journal=[*current.journal, event][-MAX_JOURNAL:])
        store.save(STATE, result.model_dump(mode="json"))
        return result


__all__ = ["STATE", "load", "record"]
