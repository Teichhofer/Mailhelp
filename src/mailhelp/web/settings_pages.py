"""HTML of the settings and topic pages; no routing, no file access."""

from __future__ import annotations

from typing import Any

from ..config.configuration import LIVE_FIELDS, SETTINGS_FIELDS
from ..i18n import msg, tr
from ..runtime.credentials import CredentialSnapshot
from .credential_pages import credentials_section
from .forms import post_form
from .pages import e, notice, page_head
from .setting_help import EXTRA_HELP, help_bubble
from .setting_metadata import (
    EXTRA_LABELS as EXTRA_LABELS,
)
from .setting_metadata import (
    LEVEL_CHOICES as LEVEL_CHOICES,
)
from .setting_metadata import (
    PROVIDER_CHOICES as PROVIDER_CHOICES,
)
from .setting_metadata import (
    SERVICE_LABELS as SERVICE_LABELS,
)
from .setting_metadata import (
    SETTING_GROUPS as SETTING_GROUPS,
)
from .setting_metadata import (
    SETTING_LABELS as SETTING_LABELS,
)
from .setting_metadata import (
    SETTINGS_REGISTRY as SETTINGS_REGISTRY,
)
from .setting_metadata import (
    TEXT_SETTINGS as TEXT_SETTINGS,
)
from .setting_metadata import (
    TIMEOUT_LABELS as TIMEOUT_LABELS,
)
from .setting_metadata import (
    setting_label as setting_label,
)
from .settings_fields import (
    NO_DEFAULT as NO_DEFAULT,
)
from .settings_fields import (
    SETTING_PREFIX as SETTING_PREFIX,
)
from .settings_fields import (
    _input as _input,
)
from .settings_fields import (
    _lookup as _lookup,
)
from .settings_fields import (
    _models_table,
    _setting_row,
    _shown,
)
from .settings_fields import (
    _section as _section,
)
from .settings_fields import (
    default_value as default_value,
)
from .settings_search import search

AREAS = (
    (
        "allgemein",
        msg("Allgemein"),
        msg("Sprache, Zeitzone, Abrufintervall und Trockenlauf"),
        (msg("Mailabruf und Betrieb"),),
    ),
    (
        'benachrichtigungen',
        msg("Benachrichtigungen"),
        msg("Telegram, Tagesüberblick, Postfach-Briefings und Wiedervorlage"),
        (msg("Telegram"), msg("Tagesüberblick"), msg("Postfach-Briefings"), msg("Wiedervorlage")),
    ),
    (
        'antworten',
        msg("Antworten und Termine"),
        msg("Antwortentwürfe, persönliche Angaben, Termindauern und Ziele"),
        (msg("Antworten"), msg("Termindauern und Vorschlagsabgleich"), msg("Ziele")),
    ),
    (
        "ki",
        msg("KI und Auswertung"),
        msg("Modelle, Bildauswertung, Lernmodus, Hilfschat, Tätigkeitsberichte und Kosten"),
        (
            msg("Bildauswertung"),
            msg("Lernmodus"),
            msg("Hilfschat"),
            msg("Tätigkeitsberichte"),
            msg("Kosten und Messung"),
        ),
    ),
    (
        'daten',
        msg("Daten und Datenschutz"),
        msg("Originalanhänge, Aufbewahrung und Protokollierung"),
        (msg("Originalanhänge"), msg("Aufbewahrung"), msg("Protokollierung")),
    ),
    (
        "erweitert",
        msg("Erweitert"),
        msg("Aufrufbudget, Mailgrenzen, Zeitlimits, Wiederholungen, Weboberfläche und System"),
        (msg("Aufrufbudget und Mailgrenzen"), msg("Zeitlimits und Wiederholungen"), msg("Weboberfläche")),
    ),
)
CREDENTIALS_AREA = 'zugangsdaten'
AREA_KEYS = frozenset({key for key, *_ in AREAS} | {CREDENTIALS_AREA})
# 8.8.2: the customer's own page; its forms carry this area and lead back to it.
GENERAL_AREA, GENERAL_PATH = "kunde-allgemein", "/einstellungen/allgemein"


def settings_back(area: str) -> str:
    """Where a settings form returns to: its area, the customer page or the overview."""
    if area == GENERAL_AREA:
        return GENERAL_PATH
    return "/einstellungen?bereich=" + area if area in AREA_KEYS else "/einstellungen"
# 8.5: addresses of the former areas lead to the area that holds their settings now.
LEGACY_AREAS = {"abruf": "allgemein", "briefing": "benachrichtigungen", "system": "erweitert"}
_GROUPS = dict(SETTING_GROUPS)


