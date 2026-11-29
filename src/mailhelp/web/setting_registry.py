"""Declarative metadata registry for web settings (Planung 9.1)."""
from __future__ import annotations

from dataclasses import dataclass

from ..config.configuration import CUSTOMER_FIELDS, LIVE_FIELDS, SETTINGS_FIELDS


@dataclass(frozen=True)
class SettingSpec:
    """Single source of truth for one configurable setting key."""

    key: str
    label: str
    help_text: str
    group: str
    live: bool
    customer: bool


def group_for_key(key: str, groups: tuple[tuple[str, tuple[str, ...]], ...]) -> str:
    for title, prefixes in groups:
        if any(key == prefix or key.startswith(prefix) for prefix in prefixes):
            return title
    return ""


def build_setting_registry(
    labels: dict[str, str],
    helps: dict[str, str],
    groups: tuple[tuple[str, tuple[str, ...]], ...],
) -> dict[str, SettingSpec]:
    """Assemble ``SettingSpec`` entries for all known ``SETTINGS_FIELDS``."""
    registry: dict[str, SettingSpec] = {}
    for key in SETTINGS_FIELDS:
        registry[key] = SettingSpec(
            key=key,
            label=labels.get(key, key),
            help_text=helps.get(key, ""),
            group=group_for_key(key, groups),
            live=key in LIVE_FIELDS,
            customer=key in CUSTOMER_FIELDS,
        )
    return registry


__all__ = ["SettingSpec", "build_setting_registry", "group_for_key"]
