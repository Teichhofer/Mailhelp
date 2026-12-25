"""10.7.1: put entries into an own order with links, the keyboard or the pointer – as a draft in the address.

The page shows the order its address names; every button is a link to the next order, so it works without
JavaScript and the browser's back button undoes a step. ``settings.js`` lets a row be dragged and opens the
same address. Nothing is stored before the user saves the draft with a form.
"""
from __future__ import annotations

from collections.abc import Iterable, Sequence
from urllib.parse import urlencode

from ..i18n import tr
from .pages import e

ARROWS = {"hoch": "↑", "runter": "↓"}


def names(raw: str, known: Iterable[str]) -> list[str]:
    """The known names of a comma-separated list, each once, in the given order."""
    allowed = set(known)
    return [name for name in dict.fromkeys(raw.split(",")) if name in allowed]


def address(path: str, parameter: str, order: Iterable[str], **more: str) -> str:
    # The comma stays readable: names consist of letters only.
    return f"{path}?{urlencode({parameter: ','.join(order), **more}, safe=',')}"


def _moved(order: Sequence[str], index: int, by: int) -> list[str]:
    result = list(order)
    result.insert(index + by, result.pop(index))
    return result


def _button(path: str, parameter: str, order: Sequence[str], index: int, direction: str, label: str,
            focus: str) -> str:
    target = index + (-1 if direction == "hoch" else 1)
    if not 0 <= target < len(order):
        return f'<span class="button small" aria-hidden="true">{ARROWS[direction]}</span>'
    text = (tr("{name} nach oben, jetzt Stelle {place} von {total}", name=label, place=index + 1, total=len(order))
            if direction == "hoch" else
            tr("{name} nach unten, jetzt Stelle {place} von {total}", name=label, place=index + 1, total=len(order)))
    href = address(path, parameter, _moved(order, index, target - index), fokus=f"{direction}-{order[index]}")
    # The moved entry keeps the focus on the next page; at the end of the list the other direction takes it.
    other = "runter" if direction == "hoch" else "hoch"
    at_edge = index == (len(order) - 1 if direction == "hoch" else 0)
    focused = focus in ({f"{direction}-{order[index]}", f"{other}-{order[index]}"} if at_edge
                        else {f"{direction}-{order[index]}"})
    return (f'<a class="button small" href="{e(href)}" aria-label="{e(text)}"{" autofocus" if focused else ""}>'
            f"{ARROWS[direction]}</a>")


def rows(path: str, parameter: str, order: Sequence[str], labels: dict[str, str], focus: str = "",
         extra: dict[str, str] | None = None) -> str:
    """The list in its order; *extra* is trusted markup after the buttons of a row."""
    kind = "arrange-row with-extra" if extra else "arrange-row"
    items = "".join(
        f'<li class="{kind}" data-key="{e(name)}"><span class="arrange-handle" aria-hidden="true">⠿</span>'
        f'<span class="arrange-name">{e(labels[name])}</span>'
        + "".join(_button(path, parameter, order, index, direction, labels[name], focus) for direction in ARROWS)
        + (extra or {}).get(name, "") + "</li>"
        for index, name in enumerate(order))
    return f'<ol class="arrange" data-arrange="{e(address(path, parameter, []))}">{items}</ol>'


__all__ = ["address", "names", "rows"]
