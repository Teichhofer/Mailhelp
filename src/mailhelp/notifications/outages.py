"""Durable per-connection incident identity. No mail or server text in the queue."""
from __future__ import annotations

import hashlib
from datetime import datetime, timedelta
from typing import Any

from ..config.notifications import effective_profile
from ..support.connection_health import current


def due(runtime: Any) -> dict[str, int]:
    store = runtime.app.store
    now = runtime.queue.clock()
    delay = timedelta(minutes=effective_profile(runtime.app.settings).delivery.outage_minutes)
    active: dict[str, tuple[datetime, int]] = {}

    def mailbox_for(profile: int) -> int:
        return next((b.id for b in runtime.app.settings.imap.enabled_mailboxes()
                     if b.target_profile == profile), 1)

    for problem in current(store):
        number = problem.number or 1
        mailbox = problem.service == "imap" or ":mailbox-" in problem.key
        box = number if mailbox else mailbox_for(number)
        active[f"{problem.service}:{number}"] = problem.first_seen, box
    archive = getattr(runtime.site, "archive", None)
    metrics = getattr(archive, "metrics", None)
    accounts = metrics.runtime().get("accounts", {}) if metrics else {}
    with store.locked():
        previous = store.load("connection-outages", {})
        starts = dict(previous)
        for key, observed in accounts.items():
            service, _, raw = key.partition(":")
            if service == "telegram":
                continue
            if observed["status"] == "failed":
                starts.setdefault(key, observed["checked_at"])
                box = int(raw) if service == "imap" else mailbox_for(int(raw))
                since = datetime.fromisoformat(starts[key])
                signed_out, box = active.get(key, (since, box))
                active[key] = min(since, signed_out), box
            else:
                starts.pop(key, None)
        if starts != previous:
            store.save("connection-outages", starts)
    return {"outage:" + hashlib.sha256(f"{key}:{start.isoformat()}".encode()).hexdigest(): mailbox
            for key, (start, mailbox) in active.items() if now - start >= delay}
