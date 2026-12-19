"""9.12.3 (Planung 9.12, AP 42): steps of a complex task – written after the task, each step at most once.

Synthetic data only; Google Tasks and Todoist are simulated APIs.
"""
from __future__ import annotations

import json

import httpx
import pytest

from mailhelp.domain.proposal import Proposal, ProposalStatus, Subtask, SubtaskResult
from mailhelp.external import subtasks
from mailhelp.external.google_tasks import GoogleTasks
from mailhelp.external.http_writer import HttpWriter
from tests.scenarios.web_scenario import proposal as make_proposal

LIST = "/tasks/v1/lists/@default/tasks"
STEPS = [Subtask(key="s1", title="Formular ausfüllen", source="- Formular ausfüllen"),
         Subtask(key="s2", title="Unterschreiben lassen", source="- Unterschreiben lassen"),
         Subtask(key="s3", title="Im Sekretariat abgeben", source="- Im Sekretariat abgeben")]


class Token:
    def access_token(self):
        return "access-synthetic"

    def invalidate(self):
        raise AssertionError("not expected")


class Tasks:
    """A Google Tasks list; every POST is recorded, ``fail`` names the titles whose request is lost."""

    def __init__(self):
        self.tasks: list[dict] = []
        self.posts: list[httpx.Request] = []
        self.fail: dict[str, Exception | httpx.Response] = {}

    def __call__(self, request: httpx.Request) -> httpx.Response:
        if request.method == "GET" and request.url.path == LIST:
            return httpx.Response(200, json={"items": self.tasks})
        if request.method == "POST" and request.url.path == LIST:
            self.posts.append(request)
            body = json.loads(request.content)
            if body["title"] in self.fail:
                failure = self.fail.pop(body["title"])
                if isinstance(failure, httpx.Response):
                    return failure
                raise failure
            task = {"id": f"t{len(self.tasks) + 1}", **body, **dict(request.url.params)}
            self.tasks.append(task)
            return httpx.Response(200, json=task)
        return httpx.Response(404)


def google(api: Tasks) -> GoogleTasks:
    return GoogleTasks(Token(), "@default", transport=httpx.MockTransport(api))


def task(**fields) -> Proposal:
    base = {"title": "Anmeldung Klassenfahrt", "due": "2026-10-30", "target": "@default", "status": "created",
            "external_id": "main", "subtasks": [item.model_dump() for item in STEPS],
            "target_provider": "google_tasks"}
    base.update(fields)
    return make_proposal(1, "anmeldung", **base)


class Saved(list):
    def __call__(self, proposal: Proposal) -> None:
        self.append(proposal)


def test_each_step_is_written_below_the_task_in_order_and_recorded():
    api, saved = Tasks(), Saved()
    done = subtasks.complete(task(), google(api), saved, lambda _current: True)
    assert [post.url.params.get("parent") for post in api.posts] == ["main"] * 3
    assert [post.url.params.get("previous") for post in api.posts] == [None, "t1", "t2"]
    assert [json.loads(post.content)["notes"] for post in api.posts] == [
        f"[mailhelp:{task().source_mail_id}:anmeldung:v1:s{number}]" for number in (1, 2, 3)]
    assert {key: result.state for key, result in done.subtask_results.items()} == dict.fromkeys(
        ("s1", "s2", "s3"), "created")
    assert not subtasks.pending(done) and subtasks.counts(done) == {"created": 3}
    # Before each request its step is recorded as being written.
    assert [p.subtask_results[k].state for p, k in zip(saved[::2], ("s1", "s2", "s3"), strict=True)] == [
        "writing"] * 3


