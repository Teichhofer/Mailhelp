"""9.11.0: the conversation a mail belongs to, on the mail page; local only, no AI service.

The threads are derived from the archive index (``review.threads``) and built again whenever the archive
changed. A mail of another mailbox never joins a thread, a deleted mail is no longer in the index, and the
page shows only what each stored mail wrote itself – never quoted text.

10.3.0 (AP 24): with the release of a mailbox's sent folder, the user's own replies join the thread as
"Eigene Antwort". A sent message whose Message-ID is already a stored mail of the same mailbox (a copy in a
second folder) adds nothing. Without the release – also right after a revocation – no sent message is read.
"""
from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any

from .. import state_names
from ..domain.conversation import ConversationUse
from ..domain.mail import MailState
from ..formatting import format_datetime_local
from ..i18n import tr
from ..mailbox import sent_messages
from ..mailbox.sent_messages import SentMessage
from ..persistence.storage import CorruptState
from ..review.cards import sender_name
from ..review.threads import Link, Statement, Thread, ThreadMail, build, statements
from .pages import e

if TYPE_CHECKING:
    from .site import MailhelpSite

REASONS = {
    "reply": "Antwort auf",
    "reference": "Verweist auf",
    "subject": "Gleicher Betreff und Absender wie",
}


def _received(item: dict[str, Any]) -> datetime:
    return datetime.fromisoformat(str(item["received"] or item["updated"]))


