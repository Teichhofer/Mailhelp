"""8.7.6 (AP4a): the settings overview of a customer session – only the customer's own areas.

The operator page (``/einstellungen`` with areas, search and credentials) stays operator only; a
customer always gets this overview, whatever ``bereich`` or ``suche`` the address carries.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from ..i18n import msg, tr
from .pages import e, notice, page_head
from .settings_pages import COMMON_TITLE, GENERAL_AREA, GENERAL_PATH, _section

# 8.8.2 (Planung 8.8 AP2): the customer's personal values; all of them are customer fields.
GENERAL_FIELDS = (
    "language", "timezone", "personal_info",
    "event_defaults.video_duration_minutes", "event_defaults.in_person_duration_minutes",
    "targets.calendar_reminder_enabled", "targets.calendar_reminder_minutes",
    "drafts.enabled", "drafts.folder", "smart_reply", "auto_draft",
    "briefings.enabled", "briefings.times", "briefings.mailbox", "briefings.skip_empty",
    "daily_briefing.include_calendar", "daily_briefing.include_open", "daily_briefing.include_tasks",
)

# 9.10.3 (Planung 9.10, AP 12): the four areas used most first, the others by task; every address stays.
COMMON = (
    ("/einstellungen/postfaecher", msg("Postfächer"),
     msg("Eigene Postfächer, Abrufordner und Regeln je Postfach.")),
    ("/einstellungen/verbindungen", msg("Verbindungen"),
     msg("Zustand, Ziel und Reparatur deiner Postfächer, Kalender und Aufgabenlisten.")),
    ("/benachrichtigungen", msg("Benachrichtigungen"), msg("Kanäle, Zeiten und Push-Mitteilungen.")),
    ("/themen", msg("Themen"), msg("Was für dich relevant ist und was ausgeblendet wird.")),
)
GROUPS = (
    (msg("Kalender, Antworten und Regeln"), (
        (GENERAL_PATH, msg("Allgemein"),
         msg("Sprache, Zeitzone, persönliche Angaben, Termindauern, Kalendererinnerung, Entwürfe und Briefings.")),
        ("/einstellungen/zielprofile", msg("Zielprofile"),
         msg("Kalender und Aufgabenlisten, in die bestätigte Vorschläge eingetragen werden.")),
        ("/einstellungen/absender", msg("Absender-Regeln"),
         msg("Absender und Domains immer zulassen oder ignorieren.")),
        ("/einstellungen/ki-anweisungen", msg("KI-Anweisungen"),
         msg("Deine Wünsche an die KI, für alle Postfächer oder eines, mit allen Fassungen.")),
        ("/lernen", msg("Lernen"), msg("Themen und Regeln aus Postfach und Entscheidungen vorschlagen lassen.")),
    )),
    (msg("Konto und Verbrauch"), (
        ("/ansicht", msg("Ansicht"), msg("Darstellung und eigene Reihenfolge der Navigation.")),
        ("/datenschutz", msg("Datenschutz"), msg("Gespeicherte Daten und Löschfristen")),
        ("/verbrauch", msg("Verbrauch"), msg("Verbrauchte Punkte nach Tag und Schritt.")),
        ("/geraete", msg("Geräte"), msg("Angemeldete Geräte ansehen und abmelden.")),
        ("/einstellungen/web-passwort", msg("Web-Passwort"), msg("Anmeldung mit Passwort festlegen oder ändern.")),
    )),
)
AREAS = COMMON + tuple(area for _title, areas in GROUPS for area in areas)


def customer_settings_page(available: Callable[[str], bool] | None = None) -> str:
    """8.8.5: an area the instance does not offer (the demo) is an info card without a link."""
    def card(href: str, title: str, text: str) -> str:
        if available is None or available(href):
            return (f'<section class="card"><h3><a href="{href}">{e(tr(title))}</a></h3>'
                    f'<p class="meta">{e(tr(text))}</p></section>')
        return (f'<section class="card info-card"><h3>{e(tr(title))}</h3><p class="meta">{e(tr(text))}</p>'
                f'<p class="hint">{e(tr("In deiner eigenen Mailhelp-Instanz verfügbar – in der Demo deaktiviert."))}'
                "</p></section>")

    def group(title: str, areas: tuple[tuple[str, str, str], ...], anchor: str = "") -> str:
        ident = f' id="{anchor}"' if anchor else ""
        return (f'<section class="settings-group"{ident}><h2>{e(tr(title))}</h2>'
                + "".join(card(*area) for area in areas) + "</section>")

    body = group(COMMON_TITLE, COMMON, "haeufig") + "".join(group(title, areas) for title, areas in GROUPS)
    return (page_head(tr("Einstellungen"), tr("Verwaltung"),
                      tr("Deine Bereiche. Zugangsdaten, Modelle und den Betrieb verwaltet der Betreiber."))
            + body)


def customer_general_page(raw: dict[str, Any] | None, active: dict[str, Any] | None, revision: str, csrf: str) -> str:
    """One form with the customer's own values; it is checked and confirmed like every settings section."""
    head = page_head(tr("Allgemein"), tr("Einstellungen"),
                     tr("Deine persönlichen Werte. Sie werden nach dem Prüfen ausdrücklich gespeichert."))
    if raw is None:
        return head + notice(tr("Konfigurationsdienst nicht verfügbar."), "warn")
    return head + _section(tr("Allgemein"), raw, active, revision, csrf, GENERAL_AREA, list(GENERAL_FIELDS),
                           GENERAL_PATH)


__all__ = ["AREAS", "COMMON", "GENERAL_FIELDS", "GROUPS", "customer_general_page", "customer_settings_page"]
