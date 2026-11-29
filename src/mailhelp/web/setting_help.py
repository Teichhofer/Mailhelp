"""Shared explanations for the web settings and the checked documentation table."""

from __future__ import annotations

from ..i18n import msg, tr
from .pages import e
from .setting_help_catalog.general import GENERAL_HELP
from .setting_help_catalog.operations import EXTRA_HELP as _RAW_EXTRA_HELP
from .setting_help_catalog.operations import OPERATIONS_HELP
from .setting_help_catalog.targets import TARGETS_HELP

SETTING_HELP: dict[str, str] = {
    name: msg(text)
    for catalog in (GENERAL_HELP, TARGETS_HELP, OPERATIONS_HELP)
    for name, text in catalog.items()
}
EXTRA_HELP: dict[str, str] = {name: msg(text) for name, text in _RAW_EXTRA_HELP.items()}


def help_bubble(name: str, label: str, text: str) -> str:
    """A focusable, touch-sized trigger, with escaped content and a stable description."""
    identity = "help-" + name.replace(".", "-")
    return tr(
        (
            '<span class="setting-help"><button type="button" '
            'class="info-trigger" aria-label="Info zu {p0}" '
            'aria-describedby="{p1}"><span '
            'aria-hidden="true">i</span></button><span '
            'class="setting-tooltip" role="tooltip" '
            'id="{p2}">{p3}</span></span>'
        ),
        p0=e(label),
        p1=e(identity),
        p2=e(identity),
        p3=e(text),
    )


__all__ = ["EXTRA_HELP", "SETTING_HELP", "help_bubble"]