def test_acceptance_after_an_abort_after_two_of_three_steps_only_the_missing_step_follows():
    """Step 2 reached the service, but the abort came before its result was recorded."""
    api = Tasks()
    api.tasks = [{"id": "t1", "title": "Formular ausfüllen", "notes": f"[{subtasks.step_key(task(), 's1')}]"},
                 {"id": "t2", "title": "Unterschreiben lassen", "notes": f"[{subtasks.step_key(task(), 's2')}]"}]
    interrupted = task().model_copy(update={"subtask_results": {
        "s1": SubtaskResult(state="created", external_id="t1"), "s2": SubtaskResult(state="writing")}})
    checks: list[str] = []

    def authorize(current: Proposal) -> bool:
        checks.append("authorized")
        return True
    done = subtasks.complete(interrupted, google(api), Saved(), authorize)
    assert [json.loads(post.content)["title"] for post in api.posts] == ["Im Sekretariat abgeben"]
    assert done.subtask_results["s2"] == SubtaskResult(state="created", external_id="t2")
    assert done.subtask_results["s3"].state == "created" and checks == ["authorized"]
    assert len(api.tasks) == 3


def test_acceptance_a_step_no_longer_authorized_is_not_written():
    api = Tasks()
    interrupted = task().model_copy(update={"subtask_results": {
        "s1": SubtaskResult(state="created", external_id="t1")}})
    done = subtasks.complete(interrupted, google(api), Saved(), lambda _current: False)
    assert api.posts == [] and subtasks.counts(done) == {"created": 1, "blocked": 2}
    assert not subtasks.pending(done)


def test_a_lost_answer_is_looked_up_and_never_sent_again():
    api = Tasks()
    api.fail["Unterschreiben lassen"] = httpx.ReadTimeout("lost")
    first = subtasks.complete(task(), google(api), Saved(), lambda _current: True)
    assert subtasks.counts(first) == {"created": 2, "uncertain": 1} and subtasks.pending(first)
    assert len(api.posts) == 3
    again = subtasks.complete(first, google(api), Saved(), lambda _current: True)
    assert len(api.posts) == 3 and again.subtask_results["s2"].state == "uncertain"
    # Found later by its key: recorded, still without a second request.
    api.tasks.append({"id": "spät", "title": "Unterschreiben lassen", "notes": f"[{subtasks.step_key(task(), 's2')}]"})
    found = subtasks.complete(again, google(api), Saved(), lambda _current: True)
    assert len(api.posts) == 3 and found.subtask_results["s2"] == SubtaskResult(state="created", external_id="spät")
    assert not subtasks.pending(found)


def test_a_refused_step_is_marked_failed_and_the_others_still_follow():
    api = Tasks()
    api.fail["Formular ausfüllen"] = httpx.Response(400)
    done = subtasks.complete(task(), google(api), Saved(), lambda _current: True)
    assert subtasks.counts(done) == {"failed": 1, "created": 2}
    assert [post.url.params.get("previous") for post in api.posts] == [None, None, "t1"]


def test_a_service_without_steps_gets_them_as_a_list_in_the_text():
    flat = task(target_provider="microsoft_todo")
    assert subtasks.flat_text(flat) == ("Teilschritte:\n- Formular ausfüllen\n- Unterschreiben lassen\n"
                                        "- Im Sekretariat abgeben")
    described = task(description="Bitte bis Freitag.")
    assert subtasks.flat_text(described).startswith("Bitte bis Freitag.\n\nTeilschritte:\n- Formular")
    assert subtasks.flat_text(task(subtasks=[], description="x")) == "x"
    done = subtasks.complete(flat, object(), Saved(), lambda _current: True)
    assert subtasks.counts(done) == {"in_text": 3} and not subtasks.pending(done)


def test_only_a_created_task_with_open_steps_is_pending():
    assert subtasks.pending(task())
    assert not subtasks.pending(task(status="confirmed", external_id=None))
    assert not subtasks.pending(task(subtasks=[]))
    event = make_proposal(1, "e", kind="event", title="Fest", status="created", external_id="x",
                          start="2026-10-21T19:00:00+02:00", end="2026-10-21T20:00:00+02:00", target="primary")
    assert not subtasks.pending(event)


