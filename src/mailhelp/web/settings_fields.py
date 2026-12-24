"""Field, row and section HTML renderers for web settings (Planung 9.1)."""
from __future__ import annotations

import json
import secrets
from typing import Any

from pydantic import BaseModel

from ..config import Settings
from ..config.configuration import LIVE_FIELDS
from ..config.follow_ups import RULE_FIELDS
from ..i18n import msg, tr
from .forms import field, post_form, select
from .pages import e
from .setting_help import SETTING_HELP, help_bubble
from .setting_metadata import (
    LEVEL_CHOICES,
    PROVIDER_CHOICES,
    SERVICE_LABELS,
    TEXT_SETTINGS,
    TIMEOUT_LABELS,
    setting_label,
)
from .setting_metadata import (
    group_setting_names as _names,
)
from .settings_search import anchor

# Lists of short values entered as one comma separated line (10.2.0: also the follow-up stages).
LIST_SETTINGS = frozenset({"briefings.times", *(f"follow_ups.{name}" for name in RULE_FIELDS)})


def _lookup(values: dict[str, Any] | None, name: str) -> object:
    for part in name.split("."):
        values = values.get(part) if isinstance(values, dict) else None
    return values


def _shown(name: str, value: object) -> str:
    """A readable value; target IDs are masked, missing values marked."""
    if value is None or value == "":
        return msg("nicht gesetzt")
    if name in TEXT_SETTINGS:
        line = " ".join(str(value).split())
        return line if len(line) <= 60 else line[:59] + "…"
    if isinstance(value, bool):
        return "ja" if value else msg("nein")
    text = str(value)
    if name in PROVIDER_CHOICES:
        return dict(PROVIDER_CHOICES[name]).get(text, text)
    if name.startswith("targets.") and len(text) > 8:
        return f"{text[:3]}…{text[-3:]}"
    return text


def _input(name: str, saved: object, raw: dict[str, Any] | None = None, *, key: str = "value",
           label: str | None = None) -> str:
    """The control of one setting; *key* is the form field (8.5: ``setting:<name>`` in section forms)."""
    label = label or msg("Neuer Wert")
    if name in LIST_SETTINGS:
        return field(key, label, ", ".join(saved if isinstance(saved, list) else []))
    if name == "briefings.mailbox":
        boxes = (raw or {}).get("imap", {}).get("mailboxes") or [{"id": 1, "label": "Standard"}]
        options = [("default", msg("Erstes aktives Postfach"))] + [
            (str(box["id"]), box["label"]) for box in boxes if box.get("enabled", True)
        ]
        return select(key, label, str(saved or "default"), options)
    if name in TEXT_SETTINGS:
        return (f'<label>{label}<textarea name="{e(key)}" rows="6" maxlength="2000">{e(saved or "")}</textarea>'
                f'</label><p class="meta">{e(TEXT_SETTINGS[name])}</p>')
    if isinstance(saved, bool):
        return select(key, label, json.dumps(saved), [("true", msg("Ja")), ("false", msg("Nein"))])
    if name.endswith(".level"):
        return select(key, label, saved, [(level, level) for level in LEVEL_CHOICES])
    if name in PROVIDER_CHOICES:
        return select(key, label, saved, list(PROVIDER_CHOICES[name]))
    if name == "targets.calendar_reminder_minutes":
        shown = "" if saved is None else saved
        inactive = (raw or {}).get("targets", {}).get("calendar_reminder_enabled") is False
        off = tr("Kalendererinnerung ist aktuell deaktiviert; dieser Minutenwert bleibt als Vorbereitung gespeichert.")
        hint = f'<p class="meta">{e(off)}</p>' if inactive else ""
        return (f'<label>{label}<input type="number" min="0" max="1440" step="1" name="{e(key)}" '
                f'value="{e(shown)}" required></label>{hint}')
    kind = "number" if isinstance(saved, (int, float)) else "text"
    step = ' step="any"' if kind == "number" else ""
    shown = "" if saved is None else saved
    # 8.5: an optional value may stay empty; required would block the whole section form.
    required = "" if saved is None else " required"
    return (f'<label>{label}<input type="{kind}"{step} name="{e(key)}" value="{e(shown)}" '
            f'maxlength="200"{required}></label>')


