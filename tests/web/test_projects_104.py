"""10.4.1 (Planung 10.4, AP 31): projects from recurring references of several cases.

Acceptance: two cases with the same unique project number are suggested together. A third with the same sender
and another number stays apart. After declining and a restart the same suggestion does not come back. Sources that
were taken away also disappear from summaries. Synthetic data; no calendar or task service is contacted.
"""
from __future__ import annotations

import re
from datetime import UTC, datetime, timedelta
from html import unescape

import pytest

from mailhelp.domain.cases import Case, CaseMember
from mailhelp.domain.projects import Project
from mailhelp.review import cases, projects
from mailhelp.web import project_site
from mailhelp.web.permissions import customer_may
from tests.fakes.shared_web_actions import Web
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import ACCOUNT, NOW, mail_id, proposal, save_mail

BUILDER = "Bauleitung Holzbau Nord <bau@holzbau.test>"
OTHER = "1" * 24
HOUSE = "Gartenhaus Lindenweg"
WINDOWS = "Fenster bestellen"
DELIVERY = "Lieferung absprechen"


def mail(store, number, subject, text, sender=BUILDER, proposals=(), account=ACCOUNT, topics=()):
    relevance = {"decision": "relevant", "topic_ids": list(topics), "reason": "Synthetisch"} if topics else None
    save_mail(store, number, sender, subject, proposals, text=text,
              **({"relevance": relevance} if relevance else {}))
    if account != ACCOUNT:
        state = store.load(f"mail-{mail_id(number)}")
        state["imap"]["account_id"] = account
        store.save(f"mail-{mail_id(number)}", state)


def case(store, title, *numbers, account=ACCOUNT, items=()):
    state = cases.load(store)
    members = [CaseMember(kind="mail", mail_id=mail_id(number), added_at=NOW) for number in numbers]
    members += [CaseMember(kind=kind, mail_id=mail_id(number), proposal_id=pid, added_at=NOW)
                for kind, number, pid in items]
    created = NOW + timedelta(minutes=len(state.cases))
    item = Case(id=cases.new_id(), title=title, account=account, members=members, created_at=created,
                updated_at=created)
    state.cases[item.id] = item
    cases.save(store, state)
    return item.id


def building(store):
    """Two cases with project number 2026-117 and one of the same sender with 2026-204."""
    windows = proposal(60, "fenster", title=WINDOWS, due="2026-10-20")
    visit = proposal(60, "besuch", kind="event", title="Baustellenbegehung", target="Familie",
                     start=datetime(2026, 10, 22, 7, tzinfo=UTC), end=datetime(2026, 10, 22, 8, tzinfo=UTC))
    delivery = proposal(61, "lieferung", title=DELIVERY, due="2026-10-16")
    mail(store, 60, f"{HOUSE} – Projekt-Nr. 2026-117", "Guten Tag, anbei der Zeitplan.", proposals=[windows, visit],
         topics=["bau"])
    mail(store, 61, "Lieferung der Fenster", "Bitte bei Rückfragen die Projektnummer 2026-117 angeben.",
         proposals=[delivery], topics=["bau"])
    mail(store, 62, "Angebot Carport", "Unser Angebot zu Projekt-Nr. 2026-204 liegt bei.")
    first = case(store, HOUSE, 60, items=[("task", 60, "fenster"), ("event", 60, "besuch")])
    second = case(store, "Fensterlieferung", 61, items=[("task", 61, "lieferung")])
    third = case(store, "Carport", 62)
    return first, second, third


@pytest.fixture
def site(web):
    web.site.clock = lambda: NOW
    ids = building(web.store)
    web.ids = ids
    return web


def page(web, path, status=200):
    response = web.browser.request("GET", path)
    assert response.status == status, response.status
    return unescape(response.body.decode())


def form(web, path, index=0, **match):
    html = web.browser.request("GET", path).body.decode()
    found = []
    for body in re.findall(r'<form method="post" action="' + project_site.ACTION + r'"[^>]*>(.*?)</form>', html,
                           re.S):
        fields = {name: unescape(value) for name, value in
                  re.findall(r'<input type="hidden" name="([^"]+)" value="([^"]*)">', body)}
        if all(fields.get(name) == value for name, value in match.items()):
            found.append(fields)
    return found[index]


