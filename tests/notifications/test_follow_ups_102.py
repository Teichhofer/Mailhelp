"""10.2.0 (Planung 10.2, AP 22): personal lead times and escalation stages for local follow-ups.

Acceptance: a deadline on Friday with two stages reminds on Wednesday and on Friday; whoever finishes on
Thursday gets no second message. A moved due date, the clock change, quiet hours and a restart give the
right local times without a second delivery. Saving a rule creates no external entry. Synthetic data, the
notification channels and the task service are simulated.
"""
from __future__ import annotations

import re
from datetime import UTC, date, datetime, timedelta
from html import unescape
from types import SimpleNamespace as NS
from zoneinfo import ZoneInfo

import pytest
from pydantic import ValidationError

from mailhelp.config.follow_ups import FollowUpSettings, ordered, parse_stage
from mailhelp.config.notifications import Categories, NotificationSettings, QuietHours
from mailhelp.domain.proposal import ProposalStatus
from mailhelp.notifications import follow_ups
from mailhelp.notifications.follow_ups import (
    CATCH_UP,
    FollowUpItem,
    FollowUpState,
    MailFollowUp,
    Planned,
    due,
    items,
    parse_stages,
    plan,
    prune,
    titles,
    triggers,
)
from mailhelp.notifications.notification_runtime import NotificationRuntime
from mailhelp.review.view_models import AgendaEntry
from mailhelp.web.follow_up_site import stage_text, stages_text
from mailhelp.web.permissions import customer_may
from tests.fakes.shared_web_actions import MAIL1
from tests.scenarios.web_scenario import mail_id

BERLIN = ZoneInfo("Europe/Berlin")
TASK = "formular"  # moved to Friday, 16.10.2026 by the fixture
KEY = f"task:{MAIL1}:{TASK}"


def at(text: str) -> datetime:
    """A Berlin wall time as an instant."""
    return datetime.fromisoformat(text).replace(tzinfo=BERLIN).astimezone(UTC)


def item(due_value, kind="task", key="task:m:p", importance="normal") -> FollowUpItem:
    return FollowUpItem(key, kind, importance, "Titel", due_value, "m", "/vorschlag/m/p")


def overview(*entries: AgendaEntry):
    return NS(agenda=entries)


# --- rules ---------------------------------------------------------------------------------------


def test_stages_are_validated_ordered_and_limited():
    assert parse_stage("-1d@09:00") == (-1, "09:00")
    assert ordered(["0d@09:00", "-1d@08:00", "3d@18:00"]) == ["3d@18:00", "0d@09:00", "-1d@08:00"]
    for wrong in (["0d@09:00", "0d@09:00"], ["1d@09:00", "2d@09:00", "3d@09:00", "4d@09:00", "5d@09:00"],
                  ["31d@09:00"], ["-8d@09:00"], ["1d@9:00"]):
        with pytest.raises(ValueError):
            ordered(wrong)
    with pytest.raises(ValidationError):
        FollowUpSettings(task_normal=["2d@25:00"])
    settings = FollowUpSettings(task_normal=["0d@09:00", "2d@09:00"])
    assert settings.rule("task", "normal") == ["2d@09:00", "0d@09:00"]
    assert settings.rule("mail", "high") == ["2d@09:00", "0d@09:00", "-1d@09:00"]
    assert not settings.enabled
    assert parse_stages("2d@09:00; 0d@09:00") == ["2d@09:00", "0d@09:00"] and parse_stages("") == []
    with pytest.raises(ValueError):
        parse_stages("1d@09:00, 2d@09:00, 3d@09:00, 4d@09:00, 5d@09:00")


def test_stage_texts_name_days_before_and_after():
    assert stage_text("0d@09:00") == "am Fälligkeitstag, 09:00 Uhr"
    assert stage_text("1d@18:00") == "1 Tag vorher, 18:00 Uhr"
    assert stage_text("3d@08:00") == "3 Tage vorher, 08:00 Uhr"
    assert stage_text("-1d@09:00") == "1 Tag danach, 09:00 Uhr"
    assert stage_text("-2d@09:00") == "2 Tage danach, 09:00 Uhr"
    assert stages_text([]) == "keine Erinnerung"


