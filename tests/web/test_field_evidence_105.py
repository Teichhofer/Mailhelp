"""10.5.0 (Planung 10.5, AP 29): how each recognized field of a proposal is backed by its mail.

Acceptance: a letter names the date, two different times and no place. The three fields get different notes with
the right passages. A correction changes only the affected notes. Once the source is withdrawn, no passage stays
visible. Synthetic data; no calendar or task service is contacted.
"""
from __future__ import annotations

import re
from datetime import UTC, date, datetime
from html import unescape
from zoneinfo import ZoneInfo

import pytest

from mailhelp.domain.conversation import ConversationSource
from mailhelp.domain.proposal_models import ConflictVariant, FieldConflict, KnownTemporalFacts
from mailhelp.domain.temporal import TemporalFact
from mailhelp.review import field_evidence
from mailhelp.review.editing import ProposalEditPatch, edit_proposal
from mailhelp.review.field_evidence import UNREADABLE, FieldEvidence, evidence, text_facts
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import mail_id, proposal, save_mail

BERLIN = ZoneInfo("Europe/Berlin")
SCHOOL = "Klassenleitung 2b <klasse2b@schule.test>"
LETTER = ("Liebe Eltern,\n\nder Laternenumzug findet am Freitag, 6.11.2026, statt. Wir treffen uns um 17 Uhr.\n"
          "Achtung: Treffpunkt ist erst um 17:30 Uhr am Schultor.\n\nViele Grüße")


def lantern(**fields):
    return proposal(80, "umzug", kind="event", title="Laternenumzug", target="Familie",
                    start="2026-11-06T17:00:00+01:00", end="2026-11-06T18:30:00+01:00",
                    evidence="Wir treffen uns um 17 Uhr.", **fields)


def store_proposal(store, item):
    for name in (f"proposal-{item.source_mail_id}-{item.id}", f"proposal-{item.source_mail_id}-{item.id}-v{item.version}"):
        store.save(name, item.model_dump(mode="json"))


@pytest.fixture
def letter(web):
    save_mail(web.store, 80, SCHOOL, "Laternenumzug", [lantern()], text=LETTER)
    web.site.refresh_overview(force=True)
    return web


def card(web):
    response = web.browser.request("GET", f"/vorschlag/{mail_id(80)}/umzug")
    assert response.status == 200
    return response.body.decode()


def rows(html):
    """Field -> (state class, shown state text, passages) of the evidence block."""
    block = re.search(r'<div class="field-evidence">(.*?)</ul></div>', html, re.S).group(1)
    found = {}
    for state, body in re.findall(r'<li class="evidence-([a-z]+)">(.*?)</li>', block, re.S):
        name = unescape(re.search(r'<span class="evidence-field">([^<]+):</span>', body).group(1))
        text = unescape(re.sub(r"<details.*?</details>|<[^>]+>", "", body, flags=re.S)).split(":", 1)[1].strip()
        found[name] = (state, text, [unescape(item) for item in re.findall(r"<blockquote>(.*?)</blockquote>", body)])
    return found


# --- acceptance ------------------------------------------------------------------------------------------------

