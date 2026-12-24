"""10.5.5: joint acceptance of 10.5 – a mixed German and English sample, before and after the new rules.

The same sample is evaluated twice: with the rules of 10.4 (steps only from list items, no context, word search
alone) and with those of 10.5 (steps from running text, released context, search by meaning, corrections per
field). Counted are hits, wrong assignments, steps without backing in their source and corrections per field.
Synthetic data only; no model is asked – an improvement with a real model is not claimed here.
"""
from __future__ import annotations

import re
from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

from mailhelp.domain.context import ContextEntry, ContextState
from mailhelp.proposals import task_steps
from mailhelp.review import archive_answers as answers
from mailhelp.review import context, field_corrections, meaning
from mailhelp.review.search import fold
from tests.scenarios.web_scenario import proposal

BERLIN = ZoneInfo("Europe/Berlin")
NOW = datetime(2026, 11, 2, 9, tzinfo=UTC)
NORTH, SOUTH = "a" * 32, "b" * 32

# (key, language, task description, project of the mail)
TASKS = (
    ("formular", "de", "Bitte das Formular ausfüllen, unterschreiben lassen und bis Freitag in der KGS abgeben.",
     NORTH),
    ("form", "en", "Please fill in the form, sign it and then return it by Friday.", ""),
    ("einfach", "de", "Bitte das Formular bis Freitag abgeben.", ""),
    ("liste", "en", "Before the trip:\n- Book the coach\n- Pay the fee", ""),
    ("elternabend", "de", "Elternabend der KGS am Donnerstag vorbereiten.", ""),
    ("anmeldung", "de", "Anmeldung bis Montag zurückgeben.", SOUTH),
)
# Mails of the archive and the questions with the mail each must find.
MAILS = (
    ("ausflug", "Klasse 3a", "Am Dienstag geht die 3a auf einen Ausflug in den Tierpark."),
    ("evening", "Parents' evening", "The parent teacher meeting takes place on Thursday at 7 pm."),
    ("rechnung", "Rechnung", "Anbei die Rechnung für die Wartung Ihrer Heizung."),
    ("konzert", "Sonntag", "Das Konzert am Sonntag fällt aus."),
    ("kgs", "Elternabend", "Der Elternabend der Kooperativen Gesamtschule Nord ist am Donnerstag."),
)
QUESTIONS = (
    ("Wann ist die Exkursion?", "ausflug"),
    ("Wann ist der Elternabend?", "evening"),
    ("Where is the invoice for the boiler?", "rechnung"),
    ("Was the concert cancelled?", "konzert"),
    ("Wann ist der Elternabend der KGS?", "kgs"),
    ("Wann ist der Elternabend der Kooperativen Gesamtschule Nord?", "kgs"),
)
CONTEXT = ContextState(entries={item.id: item for item in (
    ContextEntry(id="1" * 32, kind="institution", name="Kooperative Gesamtschule Nord", aliases=["KGS"],
                 project_id=NORTH, released=True, created_at=NOW, updated_at=NOW),
    ContextEntry(id="2" * 32, kind="institution", name="Kreisgeschäftsstelle Süd", aliases=["KGS"],
                 project_id=SOUTH, released=True, created_at=NOW, updated_at=NOW))})
EXPECTED = {"formular": "Kooperative Gesamtschule Nord"}
_ITEM = re.compile(r"^\s*(?:[-*•]|\d{1,2}[.)])\s+(\S.*)$")


def old_steps(description: str) -> list[tuple[str, str]]:
    """10.4: the list items of the description, from two on (``task_steps_site.suggested`` before 10.5.1)."""
    items = [(found.group(1).strip(), line.strip()) for line in description.splitlines()
             if (found := _ITEM.match(line))]
    return items if len(items) >= 2 else []


def new_steps(description: str) -> list[tuple[str, str]]:
    return [(step.title, step.source) for step in task_steps.derive(description).steps]


def unbacked(steps: list[tuple[str, str]]) -> int:
    """Steps whose words are not in their source."""
    return sum(1 for title, source in steps if fold(title) not in fold(source))