# --- planning ------------------------------------------------------------------------------------


def test_friday_deadline_with_two_stages_reminds_on_wednesday_and_friday():
    found = triggers(item(date(2026, 10, 16)), ["2d@09:00", "0d@09:00"], BERLIN)
    assert [(t.at, t.number, t.total) for t in found] == [
        (at("2026-10-14T09:00"), 1, 2), (at("2026-10-16T09:00"), 2, 2)]


def test_clock_change_keeps_local_times():
    # Summer time ends on Sunday, 25.10.2026: Saturday is +02:00, Monday +01:00.
    found = triggers(item(date(2026, 10, 26)), ["2d@09:00", "0d@09:00"], BERLIN)
    assert [t.at for t in found] == [datetime(2026, 10, 24, 7, tzinfo=UTC), datetime(2026, 10, 26, 8, tzinfo=UTC)]
    # A wall time skipped by the change in spring counts one hour later.
    (skipped,) = triggers(item(date(2027, 3, 28)), ["0d@02:30"], BERLIN)
    assert skipped.at.astimezone(BERLIN).strftime("%H:%M") == "03:30"


def test_a_stage_after_the_start_of_a_timed_event_is_left_out_but_escalation_stays():
    event = item(at("2026-10-21T08:00"), kind="event")
    found = triggers(event, ["1d@18:00", "0d@09:00", "-1d@09:00"], BERLIN)
    assert [t.stage for t in found] == ["1d@18:00", "-1d@09:00"]


def test_only_the_latest_due_stage_is_offered_and_only_within_the_catch_up():
    planned = Planned(item(date(2026, 10, 16)), False,
                      triggers(item(date(2026, 10, 16)), ["2d@09:00", "0d@09:00"], BERLIN))
    assert due([planned], at("2026-10-14T08:59")) == {}
    (wednesday,) = due([planned], at("2026-10-14T09:00")).values()
    assert wednesday[1].number == 1
    (friday,) = due([planned], at("2026-10-16T10:00")).values()
    assert friday[1].number == 2
    assert due([planned], at("2026-10-16T09:00") + CATCH_UP + timedelta(seconds=1)) == {}
    assert planned.next(at("2026-10-14T09:00")).number == 2 and planned.next(at("2026-10-16T09:00")) is None


def test_a_moved_due_date_gives_new_trigger_identities():
    old = triggers(item(date(2026, 10, 16)), ["0d@09:00"], BERLIN)[0]
    moved = triggers(item(date(2026, 10, 19)), ["0d@09:00"], BERLIN)[0]
    assert old.reference != moved.reference and old.reference.startswith("followup:")


def entry(proposal="p", kind="task", status=ProposalStatus.PENDING_CONFIRMATION, important=False, **dates):
    return AgendaEntry("m", proposal, kind, "Titel " + proposal, status, important=important, **dates)