def post(web, fields, **values):
    return web.browser.request("POST", project_site.ACTION, {**fields, **values})


def section(html, heading):
    start = html.index(f"<h2>{heading}</h2>")
    return html[start:html.index("</section>", start)]


def accept(web, name=""):
    response = post(web, form(web, project_site.PATH, action="accept"), name=name)
    assert response.status == 303
    return response.headers["Location"]


def state(web):
    return projects.load(web.store)


# --- acceptance ------------------------------------------------------------------------------------------------

def test_acceptance_same_number_is_suggested_other_number_stays_apart_and_decline_survives_restart(site):
    first, second, third = site.ids
    before = {name: site.store.load(name) for name in site.store.names("proposal-")}
    offered = section(page(site, project_site.PATH), "Projektvorschläge")
    assert "Referenz 2026-117" in offered and HOUSE in offered and "Fensterlieferung" in offered
    # The same sender alone makes nothing: the carport keeps its own number and stays apart.
    assert "Carport" not in offered and "2026-204" not in offered
    assert "Gemeinsame Absender: bau@holzbau.test" in offered and "Gemeinsame Themen: bau" in offered
    assert f"{HOUSE} – Projekt-Nr. 2026-117" in offered and "Lieferung der Fenster" in offered
    response = post(site, form(site, project_site.PATH, action="dismiss"))
    assert response.status == 303 and response.headers["Location"] == "/projekte#vorschlaege"
    assert "Projektvorschläge" not in page(site, project_site.PATH)
    # A restart reads the declined evidence back: the suggestion stays away.
    restarted = Web(site.store)
    restarted.site.clock = lambda: NOW
    assert "Projektvorschläge" not in page(restarted, project_site.PATH)
    # New evidence – another case with the number – is a new suggestion.
    mail(site.store, 63, "Abnahme Gartenhaus", "Abnahme zu Projekt 2026-117 am Freitag.")
    fourth = case(site.store, "Abnahme", 63)
    offered = section(page(restarted, project_site.PATH), "Projektvorschläge")
    assert "Abnahme" in offered and "Carport" not in offered
    location = accept(restarted, "  Gartenhaus   Lindenweg ")
    assert re.fullmatch(r"/projekte/[a-f0-9]{32}", location)
    project = next(iter(state(site).projects.values()))
    assert project.name == "Gartenhaus Lindenweg" and project.reference == "2026-117"
    assert set(project.case_ids) == {first, second, fourth} and third not in project.case_ids
    shown = page(restarted, location)
    assert "Referenz</dt><dd>2026-117" in shown
    assert f"Nächste Frist</dt><dd>{DELIVERY} – 16.10.2026 (Fensterlieferung)" in shown
    assert f"Nächster Termin</dt><dd>Baustellenbegehung – 22.10.2026, 09:00 Uhr ({HOUSE})" in shown
    assert "Offene Punkte</dt><dd>3" in shown
    assert "Lieferung der Fenster" in section(shown, "Quellen")
    # The case page names its project; nothing else changed.
    assert f'href="{location}">Gartenhaus Lindenweg</a>' in page(restarted, f"/vorgaenge/{second}")
    assert {name: site.store.load(name) for name in site.store.names("proposal-")} == before


