"""8.8.3 (Planung 8.8 AP3): notices shown at the top of every signed-in page.

The session guard fills :data:`PAGE_BANNERS` once per request; :func:`render_banners` puts them at the
start of ``main``. A banner's link goes through the same frame filter as every other link, so a customer
never sees a link to an operator route. Since 9.8.9 every problem that needs attention uses it
(:mod:`mailhelp.web.problem_banners`); the guard sets a function, and only a rendered page calls it.

9.9.6: every signed-in page names the digest of its notices (``data-notices``), and every state answer of
the session names the current one, so open pages reload when a notice appears, changes its kind or
disappears, at the latest with their next state request.
"""

from __future__ import annotations

import hashlib
import html
from collections.abc import Callable, Iterable
from contextvars import ContextVar
from dataclasses import dataclass

from ..i18n import tr


def e(value: str) -> str:
    return html.escape(value, quote=True)


@dataclass(frozen=True)
class SystemBanner:
    id: str
    severity: str  # "info", "warn" or "error"
    text: str
    action_href: str = ""
    action_label: str = ""
    # 9.8.9: what is affected, in bold before the text (e.g. "Google Kalender: Noch kein Ziel gewählt.").
    title: str = ""
    secondary_href: str = ""
    secondary_label: str = ""


def _none() -> tuple[SystemBanner, ...]:
    return ()


PAGE_BANNERS: ContextVar[Callable[[], tuple[SystemBanner, ...]]] = ContextVar("page_banners", default=_none)


def digest(banners: Iterable[SystemBanner]) -> str:
    """Changes when a notice appears, changes its kind or disappears; not with every new check time."""
    return hashlib.sha256("\n".join(sorted(banner.id for banner in banners)).encode("utf-8")).hexdigest()[:16]


def page_notices() -> tuple[SystemBanner, ...] | None:
    """9.9.6: the notices of this request's session; None outside a signed-in request (a guest's error page)."""
    source = PAGE_BANNERS.get()
    return None if source is _none else source()


def notice_digest() -> str:
    """9.9.6: the digest of the notices of this request's session, for every state answer."""
    return digest(PAGE_BANNERS.get()())


def render_banners(banners: tuple[SystemBanner, ...]) -> str:
    """Trusted markup of the given banners; texts and links are escaped."""
    parts = []
    for banner in banners:
        role = "alert" if banner.severity == "error" else "status"
        action = (f' <a class="button small" href="{e(banner.action_href)}">{e(banner.action_label)}</a>'
                  if banner.action_href else "")
        title = f"<strong>{e(banner.title)}</strong> " if banner.title else ""
        if banner.secondary_href:
            action += f' <a class="button small" href="{e(banner.secondary_href)}">{e(banner.secondary_label)}</a>'
        action += (f' <a href="/probleme?fall={digest((banner,))}">' + e(tr("Problemübersicht")) + "</a>")
        parts.append(f'<p class="notice notice-{e(banner.severity)} system-banner" role="{role}" '
                     f'data-banner="{e(banner.id)}">{title}{e(banner.text)}{action}</p>')
    return "".join(parts)


__all__ = ["PAGE_BANNERS", "SystemBanner", "digest", "notice_digest", "page_notices", "render_banners"]
