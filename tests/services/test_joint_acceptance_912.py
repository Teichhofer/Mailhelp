"""9.12.4 (Planung 9.12, gemeinsame Abnahme): a moved parents' evening, a similar entry, a reminder and steps.

A school mail moves the parents' evening of class 4b to 21.01. and asks for a reply in three steps. The calendar
already holds a similarly named entry on that evening, so the event is a possible match (AP 44); it carries the
reminder suggested for school events, which the user changes (AP 39); the task's steps are taken over from the
description (AP 42). Until the user confirms, the simulated Google Calendar and Google Tasks receive only reads.
Both writes lose their answer once – a connection loss after the service stored the entry – and the next pass
finds each entry by its key instead of writing it again. Synthetic data only.
"""
from __future__ import annotations

import json
import re
from html import unescape

import httpx

from mailhelp.domain.proposal import ProposalStatus
from mailhelp.external import subtasks
from mailhelp.external.google_tasks import GoogleTasks
from mailhelp.persistence.storage import JsonStore
from mailhelp.proposals.precheck import DuplicatePreCheckService
from tests.fakes.calendar_fakes import FakeGoogleCalendar, google_writer, timed
from tests.fakes.shared_web_actions import Web
from tests.fakes.web_routes import progress_link
from tests.scenarios.web_scenario import mail_id, proposal, save_mail

NUMBER = 70
MAIL = mail_id(NUMBER)
TASKS = "/tasks/v1/lists/@default/tasks"


class Calendar(FakeGoogleCalendar):
    """Adds creating an event; ``lose_answer`` stores it but lets the answer get lost once."""

    lose_answer = False

    def __call__(self, request: httpx.Request) -> httpx.Response:
        if request.method == "POST" and request.url.path.endswith("/events"):
            self.requests.append(request)
            event = {"id": f"neu-{len(self.events) + 1}", "htmlLink": "https://calendar.example/neu",
                     "status": "confirmed", **json.loads(request.content)}
            self.events[event["id"]] = event
            if self.lose_answer:
                self.lose_answer = False
                raise httpx.ReadTimeout("synthetic answer lost", request=request)
            return httpx.Response(200, json=event)
        return super().__call__(request)


class Tasks:
    """A Google Tasks list; the step named in ``lose_answer`` is stored, but its answer gets lost once."""

    def __init__(self):
        self.tasks: list[dict] = []
        self.requests: list[httpx.Request] = []
        self.lose_answer = ""

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if request.method == "GET" and request.url.path == "/tasks/v1/users/@me/lists/@default":
            return httpx.Response(200, json={"id": "LIST-REAL"})
        if request.method == "GET" and request.url.path == TASKS:
            return httpx.Response(200, json={"items": self.tasks})
        if request.method == "GET":
            found = [task for task in self.tasks if request.url.path == f"{TASKS}/{task['id']}"]
            return httpx.Response(200, json=found[0]) if found else httpx.Response(404)
        assert request.method == "POST" and request.url.path == TASKS
        task = {"id": f"t{len(self.tasks) + 1}", **json.loads(request.content), **dict(request.url.params)}
        self.tasks.append(task)
        if task["title"] == self.lose_answer:
            self.lose_answer = ""
            raise httpx.ReadTimeout("synthetic answer lost", request=request)
        return httpx.Response(200, json=task)


class Token:
    def access_token(self):
        return "access-synthetic"

    def invalidate(self):
        raise AssertionError("not expected")


def writes(service) -> list[httpx.Request]:
    return [request for request in service.requests if request.method != "GET"]


def form_fields(web: Web, path: str, action: str) -> dict[str, str]:
    html = web.browser.request("GET", path).body.decode()
    block = re.search(rf'<form method="post" action="{re.escape(action)}".*?</form>', html, re.S)
    assert block, action
    found = {}
    for tag in re.findall(r"<(?:input|select)[^>]*>", block.group(0)):
        name, value = re.search(r'name="([^"]+)"', tag), re.search(r'value="([^"]*)"', tag)
        if name:
            found[name.group(1)] = unescape(value.group(1)) if value else ""
    return found


