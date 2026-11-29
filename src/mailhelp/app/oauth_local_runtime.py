"""Composition of OAuth activation when no web interface is running."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ..config import load_all
from ..config.configuration import ConfigurationService
from ..logging import NullLogger
from ..runtime.setup import SetupService
from .oauth_profile_runtime import ProfileOAuthRuntime


class LocalAdminAuth:
    instance = None

    def active(self, actor: str) -> bool:
        return False

    def is_operator(self, actor: str) -> bool:
        return False


@dataclass
class LocalActivationSite:
    logger: Any
    auth: LocalAdminAuth


def local_runtime(directory: Path, store: Any, app: Any = None) -> ProfileOAuthRuntime:
    cfg = app.settings if app is not None else load_all(directory)[0]
    configuration = ConfigurationService(directory, store, cfg, lambda actor: False, lambda cfg: None)
    if app is not None:
        app.configuration = configuration
    site = LocalActivationSite(app.logger if app is not None else NullLogger(), LocalAdminAuth())
    runtime = ProfileOAuthRuntime(site, SetupService(configuration), directory, store, app)
    runtime.credentials = lambda cfg: load_all(directory)[1]
    return runtime
