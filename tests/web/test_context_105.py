"""10.5.2 (Planung 10.5, AP 30): personal context – confirmed names, aliases and relations.

Synthetic data only. Two institutions share the abbreviation "KGS"; the project of the mail tells them apart.
"""
from __future__ import annotations

import re
from datetime import UTC, datetime
from html import unescape

import pytest

from mailhelp.domain.cases import Case, CaseMember, CaseState
from mailhelp.domain.context import ContextEntry, ContextState
from mailhelp.domain.projects import Project, ProjectState
from mailhelp.i18n import Locale, use_locale
from mailhelp.review import cases, context, projects
from mailhelp.web.context_site import aliases
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import ACCOUNT, mail_id

NOW = datetime(2026, 10, 11, 9, 30, tzinfo=UTC)
NORTH, SOUTH = "a" * 32, "b" * 32
CASE_N, CASE_S = "c" * 32, "d" * 32
TASK = "formular"


def entry(number: int, name: str, *aliases_: str, project_id: str = "", released: bool = True,
          kind: str = "institution") -> ContextEntry:
    return ContextEntry(id=f"{number:032x}", kind=kind, name=name, aliases=list(aliases_), project_id=project_id,
                        released=released, created_at=NOW, updated_at=NOW)


def known(*entries: ContextEntry) -> tuple[context.Known, ...]:
    return context.released(ContextState(entries={item.id: item for item in entries})).known


TWO = (entry(1, "Kooperative Gesamtschule Nord", "KGS", project_id=NORTH),
       entry(2, "Kreisgeschäftsstelle Süd", "KGS", project_id=SOUTH))


# --- the rules ---------------------------------------------------------------------------------------------

def test_acceptance_two_institutions_with_one_abbreviation_are_told_apart_by_the_released_project():
    found = context.hints("Elternabend in der KGS am Montag", known(*TWO), NORTH)
    assert [(hint.alias, hint.entry.name if hint.entry else None) for hint in found] == [
        ("KGS", "Kooperative Gesamtschule Nord")]
    south = context.hints("Elternabend in der KGS am Montag", known(*TWO), SOUTH)
    assert south[0].entry is not None and south[0].entry.name == "Kreisgeschäftsstelle Süd"


def test_acceptance_without_a_unique_entry_the_card_asks():
    # A mail of no project: both entries belong to projects, so none is certain.
    found = context.hints("Elternabend in der KGS", known(*TWO), "")
    assert found[0].entry is None and [item.name for item in found[0].candidates] == [
        "Kooperative Gesamtschule Nord", "Kreisgeschäftsstelle Süd"]
    # Two entries for the whole instance: equally open.
    both = known(entry(1, "Kooperative Gesamtschule Nord", "KGS"), entry(2, "Kreisgeschäftsstelle Süd", "KGS"))
    assert context.hints("KGS", both, NORTH)[0].entry is None


def test_an_entry_of_the_project_comes_before_one_for_everywhere_and_another_project_never_acts():
    entries = known(entry(1, "Kooperative Gesamtschule Nord", "KGS", project_id=NORTH),
                    entry(2, "Kreisgeschäftsstelle", "KGS"))
    assert context.hints("KGS", entries, NORTH)[0].entry.name == "Kooperative Gesamtschule Nord"
    assert context.hints("KGS", entries, SOUTH)[0].entry.name == "Kreisgeschäftsstelle"
    assert context.hints("KGS", entries, "")[0].entry.name == "Kreisgeschäftsstelle"


def test_the_mail_s_explicit_words_win_and_context_adds_nothing():
    text = "Elternabend der KGS – Kreisgeschäftsstelle Süd, Raum 4"
    assert context.hints(text, known(*TWO), NORTH) == ()


def test_abbreviations_match_in_capitals_and_whole_words_and_names_in_any_case():
    entries = known(entry(1, "Ella Hartmann", "Ella", kind="person"), entry(2, "Kita Sonnenschein", "KiSo", "KITA"))
    assert context.hints("kgs, KGSX und die kita", known(*TWO), NORTH) == ()
    assert [hint.alias for hint in context.hints("ella bringt Kiso mit", entries, "")] == ["Ella", "KiSo"]