def _names(group: str) -> list[str]:
    return sorted(name for name in SETTINGS_FIELDS
                  if any(name == prefix or name.startswith(prefix) for prefix in _GROUPS[group]))


def _tile(href: str, title: str, text: str, extra: str = "", kind: str = "") -> str:
    return (f'<a class="settings-tile{" " + kind if kind else ""}" href="{e(href)}"><strong>{e(title)}</strong>'
            f'<span>{e(text)}</span>{extra}</a>')


def _tiles(title: str, tiles: str, anchor: str = "") -> str:
    ident = f' id="{anchor}"' if anchor else ""
    return (f'<section class="settings-section"{ident}><h2>{e(title)}</h2>'
            f'<div class="settings-tiles">{tiles}</div></section>')


def _nav(current: str) -> str:
    entries = [("/einstellungen", msg("Übersicht"), "")] + [
        ('/einstellungen?bereich={p0}'.format(p0=f'{key}'), title, key) for key, title, *_ in AREAS
    ]
    entries.append((f'/einstellungen?bereich={CREDENTIALS_AREA}', msg("Zugangsdaten"), CREDENTIALS_AREA))
    links = "".join(f'<a href="{href}"{' aria-current="page"' if key == current else ""}>{e(title)}</a>'
                    for href, title, key in entries)
    # 8.5: on a phone one compact choice instead of nine buttons; a GET form works without JavaScript.
    options = "".join(f'<option value="{e(key)}"{" selected" if key == current else ""}>{e(title)}</option>'
                      for _href, title, key in entries)
    chooser = (f'<form method="get" action="/einstellungen" class="settings-chooser"><label>'
               f'{e(tr("Bereich"))}<select name="bereich">{options}</select></label>'
               f'<button class="button small">{e(tr("Öffnen"))}</button></form>')
    return (tr('<nav class="settings-index" aria-label="Einstellungsbereiche"><p class="eyebrow">Bereiche</p>')
            + links + "</nav>" + chooser)


def _search(query: str) -> str:
    """The search form; with JavaScript, matches appear below it while typing (5.3)."""
    return tr(
        (
            '<form method="get" action="/einstellungen" '
            'class="settings-search" role="search"><label '
            'for="settings-search">Einstellung suchen</label><div '
            'class="settings-search-row"><input id="settings-search" '
            'type="search" name="suche" value="{p0}" maxlength="80" '
            'autocomplete="off" data-live-search="/api/einstellungen/suche" '
            'aria-controls="settings-live-results" placeholder="z. B. '
            'Zeitzone, Aufbewahrung, Telegram"><button '
            'class="button">Suchen</button></div><p class="meta '
            'settings-live-status" id="settings-live-status" role="status" '
            'aria-live="polite"></p><ul class="settings-live-results" '
            'id="settings-live-results" aria-label="Sofort gefundene '
            'Einstellungen" hidden></ul></form>'
        ),
        p0=e(query),
    )


def _pending(raw: dict[str, Any] | None, active: dict[str, Any] | None, groups: tuple[str, ...]) -> int:
    names = [name for group in groups for name in _names(group)]
    return sum(_lookup(active, name) != _lookup(raw, name) for name in names) if raw is not None else 0


def _attention(raw: dict[str, Any] | None, active: dict[str, Any] | None,
               credentials: CredentialSnapshot | None) -> str:
    """8.5: what needs the user first; the accounts and areas follow below."""
    items = []
    pending = sum(_pending(raw, active, groups) for *_head, groups in AREAS)
    if pending:
        items.append(tr('<li>{p0} gespeicherte Änderungen sind noch nicht aktiv. <a href="/dienst/neu-laden">'
                        'Konfiguration neu laden</a> oder <a href="/einstellungen/neustarten">Mailhelp neu '
                        'starten</a>.</li>', p0=pending))
    missing = [item for item in credentials.fields if not item.present] if credentials is not None else []
    if missing:
        items.append(tr('<li>{p0} Zugangsdaten fehlen. <a href="/einstellungen?bereich=zugangsdaten">'
                        'Zugangsdaten ansehen</a></li>', p0=len(missing)))
    if not items:
        return notice(tr("Keine offenen Punkte: alle Einstellungen sind aktiv."), "ok")
    return (f'<section class="settings-section settings-attention"><h2>{e(tr("Handlungsbedarf"))}</h2>'
            f'<ul>{"".join(items)}</ul></section>')


