"""10.5.2 (Planung 10.5, AP 30): what released context adds to a proposal and to an archive question.

An alias in the text of a proposal (title, description, place, evidence) names the entry it belongs to, as an
additional source. The entries of the project the mail belongs to come first, then those for the whole instance;
an entry of another project never acts. Without exactly one entry the card asks instead. When the text names an
entry explicitly, the context adds nothing for that alias: a mail's own words always win.

Everything here is derived from the stored states on demand and bound to their revisions; nothing is stored.
"""
from __future__ import annotations

import hashlib
import re
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from functools import partial

from ..domain.cases import CaseState
from ..domain.context import ContextState, Hint, Known
from ..domain.projects import ProjectState
from ..domain.proposal import Proposal
from ..persistence.storage import JsonStore
from . import cases, projects

STATE = "context"
MAX_HINTS = 5


def load(store: JsonStore) -> ContextState:
    return store.load_model(STATE, ContextState, ContextState())


def save(store: JsonStore, state: ContextState) -> None:
    state.revision += 1
    store.save(STATE, state.model_dump(mode="json"))


@dataclass(frozen=True)
class Index:
    revision: int
    known: tuple[Known, ...]


def released(state: ContextState) -> Index:
    """Module level, for ``JsonStore.cached``: the released entries, in a stable order."""
    known = tuple(Known(entry.id, entry.kind, entry.name, tuple(entry.aliases), entry.project_id)
                  for entry in sorted(state.entries.values(), key=lambda item: (item.name.casefold(), item.id))
                  if entry.released and entry.aliases)
    return Index(state.revision, known)


def index(store: JsonStore) -> Index:
    return store.cached(STATE, ContextState, released) or Index(0, ())


def scope(store: JsonStore) -> str:
    """Changes with every released entry: archive answers and the overview are bound to it."""
    known = index(store).known
    return hashlib.sha256(repr(known).encode()).hexdigest()[:16] if known else ""


def _mail_cases(state: CaseState) -> Mapping[str, str]:
    return {member.mail_id: case.id for case in state.cases.values() for member in case.members}


def _case_projects(state: ProjectState) -> Mapping[str, str]:
    return {case_id: project.id for project in state.projects.values() for case_id in project.case_ids}


def _pattern(text: str) -> re.Pattern[str]:
    # An abbreviation in capitals matches only in capitals ("KGS", not "kgs"); other names in any case.
    flags = 0 if text.isupper() else re.IGNORECASE
    return re.compile(r"(?<!\w)" + re.escape(text) + r"(?!\w)", flags)


def _found(text: str, words: str) -> bool:
    return bool(_pattern(words).search(text))


def hints(text: str, known: Iterable[Known], project_id: str) -> tuple[Hint, ...]:
    """The hints for the aliases used in *text*, for a mail of *project_id* (empty for none)."""
    entries = tuple(known)
    found: list[Hint] = []
    seen: set[str] = set()
    for entry in entries:
        for alias in entry.aliases:
            key = alias.casefold()
            if key in seen or not _found(text, alias):
                continue
            seen.add(key)
            owners = [item for item in entries if key in {name.casefold() for name in item.aliases}]
            if any(_found(text, item.name) for item in owners):
                continue  # the text names it explicitly
            own = [item for item in owners if project_id and item.project_id == project_id]
            chosen = own or [item for item in owners if not item.project_id]
            if len(chosen) == 1:
                found.append(Hint(alias, chosen[0]))
            else:
                found.append(Hint(alias, None, tuple(chosen or owners)))
    return tuple(found[:MAX_HINTS])


def proposal_text(proposal: Proposal) -> str:
    return "\n".join(part for part in (proposal.title, proposal.description or "", proposal.location or "",
                                       proposal.evidence) if part)


def resolver(store: JsonStore) -> Callable[[Proposal], tuple[Hint, ...]]:
    """The hints of each proposal, from the context, cases and projects read once (one page, many proposals)."""
    known = index(store).known
    if not known:
        return _none
    mail_cases = store.cached(cases.STATE, CaseState, _mail_cases) or {}
    case_projects = store.cached(projects.STATE, ProjectState, _case_projects) or {}

    def resolve(proposal: Proposal) -> tuple[Hint, ...]:
        case_id = mail_cases.get(proposal.source_mail_id)
        project_id = case_projects.get(case_id, "") if case_id is not None else ""
        return hints(proposal_text(proposal), known, project_id)
    return resolve


def _none(_proposal: Proposal) -> tuple[Hint, ...]:
    return ()


def _literal(text: str, _match: re.Match[str]) -> str:
    return text


def variants(question: str, known: Iterable[Known]) -> tuple[tuple[str, str], ...]:
    """For every released entry whose alias an archive question uses: its name and the question with the name."""
    found: list[tuple[str, str]] = []
    for entry in known:
        alias = next((alias for alias in entry.aliases if _found(question, alias)), None)
        if alias is not None and entry.name not in {name for name, _ in found}:
            # A replacement function: the name is used as written, never read as a template.
            found.append((entry.name, _pattern(alias).sub(partial(_literal, entry.name), question)))
    return tuple(found)


__all__ = ["Hint", "Index", "Known", "MAX_HINTS", "STATE", "hints", "index", "load",
           "proposal_text", "released", "resolver", "save", "scope", "variants"]