def test_joint_acceptance_moved_event_with_a_similar_entry_a_reminder_and_steps(tmp_path):
    calendar = Calendar(
        timed("alt", "Elternabend 4b", "2027-01-14T19:00:00+01:00", "2027-01-14T20:30:00+01:00"),
        timed("eigen", "Infoabend für Eltern der 4b", "2027-01-21T19:00:00+01:00", "2027-01-21T20:30:00+01:00"))
    calendar_writer, tasks = google_writer(calendar), Tasks()
    task_writer = GoogleTasks(Token(), "@default", transport=httpx.MockTransport(tasks))
    event = proposal(NUMBER, "elternabend", kind="event", title="Elternabend Klasse 4b",
                     description="Der Elternabend wird auf den 21.01. verschoben.",
                     start="2027-01-21T19:00:00+01:00", end="2027-01-21T20:30:00+01:00",
                     target="calendar-1", target_provider="google")
    reply = proposal(NUMBER, "rueckmeldung", title="Rückmeldung Klassenfahrt", due="2027-01-18",
                     description="- Formular ausfüllen\n- Unterschreiben lassen\n- Im Sekretariat abgeben",
                     target="@default", target_provider="google_tasks")
    # AP 44: the similarly named entry on the new evening is a possible match with its reasons.
    event = DuplicatePreCheckService(writer=calendar_writer).check_proposal(event)
    assert event.duplicate_match is not None and event.duplicate_match.matched_title == "Infoabend für Eltern der 4b"
    assert event.status == ProposalStatus.PENDING_CONFIRMATION

    with JsonStore(tmp_path) as store:
        save_mail(store, NUMBER, "Grundschule <schule@example.test>", "Elternabend verschoben", [event, reply])
        web = Web(store)
        web.dialog.write_executor.writers.update({"google_calendar": calendar_writer, "todoist": task_writer})
        card = web.browser.request("GET", f"/vorschlag/{MAIL}/elternabend").body.decode()
        assert "„Infoabend für Eltern der 4b“" in card and "ähnlicher Titel" in card
        # AP 39: the suggestion for a school event, changed by the user to one hour.
        assert "Erinnerung: 30 Minuten vor Beginn (Vorlauf für Schultermine)" in card
        path = f"/vorschlag/{MAIL}/elternabend/schnell?version=1"
        edit = form_fields(web, "/", path)
        edit.update(erinnerung="60")
        assert web.browser.request("POST", path, edit).status == 303
        # AP 42: the steps offered from the description, taken over by saving.
        steps = f"/vorschlag/{MAIL}/rueckmeldung/teilschritte?version=1"
        assert web.browser.request("POST", steps, form_fields(web, steps.split("?")[0], steps)).status == 303
        web.run()
        moved, task = (web.dialog.repository.load_current(MAIL, pid) for pid in ("elternabend", "rueckmeldung"))
        assert (moved.version, moved.reminder.minutes, task.version, len(task.subtasks)) == (2, 60, 2, 3)

        # Before any confirmation both services received reads only.
        assert writes(calendar) == [] and writes(tasks) == []

        # The event: confirming asks about the possible match; "Trotzdem anlegen" writes; the answer gets lost.
        calendar.lose_answer = True
        location = web.submit(web.form("/", proposal_id="elternabend", kind="confirm", version="2")).headers[
            "Location"]
        web.run()
        assert writes(calendar) == []
        web.submit(web.form(progress_link(location), kind="confirm_duplicate"))
        web.run()
        assert calendar.lose_answer is False  # the event was stored, its answer lost
        web.dialog.write_executor.resume()  # found by its key, not written again
        created = web.dialog.repository.load_current(MAIL, "elternabend")
        assert created.status == ProposalStatus.CREATED and len(writes(calendar)) == 1
        new = [item for item in calendar.events.values() if item["id"].startswith("neu-")]
        assert len(new) == 1 and new[0]["reminders"] == {"useDefault": False,
                                                          "overrides": [{"method": "popup", "minutes": 60}]}
        assert {"alt", "eigen"} <= calendar.events.keys()  # the user's own entries stay untouched

        # The task: created, then its steps; the answer to the second step gets lost.
        tasks.lose_answer = "Unterschreiben lassen"
        web.submit(web.form("/", proposal_id="rueckmeldung", kind="confirm", version="2"))
        web.run()
        assert tasks.lose_answer == ""  # the step was stored, its answer lost
        web.dialog.write_executor.resume()
        web.dialog.write_executor.resume()
        done = web.dialog.repository.load_current(MAIL, "rueckmeldung")
        assert subtasks.counts(done) == {"created": 3} and not subtasks.pending(done)
        titles = [task["title"] for task in tasks.tasks]
        assert sorted(titles) == sorted(["Rückmeldung Klassenfahrt", "Formular ausfüllen", "Unterschreiben lassen",
                                         "Im Sekretariat abgeben"])
        assert {task.get("parent") for task in tasks.tasks[1:]} == {done.external_id}
    calendar_writer.close()
    task_writer.close()
