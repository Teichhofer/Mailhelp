"""9.12.0 (Planung 9.12, AP 36): the calendar day page of a proposed event.

Opening reads the bound calendar only and queues nothing; date, time and target from the address preview another
day; the editor below saves exactly these values as a new version that still needs its own confirmation. A read
error is named. Synthetic data only.
"""
from __future__ import annotations

import re
from datetime import UTC, datetime

from mailhelp.domain.proposal import ProposalStatus
from mailhelp.external.contracts import CalendarOverlapEvent
from mailhelp.web.calendar_day_site import bound_reader
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import mail_id

EVENT, TASK = "elternabend", "formular"


def path(pid=EVENT, **query):
    address = f"/vorschlag/{mail_id(1)}/{pid}/kalendertag"
    return address + ("?" + "&".join(f"{name}={value}" for name, value in query.items()) if query else "")


class Reader:
    """A calendar that can only be read; any other call fails the test."""

    role = "calendar"

    def __init__(self, events=(), error: Exception | None = None):
        self.events, self.error, self.calls = list(events), error, []

    def fetch_events_in_window(self, start, end, *, strict=False):
        self.calls.append((start, end, strict))
        if self.error is not None:
            raise self.error
        return [item for item in self.events
                if datetime.fromisoformat(item.start["dateTime"]) < end
                and datetime.fromisoformat(item.end["dateTime"]) > start]


def event(ident, start, end, summary, **fields):
    return CalendarOverlapEvent.model_validate({"id": ident, "summary": summary, "start": {"dateTime": start},
                                                "end": {"dateTime": end}, **fields})


DAY = [event("chor", "2026-10-21T18:00:00+02:00", "2026-10-21T19:30:00+02:00", "Chorprobe"),
       event("arzt", "2026-10-21T08:00:00+02:00", "2026-10-21T09:00:00+02:00", "Arzt Kollegin",
             visibility="private"),
       event("sport", "2026-10-22T18:00:00+02:00", "2026-10-22T19:00:00+02:00", "Sportverein")]


def attach(web, reader):
    profiles = []
    web.site.calendar_day.reader = lambda profile: profiles.append(profile) or reader
    return profiles


def page(web, address):
    response = web.browser.request("GET", address)
    return response, response.body.decode()


def test_acceptance_the_day_is_shown_read_only_without_any_entry_or_command(web):
    reader = Reader(DAY)
    profiles = attach(web, reader)
    response, html = page(web, path(version=1))
    assert response.status == 200 and profiles == [1]
    assert "Arzt Kollegin" not in html
    assert html.index("Belegt") < html.index("Chorprobe") < html.index("Dieser Vorschlag")
    assert "Überschneidet sich mit dem Vorschlag" in html and "Sportverein" not in html
    assert "Nur lesend: Mailhelp trägt hier nichts ein." in html
    assert [(start, end, strict) for start, end, strict in reader.calls] == [
        (datetime(2026, 10, 20, 22, tzinfo=UTC), datetime(2026, 10, 21, 22, tzinfo=UTC), True)]
    assert web.site.commands._entries() == [] and web.writer.created == 0
    assert web.dialog.repository.load_current(mail_id(1), EVENT).version == 1


def test_acceptance_a_changed_date_and_time_are_previewed_and_saved_only_as_a_new_version(web):
    reader = Reader(DAY)
    attach(web, reader)
    response, html = page(web, path(version=1, tag="2026-10-22", uhrzeit="18:30"))
    assert response.status == 200 and "Sportverein" in html and "Chorprobe" not in html
    assert 'name="datum" type="date" value="2026-10-22"' in html and 'name="uhrzeit" type="time" value="18:30"' in html
    assert "Vortag" in html and "tag=2026-10-21" in html and "tag=2026-10-23" in html
    fields = dict(re.findall(r'<input type="hidden" name="([^"]+)" value="([^"]*)">',
                             html.split('class="inline-edit-form"')[1]))
    action = re.search(r'<form method="post" action="([^"]+)" class="inline-edit-form"', html).group(1)
    saved = web.browser.request("POST", action.replace("&amp;", "&"), {
        **fields, "title": "Elternabend Klasse 4b", "datum": "2026-10-22", "uhrzeit": "18:30"})
    assert saved.status == 303
    web.run()
    revised = web.dialog.repository.load_current(mail_id(1), EVENT)
    assert revised.version == 2 and revised.start.isoformat() == "2026-10-22T18:30:00+02:00"
    assert revised.status == ProposalStatus.PENDING_CONFIRMATION and web.writer.created == 0