def test_only_released_entries_with_aliases_act_and_each_alias_counts_once():
    entries = known(entry(1, "Gesperrt", "GS", released=False), entry(2, "Ohne Alias"),
                    entry(3, "Hauptschule", "HS", "Haupt-Schule"))
    assert [item.name for item in entries] == ["Hauptschule"]
    assert len(context.hints("HS und HS und Haupt-Schule", entries, "")) == 2
    many = known(*(entry(number, f"Name {number}", f"A{number}") for number in range(1, 9)))
    assert len(context.hints(" ".join(f"A{number}" for number in range(1, 9)), many, "")) == context.MAX_HINTS


def test_archive_questions_are_asked_once_more_with_the_name_of_an_alias():
    entries = known(*TWO, entry(3, "Gesamtschule \\1 Nord", "GSN"))
    assert context.variants("Wann ist der Elternabend der KGS?", entries) == (
        ("Kooperative Gesamtschule Nord", "Wann ist der Elternabend der Kooperative Gesamtschule Nord?"),
        ("Kreisgeschäftsstelle Süd", "Wann ist der Elternabend der Kreisgeschäftsstelle Süd?"))
    # A name is used as written, never as a template.
    assert context.variants("GSN", entries) == (("Gesamtschule \\1 Nord", "Gesamtschule \\1 Nord"),)
    assert context.variants("Wann ist der Elternabend?", entries) == ()


@pytest.mark.parametrize(("raw", "expected", "problem"), [
    ("KGS, kgs ,  Gesamt  Schule,", ["KGS", "Gesamt Schule"], None),
    ("x" * 61, [], "höchstens 60 Zeichen"),
    (",".join(f"A{number}" for number in range(11)), [], "Höchstens 10 Aliase"),
])
def test_aliases_from_the_form(raw, expected, problem):
    found, message = aliases(raw)
    assert found == expected and (message is None if problem is None else problem in message)


@pytest.mark.parametrize("bad", [[" KGS"], ["KGS", "kgs"], [""], ["x" * 61]])
def test_stored_aliases_are_checked(bad):
    with pytest.raises(ValueError):
        entry(1, "Name", *bad)


# --- the pages ---------------------------------------------------------------------------------------------

def forms(web, path="/kontext") -> list[dict[str, str]]:
    web.site.refresh_overview()
    html = web.browser.request("GET", path).body.decode()
    found = []
    for target, body in re.findall(r'<form method="post" action="([^"]+)"[^>]*>(.*?)</form>', html, re.S):
        values = {name: unescape(value) for name, value in re.findall(r'<input[^>]*name="([^"]+)" value="([^"]*)"',
                                                                       body)}
        found.append({"_target": unescape(target), **values})
    return found


def act(web, _kind: str, _entry: str = "", **values: str):
    fields = next(form for form in forms(web) if form.get("action") == _kind and form.get("entry", "") == _entry)
    target = fields.pop("_target")
    return web.browser.request("POST", target, {**fields, **values})


def add(web, name: str, aliases_: str, scope: str = "", kind: str = "institution") -> str:
    before = set(context.load(web.store).entries)
    assert act(web, "add", art=kind, name=name, aliase=aliases_, bereich=scope, beziehung="").status == 303
    (entry_id,) = set(context.load(web.store).entries) - before
    assert act(web, "release", entry_id).status == 303
    return entry_id


def in_project(web, project_id: str = NORTH, case_id: str = CASE_N) -> None:
    member = CaseMember(kind="mail", mail_id=mail_id(1), added_at=NOW)
    cases.save(web.store, CaseState(cases={case_id: Case(id=case_id, title="Elternabend", account=ACCOUNT,
                                                         members=[member], created_at=NOW, updated_at=NOW)}))
    found = projects.load(web.store)
    found.projects = {pid: Project(id=pid, name=name, account=ACCOUNT, case_ids=[case_id] if pid == project_id
                                   else [], created_at=NOW, updated_at=NOW)
                      for pid, name in ((NORTH, "Umbau Nord"), (SOUTH, "Umzug Süd"))}
    projects.save(web.store, found)


def card(web) -> str:
    web.site.refresh_overview()
    return unescape(web.browser.request("GET", f"/vorschlag/{mail_id(1)}/{TASK}").body.decode())