def test_acceptance_date_two_times_and_no_place_get_their_own_notes_and_passages(letter):
    html = card(letter)
    shown = rows(html)
    assert list(shown) == ["Datum", "Uhrzeit", "Ort"]
    state, text, passages = shown["Datum"]
    assert (state, text) == ("explicit", "✓ ausdrücklich genannt") and "6.11.2026" in passages[0]
    state, text, passages = shown["Uhrzeit"]
    assert (state, text) == ("conflict", "⚠ widersprüchlich") and len(passages) == 2
    assert "um 17 Uhr" in passages[0] and "17:30 Uhr am Schultor" in passages[1]
    assert shown["Ort"] == ("missing", "– nicht genannt", [])
    # A closed card says it, too – in words beside the symbol; and nowhere an unchecked percentage.
    assert "⚠ Uhrzeit widersprüchlich" in unescape(html) and "2 Textstellen zeigen" in unescape(html)
    assert "%" not in re.search(r'<article class="card.*?</article>', html, re.S).group(0)

    # The user settles the time: only the time note changes, the date and the missing place stay.
    edited = edit_proposal(lantern(), ProposalEditPatch(start="2026-11-06T17:30", end="2026-11-06T19:00"),
                           "Europe/Berlin", {"Familie"})
    assert "start" in edited.protected_fields
    store_proposal(letter.store, edited)
    letter.site.refresh_overview(force=True)
    after = rows(card(letter))
    assert after["Datum"] == shown["Datum"] and after["Ort"] == shown["Ort"]
    assert after["Uhrzeit"] == ("user", "✎ von dir eingetragen", [])

    # The source is withdrawn: the text of the mail is gone – the states stay, no passage does.
    state = letter.store.load(f"mail-{mail_id(80)}")
    state["mail"]["text"] = None
    letter.store.save(f"mail-{mail_id(80)}", state)
    letter.site.refresh_overview(force=True)
    html = card(letter)
    gone = rows(html)
    # The edit set the whole start; without the text to back the date, it counts as the user's, too.
    assert gone["Datum"] == ("user", "✎ von dir eingetragen", []) and gone["Uhrzeit"][0] == "user"
    assert gone["Ort"] == ("missing", "– nicht genannt", [])
    assert "<blockquote>" not in re.search(r'<div class="field-evidence">.*?</ul></div>', html, re.S).group(0)


def test_a_passage_of_a_sent_message_that_is_no_longer_released_is_not_shown(letter):
    source = ConversationSource(kind="sent", source="sent-1", speaker="self", version="a" * 16,
                                sent_at=datetime(2026, 11, 1, 9, tzinfo=UTC))
    store_proposal(letter.store, lantern(conversation_source=source.model_dump(mode="json")))
    letter.site.refresh_overview(force=True)
    assert rows(card(letter))["Datum"][2]
    letter.site.views.sent_available = lambda name: False
    letter.site.refresh_overview(force=True)
    shown = rows(card(letter))
    assert shown["Datum"] == ("explicit", "✓ ausdrücklich genannt", []) and shown["Uhrzeit"][2] == []


def test_the_overview_and_english_show_the_evidence_too(letter):
    overview = unescape(letter.browser.request("GET", "/").body.decode())
    assert "Beleglage" in overview and "⚠ Uhrzeit widersprüchlich" in overview
    letter.browser.cookies["mailhelp_lang"] = "en"
    english = unescape(card(letter))
    assert "Evidence" in english and "⚠ Time contradictory" in english and "Show 2 passages" in english
    assert "✓ stated explicitly" in english and "– not stated" in english and "Show passage" in english


# --- the rules -------------------------------------------------------------------------------------------------

def states(item, text, *others):
    return [(entry.field, entry.state) for entry in evidence(item, text_facts(text, [item, *others]), BERLIN)]


@pytest.mark.parametrize(("text", "found"), [
    ("am 6.11. und am 06.11.2026", [(11, 6)]),
    ("am 2026-11-06", [(11, 6)]),
    ("am 6. November", [(11, 6)]), ("on 6 November", [(11, 6)]), ("on November 6th", [(11, 6)]),
    ("am 6. Nov. ab", [(11, 6)]), ("on Nov 6", [(11, 6)]),
    # No date: impossible values, versions, amounts.
    ("am 32.13.", []), ("Version 1.2.3", []), ("3.5 Stunden", []),
])
def test_dates_in_the_text(text, found):
    assert [mention.value for mention in text_facts(text, []).mentions if mention.kind == "date"] == found


