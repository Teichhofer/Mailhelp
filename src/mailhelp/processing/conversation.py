"""10.3.1 (Planung 10.3, AP 23): the conversation as context of a mail's analysis.

A mail is analysed together with what the earlier contributions of its conversation said: in order, quotes
removed, a passage repeated later counted once (``review.threads.statements``), and attributed to who said it –
``self`` for the user's own messages (released sent messages of AP 24, mails from the user's own addresses),
``other`` for everybody else. Only stored mails of the same mailbox take part and, while the mailbox's sent
folder is released, its sent messages; a revoked release takes them out at once.

Every contribution names its source and the version of its text. Both are part of the analysis payload and so
of the reuse key (``analysis_reuse.Scope.key``): a changed, deleted or withdrawn source never lets an earlier
result be reused.

The bounds are stated, not hidden: at most ``MAX_CONTRIBUTIONS`` earlier contributions and ``MAX_CHARACTERS``
characters, in sections of ``SECTION_SIZE`` contributions with their sources; what is left out is counted, and
Message-IDs the conversation refers to that no available message carries are reported as missing.

The conversation is untrusted mail content. It reaches only model steps whose prompt template explains the
field ``conversation``; without that explanation the model would read it as part of the mail.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING, Any, Literal

from ..config.prompts import PromptConfig
from ..domain.conversation import ConversationSource, ConversationUse
from ..domain.mail import MailState
from ..domain.proposal import Proposal
from ..mailbox import sent_messages
from ..mailbox.sent_messages import SentMessage
from ..persistence.storage import CorruptState
from ..review.search import fold
from ..review.threads import Thread, ThreadMail, build, statements
from ..state_names import mail as mail_name
from ..state_names import mail_state_names
from ..text.mail_identity import is_self_mail, message_ids
from ..text.quotes import own_text

if TYPE_CHECKING:
    from ..config import Settings
    from ..persistence.storage import JsonStore

MAX_CONTRIBUTIONS = 30
MAX_CHARACTERS = 8000
SECTION_SIZE = 10
# The model steps that may receive the conversation, once their template explains it.
STEPS = ("summary", "action_router", "task_extraction", "event_extraction")
Speaker = Literal["self", "other"]


def version(text: str) -> str:
    """A short, stable version of a contribution's text."""
    return hashlib.sha256(text.encode("utf-8", "surrogatepass")).hexdigest()[:16]


def _received(state: MailState) -> datetime | None:
    prepared = state.prepared
    stamp = prepared.received if prepared is not None else None
    try:
        value = datetime.fromisoformat(stamp) if stamp else None
    except ValueError:
        return None
    return value if value is not None and value.tzinfo is not None else None


def thread_mail(state: MailState) -> ThreadMail | None:
    """The thread identity of a prepared mail; ``None`` before preparation or without a usable date."""
    prepared, received = state.prepared, _received(state)
    if prepared is None or received is None:
        return None
    headers = prepared.headers
    sender = state.display_headers.sender if state.display_headers is not None else headers.sender
    return ThreadMail(mail_id=state.id, account=state.imap.account_id, received=received, sender=sender,
                      subject=headers.subject,
                      own_ids=tuple(message_ids(prepared.message_ids or [headers.message_id])),
                      reply_to=tuple(message_ids(headers.in_reply_to)),
                      references=tuple(message_ids(headers.references)))


class ConversationIndex:
    """The thread identities of the stored mails, kept per state name.

    The header identities of a mail never change after its preparation, so an entry is read once; the list of
    names is compared again whenever the archive changed, so a deleted mail leaves at once.
    """

    def __init__(self, store: JsonStore) -> None:
        self.store = store
        self._revision: object = None
        self._mails: dict[str, ThreadMail] = {}

    def mails(self) -> list[ThreadMail]:
        revision = self.store.archive_revision
        if revision != self._revision:
            names = set(mail_state_names(self.store))
            self._mails = {name: mail for name, mail in self._mails.items() if name in names}
            for name in sorted(names - self._mails.keys()):
                try:
                    state = self.store.peek_model(name, MailState)
                except CorruptState:
                    continue
                mail = thread_mail(state) if state is not None else None
                if mail is not None:
                    self._mails[name] = mail
            self._revision = revision
        return list(self._mails.values())


@dataclass(frozen=True)
class Contribution:
    """One earlier message of the conversation and what it said itself."""

    kind: Literal["mail", "sent"]
    source: str
    speaker: Speaker
    sender: str
    sent_at: datetime
    version: str
    statements: tuple[str, ...]

    def payload(self) -> dict[str, Any]:
        return {"source": self.source, "version": self.version, "speaker": self.speaker, "sender": self.sender,
                "sent_at": self.sent_at.isoformat(), "statements": list(self.statements)}


@dataclass(frozen=True)
class Conversation:
    """What the analysis of one mail receives of its conversation, with what had to be left out."""

    contributions: tuple[Contribution, ...] = ()
    left_out: int = 0
    missing: int = 0

    def payload(self) -> dict[str, Any]:
        sections = [{"sources": [item.source for item in chunk],
                     "contributions": [item.payload() for item in chunk]}
                    for chunk in (self.contributions[start:start + SECTION_SIZE]
                                  for start in range(0, len(self.contributions), SECTION_SIZE))]
        return {"sections": sections, "left_out_contributions": self.left_out, "missing_messages": self.missing}

    def source_of(self, evidence: str) -> Contribution | None:
        """The latest contribution that said *evidence*; ``None`` if none of them did."""
        wanted = fold(" ".join(evidence.split()))
        if not wanted:
            return None
        for item in reversed(self.contributions):
            if any(wanted in fold(text) for text in item.statements):
                return item
        return None


