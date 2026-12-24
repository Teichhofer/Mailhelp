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
    for problem in current(store):
        number = problem.number or 1
        mailbox = problem.service == "imap" or ":mailbox-" in problem.key
        box = number if mailbox else next((b.id for b in runtime.app.settings.imap.enabled_mailboxes()
                                           if b.target_profile == number), 1)
        active[f"{problem.service}:{problem.key}"] = problem.first_seen, box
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
                if not any(k.startswith(service + ":") and b == int(raw) for k, (_, b) in active.items()):
                    active[key] = datetime.fromisoformat(starts[key]), int(raw) if service == "imap" else 1
            else:
                starts.pop(key, None)
        if starts != previous:
            store.save("connection-outages", starts)
    return {"outage:" + hashlib.sha256(f"{key}:{start.isoformat()}".encode()).hexdigest(): mailbox
            for key, (start, mailbox) in active.items() if now - start >= delay}
