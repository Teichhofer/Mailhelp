"""Bounded, defensive MIME preparation without fetching external resources."""
from __future__ import annotations

import json
import re
import unicodedata
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import UTC, datetime
from email import policy
from email.message import Message
from email.parser import BytesHeaderParser, BytesParser
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from typing import Any

from ..domain.relevance import list_key
from ..text.attachment_extractor import extract_attachment_text
from ..text.calendar_parser import parse_icalendar


@dataclass(frozen=True)
class MimeLimits:
    max_mail_bytes: int
    max_attachment_bytes: int = 5_000_000
    max_header_bytes: int = 64_000
    max_display_header_characters: int = 500
    max_mime_parts: int = 100
    max_decoded_text_bytes: int = 1_000_000
    max_html_characters: int = 1_000_000
    max_html_tags: int = 20_000
    max_html_depth: int = 100
    max_llm_payload_bytes: int = 500_000


class MimeLimitExceeded(ValueError):
    """A safe-to-display resource-limit failure (never contains mail content)."""

    def __init__(self, limit: str) -> None:
        self.limit = limit
        super().__init__(f"E-Mail-Verarbeitung abgebrochen: konfigurierte Grenze '{limit}' überschritten")


def extract_display_headers(raw: bytes, limits: int | MimeLimits | object) -> dict[str, str]:
    """Read only a complete, bounded header block for safe failure displays.

    This deliberately has no full-message fallback.  If the header/body separator
    is outside the inspected prefix, both values are unavailable.
    """
    configured = _limits(limits)
    prefix = raw[:configured.max_header_bytes + 1]
    matches = [(prefix.find(separator), separator) for separator in (b"\r\n\r\n", b"\n\n")]
    matches = [(position, separator) for position, separator in matches if position >= 0]
    if not matches:
        return {"from": "—", "subject": "—"}
    position, separator = min(matches, key=lambda item: item[0])
    end = position + len(separator)
    if end > configured.max_header_bytes:
        return {"from": "—", "subject": "—"}
    message = BytesHeaderParser(policy=policy.default).parsebytes(prefix[:end])

    def display(name: str) -> str:
        values = message.get_all(name, [])
        if len(values) != 1:
            return "—"
        value = _clean_display(str(values[0]))
        return value if value and len(value) <= configured.max_display_header_characters else "—"

    return {"from": display("From"), "subject": display("Subject")}


def extract_list_signals(raw: bytes, limits: int | MimeLimits | object) -> dict[str, object]:
    """7.7: the list and automation headers of a complete, bounded header block.

    Untrusted and only compared, never evaluated: values are cleaned, cut and lowercased. A header
    block that does not end within the inspected prefix yields no signals.
    """
    configured = _limits(limits)
    prefix = raw[:configured.max_header_bytes + 1]
    ends = [position + len(separator) for separator in (b"\r\n\r\n", b"\n\n")
            if (position := prefix.find(separator)) >= 0]
    if not ends or min(ends) > configured.max_header_bytes:
        return {}
    message = BytesHeaderParser(policy=policy.default).parsebytes(prefix[:min(ends)])

    def value(name: str, limit: int) -> str:
        return _clean_display(str(message.get(name, ""))).casefold()[:limit]

    return {"list_id": list_key(value("List-Id", 200)), "list_unsubscribe": message.get("List-Unsubscribe") is not None,
            "precedence": value("Precedence", 50), "auto_submitted": value("Auto-Submitted", 50)}


def _clean_display(value: str) -> str:
    """Normalize an untrusted header into one Telegram-safe display line."""
    value = unicodedata.normalize("NFKC", value)
    value = "".join(" " if char in "\r\n\t" else char for char in value)
    value = "".join(char for char in value if unicodedata.category(char) not in {"Cc", "Cf", "Cs"})
    return re.sub(r"\s+", " ", value).strip()


class _TextHTML(HTMLParser):
    _ignored = frozenset({"script", "style", "noscript", "object", "embed", "iframe", "svg", "canvas"})
    _breaks = frozenset({"address", "article", "br", "div", "footer", "h1", "h2", "h3", "h4", "h5", "h6",
                         "header", "li", "p", "section", "tr"})
    _void = frozenset({"area", "base", "br", "col", "hr", "img", "input", "link", "meta", "param", "source",
                       "track", "wbr"})

    def __init__(self, limits: MimeLimits) -> None:
        super().__init__(convert_charrefs=True)
        self.limits, self.depth, self.tags = limits, 0, 0
        self.parts: list[str] = []
        self.ignored_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        del attrs
        self.tags += 1
        self.depth += 1
        if self.tags > self.limits.max_html_tags:
            raise MimeLimitExceeded("max_html_tags")
        if self.depth > self.limits.max_html_depth:
            raise MimeLimitExceeded("max_html_depth")
        if self.ignored_depth or tag in self._ignored:
            self.ignored_depth += 1
        elif tag in self._breaks:
            self.parts.append("\n")
        if tag in self._void:
            if self.ignored_depth:
                self.ignored_depth -= 1
            self.depth -= 1

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        if tag not in self._void:
            self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        if self.ignored_depth:
            self.ignored_depth -= 1
        elif tag in self._breaks:
            self.parts.append("\n")
        self.depth = max(0, self.depth - 1)

    def handle_data(self, data: str) -> None:
        if not self.ignored_depth:
            self.parts.append(data)


