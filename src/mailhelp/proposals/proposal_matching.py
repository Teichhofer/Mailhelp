"""Bounded candidate retrieval from authoritative records, including partial times."""
import hashlib
import re
from datetime import date, datetime
from email.utils import parseaddr

from ..domain.mail import MailState
from ..domain.proposal import Proposal
from ..domain.proposal_sources import ProposalSource
from ..persistence.storage import JsonStore


def reference_key(proposal: Proposal) -> tuple[str, str]:
    return proposal.source_mail_id, proposal.id


def sender_key(sender: str) -> str:
    """10.3.2: the hashed sender address of a source; empty without an address."""
    address = parseaddr(sender)[1].casefold()
    return hashlib.sha256(address.encode()).hexdigest() if address else ""


def source_reference(store: JsonStore, proposal: Proposal) -> ProposalSource:
    state = store.peek_model(f"mail-{proposal.source_mail_id}", MailState)
    mail = state.prepared if state is not None else None
    if mail is None:
        return ProposalSource(mail_id=proposal.source_mail_id, proposal_id=proposal.id)
    headers = mail.headers
    anchors = re.findall(r"<[^<>\s]{1,500}>", " ".join((headers.message_id, headers.references,
                         headers.in_reply_to)))[:100]
    quoted = proposal.conversation_source
    # 10.3.2: a passage the mail only quotes speaks with the time of the message it comes from.
    sent_at = quoted.sent_at.isoformat() if quoted is not None and quoted.quoted else mail.received
    return ProposalSource(mail_id=proposal.source_mail_id, proposal_id=proposal.id,
        sent_at=sent_at, subject=re.sub(r"^(?:(?:aw|re|fw|fwd|wg|extern)\s*:\s*)+", "",
                                        headers.subject.casefold())[:500],
        anchors=[hashlib.sha256(value.encode()).hexdigest() for value in dict.fromkeys(anchors)],
        sender=sender_key(headers.sender))


def sources(store: JsonStore, proposal: Proposal) -> list[ProposalSource]:
    return proposal.sources or [source_reference(store, proposal)]


def day(proposal: Proposal) -> date | None:
    value = proposal.start or proposal.due
    if value is None and proposal.known_temporal_facts is not None:
        value = proposal.known_temporal_facts.start or proposal.known_temporal_facts.date
    if value is None and proposal.temporal_fact is not None:
        value = proposal.temporal_fact.normalized_date
    return value.date() if isinstance(value, datetime) else value


def same_thread(left: list[ProposalSource], right: list[ProposalSource]) -> bool:
    return any(set(a.anchors) & set(b.anchors) and a.subject == b.subject for a in left for b in right)


def compatible(left: Proposal, right: Proposal) -> bool:
    return (reference_key(left) != reference_key(right) and left.kind == right.kind
            and left.target_profile == right.target_profile
            and left.target == right.target and (not left.target_provider or not right.target_provider
                                               or left.target_provider == right.target_provider)
            and reference_key(left) not in {(r.mail_id, r.proposal_id) for r in right.separated_from}
            and reference_key(right) not in {(r.mail_id, r.proposal_id) for r in left.separated_from})


GENERIC_TITLE_WORDS = frozenset({
    "termin", "videokonferenz", "besprechung", "konferenz", "treffen", "austausch",
    "kurze", "skype", "online", "meeting", "sitzung", "klasse", "raum",
    "und", "der", "die", "das", "zur", "zum", "mit", "bei", "von", "am", "an", "um", "in"})


def _title_words(proposal: Proposal) -> set[str]:
    return set(re.findall(r"\w{2,}", (proposal.base_title or proposal.title).casefold())) - GENERIC_TITLE_WORDS


def quotes(incoming: Proposal, previous_sources: list[ProposalSource]) -> bool:
    """10.3.2: *incoming* only quotes a stored mail that is already a source of the previous proposal."""
    quoted = incoming.conversation_source
    return (quoted is not None and quoted.quoted and quoted.kind == "mail"
            and any(source.mail_id == quoted.source for source in previous_sources))


def same_sender(left: list[ProposalSource], right: list[ProposalSource]) -> bool:
    """10.3.2: both proposals have a source from the same sender address."""
    return bool({s.sender for s in left if s.sender} & {s.sender for s in right if s.sender})


def relationship(store: JsonStore, incoming: Proposal, previous: Proposal) -> str:
    """A thread identifies a conversation, never all events or actions in it."""
    incoming_sources, previous_sources = sources(store, incoming), sources(store, previous)
    if quotes(incoming, previous_sources):
        # A later quote of an earlier message repeats it; it is neither a new action nor a change.
        return "same"
    thread = same_thread(incoming_sources, previous_sources)
    exact = ((incoming.base_title or incoming.title).casefold().strip()
             == (previous.base_title or previous.title).casefold().strip())
    dates = day(incoming), day(previous)
    if all(dates) and dates[0] != dates[1] and incoming.classification != "change":
        return "different"
    left, right = (_title_words(incoming), _title_words(previous))
    purpose = bool(left & right) and len(left & right) / len(left | right) >= 0.6
    if incoming.kind == "task":
        # 5.0.2: a task is rather created than blocked. Further tasks of the same mail are
        # separate actions; a later mail of the thread only asks for a clearly similar title.
        if not thread:
            return "different"
        if exact:
            return "same"
        if incoming.source_mail_id == previous.source_mail_id:
            return "different"
        if purpose and incoming.classification == "change" and same_sender(incoming_sources, previous_sources):
            return "same"  # 10.3.2: a corrected deadline of the same task by the same sender
        return "possible" if purpose else "different"
    descriptions = [p.description.split("\n\nAbsender:", 1)[0].strip() for p in (incoming, previous)]
    same_purpose = purpose or bool((not left or not right) and descriptions[0]
                                  and descriptions[0] == descriptions[1])
    starts = [p.start or (p.known_temporal_facts.start if p.known_temporal_facts else None)
              for p in (incoming, previous)]
    if thread and all(starts) and starts[0] != starts[1] and incoming.classification != "change":
        return "possible"
    if (thread and incoming.classification == "change" and same_purpose
            and same_sender(incoming_sources, previous_sources)):
        # 10.3.2: an explicit correction by the same sender of the same agreement is clearly assigned.
        return "same"
    if thread and same_purpose and dates[0] is not None and dates[0] == dates[1]:
        return "same"
    if thread or exact and dates[0] is not None and dates[0] == dates[1]:
        return "possible"
    return "different"
