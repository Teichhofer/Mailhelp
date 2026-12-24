"""10.3.0 (Planung 10.3, AP 24): the user's sent messages as part of the conversation.

Per mailbox, the chosen sent folder is read only after the explicit release ``sent_enabled``. Reading is
strictly read-only (``EXAMINE``, ``BODY.PEEK``): no flag of the mailbox changes and nothing is sent. Only
messages whose single sender address is one of the user's own addresses (IMAP user name, aliases, addresses
in ``personal_info``) are kept; drafts and messages without a Message-ID are left out. A message is stored
once, keyed by its Message-ID, so a copy in a second folder adds no second entry.

What is kept is bounded: the header identities, the date, sender, recipients, subject and the text the user
wrote (quotes removed), at most ``MAX_TEXT`` characters, at most ``MAX_MESSAGES`` messages younger than
``MAX_AGE``. Revoking the release deletes the stored messages at the next poll, and every reader checks the
release itself first, so they are blocked immediately.

Sent messages are never analysed on their own and never create a proposal. From 10.3.1 their text is part of
the conversation an analysis of a later mail receives (``processing.conversation``), once the prompt templates
explain it. They are untrusted input like every other mail content.
"""
from __future__ import annotations

import hashlib
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from email import policy
from email.parser import BytesHeaderParser
from typing import TYPE_CHECKING, Any

from pydantic import Field

from ..domain._base import StrictModel
from ..domain.prepared import PreparedMail
from ..text.mail_identity import is_self_mail, message_ids
from ..text.quotes import own_text
from .imap import UIDValidityChanged
from .mime import MimeLimitExceeded, prepare

if TYPE_CHECKING:
    from ..config import MailboxSettings, Settings
    from ..persistence.storage import JsonStore
    from .mailbox_run import MailboxRunService, MailboxSource

PREFIX = "sent-"
MAX_MESSAGES = 2000
MAX_TEXT = 4000
MAX_AGE = timedelta(days=365)
BATCH = 50
DEFAULT_START = timedelta(days=90)
_DRAFT_HEADERS = ("X-Mozilla-Draft-Info", "X-Unsent")


class SentMessage(StrictModel):
    key: str = Field(pattern=r"^[a-f0-9]{24}$")
    message_id: str = Field(min_length=3, max_length=998)
    in_reply_to: list[str] = Field(default_factory=list, max_length=2)
    references: list[str] = Field(default_factory=list, max_length=50)
    sent_at: datetime
    sender: str = Field(default="", max_length=500)
    recipients: str = Field(default="", max_length=1000)
    subject: str = Field(default="", max_length=500)
    text: str = Field(default="", max_length=MAX_TEXT)
    # The version of the source: changes when the stored message changes (10.3.1, reuse).
    digest: str = Field(pattern=r"^[a-f0-9]{16}$")


class SentArchive(StrictModel):
    schema_version: int = 1
    mailbox_id: int = Field(ge=1, le=99)
    account_id: str = Field(min_length=1, max_length=200)
    folder: str = Field(min_length=1, max_length=500)
    uidvalidity: int | None = None
    last_uid: int = Field(default=0, ge=0)
    messages: dict[str, SentMessage] = Field(default_factory=dict)
    skipped: int = Field(default=0, ge=0)
    synced_at: datetime | None = None


def state_name(mailbox_id: int) -> str:
    return f"{PREFIX}{mailbox_id}"


def key_of(message_id: str) -> str:
    return hashlib.sha256(message_id.encode("utf-8")).hexdigest()[:24]


def released(box: MailboxSettings | None) -> bool:
    """Whether the user released the sent folder of *box* for the conversation."""
    return box is not None and box.enabled and box.sent_enabled and bool(box.sent_folder)


def load(store: JsonStore, mailbox_id: int) -> SentArchive | None:
    return store.peek_model(state_name(mailbox_id), SentArchive)


def readable(store: JsonStore, settings: Settings | None) -> list[SentArchive]:
    """Every stored archive whose mailbox still has the release; a revoked one is never read again."""
    if settings is None:
        return []
    found = []
    for box in settings.imap.configured_mailboxes():
        if not released(box):
            continue
        archive = load(store, box.id)
        if archive is not None and archive.folder == box.sent_folder:
            found.append(archive)
    return found


def shown(store: JsonStore, settings: Settings | None) -> frozenset[str]:
    """10.3.3: the conversation sources (``PREFIX`` + key) of every sent message that may still be shown."""
    return frozenset(PREFIX + key for archive in readable(store, settings) for key in archive.messages)


def scope(settings: Settings | None) -> str:
    """10.3.3: the releases in force; a cached result that quotes a sent message is valid only for these."""
    if settings is None:
        return ""
    return repr(sorted((box.id, str(box.sent_folder)) for box in settings.imap.configured_mailboxes()
                       if released(box)))