@pytest.mark.parametrize(("text", "found"), [
    ("um 9:05", [(9, 5)]), ("um 17 Uhr", [(17, 0)]), ("um 17.30 Uhr", [(17, 30)]),
    ("at 5 pm", [(17, 0)]), ("at 12 a.m.", [(0, 0)]), ("at 9:15am", [(9, 15)]),
    ("von 14 bis 18 Uhr", [(18, 0), (14, 0)]), ("9–12 Uhr", [(12, 0), (9, 0)]),
    # No time: a date, a bare number, an amount.
    ("am 15.10.", []), ("Raum 12", []), ("12.50 Euro", []),
])
def test_times_in_the_text(text, found):
    assert [mention.value for mention in text_facts(text, []).mentions if mention.kind == "time"] == found


def test_texts_and_mentions_are_bounded_and_passages_are_short():
    many = " ".join(f"{hour % 24}:{minute:02d}" for hour in range(10) for minute in range(0, 60, 10))
    assert len(text_facts(many, []).mentions) == field_evidence.MAX_MENTIONS
    assert text_facts("x" * field_evidence.MAX_TEXT + " am 6.11.", []).mentions == ()
    passage = text_facts("a" * 200 + " am 6.11. " + "b" * 200, []).mentions[0].snippet
    assert passage.startswith("…") and passage.endswith("…") and len(passage) < 130
    assert text_facts("am 6.11.", []).mentions[0].snippet == "am 6.11."
    assert text_facts(None, []) is UNREADABLE and text_facts("", []) is UNREADABLE


def test_events_explicit_derived_and_conflicting():
    place = lantern(location="Aula der Schule")
    assert states(place, "Am 6.11.2026 um 17 Uhr in der Aula  der Schule.") == [
        ("date", "explicit"), ("time", "explicit"), ("location", "explicit")]
    # Not literally in the text: derived; the analysed expression is shown as its passage.
    relative = lantern(location="Turnhalle", temporal_fact=TemporalFact(
        raw_text="nächsten Freitag", normalized_date=date(2026, 11, 6), year_source="mail_context",
        status="resolved"))
    found = evidence(relative, text_facts("Treffen am nächsten Freitag.", [relative]), BERLIN)
    assert [(item.field, item.state) for item in found] == [("date", "derived"), ("time", "derived"),
                                                            ("location", "derived")]
    assert found[0].snippets == ("Treffen am nächsten Freitag.",) and found[1].snippets == ("Treffen am nächsten Freitag.",)
    assert evidence(lantern(), text_facts("Ohne Angaben.", []), BERLIN)[0].snippets == ()
    # The end of the event and the time of another proposal of the mail are no contradiction.
    other = proposal(80, "basteln", kind="event", title="Basteln", target="Familie",
                     start="2026-11-04T15:00:00+01:00", end="2026-11-04T16:00:00+01:00")
    assert states(lantern(), "Umzug am 6.11. von 17:00 bis 18:30 Uhr, Basteln am 4.11. um 15 Uhr.", other)[1] == (
        "time", "explicit")
    # Another time in the text, even when the own one is missing, is a contradiction.
    assert states(lantern(), "Am 6.11. um 18 Uhr.")[1] == ("time", "conflict")


def test_merged_sources_that_disagree_are_conflicts():
    variants = [ConflictVariant(id="a", text="Aula", origin="source"), ConflictVariant(id="b", text="Halle",
                                                                                        origin="source")]
    times = [ConflictVariant(id="a", start=datetime(2026, 11, 6, 16, tzinfo=UTC), origin="source"),
             ConflictVariant(id="b", start=datetime(2026, 11, 6, 17, tzinfo=UTC), origin="source")]
    item = lantern(location="Aula", open_questions=["Wo?", "Wann?"], field_conflicts=[
        FieldConflict(id="location-1", field="location", variants=variants, question="Wo?").model_dump(mode="json"),
        FieldConflict(id="interval-1", field="interval", variants=times, question="Wann?").model_dump(mode="json")])
    assert states(item, "Am 6.11. um 17 Uhr in der Aula.") == [
        ("date", "conflict"), ("time", "conflict"), ("location", "conflict")]
    assert states(item.model_copy(update={"location": "Halle"}), "Am 6.11. um 17 Uhr.")[2] == ("location", "conflict")
    task = proposal(81, "abgabe", title="Abgabe", due="2026-11-06", open_questions=["Bis wann?"],
                    field_conflicts=[FieldConflict(
        id="due-1", field="due", question="Bis wann?", variants=[
            ConflictVariant(id="a", due=date(2026, 11, 6), origin="source"),
            ConflictVariant(id="b", due=date(2026, 11, 9), origin="source")]).model_dump(mode="json")])
    assert states(task, "Bitte bis 6.11. abgeben.") == [("due", "conflict")]


