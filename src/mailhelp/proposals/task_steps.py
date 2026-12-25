"""10.5.1 (Planung 10.5, AP 26): the steps of a task from the text of its mail, by fixed rules.

A list in the description ("- …", "1. …") gives one step per item. A sentence that strings several actions
together – "Formular ausfüllen, unterschreiben lassen und bis Freitag abgeben", "fill in the form, sign it and
return it" – gives one step per action, in order. A part counts as an action only if it ends with a lowercase verb
form (German) or begins with a known verb (English); otherwise the sentence is no list of steps ("Brot und Butter
kaufen" stays one task). Steps repeated between the list, the description and the evidence count once. At most
``MAX_SUBTASKS`` steps are taken; how many more there were is reported, never silently dropped.

10.5.6: a step of a sentence that only repeats the task ("Antwort prüfen und beantworten" for "Anfrage
beantworten") or says nothing but to do it ("fristgerecht erledigen") is no step; a real model run on the
evaluation corpus produced both. List items keep their wording as before.

The texts are untrusted: they are only split with fixed patterns; nothing is interpreted or followed. Mailhelp's
own source block of a description (sender, subject, mail date, link) is never read for steps.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from ..domain.proposal import MAX_SUBTASKS, Subtask

# A list item of the description: "- …", "* …", "• …", "1. …" or "1) …".
ITEM = re.compile(r"^\s*(?:[-*•]|\d{1,2}[.)])\s+(\S.*)$")
_SENTENCE = re.compile(r"(?<=[.!?])\s+|\n+")
_JOIN = r"(?:und|sowie|dann|danach|anschließend|and|then)"
# "…, und dann …" and "… and then …" are one separator.
_SEPARATORS = re.compile(rf"\s*[,;]\s*(?:{_JOIN}\s+)*|\s+{_JOIN}(?:\s+{_JOIN})*\s+", re.IGNORECASE)
# The source block ``ProposalBuilder._description`` appends to every description.
_OWN = re.compile(r"^\s*(?:Absender|Betreff|Mail-Datum):|^\s*📧")
_LEAD = re.compile(r"^(?:bitte|please|zuerst|erst|first|außerdem|also)\s+", re.IGNORECASE)
_ARTICLES = re.compile(r"^(?:das|die|der|den|dem|ein|eine|einen|the|a|an)\s+", re.IGNORECASE)
# Lowercase words ending like a German verb form that are none.
_NOT_VERBS = frozenset({"zusammen", "morgen", "einen", "keinen", "diesen", "jeden", "allen", "eigenen", "unten",
                        "oben", "innen", "außen", "neben", "gegen", "ihnen", "denen", "wegen", "trotzdem", "seien"})
# Words that alone say only to do the task, not what to do.
_FILLER = frozenset({"erledigen", "fristgerecht", "rechtzeitig", "pünktlich", "sofort", "umgehend", "bald", "machen",
                     "tun", "es", "das", "alles", "do", "complete", "it", "this", "that", "on", "in", "time",
                     "promptly", "finish", "handle", "done", "everything"})
_WORD = re.compile(r"[a-zäöüß]+")
_ENGLISH_VERBS = frozenset({
    "fill", "complete", "sign", "send", "return", "bring", "pay", "book", "call", "buy", "submit", "print", "have",
    "get", "check", "upload", "register", "ask", "pick", "take", "write", "read", "prepare", "hand", "drop", "scan",
    "attach", "confirm", "reply", "answer", "order", "collect", "email", "post", "renew", "cancel", "update",
})


@dataclass(frozen=True)
class Step:
    title: str
    source: str


@dataclass(frozen=True)
class Steps:
    steps: tuple[Step, ...] = ()
    # Steps found beyond ``MAX_SUBTASKS``.
    omitted: int = 0


def _fold(text: str) -> str:
    return _ARTICLES.sub("", " ".join(text.casefold().split())).rstrip(".!?:;, ")


def _same(one: str, other: str) -> bool:
    """The same step in other words: equal, or one contains the other and both end with the same verb."""
    if one == other:
        return True
    return one.split()[-1] == other.split()[-1] and (one in other or other in one)


def _action(part: str) -> bool:
    words = re.findall(r"[A-Za-zÄÖÜäöüß]+", part)
    if not words:
        return False
    last, first = words[-1], words[0].casefold()
    german = last.islower() and len(last) > 3 and last.endswith(("en", "ern", "eln")) and last not in _NOT_VERBS
    return german or first in _ENGLISH_VERBS


def _title(part: str) -> str:
    part = part.strip().rstrip(".!?:;,").strip()
    return part[:1].upper() + part[1:]


def actions(sentence: str) -> list[str]:
    """The actions a sentence strings together, or nothing when it is no such list."""
    text = _LEAD.sub("", " ".join(sentence.split()).rstrip(".!?"))
    parts = [_LEAD.sub("", part).strip() for part in _SEPARATORS.split(text)]
    parts = [part for part in parts if part]
    if len(parts) < 2 or not all(_action(part) for part in parts):
        return []
    return [_title(part) for part in parts]


def _empty(step: str, task: frozenset[str]) -> bool:
    """A step that only repeats the task's title or only says to do it."""
    words = set(_WORD.findall(step.casefold()))
    return words <= task | _FILLER


def derive(description: str, evidence: str = "", title: str = "") -> Steps:
    """The steps of a task from its description and its evidence; fewer than two steps are none."""
    found: list[Step] = []
    seen: list[str] = []
    task = frozenset(_WORD.findall(title.casefold()))

    def add(title: str, source: str) -> None:
        key = _fold(title)
        if key and not any(_same(key, other) for other in seen):
            seen.append(key)
            found.append(Step(title[:500], source.strip()[:500]))

    items = [(match.group(1).strip(), line) for line in description.splitlines() if (match := ITEM.match(line))]
    if len(items) >= 2:
        # A list keeps its wording, as the step editor always took it over (9.12.3).
        for title, line in items:
            add(title, line)
    for text in (description, evidence):
        for sentence in _SENTENCE.split(text):
            if ITEM.match(sentence) or _OWN.match(sentence):
                continue
            for step in actions(sentence):
                if not _empty(step, task):
                    add(step, sentence)
    if len(found) < 2:
        return Steps()
    return Steps(tuple(found[:MAX_SUBTASKS]), max(0, len(found) - MAX_SUBTASKS))


def subtasks(description: str, evidence: str = "", title: str = "") -> list[Subtask]:
    """The derived steps as the steps of a proposal, keyed ``s1``, ``s2``, … in order."""
    return [Subtask(key=f"s{number}", title=step.title, source=step.source)
            for number, step in enumerate(derive(description, evidence, title).steps, start=1)]


__all__ = ["ITEM", "MAX_SUBTASKS", "Step", "Steps", "actions", "derive", "subtasks"]