def test_items_follow_the_stored_state_kind_importance_and_done_markers():
    state = FollowUpState(mails={"m2": MailFollowUp(mail_id="m2", title="Antwort an Amt", due=date(2026, 10, 20),
                                                    importance="high", created_at=at("2026-10-01T10:00"))},
                          done={"task:m:fertig": at("2026-10-15T10:00")})
    found = items(overview(
        entry("a", due=date(2026, 10, 16), important=True),
        entry("b", kind="event", start=at("2026-10-21T19:00"), status=ProposalStatus.CREATED),
        entry("c", due=date(2026, 10, 16), status=ProposalStatus.REJECTED),
        entry("d", kind="event"),
        entry("fertig", due=date(2026, 10, 16)),
        entry("e", kind="note", due=date(2026, 10, 16))), state)
    assert [(i.key, i.kind, i.importance, i.proposed) for i in found] == [
        ("task:m:a", "task", "high", True), ("event:m:b", "event", "normal", False),
        ("mail:m2", "mail", "high", False)]
    assert titles(overview(entry("fertig", due=date(2026, 10, 16))), state) == {
        "task:m:fertig": "Titel fertig", "mail:m2": "Antwort an Amt"}
    settings = FollowUpSettings()
    state.stages["task:m:a"] = ["0d@07:00"]
    planned = {p.item.key: p for p in plan(overview(entry("a", due=date(2026, 10, 16))), state, settings, BERLIN)}
    assert planned["task:m:a"].own and [t.stage for t in planned["task:m:a"].triggers] == ["0d@07:00"]
    assert not planned["mail:m2"].own and len(planned["mail:m2"].triggers) == 3


def test_prune_drops_entries_of_deleted_mails(tmp_path):
    from mailhelp.persistence.storage import JsonStore

    store = JsonStore(tmp_path)
    state = FollowUpState(mails={"gone": MailFollowUp(mail_id="gone", title="x", due=date(2026, 10, 1),
                                                      created_at=at("2026-09-01T10:00"))},
                          stages={"task:gone:p": [], "task:kept:p": []}, done={"mail:gone": at("2026-10-01T10:00")})
    assert prune(store, state, ["kept"])
    assert follow_ups.load(store).model_dump(exclude={"revision"}) == FollowUpState(
        stages={"task:kept:p": []}).model_dump(exclude={"revision"})
    assert not prune(store, follow_ups.load(store), ["kept"])


# --- delivery ------------------------------------------------------------------------------------


@pytest.fixture
def runtime(configured):
    app, web = configured.app, configured.web
    app.settings.notifications = NotificationSettings(categories=Categories(follow_ups=["telegram"]))
    app.settings.timezone = "Europe/Berlin"
    # Only the task of the scenario: its events would remind as well.
    app.settings.follow_ups = FollowUpSettings(enabled=True, task_normal=["2d@09:00", "0d@09:00"], event_normal=[])
    web.site.archive.configuration.active.follow_ups = app.settings.follow_ups
    web.dialog.persist(web.dialog.repository.load_current(MAIL1, TASK).model_copy(update={"due": date(2026, 10, 16)}))
    web.site.refresh_overview()
    svc = NotificationRuntime(app, web.site)
    web.site.notification_runtime = svc
    clock = NS(now=at("2026-10-14T08:00"))
    svc.queue.clock = web.site.clock = lambda: clock.now
    return NS(svc=svc, web=web, app=app, clock=clock)


def reminders(web) -> list[str]:
    return [sent[1] for sent in web.telegram.sent if "Wiedervorlage" in sent[1]]


def page(web) -> str:
    return web.browser.request("GET", "/wiedervorlage").body.decode()


def form(web, action: str, key: str = KEY) -> dict[str, str]:
    html = page(web)
    for target, body in re.findall(r'<form method="post" action="([^"]+)"[^>]*>(.*?)</form>', html, re.S):
        values = {name: unescape(value) for name, value in
                  re.findall(r'<input type="hidden" name="([^"]+)" value="([^"]*)">', body)}
        if target == "/wiedervorlage/aktion" and values.get("action") == action and values.get("item") == key:
            values.update({name: unescape(value) for name, value in
                           re.findall(r'<input name="([^"]+)" value="([^"]*)"', body)})
            return values
    raise AssertionError(f"no form {action} for {key}")


