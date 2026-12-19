"""9.12.3 (Planung 9.12, AP 42): steps of a task edited in the web and written after the confirmed task.

Main task, steps and sources are edited on their own page; saving makes a new version that needs its own
confirmation. After the task, each step is written below it with its own key, only while the confirmation still
holds; an abort is first reconciled. Synthetic data only; the task service is simulated.
"""
from __future__ import annotations

import re
from html import unescape

import pytest

from mailhelp import state_names
from mailhelp.domain.proposal import Proposal, ProposalStatus, Subtask
from mailhelp.external import subtasks
from mailhelp.web.task_steps_site import next_key, suggested
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import mail_id

TASK = "formular"


class Crash(BaseException):
    """The process ends in the middle of a request (not an error Mailhelp handles)."""


def page(pid=TASK, number=1) -> str:
    return f"/vorschlag/{mail_id(number)}/{pid}/teilschritte"


def current(web, pid=TASK) -> Proposal:
    return web.dialog.repository.load_current(mail_id(1), pid)


def fields(web, path=None) -> dict[str, str]:
    """Every input of the steps form, with the values shown."""
    html = web.browser.request("GET", path or page()).body.decode()
    form = re.search(r'<form method="post" action="([^"]+)".*?</form>', html, re.S)
    assert form
    values = {name: unescape(value) for name, value in
              re.findall(r'<input[^>]*name="([^"]+)" value="([^"]*)"', form.group(0))}
    return {"_action": unescape(form.group(1)), **values}


def save(web, values: dict[str, str]):
    action = values.pop("_action")
    return web.browser.request("POST", action, values)


def edit_steps(web, *titles: str):
    """Save the given steps through the page; the first time from the list items Mailhelp offers."""
    if not current(web).subtasks:
        web.dialog.persist(current(web).model_copy(update={"description": "\n".join(f"- {t}" for t in titles)}))
    values = fields(web)
    for name in [name for name in values if name.startswith("schritt-s")]:
        values[name] = ""
    for number, title in enumerate(titles, 1):
        if f"schritt-s{number}" in values:
            values[f"schritt-s{number}"] = title
    response = save(web, values)
    web.run()
    return response


class StepService:
    """Adds steps to the simulated task service: they are found again by their key."""

    def __init__(self, writer):
        self.writer, self.entries, self.requests, self.crash_at = writer, {}, [], None
        self.main_reconcile = writer.reconcile
        writer.supports_steps = True
        writer.reconcile = self.reconcile
        writer.create_step = self.create_step

    def reconcile(self, key):
        if key in self.entries:
            return {"id": self.entries[key]}
        return self.main_reconcile(key)

    def create_step(self, parent_id, title, key, previous):
        self.requests.append((parent_id, title, key, previous))
        self.entries[key] = f"step-{len(self.entries) + 1}"
        if len(self.requests) == self.crash_at:
            raise Crash  # the step exists at the service, but its answer never arrived
        return {"id": self.entries[key]}


def confirm(web):
    proposal = current(web)
    web.submit(web.form("/", proposal_id=TASK, kind="confirm", version=str(proposal.version)))
    web.run()


def test_acceptance_editing_steps_makes_a_new_version_and_the_older_confirmation_is_refused(web):
    old_confirmation = web.form("/", proposal_id=TASK, kind="confirm")
    assert edit_steps(web, "Formular ausfüllen", "Unterschreiben").status == 303
    revised = current(web)
    assert revised.version == 2 and revised.status == ProposalStatus.PENDING_CONFIRMATION
    assert [(item.key, item.title, item.source) for item in revised.subtasks] == [
        ("s1", "Formular ausfüllen", "- Formular ausfüllen"), ("s2", "Unterschreiben", "- Unterschreiben")]
    assert web.submit(old_confirmation).status == 409 and web.writer.created == 0
    home = web.browser.request("GET", f"/vorschlag/{mail_id(1)}/{TASK}").body.decode()
    assert '<ol class="task-steps"><li>Formular ausfüllen</li><li>Unterschreiben</li></ol>' in home
    # A changed list is again a new version; the confirmation of version 2 no longer holds.
    second = web.form("/", proposal_id=TASK, kind="confirm", version="2")
    edit_steps(web, "Formular ausfüllen")
    assert current(web).version == 3 and web.submit(second).status == 409 and web.writer.created == 0


