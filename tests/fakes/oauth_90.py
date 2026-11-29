"""Synthetic providers for the complete activation path; external write requests are refused."""
from __future__ import annotations

import hashlib
from types import SimpleNamespace as NS

import httpx
import yaml

from mailhelp.app.oauth_profile_runtime import ProfileOAuthRuntime
from mailhelp.external.providers import Writers
from mailhelp.proposals.precheck import DuplicatePreCheckService
from mailhelp.web.hosted_google_site import HostedGoogleSite, HostedProfiles
from tests.fakes.hosted_google import settings as hosted_settings
from tests.fakes.shared_decision_test import secrets


def profile_runtime(context, central):
    cfg = context.cfg.model_copy(update={"hosted_auth": hosted_settings()})
    context.cfg = cfg
    context.app.settings = context.app.configuration.active = cfg
    context.app.mailbox = NS(settings=cfg)
    context.app.profile_writers = Writers(context.app.calendar, context.app.todoist)
    context.app.orchestrator.precheck = DuplicatePreCheckService(writers=context.web.dialog.writers)
    context.runtime.secrets = secrets()
    (context.tmp_path / "config.yaml").write_text(yaml.safe_dump(cfg.model_dump(mode="json")), encoding="utf-8")
    base = central.transport()
    calls = []
    identity = ["account-a"]

    def provider(request):
        calls.append(request)
        if request.url.host == "openidconnect.googleapis.com":
            return httpx.Response(200, json={"sub": identity[0]})
        if request.url.host == "www.googleapis.com" and "/calendarList" not in request.url.path:
            assert request.method == "GET", "an OAuth sign-in must never write an event"
            return httpx.Response(200, json={"id": "familie@group.calendar.google.com"})
        return base.handle_request(request)

    runtime = ProfileOAuthRuntime(context.web.site, context.runtime.setup, context.tmp_path, context.web.store,
                                  context.app, httpx.MockTransport(provider))
    runtime.hub = lambda: central.client()
    profiles = HostedProfiles(lambda n: runtime.snapshot(n, "google")[:2], lambda *args: None,
                              lambda n: f"profile:{n}", runtime)
    HostedGoogleSite(context.web.site, context.web.store, runtime.hub, profiles, "/einrichtung")
    actor = "web:" + context.web.auth.authenticate(context.web.browser.cookies["mh_session"]).id
    return NS(context=context, runtime=runtime, central=central, calls=calls, actor=actor, identity=identity,
              identity_hash=hashlib.sha256(b"google:account-a").hexdigest())
