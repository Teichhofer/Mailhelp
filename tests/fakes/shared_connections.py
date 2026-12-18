"""9.10.1/9.10.2: synthetic connection configurations shared by the connections page and notice tests."""
from __future__ import annotations

import pytest
import yaml

from mailhelp.config import Settings
from mailhelp.web.factory import WebComponents
from tests.fakes.customer_mode import signed_in
from tests.fakes.shared_profiles import settings as profile_settings

HOSTED = {"enabled": True, "service_url": "https://auth.example.test", "instance_id": "test-1",
          "certificate": "cert.pem", "key": "key.pem", "ca": "ca.pem"}
TWO_GOOGLE = [{"id": 2, "label": "Verein", "calendar_provider": "google", "google_calendar": "verein@group.test",
               "task_provider": "google_tasks"}]


def apply(profiled, cfg):
    profiled.app.configuration.active = profiled.app.settings = cfg
    (profiled.tmp_path / "config.yaml").write_text(yaml.safe_dump(cfg.model_dump(mode="json")), encoding="utf-8")


def two_google(profiled, **changes):
    cfg = profile_settings(profiled.tmp_path, target_profiles=TWO_GOOGLE, hosted_auth=HOSTED, **changes)
    raw = cfg.model_dump(mode="json")
    raw["targets"]["google_calendar"] = "primary"
    apply(profiled, Settings.model_validate(raw))


@pytest.fixture
def customer(profiled):
    web = profiled.web
    web.auth.enter_customer_mode("kunde-a")
    web.browser = signed_in(web)
    components = WebComponents(None, web.auth, lambda: "", web.site)  # type: ignore[arg-type]
    profiled.app.configuration.restricted = lambda actor: not components.authorize_operator(actor)
    return profiled


__all__ = ["HOSTED", "TWO_GOOGLE", "apply", "customer", "two_google"]
