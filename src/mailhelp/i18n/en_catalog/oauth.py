"""English translations: oauth domain (Planung 9.1)."""
from __future__ import annotations

CATALOG: dict[str, str] = {
    'Beleg: „{evidence}“': 'Evidence: “{evidence}”',
    'Beleg': 'Evidence',
    'Beschreibung und Beleg': 'Description and evidence',
    'Quellbeleg aus E-Mail / Anhang': 'Source evidence from email / attachment',
    'Beleg vollständig anzeigen': 'Show full evidence',
    'Gerade sind alle Demo-Plätze belegt. Bitte später erneut versuchen.':
        'All demo places are currently in use. Please try again later.',
    (
        '<p class="meta">„Unbekannt“: seit dem Start kein belegter erfolgreicher Kontakt. '
        'Die Seite selbst prüft keinen Dienst.</p>'
    ):
        (
        '<p class="meta">“Unknown”: no confirmed successful contact since startup. This page '
        'does not check services.</p>'
    ),
    'Lokalen Einmalcode zur Webanmeldung anzeigen': 'Display a local one-time code for web sign-in',
    'Google-Anmeldung im lokalen Browser': 'Sign in to Google in the local browser',
    'Zielprofil (1–99) für die OAuth-Einrichtung': 'Target profile (1–99) for OAuth setup',
    (
        'bei Microsoft (Outlook-Kalender, Microsoft To Do) per Gerätecode anmelden und den '
        'Refresh-Token in microsoft-token.json neben .env speichern'
    ):
        (
        'Sign in to Microsoft (Outlook Calendar, Microsoft To Do) with a device code and '
        'save the refresh token in microsoft-token.json beside .env'
    ),
    '--profile benötigt --google-auth oder --microsoft-login':
        '--profile requires --google-auth or --microsoft-login',
    'Nur einen OAuth-Einrichtungsmodus wählen': 'Choose only one OAuth setup mode',
    'MICROSOFT_CLIENT_ID fehlt in .env oder der Prozessumgebung.':
        'MICROSOFT_CLIENT_ID is missing from .env or the process environment.',
    'Dokumentation nicht verfügbar. Bitte Anmeldung prüfen.': 'Documentation unavailable. Please check your sign-in.',
    'Details nicht geladen. Bitte Verbindung und Anmeldung prüfen.':
        'Details could not be loaded. Please check your connection and sign-in.',
    'Nicht gespeichert: Anmeldung abgelaufen. Bitte neu anmelden.':
        'Not saved: your session expired. Please sign in again.',
    (
        '<h1>Neuer Tätigkeitsbericht</h1>{p0}{p1}<form method="post" action="/berichte" '
        'class="stack card"><input type="hidden" name="csrf" value="{p2}"><input '
        'type="hidden" name="key" value="{p3}"><input type="hidden" name="mailbox" '
        'value="{p4}"><label>Titel<input name="title" maxlength="120" required '
        'value="{p5}"></label><label>Thema – worum es geht, was dazugehört, was '
        'nicht<textarea name="topic" rows="5" maxlength="2000" '
        'required>{p6}</textarea></label><label>Von<input type="date" name="since" required '
        'value="{p7}"></label><label>Bis<input type="date" name="until" required '
        'value="{p8}"></label><label>Ordner – einer pro Zeile<textarea name="folders" '
        'rows="4" required>{p9}</textarea></label><label class="check"><input '
        'type="checkbox" name="include_sent"{p10}> Gesendete Mails einbeziehen (eigene '
        'Zusagen belegen Tätigkeiten)</label><label class="check"><input type="checkbox" '
        'name="skip_automated"{p11}> Automatische Mails und Newsletter '
        'überspringen</label><p class="meta">Zuerst werden nur die Mails des Zeitraums '
        'gezählt; Inhalte liest Mailhelp erst nach dem ausdrücklichen Start.</p><button '
        'class="button primary">Mails zählen</button></form>'
    ):
        (
        '<h1>New activity report</h1>{p0}{p1}<form method="post" action="/berichte" '
        'class="stack card"><input type="hidden" name="csrf" value="{p2}"><input '
        'type="hidden" name="key" value="{p3}"><input type="hidden" name="mailbox" '
        'value="{p4}"><label>Title<input name="title" maxlength="120" required '
        'value="{p5}"></label><label>Topic – what it is about, what belongs, what does '
        'not<textarea name="topic" rows="5" maxlength="2000" '
        'required>{p6}</textarea></label><label>From<input type="date" name="since" required '
        'value="{p7}"></label><label>Until<input type="date" name="until" required '
        'value="{p8}"></label><label>Folders – one per line<textarea name="folders" rows="4" '
        'required>{p9}</textarea></label><label class="check"><input type="checkbox" '
        'name="include_sent"{p10}> Include sent Mails (your own commitments provide evidence '
        'of activities)</label><label class="check"><input type="checkbox" '
        'name="skip_automated"{p11}> Skip automated Mails and newsletters</label><p '
        'class="meta">First, only the Mails in the time range are counted; Mailhelp reads '
        'contents only after explicit start.</p><button class="button primary">Count '
        'Mails</button></form>'
    ),
    '<p class="meta">Beleg: „{p0}“</p>': '<p class="meta">Evidence: “{p0}”</p>',
    '<li class="hint-{p0}"><span class="badge {p1}">{p2}</span> {p3} <span class="meta">Beleg: {p4}</span></li>':
        (
        '<li class="hint-{p0}"><span class="badge {p1}">{p2}</span> {p3} <span '
        'class="meta">Evidence: {p4}</span></li>'
    ),
    (
        '<p class="meta">Prozessvariablen haben weiterhin Vorrang vor <code>.env</code>. '
        'Gespeicherte Microsoft-Anmeldungen werden mit <code>mailhelp '
        '--microsoft-login</code> erneuert; die Google-Anmeldung mit <code>mailhelp '
        '--google-auth</code>.</p>'
    ):
        (
        '<p class="meta">Process variables still take precedence over <code>.env</code>. '
        'Stored Microsoft logins are renewed with <code>mailhelp --microsoft-login</code>; '
        'the Google login with <code>mailhelp --google-auth</code>.</p>'
    ),
    (
        '<p><a href="/hilfe/google-playground">Google: Anleitung zum OAuth 2.0 '
        'Playground</a></p><p>Zuerst Clientdaten speichern; dann bei Bedarf direkt '
        'verbinden:</p><p><a href="/auth/google/start">Google verbinden</a> · <a '
        'href="/auth/microsoft">Microsoft verbinden</a> · <a '
        'href="/auth/google/kalender">Google-Kalender auswählen</a> · <a '
        'href="/auth/google/aufgabenlisten">Google-Tasks-Liste auswählen</a></p>'
    ):
        (
        '<p><a href="/hilfe/google-playground">Google: Guide to the OAuth 2.0 '
        'Playground</a></p><p>First save client data; then connect directly if '
        'needed:</p><p><a href="/auth/google/start">Connect Google</a> · <a '
        'href="/auth/microsoft">Connect Microsoft</a> · <a '
        'href="/auth/google/kalender">Select Google Calendar</a> · <a '
        'href="/auth/google/aufgabenlisten">Select Google Tasks list</a></p>'
    ),
    '<h2>Themen, Ausschlüsse und Belege</h2>': '<h2>Topics, exclusions, and evidence</h2>',
    (
        '<label for="mailbox-add-connection_mode">Verbindungsart</label><select '
        'id="mailbox-add-connection_mode" '
        'name="connection_mode">{p0}</select></fieldset><fieldset><legend>Anmeldung</legend>'
    ):
        (
        '<label for="mailbox-add-connection_mode">Connection type</label><select '
        'id="mailbox-add-connection_mode" '
        'name="connection_mode">{p0}</select></fieldset><fieldset><legend>Login</legend>'
    ),
    (
        '<p><a href="/einstellungen/postfaecher">Postfächer</a> · <a '
        'href="/diagnose">Diagnose je Profil</a> · <a href="/einrichtung">Standardprofil 1 '
        'bearbeiten</a></p><p><a href="/hilfe/google-playground">Google: '
        'OAuth-Playground-Anleitung</a> · <a href="/auth/google/start?profile=1">Google für '
        'Profil 1 verbinden</a> · <a href="/auth/microsoft?profile=1">Microsoft für Profil 1 '
        'verbinden</a> · <a href="/auth/google/kalender?profile=1">Google-Kalender für '
        'Profil 1 auswählen</a> · <a '
        'href="/auth/google/aufgabenlisten?profile=1">Google-Tasks-Liste für Profil 1 '
        'auswählen</a> · <a href="/auth/notion/start?profile=1">Notion für Profil 1 '
        'verbinden</a> · <a href="/notion/datenquelle?profile=1">Notion-Datenquelle für '
        'Profil 1 auswählen</a> · <a href="/notion/zuordnung?profile=1">Notion-Eigenschaften '
        'für Profil 1 zuordnen</a></p>'
    ):
        (
        '<p><a href="/einstellungen/postfaecher">Mailboxes</a> · <a '
        'href="/diagnose">Diagnostics per profile</a> · <a href="/einrichtung">Edit default '
        'profile 1</a></p><p><a href="/hilfe/google-playground">Google: OAuth Playground '
        'guide</a> · <a href="/auth/google/start?profile=1">Connect Google for profile 1</a> '
        '· <a href="/auth/microsoft?profile=1">Connect Microsoft for profile 1</a> · <a '
        'href="/auth/google/kalender?profile=1">Select Google Calendar for profile 1</a> · '
        '<a href="/auth/google/aufgabenlisten?profile=1">Select Google Tasks list for '
        'profile 1</a> · <a href="/auth/notion/start?profile=1">Connect Notion for profile '
        '1</a> · <a href="/notion/datenquelle?profile=1">Select Notion data source for '
        'profile 1</a> · <a href="/notion/zuordnung?profile=1">Map Notion properties for '
        'profile 1</a></p>'
    ),
    (
        '<p><a href="/auth/google/start?profile={p0}">Google verbinden</a> · <a '
        'href="/auth/microsoft?profile={p1}">Microsoft verbinden</a> · <a '
        'href="/auth/google/kalender?profile={p2}">Google-Kalender auswählen</a> · <a '
        'href="/auth/google/aufgabenlisten?profile={p3}">Google-Tasks-Liste auswählen</a> · '
        '<a href="/auth/notion/start?profile={p4}">Notion verbinden</a> · <a '
        'href="/notion/datenquelle?profile={p5}">Notion-Datenquelle auswählen</a> · <a '
        'href="/notion/zuordnung?profile={p6}">Notion-Eigenschaften zuordnen</a></p>'
    ):
        (
        '<p><a href="/auth/google/start?profile={p0}">Connect Google</a> · <a '
        'href="/auth/microsoft?profile={p1}">Connect Microsoft</a> · <a '
        'href="/auth/google/kalender?profile={p2}">Select Google Calendar</a> · <a '
        'href="/auth/google/aufgabenlisten?profile={p3}">Select Google Tasks list</a> · <a '
        'href="/auth/notion/start?profile={p4}">Connect Notion</a> · <a '
        'href="/notion/datenquelle?profile={p5}">Select Notion data source</a> · <a '
        'href="/notion/zuordnung?profile={p6}">Map Notion properties</a></p>'
    ),
    (
        '<h1>Notion-Datenquelle auswählen</h1><p>Angezeigt werden die Datenquellen, die für '
        'die Verbindung freigegeben sind.</p>'
    ):
        '<h1>Select Notion data source</h1><p>Shows the data sources that are shared for the connection.</p>',
    (
        '<h1>Notion-Eigenschaften zuordnen</h1><p>Mailhelp nutzt die IDs der Eigenschaften; '
        'ein späteres Umbenennen in Notion ändert nichts. Ohne Statusfeld erkennt Mailhelp '
        'erledigte Seiten nicht.</p>'
    ):
        (
        '<h1>Map Notion properties</h1><p>Mailhelp uses the property IDs; renaming later in '
        'Notion changes nothing. Without a status field, Mailhelp does not recognize '
        'completed pages.</p>'
    ),
    'Notion-Auswahl nicht möglich': 'Notion selection not possible',
    (
        'Notion-Token, Freigabe der Datenbank für die Verbindung und Zielprofil prüfen. '
        'Mailhelp legt in Notion nichts an.'
    ):
        (
        'Check Notion token, database sharing for the connection, and target profile. '
        'Mailhelp does not create anything in Notion.'
    ),
    'Notion-Zuordnung': 'Notion mapping',
    (
        '<h1>{p0} verbinden</h1><p>Zielprofil {p1}. Clientdaten zuerst in den Zugangsdaten '
        'speichern. Die Anmeldung erstellt keine Termine oder Aufgaben.</p><p><a '
        'href="/hilfe/google-playground">Google: Playground-Anleitung</a></p>'
    ):
        (
        '<h1>Connect {p0}</h1><p>Target profile {p1}. Save client data in the credentials '
        'first. The login does not create events or tasks.</p><p><a '
        'href="/hilfe/google-playground">Google: Playground guide</a></p>'
    ),
    (
        '<section role="dialog" aria-modal="false" aria-label="Microsoft-Anmeldung"><p>Code: '
        '<strong>{p0}</strong></p><button type="button" data-copy-code="{p1}">Code '
        'kopieren</button><p><a href="{p2}" target="_blank" rel="noreferrer">Bei Microsoft '
        'anmelden</a></p></section>'
    ):
        (
        '<section role="dialog" aria-modal="false" aria-label="Microsoft sign-in"><p>Code: '
        '<strong>{p0}</strong></p><button type="button" data-copy-code="{p1}">Copy '
        'code</button><p><a href="{p2}" target="_blank" rel="noreferrer">Sign in with '
        'Microsoft</a></p></section>'
    ),
    (
        '<p>Notion-Anmeldung gespeichert.</p><p><a href="{p0}">Zur Einrichtung</a> · <a '
        'href="/notion/datenquelle?profile={p1}">Notion-Datenquelle auswählen</a></p>'
    ):
        (
        '<p>Notion login saved.</p><p><a href="{p0}">To setup</a> · <a '
        'href="/notion/datenquelle?profile={p1}">Select Notion data source</a></p>'
    ),
    'Anmeldung nicht abgeschlossen': 'Login not completed',
    (
        'Sitzung, Zielprofil und Zugangsdaten prüfen oder die Anmeldung erneut starten. Die '
        'Google-Anleitung ist unter /hilfe/google-playground verfügbar.'
    ):
        (
        'Check session, target profile, and credentials or start the login again. The Google '
        'guide is available at /hilfe/google-playground.'
    ),
    (
        '<h1>Google OAuth 2.0 Playground</h1><p><a href="https://console.cloud.google.com/" '
        'rel="noreferrer">Google Cloud Console öffnen</a> · <a '
        'href="https://developers.google.com/oauthplayground/" rel="noreferrer">Playground '
        'öffnen</a></p><pre class="mail-text">'
    ):
        (
        '<h1>Google OAuth 2.0 Playground</h1><p><a href="https://console.cloud.google.com/" '
        'rel="noreferrer">Open Google Cloud Console</a> · <a '
        'href="https://developers.google.com/oauthplayground/" rel="noreferrer">Open '
        'Playground</a></p><pre class="mail-text">'
    ),
    (
        '<p>Anmeldung gespeichert. Nach dem nächsten Neustart nutzt der Mailabruf die neuen '
        'Daten.</p><p><a href="{p0}">Zur Einrichtung</a> · <a '
        'href="/auth/google/kalender?profile={p1}">Google-Kalender auswählen</a> · <a '
        'href="/auth/google/aufgabenlisten?profile={p2}">Google-Tasks-Liste auswählen</a></p>'
    ):
        (
        '<p>Login saved. After the next restart, mail retrieval will use the new '
        'data.</p><p><a href="{p0}">To setup</a> · <a '
        'href="/auth/google/kalender?profile={p1}">Select Google Calendar</a> · <a '
        'href="/auth/google/aufgabenlisten?profile={p2}">Select Google Tasks list</a></p>'
    ),
    (
        '<h1>Zurück bei Mailhelp</h1><p>Die Anmeldung im ursprünglichen Browser '
        'abschließen.</p><a class="button" href="{p0}">{p1}</a>'
    ):
        (
        '<h1>Back at Mailhelp</h1><p>Complete the login in the original browser.</p><a '
        'class="button" href="{p0}">{p1}</a>'
    ),
    'Microsoft-To-Do-Liste': 'Microsoft To Do list',
    'Google-Tasks-Liste': 'Google Tasks list',
    'Die Anmeldung dieses Geräts ist nicht mehr gültig. Bitte neu anmelden.':
        'The login for this device is no longer valid. Please log in again.',
    (
        'Standarddauer Videokonferenz: 1–1440 Minuten; Standard 60. Ergänzt ein fehlendes '
        'Ende nur bei eindeutigem Beginn und belegter Online-Teilnahme. Explizite Endzeiten '
        'und Dauern haben Vorrang. Bestehende Vorschläge werden nicht automatisch '
        'umgerechnet; Speichern autorisiert keine Kalenderaktion.'
    ):
        (
        'Default duration video conference: 1–1440 minutes; default 60. Adds a missing end '
        'only with a certain start and documented online participation. Explicit end times '
        'and durations take precedence. Existing proposals are not automatically '
        'recalculated; saving does not authorize any calendar action.'
    ),
    (
        'Standarddauer Präsenztermin: 1–1440 Minuten; Standard 180. Ergänzt ein fehlendes '
        'Ende bei belegter Präsenz und eindeutigem Beginn. Eine Anschrift in der Signatur '
        'belegt keine Präsenz. Explizite Zeitangaben haben Vorrang; die Annahme wird im '
        'Vorschlag angezeigt.'
    ):
        (
        'Default duration for in-person event: 1–1440 minutes; default 180. Adds a missing '
        'end when in-person attendance is documented and start is unambiguous. An address in '
        'the signature does not document attendance. Explicit time specifications take '
        'precedence; the assumption is shown in the proposal.'
    ),
    (
        'Dienst für neue Terminvorschläge: google (Google Kalender), caldav (z. B. '
        'Nextcloud, iCloud, mailbox.org) oder outlook (Outlook / Microsoft 365). Der Wechsel '
        'wirkt nach einem Neustart; bereits bestätigte Vorschläge für das bisherige Ziel '
        'werden nicht in das neue geschrieben. Zuerst das passende Ziel eintragen, dann den '
        'Dienst wechseln. Zugangsdaten unter Einstellungen → Zugangsdaten oder in der '
        '.env-Datei eintragen.'
    ):
        (
        'Service for new event proposals: google (Google Calendar), caldav (e.g. Nextcloud, '
        'iCloud, mailbox.org) or outlook (Outlook / Microsoft 365). The change takes effect '
        'after a restart; already confirmed proposals for the previous target are not '
        'written to the new one. First enter the appropriate target, then change the '
        'service. Enter credentials under Settings → Credentials or in the .env file.'
    ),
    (
        'Dienst für neue Aufgabenvorschläge: todoist, microsoft_todo (Microsoft To Do), '
        'caldav (Aufgabenliste mit VTODO, z. B. Nextcloud Tasks) apple_reminders '
        '(iCloud-Erinnerungen über CalDAV; auf die neuen iCloud-Erinnerungen aktualisierte '
        'Listen sind dort nicht erreichbar) google_tasks (Google Tasks; übernimmt nur das '
        'Datum, eine genaue Frist steht im Text; Anmeldung mit Google-Tasks-Recht nötig) '
        'oder notion (Seiten in einer Notion-Datenquelle; vorher unter Zielprofile '
        'Datenquelle und Eigenschaften zuordnen, Token NOTION_TOKEN). Der Wechsel wirkt nach '
        'einem Neustart. Zuerst das passende Ziel eintragen, dann den Dienst wechseln.'
    ):
        (
        'Service for new task proposals: todoist, microsoft_todo (Microsoft To Do), caldav '
        '(task list with VTODO, e.g. Nextcloud Tasks) apple_reminders (iCloud Reminders via '
        'CalDAV; lists updated to the new iCloud Reminders are not reachable there) '
        'google_tasks (Google Tasks; only adopts the date, an exact deadline is in the text; '
        'sign-in with Google Tasks permission required) or notion (pages in a Notion data '
        'source; first, under Target profiles, assign the data source and properties, token '
        'NOTION_TOKEN). The change takes effect after a restart. First enter the appropriate '
        'target, then change the service.'
    ),
    (
        'Vollständige https-Adresse der CalDAV-Kalendersammlung, z. B. '
        'https://cloud.example.org/remote.php/dav/calendars/anna/personal/. Nur bei '
        'Kalenderdienst caldav benötigt; Anmeldung mit CALDAV_USERNAME und App-Passwort '
        'CALDAV_PASSWORD. Bestehende Einträge werden nicht verschoben. Die Anlage erfordert '
        'weiterhin deine ausdrückliche Bestätigung.'
    ):
        (
        'Full https address of the CalDAV calendar collection, e.g. '
        'https://cloud.example.org/remote.php/dav/calendars/anna/personal/. Only required '
        'for calendar service caldav; sign-in with CALDAV_USERNAME and app password '
        'CALDAV_PASSWORD. Existing entries are not moved. Creation still requires your '
        'explicit confirmation.'
    ),
    (
        'ID des Outlook-Kalenders oder default für den Standardkalender des angemeldeten '
        'Microsoft-Kontos. Nur bei Kalenderdienst outlook benötigt. Bestehende Einträge '
        'werden nicht verschoben. Die Anlage erfordert weiterhin deine ausdrückliche '
        'Bestätigung.'
    ):
        (
        'ID of the Outlook calendar or default for the default calendar of the signed-in '
        'Microsoft account. Only required for calendar service outlook. Existing entries are '
        'not moved. Creation still requires your explicit confirmation.'
    ),
    (
        'ID der Microsoft-To-Do-Liste oder default für die Standardliste „Aufgaben“. Nur bei '
        'Aufgabendienst microsoft_todo benötigt. Bestehende Einträge werden nicht '
        'verschoben. Die Anlage erfordert weiterhin deine ausdrückliche Bestätigung.'
    ):
        (
        'ID of the Microsoft To Do list or default for the default list “Tasks”. Only '
        'required for task service microsoft_todo. Existing entries are not moved. Creation '
        'still requires your explicit confirmation.'
    ),
    (
        'ID der Google-Tasks-Liste oder @default für die erste Liste des Kontos. Nur bei '
        'Aufgabendienst google_tasks benötigt. Google Tasks speichert nur das Datum einer '
        'Aufgabe; eine genaue Frist mit Uhrzeit steht im Text. Wieder entfernen ist für '
        'Google Tasks nicht verfügbar. Die Anlage erfordert weiterhin deine ausdrückliche '
        'Bestätigung.'
    ):
        (
        "ID of the Google Tasks list or @default for the account's first list. Only required "
        'for task service google_tasks. Google Tasks stores only the date of a task; an '
        'exact deadline with time is in the text. Remove again is not available for Google '
        'Tasks. Creation still requires your explicit confirmation.'
    ),
    (
        'Microsoft-Mandant für die Anmeldung: common (private und geschäftliche Konten), '
        'consumers, organizations oder die Mandanten-ID. Gilt für Outlook-Kalender und '
        'Microsoft To Do.'
    ):
        (
        'Microsoft tenant for sign-in: common (personal and work accounts), consumers, '
        'organizations, or the tenant ID. Applies to Outlook calendar and Microsoft To Do.'
    ),
    (
        'Google Kalender: Zeitlimit eines Aufrufversuchs: 1–300 Sekunden. Kleine Werte '
        'erkennen nicht antwortende Dienste schneller, können aber langsame Antworten '
        'abbrechen. Große Werte geben dem Dienst mehr Zeit und verlängern mögliche '
        'Wartezeiten.'
    ):
        (
        'Google Calendar: Time limit for a call attempt: 1–300 seconds. Small values detect '
        'unresponsive services faster, but can abort slow responses. Large values give the '
        'service more time and increase possible wait times.'
    ),
    (
        'Google Kalender: Zusätzliche Wiederholungen bei wiederholbaren Dienstfehlern: 0–10. '
        '0 bedeutet nur den ersten Versuch, 2 erlaubt bis zu drei Versuche insgesamt. Mehr '
        'Wiederholungen können vorübergehende Fehler überbrücken, erhöhen aber Laufzeit und '
        'gegebenenfalls Kosten. Unklare externe Schreibresultate werden vor einer erneuten '
        'Anlage abgeglichen.'
    ):
        (
        'Google Calendar: Additional retries for retryable service errors: 0–10. 0 means '
        'only the first attempt, 2 allows up to three attempts total. More retries can '
        'bridge temporary errors but increase runtime and possibly costs. Unclear external '
        'write results are reconciled before a new creation.'
    ),
    (
        'Google Kalender: Erste Wartezeit vor einem Wiederholungsversuch: 0–30 Sekunden. 0 '
        'wartet zunächst nicht; größere Werte lassen dem Dienst mehr Erholungszeit. Weitere '
        'Wartezeiten steigen bis zur längsten Wartezeit. Ohne Wiederholungen hat dieser Wert '
        'keine Wirkung.'
    ):
        (
        'Google Calendar: Initial wait time before a retry: 0–30 seconds. 0 does not wait '
        'initially; larger values give the service more recovery time. Further wait times '
        'increase up to the longest wait time. Without retries, this value has no effect.'
    ),
    (
        'Google Kalender: Obergrenze der Wartezeit zwischen Wiederholungsversuchen: 0–60 '
        'Sekunden und mindestens so groß wie die erste Wartezeit. Größere Werte erlauben '
        'längere Pausen, kleinere begrenzen die Verzögerung. Ohne Wiederholungen hat dieser '
        'Wert keine Wirkung.'
    ):
        (
        'Google Calendar: Upper limit of wait time between retries: 0–60 seconds and at '
        'least as large as the initial wait time. Larger values allow longer pauses, smaller '
        'ones limit the delay. Without retries, this value has no effect.'
    ),
    (
        'Microsoft 365: Zeitlimit eines Aufrufversuchs: 1–300 Sekunden. Kleine Werte '
        'erkennen nicht antwortende Dienste schneller, können aber langsame Antworten '
        'abbrechen. Große Werte geben dem Dienst mehr Zeit und verlängern mögliche '
        'Wartezeiten.'
    ):
        (
        'Microsoft 365: Time limit for a call attempt: 1–300 seconds. Small values detect '
        'unresponsive services faster, but can abort slow responses. Large values give the '
        'service more time and increase possible wait times.'
    ),
    (
        'Microsoft 365: Zusätzliche Wiederholungen bei wiederholbaren Dienstfehlern: 0–10. 0 '
        'bedeutet nur den ersten Versuch, 2 erlaubt bis zu drei Versuche insgesamt. Mehr '
        'Wiederholungen können vorübergehende Fehler überbrücken, erhöhen aber Laufzeit und '
        'gegebenenfalls Kosten. Unklare externe Schreibresultate werden vor einer erneuten '
        'Anlage abgeglichen.'
    ):
        (
        'Microsoft 365: Additional retries for retryable service errors: 0–10. 0 means only '
        'the first attempt, 2 allows up to three attempts total. More retries can bridge '
        'temporary errors but increase runtime and possibly costs. Unclear external write '
        'results are reconciled before a new creation.'
    ),
    (
        'Microsoft 365: Erste Wartezeit vor einem Wiederholungsversuch: 0–30 Sekunden. 0 '
        'wartet zunächst nicht; größere Werte lassen dem Dienst mehr Erholungszeit. Weitere '
        'Wartezeiten steigen bis zur längsten Wartezeit. Ohne Wiederholungen hat dieser Wert '
        'keine Wirkung.'
    ):
        (
        'Microsoft 365: Initial wait time before a retry: 0–30 seconds. 0 does not wait '
        'initially; larger values give the service more recovery time. Further wait times '
        'increase up to the longest wait time. Without retries, this value has no effect.'
    ),
    (
        'Microsoft 365: Obergrenze der Wartezeit zwischen Wiederholungsversuchen: 0–60 '
        'Sekunden und mindestens so groß wie die erste Wartezeit. Größere Werte erlauben '
        'längere Pausen, kleinere begrenzen die Verzögerung. Ohne Wiederholungen hat dieser '
        'Wert keine Wirkung.'
    ):
        (
        'Microsoft 365: Upper limit of wait time between retries: 0–60 seconds and at least '
        'as large as the initial wait time. Larger values allow longer pauses, smaller ones '
        'limit the delay. Without retries, this value has no effect.'
    ),
    (
        'Google Tasks: Zeitlimit eines Aufrufversuchs: 1–300 Sekunden. Kleine Werte erkennen '
        'nicht antwortende Dienste schneller, können aber langsame Antworten abbrechen. '
        'Große Werte geben dem Dienst mehr Zeit und verlängern mögliche Wartezeiten.'
    ):
        (
        'Google Tasks: Time limit for a call attempt: 1–300 seconds. Small values detect '
        'unresponsive services faster, but can abort slow responses. Large values give the '
        'service more time and increase possible wait times.'
    ),
    (
        'Google Tasks: Zusätzliche Wiederholungen bei wiederholbaren Dienstfehlern: 0–10. 0 '
        'bedeutet nur den ersten Versuch, 2 erlaubt bis zu drei Versuche insgesamt. Mehr '
        'Wiederholungen können vorübergehende Fehler überbrücken, erhöhen aber Laufzeit und '
        'gegebenenfalls Kosten. Unklare externe Schreibresultate werden vor einer erneuten '
        'Anlage abgeglichen.'
    ):
        (
        'Google Tasks: Additional retries for retryable service errors: 0–10. 0 means only '
        'the first attempt, 2 allows up to three attempts total. More retries can bridge '
        'temporary errors but increase runtime and possibly costs. Unclear external write '
        'results are reconciled before a new creation.'
    ),
    (
        'Google Tasks: Erste Wartezeit vor einem Wiederholungsversuch: 0–30 Sekunden. 0 '
        'wartet zunächst nicht; größere Werte lassen dem Dienst mehr Erholungszeit. Weitere '
        'Wartezeiten steigen bis zur längsten Wartezeit. Ohne Wiederholungen hat dieser Wert '
        'keine Wirkung.'
    ):
        (
        'Google Tasks: Initial wait time before a retry: 0–30 seconds. 0 does not wait '
        'initially; larger values give the service more recovery time. Further wait times '
        'increase up to the longest wait time. Without retries, this value has no effect.'
    ),
    (
        'Google Tasks: Obergrenze der Wartezeit zwischen Wiederholungsversuchen: 0–60 '
        'Sekunden und mindestens so groß wie die erste Wartezeit. Größere Werte erlauben '
        'längere Pausen, kleinere begrenzen die Verzögerung. Ohne Wiederholungen hat dieser '
        'Wert keine Wirkung.'
    ):
        (
        'Google Tasks: Upper limit of wait time between retries: 0–60 seconds and at least '
        'as large as the initial wait time. Larger values allow longer pauses, smaller ones '
        'limit the delay. Without retries, this value has no effect.'
    ),
    (
        'Notion: Zeitlimit eines Aufrufversuchs: 1–300 Sekunden. Kleine Werte erkennen nicht '
        'antwortende Dienste schneller, können aber langsame Antworten abbrechen. Große '
        'Werte geben dem Dienst mehr Zeit und verlängern mögliche Wartezeiten.'
    ):
        (
        'Notion: Time limit for a call attempt: 1–300 seconds. Small values detect '
        'unresponsive services faster, but can abort slow responses. Large values give the '
        'service more time and increase possible wait times.'
    ),
    (
        'Notion: Zusätzliche Wiederholungen bei wiederholbaren Dienstfehlern: 0–10. 0 '
        'bedeutet nur den ersten Versuch, 2 erlaubt bis zu drei Versuche insgesamt. Mehr '
        'Wiederholungen können vorübergehende Fehler überbrücken, erhöhen aber Laufzeit und '
        'gegebenenfalls Kosten. Unklare externe Schreibresultate werden vor einer erneuten '
        'Anlage abgeglichen.'
    ):
        (
        'Notion: Additional retries for retryable service errors: 0–10. 0 means only the '
        'first attempt, 2 allows up to three attempts total. More retries can bridge '
        'temporary errors but increase runtime and possibly costs. Unclear external write '
        'results are reconciled before a new creation.'
    ),
    (
        'Notion: Erste Wartezeit vor einem Wiederholungsversuch: 0–30 Sekunden. 0 wartet '
        'zunächst nicht; größere Werte lassen dem Dienst mehr Erholungszeit. Weitere '
        'Wartezeiten steigen bis zur längsten Wartezeit. Ohne Wiederholungen hat dieser Wert '
        'keine Wirkung.'
    ):
        (
        'Notion: Initial wait time before a retry: 0–30 seconds. 0 does not wait initially; '
        'larger values give the service more recovery time. Further wait times increase up '
        'to the longest wait time. Without retries, this value has no effect.'
    ),
    (
        'Notion: Obergrenze der Wartezeit zwischen Wiederholungsversuchen: 0–60 Sekunden und '
        'mindestens so groß wie die erste Wartezeit. Größere Werte erlauben längere Pausen, '
        'kleinere begrenzen die Verzögerung. Ohne Wiederholungen hat dieser Wert keine '
        'Wirkung.'
    ):
        (
        'Notion: Upper limit of the wait time between retries: 0–60 seconds and at least as '
        'large as the initial wait time. Larger values allow longer pauses, smaller ones '
        'limit the delay. Without retries, this value has no effect.'
    ),
    'Google-Kalender-ID': 'Google Calendar ID',
    'Microsoft-Mandant': 'Microsoft tenant',
    'Google-Rückleitungsadresse (Webanwendungs-Client)': 'Google redirect URI (web application client)',
    'microsoft_todo': 'microsoft_todo',
    'google_tasks': 'google_tasks',
    'Deaktivierung': 'Deactivation',
    'Google Kalender': 'Google Calendar',
    'Microsoft 365': 'Microsoft 365',
    'Google Tasks': 'Google Tasks',
    'Notion': 'Notion',
    'Google-Kalender': 'Google Calendar',
    'Outlook / Microsoft 365': 'Outlook / Microsoft 365',
    'Microsoft To Do': 'Microsoft To Do',
    'Google-Anmeldung für Profil {p0} gespeichert.': 'Google sign-in saved for profile {p0}.',
    (
        'Höchstens {p0}, neueste zuerst. Mehr Belege, höhere Kosten; die Nutzlastgrenze kann '
        'ältere Belege auslassen.'
    ):
        'At most {p0}, newest first. More evidence, higher costs; the payload limit may omit older evidence.',
    'Weboberfläche konnte nicht auf {p0}:{p1} starten (Port belegt oder Adresse nicht verfügbar)':
        'Web interface could not start on {p0}:{p1} (port in use or address unavailable)',
    (
        '🔐 Mailhelp-Webanmeldung für „{p0}“: Code {p1}\nGültig 10 Minuten. Nur eingeben, wenn '
        'du die Anmeldung selbst gestartet hast.'
    ):
        (
        '🔐 Mailhelp web login for “{p0}”: Code {p1}\nValid for 10 minutes. Only enter if you '
        'started the login yourself.'
    ),
    'Anmeldung fehlgeschlagen. Benutzername und Passwort prüfen.': 'Login failed. Check username and password.',
    'Anmeldung starten': 'Start login',
    (
        'Belegte Serverzeit × Leistung × Strompreis; die Serverzeit wird je Server mit '
        'zusammengeführten Überlappungen ermittelt.'
    ):
        (
        'Occupied server time × performance × electricity price; the server time is '
        'determined per server with merged overlaps.'
    ),
    'Anmeldung erneuern': 'Renew sign-in',
    'Google einrichten': 'Set up Google',
    'Google-Anmeldung abschließen': 'Complete Google sign-in',
    (
        'Kalender und Aufgabenlisten je Postfach: Google, Todoist, Outlook, Microsoft To Do, '
        'CalDAV, Apple Erinnerungen'
    ):
        'Calendars and task lists per mailbox: Google, Todoist, Outlook, Microsoft To Do, CalDAV, Apple Reminders',
    'Notion-Anmeldung abschließen': 'Complete Notion sign-in',
    'Notion-Datenquelle': 'Notion data source',
    'gespeichert – Aktivierung ausstehend': 'saved – activation pending',
    'noch nicht geprüft (seit Dienststart kein belegter Kontakt)':
        'not checked yet (no confirmed contact since service start)',
    'FEHLER: Profil {number} verwendet weder Google Kalender noch Google Tasks.':
        'ERROR: profile {number} uses neither Google Calendar nor Google Tasks.',
    'Anmeldung abgelehnt.': 'Sign-in refused.',
    'Anmeldung fehlgeschlagen.': 'Sign-in failed.',
    'Google-Anmeldung': 'Google sign-in',
    'Microsoft-Anmeldung': 'Microsoft sign-in',
    'Notion-Anmeldung': 'Notion sign-in',
    (
        '<h1>Google-Verbindung abgebrochen</h1><p>Die bisherige Verbindung bleibt '
        'unverändert. Du kannst es jederzeit erneut versuchen.</p>'
    ):
        (
        '<h1>Google connection cancelled</h1><p>The previous connection stays unchanged. You '
        'can try again at any time.</p>'
    ),
    (
        '<h1>Google-Verbindung fortsetzen</h1><p>Die Anmeldung bei Google ist abgeschlossen. '
        'Als Nächstes wählst du den Kalender.</p>'
    ):
        '<h1>Continue Google connection</h1><p>The Google sign-in is complete. Next, you choose the calendar.</p>',
    (
        '<h1>Kalender auswählen</h1><p>Zielprofil {profile}. Übernehmen ersetzt eine '
        'bisherige Google-Verbindung dieses Profils; offene Vorschläge brauchen danach eine '
        'neue Bestätigung.</p>'
    ):
        (
        '<h1>Choose calendar</h1><p>Target profile {profile}. Adopting replaces a previous '
        'Google connection of this profile; open proposals then need a new confirmation.</p>'
    ),
    (
        '<h1>Zurück bei Inboxstride</h1><p>Bitte im ursprünglichen Browser '
        'fortsetzen.</p><p><a class="button" href="{href}">Fortsetzen</a></p>'
    ):
        (
        '<h1>Back at Inboxstride</h1><p>Please continue in the original browser.</p><p><a '
        'class="button" href="{href}">Continue</a></p>'
    ),
    (
        '<p role="status">Google ist über Inboxstride verbunden (Kalender {calendar}). <a '
        'href="{link}">Google erneut verbinden</a></p>'
    ):
        (
        '<p role="status">Google is connected through Inboxstride (calendar {calendar}). <a '
        'href="{link}">Reconnect Google</a></p>'
    ),
    (
        '<p role="status">Die Google-Verbindung über Inboxstride ist getrennt.</p><p><a '
        'class="button primary" href="{link}">Mit Google verbinden</a></p>'
    ):
        (
        '<p role="status">The Google connection through Inboxstride is disconnected.</p><p><a '
        'class="button primary" href="{link}">Connect with Google</a></p>'
    ),
    (
        '<p>Google-Kalender über Inboxstride verbinden; Client-Daten oder Tokens sind nicht '
        'nötig.</p><p><a class="button primary" href="{link}">Mit Google verbinden</a></p>'
    ):
        (
        '<p>Connect Google Calendar through Inboxstride; no client data or tokens are '
        'needed.</p><p><a class="button primary" href="{link}">Connect with Google</a></p>'
    ),
    (
        '<p>Zielprofil {profile}. Bei Google wählst du dein Konto und erlaubst den Zugriff '
        'auf deine Kalender. Danach wählst du hier den Kalender und übernimmst die '
        'Verbindung ausdrücklich. Die Verbindung selbst legt keine Termine an.</p>'
    ):
        (
        '<p>Target profile {profile}. At Google you choose your account and allow access to '
        'your calendars. Then you choose the calendar here and adopt the connection '
        'explicitly. The connection itself creates no events.</p>'
    ),
    'Der Abschlussbeleg fehlt oder ist ungültig.': 'The completion receipt is missing or invalid.',
    (
        'Der Abschlussbeleg ist abgelaufen oder gehört zu einer anderen Sitzung. Bitte „Mit '
        'Google verbinden“ erneut starten.'
    ):
        (
        'The completion receipt has expired or belongs to another session. Please start '
        '“Connect with Google” again.'
    ),
    'Der Anmeldedienst lieferte keine gültige Google-Adresse.':
        'The sign-in service returned no valid Google address.',
    'Der Inboxstride-Anmeldedienst ist gerade nicht erreichbar.':
        'The Inboxstride sign-in service is not reachable right now.',
    'Der Inboxstride-Anmeldedienst ist gerade nicht erreichbar. Die bisherige Verbindung bleibt unverändert.':
        'The Inboxstride sign-in service is not reachable right now. The previous connection stays unchanged.',
    (
        'Die Google-Verbindung über Inboxstride ist für diese Installation nicht '
        'eingerichtet. Bitte den Betreiber informieren.'
    ):
        'Connecting Google through Inboxstride is not set up for this installation. Please inform the operator.',
    'Für dieses Google-Konto gibt es keinen Kalender mit Schreibrecht. Bitte ein anderes Konto verbinden.':
        'This Google account has no calendar with write access. Please connect another account.',
    'Google erneut verbinden': 'Reconnect Google',
    '<p>Um die Kalenderliste zu laden, erneuere bitte den Google-Zugriff für Zielprofil {profile}. '
    'Danach kannst du deinen Kalender auswählen.</p>':
        '<p>To load the calendar list, renew Google access for target profile {profile}. '
        'You can then select your calendar.</p>',
    'Google-Verbindung abgebrochen': 'Google connection cancelled',
    'Google-Verbindung fortsetzen': 'Continue Google connection',
    'Google-Verbindung nicht möglich': 'Google connection not possible',
    'Kein offener Google-Vorgang. Bitte „Mit Google verbinden“ erneut starten.':
        'No open Google sign-in. Please start “Connect with Google” again.',
    'Mit Google verbinden': 'Connect with Google',
    'Weiter zu Google': 'Continue to Google',
    (
        '<p><a href="/google/kalender/wechseln?profile={profile}">Anderen Kalender '
        'wählen</a></p><p>Trennen beendet die Tokenausgabe für diese Verbindung. Bereits '
        'angelegte Termine bleiben; die Freigabe bei Google selbst wird nicht widerrufen.</p>'
    ):
        (
        '<p><a href="/google/kalender/wechseln?profile={profile}">Choose another '
        'calendar</a></p><p>Disconnecting stops issuing tokens for this connection. Events '
        'already created stay; the grant at Google itself is not revoked.</p>'
    ),
    '<h1>Anmeldung zurückgekehrt</h1><p>Zum sicheren Abschluss bitte die Verbindung öffnen.</p>':
        '<h1>Sign-in returned</h1><p>Please open the connection to finish securely.</p>',
    'Google-Postfach verbinden': 'Connect Google mailbox',
    'Microsoft-Postfach verbinden': 'Connect Microsoft mailbox',
    'Postfachverbindung trennen': 'Disconnect mailbox',
    'Dieses Zielprofil hat keine Google-Verbindung über Inboxstride.':
        'This target profile has no Google connection through Inboxstride.',
    'Verbindung trennen': 'Disconnect',
    '<h1>Anmeldung zurückgekehrt</h1><p>Zum sicheren Abschluss bitte die Zielauswahl öffnen.</p>':
        '<h1>Sign-in returned</h1><p>Please open the target selection to finish securely.</p>',
    (
        '<p role="status">Microsoft ist über Inboxstride verbunden. <a '
        'href="{link}">Microsoft erneut verbinden</a></p>'
    ):
        '<p role="status">Microsoft is connected through Inboxstride. <a href="{link}">Reconnect Microsoft</a></p>',
    '<p role="status">Notion ist über Inboxstride verbunden. <a href="{link}">Notion erneut verbinden</a></p>':
        '<p role="status">Notion is connected through Inboxstride. <a href="{link}">Reconnect Notion</a></p>',
    '<p><a class="button" href="{link}">Mit Microsoft verbinden</a></p>':
        '<p><a class="button" href="{link}">Connect with Microsoft</a></p>',
    '<p><a class="button" href="{link}">Mit Notion verbinden</a></p>':
        '<p><a class="button" href="{link}">Connect with Notion</a></p>',
    (
        '<p>Zielprofil {profile}. Nach der Anmeldung beim Anbieter prüfst du hier die '
        'Zielauswahl und übernimmst die Verbindung ausdrücklich. Die Verbindung selbst legt '
        'keine Einträge an.</p>'
    ):
        (
        '<p>Target profile {profile}. After signing in with the provider, review the target '
        'selection here and adopt the connection explicitly. The connection itself creates '
        'no entries.</p>'
    ),
    'Aktivierung nicht möglich. Bitte Probelauf und Bestätigung prüfen.':
        'Activation not possible. Please check the dry run and confirmation.',
    'Anmeldung zurückgekehrt': 'Sign-in returned',
    'Der Abschlussbeleg ist ungültig oder abgelaufen. Bitte erneut starten.':
        'The completion receipt is invalid or expired. Please start again.',
    'Die Anmeldung beim Anbieter wurde abgebrochen oder ist abgelaufen.':
        'The sign-in with the provider was cancelled or has expired.',
    (
        'Die Zielverbindung über Inboxstride ist für diese Installation nicht eingerichtet. '
        'Bitte den Betreiber informieren.'
    ):
        (
        'The target connection through Inboxstride is not configured for this installation. '
        'Please contact the operator.'
    ),
    'Gmail per OAuth verbinden': 'Connect Gmail via OAuth',
    'Microsoft erneut verbinden': 'Reconnect Microsoft',
    'Microsoft verbinden': 'Connect Microsoft',
    'Microsoft-Postfach per OAuth verbinden': 'Connect Microsoft mailbox via OAuth',
    'Mit Microsoft verbinden': 'Connect with Microsoft',
    'Mit Notion verbinden': 'Connect with Notion',
    'Notion erneut verbinden': 'Reconnect Notion',
    'Notion verbinden': 'Connect Notion',
    'Anmeldung fehlgeschlagen': 'Sign-in failed',
    'Zum Termin wird eine Anmeldung oder Rückmeldung erwähnt, für die es keine eigene Aufgabe gibt.':
        'The event mentions a registration or reply for which there is no separate task.',
    'IServ-Anmeldung fehlgeschlagen': 'IServ sign-in failed',
    'Google OAuth Client-ID': 'Google OAuth client ID',
    'Google OAuth Client-Schlüssel': 'Google OAuth client secret',
    'Google OAuth Refresh-Token': 'Google OAuth refresh token',
    'Microsoft Client-ID': 'Microsoft client ID',
    'Microsoft Client-Schlüssel': 'Microsoft client secret',
    'Microsoft Refresh-Token': 'Microsoft refresh token',
    'Notion-Verbindungstoken': 'Notion integration token',
    'Notion OAuth Client-ID': 'Notion OAuth client ID',
    'Notion OAuth Client-Schlüssel': 'Notion OAuth client secret',
    'Google-Anmeldung (Refresh-Token)': 'Google sign-in (refresh token)',
    'Microsoft-Client-ID': 'Microsoft client ID',
    'Höchstens {p0}, neueste zuerst. Mehr Belege, mehr Punkte; die Nutzlastgrenze kann ältere Belege auslassen.':
        'At most {p0}, newest first. More evidence, more points; the payload limit may leave out older evidence.',
    'Anmeldung mit Passwort festlegen oder ändern.': 'Set or change sign-in with a password.',
    (
        '<h1>Aktivierung nicht abgeschlossen</h1><p>Bitte Sitzung und Verbindungsstand '
        'prüfen. Ein bereits gespeicherter Wechsel wird vor einer Wiederholung '
        'abgeglichen.</p>'
    ):
        (
        '<h1>Activation incomplete</h1><p>Check your session and connection status. A saved '
        'change is reconciled before retrying.</p>'
    ),
    '<h1>Anmeldung abgebrochen</h1><p>Die Anmeldung wurde nicht abgeschlossen.</p>':
        '<h1>Sign-in cancelled</h1><p>Sign-in was not completed.</p>',
    (
        '<h1>Anmeldung läuft</h1><p>Code: <strong>{code}</strong></p><p><a href="{url}" '
        'rel="noreferrer">Beim Anbieter anmelden</a></p>'
    ):
        (
        '<h1>Signing in</h1><p>Code: <strong>{code}</strong></p><p><a href="{url}" '
        'rel="noreferrer">Sign in with provider</a></p>'
    ),
    '<h1>Anmeldung zurückgekehrt</h1><p><a data-oauth-return href="{href}">Sicher fortsetzen</a></p>':
        '<h1>Returned from sign-in</h1><p><a data-oauth-return href="{href}">Continue securely</a></p>',
    (
        '<h1>Postfach verbinden</h1><p>Nach erfolgreicher Anmeldung wird dieser Zugang für '
        'dieses Postfach sofort verwendet. Die Ordner werden automatisch lesend geprüft. Ein '
        'deaktiviertes Postfach bleibt deaktiviert; Abrufumfang und Abrufbeginn werden nicht '
        'erweitert.</p>'
    ):
        (
        '<h1>Connect mailbox</h1><p>After successful sign-in this access is used immediately '
        'for this mailbox. Folders are checked automatically with read-only requests. '
        'Disabled mailboxes remain disabled; retrieval scope and start date are '
        'preserved.</p>'
    ),
    (
        '<h1>Postfachaktivierung nicht abgeschlossen</h1><p>Bitte Sitzung und '
        'Postfachzuordnung prüfen. Ein unklarer Wechsel wird vor einer Wiederholung '
        'abgeglichen.</p>'
    ):
        (
        '<h1>Mailbox activation incomplete</h1><p>Check your session and mailbox assignment. '
        'An uncertain change is reconciled before retrying.</p>'
    ),
    (
        '<h1>{provider} verbinden</h1><p>Zielprofil {profile}. Nach erfolgreicher Anmeldung '
        'wird dieser Zugang für dieses Profil sofort verwendet. Die Anwendung prüft den '
        'Zugang automatisch. Eine notwendige Zielauswahl bleibt erhalten. Die Anmeldung legt '
        'keine Einträge an.</p><p>Zur sicheren Kontozuordnung wird auch die Kontokennung '
        'lesend geprüft.</p>'
    ):
        (
        '<h1>Connect {provider}</h1><p>Target profile {profile}. After successful sign-in '
        'this access is used immediately for this profile. Access is checked automatically. '
        'Any required target selection remains available. Sign-in creates no '
        'entries.</p><p>The account identifier is also checked with a read-only request to '
        'establish the account safely.</p>'
    ),
    '<p>Aktivierung nicht abgeschlossen. Bitte erneut anmelden oder den gespeicherten Stand prüfen.</p>':
        '<p>Activation incomplete. Sign in again or check the saved state.</p>',
    (
        '<p>Nach erfolgreicher Anmeldung wird dieser Zugang für dieses Profil sofort '
        'verwendet. Mailhelp prüft den Zugang und die Kontokennung automatisch. Eine '
        'notwendige Zielauswahl bleibt erhalten.</p>'
    ):
        (
        '<p>After successful sign-in this access is used immediately for this profile. '
        'Mailhelp checks access and the account identifier automatically. Any required '
        'target selection remains available.</p>'
    ),
    'Aktivierung noch nicht bestätigt. Den Verbindungsstand prüfen; keinen alten Zugang überschreiben.':
        'Activation not yet confirmed. Check the connection status; keep the previous access intact.',
    'Notion-Datenquelle auswählen': 'Select Notion data source',
    'Aktivierung fehlgeschlagen': 'Activation failed',
    'Anmeldung abgebrochen': 'Sign-in cancelled',
    'Anmeldung läuft': 'Sign-in in progress',
    '<p><a href="/google/kalender/wechseln?profile={profile}">Anderen Kalender wählen</a></p>':
        '<p><a href="/google/kalender/wechseln?profile={profile}">Choose another calendar</a></p>',
    (
        '<p>Trennen beendet die Tokenausgabe für diese Verbindung. Bereits angelegte '
        'Einträge bleiben; die Freigabe beim Anbieter selbst wird nicht widerrufen.</p>'
    ):
        (
        '<p>Disconnecting stops issuing tokens for this connection. Entries already created '
        'stay; the grant at the provider itself is not revoked.</p>'
    ),
    # 9.4: causes of failed activations (runtime/failure_reasons.py)
    'Google Tasks ist für diese Anmeldung noch nicht freigeschaltet.': (
        'Google Tasks is not yet enabled for this sign-in.'
    ),
    'Den Betreiber informieren; die bisherige Einstellung bleibt unverändert.': (
        'Inform the operator; the previous setting stays unchanged.'
    ),
    (
        'Im Google-Cloud-Projekt der Anmeldung die Google Tasks API aktivieren (APIs und Dienste)'
        ' und nach einigen Minuten erneut verbinden.'
    ): (
        "Enable the Google Tasks API in the sign-in's Google Cloud project (APIs & Services) and "
        'connect again after a few minutes.'
    ),
    'Google Kalender ist für diese Anmeldung noch nicht freigeschaltet.': (
        'Google Calendar is not yet enabled for this sign-in.'
    ),
    (
        'Im Google-Cloud-Projekt der Anmeldung die Google Calendar API aktivieren und nach '
        'einigen Minuten erneut verbinden.'
    ): (
        "Enable the Google Calendar API in the sign-in's Google Cloud project and connect again "
        'after a few minutes.'
    ),
    'Eine benötigte Schnittstelle des Anbieters ist für diese Anmeldung nicht freigeschaltet.': (
        'A required provider API is not enabled for this sign-in.'
    ),
    'Im Projekt des Anbieters die benötigte API aktivieren und erneut verbinden.': (
        "Enable the required API in the provider's project and connect again."
    ),
    'Bei der Anmeldung wurden nicht alle benötigten Berechtigungen erteilt.': (
        'Not all required permissions were granted during sign-in.'
    ),
    'Erneut verbinden und auf der Zustimmungsseite alle angefragten Berechtigungen auswählen.': (
        'Connect again and select every requested permission on the consent page.'
    ),
    'Prüfen, ob alle Scopes auf dem Zustimmungsbildschirm des OAuth-Clients eingetragen sind.': (
        "Check that every scope is listed on the OAuth client's consent screen."
    ),
    'Der Anbieter hat die neue Anmeldung abgelehnt.': 'The provider rejected the new sign-in.',
    'Erneut verbinden; dabei das richtige Konto wählen.': 'Connect again and choose the right account.',
    'Das Konto hat keine Berechtigung für das gewählte Ziel.': 'The account has no permission for the chosen target.',
    'Ein Ziel wählen, in das dieses Konto schreiben darf, oder mit einem anderen Konto verbinden.': (
        'Choose a target this account may write to, or connect another account.'
    ),
    'Das gewählte Ziel gibt es in diesem Konto nicht.': 'The chosen target does not exist in this account.',
    'Erneut verbinden und ein vorhandenes Ziel auswählen.': 'Connect again and choose an existing target.',
    'Der Anbieter begrenzt gerade die Zahl der Anfragen.': 'The provider is currently limiting the number of requests.',
    'Einige Minuten warten und dann fortsetzen.': 'Wait a few minutes, then continue.',
    'Der Anbieter hat mit einem Fehler geantwortet.': 'The provider answered with an error.',
    'Später fortsetzen; bleibt es dabei, erneut verbinden.': 'Continue later; if it persists, connect again.',
    'Die Freigabe beim Anbieter ist nicht mehr gültig oder unvollständig.': (
        'The grant at the provider is no longer valid or incomplete.'
    ),
    'Erneut verbinden und alle angefragten Berechtigungen erteilen.': (
        'Connect again and grant every requested permission.'
    ),
    'In einigen Minuten fortsetzen.': 'Continue in a few minutes.',
    'Zustand des Anmeldedienstes prüfen (Container, nginx, Zertifikate der Instanz).': (
        "Check the sign-in service (container, nginx, the instance's certificates)."
    ),
    'Die Anmeldung ist beim Betreiber noch nicht vollständig eingerichtet.': (
        'The operator has not finished setting up this sign-in yet.'
    ),
    'Den Betreiber informieren.': 'Inform the operator.',
    'OAuth-Client und Fähigkeiten des Anmeldedienstes prüfen; gegebenenfalls den Anmeldedienst aktualisieren.': (
        "Check the OAuth client and the sign-in service's features; update the sign-in service if"
        ' needed.'
    ),
    'Der Anmeldedienst hat diese Verbindung nicht angenommen.': 'The sign-in service did not accept this connection.',
    'Erneut verbinden.': 'Connect again.',
    'Im Ereignisprotokoll des Anmeldedienstes den Ablehnungsgrund zur Instanz prüfen.': (
        "Check the refusal reason for this instance in the sign-in service's event log."
    ),
    'Das Postfach hat die Anmeldung abgelehnt.': 'The mailbox rejected the sign-in.',
    'Beim Mailanbieter IMAP-Zugriff erlauben und erneut verbinden.': (
        'Allow IMAP access at the mail provider and connect again.'
    ),
    'Die Einrichtung wurde inzwischen an anderer Stelle geändert.': (
        'The setup has been changed elsewhere in the meantime.'
    ),
    'Die Seite neu laden und erneut verbinden.': 'Reload the page and connect again.',
    'Mit dieser Anmeldung wäre die Konfiguration nicht gültig.': (
        'With this sign-in the configuration would not be valid.'
    ),
    'Die übrigen Angaben der Einrichtung prüfen und speichern, dann erneut verbinden.': (
        'Check and save the other setup details, then connect again.'
    ),
    'Die Sitzung ist abgelaufen oder gehört zu einem anderen Gerät.': (
        'The session has expired or belongs to another device.'
    ),
    'Neu anmelden und den Vorgang fortsetzen.': 'Sign in again and continue.',
    'Der Anbieter war über das Netzwerk nicht erreichbar.': 'The provider could not be reached over the network.',
    'Später fortsetzen.': 'Continue later.',
    'Der Anbieter hat nicht rechtzeitig geantwortet.': 'The provider did not answer in time.',
    'Die Aktivierung ist aus einem nicht eingeordneten Grund gescheitert.': (
        'The activation failed for an unclassified reason.'
    ),
    'Fortsetzen oder erneut verbinden; die bisherige Einstellung bleibt unverändert.': (
        'Continue or connect again; the previous setting stays unchanged.'
    ),
    'Im Anwendungsprotokoll die Zeile activation_transition mit dieser Auftragsnummer prüfen.': (
        'Check the activation_transition line with this order number in the application log.'
    ),
    'Ursache für den Betreiber: {code}': 'Cause for the operator: {code}',
    # 9.4: causes of failed access checks on the status page (runtime/failure_reasons.py)
    'angemeldet, aber noch kein Ziel gewählt – in der Einrichtung das Ziel auswählen': (
        'signed in, but no target chosen yet – choose the target in the setup'
    ),
    'Anmeldung abgelehnt – Zugangsdaten erneuern oder erneut verbinden': (
        'sign-in refused – renew the credentials or connect again'
    ),
    'Schnittstelle im Projekt des Anbieters nicht aktiviert': "API not enabled in the provider's project",
    'keine Berechtigung für das gewählte Ziel': 'no permission for the chosen target',
    'Ziel nicht gefunden – Auswahl prüfen': 'target not found – check the choice',
    'Freigabe nicht mehr gültig – erneut verbinden': 'grant no longer valid – connect again',
    'Ziel schreibgeschützt – ein beschreibbares Ziel wählen': 'target is read-only – choose a writable target',
    'Berechtigung fehlt – erneut verbinden und alle Berechtigungen erteilen':
        'permission missing – connect again and grant every permission',
    'Anmeldedienst nicht erreichbar': 'sign-in service unreachable',
    'Dienst nicht erreichbar': 'service unreachable',
    # 9.10.0: the four connection states (web.connection_state).
    'Funktionsfähig': 'Working',
    'Eingeschränkt': 'Limited',
    'Handlung nötig': 'Action needed',
    'Ungeprüft': 'Not checked',
    'Anmeldung erneuern.': 'Renew the sign-in.',
    'Berechtigung und Ziel prüfen.': 'Check the permission and the target.',
    'Einstellung prüfen.': 'Check the setting.',
    'Vorübergehend nicht erreichbar; später erneut prüfen.': 'Temporarily unreachable; check again later.',
    'Ein Ordner war beim letzten Abruf nicht lesbar.': 'A folder could not be read at the last fetch.',
    'Stand: {when}': 'As of {when}',
    # 9.10.1: the connections page (web.connections_site).
    'Verbindungen': 'Connections',
    'Postfächer, Kalender und Aufgabenlisten je Konto und Profil an einem Ort.':
        'Mailboxes, calendars and task lists per account and profile in one place.',
    'Zustand, Ziel und Reparatur aller Verbindungen je Konto und Profil':
        'State, target and repair of every connection per account and profile',
    'Zustand, Ziel und Reparatur deiner Postfächer, Kalender und Aufgabenlisten.':
        'State, target and repair of your mailboxes, calendars and task lists.',
    'Zustand': 'State',
    'Letzte Prüfung': 'Last check',
    'Umfang': 'Scope',
    'Jetzt prüfen': 'Check now',
    'Betrieb': 'Operation',
    'Mails lesen': 'Read mail',
    'Elternbriefe lesen': 'Read parent letters',
    'Termine nach Bestätigung eintragen': 'Add events after confirmation',
    'Aufgaben nach Bestätigung anlegen': 'Create tasks after confirmation',
    'Nachrichten senden und Freigaben empfangen': 'Send messages and receive approvals',
    'Postfach bearbeiten': 'Edit mailbox',
    'IServ-Konto bearbeiten': 'Edit IServ account',
    'Zielprofil bearbeiten': 'Edit target profile',
    'Zielprofil {label} ({number})': 'Target profile {label} ({number})',
    'noch nicht gewählt': 'not chosen yet',
    'Das kann nur der Betreiber beheben; bitte ihn informieren.':
        'Only the operator can fix this; please let them know.',
    'Häufig genutzt': 'Frequently used',
    'Konten und Zugänge': 'Accounts and access',
    'Auswertung und Antworten': 'Analysis and replies',
    'Betrieb und Daten': 'Operation and data',
    'Kalender, Antworten und Regeln': 'Calendar, replies and rules',
    'Konto und Verbrauch': 'Account and usage',
}
