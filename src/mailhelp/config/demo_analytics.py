"""Optional public-demo measurement; never used to enable tracking in customer mode."""
from pathlib import Path

import yaml
from pydantic import Field, ValidationError

from .base import ConfigModel


class DemoAnalyticsSettings(ConfigModel):
    enabled: bool = False
    measurement_id: str = Field(default="", pattern=r"^(?:G-[A-Z0-9]{6,20})?$")


def demo_measurement_id(directory: Path) -> str:
    """Fail closed on absent or invalid config while keeping the public demo available."""
    try:
        source = yaml.safe_load((directory / "config.yaml").read_text("utf-8"))
        settings = DemoAnalyticsSettings.model_validate(source["demo_analytics"])
    except (OSError, UnicodeError, yaml.YAMLError, TypeError, KeyError, ValidationError):
        return ""
    return settings.measurement_id if settings.enabled else ""
