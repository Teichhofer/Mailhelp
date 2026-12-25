"""10.7.3 (Planung 10.7, AP 51): how well a text matches a search, from exact to the same meaning.

The order of the ranks is the order of the hits: the exact title or identifier, every word in the title, every
word somewhere, and only then similar spellings ("Elternabned" for "Elternabend"); hits of the same meaning are a
kind of their own and follow last. A typing error is one wrong, missing, additional or swapped letter, two in
words of eight letters and more.

Numbers, identifiers and addresses never count as similar and match only as a whole: "V-2026-118" finds neither
"V-2026-119" nor "V-2026-1187". Words of up to three letters and "quoted phrases" are exact, too.
"""
from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass
from enum import IntEnum
from functools import lru_cache

from .search import fold, terms

_WORD = re.compile(r"[^\W_]+")
_IDENTIFIER = re.compile(r"\d|@")
MIN_SIMILAR, MIN_TWO = 4, 8


class Rank(IntEnum):
    EXACT = 0
    TITLE = 1
    TEXT = 2
    SIMILAR = 3
    MEANING = 4


@dataclass(frozen=True)
class Document:
    """Folded texts (``search.fold``): the title, all short fields including it, and the long text."""

    title: str
    short: str
    text: str = ""


@lru_cache(maxsize=16384)
def words(text: str) -> frozenset[str]:
    """The distinct words of a short folded text."""
    return frozenset(_WORD.findall(text))


def distance(left: str, right: str, limit: int) -> int:
    """Typing errors between two words (a swapped pair counts once); anything above *limit* is ``limit + 1``."""
    if abs(len(left) - len(right)) > limit or len(set(left) ^ set(right)) > 2 * limit:
        return limit + 1
    before: list[int] = []
    row = list(range(len(right) + 1))
    for index, char in enumerate(left, start=1):
        older, before, row = before, row, [index]
        for position, other in enumerate(right, start=1):
            best = min(before[position] + 1, row[position - 1] + 1, before[position - 1] + (char != other))
            if index > 1 and position > 1 and char == right[position - 2] and left[index - 2] == other:
                best = min(best, older[position - 2] + 1)
            row.append(best)
        if min(row) > limit:
            return limit + 1
    return min(row[-1], limit + 1)


def _pattern(term: str) -> re.Pattern[str]:
    """A number, identifier or address as a whole; the end of a sentence may follow."""
    if "@" in term:
        before = "" if term.startswith("@") else r"(?<![\w.+-])"
        return re.compile(before + re.escape(term) + r"(?![\w-]|\.\w)")
    return re.compile(r"(?<![^\W_])" + re.escape(term) + r"(?![^\W_])")


class Search:
    """One query; what it learned about a word is kept while its hits are collected."""

    def __init__(self, query: str) -> None:
        self.terms = terms(query)
        self.phrase = " ".join(self.terms)
        self._patterns = {term: _pattern(term) for term in self.terms if _IDENTIFIER.search(term)}
        self._known: dict[tuple[str, str], int] = {}
        whole = re.escape(self.phrase)
        self._identifier = (re.compile(rf"(?<!\S)[^\w\s]*{whole}[^\w\s]*(?!\S)")
                            if len(self.terms) == 1 and self._patterns else None)

    def _holds(self, text: str, term: str) -> bool:
        pattern = self._patterns.get(term)
        return term in text if pattern is None else pattern.search(text) is not None

    def _errors(self, term: str, word: str) -> int:
        """Typing errors between a word of the query and one of a text; -1 if they are different words."""
        key = (term, word)
        if key not in self._known:
            limit = 2 if len(term) >= MIN_TWO else 1
            found = distance(term, word, limit) if len(word) >= MIN_SIMILAR else limit + 1
            self._known[key] = found if found <= limit else -1
        return self._known[key]

    def variant(self, term: str, found: Iterable[str]) -> tuple[int, str] | None:
        """The most similar word; numbers, addresses, short words and phrases have none."""
        if term in self._patterns or not term.isalpha() or len(term) < MIN_SIMILAR:
            return None
        return min(((errors, word) for word in found if (errors := self._errors(term, word)) >= 0), default=None)

    def rank(self, document: Document) -> tuple[Rank, int] | None:
        """The rank and the order within it; ``None`` without a match."""
        if document.title == self.phrase or self._identifier is not None and any(
                self._identifier.search(part) for part in (document.short, document.text)):
            return Rank.EXACT, 0
        if all(self._holds(document.title, term) for term in self.terms):
            # A whole word before a part of one ("Rat" before "Vertrag").
            return Rank.TITLE, 0 if set(self.terms) <= words(document.title) else 1
        missing = [term for term in self.terms
                   if not (self._holds(document.short, term) or self._holds(document.text, term))]
        if not missing:
            return Rank.TEXT, 0
        errors = 0
        for term in missing:
            similar = self.variant(term, words(document.short))
            if similar is None:
                return None
            errors += similar[0]
        title = words(document.title)
        return Rank.SIMILAR, 2 * errors + (0 if all(self.variant(term, title) for term in missing) else 1)

    def shown(self, document: Document) -> list[str]:
        """What to look for in the original text: the words of the query as this document spells them."""
        found = []
        for term in self.terms:
            similar = None if self._holds(document.short, term) or self._holds(document.text, term) else \
                self.variant(term, words(document.short))
            found.append(similar[1] if similar is not None else term)
        return found


__all__ = ["Document", "Rank", "Search", "distance", "fold", "words"]
