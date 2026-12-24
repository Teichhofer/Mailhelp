"""10.4.0 (Planung 10.4, AP 19): cases with sources, open points and deadlines.

Acceptance: a letter to parents, a note about a form and a trip make one case with one reply deadline. After the
reply is done the trip stays visible. The deadline appears once in the week. Splitting deletes no entry and sends
no new reminder. Synthetic data; no calendar or task service is contacted.
"""
from __future__ import annotations

import re
from datetime import UTC, datetime, timedelta
from html import unescape
from zoneinfo import ZoneInfo

import pytest

from mailhelp.config.follow_ups import FollowUpSettings
from mailhelp.domain.cases import Case, CaseMember, CaseState
from mailhelp.domain.proposal import ProposalStatus
from mailhelp.i18n import Locale, use_locale
from mailhelp.notifications import follow_ups
from mailhelp.review import cases
from mailhelp.review.cases import MemberView
from mailhelp.web import case_site
from mailhelp.web.case_site import member_line, status_text
from mailhelp.web.permissions import customer_may
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import ACCOUNT, NOW, mail_id, proposal, save_mail

BERLIN = ZoneInfo("Europe/Berlin")
SCHOOL = "Klassenleitung 3a <klasse3a@schule.test>"
TRIP = "Ausflug in den Tierpark"
FORM = "Anmeldeformular zurückgeben"


def mail(store, number, subject, text, own, reply_to="", proposals=(), sender=SCHOOL, account=ACCOUNT, hours=0):
    received = (NOW - timedelta(days=2) + timedelta(hours=hours)).isoformat()
    save_mail(store, number, sender, subject, proposals,
              mail={"headers": {"from": sender, "subject": subject, "message_id": own, "in_reply_to": reply_to},
                    "text": text, "message_ids": [own], "date_header_parsed": received,
                    "metadata": {"attachments_omitted": 0, "text_shortened": False}})
    if account != ACCOUNT:
        state = store.load(f"mail-{mail_id(number)}")
        state["imap"]["account_id"] = account
        store.save(f"mail-{mail_id(number)}", state)


def school_trip(store):
    """The letter (with the trip) and the note about the form, answering the letter."""
    trip = proposal(30, "ausflug", kind="event", title=TRIP, target="Familie",
                    start=datetime(2026, 10, 15, 6, tzinfo=UTC), end=datetime(2026, 10, 15, 12, tzinfo=UTC),
                    evidence="Am Donnerstag, 15.10., fahren wir in den Tierpark.")
    form = proposal(31, "formular", title=FORM, due="2026-10-13",
                    evidence="Bitte das Anmeldeformular bis Dienstag, 13.10., zurückgeben.")
    mail(store, 30, TRIP, "Am Donnerstag, 15.10., fahren wir in den Tierpark.", "<30@schule.test>",
         proposals=[trip])
    mail(store, 31, "Re: " + TRIP, "Bitte das Anmeldeformular bis Dienstag, 13.10., zurückgeben.",
         "<31@schule.test>", "<30@schule.test>", [form], hours=2)
    return trip, form


@pytest.fixture
def site(web):
    web.site.clock = lambda: NOW
    school_trip(web.store)
    web.site.refresh_overview(force=True)
    return web


def page(web, path):
    response = web.browser.request("GET", path)
    assert response.status == 200, response.status
    return unescape(response.body.decode())


def form(web, path, index=0, **match):
    """The hidden fields of the index-th case form on *path* whose hidden fields match."""
    web.site.refresh_overview(force=True)
    html = web.browser.request("GET", path).body.decode()
    found = []
    for body in re.findall(r'<form method="post" action="' + case_site.ACTION + r'"[^>]*>(.*?)</form>', html, re.S):
        fields = {name: unescape(value) for name, value in
                  re.findall(r'<input type="hidden" name="([^"]+)" value="([^"]*)">', body)}
        if all(fields.get(name) == value for name, value in match.items()):
            found.append(fields)
    return found[index]


def post(web, fields, **values):
    return web.browser.request("POST", case_site.ACTION, {**fields, **values})


def accept(web):
    response = post(web, form(web, case_site.PATH, action="accept"))
    assert response.status == 303
    return response.headers["Location"]


def proposals(store):
    return {name: store.load(name) for name in store.names("proposal-")}


def section(html, heading):
    start = html.index(f"<h2>{heading}</h2>")
    return html[start:html.index("</section>", start)]