def _models_table(models: list[tuple[str, str, str, str]]) -> str:
    if not models:
        return tr('<p class="meta">Keine Modellangaben verfügbar.</p>')
    return (
        tr(
            
                '<div class="table-scroll"><table><thead><tr><th>Schritt</th><th>Modell</th>'
                "<th>Parameter</th><th>Quelle</th></tr></thead><tbody>"
            
        )
        + "".join(
            f"<tr><td>{e(step)}</td><td>{e(model)}</td><td>{e(parameters or '—')}</td><td>{e(source)}</td></tr>"
            for step, model, parameters, source in models
        )
        + "</tbody></table></div>"
    )


def _setting_row(name: str, raw: dict[str, Any], active: dict[str, Any] | None, revision: str, csrf: str) -> str:
    current, saved = _lookup(active, name), _lookup(raw, name)
    live = name.split(".")[0] in LIVE_FIELDS
    if current == saved:
        state = msg("aktiv")
    else:
        state = (
            msg("gespeichert – wird an der nächsten sicheren Stelle übernommen")
            if live
            else msg("gespeichert – wirkt erst nach einem Neustart")
        )
    timing = msg("sofort nach dem Speichern") if live else msg("beim nächsten Start")
    form = post_form(
        "/einstellungen/speichern", csrf, _input(name, saved, raw), msg("Prüfen"), name=name, expected_hash=revision
    )
    return (
        tr(
            (
                '<div class="setting-row" id="{p0}"><details '
                'class="setting"><summary><span>{p1}</span><strong>{p2}</strong></'
                'summary><p class="meta">Gespeichert: {p3} · {p4} · Änderungen '
                "wirken {p5}.</p>{p6}</details>"
            ),
            p0=anchor(name),
            p1=e(setting_label(name)),
            p2=e(_shown(name, current)),
            p3=e(_shown(name, saved)),
            p4=e(state),
            p5=e(timing),
            p6=form,
        )
        + help_bubble(name, setting_label(name), SETTING_HELP[name])
        + tr('<a class="ask-help" href="/hilfe?einstellung={p0}">Dazu fragen</a></div>', p0=e(name))
    )


NO_DEFAULT = object()
# 8.5: section forms send each value as ``setting:<name>``; the prefix keeps them apart from the form's own fields.
SETTING_PREFIX = "setting:"


def default_value(name: str) -> object:
    """The value a missing setting takes, as JSON; :data:`NO_DEFAULT` for required settings."""
    model: Any = Settings
    value: Any = NO_DEFAULT
    for part in name.split("."):
        if model is None:  # below a plain default value (a dictionary)
            value = value.get(part, NO_DEFAULT) if isinstance(value, dict) else NO_DEFAULT
            if value is NO_DEFAULT:
                return NO_DEFAULT
            continue
        info = model.model_fields.get(part)
        if info is None:
            return NO_DEFAULT
        if info.is_required():
            # A required section still gives its own fields defaults (e.g. ``limits``).
            section = info.annotation
            if not (isinstance(section, type) and issubclass(section, BaseModel)):
                return NO_DEFAULT
            model = section
            continue
        default = info.get_default(call_default_factory=True)
        if isinstance(default, BaseModel):
            model, value = type(default), default.model_dump(mode="json")
        else:
            model, value = None, default
    return value


def _badges(name: str, raw: dict[str, Any], active: dict[str, Any] | None) -> str:
    saved, current = _lookup(raw, name), _lookup(active, name)
    live = name.split(".")[0] in LIVE_FIELDS
    parts = [msg("wirkt sofort") if live else msg("wirkt nach Neustart")]
    default = default_value(name)
    if default is not NO_DEFAULT:
        parts.append(msg("Standard") if saved == default
                     else tr("angepasst (Standard: {p0})", p0=_shown(name, default)))
    if active is not None and current != saved:
        parts.append(msg("gespeichert, noch nicht aktiv"))
    return " · ".join(e(part) for part in parts)


def _field_row(name: str, raw: dict[str, Any], active: dict[str, Any] | None) -> str:
    """One labelled control of a section form with its effect, default state and help."""
    saved = _lookup(raw, name)
    label = setting_label(name)
    default = default_value(name)
    reset = ""
    if default is not NO_DEFAULT and saved != default:
        reset = (f'<button class="button small link-button" name="zuruecksetzen" value="{e(name)}">'
                 f'{e(tr("Auf Standard zurücksetzen"))}</button>')
    return (
        f'<div class="setting-field" id="{anchor(name)}">'
        + _input(name, saved, raw, key=SETTING_PREFIX + name, label=label)
        + help_bubble(name, label, SETTING_HELP[name])
        + f'<p class="meta setting-badges">{_badges(name, raw, active)} · '
        + f'<a class="ask-help" href="/hilfe?einstellung={e(name)}">{e(tr("Dazu fragen"))}</a></p>'
        + reset
        + f'<details class="setting-technical"><summary>{e(tr("Technische Details"))}</summary>'
        + f'<p class="meta"><code>{e(name)}</code> · {e(tr("gespeichert"))}: {e(_shown(name, saved))} · '
        + f'{e(tr("aktiv"))}: {e(_shown(name, _lookup(active, name)))}</p></details></div>'
    )