def about_kgs(web) -> None:
    current = web.dialog.repository.load_current(mail_id(1), TASK)
    web.dialog.persist(current.model_copy(update={"evidence": "Bitte das Formular in der KGS abgeben."}))


def test_acceptance_the_released_project_context_tells_the_card_which_kgs_is_meant(web):
    about_kgs(web)
    in_project(web)
    north = add(web, "Kooperative Gesamtschule Nord", "KGS", NORTH)
    add(web, "Kreisgeschäftsstelle Süd", "KGS, Kreis-GS", SOUTH)
    shown = card(web)
    assert "„KGS“: Kooperative Gesamtschule Nord – aus deinem Kontextwissen" in shown
    assert "nicht eindeutig" not in shown
    page = unescape(web.browser.request("GET", "/kontext").body.decode())
    assert "Gilt nur im Projekt „Umbau Nord“" in page and "Für die Analyse freigegeben" in page
    assert re.search(r"Von dir angelegt am \d\d\.\d\d\.\d{4}", page)
    # Without a project for the mail no entry is certain: the card asks.
    cases.save(web.store, CaseState())
    shown = card(web)
    assert ("Wer oder was ist hier mit „KGS“ gemeint: Kooperative Gesamtschule Nord oder Kreisgeschäftsstelle Süd? "
            "Ordne die Mail einem Projekt zu oder grenze das Kontextwissen ein.") in shown
    assert "„KGS“ nicht eindeutig" in shown
    # Withheld, the entry no longer acts.
    in_project(web)
    assert act(web, "withhold", north).status == 303
    assert "Kooperative Gesamtschule Nord – aus deinem Kontextwissen" not in card(web)
    with use_locale(Locale.EN):
        assert context.hints("KGS", known(*TWO), NORTH)[0].entry is not None


def test_acceptance_a_deleted_alias_acts_neither_in_a_new_question_nor_through_a_stored_answer(web):
    from tests.scenarios.web_scenario import save_mail
    site = web.site.archive_questions
    site.today = lambda zone: NOW.date()
    save_mail(web.store, 80, "Schule <info@schule.test>", "Elternabend der Gesamtschule",
              [], text="Der Elternabend der Kooperativen Gesamtschule Nord ist am Montag.")
    web.store.archive_revision += 1
    entry_id = add(web, "Kooperative Gesamtschule Nord", "KGS")
    about_kgs(web)

    def ask(question: str) -> str:
        fields = web.form("/archivfragen", action="/archivfragen/fragen")
        assert web.browser.request("POST", "/archivfragen/fragen", {**fields, "frage": question}).status == 303
        return answers(web)

    def answers(web) -> str:
        return unescape(web.browser.request("GET", "/archivfragen").body.decode())
    shown = ask("Wann ist der Elternabend der KGS?")
    assert f'href="/mail/{mail_id(80)}"' in shown
    assert "Auch gesucht nach: Kooperative Gesamtschule Nord (aus deinem Kontextwissen)" in shown
    assert "„KGS“: Kooperative Gesamtschule Nord" in card(web)
    assert act(web, "drop-alias", entry_id, alias="KGS").status == 303
    # The stored answer used the alias: it is gone, and the card no longer names the school.
    shown = answers(web)
    assert f'href="/mail/{mail_id(80)}"' not in shown and "Auch gesucht nach" not in shown
    assert "aus deinem Kontextwissen" not in card(web)
    shown = ask("Wann ist der Elternabend der KGS?")
    # 10.5.3: the mail is still found by its meaning ("Elternabend"), but no longer through the alias.
    assert "Auch gesucht nach" not in shown and "nach Bedeutung gefunden" in shown
    page = unescape(web.browser.request("GET", "/kontext").body.decode())
    assert "Ohne Alias wirkt der Eintrag nicht." in page


