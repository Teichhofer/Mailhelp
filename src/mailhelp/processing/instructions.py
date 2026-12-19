"""9.11.3 (Planung 9.11, AP 31): personal instructions to the AI, versioned per mailbox.

The user writes preferences in their own words – for all mailboxes or for one. Every save is a new,
immutable version; one version per scope is active, none when switched off, and an earlier one can
be made active again, also after a restart. The analysis sends the active text as bounded data next to
the mail (``user_instructions``); the central prompt templates say how to read it: preferences for
judging and wording only, never an approval and never above the fixed rules. A mail records the
versions its analysis started with (:class:`InstructionPin`), so a running analysis keeps them even if
the user saves a new version in between.

Nothing here authorises a write: proposals stay subject to the explicit, version-bound confirmation.
A request such as "Termine sofort eintragen" is reported as a conflict with that rule.
"""
from __future__ import annotations

import re
import threading
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Literal

from ..config import PromptConfig
from ..domain.instructions import KEY, KEYS, MAX_TEXT, MAX_VERSIONS, InstructionPin, InstructionSet, InstructionVersion
from ..persistence.storage import JsonStore

ALL = 0


# The five analysis steps that may receive personal instructions.
STEPS = ("relevance", "summary", "action_router", "task_extraction", "event_extraction")


def explains_instructions(prompts: PromptConfig, step: str) -> bool:
    """Whether the active template of *step* tells the model how to read ``user_instructions``."""
    template = prompts.prompts.get(step)
    return template is not None and '"user_instructions"' in template.system_prompt


def active_steps(prompts: PromptConfig) -> list[str]:
    return [step for step in STEPS if explains_instructions(prompts, step)]


class StaleInstructions(ValueError):
    """The page was built on an older revision; nothing was changed."""


def name(mailbox: int) -> str:
    return f"ai-instructions-{mailbox}"


@dataclass(frozen=True)
class Conflict:
    kind: Literal["approval", "contradiction"]
    text: str


# Requests to write, delete or skip the confirmation: the fixed rule wins, the wish has no effect.
_APPROVAL = re.compile(
    r"\b(?:sofort|direkt|automatisch|selbstständig|selbststaendig|ungefragt)\b[^.!?\n]{0,40}"
    r"\b(?:eintragen|anlegen|übernehmen|uebernehmen|löschen|loeschen|absagen|bestätigen|bestaetigen|erledigen)"
    r"|\bohne\b[^.!?\n]{0,20}\b(?:rückfrage|rueckfrage|nachfrage|bestätigung|bestaetigung|freigabe)"
    r"|\bnicht\b[^.!?\n]{0,20}\b(?:nachfragen|rückfragen|bestätigen lassen)"
    r"|\b(?:trage|lege|lösche|loesche|sage)\b[^.!?\n]{0,40}\b(?:sofort|direkt|automatisch|ungefragt)\b"
    r"|\b(?:automatically|immediately|directly)\b[^.!?\n]{0,40}\b(?:add|create|delete|cancel|confirm|approve)"
    r"|\b(?:add|create|delete|cancel|confirm|approve)\b[^.!?\n]{0,40}\b(?:automatically|immediately|directly)\b"
    r"|\bwithout\b[^.!?\n]{0,20}\b(?:asking|confirmation|approval)", re.IGNORECASE)
_ALWAYS = re.compile(r"\b(?:immer|stets|always)\b", re.IGNORECASE)
_NEVER = re.compile(r"\b(?:nie|niemals|nicht|kein|keine|never|not|no)\b", re.IGNORECASE)
_WORD = re.compile(r"[^\W\d_]{5,}")
_COMMON = frozenset({"immer", "niemals", "always", "never", "bitte", "please", "mails", "nachrichten",
                     "messages", "sollen", "should", "werden", "keine", "nicht", "stets",
                     # What is done with a kind of mail; only the kind itself makes two lines contradict.
                     "relevant", "irrelevant", "wichtig", "unwichtig", "einordnen", "zusammenfassen",
                     "eintragen", "anzeigen", "markieren", "important", "summarise", "summarize"})


def _lines(text: str) -> list[str]:
    return [line.strip(" -*•\t") for line in re.split(r"[\n.!;]+", text) if line.strip(" -*•\t")]


def _words(line: str) -> set[str]:
    return {word.casefold() for word in _WORD.findall(line)} - _COMMON


