"""Help texts for targets, event defaults, reconciliation and attachments."""
from __future__ import annotations

from ...i18n import msg

TARGETS_HELP: dict[str, str] = {
    'event_defaults.video_duration_minutes': msg(
        'Standarddauer Videokonferenz: 1–1440 Minuten; Standard 60. Ergänzt ein fehlendes Ende '
        'nur bei eindeutigem Beginn und belegter Online-Teilnahme. Explizite Endzeiten und '
        'Dauern haben Vorrang. Bestehende Vorschläge werden nicht automatisch umgerechnet; '
        'Speichern autorisiert keine Kalenderaktion.'
    ),
    'event_defaults.in_person_duration_minutes': msg(
        'Standarddauer Präsenztermin: 1–1440 Minuten; Standard 180. Ergänzt ein fehlendes Ende '
        'bei belegter Präsenz und eindeutigem Beginn. Eine Anschrift in der Signatur belegt '
        'keine Präsenz. Explizite Zeitangaben haben Vorrang; die Annahme wird im Vorschlag '
        'angezeigt.'
    ),
    'proposal_reconciliation.max_semantic_candidates': msg(
        '1–50 mögliche offene Vorschläge je semantischem KI-Vergleich; Standard 8. Weitere '
        'plausible Treffer blockieren die automatische Zuordnung, statt als fehlende Dublette zu '
        'gelten. Ein fehlender Vergleichsprompt erfordert bei unklaren Fällen eine manuelle '
        'Zuordnung.'
    ),
    'targets.todoist_project': msg(
        'ID des Todoist-Projekts für neue Aufgabenvorschläge, nicht dessen Anzeigename. Eine '
        'andere ID lenkt neue Vorschläge in ein anderes Projekt; bestehende Aufgaben werden '
        'nicht verschoben. Nicht leer, höchstens 500 Zeichen. Die Anlage erfordert weiterhin '
        'deine ausdrückliche Bestätigung.'
    ),
    'targets.google_calendar': msg(
        'ID des Zielkalenders für neue Terminvorschläge. primary bezeichnet den Hauptkalender; '
        'eine konkrete Kalender-ID wählt einen anderen zugänglichen Kalender. Bestehende Termine '
        'werden nicht verschoben. Nicht leer, höchstens 500 Zeichen. Die Anlage erfordert '
        'weiterhin deine ausdrückliche Bestätigung.'
    ),
    'targets.calendar_provider': msg(
        'Dienst für neue Terminvorschläge: google (Google Kalender), caldav (z. B. Nextcloud, '
        'iCloud, mailbox.org) oder outlook (Outlook / Microsoft 365). Der Wechsel wirkt nach '
        'einem Neustart; bereits bestätigte Vorschläge für das bisherige Ziel werden nicht in '
        'das neue geschrieben. Zuerst das passende Ziel eintragen, dann den Dienst wechseln. '
        'Zugangsdaten unter Einstellungen → Zugangsdaten oder in der .env-Datei eintragen.'
    ),
    'targets.task_provider': msg(
        'Dienst für neue Aufgabenvorschläge: todoist, microsoft_todo (Microsoft To Do), caldav '
        '(Aufgabenliste mit VTODO, z. B. Nextcloud Tasks) apple_reminders (iCloud-Erinnerungen '
        'über CalDAV; auf die neuen iCloud-Erinnerungen aktualisierte Listen sind dort nicht '
        'erreichbar) google_tasks (Google Tasks; übernimmt nur das Datum, eine genaue Frist '
        'steht im Text; Anmeldung mit Google-Tasks-Recht nötig) oder notion (Seiten in einer '
        'Notion-Datenquelle; vorher unter Zielprofile Datenquelle und Eigenschaften zuordnen, '
        'Token NOTION_TOKEN). Der Wechsel wirkt nach einem Neustart. Zuerst das passende Ziel '
        'eintragen, dann den Dienst wechseln.'
    ),
    'targets.caldav_calendar_url': msg(
        'Vollständige https-Adresse der CalDAV-Kalendersammlung, z. B. '
        'https://cloud.example.org/remote.php/dav/calendars/anna/personal/. Nur bei '
        'Kalenderdienst caldav benötigt; Anmeldung mit CALDAV_USERNAME und App-Passwort '
        'CALDAV_PASSWORD. Bestehende Einträge werden nicht verschoben. Die Anlage erfordert '
        'weiterhin deine ausdrückliche Bestätigung.'
    ),
    'targets.caldav_task_url': msg(
        'Vollständige https-Adresse der CalDAV-Aufgabenliste (VTODO), z. B. '
        'https://cloud.example.org/remote.php/dav/calendars/anna/tasks/. Bei Apple Erinnerungen '
        'eine Adresse unter https://caldav.icloud.com. Bestehende Einträge werden nicht '
        'verschoben. Die Anlage erfordert weiterhin deine ausdrückliche Bestätigung.'
    ),
    'targets.outlook_calendar': msg(
        'ID des Outlook-Kalenders oder default für den Standardkalender des angemeldeten '
        'Microsoft-Kontos. Nur bei Kalenderdienst outlook benötigt. Bestehende Einträge werden '
        'nicht verschoben. Die Anlage erfordert weiterhin deine ausdrückliche Bestätigung.'
    ),
    'targets.microsoft_todo_list': msg(
        'ID der Microsoft-To-Do-Liste oder default für die Standardliste „Aufgaben“. Nur bei '
        'Aufgabendienst microsoft_todo benötigt. Bestehende Einträge werden nicht verschoben. '
        'Die Anlage erfordert weiterhin deine ausdrückliche Bestätigung.'
    ),
    'targets.google_tasks_list': msg(
        'ID der Google-Tasks-Liste oder @default für die erste Liste des Kontos. Nur bei '
        'Aufgabendienst google_tasks benötigt. Google Tasks speichert nur das Datum einer '
        'Aufgabe; eine genaue Frist mit Uhrzeit steht im Text. Wieder entfernen ist für Google '
        'Tasks nicht verfügbar. Die Anlage erfordert weiterhin deine ausdrückliche Bestätigung.'
    ),
    'targets.microsoft_tenant': msg(
        'Microsoft-Mandant für die Anmeldung: common (private und geschäftliche Konten), '
        'consumers, organizations oder die Mandanten-ID. Gilt für Outlook-Kalender und Microsoft '
        'To Do.'
    ),
    'targets.calendar_reminder_enabled': msg(
        'Legt fest, ob neu angelegte zeitgebundene Kalendereinträge dieses Zielprofils eine '
        'Erinnerung beim Kalenderanbieter erhalten (Standard: ja). Ganztägige Termine und '
        'bestehende Einträge ohne bestätigte Aktualisierung bleiben unverändert. Das Speichern '
        'löst keinen Schreibzugriff auf den Kalender aus.'
    ),
    'targets.calendar_reminder_minutes': msg(
        'Anzahl der Minuten vor Terminbeginn für die Kalendererinnerung (Standard: 5; zulässig: '
        '0 bis 1440; 0 erinnert zum Beginn). Bleibt bei deaktivierter Erinnerung als '
        'Vorbereitung gespeichert. Das Speichern löst keinen Schreibzugriff aus.'
    ),
    'attachments.store_originals': msg(
        'ja (true) speichert Originaldokumente (PDF, Word, Excel, OpenDocument, Text, Bilder) '
        'neu verarbeiteter Mails zum Herunterladen in der Weboberfläche. nein (false) speichert '
        'nur Bildvorschauen. Gespeicherte Originale werden mit der Aufbewahrungsfrist für '
        'Mailinhalte gelöscht.'
    ),
    'attachments.max_original_bytes': msg(
        'Größte Datei, die als Original gespeichert wird: 1024–104857600 Bytes (Standard '
        '26214400 Bytes = 25 MiB). Größere Anhänge bleiben nur im Postfach.'
    ),
    'attachments.max_total_bytes': msg(
        'Höchstens so viele Bytes an Originalen je Mail: 1024–524288000 (Standard 50 MB). '
        'Weitere Anhänge derselben Mail werden nicht gespeichert.'
    ),
}