# 9.11.7: recipients tell the model whose roster entry or request is the user's own; a long
# distribution list must not crowd out the mail text.
RECIPIENT_HEADER_CHARACTERS = 1_000


def _recipients(value: str) -> str:
    value = _clean(value)
    return value if len(value) <= RECIPIENT_HEADER_CHARACTERS else value[:RECIPIENT_HEADER_CHARACTERS] + " …"


def _clean(value: str) -> str:
    value = unicodedata.normalize("NFKC", value.replace("\r\n", "\n").replace("\r", "\n"))
    value = "".join(char for char in value if char in "\n\t" or unicodedata.category(char) not in {"Cc", "Cf", "Cs"})
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in value.split("\n")]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def _decode(part: Message) -> str:
    payload = part.get_payload(decode=True)
    if payload is None:
        raw = part.get_payload()
        return raw if isinstance(raw, str) else ""
    assert isinstance(payload, bytes)  # a decoded leaf part is always bytes
    charset = part.get_content_charset() or "utf-8"
    try:
        return payload.decode(charset, errors="replace")
    except LookupError:
        return payload.decode("utf-8", errors="replace")


def _body(part: Message, limits: MimeLimits) -> str:
    value = _decode(part)
    if part.get_content_type() == "text/html":
        if len(value) > limits.max_html_characters:
            raise MimeLimitExceeded("max_html_characters")
        parser = _TextHTML(limits)
        parser.feed(value)
        parser.close()
        value = "".join(parser.parts)
    return _clean(value)


def _limits(value: int | MimeLimits | object) -> MimeLimits:
    if isinstance(value, int):
        return MimeLimits(value)
    return MimeLimits(**{name: getattr(value, name) for name in MimeLimits.__dataclass_fields__})


def _date_context(message: Message, received_at: datetime, user_timezone: str) -> dict[str, object]:
    """Keep the untrusted source value separate from a conservative interpretation."""
    original = _clean(str(message.get("Date", "")))
    parsed: datetime | None = None
    status = "missing"
    if original:
        try:
            candidate = parsedate_to_datetime(original)
        except (TypeError, ValueError, OverflowError):
            status = "invalid"
        else:
            if candidate.tzinfo is None or candidate.utcoffset() is None:
                status = "naive"
            else:
                parsed, status = candidate, "valid"
                if abs((candidate.astimezone(UTC) - received_at.astimezone(UTC)).total_seconds()) > 7 * 86400:
                    status = "conflicting"
    return {"date_header_original": original, "date_header_parsed": parsed.isoformat() if parsed else None,
            "imap_received_at": received_at.isoformat(), "user_timezone": user_timezone,
            "date_context_status": status}


def _omit_attachments(part: Message) -> int:
    """Remove attachment subtrees and return their number."""
    payload = part.get_payload()
    if not part.is_multipart():
        return 0
    assert isinstance(payload, list)
    retained: list[Message | str] = []
    attachments = 0
    for child in payload:
        assert isinstance(child, Message)  # children of a multipart part are messages
        is_attachment = (
            child.get_content_disposition() == "attachment"
            or child.get_filename() is not None
            or (not child.is_multipart() and child.get_content_type() not in {"text/plain", "text/html"})
        )
        if is_attachment:
            attachments += 1
        else:
            attachments += _omit_attachments(child)
            retained.append(child)
    part.set_payload(retained)
    return attachments


def attachment_parts(message: Message) -> Iterator[tuple[str, str, bytes]]:
    """Yield every attachment leaf in a stable order with its decoded payload.

    Vision OCR (``mailhelp.processing.vision``) walks the same parts later; the shared
    order maps each part to its entry in ``extracted_attachments``.
    """
    for child in message.walk():
        if child.is_multipart():
            continue
        is_attachment = (
            child.get_content_disposition() == "attachment"
            or child.get_filename() is not None
            or child.get_content_type() not in {"text/plain", "text/html"}
        )
        if not is_attachment:
            continue
        content = child.get_payload(decode=True)
        assert content is None or isinstance(content, bytes)  # leaf parts decode to bytes
        yield (child.get_filename() or "unnamed",
               child.get_content_type() or "application/octet-stream",
               content or b"")


