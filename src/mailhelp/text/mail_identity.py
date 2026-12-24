"""Header identities of mail: Message-IDs and the user's own sender addresses.

10.3.0: moved here from ``review.threads`` and ``processing.identity`` so that the mailbox layer reads sent
messages with exactly the rules the conversation and the analysis use. Every value is untrusted mail content.
"""
from __future__ import annotations

import re
from collections.abc import Iterable
from email.utils import getaddresses

MAX_REFERENCES = 50
# Deliberately simple: addresses written in configuration or personal_info.
ADDRESS = re.compile(r"[A-Za-z0-9._%+'-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
_ID = re.compile(r"<[^<>@\s]+@[^<>@\s]+>")


def message_ids(raw: str | Iterable[str], limit: int = MAX_REFERENCES) -> tuple[str, ...]:
    """The well-formed, case-folded Message-IDs in *raw*, each once, at most *limit*."""
    values = [raw] if isinstance(raw, str) else list(raw)
    found: list[str] = []
    for value in values:
        for candidate in _ID.findall(re.sub(r"\s+", "", str(value))):
            normalized = candidate.casefold()
            if len(normalized) <= 998 and normalized not in found:
                found.append(normalized)
                if len(found) == limit:
                    return tuple(found)
    return tuple(found)


def sender_addresses(header: str) -> frozenset[str]:
    """Addresses of a From header; display names never count."""
    return frozenset(address.casefold() for _, address in getaddresses([header]) if ADDRESS.fullmatch(address))


def is_self_mail(sender: str, own: frozenset[str]) -> bool:
    """A single sender address that is one of the user's own addresses."""
    found = sender_addresses(sender)
    return len(found) == 1 and found <= own


__all__ = ["ADDRESS", "MAX_REFERENCES", "is_self_mail", "message_ids", "sender_addresses"]