def _timeouts_table(names: list[str], raw: dict[str, Any], active: dict[str, Any] | None) -> str:
    """8.5: the timeouts of all services as one table: a row per service, a column per value."""
    services = sorted({name.split(".")[1] for name in names}, key=lambda service: str(SERVICE_LABELS[service]))
    head = "".join(f'<th scope="col">{e(TIMEOUT_LABELS[key])}</th>' for key in TIMEOUT_LABELS)
    rows = ""
    for service in services:
        cells = ""
        for key in TIMEOUT_LABELS:
            name = f"timeouts.{service}.{key}"
            value = _lookup(raw, name)
            identity = "help-" + name.replace(".", "-")
            cells += (f'<td><input type="number" step="any" name="{e(SETTING_PREFIX + name)}" value="{e(value)}" '
                      f'aria-label="{e(setting_label(name))}" aria-describedby="{e(identity)}" id="{anchor(name)}" '
                      f'required><span class="visually-hidden" id="{e(identity)}">{e(SETTING_HELP[name])}</span></td>')
        rows += f'<tr><th scope="row">{e(SERVICE_LABELS[service])}</th>{cells}</tr>'
    pending = [f"{setting_label(name)}: {_shown(name, _lookup(raw, name))}" for name in names
               if active is not None and _lookup(active, name) != _lookup(raw, name)]
    note = (f'<p class="meta">{e(tr("Gespeichert, noch nicht aktiv"))}: {e("; ".join(pending))}</p>'
            if pending else "")
    # A scrolling wrapper is reachable by keyboard (axe: scrollable-region-focusable).
    return (f'<div class="table-scroll" tabindex="0" role="region" aria-label="{e(tr("Zeitlimits"))}">'
            f'<table class="timeouts-table"><thead><tr><th scope="col">'
            f'{e(tr("Dienst"))}</th>{head}</tr></thead><tbody>{rows}</tbody></table></div>'
            f'<p class="meta">{e(tr("Zeitlimits und Wartezeiten in Sekunden; wirken nach einem Neustart."))}</p>'
            + note)


def _section(group: str, raw: dict[str, Any], active: dict[str, Any] | None, revision: str, csrf: str,
             area: str, names: list[str] | None = None, action: str = "/einstellungen/speichern") -> str:
    """8.5: one form per section; only changed values are taken over on the review page.

    8.8.2: *names* and *action* give the customer page ``/einstellungen/allgemein`` its own form.
    """
    names = _names(group) if names is None else names
    timeouts = [name for name in names if name.startswith("timeouts.")]
    fields = "".join(_field_row(name, raw, active) for name in names if name not in timeouts)
    if timeouts:
        fields += _timeouts_table(timeouts, raw, active)
    bar = (f'<div class="settings-savebar" data-settings-savebar><span class="meta" data-settings-changes '
           f'role="status" aria-live="polite"></span><button class="button primary">{e(tr("Änderungen prüfen"))}'
           f'</button></div>')
    hidden = (field("csrf", "", csrf, hidden=True) + field("key", "", secrets.token_hex(16), hidden=True)
              + field("expected_hash", "", revision, hidden=True) + field("bereich", "", area, hidden=True))
    return (f'<section class="settings-section"><h2>{e(group)}</h2><form method="post" '
            f'action="{action}" class="stack settings-form" data-settings-form>{hidden}'
            f'{fields}{bar}</form></section>')


# Areas of /einstellungen?bereich=…: (key, title, description, groups of SETTING_GROUPS).
# 8.5: grouped by the user's tasks; rarely needed values are under "Erweitert".

__all__ = [
    "NO_DEFAULT",
    "SETTING_PREFIX",
    "_badges",
    "_field_row",
    "_input",
    "_lookup",
    "_models_table",
    "_section",
    "_setting_row",
    "_shown",
    "_timeouts_table",
    "default_value",
]