def test_sources_taken_away_disappear_from_the_summaries(site):
    first, second, _ = site.ids
    location = accept(site)
    assert state(site).projects[location.rsplit("/", 1)[1]].name == "Projekt 2026-117"
    # The mail with the number leaves its case: it is no source any more, the case's own task stays.
    held = cases.load(site.store)
    held.cases[second].members = [member for member in held.cases[second].members if member.kind != "mail"]
    cases.save(site.store, held)
    shown = page(site, location)
    assert "Lieferung der Fenster" not in section(shown, "Quellen")
    assert f"{DELIVERY} – 16.10.2026" in shown
    # The case is dissolved: its deadline leaves the project too.
    held = cases.load(site.store)
    del held.cases[second]
    cases.save(site.store, held)
    shown = page(site, location)
    assert DELIVERY not in shown and f"Nächste Frist</dt><dd>{WINDOWS} – 20.10.2026 ({HOUSE})" in shown
    assert "Gemeinsame Absender" not in shown
    listing = page(site, project_site.PATH)
    assert "Referenz 2026-117 · nächste Frist: 20.10.2026 · 1 Vorgänge" in listing
    # The first mail is deleted as well: no source is left, its case still is.
    site.store.delete(f"mail-{mail_id(60)}")
    shown = page(site, location)
    assert "keine Quellen mehr" in shown and HOUSE in shown
    held = cases.load(site.store)
    del held.cases[first]
    cases.save(site.store, held)
    shown = page(site, location)
    assert "Keine Vorgänge mehr." in shown and "keine offene Frist" in shown and "kein anstehender Termin" in shown
    assert "keine offene Frist" in page(site, project_site.PATH)
    # Retention keeps a project whose cases all still exist, and forgets dissolved cases and the empty project.
    kept = Project(id=cases.new_id(), name="Bleibt", account=ACCOUNT, case_ids=[site.ids[2]], created_at=NOW,
                   updated_at=NOW)
    held = state(site)
    held.projects[kept.id] = kept
    projects.save(site.store, held)
    assert projects.prune(site.store, state(site), cases.load(site.store).cases)
    assert list(state(site).projects) == [kept.id]
    del held.projects[kept.id]
    projects.save(site.store, held)
    assert projects.prune(site.store, state(site), cases.load(site.store).cases)
    assert not state(site).projects
    assert not projects.prune(site.store, state(site), ())


# --- correcting assignments ------------------------------------------------------------------------------------

def test_more_cases_with_the_reference_can_be_added_or_declined_until_the_evidence_changes(site):
    first, second, third = site.ids
    location = accept(site)
    project_id = location.rsplit("/", 1)[1]
    mail(site.store, 64, "Schlussrechnung", "Rechnung zu Projekt-Nr. 2026-117.")
    late = case(site.store, "Schlussrechnung", 64)
    more = section(page(site, location), "Weitere Vorgänge mit dieser Referenz")
    assert "Schlussrechnung" in more and "Carport" not in more
    assert post(site, form(site, location, action="decline")).status == 303
    assert "Weitere Vorgänge" not in page(site, location)
    restarted = Web(site.store)
    restarted.site.clock = lambda: NOW
    assert "Weitere Vorgänge" not in page(restarted, location)
    # Another mail with the number in that case is new evidence.
    mail(site.store, 65, "Mahnung", "Erinnerung: Projekt-Nr. 2026-117 ist offen.")
    held = cases.load(site.store)
    held.cases[late].members.append(CaseMember(kind="mail", mail_id=mail_id(65), added_at=NOW))
    cases.save(site.store, held)
    assert "Schlussrechnung" in section(page(site, location), "Weitere Vorgänge mit dieser Referenz")
    assert post(site, form(site, location, action="add", case=late)).status == 303
    assert late in state(site).projects[project_id].case_ids
    # Taken out again, it is not offered while its evidence stays the same – also after a restart.
    assert post(site, form(site, location, action="remove", case=late)).status == 303
    assert late not in state(site).projects[project_id].case_ids
    assert "Weitere Vorgänge" not in page(Web(site.store), location)
    # Chosen by hand, it joins again and its rejection is forgotten.
    fields = form(site, location, action="add", project=project_id)
    assert "case" not in fields
    assert post(site, fields, case=late).status == 303
    project = state(site).projects[project_id]
    assert late in project.case_ids and late not in project.rejected
    # The carport (another number) can be added by hand too: the user corrects, the suggestion does not.
    assert post(site, form(site, location, action="add", project=project_id), case=third).status == 303
    assert post(site, form(site, location, action="remove", case=third)).status == 303
    assert set(state(site).projects[project_id].case_ids) == {first, second, late}


