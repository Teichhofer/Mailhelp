"""9.12.2 (Planung 9.12, AP 39): the suggested reminder on the card and the user's own choice in the editor.

Changing or removing the reminder makes a new version that needs its own confirmation; the older confirmation is
refused. A change of an existing entry offers no reminder, it keeps the entry's own. Synthetic data only.
"""
from __future__ import annotations

import re
from datetime import date

import httpx

from mailhelp.domain.proposal import ReminderChoice
from mailhelp.external.http_writer import HttpWriter
from mailhelp.web.inline_edit import Values, read, reminder_options, shown
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import mail_id, proposal, save_mail

EVENT = "elternabend"
ZONE = "Europe/Berlin"


def path(pid=EVENT, version=1, number=1):
    return f"/vorschlag/{mail_id(number)}/{pid}/schnell?version={version}"


def editor(web, pid=EVENT, version=1, number=1, **fields):
    defaults = {"title": "Elternabend Klasse 4b", "datum": "2026-10-21", "uhrzeit": "19:00"}
    return {**web.form("/", action=path(pid, version, number)), **defaults, **fields}


def current(web, pid=EVENT, number=1):
    return web.dialog.repository.load_current(mail_id(number), pid)


def block(web, pid=EVENT, number=1) -> str:
    home = web.browser.request("GET", "/").body.decode()
    found = re.search(rf'<details class="inline-edit" id="schnell-{mail_id(number)}-{pid}">.*?</details>', home, re.S)
    assert found
    return found.group(0)


def test_acceptance_changing_or_removing_the_reminder_makes_a_new_version_to_confirm(web):
    assert "Erinnerung: 30 Minuten vor Beginn (Vorlauf für Schultermine)" in web.browser.request(
        "GET", f"/vorschlag/{mail_id(1)}/{EVENT}").body.decode()
    form = block(web)
    assert 'name="erinnerung"' in form and '<option value="auto" selected>Vorschlag von Mailhelp</option>' in form
    confirm = web.form("/", proposal_id=EVENT, kind="confirm")
    response = web.browser.request("POST", path(), editor(web, title="Elternabend Klasse 4b", erinnerung="1440"))
    assert response.status == 303
    web.run()
    revised = current(web)
    assert revised.version == 2 and revised.reminder == ReminderChoice(minutes=1440)
    assert revised.status == "pending_confirmation" and web.writer.created == 0
    assert web.submit(confirm).status == 409
    assert '<option value="1440" selected>1 Tag vorher</option>' in block(web)
    assert "Erinnerung: 1440 Minuten vor Beginn (von dir gewählt)" in web.browser.request(
        "GET", f"/vorschlag/{mail_id(1)}/{EVENT}").body.decode()
    # Removing it is a change of its own.
    web.browser.request("POST", path(version=2), editor(web, version=2, title="Elternabend Klasse 4b",
                                                        erinnerung="none"))
    web.run()
    assert current(web).version == 3 and current(web).reminder == ReminderChoice()
    # Back to the suggestion.
    web.browser.request("POST", path(version=3), editor(web, version=3, title="Elternabend Klasse 4b",
                                                        erinnerung="auto"))
    web.run()
    assert current(web).version == 4 and current(web).reminder is None
    assert "reminder" not in web.store.load(f"proposal-{mail_id(1)}-{EVENT}")


def test_an_offered_choice_only_and_the_conflict_keeps_the_entered_reminder(web):
    page = web.browser.request("POST", path(), editor(web, title="Elternabend Klasse 4b", erinnerung="17"))
    assert page.status == 422 and "Diese Erinnerung steht nicht zur Wahl." in page.body.decode()
    stale = editor(web, title="Elternabend Klasse 4b", erinnerung="60")
    web.dialog.persist(current(web).model_copy(update={"version": 2, "title": "Elternabend neu"}))
    conflict = web.browser.request("POST", path(), stale).body.decode()
    assert '<option value="60" selected>1 Stunde vorher</option>' in conflict


def test_an_all_day_event_offers_evening_times_and_a_change_offers_none(web):
    item = proposal(60, "fest", kind="event", title="Schulfest", all_day=True, start="2026-11-06",
                    end="2026-11-07", target="Familie")
    change = proposal(61, "verschoben", kind="event", title="Elternabend", classification="change",
                      start="2026-11-06T19:00:00+01:00", end="2026-11-06T20:00:00+01:00", target="Familie",
                      target_event_id="alt", time_changes=["Beginn 05.11. → 06.11."])
    save_mail(web.store, 60, "Schule <schule@example.test>", "Schulfest", [item])
    save_mail(web.store, 61, "Schule <schule@example.test>", "Verschiebung", [change])
    web.site.refresh_overview()
    assert '<option value="360">Am Vortag um 18:00 Uhr</option>' in block(web, "fest", 60)
    assert 'name="erinnerung"' not in block(web, "verschoben", 61)
    assert "Erinnerung: bleibt wie im Kalender" in web.browser.request(
        "GET", f"/vorschlag/{mail_id(61)}/verschoben").body.decode()
    web.browser.request("POST", path("fest", number=60), editor(web, "fest", number=60, title="Schulfest",
                                                                datum="2026-11-06", uhrzeit="", erinnerung="900"))
    web.run()
    assert current(web, "fest", 60).reminder == ReminderChoice(minutes=900)


def test_reading_the_form_directly():
    item = proposal(1, EVENT, kind="event", title="Elternabend", start="2026-10-21T19:00:00+02:00",
                    end="2026-10-21T20:30:00+02:00", target="Familie", reminder={"minutes": 45})
    assert shown(item, ZONE).reminder == "45"
    assert ("45", "45 Minuten vorher") in reminder_options(item)
    unchanged = Values("Elternabend", "2026-10-21", "19:00", reminder="45")
    assert read(unchanged, item, ZONE, {}) == ({}, None, {})
    # A form without the field changes nothing.
    assert read(Values("Elternabend", "2026-10-21", "19:00"), item, ZONE, {}) == ({}, None, {})
    task = proposal(1, "formular", title="Formular", due="2026-10-17")
    assert shown(task, ZONE).reminder == "" and read(Values("Formular", "2026-10-17", "", reminder="60"), task,
                                                     ZONE, {}) == ({}, None, {})


def test_the_confirmed_choice_is_what_the_calendar_receives():
    sent = []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.method == "POST":
            body = __import__("json").loads(request.content)
            sent.append(body)
            return httpx.Response(200, json={**body, "id": "neu", "htmlLink": "https://calendar.example/neu"})
        return httpx.Response(200, json={"items": [], "id": "owner@example.test"})
    writer = HttpWriter("google_calendar", "synthetic", "primary", calendar_timezone=ZONE,
                        transport=httpx.MockTransport(handler))
    chosen = proposal(1, EVENT, kind="event", title="Elternabend", status="confirmed", confirmed_web_actor=None,
                      start="2026-10-21T19:00:00+02:00", end="2026-10-21T20:30:00+02:00", target="primary",
                      reminder={"minutes": 1440})
    writer.create(chosen, "key-choice")
    whole_day = proposal(1, "tag", kind="event", title="Wandertag", status="confirmed", confirmed_web_actor=None,
                         all_day=True, start=date(2026, 10, 25), end=date(2026, 10, 26), target="primary")
    writer.create(whole_day, "key-day")
    writer.close()
    assert [body["reminders"]["overrides"] for body in sent] == [[{"method": "popup", "minutes": 1440}],
                                                                [{"method": "popup", "minutes": 360}]]
