"""Compare a single From header only with explicitly released, instance-wide aliases."""
from __future__ import annotations

import re
import unicodedata
from collections.abc import Callable
from difflib import SequenceMatcher
from email.utils import parseaddr
from functools import cache

from ..domain.context import Known
from ..i18n import msg, tr

ADDRESS = re.compile(r'[^\s<>"(),;@]+@[^\s<>"(),;@]+')
EMBEDDED = msg("Im Anzeigenamen steht eine andere Adresse.")
MISMATCH = msg("Die Adresse weicht von der bestätigten Zuordnung ab.")
SIMILAR = msg("Der Name ähnelt einem bestätigten Namen mit anderer Adresse.")


def reason(name: str, address: str, known: tuple[Known, ...]) -> str:
    actual = address.casefold()
    if any(item.casefold() != actual for item in ADDRESS.findall(name)):
        return EMBEDDED
    folded = unicodedata.normalize("NFKC", name.casefold())
    warning = ""
    for entry in known:
        if entry.project_id or entry.kind == "project":
            continue
        addresses = {alias.casefold() for alias in entry.aliases if ADDRESS.fullmatch(alias)}
        if not addresses:
            continue
        names = {part.casefold() for part in (entry.name, *entry.aliases) if "@" not in part}
        if folded in names:
            if actual in addresses:
                return ""
            warning = MISMATCH
        elif (not warning and actual not in addresses and len(folded) >= 5
              and any(SequenceMatcher(None, folded, part).ratio() >= 0.84 for part in names)):
            warning = SIMILAR
    return warning


def describe(raw: str, known: tuple[Known, ...], *, always: bool = False) -> str:
    name, address = parseaddr(raw)
    if not ADDRESS.fullmatch(address):
        return f'{tr("Absenderzeile nicht eindeutig.")} {raw}' if always else ""
    hint = reason(name, address, known)
    if not always and not hint:
        return ""
    lines = [f'{tr("Anzeigename")}: {name or "—"}', f'{tr("Adresse aus der Absenderzeile")}: {address}']
    if hint:
        lines.append(tr(hint))
    lines.append(tr("Der Vergleich belegt keine Identität."))
    return "\n".join(lines)


def resolver(known: tuple[Known, ...]) -> Callable[[str, bool], str]:
    """Share identical checks within one rendering, never across releases or languages."""
    @cache
    def check(raw: str, cancellation: bool) -> str:
        return describe(raw, known, always=cancellation)

    return check