def test_acceptance_after_an_abort_after_two_of_three_steps_only_the_missing_step_follows(web):
    service = StepService(web.writer)
    edit_steps(web, "Formular ausfüllen", "Unterschreiben", "Abgeben")
    service.crash_at = 2
    with pytest.raises(Crash):
        confirm(web)
    interrupted = current(web)
    assert interrupted.status == ProposalStatus.CREATED and interrupted.external_id == "external-1"
    assert {key: result.state for key, result in interrupted.subtask_results.items()} == {
        "s1": "created", "s2": "writing"}
    web.telegram.sent.clear()
    web.dialog.write_executor.resume()
    done = current(web)
    assert [request[1] for request in service.requests] == ["Formular ausfüllen", "Unterschreiben", "Abgeben"]
    assert {request[0] for request in service.requests} == {"external-1"}
    assert [request[2] for request in service.requests] == [
        f"mailhelp:{mail_id(1)}:{TASK}:v2:s{number}" for number in (1, 2, 3)]
    assert subtasks.counts(done) == {"created": 3} and web.writer.created == 1
    assert any("Teilschritte zu" in text and "3 von 3 angelegt" in text for _chat, text, *_rest in web.telegram.sent)
    # Nothing more happens on later passes.
    web.dialog.write_executor.resume()
    assert len(service.requests) == 3


def test_acceptance_a_step_is_written_only_while_the_confirmation_still_holds(web):
    service = StepService(web.writer)
    edit_steps(web, "Formular ausfüllen", "Unterschreiben", "Abgeben")
    service.crash_at = 2
    with pytest.raises(Crash):
        confirm(web)
    web.dialog.review.web_authorizer = lambda actor: False  # the session that confirmed has ended
    web.telegram.sent.clear()
    web.dialog.write_executor.resume()
    done = current(web)
    assert len(service.requests) == 2 and subtasks.counts(done) == {"created": 2, "blocked": 1}
    assert any("1 nicht angelegt, weil die Freigabe nicht mehr gilt" in text
               for _chat, text, *_rest in web.telegram.sent)
    assert not subtasks.pending(done)


def test_a_step_whose_request_may_have_arrived_is_not_sent_again(web):
    service = StepService(web.writer)
    edit_steps(web, "Formular ausfüllen", "Unterschreiben")
    service.crash_at = 2
    with pytest.raises(Crash):
        confirm(web)
    del service.entries[f"mailhelp:{mail_id(1)}:{TASK}:v2:s2"]  # it never arrived after all
    web.dialog.write_executor.resume()
    assert len(service.requests) == 2 and current(web).subtask_results["s2"].state == "uncertain"
    web.telegram.sent.clear()
    web.dialog.write_executor.resume()  # still looked up, nothing reported twice
    assert len(service.requests) == 2 and web.telegram.sent == []


def test_a_service_without_steps_gets_the_list_in_the_task_and_no_extra_message(web):
    edit_steps(web, "Formular ausfüllen", "Unterschreiben")
    sent = len(web.telegram.sent)
    confirm(web)
    done = current(web)
    assert subtasks.counts(done) == {"in_text": 2} and web.writer.created == 1
    assert not any("Teilschritte zu" in text for _chat, text, *_rest in web.telegram.sent[sent:])


def test_a_failing_read_of_the_steps_leaves_them_for_the_next_pass(web):
    service = StepService(web.writer)
    edit_steps(web, "Formular ausfüllen", "Abgeben")

    def broken(key):
        if key.endswith(":s1"):
            raise RuntimeError("Liste nicht lesbar")
        return None
    service.main_reconcile = broken
    with pytest.raises(RuntimeError):  # without target profiles a failed write reaches the main thread
        confirm(web)
    assert current(web).status == ProposalStatus.CREATED and subtasks.pending(current(web))
    assert service.requests == []


def test_a_target_without_writer_keeps_the_steps_waiting(web):
    service = StepService(web.writer)
    edit_steps(web, "Formular ausfüllen", "Abgeben")
    service.crash_at = 1
    with pytest.raises(Crash):
        confirm(web)
    web.dialog.write_executor.writers.clear()
    assert web.dialog.write_executor.execute(current(web)) == current(web)


