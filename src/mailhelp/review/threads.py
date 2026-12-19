"""9.11.0: which stored mails belong to one conversation, and what each of them said itself.

The headers decide: Message-ID, In-Reply-To and References link two mails of the same mailbox. Subject,
sender and time are only a fallback for a reply that carries none of these headers, and only when exactly
one earlier conversation fits. Mails of other mailboxes are never linked, so a thread never shows what the
session cannot see anyway.

Every value here is untrusted mail content: identifiers are normalised and bounded, a thread holds at most
``MAX_MESSAGES`` mails and its order follows the arrival time, so contradictory or cyclic references can
neither loop nor reorder the thread. Quoted passages are never shown: they either repeat a stored mail of
the thread (which is shown with its own text) or come from a mail that is not stored (any more), so a
deleted mail does not reappear through a reply that quoted it.
"""
from __future__ import annotations

import re
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from email.utils import parseaddr
from typing import Any, Literal

from ..text.quotes import own_text
from .search import fold

MAX_REFERENCES = 50
MAX_MESSAGES = 50
MAX_STATEMENTS = 20
MAX_STATEMENT = 600
FALLBACK_WINDOW = timedelta(days=30)

Reason = Literal["reply", "reference", "subject"]

_ID = re.compile(r"<[^<>@\s]+@[^<>@\s]+>")
_PREFIX = re.compile(r"^\s*(?:(?:re|aw|antw|sv|vs|wg|fw|fwd)\s*(?:\[\d+\]|\(\d+\))?\s*:\s*)+", re.IGNORECASE)
_REPLY = re.compile(r"^\s*(?:re|aw|antw|sv|vs)\s*(?:\[\d+\]|\(\d+\))?\s*:", re.IGNORECASE)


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


def header_ids(mail: Mapping[str, Any] | None) -> frozenset[str]:
    """9.12.1: the Message-ID, In-Reply-To and References of a stored mail; none without headers."""
    headers = (mail or {}).get("headers")
    if not isinstance(headers, Mapping):
        return frozenset()
    raw = [str(headers.get(name) or "") for name in ("message_id", "in_reply_to", "references")]
    return frozenset(message_ids(raw, limit=MAX_REFERENCES + 2))


def created_in_thread(mail: Mapping[str, Any] | None, entries: Iterable[tuple[str, str | None]],
                      load: Callable[[str], Mapping[str, Any] | None]) -> frozenset[str]:
    """9.12.1: the external ids of *entries* (source mail, external id) whose mail shares a header id with *mail*.

    The analysed mail names its predecessors, and two answers name the same first mail, so a shared Message-ID
    of either side links them; subject and sender are not enough here.
    """
    ids = header_ids(mail)
    if not ids:
        return frozenset()
    return frozenset(external for mail_id, external in entries
                     if external is not None and header_ids(load(mail_id)) & ids)


def subject_key(subject: str) -> str:
    """The subject without reply and forward prefixes, folded."""
    return fold(_PREFIX.sub("", subject))


def is_reply_subject(subject: str) -> bool:
    return bool(_REPLY.match(subject))


def address(sender: str) -> str:
    return parseaddr(sender)[1].casefold()


@dataclass(frozen=True)
class ThreadMail:
    """What the thread needs of one stored mail; built from the archive index."""

    mail_id: str
    account: str
    received: datetime
    sender: str = ""
    subject: str = ""
    own_ids: tuple[str, ...] = ()
    reply_to: tuple[str, ...] = ()
    references: tuple[str, ...] = ()


@dataclass(frozen=True)
class Link:
    """Why a mail belongs to its thread: it answers or names *target* (header) or only fits it (subject)."""

    reason: Reason
    target: str


@dataclass(frozen=True)
class Thread:
    """The mails of one conversation in arrival order, at most ``MAX_MESSAGES`` of them."""

    mail_ids: tuple[str, ...]
    links: Mapping[str, Link] = field(default_factory=dict)
    left_out: int = 0
    cyclic: bool = False


@dataclass(frozen=True)
class Statement:
    """A passage a mail wrote itself (no quote), with the mail it comes from."""

    mail_id: str
    text: str


class _Groups:
    def __init__(self, keys: Iterable[str]) -> None:
        self.parent = {key: key for key in keys}

    def find(self, key: str) -> str:
        root = key
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[key] != root:
            self.parent[key], key = root, self.parent[key]
        return root

    def join(self, first: str, second: str) -> None:
        a, b = self.find(first), self.find(second)
        if a != b:
            self.parent[max(a, b)] = min(a, b)


def _order(mail: ThreadMail) -> tuple[datetime, str]:
    return mail.received, mail.mail_id


