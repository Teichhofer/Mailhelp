"""Shared, restart-safe IMAP APPEND for reply and briefing drafts. No SMTP capability."""
from __future__ import annotations

import imaplib
from collections.abc import Callable
from typing import Any, cast

from .draft_folders import choose_drafts_folder, listed_folders
from .imap import mailbox_argument


def _has_match(status: str, matches: object) -> bool:
    """Only an explicit empty SEARCH response proves absence after a lost APPEND."""
    if status == "OK" and isinstance(matches, list) and len(matches) == 1 and isinstance(matches[0], bytes):
        line = matches[0]
        if line == b"":
            return False
        if all(uid.isdigit() and not uid.startswith(b"0") and len(uid) <= 10 and int(uid) <= 4294967295
               for uid in line.split(b" ")):
            return True
    raise ValueError("Entwurfsabgleich nicht möglich")


class ImapDraftWriter:
    @staticmethod
    def folder(connection: imaplib.IMAP4, configured: str, record: dict[str, Any]) -> str | bytes:
        conn = cast(Any, connection)
        pinned = record.get("folder") if record.get("status") == "uncertain" else None
        preferred = pinned or configured
        folder = mailbox_argument(preferred)
        status, _ = conn.select(folder, readonly=True)
        if status != "OK":
            if pinned:
                raise ValueError("Bisheriger Entwurfsordner nicht verfügbar; Schreibresultat bleibt unklar")
            chosen = choose_drafts_folder(preferred, listed_folders(connection))
            if chosen is None or chosen == preferred:
                raise ValueError("Entwurfsordner nicht verfügbar")
            folder = mailbox_argument(chosen)
            status, _ = conn.select(folder, readonly=True)
            if status != "OK":
                raise ValueError("Entwurfsordner nicht verfügbar")
            preferred = chosen
        record["folder"] = preferred
        return folder

    def append(self, connection: imaplib.IMAP4, preferred: str, message_id: str, content: bytes,
               record: dict[str, Any], checkpoint: Callable[[], None], authorize: Callable[[], bool]) -> str:
        conn = cast(Any, connection)
        folder = self.folder(connection, preferred, record)
        status, matches = conn.uid("search", None, "HEADER", "Message-ID", message_id)
        if _has_match(status, matches):
            record.update(status="saved", error=None)
            return "saved"
        record.update(status="uncertain", error=None)
        checkpoint()  # Folder and Message-ID are durable before any possible write.
        if not authorize():
            record.update(status="editing", error="Automatische Entwurfsablage inzwischen ausgeschaltet.")
            return "editing"
        try:
            status, _ = conn.append(folder, r"(\Draft \Seen)", None, content)
        except (OSError, EOFError, imaplib.IMAP4.abort):
            return "uncertain"
        except imaplib.IMAP4.error:
            status = "BAD"
        if status == "OK":
            record["status"] = "saved"
        else:
            record.update(status="editing", error="Der Mailserver hat das Speichern abgelehnt.")
        return cast(str, record["status"])