def test_changes_check_the_revision_the_key_and_the_input(web):
    entry_id = add(web, "Grundschule am Park", "GaP")
    stale = next(form for form in forms(web) if form.get("action") == "delete")
    assert act(web, "change", entry_id, art="person", name="Frau Meier", aliase="Meier, Fr. Meier",
               beziehung="Klassenleitung der 2b", bereich="").status == 303
    entry = context.load(web.store).entries[entry_id]
    assert (entry.kind, entry.name, entry.aliases, entry.relation, entry.released) == (
        "person", "Frau Meier", ["Meier", "Fr. Meier"], "Klassenleitung der 2b", True)
    assert "Beziehung: Klassenleitung der 2b" in unescape(web.browser.request("GET", "/kontext").body.decode())
    # A form shown with an older revision changes nothing.
    target = stale.pop("_target")
    response = web.browser.request("POST", target, stale)
    assert response.status == 409 and "inzwischen geändert" in unescape(response.body.decode())
    assert entry_id in context.load(web.store).entries
    # The same submission twice changes once.
    fields = next(form for form in forms(web) if form.get("action") == "delete")
    target = fields.pop("_target")
    assert web.browser.request("POST", target, fields).status == 303
    revision = context.load(web.store).revision
    assert web.browser.request("POST", target, fields).status == 303
    assert context.load(web.store).revision == revision and context.load(web.store).entries == {}
    assert "Noch kein Kontextwissen." in web.browser.request("GET", "/kontext").body.decode()


@pytest.mark.parametrize(("values", "problem"), [
    ({"art": "pet"}, "Unbekannte Art."),
    ({"name": "  "}, "Bitte einen Namen angeben."),
    ({"aliase": "x" * 61}, "höchstens 60 Zeichen"),
    ({"bereich": "e" * 32}, "Dieses Projekt gibt es nicht (mehr)."),
])
def test_wrong_input_is_named_and_saves_nothing(web, values, problem):
    fields = {"art": "institution", "name": "Kita", "aliase": "KiSo", "bereich": "", **values}
    response = act(web, "add", **fields)
    assert response.status == 409 and problem in unescape(response.body.decode())
    assert context.load(web.store).entries == {}


def test_a_change_to_an_entry_also_checks_its_input_and_unknown_requests_are_refused(web):
    entry_id = add(web, "Kita Sonnenschein", "KiSo")
    response = act(web, "change", entry_id, art="institution", name="", aliase="", bereich="")
    assert response.status == 409 and "Bitte einen Namen angeben." in unescape(response.body.decode())
    for action, values, problem in (
            ("drop-alias", {"alias": "Anders"}, "Diesen Alias gibt es nicht (mehr)."),
            ("drop-alias", {"entry": "f" * 32}, "Diesen Eintrag gibt es nicht (mehr)."),
            ("delete", {"action": "fly"}, "Unbekannte Aktion.")):
        response = act(web, action, entry_id, **values)
        assert response.status == 409 and problem in unescape(response.body.decode())
    assert context.load(web.store).entries[entry_id].aliases == ["KiSo"]


def test_at_most_as_many_entries_as_allowed(web, monkeypatch):
    monkeypatch.setattr("mailhelp.web.context_site.MAX_ENTRIES", 1)
    add(web, "Kita Sonnenschein", "KiSo")
    response = act(web, "add", art="institution", name="Zweite", aliase="Z2", bereich="")
    assert response.status == 409 and "Zu viel Kontextwissen" in unescape(response.body.decode())


def test_a_dissolved_project_is_named_and_its_entries_act_nowhere(web):
    about_kgs(web)
    in_project(web)
    add(web, "Kooperative Gesamtschule Nord", "KGS", NORTH)
    found = projects.load(web.store)
    del found.projects[NORTH]
    projects.save(web.store, found)
    assert "Projekt aufgelöst – wirkt nicht mehr" in unescape(web.browser.request("GET", "/kontext").body.decode())
    assert "Kooperative Gesamtschule Nord – aus deinem Kontextwissen" not in card(web)


def test_the_page_in_english(web):
    add(web, "Kita Sonnenschein", "KiSo")
    web.browser.cookies["mailhelp_lang"] = "en"
    page = unescape(web.browser.request("GET", "/kontext").body.decode())
    assert "Context knowledge" in page and "Released for the analysis" in page and "Institution" in page


def test_a_change_without_a_key_is_saved_but_remembers_no_key(web):
    entry_id = add(web, "Kita Sonnenschein", "KiSo")
    handled = context.load(web.store).handled
    assert act(web, "withhold", entry_id, key="").status == 303
    state = context.load(web.store)
    assert not state.entries[entry_id].released and state.handled == handled