# 9.10.3 (Planung 9.10, AP 12): the four areas used most come first; the others follow by task.
COMMON_TITLE = msg("Häufig genutzt")
COMMON_PATHS = ("/einstellungen/postfaecher", "/einstellungen/verbindungen",
                "/einstellungen?bereich=benachrichtigungen", "/themen")
_TASKS: tuple[tuple[str, tuple[str, ...]], ...] = (
    (msg("Auswertung und Antworten"), ("ki", "antworten")),
    (msg("Betrieb und Daten"), ("allgemein", "daten", "erweitert")))


def _area_tiles(raw: dict[str, Any] | None, active: dict[str, Any] | None) -> dict[str, str]:
    """One tile per area, with the number of saved changes that are not active yet."""
    tiles = {}
    for key, title, text, groups in AREAS:
        changed = _pending(raw, active, groups)
        badge = (tr('<em class="badge warn">{p0} {p1} ausstehend</em>', p0=f"{changed}",
                    p1=f"{(msg('Änderung') if changed == 1 else msg('Änderungen'))}") if changed else "")
        tiles[key] = _tile('/einstellungen?bereich={p0}'.format(p0=f'{key}'), title, text, badge)
    return tiles


def _overview(raw: dict[str, Any] | None, active: dict[str, Any] | None,
              credentials: CredentialSnapshot | None = None) -> str:
    counted = active is not None
    mailboxes: Any = _lookup(active, "imap.mailboxes") or [None]
    accounts: Any = _lookup(active, "iserv.accounts") or []
    areas = _area_tiles(raw, active)
    body = _attention(raw, active, credentials) + _tiles(
        COMMON_TITLE,
        _tile("/einstellungen/postfaecher", msg("Postfächer"),
              (tr("{p0} eingerichtet · ", p0=f"{len(mailboxes)}") if counted else "")
              + msg("hinzufügen, prüfen und anpassen"))
        # 9.10.1: every connection with state, target and repair on one page
        + _tile("/einstellungen/verbindungen", msg("Verbindungen"),
                msg("Zustand, Ziel und Reparatur aller Verbindungen je Konto und Profil"))
        + areas["benachrichtigungen"]
        + _tile("/themen", msg("Themen"), msg("Relevante und irrelevante Themen")),
        "haeufig",
    )
    body += _tiles(
        msg("Konten und Zugänge"),
        _tile("/einstellungen/iserv", msg("IServ-Konten"),
              (tr("{p0} eingerichtet · ", p0=f"{len(accounts)}") if counted else "") + msg("Elternbriefe abrufen"))
        + _tile("/einstellungen/zielprofile", msg("Kalender und Aufgaben"),
                msg("Zielprofile: Kalender und Aufgabenlisten je Postfach"))
        + _tile('/einstellungen?bereich={p0}'.format(p0=f'{CREDENTIALS_AREA}'), msg("Zugangsdaten"),
                msg("Passwörter und API-Schlüssel"))
        # 6.2.9: one entry for every read-only check (diagnosis per service and the whole self-test).
        + _tile("/diagnose", msg("Verbindungen prüfen"), msg("Lesend prüfen: einzelne Dienste oder alles auf einmal")),
    )
    # 6.2.9: profile and delivery history are part of "Benachrichtigungen"; devices are in the main navigation.
    senders = (_tile("/einstellungen/absender", msg("Absender-Regeln"), msg("Ignorieren, VIP-Absender und Ausnahmen"))
               # 9.11.3: personal instructions to the AI.
               + _tile("/einstellungen/ki-anweisungen", msg("KI-Anweisungen"),
                       msg("Wünsche an die KI je Postfach, mit Fassungen und Vorschau")))
    for index, (title, keys) in enumerate(_TASKS):
        body += _tiles(title, "".join(areas[key] for key in keys) + (senders if index == 0 else ""))
    body += _tiles(
        "System",
        (
            _tile("/ansicht", msg("Ansicht"), msg("Darstellung und eigene Reihenfolge der Navigation"))
            + _tile("/einrichtung", msg("Einrichtung"), msg("Verbindungen Schritt für Schritt einrichten"))
            + _tile(
                "/einstellungen/neustarten", msg("Mailhelp neu starten"), msg("Kontrollierter Neustart mit Bestätigung")
            )
            + _tile(
                "/dienst/neu-laden", msg("Konfiguration neu laden"), msg("Verbindungen ohne Prozessneustart wechseln")
            )
            + _tile(
                "/einstellungen/beenden", msg("Mailhelp beenden"), msg("Dienst kontrolliert anhalten"), kind="danger"
            )
        ),
    )
    return body


