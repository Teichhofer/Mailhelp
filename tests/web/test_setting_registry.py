"""9.1.11: consistency tests for the SettingSpec registry and split setting_help catalog."""
from __future__ import annotations

from mailhelp.config.configuration import CUSTOMER_FIELDS, LIVE_FIELDS, SETTINGS_FIELDS
from mailhelp.web.setting_help import EXTRA_HELP, SETTING_HELP, help_bubble
from mailhelp.web.setting_registry import SettingSpec, build_setting_registry, group_for_key
from mailhelp.web.settings_pages import EXTRA_LABELS, SETTING_GROUPS, SETTING_LABELS


def test_setting_registry_covers_every_settings_field_without_key_drift():
    labels = {**SETTING_LABELS, **EXTRA_LABELS}
    registry = build_setting_registry(labels, SETTING_HELP, SETTING_GROUPS)
    assert set(registry) == set(SETTINGS_FIELDS)
    for key, spec in registry.items():
        assert isinstance(spec, SettingSpec)
        assert spec.key == key
        assert spec.help_text, f"Missing help text for {key}"
        assert spec.group, f"Missing group for {key}"
        assert spec.live is (key in LIVE_FIELDS)
        assert spec.customer is (key in CUSTOMER_FIELDS)
    assert group_for_key("unknown.key", SETTING_GROUPS) == ""
    assert "push" in EXTRA_HELP and 'id="help-web-lan_access"' in help_bubble("web.lan_access", "LAN", "Info")
