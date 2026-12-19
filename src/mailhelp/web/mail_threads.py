"""9.11.0: the conversation a mail belongs to, on the mail page; local only, no AI service.

The threads are derived from the archive index (``review.threads``) and built again whenever the archive
changed. A mail of another mailbox never joins a thread, a deleted mail is no longer in the index, and the
page shows only what each stored mail wrote itself – never quoted text.
"""
from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any

from .. import state_names
from ..domain.mail import MailState
from ..formatting import format_datetime_local
from ..i18n import tr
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

    def threads(self) -> dict[str, Thread]:
        """Mail id -> its thread, for every stored mail that has one."""
        queries = self.site.archive.queries
        items = queries.items()
        revision = self.site.views.store.archive_revision
        if revision != self._revision:
            mails = [ThreadMail(mail_id=str(item["id"]), account=str(item["account"]), received=_received(item),
                                sender=str(item["sender"]), subject=str(item["subject"]),
                                own_ids=tuple(item["thread_ids"]["own"]),
                                reply_to=tuple(item["thread_ids"]["reply_to"]),
                                references=tuple(item["thread_ids"]["references"]))
                     for item in items]
            self._threads = build(mails)
            self._items = {str(item["id"]): item for item in items}
            self._revision = revision
        return self._threads

    def thread_of(self, mail_id: str) -> Thread | None:
        return self.threads().get(mail_id)

    def statements(self, thread: Thread) -> list[Statement]:
        """What each mail of *thread* wrote itself; a mail whose text is gone contributes nothing."""
        texts: dict[str, str | None] = {}
        store = self.site.views.store
        for mail_id in thread.mail_ids:
            try:
                state = store.peek_model(state_names.mail(mail_id), MailState)
            except CorruptState:
                state = None
            prepared = state.prepared if state is not None else None
            texts[mail_id] = prepared.text if prepared is not None else None
        return statements(thread, texts)

    def section(self, mail_id: str) -> str:
        """The thread card of the mail page; empty for a mail without a conversation."""
        thread = self.thread_of(mail_id)
        if thread is None:
            return ""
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
        meta = "".join(f'<p class="meta">{e(note)}</p>' for note in notes)
        return (f'<section class="card mail-thread" aria-labelledby="verlauf-titel">'
                f'<h2 id="verlauf-titel">{e(tr("Mailverlauf"))} <span class="count">{len(thread.mail_ids)}</span></h2>'
                f'{meta}<ol class="thread-list">{entries}</ol></section>')

    def _entry(self, other: str, current: str, link: Link | None, said: list[str], zone: str) -> str:
        item = self._items[other]
        when = format_datetime_local(_received(item), zone)
        who = sender_name(str(item["sender"]))
        reason = ""
        if link is not None:
            target = self._items[link.target]
            reason = (f'<span class="thread-reason">{e(tr(REASONS[link.reason]))} '
                      f'<a href="/mail/{e(link.target)}#verlauf-titel">{e(str(target["subject"]))}</a></span>')
        title = (f'<strong aria-current="page">{e(str(item["subject"]))}</strong>' if other == current
                 else f'<a href="/mail/{e(other)}">{e(str(item["subject"]))}</a>')
        body = ("".join(f"<blockquote>{e(text)}</blockquote>" for text in said) if said
                else f'<p class="meta">{e(tr("Kein eigener Text gespeichert."))}</p>')
        return (f'<li class="thread-entry{" current" if other == current else ""}">'
                f'<div class="thread-head">{title}<span class="row-meta">{e(who)} · {e(when)}</span>{reason}</div>'
                f'{body}</li>')


__all__ = ["REASONS", "MailThreads"]
