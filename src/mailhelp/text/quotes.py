"""9.11: the part of a mail text its sender wrote, without quoted earlier messages.

Used by the conversation view (9.11.0) and by the check of cancellations (9.11.2): a statement found only in
a quoted passage is not something the sender says now.
"""
from __future__ import annotations

import re

# The line that introduces a quoted message: everything from it on is quoted.
ATTRIBUTION = re.compile(
    r"^(?:(?:am|on) .{3,200}(?:schrieb|wrote)[^:\n]{0,100}:"
    r"|-{2,}\s*(?:original message|ursprüngliche nachricht|weitergeleitete nachricht|forwarded message)\s*-{2,})\s*$",
    re.IGNORECASE)


def own_text(text: str) -> str:
    """The part of a mail text its sender wrote: without ``>`` quotes and without a quoted message below it."""
    lines: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if ATTRIBUTION.match(stripped):
            break
        if not stripped.startswith(">"):
            lines.append(line)
    return "\n".join(lines).strip()


__all__ = ["ATTRIBUTION", "own_text"]
