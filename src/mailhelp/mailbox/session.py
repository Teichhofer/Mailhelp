"""Short-lived IMAP sessions shared by activation, drafts and reports."""
from collections.abc import Iterator
from contextlib import contextmanager

from ..config import MailboxSettings, Secrets, Settings
from .imap import ImapReader, reader_arguments


@contextmanager
def open_session(settings: Settings, secrets: Secrets, mailbox: MailboxSettings) -> Iterator[ImapReader]:
    """One IMAP session of *mailbox*; closed again on every exit."""
    address, options = reader_arguments(mailbox, secrets.imap_credentials(mailbox.id), settings.hosted_auth)
    reader = ImapReader(*address, settings.timeouts.imap.timeout_seconds, **options)
    try:
        yield reader
    finally:
        reader.close()