def _header(headers: Any, name: str) -> str:
    try:
        value = str(headers.get(name, "") or "")
    except (ValueError, LookupError):
        return ""
    return " ".join(value.split())


def read(raw: bytes, received_at: datetime, own: frozenset[str], limits: Any, zone: str) -> SentMessage | None:
    """One sent message, or ``None`` for a draft, a message of someone else or one without Message-ID."""
    headers = BytesHeaderParser(policy=policy.default).parsebytes(raw)
    if any(headers.get(name) is not None for name in _DRAFT_HEADERS):
        return None
    sender = _header(headers, "From")
    if not is_self_mail(sender, own):
        return None
    own_ids = message_ids(_header(headers, "Message-ID"), limit=1)
    if not own_ids:
        return None
    try:
        prepared = PreparedMail.model_validate(prepare(raw, limits, received_at, zone))
    except (MimeLimitExceeded, ValueError, LookupError):
        return None
    recipients = ", ".join(value for value in (_header(headers, "To"), _header(headers, "Cc")) if value)
    text = own_text(prepared.text or "").strip()[:MAX_TEXT]
    return SentMessage(key=key_of(own_ids[0]), message_id=own_ids[0],
                       in_reply_to=list(message_ids(prepared.headers.in_reply_to, limit=2)),
                       references=list(message_ids(prepared.headers.references)),
                       sent_at=received_at, sender=sender[:500], recipients=recipients[:1000],
                       subject=prepared.headers.subject[:500], text=text,
                       digest=hashlib.sha256(raw).hexdigest()[:16])


def _bounded(messages: dict[str, SentMessage], now: datetime) -> dict[str, SentMessage]:
    kept = sorted((item for item in messages.values() if now - item.sent_at <= MAX_AGE),
                  key=lambda item: (item.sent_at, item.key), reverse=True)[:MAX_MESSAGES]
    return {item.key: item for item in sorted(kept, key=lambda item: (item.sent_at, item.key))}


class SentSync:
    """Reads the released sent folders between two polls; failures are logged and never stop mail processing."""

    def __init__(self, service: MailboxRunService, clock: Callable[[], datetime] = lambda: datetime.now(UTC)) -> None:
        self.service = service
        self.clock = clock

    def own(self, account_id: str) -> frozenset[str]:
        lookup = getattr(self.service.orchestrator, "own_addresses", None)
        return lookup(account_id) if lookup is not None else frozenset()

    def run(self) -> None:
        store = self.service.store
        boxes = {box.id: box for box in self.service.settings.imap.configured_mailboxes() if released(box)}
        for name in store.names(PREFIX):
            number = name.removeprefix(PREFIX)
            if not number.isdigit() or int(number) not in boxes:
                store.delete(name)
                self.service.logger.event("INFO", "imap", "sent_revoked", mailbox=number)
        if not boxes:
            return
        for source in self.service.sources:
            box = boxes.get(source.mailbox.id)
            if box is None or not hasattr(source.reader, "fetch_uid"):
                continue
            try:
                self.sync(source, box)
            except Exception as exc:  # a sent folder never blocks incoming mail
                self.service.logger.event("WARNING", "imap", "sent_sync_failed", mailbox=box.id,
                                          account_id=source.account_id, error=str(exc))

    def sync(self, source: MailboxSource, box: MailboxSettings) -> None:
        store, folder = self.service.store, str(box.sent_folder)
        now = self.clock()
        archive = load(store, box.id)
        if archive is None or archive.folder != folder or archive.account_id != source.account_id:
            archive = SentArchive(mailbox_id=box.id, account_id=source.account_id, folder=folder)
        start = box.historical_start or now - DEFAULT_START
        reader = source.reader
        try:
            candidates = reader.discover_since(folder, archive.last_uid, archive.uidvalidity, max_count=BATCH,
                                               historical_start=start)
        except UIDValidityChanged:
            archive.last_uid, archive.uidvalidity = 0, None
            candidates = reader.discover_since(folder, 0, None, max_count=BATCH, historical_start=start)
        archive.uidvalidity = reader.last_uidvalidity
        own = self.own(source.account_id)
        settings = self.service.settings
        for candidate in sorted(candidates, key=lambda item: item.uid):
            fetched = reader.fetch_uid(folder, candidate.uid, candidate.uidvalidity)
            message = read(fetched.raw, candidate.received_at, own, settings.limits, settings.timezone)
            if message is None:
                archive.skipped += 1
            else:
                archive.messages.setdefault(message.key, message)
            archive.last_uid = max(archive.last_uid, candidate.uid)
        archive.messages = _bounded(archive.messages, now)
        archive.synced_at = now
        store.save(state_name(box.id), archive.model_dump(mode="json"))


__all__ = ["BATCH", "MAX_AGE", "MAX_MESSAGES", "MAX_TEXT", "PREFIX", "SentArchive", "SentMessage", "SentSync",
           "key_of", "load", "read", "readable", "released", "scope", "shown", "state_name"]