def test_wednesday_and_friday_but_no_second_message_after_finishing_on_thursday(runtime):
    svc, web, clock = runtime.svc, runtime.web, runtime.clock
    calls = (web.writer.created, web.writer.removed, web.writer.reconciled)
    clock.now = at("2026-10-14T08:59")
    svc.tick()
    assert reminders(web) == []
    clock.now = at("2026-10-14T09:00")
    svc.tick()
    assert reminders(web) == ["Eine Wiedervorlage ist in Mailhelp fällig. Öffne /wiedervorlage."]
    # A restart sends nothing twice.
    restarted = NotificationRuntime(runtime.app, web.site)
    restarted.queue.clock = lambda: clock.now
    clock.now = at("2026-10-14T09:30")
    restarted.tick()
    assert len(reminders(web)) == 1
    # Thursday: finished on another device.
    clock.now = at("2026-10-15T12:00")
    assert web.browser.request("POST", "/wiedervorlage/aktion", form(web, "done")).status == 303
    clock.now = at("2026-10-16T09:00")
    restarted.tick()
    assert len(reminders(web)) == 1
    # Nothing was written to, removed at or looked up at the task service.
    assert (web.writer.created, web.writer.removed, web.writer.reconciled) == calls


def test_without_finishing_the_second_stage_follows_and_a_summary_names_the_title(runtime):
    svc, web, clock = runtime.svc, runtime.web, runtime.clock
    runtime.app.settings.notifications.telegram_content = "summary"
    clock.now = at("2026-10-14T09:00")
    svc.tick()
    clock.now = at("2026-10-16T09:05")
    svc.tick()
    assert reminders(web) == ["Wiedervorlage in Mailhelp:\nEinverständniserklärung Klassenfahrt zurückgeben"] * 2


def test_quiet_hours_hold_the_message_and_deliver_it_once_afterwards(runtime):
    svc, web, clock = runtime.svc, runtime.web, runtime.clock
    runtime.app.settings.notifications.quiet_hours = QuietHours(enabled=True, start="22:00", end="09:30")
    clock.now = at("2026-10-14T09:10")
    svc.tick()
    assert reminders(web) == []
    clock.now = at("2026-10-14T09:31")
    svc.tick()
    svc.tick()
    assert len(reminders(web)) == 1


def test_a_moved_due_date_cancels_the_pending_message_and_plans_anew(runtime):
    svc, web, clock = runtime.svc, runtime.web, runtime.clock
    runtime.app.settings.notifications.quiet_hours = QuietHours(enabled=True, start="22:00", end="09:30")
    clock.now = at("2026-10-14T09:10")
    svc.tick()
    proposal = web.dialog.repository.load_current(MAIL1, TASK)
    web.dialog.persist(proposal.model_copy(update={"due": date(2026, 10, 20)}))
    web.site.refresh_overview()
    clock.now = at("2026-10-14T09:31")
    svc.tick()
    assert reminders(web) == []
    assert any(i.status == "cancelled" for i in svc.queue.state().entries.values() if i.category == "follow_ups")
    clock.now = at("2026-10-18T09:45")
    svc.tick()
    assert len(reminders(web)) == 1


def test_switched_off_nothing_is_planned_or_relevant(runtime):
    svc, web, clock = runtime.svc, runtime.web, runtime.clock
    clock.now = at("2026-10-14T09:00")
    svc.tick()
    (queued,) = [i for i in svc.queue.state().entries.values() if i.category == "follow_ups"]
    runtime.app.settings.follow_ups.enabled = False
    assert svc.follow_ups() == {} and not svc.relevant(queued)
    assert "Wiedervorlagen sind ausgeschaltet" in page(web)


def test_entries_of_deleted_mails_are_pruned_by_the_runtime(runtime):
    svc, web = runtime.svc, runtime.web
    state = follow_ups.load(web.store)
    state.mails["f" * 24] = MailFollowUp(mail_id="f" * 24, title="weg", due=date(2026, 10, 20),
                                        created_at=at("2026-10-01T10:00"))
    follow_ups.save(web.store, state)
    svc.tick()
    assert follow_ups.load(web.store).mails == {}


