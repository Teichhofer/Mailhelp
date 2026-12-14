"""Read all configured folders without processing cursors, models or mailbox writes."""
from __future__ import annotations

import base64
from collections.abc import Callable
from contextlib import AbstractContextManager
from datetime import datetime
from email import policy
from email.message import Message
from email.parser import BytesParser
from email.utils import getaddresses
from time import monotonic
from typing import Protocol, cast

from ..mailbox.imap import FetchedMail, ListedMailbox, MailCandidate, MessageNotFound
from .models import PdfReportSettings, PdfSnapshot, SnapshotMail


class ReportReader(Protocol):
    def list_folders(self) -> list[ListedMailbox]: ...
    def discover_since(self, folder: str, *, historical_start: datetime,
                       max_count: int | None) -> list[MailCandidate]: ...
    def fetch_uid(self, folder: str, uid: int, expected_uidvalidity: int) -> FetchedMail: ...


def collect(snapshot: PdfSnapshot, since: datetime, settings: PdfReportSettings,
            sources: list[tuple[str, Callable[[], AbstractContextManager[ReportReader]]]],
            clock: Callable[[], float] = monotonic) -> None:
    deadline, used, scanned = clock() + settings.timeout_seconds, 0, 0

    def check_time() -> None:
        if clock() >= deadline:
            raise OverflowError("time limit")

    for label, factory in sources:
        check_time()
        snapshot.sources.append(label)
        try:
            with factory() as reader:
                for folder in reader.list_folders():
                    source = label + " / " + folder.name
                    snapshot.sources.append(source)
                    try:
                        candidates = reader.discover_since(folder.name, historical_start=since,
                                                           max_count=None)
                        check_time()
                        for item in candidates:
                            check_time()
                            scanned += 1
                            if scanned > settings.max_messages:
                                raise OverflowError("limit")
                            try:
                                mail = reader.fetch_uid(item.folder, item.uid, item.uidvalidity)
                            except MessageNotFound:
                                snapshot.warnings.append(f"{source} / {item.uid}")
                                continue
                            used += len(mail.raw)
                            if used > settings.max_bytes:
                                raise OverflowError("limit")
                            _include(snapshot, mail, source, since)
                    except OverflowError:
                        raise
                    except Exception:
                        snapshot.warnings.append(source)
        except OverflowError:
            raise
        except Exception:
            snapshot.warnings.append(label)
        check_time()
    snapshot.mails.sort(key=lambda mail: (mail.received_at, mail.source))


def _include(snapshot: PdfSnapshot, mail: FetchedMail, source: str, since: datetime) -> None:
    if mail.received_at < since:
        return
    message = BytesParser(policy=policy.default).parsebytes(mail.raw)
    senders = getaddresses([str(value) for value in message.get_all("From", [])])
    if len(senders) != 1 or senders[0][1].casefold() != snapshot.sender.casefold():
        return
    snapshot.mails.append(SnapshotMail(received_at=mail.received_at, source=source,
                                     raw=base64.b64encode(mail.raw).decode("ascii")))
    snapshot.attachments += sum(1 for _ in attachments(message))
    if mail.oversized_attachments:
        snapshot.warnings.append(source + " / " + str(mail.uid))


def attachments(message: Message) -> list[Message]:
    """Treat attached multipart messages as one original, never lose their MIME envelope."""
    if (message.get_filename() or message.get_content_disposition() == "attachment"
            or message.get_content_maintype() == "message"
            or not message.is_multipart() and message.get_content_type() not in {"text/plain", "text/html"}):
        return [message]
    payload = message.get_payload()
    if isinstance(payload, list):
        return [part for child in cast(list[Message], payload) for part in attachments(child)]
    return []