def _area(key: str, raw: dict[str, Any] | None, active: dict[str, Any] | None, revision: str, csrf: str,
          models: list[tuple[str, str, str, str]], push: str) -> str:
    groups = next(groups for name, _title, _text, groups in AREAS if name == key)
    body = ""
    if key == "daten":
        body += '<p><a class="button" href="/datenschutz">' + tr("Gespeicherte Daten und Löschfristen") + '</a></p>'
    elif key == "benachrichtigungen":
        body += (
            tr(
                '<p class="settings-shortcuts"><a class="button small" '
                'href="/einstellungen/benachrichtigungen">Benachrichtigungsprofil:'
                ' Ruhezeiten und Kanäle</a> <a class="button small" '
                'href="/benachrichtigungen">Zustellhistorie</a></p>'
            )
            + push
        )
    elif key == "ki":
        body += (
            tr('<section class="settings-section"><div class="setting-row"><h2>Modelle (nur lesend)</h2>')
            + help_bubble("models", msg("Modelle"), EXTRA_HELP["models"])
            + "</div>"
            + _models_table(models)
            + "</section>"
        )
    elif key == "erweitert":
        body += tr(
            '<p class="settings-shortcuts"><a class="button small" '
            'href="/geraete">Geräte</a> <a class="button small" '
            'href="/einstellungen/neustarten">Mailhelp neu starten</a> <a '
            'class="button small danger" '
            'href="/einstellungen/beenden">Mailhelp beenden</a></p>'
        )
    if raw is None:
        return body + notice(tr("Konfigurationsdienst nicht verfügbar."), "warn")
    return body + "".join(_section(group, raw, active, revision, csrf, key) for group in groups)


def _found(query: str, raw: dict[str, Any] | None, active: dict[str, Any] | None, revision: str, csrf: str) -> str:
    """5.3: the full result page of the shared search; same matches and order as the live search."""
    if raw is None:
        return notice(tr("Konfigurationsdienst nicht verfügbar."), "warn")
    results = search(query)
    if not results:
        return notice(tr("Keine Einstellung zu „{p0}“ gefunden.", p0=query), "info")
    areas = {title: key for key, title, *_ in AREAS}
    rows = "".join(
        tr('<p class="meta">Bereich <a href="/einstellungen?bereich={p0}">{p1}</a> · {p2}</p>',
           p0=areas[item.area], p1=e(item.area), p2=e(item.group))
        + _setting_row(item.key, raw, active, revision, csrf)
        for item in results if item.key is not None and item.path == "Weboberfläche"
    )
    pages = "".join(f'<li><a href="{e(item.href)}">{e(item.label)}</a> '
                    f'<span class="meta">{e(item.path)} · {e(item.summary)}</span></li>'
                    for item in results if item.path != "Weboberfläche")
    count = len(results)
    body = tr('<p class="meta" role="status">{p0} Treffer für „{p1}“</p>', p0=count, p1=e(query))
    if rows:
        body += tr('<section class="settings-section"><h2>Einstellungen</h2>{p0}</section>', p0=rows)
    if pages:
        body += tr(
            ('<section class="settings-section"><h2>Seiten</h2><ul class="search-pages">{p0}</ul></section>'),
            p0=f"{pages}",
        )
    return body


def settings_page(models: list[tuple[str, str, str, str]], raw: dict[str, Any] | None,
                  active: dict[str, Any] | None, revision: str, csrf: str,
                  credentials: CredentialSnapshot | None = None, area: str = "", query: str = "",
                  push: str = "") -> str:
    """The overview, one area or search results; *area* is empty or one of :data:`AREA_KEYS`."""
    query = query.strip()
    titles = {key: (title, text) for key, title, text, _groups in AREAS}
    titles[CREDENTIALS_AREA] = (msg("Zugangsdaten"), msg("Passwörter und API-Schlüssel"))
    if area and not query:
        # 8.5: the area is the page title; the eyebrow and the back link name where it belongs.
        title, text = titles[area]
        body = page_head(title, msg("Einstellungen"), text, back=("/einstellungen", msg("Alle Einstellungen")))
    else:
        body = page_head(
            msg("Einstellungen"),
            msg("Verwaltung"),
            tr(
                "Konten verbinden, allgemeine Regeln festlegen und gezielt je "
                "Postfach anpassen. Jede Änderung wird vor dem Speichern noch "
                "einmal angezeigt."
            ),
        ) + tr('<p><a class="button" href="/hilfe">Hilfe zu Einstellungen</a></p>')
    if query:
        content = _search(query) + _found(query, raw, active, revision, csrf)
    elif area == CREDENTIALS_AREA:
        content = credentials_section(credentials, csrf)
    elif area:
        content = _search("") + _area(area, raw, active, revision, csrf, models, push)
    else:
        content = _search("") + _overview(raw, active, credentials)
    return (body + '<div class="settings-layout">' + (_nav("" if query else area) if area or query else "")
            + '<div class="settings-values">' + content + "</div></div>")


