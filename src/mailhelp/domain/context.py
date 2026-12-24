"""10.5.2 (Planung 10.5, AP 30): personal context – confirmed names, aliases and relations.

The user writes every entry: a person, an institution or a project with its name, the aliases it goes by and how
it relates to the user. An entry acts only once the user released it (``released``), and only within its scope:
the whole instance, or the cases of one project. It then adds a source where a proposal or an archive question
uses one of its aliases. It never changes a field and never outweighs what a mail says explicitly.

Every change raises ``revision``. Hints, archive answers and the overview that were derived from an older
revision are derived anew, so a deleted alias acts neither in a new request nor through a stored hit.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Literal

from pydantic import Field, field_validator

from ._base import StrictModel

MAX_ENTRIES = 300
MAX_ALIASES = 10
MAX_ALIAS = 60
ContextKind = Literal["person", "institution", "project"]


class ContextEntry(StrictModel):
    id: str = Field(pattern=r"^[a-f0-9]{32}$")
    kind: ContextKind
    name: str = Field(min_length=1, max_length=200)
    aliases: list[str] = Field(default_factory=list, max_length=MAX_ALIASES)
    # How the entry relates to the user or to another entry, in the user's words ("Schule von Ella").
    relation: str = Field(default="", max_length=200)
    # The scope: empty for the whole instance, else the project whose cases alone use the entry.
    project_id: str = Field(default="", pattern=r"^(?:[a-f0-9]{32})?$")
    # Whether the entry may act in the analysis; a new entry waits for the user's release.
    released: bool = False
    created_at: datetime
    updated_at: datetime

    @field_validator("aliases")
    @classmethod
    def _aliases(cls, value: list[str]) -> list[str]:
        folded = [item.casefold() for item in value]
        if any(not item.strip() or item != item.strip() or len(item) > MAX_ALIAS for item in value):
            raise ValueError("Ungültiger Alias")
        if len(set(folded)) != len(folded):
            raise ValueError("Doppelter Alias")
        return value


class ContextState(StrictModel):
    schema_version: int = Field(default=1, ge=1, le=1)
    # Raised by every change; a web form sends it back, and every derived result is bound to it.
    revision: int = Field(default=0, ge=0)
    entries: dict[str, ContextEntry] = Field(default_factory=dict, max_length=MAX_ENTRIES)
    # Idempotency keys of the latest web changes: a repeated submission changes nothing.
    handled: list[str] = Field(default_factory=list, max_length=50)


@dataclass(frozen=True)
class Known:
    """A released entry, as far as hints need it."""

    id: str
    kind: ContextKind
    name: str
    aliases: tuple[str, ...]
    project_id: str


@dataclass(frozen=True)
class Hint:
    """What released context adds for one alias in a text (10.5.2)."""

    alias: str
    # The entry the alias stands for here; ``None`` when it is not unique.
    entry: Known | None
    # The entries it may stand for, when it is not unique.
    candidates: tuple[Known, ...] = ()


__all__ = ["Hint", "Known", "MAX_ALIAS", "MAX_ALIASES", "MAX_ENTRIES", "ContextEntry", "ContextKind", "ContextState"]
