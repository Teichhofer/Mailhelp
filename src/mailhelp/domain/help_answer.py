"""Validate help replies against the sources and settings offered to the model."""
import re
from collections.abc import Callable
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

MAX_SECTIONS = 6


class HelpAnswer(BaseModel):
    """5.3 (H8): the structured answer of the ``settings_help`` step."""

    model_config = ConfigDict(extra="forbid", strict=True)
    answer: str = Field(min_length=1, max_length=4000)
    # 5.5.4: the core statement for the small window, written in the same call (no extra cost).
    short_answer: str = Field(default="", max_length=1000)
    source_ids: list[str] = Field(default_factory=list, max_length=MAX_SECTIONS)
    setting_ids: list[str] = Field(default_factory=list, max_length=10)
    needs_clarification: bool = False


def answer_validator(sources: list[str], settings: list[str]) -> Callable[[Any], HelpAnswer]:
    """Only sources that were sent and settings from the catalog; anything else is a schema error."""
    def validate(value: Any) -> HelpAnswer:
        answer = HelpAnswer.model_validate(value)
        if set(answer.source_ids) - set(sources) or set(answer.setting_ids) - set(settings):
            raise ValueError("Unbekannte Quellen- oder Einstellungskennung")
        if repetitive(answer.answer) or repetitive(answer.short_answer):
            raise ValueError("Die Antwort wiederholt sich und ist nicht verwendbar")
        # 5.5.7: the real model sometimes dropped the optional fields; an answer that is not a
        # clarification must name the sections it used, so the window can show them.
        if not answer.needs_clarification and not answer.source_ids:
            raise ValueError("Die Antwort nennt keine verwendeten Abschnitte")
        return answer
    return validate


# 5.5.7: a model caught in a loop repeats a short fragment ("3.0+ / 5.3+ / 3.0+ / …") up to its
# limit. Such text is never shown; the chat reports an unusable answer instead.
_LOOP = re.compile(r"(.{3,40}?)\1{5,}", re.DOTALL)


def repetitive(text: str) -> bool:
    """Whether a fragment of 3 to 40 characters follows itself at least six times in a row."""
    return _LOOP.search(text) is not None