def _warnings(name: str, value: object) -> str:
    """Consequences that need attention before a value is taken over."""
    body = ""
    if name.startswith("retention."):
        body += notice(tr("Aufbewahrung kann Inhalte unwiderruflich entfernen."), "warn")
    if (
        name in {"logging.llm.include_requests", "logging.llm.include_responses", "learning.decision_llm_content"}
        and value is True
    ):
        body += notice(tr("Inhaltslogging speichert vollständige LLM-Inhalte einschließlich Maildaten."), "warn")
    if name == "test_mode" and value is False:
        body += notice(tr("Produktivbetrieb: ausdrücklich bestätigte Aktionen können extern angelegt werden."), "warn")
    return body


def _compared(name: str, old_value: object, value: object) -> tuple[str, str]:
    old_text = str(old_value) if name in TEXT_SETTINGS and old_value else _shown(name, old_value)
    new_text = str(value) if name in TEXT_SETTINGS and value else _shown(name, value)
    return old_text, new_text


def settings_confirmation(form: dict[str, str], route: str, csrf: str,
                          raw: dict[str, Any], value: object) -> str:
    """The explicit second step before a setting is written."""
    name = form["name"]
    timing = (
        msg("Wird an der nächsten sicheren Stelle übernommen.")
        if name.split(".")[0] in LIVE_FIELDS
        else msg("Wird nach einem Neustart verwendet.")
    )
    body = tr("<h1>Änderung bestätigen</h1><h2>{p0}</h2><p>{p1}</p>", p0=e(setting_label(name)), p1=timing)
    body += _warnings(name, value)
    hidden: dict[str, Any] = {key: value for key, value in form.items() if key not in {"csrf", "key", "confirm"}}
    old_text, new_text = _compared(name, _lookup(raw, name), value)
    body += tr(
        (
            '<dl class="facts-table"><dt>Bisher gespeichert</dt><dd '
            'class="compare-text">{p0}</dd><dt>Neu</dt><dd '
            'class="compare-text">{p1}</dd></dl>'
        ),
        p0=e(old_text),
        p1=e(new_text),
    )
    return body + post_form(route, csrf, "", msg("Änderung ausdrücklich speichern"), confirm="yes", **hidden)


def settings_review(patch: dict[str, Any], texts: dict[str, str], expected_hash: str, csrf: str,
                    raw: dict[str, Any], area: str, route: str = "/einstellungen/speichern") -> str:
    """8.5: all changes of one section form; one confirmation takes them over together."""
    rows = ""
    for name, value in patch.items():
        old_text, new_text = _compared(name, _lookup(raw, name), value)
        timing = msg("sofort") if name.split(".")[0] in LIVE_FIELDS else msg("nach Neustart")
        rows += (f'<tr><th scope="row">{e(setting_label(name))}</th><td class="compare-text">{e(old_text)}</td>'
                 f'<td class="compare-text">{e(new_text)}</td><td>{e(timing)}</td></tr>')
    count = len(patch)
    body = (tr("<h1>Änderungen prüfen</h1><p>{p0} Änderung wird übernommen.</p>", p0=count) if count == 1
            else tr("<h1>Änderungen prüfen</h1><p>{p0} Änderungen werden gemeinsam übernommen.</p>", p0=count))
    body += "".join(_warnings(name, value) for name, value in patch.items())
    body += (f'<div class="table-scroll" tabindex="0" role="region" aria-label="{e(tr("Änderungen"))}">'
             f'<table class="settings-review"><thead><tr><th scope="col">'
             f'{e(tr("Einstellung"))}</th><th scope="col">{e(tr("Bisher"))}</th><th scope="col">{e(tr("Neu"))}'
             f'</th><th scope="col">{e(tr("Wirkt"))}</th></tr></thead><tbody>{rows}</tbody></table></div>')
    hidden = {SETTING_PREFIX + name: texts[name] for name in patch}
    back = settings_back(area)
    return (body + post_form(route, csrf, "", msg("Änderungen ausdrücklich speichern"),
                             primary=True, confirm="yes", expected_hash=expected_hash, bereich=area, **hidden)
            + f'<p><a href="{e(back)}">{e(tr("Abbrechen und zurück"))}</a></p>')
