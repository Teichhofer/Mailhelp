"""9.10.9 (Planung 9.10, AP 21): edit title, date, time and target directly on a card in the list.

Saving writes nothing to a calendar or task service and makes a new version to confirm separately; a confirmation of
the older version is refused; a change from Telegram meanwhile is shown as a conflict before anything is saved.
Validation errors appear at their field. Synthetic data only.
"""
from __future__ import annotations

import re
from datetime import date

import pytest
from pydantic import ValidationError

from mailhelp.domain.proposal import Proposal, ProposalStatus
from mailhelp.review.commands import CommandKind, CommandSource, ReviewCommand
from mailhelp.review.editing import ProposalEditPatch
from mailhelp.review.inbox import CommandConflict, CommandInboxFull
from mailhelp.review.results import ResultStatus
from mailhelp.web.inline_edit import Values, read
from tests.fakes.shared_review import command
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import mail_id, proposal, save_mail

EVENT, TASK = "elternabend", "formular"


def path(pid, version=1, number=1):
    return f"/vorschlag/{mail_id(number)}/{pid}/schnell?version={version}"


def editor(web, pid, version=1, number=1, **fields):
    hidden = web.form("/", action=path(pid, version, number))
    return {**hidden, **fields}


def current(web, pid, number=1):
    return web.dialog.repository.load_current(mail_id(number), pid)


def test_saving_from_the_list_makes_a_new_version_without_any_write(web):
    """Acceptance: no provider write; an older confirmation is refused afterwards."""
    home = web.browser.request("GET", "/").body.decode()
    assert f'id="schnell-{mail_id(1)}-{EVENT}"' in home and 'name="uhrzeit" type="time" value="19:00"' in home
    confirm = web.form("/", proposal_id=EVENT, kind="confirm")
    response = web.browser.request("POST", path(EVENT), editor(
        web, EVENT, title="Elternabend 4b (verschoben)", datum="2026-10-22", uhrzeit="18:30"))
    assert response.status == 303 and response.headers["Location"].endswith(f"#v-{mail_id(1)}-{EVENT}")
    web.run()
    revised = current(web, EVENT)
    assert revised.version == 2 and revised.title == "Elternabend 4b (verschoben)"
    assert revised.start.isoformat() == "2026-10-22T18:30:00+02:00"
    assert revised.end.isoformat() == "2026-10-22T20:00:00+02:00"  # the 90 minutes stay
    assert revised.status == "pending_confirmation" and web.writer.created == 0
    # The confirmation shown before the change belongs to version 1 and is refused.
    assert web.submit(confirm).status == 409
    stale = command(CommandKind.CONFIRM, mail_id=mail_id(1), proposal_id=EVENT, version=1,
                    source=CommandSource.TELEGRAM, actor="telegram:1:2", key="old-confirmation")
    assert web.dialog.review.execute(stale).status != ResultStatus.DONE
    web.run()
    assert web.writer.created == 0
    assert f'action="{path(EVENT, 2)}"' in web.browser.request("GET", "/").body.decode()


def test_a_telegram_change_meanwhile_is_a_conflict_before_saving(web):
    form = editor(web, EVENT, title="Mein Titel", datum="2026-10-21", uhrzeit="19:00")
    telegram = command(CommandKind.EDIT, mail_id=mail_id(1), proposal_id=EVENT, source=CommandSource.TELEGRAM,
                       actor="telegram:1:2", patch=ProposalEditPatch(title="Titel aus Telegram"))
    assert web.dialog.review.execute(telegram).status == ResultStatus.DONE
    response = web.browser.request("POST", path(EVENT), form)
    page = response.body.decode()
    assert response.status == 409 and "Vorschlag inzwischen geändert" in page and "Jetzt gilt Version 2" in page
    assert "<td>Titel aus Telegram</td><td>Mein Titel</td>" in page
    assert current(web, EVENT).title == "Titel aus Telegram" and web.site.commands._entries() == []
    # The offered editor is bound to the new version and keeps the entered values.
    assert f'action="{path(EVENT, 2)}"' in page and 'value="Mein Titel"' in page
    fields = dict(re.findall(r'<input type="hidden" name="([^"]+)" value="([^"]*)">', page))
    again = web.browser.request("POST", path(EVENT, 2), {**fields, "title": "Mein Titel", "datum": "2026-10-21",
                                                         "uhrzeit": "19:00"})
    assert again.status == 303
    web.run()
    assert current(web, EVENT).version == 3 and current(web, EVENT).title == "Mein Titel" and web.writer.created == 0


