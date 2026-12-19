"""9.11.5: the allowed sources of archive questions; every change checks the page's revision and a one-time key."""
from __future__ import annotations

import re

from ..domain.archive_questions import KEYS, ArchiveSources
from .storage import JsonStore

STATE = "archive-question-sources"
KEY = re.compile(r"^[A-Za-z0-9_-]{8,80}$")


class Stale(ValueError):
    """The page was built on an older revision."""


def load(store: JsonStore) -> ArchiveSources:
    return store.peek_model(STATE, ArchiveSources) or ArchiveSources()


def change(store: JsonStore, *, revision: int, key: str, mailboxes: list[int], every: bool, back: int,
           ahead: int) -> ArchiveSources:
    """Save the allowed sources; a repeated key changes nothing, an older revision is refused."""
    if not KEY.fullmatch(key):
        raise ValueError("Einmalschlüssel fehlt")
    with store.locked():
        current = load(store)
        if key in current.keys:
            return current
        if revision != current.revision:
            raise Stale(STATE)
        result = ArchiveSources(revision=current.revision + 1, all_mailboxes=every, mailboxes=sorted(set(mailboxes)),
                                months_back=back, months_ahead=ahead, keys=[*current.keys, key][-KEYS:])
        store.save(STATE, result.model_dump(mode="json"))
        return result


__all__ = ["STATE", "Stale", "change", "load"]
