"""9.11.2: only an explicit cancellation of the event itself may become a proposal to cancel it.

The language model classifies a mail passage as a cancellation; that classification is untrusted. Before any
calendar entry is looked for, the passage the model quotes as evidence is checked against the mail:

* It stands only in a quoted earlier message: the sender does not cancel anything now – no proposal.
* It says that someone does not attend („Ich kann nicht teilnehmen“) and not that the event is cancelled –
  a personal non-attendance, no proposal.
* It does not say the event is cancelled, or only asks or supposes so – the proposal stays, but uncertain
  and with a question, so it cannot be confirmed as it is.

Invitation attachments with ``STATUS:CANCELLED`` are the organiser's own cancellation and are not screened
here; their sender is compared with the invitation's when they are bound to an entry (``invitation_match``).
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from typing import Literal

from ..domain.proposal import Proposal, ProposalCertainty, ProposalClassification, ProposalKind, ProposalStatus
from ..text.quotes import own_text

UNCLEAR = "Ist der Termin wirklich abgesagt? Die Mail sagt das nicht ausdrücklich."
Reason = Literal["quoted", "personal"]

# The event itself does not take place.
_CANCELLED = re.compile(
    r"\b(?:abgesagt|absagen müssen|sagen \w+ ab|sage \w+ ab|fällt \w*\s?aus|fallen \w*\s?aus|entfällt|entfallen"
    r"|findet \w*\s?nicht statt|finden \w*\s?nicht statt|storniert|cancel+ed|is off|will not take place)\b")
# Someone does not come; the event itself may well take place.
_PERSONAL = re.compile(
    r"\b(?:(?:ich|wir)\b[^.!?\n]{0,60}\bnicht\b[^.!?\n]{0,40}\b(?:teilnehmen|kommen|dabei sein|da sein|erscheinen)"
    r"|(?:nehme|nehmen)\b[^.!?\n]{0,40}\bnicht\b[^.!?\n]{0,20}\bteil"
    r"|(?:meine|unsere) teilnahme\b[^.!?\n]{0,30}\babsagen|sage[^.!?\n]{0,20}(?:meine|unsere) teilnahme ab"
    r"|(?:i|we)\b[^.!?\n]{0,40}\b(?:can't|cannot|won't|will not)\b[^.!?\n]{0,30}\b(?:attend|make it|come))")
_TENTATIVE = re.compile(r"\?|\b(?:vielleicht|eventuell|möglicherweise|unter umständen|falls|ob|maybe|possibly|"
                        r"might|perhaps|whether)\b")
_DATE_DOT = re.compile(r"(?<=\d)\.")


@dataclass(frozen=True)
class Screened:
    kept: list[Proposal]
    dropped: list[tuple[str, Reason]]


def _plain(text: str) -> str:
    """Comparable form: NFKC, case-folded, whitespace collapsed."""
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def assess(proposal: Proposal, text: str | None) -> Reason | Literal["unclear", "explicit"]:
    """How the evidence of a cancellation proposal reads against the mail it comes from."""
    plain = _plain(proposal.evidence)
    if text and plain not in _plain(own_text(text)) and plain in _plain(text.replace(">", " ")):
        return "quoted"
    # A date such as "14.01." is no sentence end.
    sentence = _DATE_DOT.sub("", plain)
    cancelled = bool(_CANCELLED.search(sentence))
    if not cancelled and _PERSONAL.search(sentence):
        return "personal"
    if not cancelled or _TENTATIVE.search(sentence):
        return "unclear"
    return "explicit"


def screen(proposals: list[Proposal], text: str | None) -> Screened:
    """The proposals to keep and, for every cancellation that is none, its id and why it was left out."""
    kept: list[Proposal] = []
    dropped: list[tuple[str, Reason]] = []
    for proposal in proposals:
        if (proposal.kind != ProposalKind.EVENT or proposal.classification != ProposalClassification.CANCELLATION
                or proposal.invitation is not None):
            kept.append(proposal)
            continue
        verdict = assess(proposal, text)
        if verdict == "quoted" or verdict == "personal":
            dropped.append((proposal.id, verdict))
        elif verdict == "unclear":
            kept.append(Proposal.model_validate({
                **proposal.model_dump(mode="json"), "certainty": ProposalCertainty.UNCERTAIN,
                "status": ProposalStatus.NEEDS_CLARIFICATION,
                "open_questions": list(dict.fromkeys([UNCLEAR, *proposal.open_questions]))}))
        else:
            kept.append(proposal)
    return Screened(kept, dropped)


__all__ = ["UNCLEAR", "Screened", "assess", "screen"]