def test_cases_forget_members_of_deleted_mails_in_the_runtime(runtime):
    # 10.4.0 (AP 19): the same pass keeps the cases free of mails deleted by retention.
    from mailhelp.domain.cases import Case, CaseMember
    from mailhelp.review import cases

    svc, web = runtime.svc, runtime.web
    svc.tick()  # without any case nothing is read or written
    assert cases.load(web.store).revision == 0
    now = at("2026-10-01T10:00")
    state = cases.load(web.store)
    state.cases["a" * 32] = Case(id="a" * 32, title="Klassenfahrt", account="0" * 24, created_at=now, updated_at=now,
                                 members=[CaseMember(kind="mail", mail_id=mail_id, added_at=now)
                                          for mail_id in (MAIL1, "f" * 24)])
    cases.save(web.store, state)
    svc.tick()
    assert [member.mail_id for member in cases.load(web.store).cases["a" * 32].members] == [MAIL1]


def test_projects_forget_dissolved_cases_in_the_runtime(runtime):
    # 10.4.1 (AP 31): the same pass drops cases a project names that no longer exist.
    from mailhelp.domain.cases import Case, CaseMember
    from mailhelp.domain.projects import Project
    from mailhelp.review import cases, projects

    svc, web = runtime.svc, runtime.web
    svc.tick()  # without any project nothing is read or written
    assert projects.load(web.store).revision == 0
    now = at("2026-10-01T10:00")
    held = cases.load(web.store)
    held.cases["a" * 32] = Case(id="a" * 32, title="Anbau", account="0" * 24, created_at=now, updated_at=now,
                                members=[CaseMember(kind="mail", mail_id=MAIL1, added_at=now)])
    cases.save(web.store, held)
    state = projects.load(web.store)
    state.projects["c" * 32] = Project(id="c" * 32, name="Anbau", account="0" * 24, reference="2026-1",
                                       case_ids=["a" * 32, "b" * 32], rejected={"b" * 32: "x"},
                                       created_at=now, updated_at=now)
    projects.save(web.store, state)
    svc.tick()
    project = projects.load(web.store).projects["c" * 32]
    assert project.case_ids == ["a" * 32] and project.rejected == {}


# --- web -----------------------------------------------------------------------------------------


def test_the_page_previews_the_next_trigger_and_the_rules(runtime):
    html = unescape(page(runtime.web))
    assert "Einverständniserklärung Klassenfahrt zurückgeben" in html
    assert "nächste Erinnerung: 14.10.2026, 09:00 Uhr (Stufe 1 von 2)" in html
    assert "2 Tage vorher, 09:00 Uhr · am Fälligkeitstag, 09:00 Uhr" in html
    assert "Nichts hier legt einen Eintrag beim Kalender- oder Aufgabendienst an." in html
    runtime.clock.now = at("2026-10-20T09:00")
    assert "keine weitere Erinnerung geplant" in unescape(page(runtime.web))


def test_own_stages_standard_off_and_reopen(runtime):
    web = runtime.web
    values = form(web, "stages")
    values["stages"] = "1d@07:15"
    assert web.browser.request("POST", "/wiedervorlage/aktion", values).status == 303
    assert follow_ups.load(web.store).stages[KEY] == ["1d@07:15"]
    assert "eigene Stufen" in unescape(page(web))
    assert web.browser.request("POST", "/wiedervorlage/aktion", form(web, "standard")).status == 303
    assert KEY not in follow_ups.load(web.store).stages
    assert web.browser.request("POST", "/wiedervorlage/aktion", form(web, "off")).status == 303
    assert follow_ups.load(web.store).stages[KEY] == []
    assert web.browser.request("POST", "/wiedervorlage/aktion", form(web, "done")).status == 303
    html = unescape(page(web))
    assert "Erledigt" in html and "erledigt am" in html
    assert web.browser.request("POST", "/wiedervorlage/aktion", form(web, "reopen")).status == 303
    assert KEY not in follow_ups.load(web.store).done


