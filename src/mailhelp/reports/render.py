"""Passive PDF pages and byte-exact originals. Runs only in the bounded child process."""
from __future__ import annotations

import base64
import io
import re
from email import policy
from email.message import EmailMessage, Message
from email.parser import BytesParser
from pathlib import Path
from typing import cast

import reportlab
from PIL import Image
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from ..i18n import tr
from ..mailbox.mime import MimeLimits, _TextHTML
from .models import PdfSnapshot
from .source import attachments


class Pages:
    def __init__(self, maximum: int) -> None:
        self.writer = PdfWriter()
        self.maximum = maximum
        font = Path(reportlab.__file__).parent / "fonts" / "Vera.ttf"
        pdfmetrics.registerFont(TTFont("ReportText", str(font)))
        self.missing_glyphs = False

    def text(self, lines: list[str]) -> None:
        output = io.BytesIO()
        canvas = Canvas(output, pagesize=(595, 842))
        y = 790
        canvas.setFont("ReportText", 10)
        for paragraph in lines:
            for line in self.wrap(paragraph):
                if y < 50:
                    canvas.showPage()
                    canvas.setFont("ReportText", 10)
                    y = 790
                canvas.drawString(45, y, line)
                y -= 15
        canvas.save()
        self.add(PdfReader(output))

    def wrap(self, text: str) -> list[str]:
        glyphs = pdfmetrics.getFont("ReportText").face.charToGlyph
        self.missing_glyphs |= any(ord(char) not in glyphs for char in text if char not in '\n\r\t')
        # Keep every character; measure long words too, so no untrusted string can leave the page.
        result = []
        for paragraph in text.expandtabs(4).splitlines() or [""]:
            line = ""
            for char in paragraph:
                if pdfmetrics.stringWidth(line + char, "ReportText", 10) > 500:
                    result.append(line)
                    line = ""
                line += char
            result.append(line)
        return result

    def add(self, reader: PdfReader) -> None:
        if reader.is_encrypted or len(reader.pages) + len(self.writer.pages) > self.maximum:
            raise ValueError("pages")
        for page in reader.pages:
            # Import content only; annotations, page actions and interactive fields cannot execute.
            self.writer.add_page(page, excluded_keys=["/Annots", "/AA", "/A"])


def _body(message: EmailMessage) -> str:
    part = message.get_body(preferencelist=("plain", "html"))
    if part is None:
        return tr("Kein darstellbarer Nachrichtentext. Original-E-Mail ist eingebettet.")
    text = cast(bytes, part.get_payload(decode=True) or b"")
    try:
        decoded = text.decode(part.get_content_charset() or "utf-8", errors="replace")
    except LookupError:
        decoded = text.decode("utf-8", errors="replace")
    if part.get_content_type() == "text/html":
        parser = _TextHTML(MimeLimits(max_mail_bytes=len(text), max_html_characters=len(decoded)))
        parser.feed(decoded)
        parser.close()
        return "".join(parser.parts)
    return decoded


def _payload(part: Message) -> bytes:
    payload = part.get_payload(decode=True)
    if payload is not None:
        return cast(bytes, payload)
    children = part.get_payload()
    if isinstance(children, list):
        return b"\r\n".join(child.as_bytes(policy=policy.SMTP) for child in cast(list[Message], children))
    return b""


def _attachment(pages: Pages, part: Message, data: bytes) -> str:
    kind = part.get_content_type()
    try:
        if not data or part.defects:
            raise ValueError("missing or malformed attachment")
        if kind == "application/pdf":
            pages.add(PdfReader(io.BytesIO(data)))
        elif kind.startswith("image/"):
            with Image.open(io.BytesIO(data)) as image:
                if image.width * image.height > 20_000_000 or getattr(image, "n_frames", 1) != 1:
                    raise ValueError("image limit")
                output = io.BytesIO()
                image.convert("RGB").save(output, format="PDF", resolution=100)
                pages.add(PdfReader(output))
        elif kind == "text/plain":
            pages.text([data.decode(part.get_content_charset() or "utf-8")])
        else:
            return tr("Nur als Originaldatei eingebettet; keine Seitendarstellung für dieses Format.")
    except Exception:
        return tr("Seitendarstellung fehlgeschlagen; verfügbare Originaldatei ist eingebettet.")
    return tr("Als Seiten dargestellt und als Originaldatei eingebettet.")


def render(snapshot: PdfSnapshot, maximum: int) -> bytes:
    pages = Pages(maximum)
    toc = [tr("E-Mail-Bericht"), snapshot.sender + " / " + snapshot.since, tr("Inhaltsverzeichnis")]
    for index, mail in enumerate(snapshot.mails, 1):
        message = BytesParser(policy=policy.default).parsebytes(base64.b64decode(mail.raw))
        toc.append(f'{index}. {mail.received_at.isoformat()} / {message.get("Subject", "")}')
    toc += [tr("Durchsuchte Quellen"), *snapshot.sources]
    if snapshot.warnings:
        toc += [tr("Unvollständiger Bericht: Folgende Quellen oder Anhänge sind nicht vollständig verfügbar."),
                *snapshot.warnings]
    pages.text(toc)
    for index, mail in enumerate(snapshot.mails, 1):
        raw = base64.b64decode(mail.raw)
        message = BytesParser(policy=policy.default).parsebytes(raw)
        start = len(pages.writer.pages)
        pages.text([f'{index}. {message.get("Subject", "")}',
                    tr("Absender") + ': ' + str(message.get("From", "")),
                    tr("Empfänger") + ': ' + str(message.get("To", "")),
                    'Cc: ' + str(message.get("Cc", "")),
                    tr("Empfangen") + ': ' + mail.received_at.isoformat(), mail.source, "", _body(message)])
        pages.writer.add_outline_item(f'{index}. {message.get("Subject", "")}', start)
        pages.writer.add_attachment(f'mail-{index}.eml', raw)
        inventory = [tr("Anhangsverzeichnis") + f' / {index}']
        for number, part in enumerate(attachments(message), 1):
            name = re.sub(r'[\x00-\x1f/\\]', '_', part.get_filename() or f'attachment-{number}')[:180]
            name = f'{index}-{number}-{name}'
            data = _payload(part)
            pages.writer.add_attachment(name, data)
            pages.text([tr("Anhang") + ': ' + name])
            inventory.append(name + ': ' + _attachment(pages, part, data))
        pages.text(inventory)
    if pages.missing_glyphs:
        pages.text([tr("Einige Schriftzeichen sind nicht darstellbar. "
                       "Vollständige Original-E-Mails sind eingebettet.")])
    # No imported document catalog, JavaScript, open actions, forms or external references.
    pages.writer.root_object.pop(NameObject("/OpenAction"), None)
    output = io.BytesIO()
    pages.writer.write(output)
    return output.getvalue()
