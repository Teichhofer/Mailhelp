"""10.7.3 (Planung 10.7, AP 51): ranks of the search – typing errors, identifiers and addresses."""
from __future__ import annotations

import pytest

from mailhelp.review import meaning
from mailhelp.review.ranking import Document, Rank, Search, distance, words
from mailhelp.review.search import SEPARATOR, fold


def rank(query, title, short="", text=""):
    found = Search(query).rank(Document(fold(title), SEPARATOR.join((fold(title), fold(short))), fold(text)))
    return None if found is None else found[0]


@pytest.mark.parametrize(("left", "right", "limit", "expected"), [
    ("elternabned", "elternabend", 2, 1), ("rechnug", "rechnung", 1, 1), ("rechnungg", "rechnung", 1, 1),
    ("rachnung", "rechnung", 1, 1), ("rachnunk", "rechnung", 1, 2), ("abc", "abcdef", 2, 3), ("haus", "maus", 1, 1),
    ("gleich", "gleich", 1, 0), ("abcd", "wxyz", 1, 2), ("listen", "silent", 1, 2)])
def test_a_typing_error_counts_once_and_the_rest_is_not_worked_out(left, right, limit, expected):
    assert distance(left, right, limit) == distance(right, left, limit) == expected


def test_the_ranks_follow_from_exact_to_similar():
    assert rank("Elternabend", "Elternabend") == Rank.EXACT
    assert rank('"Elternabend"', "Elternabend") == Rank.EXACT
    assert rank("Elternabend", "Elternabend Klasse 4b") == rank("abend", "Elternabend") == Rank.TITLE
    assert rank("Elternabend", "Einladung", "zum Elternabend") == rank("Aula", "Einladung", text="Aula") == Rank.TEXT
    assert rank("Elternabned", "Elternabend") == rank("Elternabned Klasse", "Elternabend Klasse") == Rank.SIMILAR
    assert rank("Elternabned", "Einladung", "Elternabend") == Rank.SIMILAR
    assert rank("Elternabned", "Einladung", text="Elternabend") is None  # the long text is searched as typed
    assert rank("Elternabned Zahnarzt", "Elternabend") is None and rank("Fahrrad", "Elternabend") is None


def test_within_a_rank_whole_words_and_fewer_errors_come_first():
    def place(query, title, short=""):
        return Search(query).rank(Document(fold(title), SEPARATOR.join((fold(title), fold(short)))))
    assert place("Vertrag", "Vertrag Strom") < place("Vertrag", "Mietvertrag Wohnung")
    assert place("Elternabned", "Elternabend neu") < place("Elternabnedt", "Elternabend neu")
    assert place("Elternabned", "Elternabend neu") < place("Elternabned", "Neu", "Elternabend")


@pytest.mark.parametrize("query", ["V-2026-118", "118", "2026-118"])
def test_similar_numbers_stay_apart(query):
    assert rank(query, "Vertrag V-2026-118") in {Rank.EXACT, Rank.TITLE}
    for other in ("Vertrag V-2026-119", "Vertrag V-2026-1187", "Vertrag V-2026-181"):
        assert rank(query, other) is None, other


def test_an_identifier_is_exact_wherever_it_stands_alone():
    assert rank("V-2026-118", "Vertrag", text="Ihre Nummer (V-2026-118).") == Rank.EXACT
    assert rank("V-2026-118", "Vertrag V-2026-118/2") == Rank.TITLE
    assert rank("Vertrag V-2026-118", "Vertrag", "Nummer V-2026-118") == Rank.TEXT  # several words: no identifier


def test_addresses_match_as_a_whole_or_by_their_domain():
    assert rank("anna@schule.test", "Brief", "anna@schule.test") == Rank.EXACT
    assert rank("@schule.test", "Brief", "anna@schule.test") == Rank.TEXT
    for other in ("hanna@schule.test", "anna@schule.testen", "anna@schule.test.example", "anna@schula.test"):
        assert rank("anna@schule.test", "Brief", other) is None, other
    assert rank("anna@schule.test", "Brief", "Schreib an anna@schule.test. Danke") == Rank.EXACT


def test_short_words_phrases_and_numbers_have_no_similar_spelling():
    assert rank("Rta", "Rat") is None and rank('"gelber Zettle"', "gelber Zettel") is None
    assert rank("Haus", "Aus") is None and rank("Haus", "Maus") == Rank.SIMILAR
    assert rank("a4b5c6d7", "a4b5c6d8") is None


def test_the_shown_words_are_spelled_as_in_the_text():
    document = Document("elternabend", SEPARATOR.join(("elternabend", "in der aula")))
    assert Search("Elternabned Aula").shown(document) == ["elternabend", "aula"]
    assert Search("Fahrrad").shown(document) == ["fahrrad"]
    assert words("in der_aula 4b") == {"in", "der", "aula", "4b"}


def test_a_known_phrase_counts_only_as_whole_words():
    phrase = meaning._PHRASES[0]
    group = f"g{meaning._INDEX[phrase]}"
    assert group in meaning.concepts(f"Hinweis: {phrase}!") and meaning._split(f"{phrase}xy")[0] == set()