def test_user_values_missing_values_and_unreadable_sources():
    user = lantern(location="Schultor", protected_fields=["start", "location"])
    # Backed by the text, a value the user kept counts as stated; otherwise it is the user's.
    assert states(user, "Am 6.11. um 17 Uhr am Schultor.") == [
        ("date", "explicit"), ("time", "explicit"), ("location", "explicit")]
    assert states(user, "Ohne Angaben.") == [("date", "user"), ("time", "user"), ("location", "user")]
    assert states(user, None) == [("date", "user"), ("time", "user"), ("location", "user")]
    assert states(lantern(location="Aula"), None) == [("date", "unreadable"), ("time", "unreadable"),
                                                      ("location", "unreadable")]
    empty = proposal(80, "offen", kind="event", title="Offen", target="Familie", open_questions=["Wann?"])
    assert states(empty, "Bald.") == [("date", "missing"), ("time", "missing"), ("location", "missing")]
    # An incomplete interval: the known day, and the known clock without a day.
    day = proposal(80, "tag", kind="event", title="Tag", target="Familie", open_questions=["Wann?"],
                   known_temporal_facts=KnownTemporalFacts(date=date(2026, 11, 6)).model_dump(mode="json"))
    assert states(day, "Am 6.11.") == [("date", "explicit"), ("time", "missing"), ("location", "missing")]
    clock = proposal(80, "uhr", kind="event", title="Uhr", target="Familie", open_questions=["Wann?"],
                     known_temporal_facts={"start_time": "17:00:00"})
    assert states(clock, "Um 17 Uhr.") == [("date", "missing"), ("time", "explicit"), ("location", "missing")]
    begun = proposal(80, "beginn", kind="event", title="Beginn", target="Familie", open_questions=["Wann?"],
                     known_temporal_facts={"start": "2026-11-06T17:00:00+01:00"})
    assert states(begun, "Am 6.11. um 17 Uhr.")[:2] == [("date", "explicit"), ("time", "explicit")]
    # An all-day event has no time to back.
    whole = proposal(80, "ganz", kind="event", title="Ganz", target="Familie", start="2026-11-06",
                     end="2026-11-07", all_day=True)
    assert states(whole, "Am 6.11.") == [("date", "explicit"), ("location", "missing")]
    task = proposal(81, "abgabe", title="Abgabe", due="2026-11-06")
    assert states(task, "Bitte bis 6. November abgeben.") == [("due", "explicit")]
    assert states(task.model_copy(update={"due": None}), "x") == [("due", "missing")]
    assert states(task.model_copy(update={"protected_fields": ["due"]}), "Bitte bald.") == [("due", "user")]


def test_places_in_parts_and_phrases_too_short_to_search():
    split = lantern(location="Grundschule am Park, Raum 12")
    facts = text_facts("Um 17 Uhr in Raum 12 der Grundschule am Park.", [split])
    assert "grundschule am park, raum 12" in facts.phrases
    assert evidence(split, facts, BERLIN)[2] == FieldEvidence(
        "location", "explicit", ("Um 17 Uhr in Raum 12 der Grundschule am Park.",))
    # One part missing: not stated literally.
    assert text_facts("In der Grundschule am Park.", [split]).phrases == {}
    assert text_facts("Am Park.", [lantern(location="Am Park")]).phrases == {"am park": "Am Park."}
    # Too short to search, and the same phrase twice.
    assert text_facts("Im Ab.", [lantern(location="Ab"), lantern(location="Ab")]).phrases == {}
    twice = text_facts("In der Aula.", [lantern(location="Aula"), lantern(location="aula")])
    assert list(twice.phrases) == ["aula"]