def _sent(store: JsonStore, settings: Settings | None, account: str,
          stored: set[str]) -> dict[str, SentMessage]:
    found: dict[str, SentMessage] = {}
    for archive in sent_messages.readable(store, settings):
        if archive.account_id != account:
            continue
        for message in archive.messages.values():
            if message.message_id not in stored:
                found.setdefault(sent_messages.PREFIX + message.key, message)
    return found


def read(index: ConversationIndex, settings: Settings | None, state: MailState,
         own: frozenset[str]) -> Conversation | None:
    """The earlier contributions of *state*'s conversation; ``None`` for a mail outside any conversation."""
    current = thread_mail(state)
    if current is None:
        return None
    store = index.store
    mails = [mail for mail in index.mails() if mail.account == current.account and mail.mail_id != current.mail_id]
    mails.append(current)
    stored = {own_id for mail in mails for own_id in mail.own_ids}
    sent = _sent(store, settings, current.account, stored)
    mails.extend(ThreadMail(mail_id=name, account=current.account, received=message.sent_at, sender=message.sender,
                            subject=message.subject, own_ids=(message.message_id,),
                            reply_to=tuple(message.in_reply_to), references=tuple(message.references))
                 for name, message in sent.items())
    thread = build(mails).get(current.mail_id)
    named = set(current.reply_to) | set(current.references)
    if thread is None:
        return Conversation(missing=len(named)) if named else None
    members = {mail.mail_id: mail for mail in mails if mail.mail_id in thread.mail_ids}
    known = {own_id for mail in members.values() for own_id in mail.own_ids}
    named |= {ref for mail in members.values() for ref in (*mail.reply_to, *mail.references)}
    position = thread.mail_ids.index(current.mail_id)
    earlier = thread.mail_ids[:position]
    texts: dict[str, str | None] = {}
    for mail_id in earlier:
        message = sent.get(mail_id)
        texts[mail_id] = message.text if message is not None else _text(store, mail_id)
    said: dict[str, list[str]] = {}
    for statement in statements(Thread(earlier), texts):
        said.setdefault(statement.mail_id, []).append(statement.text)
    found = [Contribution(kind="sent" if mail_id in sent else "mail", source=mail_id,
                          speaker="self" if mail_id in sent or is_self_mail(
                              members[mail_id].sender, own) else "other",
                          sender=members[mail_id].sender[:300], sent_at=members[mail_id].received,
                          version=version(texts[mail_id] or ""), statements=tuple(said[mail_id]))
             for mail_id in earlier if said.get(mail_id)]
    kept: list[Contribution] = []
    size = 0
    for item in reversed(found):  # the closest contributions first
        length = sum(len(text) for text in item.statements)
        if len(kept) == MAX_CONTRIBUTIONS or size + length > MAX_CHARACTERS:
            break
        kept.append(item)
        size += length
    left_out = len(found) - len(kept) + thread.left_out
    return Conversation(tuple(reversed(kept)), left_out, len(named - known))


def _text(store: JsonStore, mail_id: str) -> str | None:
    try:
        state = store.peek_model(mail_name(mail_id), MailState)
    except CorruptState:
        return None
    prepared = state.prepared if state is not None else None
    return prepared.text if prepared is not None else None


def explains(prompts: PromptConfig | None, step: str) -> bool:
    """Whether the active template of *step* tells the model how to read ``conversation``."""
    template = prompts.prompts.get(step) if prompts is not None else None
    return step in STEPS and template is not None and '"conversation"' in template.system_prompt


def active_steps(prompts: PromptConfig) -> list[str]:
    return [step for step in STEPS if explains(prompts, step)]


def reference(item: Contribution) -> ConversationSource:
    return ConversationSource(kind=item.kind, source=item.source, speaker=item.speaker, version=item.version,
                              sent_at=item.sent_at)


def record(previous: ConversationUse | None, step: str, conversation: Conversation) -> ConversationUse:
    """The use of the analysis after *step* received *conversation*; the latest step decides the sources."""
    steps = [*(previous.steps if previous is not None else []), step]
    return ConversationUse(steps=list(dict.fromkeys(steps)),
                           sources=[reference(item) for item in conversation.contributions],
                           left_out=conversation.left_out, missing=conversation.missing)


def attach(proposals: list[Proposal], conversation: Conversation | None, text: str | None = None) -> list[Proposal]:
    """Each proposal with the earlier contribution its evidence quotes, if one does.

    The source says who wrote the passage: a commitment of the user is one of their own messages, the same
    words quoted from another person stay that person's. 10.3.2: if *text* – the analysed mail – does not say
    the passage itself but only quotes it, the source is marked ``quoted``: the passage is no new statement and
    must not undo a later correction.
    """
    if conversation is None or not conversation.contributions:
        return proposals
    own = fold(" ".join(own_text(text or "").split()))
    found = []
    for proposal in proposals:
        item = conversation.source_of(proposal.evidence)
        if item is None:
            found.append(proposal)
            continue
        quoted = fold(" ".join(proposal.evidence.split())) not in own
        found.append(proposal.model_copy(update={"conversation_source": reference(item).model_copy(
            update={"quoted": quoted})}))
    return found


__all__ = ["MAX_CHARACTERS", "MAX_CONTRIBUTIONS", "SECTION_SIZE", "STEPS", "Contribution", "Conversation",
           "ConversationIndex", "active_steps", "attach", "explains", "read", "record", "reference",
           "thread_mail", "version"]
