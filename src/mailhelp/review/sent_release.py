"""10.3.3 (Planung 10.3, joint acceptance): no passage of a sent message after its release was revoked.

A proposal keeps the reference to the earlier contribution its evidence quotes (``conversation_source``). When
that contribution is one of the user's sent messages, the evidence is a passage of that message. Once the release
for sent messages is revoked, or the message is no longer stored, every view of the proposal (web card, Telegram
message, archive answers) shows a notice instead of the passage and drops the reference. The stored proposal is
not changed: granting the release again shows the passage again, and a new analysis reads only released messages.
"""
from __future__ import annotations

from collections.abc import Callable

from ..domain.proposal import Proposal
from ..i18n import tr

BLOCKED = "Beleg aus einer eigenen gesendeten Nachricht – ausgeblendet, weil sie nicht mehr freigegeben ist"


def blocked(proposal: Proposal, available: Callable[[str], bool]) -> bool:
    """Whether the evidence of *proposal* quotes a sent message that may no longer be shown."""
    ref = proposal.conversation_source
    return ref is not None and ref.kind == "sent" and not available(ref.source)


def visible(proposal: Proposal, available: Callable[[str], bool]) -> Proposal:
    """*proposal* as it may be shown: without the passage of a sent message that is no longer released."""
    if not blocked(proposal, available):
        return proposal
    return proposal.model_copy(update={"evidence": tr(BLOCKED), "conversation_source": None})


__all__ = ["BLOCKED", "blocked", "visible"]