# --- acceptance ------------------------------------------------------------------------------------------------

def test_acceptance_letter_form_note_and_trip_make_one_case_with_one_deadline(site):
    before = proposals(site.store)
    overview = page(site, case_site.PATH)
    offered = section(overview, "Vorschläge zum Zusammenführen")
    assert TRIP in offered and "2 Mails, 1 Aufgaben, 1 Termine" in offered
    location = accept(site)
    assert re.fullmatch(r"/vorgaenge/[a-f0-9]{32}", location)
    shown = page(site, location)
    assert f"Nächste Frist</dt><dd>{FORM} – 13.10.2026" in shown
    assert f"Nächster Termin</dt><dd>{TRIP} – 15.10.2026, 08:00" in shown
    assert "Zuständigkeit</dt><dd>Du" in shown and "Offene Punkte</dt><dd>2" in shown
    members = section(shown, "Zugehörig")
    assert members.count('<span class="badge">Mail</span>') == 2
    assert FORM in members and TRIP in members and "Wartet auf Bestätigung" in members
    # Each member keeps its own decision: the case offers no confirmation of its own.
    assert 'action="/aktion"' not in shown
    assert "Gehört zum Vorgang" in page(site, f"/mail/{mail_id(31)}")
    # The deadline appears once in the week, naming its case; the case adds no row of its own.
    week = page(site, "/woche")
    assert week.count(FORM) == 1 and f"Vorgang: {TRIP}" in week
    # The reply is done (e.g. on another device): the trip stays, there is no open deadline left.
    state = follow_ups.load(site.store)
    state.done[follow_ups.item_key("task", mail_id(31), "formular")] = NOW
    follow_ups.save(site.store, state)
    site.site.refresh_overview(force=True)
    shown = page(site, location)
    assert "Nächste Frist</dt><dd>keine offene Frist" in shown and f"Nächster Termin</dt><dd>{TRIP}" in shown
    assert TRIP in section(shown, "Offene Punkte") and FORM not in section(shown, "Offene Punkte")
    assert "Wartet auf Bestätigung · erledigt" in section(shown, "Zugehörig")
    week = page(site, "/woche")
    assert FORM not in week and TRIP in week
    # Splitting the trip off deletes no entry, changes no proposal and plans no new reminder.
    settings = FollowUpSettings(enabled=True)
    planned = {trigger.reference for entry in follow_ups.plan(site.site.views.overview(), follow_ups.load(site.store),
                                                              settings, BERLIN) for trigger in entry.triggers}
    split = form(site, location, action="split")
    checkbox = re.search(r'name="(m\d+)" value="(event:[^"]+)"', page(site, location))
    response = post(site, split, **{checkbox.group(1): unescape(checkbox.group(2)), "title": "Tierpark"})
    assert response.status == 303
    moved = page(site, response.headers["Location"])
    trip_link = f"/vorschlag/{mail_id(30)}/ausflug"
    assert trip_link in section(moved, "Zugehörig") and FORM not in section(moved, "Zugehörig")
    assert trip_link not in section(page(site, location), "Zugehörig")
    assert proposals(site.store) == before and site.writer.created == 0
    site.site.refresh_overview(force=True)
    assert planned == {trigger.reference for entry in follow_ups.plan(
        site.site.views.overview(), follow_ups.load(site.store), settings, BERLIN) for trigger in entry.triggers}


# --- suggestions, changes and their checks ---------------------------------------------------------------------

def case_of(web, mail_number):
    return cases.case_of(cases.load(web.store), follow_ups.item_key("mail", mail_id(mail_number)))


def test_a_declined_suggestion_stays_away_until_its_conversation_changes(site):
    assert post(site, form(site, case_site.PATH, action="dismiss")).headers["Location"] == "/vorgaenge#vorschlaege"
    assert "Vorschläge zum Zusammenführen" not in page(site, case_site.PATH)
    mail(site.store, 32, "Re: " + TRIP, "Wir kommen gern mit.", "<32@schule.test>", "<31@schule.test>", hours=3)
    site.site.refresh_overview(force=True)
    assert "3 Mails, 1 Aufgaben, 1 Termine" in page(site, case_site.PATH)
    # A suggestion that changed meanwhile is not taken over.
    stale = form(site, case_site.PATH, action="accept")
    mail(site.store, 33, "Re: " + TRIP, "Noch eine Frage.", "<33@schule.test>", "<32@schule.test>", hours=4)
    site.site.refresh_overview(force=True)
    response = post(site, {**stale, "revision": str(cases.load(site.store).revision)})
    assert response.status == 409 and "Dieser Vorschlag gilt nicht mehr." in unescape(response.body.decode())