def test_a_change_from_another_device_is_reported_and_a_repeated_form_changes_nothing(runtime):
    web = runtime.web
    stale = form(web, "done")
    first = form(web, "off")
    assert web.browser.request("POST", "/wiedervorlage/aktion", first).status == 303
    revision = follow_ups.load(web.store).revision
    response = web.browser.request("POST", "/wiedervorlage/aktion", stale)
    assert response.status == 409 and "anderen Gerät" in unescape(response.body.decode())
    assert web.browser.request("POST", "/wiedervorlage/aktion", first).status == 303
    assert follow_ups.load(web.store).revision == revision and KEY not in follow_ups.load(web.store).done


@pytest.mark.parametrize(("change", "message"), [
    ({"stages": "nächste Woche"}, "Stufen bitte als Tage und Uhrzeit angeben"),
    ({"item": "task:none:none"}, "gibt es nicht mehr"),
    ({"action": "explode"}, "Unbekannte Aktion"),
    ({"action": "reopen"}, "nicht erledigt"),
    ({"action": "remove"}, "Unbekannte Aktion"),
])
def test_refused_changes_say_why(runtime, change, message):
    values = form(runtime.web, "stages") | change
    response = runtime.web.browser.request("POST", "/wiedervorlage/aktion", values)
    assert response.status == 409 and message in unescape(response.body.decode())


def test_a_change_without_csrf_is_refused(runtime):
    values = form(runtime.web, "done")
    values["csrf"] = "falsch"
    assert runtime.web.browser.request("POST", "/wiedervorlage/aktion", values).status == 403
    assert follow_ups.load(runtime.web.store).done == {}


def mail_form(web, number=2) -> dict[str, str]:
    html = web.browser.request("GET", f"/wiedervorlage/mail/{mail_id(number)}").body.decode()
    return {name: unescape(value) for name, value in
            re.findall(r'<input type="hidden" name="([^"]+)" value="([^"]*)">', html)}


def test_a_mail_is_put_on_follow_up_with_time_and_importance_and_removed_again(runtime):
    web = runtime.web
    mail_page = web.browser.request("GET", f"/mail/{mail_id(2)}").body.decode()
    assert f'href="/wiedervorlage/mail/{mail_id(2)}"' in mail_page
    values = mail_form(web) | {"datum": "2026-10-20", "uhrzeit": "10:30", "wichtigkeit": "high"}
    response = web.browser.request("POST", f"/wiedervorlage/mail/{mail_id(2)}", values)
    assert response.status == 303
    saved = follow_ups.load(web.store).mails[mail_id(2)]
    assert saved.title == "Ihr Kontrolltermin" and saved.importance == "high"
    assert saved.due == at("2026-10-20T10:30")
    again = web.browser.request("GET", f"/wiedervorlage/mail/{mail_id(2)}").body.decode()
    assert 'value="2026-10-20"' in again and 'value="10:30"' in again
    html = unescape(page(web))
    assert "Ihr Kontrolltermin" in html and "wichtig" in html
    # Regression 10.2.0: a mail follow-up showed the badge "Mail" twice (kind and origin).
    row = html.split(f'id="mail-{mail_id(2)}"')[1].split("</li>")[0]
    assert row.count('<span class="badge">Mail</span>') == 1 and "übernommen" not in row
    assert web.browser.request("POST", "/wiedervorlage/aktion",
                               form(web, "remove", f"mail:{mail_id(2)}")).status == 303
    assert follow_ups.load(web.store).mails == {}
    values = mail_form(web) | {"datum": "2026-10-21"}
    assert web.browser.request("POST", f"/wiedervorlage/mail/{mail_id(2)}", values).status == 303
    assert follow_ups.load(web.store).mails[mail_id(2)].due == date(2026, 10, 21)
    # The same form a second time changes nothing.
    assert web.browser.request("POST", f"/wiedervorlage/mail/{mail_id(2)}", values).status == 303