def test_todoist_keeps_steps_below_the_task():
    bodies = []

    def api(request: httpx.Request) -> httpx.Response:
        if request.method == "GET":
            return httpx.Response(200, json={"results": [], "next_cursor": None})
        bodies.append(json.loads(request.content))
        return httpx.Response(200, json={"id": f"td{len(bodies)}", "content": bodies[-1]["content"]})
    writer = HttpWriter("todoist", "synthetic", "projekt", transport=httpx.MockTransport(api))
    done = subtasks.complete(task(target="projekt", target_provider="todoist"), writer, Saved(), lambda _c: True)
    writer.close()
    assert [body["parent_id"] for body in bodies] == ["main"] * 3
    assert bodies[0]["description"] == f"[{subtasks.step_key(task(), 's1')}]"
    assert done.subtask_results["s3"] == SubtaskResult(state="created", external_id="td3")


@pytest.mark.parametrize("bad", [
    [{"key": "s1", "title": "a"}, {"key": "s1", "title": "b"}],
    [{"key": "x1", "title": "a"}],
    [{"key": "s1", "title": ""}],
])
def test_steps_are_checked(bad):
    with pytest.raises(ValueError):
        task(subtasks=bad)


def test_an_event_takes_no_steps_and_a_calendar_writes_none():
    from mailhelp.review.editing import ProposalEditPatch, edit_proposal
    event = make_proposal(1, "e", kind="event", title="Fest", start="2026-10-21T19:00:00+02:00",
                          end="2026-10-21T20:00:00+02:00", target="primary")
    with pytest.raises(ValueError, match="keine Teilschritte"):
        edit_proposal(event, ProposalEditPatch(subtasks=[]), "Europe/Berlin", {"primary"})
    with pytest.raises(ValueError):
        event.model_copy(update={"subtasks": STEPS}).model_validate(
            {**event.model_dump(), "subtasks": [item.model_dump() for item in STEPS]})
    calendar = HttpWriter("google_calendar", "synthetic", "primary", calendar_timezone="Europe/Berlin",
                          transport=httpx.MockTransport(lambda request: httpx.Response(500)))
    assert not calendar.supports_steps
    with pytest.raises(ValueError, match="keine Teilschritte"):
        calendar.create_step("main", "x", "key", None)
    calendar.close()


def test_the_card_and_the_report_name_the_steps():
    from mailhelp.i18n import Locale, use_locale
    from mailhelp.telegram.formatting import format_proposal
    from mailhelp.telegram.writes import steps_text
    card = format_proposal(task(status="pending_confirmation", external_id=None), "Europe/Berlin")
    assert "☑️ Teilschritte:\n1. Formular ausfüllen\n2. Unterschreiben lassen\n3. Im Sekretariat abgeben" in card
    text = steps_text(task(), {"created": 1, "uncertain": 1, "failed": 1})
    assert text == ("Teilschritte zu „Anmeldung Klassenfahrt“: 1 von 3 angelegt. 1 unklar – Mailhelp gleicht sie "
                    "weiter ab und sendet sie nicht erneut. 1 vom Dienst abgelehnt.")
    with use_locale(Locale.EN):
        assert format_proposal(task(status="pending_confirmation", external_id=None),
                               "Europe/Berlin").count("☑️ Steps:") == 1


def test_an_invalid_todoist_answer_leaves_the_step_to_be_looked_up():
    def api(request: httpx.Request) -> httpx.Response:
        if request.method == "GET":
            return httpx.Response(200, json={"results": [], "next_cursor": None})
        return httpx.Response(200, json={"content": "ohne id"})
    writer = HttpWriter("todoist", "synthetic", "projekt", transport=httpx.MockTransport(api))
    saved = Saved()
    with pytest.raises(ValueError, match="ungültige Antwort"):
        subtasks.complete(task(target="projekt", target_provider="todoist"), writer, saved, lambda _c: True)
    writer.close()
    # Recorded as being written: the next pass only looks it up and never sends it again.
    assert saved[-1].subtask_results["s1"].state == "writing"