def test_a_change_from_another_device_and_a_repeated_form_change_nothing(site):
    fields = form(site, case_site.PATH, action="accept")
    location = accept(site)
    response = post(site, fields)
    assert response.status == 409 and "inzwischen geändert" in unescape(response.body.decode())
    rename = form(site, location, action="rename")
    assert post(site, rename, title="Tierpark 3a").status == 303
    revision = cases.load(site.store).revision
    assert post(site, rename, title="Wieder anders").headers["Location"] == case_site.PATH
    state = cases.load(site.store)
    assert state.revision == revision and next(iter(state.cases.values())).title == "Tierpark 3a"
    # A wrong revision on a case page shows the case again with the reason.
    response = post(site, {**form(site, location, action="rename"), "revision": "x"}, title="Neu")
    assert response.status == 409 and "Tierpark 3a" in unescape(response.body.decode())


def test_a_case_is_started_on_the_mail_page_and_mails_of_one_mailbox_are_added(site):
    mail(site.store, 40, "Elternsprechtag", "Termine für den Elternsprechtag.", "<40@schule.test>")
    mail(site.store, 41, "Hausaufgaben", "Neue Regeln.", "<41@schule.test>")
    mail(site.store, 42, "Fremd", "Anderes Postfach.", "<42@other.test>", account="1" * 24)
    fields = form(site, f"/mail/{mail_id(40)}", action="create")
    location = post(site, fields).headers["Location"]
    assert "Elternsprechtag" in page(site, location)
    shown = page(site, f"/mail/{mail_id(41)}")
    assert "Zu Vorgang hinzufügen" in shown and "Neuen Vorgang anlegen" in shown
    case_id = location.rsplit("/", 1)[1]
    assert post(site, form(site, f"/mail/{mail_id(41)}", action="add"), case=case_id).headers["Location"] == location
    assert section(page(site, location), "Zugehörig").count('<span class="badge">Mail</span>') == 2
    # Another mailbox is never joined; a mail of a case is not added twice.
    foreign = page(site, f"/mail/{mail_id(42)}")
    assert "Zu Vorgang hinzufügen" not in foreign
    response = post(site, form(site, f"/mail/{mail_id(42)}", action="create"), action="add", case=case_id)
    assert response.status == 409 and "nicht zuordnen" in unescape(response.body.decode())
    response = post(site, form(site, f"/mail/{mail_id(42)}", action="create"), mail=mail_id(41))
    assert response.status == 409 and "schon zu einem Vorgang" in unescape(response.body.decode())
    response = post(site, form(site, f"/mail/{mail_id(42)}", action="create"), mail="f" * 24)
    assert response.status == 409 and "nicht (mehr) vorhanden" in unescape(response.body.decode())
    assert cases.load(site.store).cases[case_id].account == ACCOUNT


def test_members_are_removed_cases_merged_and_dissolved_without_touching_anything(site):
    before = proposals(site.store)
    first = accept(site)
    mail(site.store, 40, "Elternsprechtag", "Termine.", "<40@schule.test>")
    second = post(site, form(site, f"/mail/{mail_id(40)}", action="create")).headers["Location"]
    merge = form(site, second, action="merge")
    assert post(site, merge, target=second.rsplit("/", 1)[1]).status == 409
    assert post(site, merge, target=first.rsplit("/", 1)[1]).headers["Location"] == first
    assert "Elternsprechtag" in page(site, first) and len(cases.load(site.store).cases) == 1
    remove = form(site, first, action="remove", member=follow_ups.item_key("mail", mail_id(40)))
    assert post(site, remove).headers["Location"] == first and "Elternsprechtag" not in page(site, first)
    response = post(site, {**form(site, first, action="remove"), "member": "mail:" + "f" * 24})
    assert response.status == 409 and "gehört nicht (mehr) zum Vorgang" in unescape(response.body.decode())
    for bad in ({"title": "  "}, {"action": "unbekannt"}):
        assert post(site, form(site, first, action="rename"), **bad).status == 409
    split = form(site, first, action="split")
    assert "nicht alle" in unescape(post(site, split).body.decode())
    keys = re.findall(r'name="(m\d+)" value="([^"]+)"', page(site, first))
    assert post(site, form(site, first, action="split"), **{name: unescape(key) for name, key in keys}).status == 409
    response = post(site, form(site, first, action="split"), **{keys[0][0]: unescape(keys[0][1])})
    assert re.search("(getrennt)", page(site, response.headers["Location"]))
    assert post(site, form(site, first, action="dissolve")).headers["Location"] == case_site.PATH
    assert post(site, {**form(site, response.headers["Location"], action="rename"), "case": "0" * 32}).status == 409
    for member in [*form_members(site, response.headers["Location"])]:
        post(site, form(site, response.headers["Location"], action="remove", member=member))
    assert cases.load(site.store).cases == {} and proposals(site.store) == before and site.writer.created == 0
    assert site.browser.request("GET", first).status == 404