def _cyclic(members: list[ThreadMail], owners: Mapping[str, str]) -> bool:
    """Whether the header references of *members* form a cycle (A answers B, B answers A)."""
    edges = {mail.mail_id: {owners[ref] for ref in (*mail.reply_to, *mail.references)
                            if ref in owners and owners[ref] != mail.mail_id} for mail in members}
    done: set[str] = set()
    for start in edges:
        path: set[str] = set()
        stack: list[tuple[str, Iterable[str]]] = [(start, iter(edges[start]))]
        path.add(start)
        while stack:
            node, rest = stack[-1]
            following = next(iter(rest), None)
            if following is None:
                stack.pop()
                path.discard(node)
                done.add(node)
            elif following in path:
                return True
            elif following not in done:
                path.add(following)
                stack.append((following, iter(edges[following])))
    return False


def build(mails: Iterable[ThreadMail]) -> dict[str, Thread]:
    """Every stored mail with the thread it belongs to; a mail without a conversation is not listed."""
    threads: dict[str, Thread] = {}
    by_account: dict[str, list[ThreadMail]] = {}
    for mail in mails:
        by_account.setdefault(mail.account, []).append(mail)
    for members in by_account.values():
        threads.update(_account_threads(sorted(members, key=_order)))
    return threads


def _account_threads(members: list[ThreadMail]) -> dict[str, Thread]:
    owners: dict[str, str] = {}
    for mail in members:  # oldest first: a reused Message-ID points to its first mail
        for own in mail.own_ids:
            owners.setdefault(own, mail.mail_id)
    groups = _Groups(mail.mail_id for mail in members)
    links: dict[str, Link] = {}
    for mail in members:
        # The direct answer names its parent first; References end with the closest ancestor.
        named: tuple[tuple[Reason, tuple[str, ...]], ...] = (
            ("reply", mail.reply_to), ("reference", tuple(reversed(mail.references))))
        for reason, refs in named:
            for ref in refs:
                target = owners.get(ref)
                if target is not None and target != mail.mail_id:
                    groups.join(mail.mail_id, target)
                    links.setdefault(mail.mail_id, Link(reason, target))
    for mail in members:
        if mail.reply_to or mail.references or not is_reply_subject(mail.subject):
            continue
        fitting = {groups.find(other.mail_id): other.mail_id for other in members
                   if other.mail_id != mail.mail_id and other.received <= mail.received
                   and mail.received - other.received <= FALLBACK_WINDOW
                   and subject_key(other.subject) == subject_key(mail.subject)
                   and _same_party(other.sender, mail.sender)}
        fitting.pop(groups.find(mail.mail_id), None)
        if len(fitting) == 1:
            target = next(iter(fitting.values()))
            groups.join(mail.mail_id, target)
            links[mail.mail_id] = Link("subject", target)
    components: dict[str, list[ThreadMail]] = {}
    for mail in members:
        components.setdefault(groups.find(mail.mail_id), []).append(mail)
    result: dict[str, Thread] = {}
    for component in components.values():
        if len(component) < 2:
            continue
        cyclic = _cyclic(component, owners)
        for mail in component:
            result[mail.mail_id] = _window(component, mail, links, cyclic)
    return result


def _same_party(first: str, second: str) -> bool:
    """Same sender address or the same mail domain; an empty address matches nothing."""
    a, b = address(first), address(second)
    return bool(a) and bool(b) and (a == b or a.rpartition("@")[2] == b.rpartition("@")[2])


def _window(component: list[ThreadMail], mail: ThreadMail, links: Mapping[str, Link], cyclic: bool) -> Thread:
    """The thread as seen from *mail*: it and the mails closest to it in time, at most ``MAX_MESSAGES``."""
    chosen = component
    if len(component) > MAX_MESSAGES:
        chosen = sorted(component, key=lambda other: (abs(other.received - mail.received), other.mail_id))
        chosen = sorted(chosen[:MAX_MESSAGES], key=_order)
    ids = tuple(item.mail_id for item in chosen)
    kept = {key: link for key, link in links.items() if key in ids and link.target in ids}
    return Thread(ids, kept, len(component) - len(chosen), cyclic)


def statements(thread: Thread, texts: Mapping[str, str | None]) -> list[Statement]:
    """What each mail of *thread* said itself, oldest first; a passage already said earlier counts once.

    A mail without stored text (removed, or not readable) contributes nothing.
    """
    seen: set[str] = set()
    found: list[Statement] = []
    for mail_id in thread.mail_ids:
        text = texts.get(mail_id)
        if not text:
            continue
        count = 0
        for paragraph in re.split(r"\n\s*\n", own_text(text)):
            compact = " ".join(paragraph.split())
            key = fold(compact)
            if not key or key in seen:
                continue
            seen.add(key)
            if len(compact) > MAX_STATEMENT:
                compact = compact[:MAX_STATEMENT - 1].rstrip() + "…"
            found.append(Statement(mail_id, compact))
            count += 1
            if count == MAX_STATEMENTS:
                break
    return found


__all__ = ["FALLBACK_WINDOW", "MAX_MESSAGES", "MAX_REFERENCES", "MAX_STATEMENT", "MAX_STATEMENTS", "Link",
           "Statement", "Thread", "ThreadMail", "address", "build", "created_in_thread", "header_ids",
           "is_reply_subject", "message_ids", "own_text", "statements", "subject_key"]
