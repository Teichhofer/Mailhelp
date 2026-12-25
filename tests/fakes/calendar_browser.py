"""Simulated calendars and mails for the browser tests of the calendar page and the preparation (10.6)."""
from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime

from mailhelp.external.contracts import CalendarOverlapEvent, WindowRead
from mailhelp.processing.attachments import AttachmentCache
from mailhelp.review.calendar_sources import CalendarBinding
from tests.scenarios.web_scenario import mail_id, proposal, save_mail

NOW = datetime(2026, 12, 29, 9, tzinfo=UTC)
WEDNESDAY = ("2026-12-30T09:00:00+01:00", "2026-12-30T10:00:00+01:00")
THURSDAY = ("2026-12-31T11:00:00+01:00", "2026-12-31T12:00:00+01:00")
LONG = "Sitzungsunterlagen mit einem sehr langen Dateinamen für die Vorbereitung.pdf"


class Calendar:
    """A calendar that can only be read; it answers with the entries of the window."""

    def __init__(self, *events, error=None):
        self.events, self.error, self.reads = events, error, 0

    def read_window(self, start, end):
        self.reads += 1
        if self.error is not None:
            return WindowRead(error=self.error)
        return WindowRead(tuple(item for item in self.events
                                if _moment(item.start) < end and _moment(item.end) > start))

    def account_binding(self):
        return "sample"


def _moment(raw):
    return datetime.fromisoformat(raw.get("dateTime") or raw["date"] + "T00:00:00+01:00")


def event(ident, summary, times=WEDNESDAY, **fields):
    key = "date" if len(times[0]) == 10 else "dateTime"
    return CalendarOverlapEvent.model_validate({"id": ident, "summary": summary, "start": {key: times[0]},
                                                "end": {key: times[1]}, **fields})


def calendars(mailhelp, family=None, work=None):
    """Two calendars; the school meeting of the first has an open move from Wednesday to Thursday."""
    family = family or Calendar(
        event("sitzung", "Schulsitzung", location="Raum 4"), event("ferien", "Weihnachtsferien",
                                                                   ("2026-12-23", "2027-01-07")),
        event("arzt", "Arzttermin Kollegin", visibility="private"),
        event("sitzung-2", "Schulsitzung", ("2027-01-13T09:00:00+01:00", "2027-01-13T10:00:00+01:00")))
    work = work or Calendar(event("lang", "Sehr lange Besprechung " * 6, THURSDAY))
    bound = {1: CalendarBinding(1, "google", "familie", family), 2: CalendarBinding(2, "google", "arbeit", work)}
    mailhelp.site.clock = lambda: NOW
    mailhelp.site.calendar.resolve = lambda number: bound[number]
    mailhelp.site.calendar.offered = lambda: {1: "Familie · Google Kalender", 2: "Arbeit · Google Kalender"}
    mailhelp.dialog.persist(proposal(
        1, "verlegt", kind="event", title="Schulsitzung", classification="change", target_event_id="sitzung",
        time_changes=["Beginn"], start=THURSDAY[0], end=THURSDAY[1], target="familie", target_provider="google"))
    mailhelp.site.refresh_overview(force=True)
    return family, work


def letter(mailhelp, number, subject, *proposals, filename=""):
    save_mail(mailhelp.store, number, "Sekretariat <buero@schule.test>", subject, proposals, mail={
        "headers": {"from": "Sekretariat <buero@schule.test>", "subject": subject}, "text": "Text der Mail.",
        "date_header_parsed": f"2026-12-{number:02d}T10:00:00+01:00", "metadata": {},
        "extracted_attachments": [{"filename": filename}] if filename else []})
    if filename:
        directory, data = AttachmentCache(mailhelp.store).directory(mail_id(number)), b"%PDF-1"
        directory.mkdir(parents=True)
        (directory / "original-0.bin").write_bytes(data)
        (directory / "originals.json").write_text(json.dumps({"files": {"0": {
            "filename": filename, "content_type": "application/pdf", "size_bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest()}}}), encoding="utf-8")


def prepared(mailhelp):
    letter(mailhelp, 20, "Einladung zur Schulsitzung", proposal(
        20, "sitzung", kind="event", title="Schulsitzung", start=WEDNESDAY[0], end=WEDNESDAY[1], target="familie",
        target_provider="google", status="created", external_id="sitzung"),
        proposal(20, "mitbringen", title="Protokoll mitbringen", due="2026-12-30"), filename=LONG)
    letter(mailhelp, 21, "Vielleicht dieselbe Sitzung", proposal(
        21, "aehnlich", kind="event", title="Schulsitzung", start=WEDNESDAY[0], end=WEDNESDAY[1], target="familie",
        target_provider="google", status="already_exists", duplicate_match={
            "source": "google_calendar", "matched_title": "Schulsitzung", "external_id": "sitzung"}))
    mailhelp.site.refresh_overview(force=True)