def test_a_project_never_holds_a_case_of_another_mailbox(site):
    first, _, _ = site.ids
    location = accept(site)
    project_id = location.rsplit("/", 1)[1]
    mail(site.store, 66, "Projekt-Nr. 2026-117", "Fremdes Postfach.", account=OTHER)
    mail(site.store, 67, "Projekt-Nr. 2026-117", "Fremdes Postfach.", account=OTHER)
    foreign = case(site.store, "Fremd eins", 66, account=OTHER)
    case(site.store, "Fremd zwei", 67, account=OTHER)
    shown = page(site, location)
    assert "Fremd" not in shown
    # The other mailbox gets a suggestion of its own, with its own cases only.
    offered = section(page(site, project_site.PATH), "Projektvorschläge")
    assert "Fremd eins" in offered and HOUSE not in offered
    response = post(site, form(site, location, action="rename"), action="add", case=foreign)
    assert response.status == 409 and "lässt sich diesem Projekt nicht zuordnen" in unescape(response.body.decode())
    # A stored list that names a foreign case shows nothing of it, and the case page names no project.
    held = state(site)
    held.projects[project_id].case_ids.append(foreign)
    projects.save(site.store, held)
    assert "Fremd" not in page(site, location)
    assert "Gehört zum Projekt" not in page(site, f"/vorgaenge/{foreign}")
    assert "Gehört zum Projekt" in page(site, f"/vorgaenge/{first}")


# --- changes, errors and repeats -------------------------------------------------------------------------------

def test_project_changes_are_protected_by_revision_and_idempotency(site, monkeypatch):
    _, _, third = site.ids
    location = accept(site)
    project_id = location.rsplit("/", 1)[1]
    rename = form(site, location, action="rename")
    # A form without idempotency key (an older page) still works.
    assert post(site, form(site, location, action="rename"), name="Zwischenstand", key="").status == 303
    assert state(site).projects[project_id].name == "Zwischenstand"
    rename = form(site, location, action="rename")
    assert post(site, rename, name="Neubau").status == 303
    revision = state(site).revision
    # The same submission again changes nothing.
    assert post(site, rename, name="Anders").headers["Location"] == project_site.PATH
    assert state(site).projects[project_id].name == "Neubau" and state(site).revision == revision
    stale = post(site, {**form(site, location, action="rename"), "revision": "0"}, name="Alt")
    assert stale.status == 409 and "inzwischen geändert" in unescape(stale.body.decode())
    assert post(site, {**form(site, location, action="rename"), "revision": "x"}).status == 409
    empty = post(site, form(site, location, action="rename"), name="   ")
    assert empty.status == 409 and "Bitte einen Namen angeben." in unescape(empty.body.decode())
    fields = form(site, location, action="rename")
    problems = [
        ({"action": "add", "case": "0" * 32}, "lässt sich diesem Projekt nicht zuordnen"),
        ({"action": "add", "case": state(site).projects[project_id].case_ids[0]}, "gehört schon zu einem Projekt"),
        ({"action": "remove", "case": third}, "gehört nicht (mehr) zum Projekt"),
        ({"action": "decline", "case": third.replace(third[0], "x")}, "Dieser Vorschlag gilt nicht mehr."),
        ({"action": "decline", "case": state(site).projects[project_id].case_ids[0]}, "Vorschlag gilt nicht mehr"),
        ({"action": "nonsense"}, "Unbekannte Aktion."),
    ]
    for values, text in problems:
        response = post(site, fields, key="", **values)
        assert response.status == 409 and text in unescape(response.body.decode()), values
    monkeypatch.setattr(project_site, "MAX_PROJECT_CASES", 2)
    full = post(site, fields, key="", action="add", case=third)
    assert full.status == 409 and "Zu viele Vorgänge in diesem Projekt." in unescape(full.body.decode())
    gone = post(site, fields, key="", project="1" * 32)
    assert gone.status == 409 and "Dieses Projekt gibt es nicht (mehr)." in unescape(gone.body.decode())
    assert page(site, "/projekte/" + "1" * 32, 404)
    assert post(site, form(site, location, action="dissolve")).headers["Location"] == project_site.PATH
    assert not state(site).projects and "Noch keine Projekte." in page(site, project_site.PATH)


