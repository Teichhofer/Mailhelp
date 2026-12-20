"""Synthetic sender rules and messages for mail processing."""
from datetime import UTC, datetime

from mailhelp.config import Topic
from mailhelp.domain.relevance import IrrelevantSenders, SenderRule

NOW = datetime(2026, 11, 17, 12, tzinfo=UTC)
TOPICS = [Topic(id="schule", name="Schule", enabled=True, description="Schule"),
          Topic(id="aus", name="Aus", enabled=False, description="Aus")]


def rule(kind, value, action="ignore", **fields):
    return SenderRule(id=SenderRule.identity(kind, value, None), kind=kind, value=value, action=action,
                      created_at=NOW, **fields)


def raw(sender, subject="Hallo", extra=b"", uid=1):
    return (f"From: {sender}\nSubject: {subject}\nMessage-ID: <m{uid}@example.test>\n".encode()
            + extra + b"\nBitte bis Freitag das Formular abgeben.")


def rules(store, *items, **fields):
    store.save("irrelevant-senders", IrrelevantSenders(rules=list(items), **fields).model_dump(mode="json"))
