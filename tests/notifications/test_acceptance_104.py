"""10.4.2: joint acceptance of Planung 10.4 – cases (AP 19) and projects (AP 31).

Two projects of the same name with different references are played through: a task is moved from a case of the
one into a case of the other, a task is finished and a source is taken out of its case. Project, case, week overview
and reminders then show consistent deadlines and nothing of the other project. Synthetic data; Telegram and the
task service are simulated and the task service is never written.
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
from mailhelp.domain.cases import Case, CaseMember
from mailhelp.notifications.notification_runtime import NotificationRuntime
from mailhelp.review import cases, projects
from mailhelp.web import case_site, project_site
from tests.scenarios.web_scenario import mail_id, proposal, save_mail

BERLIN = ZoneInfo("Europe/Berlin")
SENDER = "Planungsbüro Umbau <buero@umbau.test>"
# Project 2026-117: kitchen and wiring; project 2026-300: roof and front.
KITCHEN, WIRING, ROOF, FRONT = "Küche", "Elektrik", "Dach", "Fassade"
TILES, SOCKETS, BRICKS, PAINT = "Fliesen auswählen", "Steckdosen planen", "Ziegel bestellen", "Farbe wählen"
PLAN = (  # mail, case, task id, task, due date, reference
    (70, KITCHEN, "fliesen", TILES, "2026-10-14", "2026-117"),
    (71, WIRING, "steckdosen", SOCKETS, "2026-10-15", "2026-117"),
    (72, ROOF, "ziegel", BRICKS, "2026-10-13", "2026-300"),
    (73, FRONT, "farbe", PAINT, "2026-10-16", "2026-300"),
)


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


@pytest.fixture
def scene(configured):
    app, web = configured.app, configured.web
    app.settings.timezone = "Europe/Berlin"
    app.settings.notifications = NotificationSettings(categories=Categories(follow_ups=["telegram"]))
    # Every task reminds once on its due day; nothing else reminds.
    app.settings.follow_ups = FollowUpSettings(enabled=True, mail_normal=[], task_normal=["0d@09:00"],
                                               task_high=["0d@09:00"], event_normal=[], event_high=[])
    web.site.archive.configuration.active.follow_ups = app.settings.follow_ups
    clock = NS(now=at("2026-10-12T08:00"))  # Monday
    svc = NotificationRuntime(app, web.site)
    web.site.notification_runtime = svc
    svc.queue.clock = web.site.clock = lambda: clock.now
    state = cases.load(web.store)
    ids = {}
    for index, (number, title, pid, task, due, reference) in enumerate(PLAN):
        item = proposal(number, pid, title=task, due=due, evidence=f"Bitte {task} bis zum Termin.")
        save_mail(web.store, number, SENDER, f"{title} – Projekt-Nr. {reference}", [item],
                  text=f"Zum Umbau, Projekt-Nr. {reference}: bitte {task}.")
        created = at("2026-10-12T07:00").replace(minute=index)
        case = Case(id=cases.new_id(), title=title, account="0" * 24, created_at=created, updated_at=created,
                    members=[CaseMember(kind="mail", mail_id=mail_id(number), added_at=created),
                             CaseMember(kind="task", mail_id=mail_id(number), proposal_id=pid, added_at=created)])
        state.cases[case.id] = case
        ids[title] = case.id
    cases.save(web.store, state)
    web.site.refresh_overview(force=True)
    return NS(app=app, web=web, svc=svc, clock=clock, ids=ids)


def text(web, path: str) -> str:
    response = web.browser.request("GET", path)
    assert response.status == 200, path
    return unescape(response.body.decode())


def post(web, target: str, fields: dict[str, str]) -> str:
    response = web.browser.request("POST", target, fields)
    assert response.status == 303, unescape(response.body.decode())
    web.site.refresh_overview(force=True)
    return response.headers["Location"]


def main(html: str) -> str:
    return html.split("<main", 1)[1].split("</main>", 1)[0]


def day_of(week: str, day: str) -> str:
    return week.split(f'id="tag-{day}"')[1].split("</section>")[0]


def group(day: str, heading: str) -> str:
    return day.split(f"<h3>{heading}</h3>")[1].split("</div>")[0]


def reminders(web) -> list[str]:
    return [sent[1] for sent in web.telegram.sent if "Wiedervorlage" in sent[1]]


def test_two_projects_of_one_name_stay_apart_through_move_finish_and_removed_source(scene):
    web, svc, clock, ids = scene.web, scene.svc, scene.clock, scene.ids
    calls = (web.writer.created, web.writer.removed, web.writer.reconciled)
    # Both references are suggested apart and confirmed under the same name.
    offered = text(web, project_site.PATH)
    assert "Referenz 2026-117" in offered and "Referenz 2026-300" in offered
    for _ in range(2):
        post(web, project_site.ACTION, hidden(text(web, project_site.PATH), project_site.ACTION, action="accept")
             | {"name": "Umbau"})
    held = projects.load(web.store).projects.values()
    by_reference = {project.reference: project for project in held}
    assert {project.name for project in held} == {"Umbau"}
    first, second = (f"{project_site.PATH}/{by_reference[ref].id}" for ref in ("2026-117", "2026-300"))
    listing = text(web, project_site.PATH)
    assert listing.count(">Umbau</a>") == 2

    # Move: the sockets task leaves the wiring case (2026-117) and joins the roof case (2026-300).
    wiring = f"{case_site.PATH}/{ids[WIRING]}"
    split = hidden(text(web, wiring), case_site.ACTION, action="split")
    moved = post(web, case_site.ACTION, split | {"m0": f"task:{mail_id(71)}:steckdosen", "title": "Umzug"})
    post(web, case_site.ACTION, hidden(text(web, moved), case_site.ACTION, action="merge")
         | {"target": ids[ROOF]})
    # Finish: the bricks are done in the follow-ups.
    done = hidden(text(web, "/wiedervorlage"), "/wiedervorlage/aktion", action="done",
                  item=f"task:{mail_id(72)}:ziegel")
    post(web, "/wiedervorlage/aktion", done)
    # Remove a source: the front mail leaves its case; its task stays there.
    front = f"{case_site.PATH}/{ids[FRONT]}"
    post(web, case_site.ACTION, hidden(text(web, front), case_site.ACTION, action="remove",
                                       member=f"mail:{mail_id(73)}"))

    one, two = main(text(web, first)), main(text(web, second))
    assert f"Nächste Frist</dt><dd>{TILES} – 14.10.2026 ({KITCHEN})" in one
    assert f"Nächste Frist</dt><dd>{SOCKETS} – 15.10.2026 ({ROOF})" in two
    assert "Offene Punkte</dt><dd>1" in one and "Offene Punkte</dt><dd>2" in two
    # Nothing of the other project – neither its cases, its tasks nor its reference.
    for word in (ROOF, FRONT, SOCKETS, BRICKS, PAINT, "2026-300"):
        assert word not in one, word
    for word in (KITCHEN, TILES, "2026-117", BRICKS):
        assert word not in two, word
    # The removed source is gone from the summary, the remaining one is listed.
    sources = two.split("<h2>Quellen</h2>")[1].split("</section>")[0]
    assert f"{ROOF} – Projekt-Nr. 2026-300" in sources and f"{FRONT} – Projekt-Nr." not in sources
    # The cases agree with their projects.
    roof = main(text(web, f"{case_site.PATH}/{ids[ROOF]}"))
    assert f"Nächste Frist</dt><dd>{SOCKETS} – 15.10.2026" in roof and f'href="{second}">Umbau</a>' in roof
    assert "keine offene Frist" in main(text(web, wiring)) and f'href="{first}">Umbau</a>' in text(web, wiring)
    assert f"Nächste Frist</dt><dd>{PAINT} – 16.10.2026" in main(text(web, front))

    # The week lists each open deadline once, under the case it belongs to now; the finished one not at all.
    week = text(web, "/woche")
    assert BRICKS not in week
    for day, task, case in (("2026-10-14", TILES, KITCHEN), ("2026-10-15", SOCKETS, ROOF),
                            ("2026-10-16", PAINT, FRONT)):
        shown = day_of(week, day)
        tasks, due = group(shown, "Aufgaben"), group(shown, "Wiedervorlagen")
        # Once as the task with its case, once as its reminder on the due day.
        assert tasks.count(task) == 1 and f"Vorgang: {case}" in tasks, (day, shown)
        assert due.count(task) == 1 and "09:00 Uhr · Stufe 1 von 1" in due, (day, shown)
        assert shown.count(task) == 2
    assert f"Vorgang: {WIRING}" not in week

    # The reminders follow the same state: none on the day of the finished task, then one a day for each open
    # task – the moved one included – and nothing twice. The message names no item (no content in Telegram).
    for day, expected in (("2026-10-13", 0), ("2026-10-14", 1), ("2026-10-15", 1), ("2026-10-16", 1)):
        before = len(reminders(web))
        clock.now = at(f"{day}T09:01")
        svc.tick()
        svc.tick()
        assert len(reminders(web)) - before == expected, day
    assert not any(word in message for message in reminders(web) for word in (TILES, SOCKETS, PAINT, "Umbau"))
    # Only the last open task is still due today; the finished one never is.
    assert {item.key for item, _ in svc.follow_ups().values()} <= {f"task:{mail_id(73)}:farbe"}
    assert (web.writer.created, web.writer.removed, web.writer.reconciled) == calls