def test_a_decided_proposal_is_not_edited(web):
    form = editor(web, EVENT, title="Später")
    decided = current(web, EVENT).model_copy(update={"status": ProposalStatus.REJECTED})
    web.dialog.persist(decided)
    page = web.browser.request("POST", path(EVENT), form).body.decode()
    assert "inzwischen entschieden (Verworfen)" in page and "Änderung speichern" not in page


@pytest.mark.parametrize(("fields", "name", "message"), [
    ({"title": ""}, "title", "Bitte einen Titel eingeben."),
    ({"title": "x" * 501}, "title", "Der Titel darf höchstens 500 Zeichen lang sein."),
    ({"datum": "2026-13-40"}, "datum", "Bitte ein gültiges Datum eingeben."),
    ({"datum": ""}, "datum", "Ein Termin braucht ein Datum."),
    ({"uhrzeit": "25:99"}, "uhrzeit", "Bitte eine Uhrzeit im Format HH:MM eingeben."),
    ({"uhrzeit": ""}, "uhrzeit", "Bitte eine Uhrzeit angeben."),
    ({"datum": "2027-03-28", "uhrzeit": "02:30"}, "uhrzeit", "wegen der Zeitumstellung"),
])
def test_each_error_is_shown_at_its_field_and_nothing_is_queued(web, fields, name, message):
    form = editor(web, EVENT, title="Elternabend Klasse 4b", datum="2026-10-21", uhrzeit="19:00")
    response = web.browser.request("POST", path(EVENT), {**form, **fields})
    page = response.body.decode()
    ident = f"schnell-{mail_id(1)}-{EVENT}-v1-{name}"
    assert response.status == 422 and f'aria-describedby="{ident}-fehler"' in page
    assert re.search(rf'id="{ident}-fehler">[^<]*{message}', page)
    assert web.site.commands._entries() == [] and current(web, EVENT).version == 1


def test_nothing_changed_says_so(web):
    form = editor(web, EVENT, title="Elternabend Klasse 4b", datum="2026-10-21", uhrzeit="19:00")
    response = web.browser.request("POST", path(EVENT), form)
    assert response.status == 422 and "Du hast nichts geändert." in response.body.decode()


def test_a_task_date_can_be_moved_given_a_time_or_removed(web):
    form = editor(web, TASK, title="Einverständniserklärung Klassenfahrt zurückgeben", datum="2026-10-20",
                  uhrzeit="")
    assert web.browser.request("POST", path(TASK), form).status == 303
    web.run()
    assert current(web, TASK).due == date(2026, 10, 20)
    timed = editor(web, TASK, 2, title=current(web, TASK).title, datum="2026-10-20", uhrzeit="08:15")
    assert web.browser.request("POST", path(TASK, 2), timed).status == 303
    web.run()
    assert current(web, TASK).due.isoformat() == "2026-10-20T08:15:00+02:00"
    cleared = editor(web, TASK, 3, title=current(web, TASK).title, datum="", uhrzeit="")
    assert web.browser.request("POST", path(TASK, 3), cleared).status == 303
    web.run()
    assert current(web, TASK).due is None and web.writer.created == 0
    lonely = editor(web, TASK, 4, title=current(web, TASK).title, datum="", uhrzeit="09:00")
    assert "Zur Uhrzeit fehlt das Datum." in web.browser.request("POST", path(TASK, 4), lonely).body.decode()
    dst = editor(web, TASK, 4, title=current(web, TASK).title, datum="2027-03-28", uhrzeit="02:30")
    assert "Zeitumstellung" in web.browser.request("POST", path(TASK, 4), dst).body.decode()


