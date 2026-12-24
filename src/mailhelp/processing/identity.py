"""Recognize mail the user sent to their own mailbox (Planung 4.5, step 16.1).

The sender header is untrusted and can be forged. ``self_mail`` therefore only
changes how the mail is read. It never authorizes an external write; every
proposal still needs an explicit, version-bound confirmation.
"""
from __future__ import annotations

from collections.abc import Iterable

from ..text.mail_identity import ADDRESS, is_self_mail, sender_addresses

NOTE_LIMIT = 2000


def addresses_in(texts: Iterable[str | None]) -> frozenset[str]:
    """Every address found in *texts*, case-insensitively."""
    return frozenset(match.casefold() for text in texts if text for match in ADDRESS.findall(text))


def user_note(text: str | None) -> str | None:
    """The user's own words, bounded; an empty note is no note."""
    note = (text or "").strip()
    return note[:NOTE_LIMIT] or None


__all__ = ["NOTE_LIMIT", "addresses_in", "is_self_mail", "sender_addresses", "user_note"]
