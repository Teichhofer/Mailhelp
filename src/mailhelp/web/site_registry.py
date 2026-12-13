"""Declarative core route registration and sub-site wiring for ``MailhelpSite`` (Planung 9.1)."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..config.configuration import ConfigurationService
    from ..runtime.lifecycle import Lifecycle
    from ..support.metrics import MetricsRecorder
    from .site import MailhelpSite


@dataclass(frozen=True)
class WebSiteOptions:
    """Bundled optional dependencies for ``MailhelpSite`` (Planung 9.1)."""

    link_base: Callable[[], str] | None = None
    llm_calls_per_minute: int | None = None
    clock: Callable[[], datetime] = lambda: datetime.now(UTC)
    configuration: ConfigurationService | None = None
    metrics: MetricsRecorder | None = None
    lifecycle: Lifecycle | None = None
    models: list[tuple[str, str, str, str]] | None = None


def register_core_routes(site: MailhelpSite) -> None:
    """Register login, review, status and action routes on ``site.app``."""
    app = site.app
    for method, path, handler in (
        ("GET", "/anmelden", site.login_pages.login),
        ("POST", "/anmelden/code", site.login_pages.request_code),
        ("POST", "/anmelden", site.login_pages.pair),
        ("POST", "/anmelden/passwort", site.login_pages.password),
    ):
        app.route(method, path, handler)
    signed: tuple[tuple[str, str, Any], ...] = (
        ("GET", "/offen", site.review.home),
        ("GET", "/einstellungen/web-passwort", site.login_pages.password_settings),
        ("POST", "/einstellungen/web-passwort", site.login_pages.save_password),
        ("POST", "/abmelden", site.login_pages.logout),
        ("GET", "/geraete", site.login_pages.devices),
        ("POST", r"/geraete/(?P<session_id>[a-f0-9]{16})/abmelden", site.login_pages.revoke),
        ("POST", "/geraete/alle-abmelden", site.login_pages.revoke_all),
        ("GET", "/", site.review.home),
        ("GET", r"/vorschlag/(?P<mail_id>[a-f0-9]{24})/(?P<proposal_id>[A-Za-z0-9_-]{1,64})", site.review.detail),
        ("GET", r"/vorschlag/(?P<mail_id>[a-f0-9]{24})/(?P<proposal_id>[A-Za-z0-9_-]{1,64})/entfernen",
         site.review.confirm_remove),
        ("POST", r"/vorschlag/(?P<mail_id>[a-f0-9]{24})/(?P<proposal_id>[A-Za-z0-9_-]{1,64})/entfernen",
         site.review.execute_remove),
        ("GET", r"/mail/(?P<mail_id>[a-f0-9]{24})", site.review.mail),
        ("GET", r"/mail/(?P<mail_id>[a-f0-9]{24})/anhang/(?P<index>[0-9]{1,5})", site.review.attachment),
        ("GET", r"/mail/(?P<mail_id>[a-f0-9]{24})/original/(?P<index>[0-9]{1,5})", site.review.original),
        ("GET", "/status", site.status),
        ("GET", "/api/stand", site.state),
        ("POST", "/aktion", site.command_site.act),
        ("GET", r"/aktion/(?P<entry_id>[a-f0-9]{32})", site.command_site.progress),
        ("GET", r"/api/aktion/(?P<entry_id>[a-f0-9]{32})", site.command_site.command_status),
        ("POST", r"/aktion/(?P<entry_id>[a-f0-9]{32})/gesehen", site.command_site.acknowledge),
    )
    for method, path, signed_handler in signed:
        app.route(method, path, site.signed_in(signed_handler))


__all__ = ["WebSiteOptions", "register_core_routes"]