def test_an_all_day_event_moves_by_whole_days(web):
    item = proposal(60, "fest", kind="event", title="Schulfest", all_day=True, start="2026-11-06",
                    end="2026-11-08", target="Familie")
    save_mail(web.store, 60, "Schule <schule@example.test>", "Schulfest", [item])
    web.site.refresh_overview()
    home = web.browser.request("GET", "/").body.decode()
    block = re.search(rf'<details class="inline-edit" id="schnell-{mail_id(60)}-fest">.*?</details>', home, re.S)
    assert block and 'name="uhrzeit"' not in block.group(0)
    form = editor(web, "fest", number=60, title="Schulfest", datum="2026-11-13")
    assert web.browser.request("POST", path("fest", number=60), form).status == 303
    web.run()
    moved = current(web, "fest", 60)
    assert (moved.start, moved.end) == (date(2026, 11, 13), date(2026, 11, 15))
    # A change meanwhile: the conflict table has no time row for an all-day event.
    stale = editor(web, "fest", 2, number=60, title="Schulfest", datum="2026-11-20")
    web.dialog.persist(current(web, "fest", 60).model_copy(update={"version": 3, "title": "Sommerfest"}))
    page = web.browser.request("POST", path("fest", 2, 60), stale).body.decode()
    assert "<td>Sommerfest</td><td>Schulfest</td>" in page and "<th scope=\"row\">Uhrzeit</th>" not in page
    # Without an end only the start moves.
    single = proposal(63, "tag", kind="event", title="Wandertag", all_day=True, start="2026-11-06", target="Familie",
                      open_questions=["Wie lange dauert es?"])
    timed = proposal(63, "ohne-ende", kind="event", title="Sprechstunde", start="2026-11-06T10:00:00+01:00",
                     target="Familie", open_questions=["Wie lange dauert es?"])
    save_mail(web.store, 63, "Schule <schule@example.test>", "Termine", [single, timed])
    for pid, fields in (("tag", {"title": "Wandertag", "datum": "2026-11-09"}),
                        ("ohne-ende", {"title": "Sprechstunde", "datum": "2026-11-06", "uhrzeit": "11:00"})):
        assert web.browser.request("POST", path(pid, number=63), editor(web, pid, number=63, **fields)).status == 303
    web.run()
    assert (current(web, "tag", 63).start, current(web, "tag", 63).end) == (date(2026, 11, 9), None)
    later = current(web, "ohne-ende", 63)
    assert later.start.isoformat() == "2026-11-06T11:00:00+01:00" and later.end is None


def test_the_same_form_sent_twice_queues_one_edit(web):
    form = editor(web, EVENT, title="Einmal", datum="2026-10-21", uhrzeit="19:00")
    first = web.browser.request("POST", path(EVENT), form)
    second = web.browser.request("POST", path(EVENT), form)
    assert first.headers["Location"] == second.headers["Location"]
    web.run()
    third = web.browser.request("POST", path(EVENT), form)  # after it ran, too
    assert third.headers["Location"] == first.headers["Location"]
    assert len(web.site.commands._entries()) == 1 and current(web, EVENT).version == 2


def test_refusals_of_the_queue_and_of_the_address(web, monkeypatch):
    form = editor(web, EVENT, title="Neu", datum="2026-10-21", uhrzeit="19:00")
    assert web.browser.request("POST", path(EVENT).replace("version=1", "version=x"), form).status == 422
    missing = f"/vorschlag/{'e' * 24}/fehlt/schnell?version=1"
    assert web.browser.request("POST", missing, form).status == 404
    assert web.browser.request("POST", path(EVENT), {**form, "key": "kurz"}).status == 422  # invalid key
    for error, status in ((CommandConflict(), 422), (CommandInboxFull(), 503), (OSError(), 503)):
        monkeypatch.setattr(web.site.commands, "submit", lambda *args, error=error: (_ for _ in ()).throw(error))
        assert web.browser.request("POST", path(EVENT), form).status == status
    assert web.browser.request("POST", path(EVENT), {**form, "csrf": "falsch"}).status == 403


