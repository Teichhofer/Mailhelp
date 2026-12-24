"""10.2.2: joint acceptance of Planung 10.2 – follow-ups (AP 22) and the seven-day overview (AP 16).

A reply deadline on Friday is opened in the week view, its second reminder is moved, the case is finished on
another device; after a restart the week view, the follow-up page and the due messages agree and nothing is
sent twice. Synthetic data; Telegram and the task service are simulated and the task service is never written.
"""
from __future__ import annotations

import re
from datetime import UTC, datetime
from html import unescape
from types import SimpleNamespace as NS
from zoneinfo import ZoneInfo

import pytest

from mailhelp.config.follow_ups import FollowUpSettings
from mailhelp.config.notifications import Categories, NotificationSettings
from mailhelp.notifications import follow_ups
from mailhelp.notifications.notification_runtime import NotificationRuntime
from tests.fakes.shared_web_auth import Browser
from tests.scenarios.web_scenario import mail_id

BERLIN = ZoneInfo("Europe/Berlin")
MAIL = mail_id(2)
KEY = f"mail:{MAIL}"
TITLE = "Ihr Kontrolltermin"


def at(text: str) -> datetime:
    return datetime.fromisoformat(text).replace(tzinfo=BERLIN).astimezone(UTC)


def hidden(html: str, target: str, **match: str) -> dict[str, str]:
    """The fields of the first form posting to *target* whose hidden fields match."""
    for action, body in re.findall(r'<form method="post" action="([^"]+)"[^>]*>(.*?)</form>', html, re.S):
        values = {name: unescape(value) for name, value in
                  re.findall(r'<input type="hidden" name="([^"]+)" value="([^"]*)">', body)}
        if action == target and all(values.get(name) == value for name, value in match.items()):
            return values
    raise AssertionError(f"no form for {target} {match}")


def text(browser: Browser, path: str) -> str:
    response = browser.request("GET", path)
    assert response.status == 200
    return unescape(response.body.decode())


def day_of(week: str, day: str) -> str:
    return week.split(f'id="tag-{day}"')[1].split("</section>")[0]


@pytest.fixture
def scene(configured):
    app, web = configured.app, configured.web
    app.settings.timezone = "Europe/Berlin"
    app.settings.notifications = NotificationSettings(categories=Categories(follow_ups=["telegram"]))
    # Only the reply deadline reminds: the tasks and events of the scenario have no stages.
    app.settings.follow_ups = FollowUpSettings(enabled=True, mail_normal=["2d@09:00", "0d@09:00"], task_normal=[],
                                               task_high=[], event_normal=[], event_high=[])
    web.site.archive.configuration.active.follow_ups = app.settings.follow_ups
    clock = NS(now=at("2026-10-12T08:00"))  # Monday
    svc = NotificationRuntime(app, web.site)
    web.site.notification_runtime = svc
    svc.queue.clock = web.site.clock = lambda: clock.now
    web.site.refresh_overview()
    phone = Browser(web.app)
    phone.cookies["mh_session"] = web.auth._new_session("second device")
    return NS(app=app, web=web, svc=svc, clock=clock, phone=phone)


def reminders(web) -> list[str]:
    return [sent[1] for sent in web.telegram.sent if "Wiedervorlage" in sent[1]]


def test_week_view_moved_reminder_other_device_and_restart_agree(scene):
    web, svc, clock, phone = scene.web, scene.svc, scene.clock, scene.phone
    calls = (web.writer.created, web.writer.removed, web.writer.reconciled)
    desk = web.browser
    # The reply deadline for Friday, 16.10.2026, set on the desktop.
    form = hidden(text(desk, f"/wiedervorlage/mail/{MAIL}"), f"/wiedervorlage/mail/{MAIL}")
    form |= {"datum": "2026-10-16", "wichtigkeit": "normal"}
    assert desk.request("POST", f"/wiedervorlage/mail/{MAIL}", form).status == 303
    # Opened in the week view: Friday names the deadline, Wednesday and Friday the two reminders.
    week = text(desk, "/woche")
    assert "12.10.2026 bis 18.10.2026" in week and "1 Rückmeldefrist · 2 Wiedervorlagen" in week
    assert TITLE in day_of(week, "2026-10-16") and "Rückmeldefristen" in day_of(week, "2026-10-16")
    assert "09:00 Uhr · Stufe 1 von 2" in day_of(week, "2026-10-14")
    assert "09:00 Uhr · Stufe 2 von 2" in day_of(week, "2026-10-16")
    assert f'href="/mail/{MAIL}"' in day_of(week, "2026-10-16")
    # The second reminder moves to 15:00; the week shows it at once.
    stages = hidden(text(desk, "/wiedervorlage"), "/wiedervorlage/aktion", action="stages", item=KEY)
    assert desk.request("POST", "/wiedervorlage/aktion", stages | {"stages": "2d@09:00, 0d@15:00"}).status == 303
    assert "15:00 Uhr · Stufe 2 von 2" in day_of(text(desk, "/woche"), "2026-10-16")
    # Wednesday: the first reminder, once.
    clock.now = at("2026-10-14T09:00")
    svc.tick()
    assert len(reminders(web)) == 1
    # The desktop keeps an old form; the case is finished on the phone on Thursday.
    stale = hidden(text(desk, "/wiedervorlage"), "/wiedervorlage/aktion", action="off", item=KEY)
    clock.now = at("2026-10-15T18:00")
    done = hidden(text(phone, "/wiedervorlage"), "/wiedervorlage/aktion", action="done", item=KEY)
    assert phone.request("POST", "/wiedervorlage/aktion", done).status == 303
    refused = desk.request("POST", "/wiedervorlage/aktion", stale)
    assert refused.status == 409 and "anderen Gerät" in unescape(refused.body.decode())
    # Restart: a new runtime on the same stored state, Friday after the moved reminder.
    restarted = NotificationRuntime(scene.app, web.site)
    web.site.notification_runtime = restarted
    restarted.queue.clock = lambda: clock.now
    clock.now = at("2026-10-16T15:05")
    restarted.tick()
    restarted.tick()
    assert len(reminders(web)) == 1 and restarted.follow_ups() == {}
    week, page = text(phone, "/woche"), text(desk, "/wiedervorlage")
    shown = web.site.week.build()
    assert TITLE not in week and shown.totals["deadlines"] == shown.totals["reminders"] == 0
    assert all(TITLE not in row.title for row in shown.overdue)
    opened = page.split("<h2>Offen</h2>")[1].split("</section>")[0]
    finished = page.split("<h2>Erledigt</h2>")[1].split("</section>")[0]
    assert TITLE not in opened and TITLE in finished
    assert follow_ups.load(web.store).done.keys() == {KEY}
    assert (web.writer.created, web.writer.removed, web.writer.reconciled) == calls