def test_suggestions_that_changed_or_exceed_the_limit_are_refused(site, monkeypatch):
    fields = form(site, project_site.PATH, action="accept")
    stale = post(site, fields, suggestion="0" * 32)
    assert stale.status == 409 and "Dieser Vorschlag gilt nicht mehr." in unescape(stale.body.decode())
    monkeypatch.setattr(project_site, "MAX_PROJECTS", 0)
    full = post(site, form(site, project_site.PATH, action="accept"))
    assert full.status == 409 and "Zu viele Projekte" in unescape(full.body.decode())
    monkeypatch.setattr(project_site, "MAX_PROJECT_DISMISSED", 1)
    held = state(site)
    held.dismissed["a" * 32] = NOW - timedelta(days=1)
    projects.save(site.store, held)
    assert post(site, form(site, project_site.PATH, action="dismiss")).status == 303
    assert list(state(site).dismissed) != ["a" * 32] and len(state(site).dismissed) == 1


# --- references, views and roles -------------------------------------------------------------------------------

@pytest.mark.parametrize(("text", "found"), [
    ("Projekt-Nr. 2026-117: Rohbau", ["2026-117"]),
    ("Az. 4 C 12/26 bitte angeben", ["4 C 12/26"]),
    ("Auftragsnummer A-5521.", ["A-5521"]),
    ("Ref: ab-12 und Ref. AB-12", ["AB-12"]),
    ("Project no. 77-3, order number X12", ["77-3", "X12"]),
    ("Geschäftszeichen IV-77/2026", ["IV-77/2026"]),
    # No digit, too short, another kind of number or no label: no reference.
    ("Projekt Gartenhaus", []), ("Aktenzeichen: 12", []), ("Ihre Kundennummer 12345", []),
    ("Wir projektieren 2026 neu", []), ("Telefon 0170 1234567", []),
])
def test_references_need_a_label_and_a_digit(text, found):
    assert projects.references(text) == found


def test_references_are_bounded():
    text = " ".join(f"Projekt-Nr. P-{number}" for number in range(30))
    assert len(projects.references(text)) == projects.MAX_REFERENCES
    assert projects.references("x" * projects.MAX_TEXT + " Projekt-Nr. 2026-1") == []


def test_project_view_names_without_a_reference_and_shared_evidence(site):
    first, second, _ = site.ids
    held = state(site)
    item = Project(id=cases.new_id(), name="Ohne Nummer", account=ACCOUNT, case_ids=[first, second],
                   created_at=NOW, updated_at=NOW)
    held.projects[item.id] = item
    projects.save(site.store, held)
    shown = page(site, f"/projekte/{item.id}")
    assert "Referenz</dt><dd>keine" in shown and "keine Quellen mehr" in section(shown, "Quellen")
    assert "Gemeinsame Absender: bau@holzbau.test · Gemeinsame Themen: bau" in shown
    assert "Ohne Nummer</a><p class=\"meta\">nächste Frist" in page(site, project_site.PATH).replace("\n", "")
    assert projects.names(state(site)) == {first: "Ohne Nummer", second: "Ohne Nummer"}
    assert projects.shared(site.store, ()) == ((), ())
    # A mail without headers counts no sender.
    plain = site.store.load(f"mail-{mail_id(62)}")
    plain["display_headers"] = None
    site.store.save(f"mail-{mail_id(62)}", plain)
    assert projects.shared(site.store, [cases.load(site.store).cases[site.ids[2]]]) == ((), ())
    assert projects.evidence(site.store, cases.load(site.store).cases[site.ids[2]]) == {"2026-204": (mail_id(62),)}


def test_project_routes_are_open_to_customers():
    for method, path in (("GET", "/projekte"), ("GET", "/projekte/" + "a" * 32), ("POST", "/projekte/aktion")):
        assert customer_may(method, path)
    assert not customer_may("GET", "/projekte/x")


def test_projects_speak_english(site):
    location = accept(site)
    site.browser.cookies["mailhelp_lang"] = "en"
    shown = page(site, location)
    listing = page(site, project_site.PATH)
    assert "Reference</dt><dd>2026-117" in shown and "Cases of the project" in shown and "Sources" in shown
    assert "Lieferung absprechen – Oct 16, 2026 (Fensterlieferung)" in shown and "Remove from project" in shown
    # The name is stored as it was confirmed; the words around it follow the language.
    assert "Current projects" in listing and "Reference 2026-117 · next deadline: Oct 16, 2026 · 2 cases" in listing