def test_a_card_shows_no_editor_for_a_closed_or_newer_proposal(web):
    site = web.site
    created = proposal(61, "fertig", status="created", title="Schon angelegt")
    save_mail(web.store, 61, "Schule <schule@example.test>", "Fertig", [created])
    addition = site.inline_editing.card({}, "csrf")
    view = next(item for item in site.overview().open if item.proposal_id == EVENT)
    assert addition(view) == ""  # not found among the stored proposals
    stored = current(web, EVENT)
    assert site.inline_editing.card({(view.mail_id, EVENT): stored.model_copy(update={"version": 9})},
                                    "csrf")(view) == ""
    assert site.inline_editing.card({(view.mail_id, EVENT): stored.model_copy(update={"status": "created"})},
                                    "csrf")(view) == ""


def test_target_profile_and_fields_change_in_one_new_version(profiled):
    web = profiled.web
    cfg = profiled.app.settings
    item = proposal(62, "profil", target=cfg.targets.task_target, target_provider="todoist", title="Abgabe")
    save_mail(web.store, 62, "Büro <buero@example.test>", "Abgabe", [item])
    web.site.refresh_overview()
    action = path("profil", number=62)
    home = web.browser.request("GET", "/").body.decode()
    assert '<option value="" selected>Standard (bisher)</option><option value="2">Arbeit</option>' in home
    hidden = web.form("/", action=action)
    bad = web.browser.request("POST", action, {**hidden, "title": "Abgabe", "datum": "", "uhrzeit": "",
                                               "zielprofil": "7"})
    assert bad.status == 422 and "Dieses Ziel steht nicht mehr zur Wahl." in bad.body.decode()
    response = web.browser.request("POST", action, {**hidden, "title": "Abgabe Arbeit", "datum": "", "uhrzeit": "",
                                                    "zielprofil": "2"})
    assert response.status == 303
    web.run()
    moved = current(web, "profil", 62)
    assert (moved.version, moved.target_profile, moved.title) == (2, 2, "Abgabe Arbeit")
    assert moved.status == "pending_confirmation" and web.writer.created == 0
    # Only the profile: one new version as well.
    hidden = web.form("/", action=action.replace("version=1", "version=2"))
    assert web.browser.request("POST", action.replace("version=1", "version=2"), {
        **hidden, "title": "Abgabe Arbeit", "datum": "", "uhrzeit": "", "zielprofil": "1"}).status == 303
    web.run()
    back = current(web, "profil", 62)
    assert (back.version, back.target_profile, back.title) == (3, 1, "Abgabe Arbeit") and web.writer.created == 0


def test_an_edit_command_carries_a_profile_only_with_its_hash(web):
    base = {"kind": CommandKind.EDIT, "source": CommandSource.WEB, "actor": "web:x", "mail_id": mail_id(1),
            "proposal_id": EVENT, "version": 1, "idempotency_key": "edit-profile-1",
            "patch": ProposalEditPatch(title="T")}
    with pytest.raises(ValidationError):
        ReviewCommand(**base, target_profile=2)
    with pytest.raises(ValidationError):
        ReviewCommand(**base, proposal_hash="f" * 64)
    assert ReviewCommand(**base, target_profile=2, proposal_hash="f" * 64).target_profile == 2
    # Without configured profiles the service refuses the change and keeps the version.
    profiled_edit = command(CommandKind.EDIT, mail_id=mail_id(1), proposal_id=EVENT,
                            patch=ProposalEditPatch(title="T"), target_profile=2, proposal_hash="f" * 64,
                            source=CommandSource.TELEGRAM, actor="telegram:1:2")
    assert web.dialog.review.execute(profiled_edit).status == ResultStatus.INVALID
    assert current(web, EVENT).version == 1


def test_reading_a_form_without_a_changed_moment(web):
    item: Proposal = current(web, TASK)
    patch, profile, errors = read(Values(item.title, "2026-10-17", ""), item, "Europe/Berlin", {})
    assert (patch, profile, errors) == ({}, None, {})
