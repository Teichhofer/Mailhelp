"""Labels, groups, choices and SettingSpec registry for web settings (Planung 9.1)."""
from __future__ import annotations

from ..config.configuration import SETTINGS_FIELDS
from ..i18n import msg
from .setting_help import SETTING_HELP
from .setting_registry import build_setting_registry

SETTING_LABELS = {
    "poll_interval_seconds": msg("Abrufintervall (Sekunden)"),
    "timezone": msg("Zeitzone"),
    "language": msg("Sprache der Oberfläche"),
    "test_mode": msg("Trockenlauf"),
    "limits.llm_calls_per_minute": msg("KI-Aufrufe pro Minute"),
    "limits.max_mail_bytes": msg("Maximale Mailgröße (Bytes)"),
    "limits.max_attachment_bytes": msg("Texterkennung: maximale Anhanggröße (Bytes)"),
    "limits.max_llm_payload_bytes": msg("Maximale KI-Anfragegröße (Bytes)"),
    "retention.full_mail_days": msg("Mailtexte aufbewahren (Tage)"),
    "retention.debug_llm_days": msg("KI-Diagnosedaten aufbewahren (Tage)"),
    "retention.analysis_days": msg("Analysen aufbewahren (Tage)"),
    "retention.history_days": msg("Verlauf aufbewahren (Tage)"),
    "metrics.ollama_power_watts": msg("Ollama-Leistung (Watt)"),
    "metrics.electricity_eur_per_kwh": msg("Strompreis (EUR/kWh)"),
    "metrics.retention_days": msg("Einzelmessungen aufbewahren (Tage)"),
    "metrics.enabled": msg("Metrikerfassung aktivieren"),
    "personal_info": msg("Persönliche Angaben für Antworten"),
}
# Free text settings: edited in a text area and never parsed as JSON.
TEXT_SETTINGS = {
    "personal_info": (
        msg(
            "Zum Beispiel Name, Rolle, Signatur oder gewünschte Anrede. Die Angaben gehen "
            "nur in Antwort-Entwürfe ein und werden dafür an das KI-Modell übergeben."
        )
    )
}
SETTING_GROUPS = (
    (msg("Mailabruf und Betrieb"), ("poll_interval_seconds", "timezone", "language", "test_mode", "imap.")),
    (msg("Antworten"), ("personal_info", "smart_reply", "auto_draft", "drafts.")),
    ("Telegram", ("telegram.",)),
    (msg("Bildauswertung"), ("vision.",)),
    (msg("Tagesüberblick"), ("daily_briefing.",)),
    (msg("Postfach-Briefings"), ("briefings.",)),
    (msg("Wiedervorlage"), ("follow_ups.",)),
    (msg("Tätigkeitsberichte"), ("activity_report.",)),
    (msg("Lernmodus"), ("learning.",)),
    (msg("Hilfschat"), ("help_chat.",)),
    (msg("Weboberfläche"), ("web.",)),
    (msg("Termindauern und Vorschlagsabgleich"), ("event_defaults.", "proposal_reconciliation.")),
    (msg("Ziele"), ("targets.",)),
    (msg("Originalanhänge"), ("attachments.",)),
    (msg("Aufrufbudget und Mailgrenzen"), ("limits.",)),
    (msg("Zeitlimits und Wiederholungen"), ("timeouts.", "retries.")),
    (msg("Aufbewahrung"), ("retention.",)),
    (msg("Protokollierung"), ("logging.",)),
    (msg("Kosten und Messung"), ("metrics.",)),
)
SERVICE_LABELS = {
    "imap": msg("IMAP"),
    "telegram": msg("Telegram"),
    "openrouter": msg("OpenRouter"),
    "ollama": msg("Ollama"),
    "todoist": msg("Todoist"),
    "google_calendar": msg("Google Kalender"),
    "caldav": msg("CalDAV"),
    "microsoft": msg("Microsoft 365"),
    "google_tasks": msg("Google Tasks"),
    "notion": msg("Notion"),
}
TIMEOUT_LABELS = {
    "timeout_seconds": msg("Zeitlimit (s)"),
    "retries": msg("Wiederholungen"),
    "initial_backoff_seconds": msg("erste Wartezeit (s)"),
    "max_backoff_seconds": msg("längste Wartezeit (s)"),
}
EXTRA_LABELS = {
    "event_defaults.video_duration_minutes": msg("Standarddauer Videokonferenz (Minuten)"),
    "event_defaults.in_person_duration_minutes": msg("Standarddauer Präsenztermin (Minuten)"),
    "proposal_reconciliation.max_semantic_candidates": msg("Abgleich: höchstens KI-Kandidaten"),
    "targets.todoist_project": msg("Todoist-Projekt"),
    "targets.google_calendar": msg("Google-Kalender"),
    "targets.calendar_provider": msg("Kalenderdienst"),
    "targets.task_provider": msg("Aufgabendienst"),
    "targets.caldav_calendar_url": msg("CalDAV-Kalender (Adresse)"),
    "targets.caldav_task_url": msg("CalDAV-Aufgabenliste (Adresse)"),
    "targets.outlook_calendar": msg("Outlook-Kalender"),
    "targets.microsoft_todo_list": msg("Microsoft-To-Do-Liste"),
    "targets.microsoft_tenant": msg("Microsoft-Mandant"),
    "targets.google_tasks_list": msg("Google-Tasks-Liste"),
    "targets.calendar_reminder_enabled": msg("Kalendererinnerung hinzufügen"),
    "targets.calendar_reminder_minutes": msg("Minuten vor Beginn"),
    "attachments.store_originals": msg("Originale speichern"),
    "attachments.max_original_bytes": msg("Höchstgröße je Datei (Bytes)"),
    "attachments.max_total_bytes": msg("Höchstgröße je Mail (Bytes)"),
    "logging.console.level": msg("Konsole: Mindeststufe"),
    "logging.file.level": msg("Logdatei: Mindeststufe"),
    "logging.llm.include_requests": msg("KI-Anfragen vollständig protokollieren"),
    "logging.llm.include_responses": msg("KI-Antworten vollständig protokollieren"),
    "metrics.usd_per_eur": msg("Wechselkurs (USD je EUR)"),
    "metrics.exchange_rate_date": msg("Wechselkurs vom"),
    "metrics.warning_points_per_day": msg("Verbrauchshinweis ab (Punkte je Tag)"),
    "retries.interpretation_attempts": msg("Antworten verstehen: Versuche"),
    "retries.interpretation_backoff_seconds": msg("Antworten verstehen: Wartezeit (s)"),
    "retries.revision_attempts": msg("Überarbeitung: Versuche"),
    "retries.revision_backoff_seconds": msg("Überarbeitung: Wartezeit (s)"),
    "imap.batch_size": msg("Mails je Abrufdurchlauf"),
    "imap.global_newest_first": msg("Neueste Mails zuerst (alle Postfächer)"),
    "telegram.user_id": msg("Telegram: berechtigte Benutzer-ID"),
    "telegram.chat_id": msg("Telegram: Chat für Nachrichten"),
    "telegram.sequential_questions": msg("Telegram: Entscheidungen nacheinander"),
    "smart_reply": msg("Antwortentwürfe anbieten"),
    "briefings.enabled": msg("Briefings als Postfachentwurf aktivieren"),
    "briefings.times": msg("Uhrzeiten für Postfach-Briefings"),
    "briefings.mailbox": msg("Zielpostfach für Briefings"),
    "briefings.skip_empty": msg("Leere Postfach-Briefings auslassen"),
    "follow_ups.enabled": msg("Wiedervorlagen aktivieren"),
    "follow_ups.mail_normal": msg("Wiedervorlage: Mails"),
    "follow_ups.mail_high": msg("Wiedervorlage: wichtige Mails"),
    "follow_ups.task_normal": msg("Wiedervorlage: Aufgaben"),
    "follow_ups.task_high": msg("Wiedervorlage: wichtige Aufgaben"),
    "follow_ups.event_normal": msg("Wiedervorlage: Termine"),
    "follow_ups.event_high": msg("Wiedervorlage: wichtige Termine"),
    "auto_draft": msg("Antwortentwürfe automatisch im Postfach ablegen"),
    "drafts.enabled": msg("Antwortentwürfe zulassen"),
    "drafts.folder": msg("Entwurfsordner überschreiben (null: Postfachvorgabe)"),
    "vision.enabled": msg("Bildanhänge und Scans auswerten"),
    "help_chat.enabled": msg("Hilfschat anbieten"),
    "help_chat.max_question_chars": msg("Hilfschat: längste Frage (Zeichen)"),
    "help_chat.max_context_bytes": msg("Hilfschat: Dokumentation je Frage (Bytes)"),
    "help_chat.requests_per_minute_per_session": msg("Hilfschat: Fragen je Minute"),
    "vision.max_images_per_mail": msg("Bildauswertung: Bilder je Mail"),
    "vision.max_image_bytes": msg("Bildauswertung: Höchstgröße je Bild (Bytes)"),
    "vision.max_edge_pixels": msg("Bildauswertung: längste Kante (Pixel)"),
    "daily_briefing.include_calendar": msg("Tagesüberblick: Termine"),
    "daily_briefing.include_tasks": msg("Tagesüberblick: Aufgaben"),
    "daily_briefing.include_open": msg("Tagesüberblick: offene Entscheidungen"),
    "activity_report.enabled": msg("Tätigkeitsberichte aktivieren"),
    "activity_report.max_mails": msg("Tätigkeitsbericht: höchstens Mails"),
    "activity_report.max_llm_calls": msg("Tätigkeitsbericht: höchstens KI-Aufrufe"),
    "activity_report.max_share_of_llm_budget": msg("Tätigkeitsbericht: Anteil am KI-Budget"),
    "activity_report.max_fulltext_chars": msg("Tätigkeitsbericht: Zeichen je Volltext"),
    "activity_report.export_mails_without_events": msg("Tätigkeitsbericht: Mails ohne Termine exportieren"),
    "learning.parallel_llm_calls": msg("Lernmodus: parallele KI-Aufrufe"),
    "web.session_days": msg("Web: Sitzungsdauer (Tage)"),
    "web.lan_access": msg("Web: Zugriff im eigenen Netzwerk"),
    "logging.console.enabled": msg("Konsolenausgabe aktivieren"),
    "logging.verbose": msg("Ausführliches Protokoll"),
    "logging.file.enabled": msg("Logdatei aktivieren"),
    "logging.llm.enabled": msg("KI-Log aktivieren"),
    "logging.llm.level": msg("KI-Log: Mindeststufe"),
    "logging.telegram.enabled": msg("Telegram-Log aktivieren"),
    "logging.telegram.level": msg("Telegram-Log: Mindeststufe"),
    "retention.activity_report_days": msg("Tätigkeitsberichte aufbewahren (Tage)"),
    "retention.decision_learning_days": msg("Lernbestand der Entscheidungen aufbewahren (Tage)"),
    "retention.cleanup_interval_minutes": msg("Bereinigung alle (Minuten)"),
    "learning.decision_llm_content": msg("Lernbestand: vollständige KI-Inhalte übernehmen"),
}
LEVEL_CHOICES = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")
PROVIDER_CHOICES = {
    "language": (("de", msg("Deutsch")), ("en", msg("English"))),
    "targets.calendar_provider": (
        ("google", msg("Google Kalender")),
        ("caldav", msg("CalDAV (Nextcloud, iCloud, …)")),
        ("outlook", msg("Outlook / Microsoft 365")),
    ),
    "targets.task_provider": (
        ("todoist", msg("Todoist")),
        ("microsoft_todo", msg("Microsoft To Do")),
        ("caldav", msg("CalDAV-Aufgaben (VTODO)")),
        ("apple_reminders", msg("Apple Erinnerungen (iCloud)")),
        ("google_tasks", msg("Google Tasks")),
        ("notion", msg("Notion")),
        ("none", msg("Kein Aufgabendienst")),
    ),
}


def setting_label(name: str) -> str:
    if name in SETTING_LABELS or name in EXTRA_LABELS:
        return SETTING_LABELS.get(name) or EXTRA_LABELS[name]
    _, service, key = name.split(".")
    return f"{SERVICE_LABELS[service]}: {TIMEOUT_LABELS[key]}"



SETTINGS_REGISTRY = build_setting_registry({**SETTING_LABELS, **EXTRA_LABELS}, SETTING_HELP, SETTING_GROUPS)
_GROUPS = dict(SETTING_GROUPS)


def group_setting_names(group: str) -> list[str]:
    prefixes = _GROUPS[group]
    return sorted(
        name for name in SETTINGS_FIELDS
        if any(name == prefix or name.startswith(prefix) for prefix in prefixes)
    )

__all__ = [
    "EXTRA_LABELS",
    "LEVEL_CHOICES",
    "PROVIDER_CHOICES",
    "SERVICE_LABELS",
    "SETTINGS_REGISTRY",
    "SETTING_GROUPS",
    "SETTING_LABELS",
    "TEXT_SETTINGS",
    "TIMEOUT_LABELS",
    "group_setting_names",
    "setting_label",
]