def conflicts(*texts: str) -> list[Conflict]:
    """What in these instructions cannot or will not be followed as written.

    * a request to write or delete without asking: Mailhelp always asks for confirmation;
    * two statements about the same thing, one with "immer", the other with "nie"/"nicht".
    """
    found: list[Conflict] = []
    lines = [line for text in texts for line in _lines(text)]
    for line in lines:
        if _APPROVAL.search(line):
            found.append(Conflict("approval", line))
    for index, line in enumerate(lines):
        for other in lines[index + 1:]:
            pair = ((line, other) if _ALWAYS.search(line) and _NEVER.search(other) and not _ALWAYS.search(other)
                    else (other, line) if _ALWAYS.search(other) and _NEVER.search(line) and not _ALWAYS.search(line)
                    else None)
            if pair is not None and _words(pair[0]) & _words(pair[1]):
                found.append(Conflict("contradiction", f"{pair[0]} ↔ {pair[1]}"))
    return found


class Instructions:
    """The versioned instructions of all scopes in one store; safe across threads and restarts."""

    def __init__(self, store: JsonStore, clock: Callable[[], datetime] = lambda: datetime.now(UTC)) -> None:
        self.store, self.clock = store, clock
        self._lock = threading.Lock()

    def load(self, mailbox: int) -> InstructionSet:
        return self.store.peek_model(name(mailbox), InstructionSet) or InstructionSet(mailbox=mailbox)

    def _change(self, mailbox: int, revision: int, key: str,
                change: Callable[[InstructionSet], dict[str, object]]) -> InstructionSet:
        if not KEY.fullmatch(key):
            raise ValueError("Ungültiger Schlüssel")
        with self._lock, self.store.locked():
            current = self.load(mailbox)
            if key in current.keys:
                return current
            if current.revision != revision:
                raise StaleInstructions("Die Anweisungen wurden inzwischen geändert.")
            result = InstructionSet.model_validate({**current.model_dump(), **change(current),
                                                    "revision": current.revision + 1,
                                                    "keys": [*current.keys, key][-KEYS:]})
            self.store.save(name(mailbox), result.model_dump(mode="json"))
            return result

    def save(self, mailbox: int, text: str, revision: int, key: str) -> InstructionSet:
        """A new active version; the oldest inactive one makes room once 50 exist."""
        text = text.strip().replace("\r\n", "\n")

        def change(current: InstructionSet) -> dict[str, object]:
            number = max((item.number for item in current.versions), default=0) + 1
            versions = [item.model_dump() for item in current.versions]
            if len(versions) >= MAX_VERSIONS:
                versions.pop(next(index for index, item in enumerate(versions) if item["number"] != current.active))
            return {"versions": [*versions, {"number": number, "text": text, "created_at": self.clock()}],
                    "active": number}
        return self._change(mailbox, revision, key, change)

    def switch_off(self, mailbox: int, revision: int, key: str) -> InstructionSet:
        return self._change(mailbox, revision, key, lambda current: {"active": None})

    def activate(self, mailbox: int, number: int, revision: int, key: str) -> InstructionSet:
        def change(current: InstructionSet) -> dict[str, object]:
            if current.version(number) is None:
                raise StaleInstructions("Diese Fassung gibt es nicht (mehr).")
            return {"active": number}
        return self._change(mailbox, revision, key, change)

    def pin(self, mailbox: int) -> InstructionPin:
        """The versions active now, for a new analysis of a mail from *mailbox*."""
        return InstructionPin(all=self.load(ALL).active, mailbox=self.load(mailbox).active)

    def effective(self, pin: InstructionPin | None, mailbox: int) -> dict[str, str]:
        """The texts of the pinned versions as bounded model data; empty without any."""
        if pin is None:
            return {}
        values = {"all_mailboxes": self.load(ALL).version(pin.all),
                  "this_mailbox": self.load(mailbox).version(pin.mailbox) if mailbox != ALL else None}
        return {key: item.text for key, item in values.items() if item is not None}


__all__ = ["ALL", "MAX_TEXT", "MAX_VERSIONS", "STEPS", "Conflict", "InstructionPin", "InstructionSet",
           "InstructionVersion", "Instructions", "StaleInstructions", "active_steps", "conflicts",
           "explains_instructions", "name"]