def _collect_and_extract_attachments(
    message: Message, user_timezone: str, max_attachment_bytes: int
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Collect attachment parts and extract calendar events and document texts."""

    calendar_events: list[dict[str, Any]] = []
    extracted_attachments: list[dict[str, Any]] = []

    for filename, content_type, payload in attachment_parts(message):
        lower_name = filename.lower()
        lower_type = content_type.lower()
        if len(payload) > max_attachment_bytes:
            extracted = extract_attachment_text(filename, content_type, payload, max_bytes=max_attachment_bytes)
            extracted_attachments.append(extracted.model_dump(mode="json"))
        elif lower_name.endswith(".ics") or "calendar" in lower_type:
            try:
                events = parse_icalendar(payload, default_timezone=user_timezone)
                for ev in events:
                    # 9.11.1: the instance key only when present, so the analysis input of every other
                    # invitation stays exactly as before.
                    calendar_events.append(ev.model_dump(
                        mode="json", exclude={"recurrence_id"} if ev.recurrence_id is None else set()))
                extracted_attachments.append({
                    "filename": filename[:500],
                    "content_type": content_type[:200],
                    "size_bytes": len(payload),
                    "text": f"Kalendereinladung mit {len(events)} Termin(en) geparst.",
                    "extraction_status": "success",
                    "character_count": 0,
                })
            except Exception:
                extracted_attachments.append({
                    "filename": filename[:500],
                    "content_type": content_type[:200],
                    "size_bytes": len(payload),
                    "text": "",
                    "extraction_status": "error",
                    "character_count": 0,
                })
        else:
            extracted = extract_attachment_text(filename, content_type, payload, max_bytes=max_attachment_bytes)
            extracted_attachments.append(extracted.model_dump(mode="json"))

    return extracted_attachments, calendar_events


def prepare(raw: bytes, limits: int | MimeLimits | object,
            received_at: datetime | None = None, user_timezone: str = "UTC") -> dict[str, object]:
    """Return distinct untrusted header/text fields plus non-sensitive preparation metadata."""
    configured = _limits(limits)
    message = BytesParser(policy=policy.default).parsebytes(raw)
    extracted_attachments, calendar_events = _collect_and_extract_attachments(
        message, user_timezone, configured.max_attachment_bytes)
    attachments = _omit_attachments(message)
    # Large transfer-encoded attachments must not prevent processing the mail
    # body.  For an oversized raw message, enforce the limit again after all
    # attachment subtrees have been removed.
    if (len(raw) > configured.max_mail_bytes
            and len(message.as_bytes(policy=policy.default)) > configured.max_mail_bytes):
        raise MimeLimitExceeded("max_mail_bytes")
    received = received_at or datetime.min.replace(tzinfo=UTC)
    if received.tzinfo is None or received.utcoffset() is None:
        raise ValueError("IMAP-Empfangszeitpunkt muss zeitzonenbehaftet sein")
    leaves = [part for part in message.walk() if not part.is_multipart()]
    if len(leaves) > configured.max_mime_parts:
        raise MimeLimitExceeded("max_mime_parts")
    decoded_bytes = 0
    plain: list[str] = []
    html: list[str] = []
    for part in leaves:
        content_type = part.get_content_type()
        if content_type not in {"text/plain", "text/html"}:
            attachments += 1
            continue
        body = _body(part, configured)
        decoded_bytes += len(body.encode("utf-8"))
        if decoded_bytes > configured.max_decoded_text_bytes:
            raise MimeLimitExceeded("max_decoded_text_bytes")
        (plain if content_type == "text/plain" else html).append(body)
    text = "\n".join(plain or html)
    shortened = bool(re.search(r"\n(?:-- ?$|On .+ wrote:$|Am .+ schrieb .+:$)", text, re.MULTILINE))
    text = re.split(r"\n(?:-- ?$|On .+ wrote:$|Am .+ schrieb .+:$)", text, maxsplit=1, flags=re.MULTILINE)[0].strip()
    result: dict[str, object] = {
        "headers": {name: _clean(str(message.get(source, ""))) for name, source in (
            ("from", "From"), ("subject", "Subject"), ("date", "Date"), ("message_id", "Message-ID"),
            ("reply_to", "Reply-To"), ("references", "References"), ("in_reply_to", "In-Reply-To"))}
        # 9.11.7: the prompts compare roster names and addressed persons with headers.to.
        | {name: _recipients(str(message.get(source, ""))) for name, source in (("to", "To"), ("cc", "Cc"))},
        "text": text,
        "metadata": {"attachments_omitted": attachments, "text_shortened": shortened},
        "extracted_attachments": extracted_attachments,
        "calendar_events": calendar_events,
        **_date_context(message, received, user_timezone),
    }
    # Preserve all occurrences for conservative duplicate handling.  They are
    # untrusted input and are normalized only at the duplicate-index boundary.
    result["message_ids"] = [_clean(str(value)) for value in message.get_all("Message-ID", [])]
    encoded = json.dumps(result, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if len(encoded) > configured.max_llm_payload_bytes:
        raise MimeLimitExceeded("max_llm_payload_bytes")
    return result