def form_members(web, path):
    return [unescape(value) for value in re.findall(r'name="member" value="([^"]+)"', page(web, path))]


def test_limits_keep_the_number_of_cases_bounded(site, monkeypatch):
    location = accept(site)
    mail(site.store, 40, "Elternsprechtag", "Termine.", "<40@schule.test>")
    mail(site.store, 50, "Lesenacht", "Wir lesen.", "<50@schule.test>")
    mail(site.store, 51, "Re: Lesenacht", "Mit Schlafsack.", "<51@schule.test>", "<50@schule.test>", hours=1)
    monkeypatch.setattr(case_site, "MAX_CASES", 1)
    for response in (post(site, form(site, f"/mail/{mail_id(40)}", action="create")),
                     post(site, form(site, case_site.PATH, action="accept")),
                     post(site, form(site, location, action="split"),
                          **{name: unescape(value) for name, value in
                             re.findall(r'name="(m\d+)" value="([^"]+)"', page(site, location))[:1]})):
        assert response.status == 409 and "Zu viele Vorgänge" in unescape(response.body.decode())


def test_a_case_names_the_state_of_each_member_and_forgets_deleted_mails(site):
    trip, task = school_trip(site.store)
    location = accept(site)
    case_id = location.rsplit("/", 1)[1]
    state = cases.load(site.store)
    case = state.cases[case_id]
    other = proposal(31, "fremd", title="Kuchen backen", status="rejected", responsibility="other")
    merged = proposal(31, "doppelt", title="Doppelt", status="merged",
                      canonical_ref={"mail_id": mail_id(30), "proposal_id": "ausflug"})
    asked = proposal(31, "frage", title="Uhrzeit klären", responsibility="other",
                     open_questions=["Wann geht es los?", "Wer begleitet?"])
    for item in (other, merged, asked):
        site.store.save(f"proposal-{item.source_mail_id}-{item.id}", item.model_dump(mode="json"))
    cases.add(case, [CaseMember(kind=kind, mail_id=mail_id(31), proposal_id=pid, added_at=NOW)
                     for kind, pid in (("task", "fremd"), ("event", "doppelt"), ("task", "frage"),
                                       ("task", "weg"))], NOW)
    cases.add(case, [CaseMember(kind="mail", mail_id="e" * 24, added_at=NOW)], NOW)
    cases.save(site.store, state)
    follow = follow_ups.load(site.store)
    follow.mails[mail_id(30)] = follow_ups.MailFollowUp(mail_id=mail_id(30), title=TRIP, due="2026-10-12",
                                                        created_at=NOW)
    follow_ups.save(site.store, follow)
    shown = page(site, location)
    assert "Rückmeldung offen" in shown and "Frist: 12.10.2026" in shown
    assert f"Nächste Frist</dt><dd>{TRIP} – 12.10.2026" in shown
    assert "Verworfen" in shown and "2 offene Rückfragen" in shown and "Zuständig: Andere Person" in shown
    assert shown.count(f"/vorschlag/{mail_id(30)}/ausflug\"") == 2  # merged: shown once, as its target
    assert shown.count("nicht mehr vorhanden") >= 2
    assert "Zuständigkeit</dt><dd>Andere Person, Du" in shown
    # Retention deleted the mail of the form note: its members leave the case.
    assert cases.prune(site.store, cases.load(site.store), [mail_id(30)])
    assert {member.mail_id for member in cases.load(site.store).cases[case_id].members} == {mail_id(30)}
    assert not cases.prune(site.store, cases.load(site.store), [mail_id(30)])
    assert cases.prune(site.store, cases.load(site.store), []) and cases.load(site.store).cases == {}