def test_acceptance_a_read_error_is_shown_explicitly(web):
    attach(web, Reader(error=TimeoutError("langsam")))
    response, html = page(web, path())
    assert response.status == 200 and "konnte nicht gelesen werden" in html and "nicht, dass er frei ist" in html
    assert "noch nichts" not in html
    assert (("WARNING", "web", "calendar_day_read_failed"), {"error": "TimeoutError"}) in web.logger.events


def test_without_a_calendar_the_page_says_so(web):
    _response, html = page(web, path())
    assert "Für dieses Ziel ist kein Kalender verbunden." in html


def test_invalid_values_keep_the_proposal_values_and_are_named(web):
    reader = Reader(DAY)
    attach(web, reader)
    response, html = page(web, path(tag="2026-13-40", uhrzeit="25:99", zielprofil="7"))
    assert response.status == 422
    for text in ("Das Datum ist ungültig.", "Die Uhrzeit ist ungültig.", "Dieses Ziel steht nicht zur Wahl."):
        assert text in html
    assert "Chorprobe" in html and len(reader.calls) == 1


def test_a_newer_version_and_a_decided_proposal_are_named(web):
    attach(web, Reader(DAY))
    _response, html = page(web, path(version=9))
    assert "Angezeigt wird Version 1." in html and "Änderung speichern" in html
    decided = web.dialog.repository.load_current(mail_id(1), EVENT).model_copy(
        update={"status": ProposalStatus.REJECTED})
    web.dialog.persist(decided)
    _response, html = page(web, path(version=1))
    assert "bereits entschieden" in html and "Änderung speichern" not in html and "Chorprobe" in html


def test_only_events_with_a_date_have_a_day(web):
    response, html = page(web, path(TASK))
    assert response.status == 404 and "Nur Termine mit Datum" in html
    assert page(web, f"/vorschlag/{mail_id(1)}/fehlt/kalendertag")[0].status == 404


def test_the_editor_links_to_the_day_only_for_events(web):
    web.site.refresh_overview()
    home = web.browser.request("GET", "/").body.decode()
    assert f'href="/vorschlag/{mail_id(1)}/{EVENT}/kalendertag?version=1"' in home
    assert f"/{TASK}/kalendertag" not in home


def test_signed_out_visitors_are_sent_to_the_sign_in(web):
    web.browser.cookies.clear()
    response = web.browser.request("GET", path())
    assert response.status == 303 and response.headers["Location"] == "/anmelden"


def test_the_page_speaks_english(web):
    attach(web, Reader(DAY))
    web.browser.cookies["mailhelp_lang"] = "en"
    html = web.browser.request("GET", path()).body.decode()
    assert "Calendar day" in html and "Busy" in html and "Overlaps with the proposal" in html


def test_bound_reader_offers_only_a_readable_calendar_of_the_profile():
    readable = Reader()
    tasks = type("Tasks", (), {"role": "tasks", "fetch_events_in_window": lambda *a, **k: []})()
    mute = type("Mute", (), {"role": "calendar"})()
    writers = {"google_calendar": readable, "google_calendar:2": tasks, "google_calendar:3": mute}
    reader = bound_reader(lambda: writers)
    assert reader(1) is readable and reader(2) is None and reader(3) is None and reader(4) is None


def test_a_changed_target_reads_the_calendar_of_that_profile(profiled):
    from tests.scenarios.web_scenario import proposal, save_mail
    web, cfg = profiled.web, profiled.app.settings
    item = proposal(63, "profilabend", kind="event", title="Abendtermin", target=cfg.targets.calendar_target,
                    target_provider="google", start="2026-10-21T19:00:00+02:00", end="2026-10-21T20:00:00+02:00")
    save_mail(web.store, 63, "Büro <buero@example.test>", "Abend", [item])
    profiles = attach(web, Reader(DAY))
    address = f"/vorschlag/{mail_id(63)}/profilabend/kalendertag?version=1&zielprofil=2"
    response = web.browser.request("GET", address)
    html = response.body.decode()
    assert response.status == 200 and profiles == [2]
    assert '<option value="2" selected>Arbeit</option>' in html and "Chorprobe" in html
    assert web.browser.request("GET", address.replace("zielprofil=2", "zielprofil=")).status == 200
    assert profiles == [2, 1]


def test_an_all_day_proposal_has_no_time_field(web):
    from tests.scenarios.web_scenario import proposal, save_mail
    item = proposal(64, "sportfest", kind="event", title="Sportfest", start="2026-10-21", end="2026-10-22",
                    all_day=True, target="Familie")
    save_mail(web.store, 64, "Schule <schule@example.test>", "Sportfest", [item])
    attach(web, Reader(DAY))
    html = web.browser.request("GET", f"/vorschlag/{mail_id(64)}/sportfest/kalendertag").body.decode()
    assert "Sportfest" in html and 'id="kalendertag-uhrzeit"' not in html and "ganztägig" in html