def test_a_withdrawn_source_keeps_the_state_without_passages():
    found = evidence(lantern(), text_facts(LETTER, [lantern()]), BERLIN, shown=False)
    assert [item.state for item in found] == ["explicit", "conflict", "missing"]
    assert all(item.snippets == () for item in found)


def test_a_card_without_evidence_shows_no_block(letter):
    from dataclasses import replace

    from mailhelp.web.review_pages import proposal_card

    view = next(item for item in letter.site.views.overview().open if item.proposal_id == "umzug")
    assert 'class="field-evidence"' in proposal_card(view)
    assert 'class="field-evidence"' not in proposal_card(replace(view, field_evidence=()))


# --- 10.5.6: false contradictions found by a real model run ------------------------------------------------------

@pytest.mark.parametrize(("text", "found"), [
    # A time stamp with seconds (a forwarded header) is no time of day.
    ("Datum: Mon, 2 Nov 2026 08:00:00 +0100", []),
    # A time the text replaces is no second value.
    ("beginnt erst um 10:30 Uhr statt um 09:30 Uhr", [(10, 30)]), ("at 5 pm instead of 4 pm", [(17, 0)]),
    ("nicht mehr ab 9:00", []),
])
def test_time_stamps_and_replaced_times_are_no_times_of_day(text, found):
    assert [mention.value for mention in text_facts(text, []).mentions if mention.kind == "time"] == found


def test_the_ranges_of_the_text_and_their_ends():
    assert text_facts("15:00-16:30 Uhr: Fr. Kranz, 16:30-18:00 Uhr: Hr. Muster", []).ranges == {
        (15, 0): frozenset({(16, 30)}), (16, 30): frozenset({(18, 0)})}
    assert text_facts("von 14 bis 18 Uhr, from 9 to 12", []).ranges == {(14, 0): frozenset({(18, 0)}),
                                                                       (9, 0): frozenset({(12, 0)})}
    assert text_facts("Am 6.11. - 8.11. und 2026-09-30", []).ranges == {}


def test_regression_the_end_of_a_range_is_no_contradiction_of_an_event_without_a_date():
    # 11_recurring: "jeden Montag von 13:00 bis 14:00 Uhr"; the weekly event has no date, so no end either.
    weekly = proposal(80, "woche", kind="event", title="IT-Sprechstunde", target="Familie", open_questions=["Wann?"],
                      known_temporal_facts={"start_time": "13:00:00"})
    assert states(weekly, "Ab sofort jeden Montag von 13:00 bis 14:00 Uhr im Raum 0.12.")[1] == ("time", "explicit")
    # The range of another person still contradicts (the roster of K06 stays a documented limit).
    assert states(lantern(), "Am 6.11.: 15:00-16:30 Uhr Fr. Kranz, 17:00-18:30 Uhr Hr. Muster.")[1] == (
        "time", "conflict")


def test_regression_a_forwarded_header_and_a_replaced_time_are_no_contradiction():
    # 33_forwarded_invitation_please_add and 36_change_later_start.
    forwarded = "Bitte eintragen.\n\nDatum: Mon, 2 Nov 2026 08:00:00 +0100\nDer Umzug ist am 6.11. um 17 Uhr."
    assert states(lantern(), forwarded)[1] == ("time", "explicit")
    assert states(lantern(), "Der Umzug am 6.11. beginnt erst um 17 Uhr statt um 16:30 Uhr.")[1] == (
        "time", "explicit")
