"""9.10.7: mark failed mails one by one or the whole visible page; works without JavaScript.

Every checkbox belongs to one GET form above the list (the ``form`` attribute, since each row has its own
action forms). The form names the mail and the analysis round the user saw (``<id>:<round>``), so the
confirmation and the queue can recognise a mail changed meanwhile. The page buttons of the failure list
and "Alle auf dieser Seite markieren" submit the same form to the list: a choice made on one page is
carried to the next instead of being lost.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from typing import Any

from ..i18n import msg, tr
from ..review.queries import ArchiveQuery
from .pages import e

FORM = "fehlerauswahl"
MAX_SELECTION = 200
ENTRY = re.compile(r"^([a-f0-9]{24}):(\d{1,9})$")
# Parameters of the selection form that are not list filters; ``/mails`` sets them aside.
SELECTION_KEYS = ("mail", "umfang", "aktion", "markieren")


def entry(item: dict[str, Any]) -> str:
    return f"{item['id']}:{item['analysis_round']}"


def parse(values: Iterable[str]) -> list[tuple[str, int]] | None:
    """``<id>:<round>`` values in order and without repeats; ``None`` if one is malformed or there are too many."""
    found: dict[str, int] = {}
    for value in values:
        match = ENTRY.match(value)
        if match is None:
            return None
        found.setdefault(match.group(1), int(match.group(2)))
    return list(found.items()) if len(found) <= MAX_SELECTION else None


def _filters(query: ArchiveQuery) -> dict[str, str]:
    """The list filters as form values; the page travels on the page buttons."""
    values = query.model_dump(mode="json", exclude_none=True, exclude={"page"})
    defaults = ArchiveQuery().model_dump(mode="json", exclude_none=True)
    return {key: str(value) for key, value in values.items() if value != defaults.get(key)}


def _hidden(name: str, value: str) -> str:
    return f'<input type="hidden" name="{e(name)}" value="{e(value)}">'


def checkbox(item: dict[str, Any], selected: frozenset[str]) -> str:
    """The choice of one failed row; checked again after a page change."""
    checked = " checked" if item["id"] in selected else ""
    label = tr("„{subject}“ auswählen", subject=item["subject"])
    return (f'<label class="row-select"><input type="checkbox" name="mail" value="{e(entry(item))}" '
            f'form="{FORM}" aria-label="{e(label)}"{checked}> {e(tr("Auswählen"))}</label>')


def selection_bar(query: ArchiveQuery, items: list[dict[str, Any]], carried: list[tuple[str, int]]) -> str:
    """Marking and actions above the list; marks from other pages travel as hidden values."""
    failed = [item for item in items if item["failed"]]
    if not failed:
        return ""
    visible = {item["id"] for item in failed}
    hidden = "".join(_hidden(name, value) for name, value in _filters(query).items()) + _hidden("umfang", "auswahl")
    others = [(mail_id, number) for mail_id, number in carried if mail_id not in visible]
    hidden += "".join(_hidden("mail", f"{mail_id}:{number}") for mail_id, number in others)
    elsewhere = (f'<p class="meta">{e(tr("Auf anderen Seiten markiert: {count}", count=len(others)))}</p>'
                 if others else "")
    return (f'<form id="{FORM}" class="selection-bar actions" method="get" action="/mails/fehler/alle">{hidden}'
            f'<button class="button small" formaction="/mails" name="markieren" value="{query.page}">'
            f'{e(tr("Alle auf dieser Seite markieren"))}</button>'
            f'<button class="button small" name="aktion" value="retry">{e(tr("Markierte erneut versuchen"))}</button>'
            f'<button class="button small" name="aktion" value="ignore">{e(tr("Markierte ignorieren"))}</button>'
            f'{elsewhere}</form>')


def page_buttons(query: ArchiveQuery, total: int) -> str:
    """Previous and next page of the failure list; they send the selection form, so the choice stays."""
    last = max(1, (total + query.size - 1) // query.size)
    buttons = [f'<button class="button" form="{FORM}" formaction="/mails" name="page" value="{number}">'
               f'{text}</button>'
               for number, text in ((query.page - 1, msg("Vorherige Seite")), (query.page + 1, msg("Nächste Seite")))
               if 1 <= number <= last]
    return f'<p class="actions">{" ".join(buttons)}</p>' if buttons else ""


__all__ = ["ENTRY", "FORM", "MAX_SELECTION", "SELECTION_KEYS", "checkbox", "entry", "page_buttons", "parse",
           "selection_bar"]