class MailThreads:
    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        self._revision: object = None
        self._threads: dict[str, Thread] = {}
        self._items: dict[str, dict[str, Any]] = {}
        self._sent: dict[str, SentMessage] = {}
        self._mails: dict[str, ThreadMail] = {}

    def _released(self) -> list[sent_messages.SentArchive]:
        configuration = self.site.archive.configuration
        return sent_messages.readable(self.site.views.store, configuration.active if configuration else None)

    def threads(self) -> dict[str, Thread]:
        """Mail id -> its thread, for every stored mail that has one."""
        queries = self.site.archive.queries
        items = queries.items()
        store = self.site.views.store
        archives = self._released()
        revision = (store.archive_revision, tuple((archive.mailbox_id, archive.synced_at, len(archive.messages))
                                                  for archive in archives))
        if revision != self._revision:
            mails = [ThreadMail(mail_id=str(item["id"]), account=str(item["account"]), received=_received(item),
                                sender=str(item["sender"]), subject=str(item["subject"]),
                                own_ids=tuple(item["thread_ids"]["own"]),
                                reply_to=tuple(item["thread_ids"]["reply_to"]),
                                references=tuple(item["thread_ids"]["references"]))
                     for item in items]
            stored = {(mail.account, own) for mail in mails for own in mail.own_ids}
            self._sent = {}
            for archive in archives:
                for message in archive.messages.values():
                    if (archive.account_id, message.message_id) in stored:
                        continue  # the same message is a stored mail already
                    name = "sent-" + message.key
                    self._sent.setdefault(name, message)
                    mails.append(ThreadMail(mail_id=name, account=archive.account_id, received=message.sent_at,
                                            sender=message.sender, subject=message.subject,
                                            own_ids=(message.message_id,), reply_to=tuple(message.in_reply_to),
                                            references=tuple(message.references)))
            self._threads = build(mails)
            self._mails = {mail.mail_id: mail for mail in mails}
            self._items = {str(item["id"]): item for item in items}
            self._revision = revision
        return self._threads

    def sent(self, name: str) -> SentMessage | None:
        """A sent message of the current threads, or ``None`` once its release is gone."""
        self.threads()
        return self._sent.get(name)

    def thread_of(self, mail_id: str) -> Thread | None:
        return self.threads().get(mail_id)

    def statements(self, thread: Thread) -> list[Statement]:
        """What each mail of *thread* wrote itself; a mail whose text is gone contributes nothing."""
        texts: dict[str, str | None] = {}
        store = self.site.views.store
        for mail_id in thread.mail_ids:
            message = self._sent.get(mail_id)
            if message is not None:
                texts[mail_id] = message.text
                continue
            try:
                state = store.peek_model(state_names.mail(mail_id), MailState)
            except CorruptState:
                state = None
            prepared = state.prepared if state is not None else None
            texts[mail_id] = prepared.text if prepared is not None else None
        return statements(thread, texts)

    def missing(self, thread: Thread) -> int:
        """10.3.1: Message-IDs the thread's mails name that no stored or released message carries (a gap)."""
        members = [self._mails[mail_id] for mail_id in thread.mail_ids]
        known = {own for mail in members for own in mail.own_ids}
        return len({ref for mail in members for ref in (*mail.reply_to, *mail.references)} - known)

    def _used(self, mail_id: str) -> ConversationUse | None:
        try:
            state = self.site.views.store.peek_model(state_names.mail(mail_id), MailState)
        except CorruptState:
            return None
        return state.conversation if state is not None else None

    def _analysis_notes(self, mail_id: str) -> list[str]:
        """10.3.1: how much of the conversation the analysis of this mail received."""
        used = self._used(mail_id)
        if used is None:
            return []
        notes = [tr("Die Analyse dieser Mail bezog {count} frühere Beiträge des Verlaufs ein.",
                    count=len(used.sources))]
        if used.left_out:
            notes.append(tr("{count} ältere Beiträge lagen außerhalb der Grenze für den Modellkontext und blieben "
                            "außen vor.", count=used.left_out))
        if used.missing:
            notes.append(tr("Bei der Analyse fehlten {count} Nachrichten, auf die sich der Verlauf bezieht.",
                            count=used.missing))
        return notes

    def section(self, mail_id: str) -> str:
        """The thread card of the mail page; empty for a mail without a conversation."""
        thread = self.thread_of(mail_id)
        if thread is None:
            notes = self._analysis_notes(mail_id)
            if not notes:
                return ""
            meta = "".join(f'<p class="meta">{e(note)}</p>' for note in notes)
            return (f'<section class="card mail-thread" aria-labelledby="verlauf-titel">'
                    f'<h2 id="verlauf-titel">{e(tr("Mailverlauf"))}</h2>{meta}</section>')
        said: dict[str, list[str]] = {}
        for statement in self.statements(thread):
            said.setdefault(statement.mail_id, []).append(statement.text)
        zone = self.site.configured_timezone
        entries = "".join(self._entry(other, mail_id, thread.links.get(other), said.get(other, []), zone)
                          for other in thread.mail_ids)
        notes = [tr("Zugeordnet über die Kopfzeilen der Mails; zitierter Text erscheint nur bei seiner Mail.")]
        if thread.left_out:
            notes.append(tr("{count} weitere Mails dieses Verlaufs liegen zeitlich weiter entfernt und sind nicht "
                            "aufgeführt.", count=thread.left_out))
        if thread.cyclic:
            notes.append(tr("Die Verweise der Mails widersprechen sich; die Reihenfolge folgt dem Eingang."))
        gap = self.missing(thread)
        if gap:
            notes.append(tr("Lücke: {count} Nachrichten, auf die sich dieser Verlauf bezieht, liegen nicht vor.",
                            count=gap))
        notes.extend(self._analysis_notes(mail_id))
        meta = "".join(f'<p class="meta">{e(note)}</p>' for note in notes)
        return (f'<section class="card mail-thread" aria-labelledby="verlauf-titel">'
                f'<h2 id="verlauf-titel">{e(tr("Mailverlauf"))} <span class="count">{len(thread.mail_ids)}</span></h2>'
                f'{meta}<ol class="thread-list">{entries}</ol></section>')

    def _head(self, mail_id: str) -> tuple[str, str, datetime]:
        """Subject, sender and time of a stored mail or of an own sent message."""
        message = self._sent.get(mail_id)
        if message is not None:
            return message.subject, message.sender, message.sent_at
        item = self._items[mail_id]
        return str(item["subject"]), str(item["sender"]), _received(item)

    def _entry(self, other: str, current: str, link: Link | None, said: list[str], zone: str) -> str:
        subject, sender, received = self._head(other)
        when = format_datetime_local(received, zone)
        who = sender_name(sender)
        own = other in self._sent
        reason = ""
        if link is not None:
            target = self._head(link.target)[0]
            named = (e(target) if link.target in self._sent
                     else f'<a href="/mail/{e(link.target)}#verlauf-titel">{e(target)}</a>')
            reason = f'<span class="thread-reason">{e(tr(REASONS[link.reason]))} {named}</span>'
        if own:
            # A sent message has no mail page; it is shown here only.
            title = f'<strong>{e(subject)}</strong> <span class="badge info">{e(tr("Eigene Antwort"))}</span>'
        elif other == current:
            title = f'<strong aria-current="page">{e(subject)}</strong>'
        else:
            title = f'<a href="/mail/{e(other)}">{e(subject)}</a>'
        body = ("".join(f"<blockquote>{e(text)}</blockquote>" for text in said) if said
                else f'<p class="meta">{e(tr("Kein eigener Text gespeichert."))}</p>')
        classes = "thread-entry" + (" current" if other == current else "") + (" own" if own else "")
        return (f'<li class="{classes}">'
                f'<div class="thread-head">{title}<span class="row-meta">{e(who)} · {e(when)}</span>{reason}</div>'
                f'{body}</li>')


__all__ = ["REASONS", "MailThreads"]