def test_the_page_suggests_the_list_items_of_the_description_and_previews_a_flat_service(web):
    proposal = current(web).model_copy(update={"description": "Bitte:\n- Formular ausfüllen\n2) Abgeben"})
    web.dialog.persist(proposal)
    html = web.browser.request("GET", page()).body.decode()
    assert "Vorschlag aus der Beschreibung – erst Speichern übernimmt ihn." in html
    assert 'name="schritt-s1" value="Formular ausfüllen"' in html and 'name="quelle-s2" value="2) Abgeben"' in html
    assert "Vorschau beim Anbieter" not in html  # nothing saved yet
    save(web, fields(web))
    web.run()
    assert [item.title for item in current(web).subtasks] == ["Formular ausfüllen", "Abgeben"]
    html = web.browser.request("GET", page()).body.decode()
    assert "Dieser Dienst kennt keine Unteraufgaben." in html
    assert "Bitte:\n- Formular ausfüllen\n2) Abgeben\n\nTeilschritte:\n- Formular ausfüllen\n- Abgeben" in unescape(html)
    hierarchical = current(web).model_copy(update={"target_provider": "google_tasks"})
    web.dialog.persist(hierarchical)
    assert "Vorschau beim Anbieter" not in web.browser.request("GET", page()).body.decode()


def test_new_removed_and_renamed_steps_keep_their_keys_and_the_main_task_is_edited(web):
    edit_steps(web, "Eins", "Zwei")
    values = fields(web)
    values.update({"titel": "Klassenfahrt anmelden", "schritt-s1": "", "schritt-s2": "Zwei neu",
                   "schritt-neu": "Drei", "quelle-neu": "aus der Mail"})
    save(web, values)
    web.run()
    revised = current(web)
    assert revised.title == "Klassenfahrt anmelden"
    assert [(item.key, item.title, item.source) for item in revised.subtasks] == [
        ("s2", "Zwei neu", "- Zwei"), ("s3", "Drei", "aus der Mail")]


def test_wrong_input_is_shown_again_and_saves_nothing(web):
    values = fields(web)
    values.update({"titel": " ", "schritt-neu": "Eins"})
    response = save(web, dict(values))
    assert response.status == 422 and "Die Hauptaufgabe braucht einen Text." in response.body.decode()
    assert 'name="schritt-neu" value="Eins"' in response.body.decode() and current(web).version == 1
    many = [Subtask(key=f"s{number}", title=f"Schritt {number}") for number in range(1, 21)]
    web.dialog.persist(current(web).model_copy(update={"subtasks": many}))
    values = fields(web)
    values["schritt-neu"] = "Einer zu viel"
    response = save(web, values)
    assert response.status == 422 and "Höchstens 20 Teilschritte." in response.body.decode()


def test_only_an_open_task_of_the_current_version_is_edited(web):
    stale = fields(web)
    edit_steps(web, "Eins", "Zwei")
    stale["schritt-neu"] = "Drei"
    assert save(web, stale).status == 409 and len(current(web).subtasks) == 2
    assert web.browser.request("GET", page("elternabend")).status == 404
    assert web.browser.request("GET", page("fehlt")).status == 404
    assert web.browser.request("POST", page("fehlt"), {"csrf": stale["csrf"], "key": "k"}).status == 404
    web.dialog.persist(current(web).model_copy(update={"status": ProposalStatus.REJECTED}))
    assert web.browser.request("GET", page()).status == 409


def test_an_invalid_edit_is_refused(web, monkeypatch):
    values = fields(web)
    values["schritt-neu"] = "Eins"
    monkeypatch.setattr("mailhelp.web.task_steps_site.ProposalEditPatch.model_validate",
                        lambda _data: (_ for _ in ()).throw(ValueError("ungültig")))
    assert save(web, values).status == 422


def test_steps_and_keys_directly():
    task = Proposal.model_validate({**_task(), "description": "- nur einer"})
    assert suggested(task) == []
    assert next_key([]) == "s1" and next_key([Subtask(key="s9", title="x")]) == "s10"


def _task() -> dict:
    from tests.scenarios.web_scenario import proposal
    return proposal(1, TASK, title="Formular").model_dump()


def test_events_have_no_steps_and_no_link(web):
    home = web.browser.request("GET", "/").body.decode()
    assert f'/vorschlag/{mail_id(1)}/{TASK}/teilschritte' in home
    assert f'/vorschlag/{mail_id(1)}/elternabend/teilschritte' not in home
    assert state_names.proposal(mail_id(1), TASK)