def test_member_texts_and_damaged_states():
    base = dict(key="k", title="T", href="/x")
    assert status_text(MemberView(kind="mail", status="mail", **base)) == ""
    assert status_text(MemberView(kind="mail", status="mail", due=NOW, done=True, **base)) == "Rückmeldung erledigt"
    assert status_text(MemberView(kind="task", status="missing", **base)) == "nicht mehr vorhanden"
    line = member_line(MemberView(kind="task", status=ProposalStatus.CREATED.value, questions=1, **base), BERLIN)
    assert "1 offene Rückfrage" in line and "Angelegt" in line
    with use_locale(Locale.EN):
        assert "Created" in member_line(MemberView(kind="task", status="created", **base), BERLIN)


def test_damaged_mail_and_proposal_states_are_left_out(site):
    location = accept(site)
    site.store.save(f"mail-{mail_id(31)}", {"broken": True})
    site.store.save(f"proposal-{mail_id(30)}-ausflug", {"broken": True})
    shown = page(site, location)
    assert shown.count("nicht mehr vorhanden") >= 2
    assert site.site.cases.section(mail_id(31), "c") == ""


def test_customers_reach_cases_and_the_overview_links_them(site):
    assert customer_may("GET", "/vorgaenge") and customer_may("GET", "/vorgaenge/" + "a" * 32)
    assert customer_may("POST", "/vorgaenge/aktion") and not customer_may("POST", "/vorgaenge/" + "a" * 32)
    assert 'href="/vorgaenge"' in page(site, "/")


def test_the_week_names_the_case_of_an_overdue_deadline_and_a_mail_follow_up(site):
    accept(site)
    follow = follow_ups.load(site.store)
    follow.mails[mail_id(30)] = follow_ups.MailFollowUp(mail_id=mail_id(30), title=TRIP, due="2026-10-12",
                                                        created_at=NOW)
    follow_ups.save(site.store, follow)
    site.site.clock = lambda: NOW + timedelta(days=3)
    week = page(site, "/woche")
    assert week.count(f"Vorgang: {TRIP}") >= 2 and "fällig seit 13.10.2026 · Vorgang" in week


def test_only_active_proposals_of_the_mail_join_and_sent_messages_never(site):
    stale = proposal(30, "abgelehnt", title="Abgelehnt", status="rejected")
    foreign = proposal(31, "fremd", title="Fremd")
    save_mail(site.store, 60, SCHOOL, "Einzeln", [stale, foreign])
    state = cases.members_of_mail(site.store, cases._mail(site.store, mail_id(60)), NOW)
    assert [member.key for member in state] == [f"mail:{mail_id(60)}"]
    found = cases.suggestions(site.store, CaseState(), {
        "a": cases.Thread((f"sent-{'1' * 24}", mail_id(30), mail_id(31))),
        "b": cases.Thread((mail_id(30), mail_id(31))), "c": cases.Thread((mail_id(60), "f" * 24))}, NOW)
    assert [item.mail_ids for item in found] == [(mail_id(30), mail_id(31))]
    taken = CaseState(cases={"c" * 32: Case(id="c" * 32, title="T", account=ACCOUNT, created_at=NOW, updated_at=NOW,
                                            members=[CaseMember(kind="mail", mail_id=mail_id(30), added_at=NOW)])})
    assert cases.suggestions(site.store, taken, {"b": cases.Thread((mail_id(30), mail_id(31)))}, NOW) == []
    assert cases.titles(taken) == {f"mail:{mail_id(30)}": "T"}


def test_the_mail_page_names_its_case_in_english(site):
    accept(site)
    site.browser.cookies["mailhelp_lang"] = "en"
    shown = page(site, f"/mail/{mail_id(30)}")
    assert "Belongs to the case" in shown
    listing = page(site, case_site.PATH)
    assert "Current cases" in listing and "next deadline: Oct 13, 2026" in listing and "2 open items" in listing


def test_adding_known_members_changes_nothing_and_a_form_without_key_still_works(site):
    location = accept(site)
    state = cases.load(site.store)
    case = next(iter(state.cases.values()))
    stamp = case.updated_at
    assert cases.add(case, list(case.members), NOW + timedelta(days=1)) == 0 and case.updated_at == stamp
    fields = {name: value for name, value in form(site, location, action="rename").items() if name != "key"}
    assert post(site, fields, title="Ohne Schlüssel").status == 303
    assert cases.load(site.store).handled == state.handled

