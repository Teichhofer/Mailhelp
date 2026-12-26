"""Stored mails with documents and meetings for the preparation page of 10.6.5 (synthetic data only)."""
from __future__ import annotations

import hashlib
import json
import re

import pytest

from mailhelp.processing.attachments import AttachmentCache
from tests.fakes.calendar_page import Calendar, attach, event, get
from tests.scenarios.web_scenario import mail_id, proposal, save_mail

MONTH = "/kalender?ansicht=monat&datum=2026-12-29"
SCHOOL = "Sekretariat <buero@schule.test>"
START, END = "2026-12-30T09:00:00+01:00", "2026-12-30T10:00:00+01:00"


def mail(web, number, *proposals, files=(), sender=SCHOOL, subject=None):
    save_mail(web.store, number, sender, subject or f"Betreff {number}", proposals, mail={
        "headers": {"from": sender, "subject": subject or f"Betreff {number}"}, "text": "Text",
        "date_header_parsed": f"2026-12-{number:02d}T10:00:00+01:00", "metadata": {},
        "extracted_attachments": [{"filename": name} for name in files]})
    if files:
        directory = AttachmentCache(web.store).directory(mail_id(number))
        directory.mkdir(parents=True)
        data = b"%PDF-1"
        for index, _name in enumerate(files):
            (directory / f"original-{index}.bin").write_bytes(data)
        (directory / "originals.json").write_text(json.dumps({"files": {str(index): {
            "filename": name, "content_type": "application/pdf", "size_bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest()} for index, name in enumerate(files)}}), encoding="utf-8")


def meeting(number, pid="sitzung", **fields):
    return proposal(number, pid, **{"kind": "event", "title": "Schulsitzung", "start": START, "end": END,
                                    "target": "ziel1", "target_provider": "google", **fields})


def links(html):
    return re.findall(r'<a class="calendar-prepare" href="([^"]+)"', html)


def created(number, **fields):
    return meeting(number, status="created", external_id="a", **fields)


def opened(web, address=MONTH, number=0):
    """The address of the *number*-th entry's preparation on a calendar page."""
    return links(get(web, address)[1])[number]


@pytest.fixture
def school(web):
    mail(web, 1, created(1), proposal(1, "formular", title="Formular abgeben", due="2026-12-29"),
         files=["Tagesordnung.pdf"])
    calendar = Calendar(event("a", START, END, "Schulsitzung", location="Raum 12"))
    attach(web, p1=calendar)
    web.calendar = calendar
    return web
