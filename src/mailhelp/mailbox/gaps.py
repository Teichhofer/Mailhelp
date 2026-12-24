"""Compare actual SEARCH responses to the durable evidence, never infer missing UIDs."""
from __future__ import annotations

import hashlib
from datetime import UTC, datetime
from typing import Any

from .. import state_names
from ..persistence.storage import JsonStore


def compare(account: str, folder: str, generation: int, visible: set[int], pending: set[int],
            evidence: set[str], excluded: set[int]) -> dict[str, Any]:
    eligible = visible - excluded
    waiting = eligible & pending
    missing = []
    for uid in sorted(eligible - waiting):
        identity = f"{account}:{folder}:{generation}:{uid}"
        key = hashlib.sha256(identity.encode()).hexdigest()[:24]
        if state_names.mail(key) not in evidence:
            missing.append(uid)
    return dict(generation=generation, waiting=len(waiting), excluded=len(visible - eligible),
                processed=len(eligible) - len(waiting) - len(missing), missing=missing)


def record(store: JsonStore, number: int, account: str, folder: str,
           inventory: tuple[int, set[int], set[int]] | None, start: int = 0) -> None:
    result: dict[str, Any] = {}
    if inventory is not None:
        generation, visible, pending = inventory
        result = compare(account, folder, generation, visible, pending, set(store.names("mail-")),
                         {uid for uid in visible if uid <= start})
    with store.locked():
        data = store.load("folder-inventory", {})
        data.setdefault(str(number), {})[folder] = dict(result, checked=datetime.now(UTC).isoformat())
        store.save("folder-inventory", data)