def test_mail_follow_up_refusals(runtime, monkeypatch):
    web = runtime.web
    assert web.browser.request("GET", "/wiedervorlage/mail/" + "e" * 24).status == 404
    assert web.browser.request("POST", "/wiedervorlage/mail/" + "e" * 24, mail_form(web)).status == 404
    response = web.browser.request("POST", f"/wiedervorlage/mail/{mail_id(2)}", mail_form(web) | {"datum": "morgen"})
    assert response.status == 422 and "gültiges Datum" in unescape(response.body.decode())
    stale = mail_form(web) | {"datum": "2026-10-20"}
    state = follow_ups.load(web.store)
    follow_ups.save(web.store, state)
    response = web.browser.request("POST", f"/wiedervorlage/mail/{mail_id(2)}", stale)
    assert response.status == 409
    monkeypatch.setattr(follow_ups, "MAX_MAIL_FOLLOW_UPS", 0)
    response = web.browser.request("POST", f"/wiedervorlage/mail/{mail_id(2)}", mail_form(web) | {"datum": "2026-10-20"})
    assert response.status == 409 and "Zu viele" in unescape(response.body.decode())


def test_a_mail_without_subject_gets_a_placeholder(runtime):
    from mailhelp.domain.mail import MailState
    from mailhelp.web.follow_up_site import subject

    state = runtime.web.store.peek_model("mail-" + mail_id(2), MailState)
    assert subject(state.model_copy(update={"display_headers": None})) == "Mail ohne Betreff"


def test_customers_reach_follow_ups_and_the_privacy_page_counts_them(runtime):
    assert customer_may("GET", "/wiedervorlage") and customer_may("POST", "/wiedervorlage/aktion")
    assert customer_may("GET", "/wiedervorlage/mail/" + "a" * 24) and customer_may("GET", "/woche")
    html = unescape(runtime.web.browser.request("GET", "/datenschutz").body.decode())
    assert "Mail-Wiedervorlagen" in html and "Eigene Stufen und Erledigt-Vermerke" in html
    # 10.4.0: cases and declined suggestions are named as well.
    assert "Vorgänge mit Verweisen" in html and "Abgelehnte Vorschläge" in html and "Höchstens 500" in html
    assert "Projekte · Name, Referenz und Verweise auf Vorgänge" in html and "Abgelehnte Projektvorschläge" in html
    # 10.5.2: and the personal context knowledge.
    assert "Kontext · Namen, Aliase, Beziehungen und Geltungsbereich" in html and "Bis zum Löschen durch dich" in html
    assert 'href="/einrichtung/benachrichtigungen"' in page(runtime.web)


def test_a_customer_sees_no_link_to_the_operator_notification_page(runtime, monkeypatch):
    # Regression 10.2.0: the rules card linked customers to /einrichtung/benachrichtigungen (refused for them).
    monkeypatch.setattr(runtime.web.site.auth, "is_operator", lambda session: False)
    html = page(runtime.web)
    assert 'href="/einrichtung/benachrichtigungen"' not in html
    assert 'href="/einstellungen?bereich=benachrichtigungen"' in html


def test_without_configuration_the_page_uses_the_default_rules(runtime):
    runtime.web.site.archive.configuration = None
    assert "Wiedervorlagen sind ausgeschaltet" in unescape(page(runtime.web))


def test_the_settings_form_reads_stages_as_a_list():
    from mailhelp.web.settings_fields import _input
    from mailhelp.web.settings_site import _parsed

    assert _parsed("follow_ups.task_high", "2d@09:00; 0d@09:00") == ["2d@09:00", "0d@09:00"]
    assert 'value="2d@09:00, 0d@09:00"' in _input("follow_ups.task_high", ["2d@09:00", "0d@09:00"])


def test_a_form_without_idempotency_key_still_works_but_is_not_remembered(runtime):
    values = form(runtime.web, "off")
    del values["key"]
    assert runtime.web.browser.request("POST", "/wiedervorlage/aktion", values).status == 303
    assert follow_ups.load(runtime.web.store).handled == []