def item(number: int, subject: str, text: str) -> dict:
    received = NOW - timedelta(days=number)
    meta = [("Betreff", subject), ("Zusammenfassung", "")]
    return {"id": f"{number:024x}", "subject": subject, "summary": "", "received": received.isoformat(),
            "updated": received.isoformat(), "fields": [*meta, ("Mailtext", text)],
            "meta_folded": " ".join(fold(value) for _, value in meta), "content_folded": fold(text)}


ARCHIVE = {entry["id"]: entry for entry in (item(number, subject, text)
                                             for number, (_key, subject, text) in enumerate(MAILS, 1))}
KEYS = {f"{number:024x}": key for number, (key, *_rest) in enumerate(MAILS, 1)}
SPAN = answers.Period(date(2026, 1, 1), date(2026, 12, 31), False)


def search(question: str, *, new: bool) -> list[str]:
    known = context.released(CONTEXT).known if new else ()
    found: list[str] = []
    for text in (question, *(variant for _name, variant in context.variants(question, known))):
        found += [hit.mail_id for hit in answers.mail_hits(ARCHIVE, answers.words(text), SPAN, set(found), BERLIN)]
    if new:
        found += [hit.mail_id for hit in meaning.Index().search(question, ARCHIVE, set(found))]
    return [KEYS[mail] for mail in found[:5]]


def evaluate(*, new: bool) -> dict[str, object]:
    steps = {key: (new_steps if new else old_steps)(text) for key, _language, text, _project in TASKS}
    known = context.released(CONTEXT).known if new else ()
    hints = {key: context.hints(text, known, project) for key, _language, text, project in TASKS}
    assigned = {key: found[0].entry.name for key, found in hints.items() if found and found[0].entry is not None}
    return {
        "steps": {key: len(found) for key, found in steps.items()},
        "unbacked": sum(unbacked(found) for found in steps.values()),
        "assigned": assigned,
        "wrong": sum(1 for key, name in assigned.items() if EXPECTED.get(key) != name),
        "asked": sorted(key for key, found in hints.items() if found and found[0].entry is None),
        "hits": sum(1 for question, wanted in QUESTIONS if wanted in search(question, new=new)),
        # Further mails shown as evidence besides the one the question is about.
        "extra": sum(len([key for key in search(question, new=new) if key != wanted]) for question, wanted in QUESTIONS),
    }


def test_joint_acceptance_the_sample_before_and_after_the_new_rules():
    before, after = evaluate(new=False), evaluate(new=True)
    assert before == {"steps": {"formular": 0, "form": 0, "einfach": 0, "liste": 2, "elternabend": 0,
                                "anmeldung": 0},
                      "unbacked": 0, "assigned": {}, "wrong": 0, "asked": [], "hits": 1, "extra": 1}
    assert after == {"steps": {"formular": 3, "form": 3, "einfach": 0, "liste": 2, "elternabend": 0,
                               "anmeldung": 0},
                     "unbacked": 0, "assigned": {"formular": "Kooperative Gesamtschule Nord"}, "wrong": 0,
                     "asked": ["elternabend"], "hits": 6, "extra": 2}


def test_joint_acceptance_corrections_per_field_on_the_sample():
    def event(day: int, **fields):
        return proposal(1, "p", **{"kind": "event", "title": "Elternabend", "target": "Familie",
                                   "status": "created", "location": "Aula",
                                   "start": datetime(2026, 11, day, 19, tzinfo=BERLIN).isoformat(),
                                   "end": datetime(2026, 11, day, 20, tzinfo=BERLIN).isoformat(), **fields})
    pairs = [(event(5), event(5)), (event(5), event(6, protected_fields=["start"])),
             (event(5), event(12)),  # moved later by another mail: new facts
             (event(5, location="aula"), event(5, location="Aula", protected_fields=["location"]))]
    records = [field_corrections.Record(field, "event", outcome, "2026-11", "")
               for first, decided in pairs for field, outcome in field_corrections.compare(first, decided,
                                                                                           BERLIN).items()]
    rates = {rate.field: (rate.corrected, rate.comparable, rate.percent, rate.new_facts, rate.format_only)
             for rate in field_corrections.rates(records)}
    assert rates == {"date": (1, 3, 33, 1, 0), "time": (0, 4, 0, 0, 0), "location": (0, 4, 0, 0, 1),
                     "title": (0, 4, 0, 0, 0)}
