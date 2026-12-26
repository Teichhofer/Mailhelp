"""Only field classes from the actual outbound payload, never values or provider text."""
from __future__ import annotations

from typing import Any

from ..i18n import msg

KINDS = {
    "mail": msg("Mailinhalt"), "attachments": msg("Anhangsdaten"), "images": msg("Bilddaten"),
    "context": msg("Persönlicher Kontext"), "learning": msg("Lerndaten"), "archive": msg("Archivfrage"),
    "decision": msg("Entscheidungsdaten"), "other": msg("Weitere Eingaben"),
}
FIELDS = {
    "mail": {"mail", "headers", "subject", "mail_text", "mail_body", "body", "text", "mails"},
    "attachments": {"attachments", "extracted_attachments", "attachment", "filename"},
    "context": {"context", "personal_context", "user_instructions", "instructions", "conversation",
                "history", "aliases"},
    "decision": {"decisions", "proposal", "questions", "state", "task", "event", "incoming", "proposal_fields",
                 "authorized_answer", "normalized_answer"},
}


def kinds(payload: dict[str, Any], stage: str, images: object = None) -> list[str]:
    fields: set[str] = set()
    todo: list[Any] = [payload]
    while todo:
        node = todo.pop()
        if isinstance(node, dict):
            fields.update(key for key, value in node.items() if value)
            todo.extend(node.values())
        elif isinstance(node, list):
            todo.extend(node)
    found = {kind for kind, keys in FIELDS.items() if fields & keys}
    if images:
        found.add("images")
    if "learn" in stage:
        found.add("learning")
    if stage == "archive_question":
        found.add("archive")
    return sorted(found or {"other"})
