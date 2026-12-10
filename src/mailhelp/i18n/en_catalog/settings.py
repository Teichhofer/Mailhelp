"""English translations: settings domain (Planung 9.1)."""
from __future__ import annotations

CATALOG: dict[str, str] = {
    'Einstellungen': 'Settings',
    'Sprache': 'Language',
    'Ende angenommen: Standarddauer {minutes} Min.': 'Assumed end: default duration {minutes} min',
    'Standardwerte übernommen': 'Defaults applied',
    '{count} gespeicherte Datensätze sind beschädigt und werden nicht angezeigt. Bitte die Protokolle prüfen.':
        '{count} stored records are damaged and not shown. Please check the logs.',
    (
        'Der vollständige Mailtext ist nicht mehr gespeichert (automatische Löschung nach '
        'Abschluss und Aufbewahrungsfrist).'
    ):
        'The full email text is no longer stored (deleted automatically after completion and the retention period).',
    'Standarddauer inzwischen geändert': 'Default duration changed in the meantime',
    'Die Aktion ist fehlgeschlagen; Details stehen im Protokoll.': 'The action failed; details are in the log.',
    'Beschädigte Web-Eingaben wurden isoliert. Bitte die Protokolle prüfen.':
        'Damaged web inputs were isolated. Please check the logs.',
    'Einstellungen werden gespeichert': 'Saving settings',
    'Technische LLM-Analyse & Metriken': 'Technical LLM analysis & metrics',
    'Standardmäßig aus. Ein Probelauf zählt nur, was aussortiert würde; erst „an“ spart KI-Aufrufe.':
        'Off by default. A trial only counts what would be sorted out; only “on” saves AI calls.',
    (
        'Diese Funktion verbindet echte Konten, ändert Einstellungen oder ruft eine KI auf. '
        'In der Demo ist sie gesperrt.'
    ):
        'This feature connects real accounts, changes settings or calls an AI. It is disabled in the demo.',
    ' – bitte Protokolle prüfen': ' – please check the logs',
    (
        'Die Beispieldaten bleiben in ihrer bisherigen Sprache. Starte die Demo neu, um die '
        'Beispieldaten in der gewählten Sprache zu laden.'
    ):
        'The sample data keeps its original language. Restart the demo to load sample data in your chosen language.',
    'Sprache für diesen Aufruf (de oder en)': 'Language for this invocation (de or en)',
    'ANZAHL Mails über Standardpfad und Ollama vergleichen; nur relevante Mails weiter analysieren':
        'Compare ANZAHL emails using the standard pipeline and Ollama; analyse only relevant emails further',
    'Benachrichtigungen sind für diese Seite blockiert. In den Browsereinstellungen erlauben.':
        'Notifications are blocked for this site. Allow them in your browser settings.',
    'Das Browser-Abonnement konnte nicht angelegt werden. Benachrichtigungseinstellungen prüfen.':
        'The browser subscription could not be created. Check your notification settings.',
    'Der Test hat das Zeitlimit erreicht. Prüfstand neu laden und später erneut testen.':
        'The test timed out. Reload the test status and try again later.',
    'Keine Einstellung gefunden.': 'No matching setting found.',
    '<p class="meta">Volltext nach Ablauf der Aufbewahrungsfrist entfernt.</p>':
        '<p class="meta">Full text removed after retention period expires.</p>',
    (
        '<p class="meta">Gezeigt werden nur Mails, die Mailhelp noch gespeichert hat – nicht '
        'der ganze Posteingang. Nach Ablauf der Aufbewahrungsfrist für Mailinhalte findet '
        'die Suche nur noch Absender, Betreff und Zusammenfassung.</p>'
    ):
        (
        '<p class="meta">Only Mails that Mailhelp still has stored are shown – not the '
        'entire inbox. After the retention period for email contents expires, the search '
        'finds only sender, subject, and summary.</p>'
    ),
    '<p class="meta">Einstellungen</p><ul class="help-sources">{p0}</ul>':
        '<p class="meta">Settings</p><ul class="help-sources">{p0}</ul>',
    '<p><a href="{p0}">Zurück zu den Einstellungen</a></p>': '<p><a href="{p0}">Back to settings</a></p>',
    '<h1>Einstellungen</h1>': '<h1>Settings</h1>',
    '<h1>Auswertung</h1><p>Noch keine Metrikerfassung verfügbar.</p>':
        '<h1>Statistics</h1><p>No metrics collection available yet.</p>',
    '</fieldset><fieldset><legend>3. Kosten und Budget</legend>':
        '</fieldset><fieldset><legend>3. Costs and budget</legend>',
    '<p>Reserviert: {p0} Tokens, {p1} USD des gewählten Budgets.</p>':
        '<p>Reserved: {p0} tokens, {p1} USD of the selected budget.</p>',
    'Das Budget reicht für die typische Schätzung nicht aus. Bitte mindestens {p0} USD angeben.':
        'The budget is not sufficient for the typical estimate. Please specify at least {p0} USD.',
    'Analyse beschädigt; bitte Protokolle prüfen.': 'Analysis corrupted; please check logs.',
    'Verarbeitungsweg beschädigt; bitte Protokolle prüfen.': 'Processing path corrupted; please check logs.',
    (
        '<section class="card"><h2><a href="/einstellungen/postfaecher/{p0}">{p1}</a> · '
        '{p2}</h2><p class="meta">{p3}:{p4} · {p5} · {p6}</p><p><a class="button small" '
        'href="/einstellungen/postfaecher/{p7}">Einstellungen</a></p></section>'
    ):
        (
        '<section class="card"><h2><a href="/einstellungen/postfaecher/{p0}">{p1}</a> · '
        '{p2}</h2><p class="meta">{p3}:{p4} · {p5} · {p6}</p><p><a class="button small" '
        'href="/einstellungen/postfaecher/{p7}">Settings</a></p></section>'
    ),
    '<p>Die Nachanalyse ist in den Einstellungen ausgeschaltet.</p>': '<p>Reanalysis is disabled in Settings.</p>',
    (
        '<p>Mailhelp analysiert diese Mail (Analyserunde {p0}) mit den aktuellen '
        'Einstellungen erneut. Bestehende Vorschläge und Entscheidungen bleiben erhalten; '
        'neue Befunde erscheinen nur als unbestätigte Vorschläge, nichts wird automatisch '
        'angelegt.</p><p class="meta">Budget: höchstens {p1} kostenpflichtige Modellaufrufe; '
        'heute noch {p2} von {p3} Nachanalysen möglich. Die tatsächlichen Kosten zeigt die '
        'Auswertung.</p><form method="post" action="/mail/{p4}/nachanalyse">'
    ):
        (
        '<p>Mailhelp analyzes this Email (analysis round {p0}) again with the current '
        'Settings. Existing Proposals and decisions are retained; new findings appear only '
        'as unconfirmed Proposals, nothing is created automatically.</p><p '
        'class="meta">Budget: at most {p1} paid model calls; today {p2} of {p3} reanalyses '
        'still possible. The actual costs are shown in Statistics.</p><form method="post" '
        'action="/mail/{p4}/nachanalyse">'
    ),
    (
        '<form method="post" action="/serie/{p0}" class="stack"><input type="hidden" '
        'name="csrf" value="{p1}"><fieldset><legend>Angezeigte Termine '
        '({p2})</legend>{p3}</fieldset><button class="button" name="action" '
        'value="select">Auswahl aktualisieren</button><fieldset><legend>Gemeinsame '
        'Uhrzeit</legend><label>Beginn <input name="start" type="time"></label><label>Ende '
        '(optional; sonst Standarddauer) <input name="end" type="time"></label><p>Speichern '
        'erstellt nur neue Versionen. Die Anlage muss danach separat bestätigt '
        'werden.</p><button class="button" name="action" value="answer">Zeit für die Auswahl '
        'speichern</button></fieldset>{p4}</form><p><a href="/">Zur Übersicht</a></p>'
    ):
        (
        '<form method="post" action="/serie/{p0}" class="stack"><input type="hidden" '
        'name="csrf" value="{p1}"><fieldset><legend>Displayed events '
        '({p2})</legend>{p3}</fieldset><button class="button" name="action" '
        'value="select">Update selection</button><fieldset><legend>Common '
        'time</legend><label>Start <input name="start" type="time"></label><label>End '
        '(optional; otherwise default duration) <input name="end" '
        'type="time"></label><p>Saving only creates new versions. Creation must then be '
        'confirmed separately.</p><button class="button" name="action" value="answer">Save '
        'time for selection</button></fieldset>{p4}</form><p><a href="/">To the '
        'overview</a></p>'
    ),
    '<section class="settings-section"><h2>Einstellungen</h2>{p0}</section>':
        '<section class="settings-section"><h2>Settings</h2>{p0}</section>',
    (
        '<p class="settings-shortcuts"><a class="button small" '
        'href="/einstellungen/benachrichtigungen">Benachrichtigungsprofil: Ruhezeiten und '
        'Kanäle</a> <a class="button small" '
        'href="/benachrichtigungen">Zustellhistorie</a></p>'
    ):
        (
        '<p class="settings-shortcuts"><a class="button small" '
        'href="/einstellungen/benachrichtigungen">Notification profile: Quiet hours and '
        'channels</a> <a class="button small" href="/benachrichtigungen">Delivery '
        'history</a></p>'
    ),
    'Keine Einstellung zu „{p0}“ gefunden.': 'No setting found for “{p0}”.',
    'Aufbewahrung kann Inhalte unwiderruflich entfernen.': 'Retention can irreversibly remove content.',
    (
        '<p>Welche Modelle mit welchen Parametern arbeiten, zeigt <a '
        'href="/einstellungen?bereich=ki">Einstellungen → KI und Auswertung</a>; geändert '
        'werden sie in <code>prompts.yaml</code>. Tests unter Diagnose starten.</p>'
    ):
        (
        '<p>Which models work with which parameters is shown in <a '
        'href="/einstellungen?bereich=ki">Settings → AI and Statistics</a>; they are changed '
        'in <code>prompts.yaml</code>. Start tests under Diagnosis.</p>'
    ),
    'Weitere Einstellungen': 'Other settings',
    'Betrieb (Standard und Ollama)': 'Operation (default and Ollama)',
    'Betrieb mit Standard-KI': 'Operation with default AI',
    'Zeitzone': 'Time zone',
    'Standarddauer Videokonferenz (Minuten)': 'Default duration for video conference (minutes)',
    'Standarddauer Präsenztermin (Minuten)': 'Default duration for in-person event (minutes)',
    'Das Aufrufbudget dieser Nachanalyse ist aufgebraucht.': 'The call budget for this re-analysis has been used up.',
    'Die Nachanalyse ist in den Einstellungen ausgeschaltet.': 'Re-analysis is disabled in Settings.',
    'Regeln aus den protokollierten Entscheidungen verbessern.': 'Improve rules from the logged decisions.',
    'Abrufintervall (Sekunden)': 'Fetch interval (seconds)',
    'Sprache der Oberfläche': 'Interface language',
    'Metrikerfassung aktivieren': 'Enable metrics collection',
    'Zeitlimit (s)': 'Time limit (s)',
    'KI-Anfragen vollständig protokollieren': 'Log AI requests in full',
    'KI-Antworten vollständig protokollieren': 'Log AI responses in full',
    'Ausführliches Protokoll': 'Detailed log',
    'Abrufintervall, Zeitzone, Mailgrenzen, Zeitlimits und Wiederholungen':
        'Fetch interval, time zone, mail limits, time limits, and retries',
    'Aufrufbudget und Mailgrenzen': 'Call budget and mail limits',
    'Zeitlimits und Wiederholungen': 'Time limits and retries',
    'Daten und Protokolle': 'Data and logs',
    'Originalanhänge, Aufbewahrung und Protokollierung': 'Original attachments, retention, and logging',
    'Aufbewahrung': 'Retention',
    'Zeitzone (IANA)': 'Time zone (IANA)',
    (
        'Ausführliches Protokoll: alle Routineanfragen und wiederholten Fehler aufzeichnen. '
        'Standard aus; unveränderte Ordnerzahlen erscheinen einmal pro Stunde und '
        'wiederholte Fehler alle 15 Minuten. Vollständige KI-Inhalte bleiben separat '
        'zuschaltbar.'
    ):
        (
        'Detailed log: record all routine requests and repeated errors. Default off; '
        'unchanged folder counts appear once per hour and repeated errors every 15 minutes. '
        'Full AI content remains separately switchable.'
    ),
    (
        'Eindeutige lokale Uhrzeiten im Format HH:MM, durch Komma, Semikolon oder '
        'Leerzeichen getrennt, etwa 07:00, 13:00, 18:00. Verwendet die konfigurierte '
        'Zeitzone. Aktiviert muss mindestens eine Uhrzeit angegeben sein.'
    ):
        (
        'Unique local times in HH:MM format, separated by comma, semicolon, or space, for '
        'example 07:00, 13:00, 18:00. Uses the configured time zone. When enabled, at least '
        'one time must be specified.'
    ),
    (
        '1–50 mögliche offene Vorschläge je semantischem KI-Vergleich; Standard 8. Weitere '
        'plausible Treffer blockieren die automatische Zuordnung, statt als fehlende '
        'Dublette zu gelten. Ein fehlender Vergleichsprompt erfordert bei unklaren Fällen '
        'eine manuelle Zuordnung.'
    ):
        (
        '1–50 possible open proposals per semantic AI comparison; default 8. Additional '
        'plausible matches block automatic assignment instead of being considered a missing '
        'duplicate. A missing comparison prompt requires manual assignment in unclear cases.'
    ),
    (
        'Zeitzone für lokale Datums- und Zeitangaben, z. B. Europe/Berlin mit automatischer '
        'Sommerzeit oder UTC ohne Zeitumstellung. Verwende einen gültigen '
        'IANA-Zeitzonennamen. Eine andere Zone verändert die Interpretation lokaler '
        'Terminzeiten und deren Anzeige.'
    ):
        (
        'Time zone for local date and time specifications, e.g. Europe/Berlin with automatic '
        'daylight saving time or UTC without daylight saving time changes. Use a valid IANA '
        'time zone name. A different zone changes the interpretation of local event times '
        'and their display.'
    ),
    (
        'Budget von 1–600 KI-Aufrufen pro Minute. Ein kleinerer Wert bremst die Verarbeitung '
        'und reduziert Lastspitzen; ein größerer erlaubt mehr Aufrufe, soweit Anbieter und '
        'übrige Grenzen dies zulassen. Dies ist keine feste Geld- oder Tageskostengrenze.'
    ):
        (
        'Budget of 1–600 AI calls per minute. A smaller value slows processing and reduces '
        'load spikes; a larger one allows more calls, as far as the provider and other '
        'limits permit. This is not a fixed monetary or daily cost limit.'
    ),
    (
        'Maximale Größe je Anhang für lokale Textextraktion und OCR: 1024–100000000 Bytes; '
        'Standard 5000000 Bytes (5 MB). Größere Anhänge werden nicht ausgewertet. Die '
        'Nachricht erhält immer einen Vorschlag zur manuellen Prüfung; weitere Nachrichten '
        'werden weiter abgerufen.'
    ):
        (
        'Maximum size per attachment for local text extraction and OCR: 1024–100000000 '
        'bytes; default 5000000 bytes (5 MB). Larger attachments are not evaluated. The '
        'message always receives a proposal for manual review; further messages continue to '
        'be retrieved.'
    ),
    (
        'Größengrenze für aufbereitete Maildaten an die KI: 1–100000000 Bytes, keine '
        'Tokenzahl; Standard 500000. Größere Werte erlauben mehr Inhalt und können Kosten '
        'und Laufzeit erhöhen. Zu große aufbereitete Inhalte werden abgewiesen; ein '
        'kleinerer Wert ist keine automatische Zusammenfassung.'
    ):
        (
        'Size limit for prepared email data sent to the AI: 1–100000000 bytes, not a token '
        'count; default 500000. Larger values allow more content and can increase costs and '
        'runtime. Prepared content that is too large is rejected; a smaller value is not an '
        'automatic summary.'
    ),
    (
        'Mindeststufe der Konsolenmeldungen: DEBUG zeigt auch Diagnoseangaben, INFO den '
        'normalen Ablauf, WARNING nur Warnungen und schwerere Meldungen, ERROR Fehler und '
        'CRITICAL nur schwerste Fehler. Höhere Stufen reduzieren die Ausgabe und erschweren '
        'die Fehlersuche. Inhaltsprotokolle werden separat gesteuert.'
    ):
        (
        'Minimum level of console messages: DEBUG also shows diagnostic information, INFO '
        'the normal flow, WARNING only warnings and more severe messages, ERROR errors, and '
        'CRITICAL only the most severe errors. Higher levels reduce output and make '
        'troubleshooting harder. Content logs are controlled separately.'
    ),
    (
        'ja (true) erfasst Messwerte zu KI-Aufrufen, Laufzeiten und Kosten ohne Mailinhalte. '
        'nein (false) stoppt neue Messungen; bereits erfasste Werte bleiben bis zur '
        'Bereinigung vorhanden. Diese Einstellung schaltet weder KI-Aufrufe noch die '
        'allgemeinen Logs ab.'
    ):
        (
        'yes (true) records metrics for AI calls, runtimes, and costs without email content. '
        'no (false) stops new measurements; already recorded values remain until cleanup. '
        'This setting disables neither AI calls nor the general logs.'
    ),
    (
        'Aufbewahrung einzelner Messungen: 1–3650 Tage. 30 hält ungefähr einen Monat, 90 '
        'ungefähr drei Monate vor. Kürzere Fristen sparen Speicher, schränken aber '
        'rückblickende Auswertungen ein. Ältere Messungen werden bereinigt; disabled und '
        'unlimited sind hier nicht erlaubt.'
    ):
        (
        'Retention of individual measurements: 1–3650 days. 30 retains approximately one '
        'month, 90 approximately three months. Shorter periods save storage but restrict '
        'retrospective statistics. Older measurements are cleaned up; disabled and unlimited '
        'are not allowed here.'
    ),
    (
        'Aufbewahrung von KI-Diagnosedaten im Vorgang, etwa Zusammenfassung und '
        'Validierungsfehlern; separate JSONL-Logdateien haben eigene Fristen. 1–3650 '
        'bedeutet volle Tage seit der letzten Aktualisierung des abgeschlossenen Vorgangs. '
        'Kleinere Werte entfernen Inhalte früher. disabled entfernt sie beim nächsten '
        'Bereinigungslauf, unlimited bewahrt sie ohne Frist auf. Offene Vorgänge bleiben '
        'geschützt. Entfernte Inhalte lassen sich durch späteres Verlängern der Frist nicht '
        'wiederherstellen.'
    ):
        (
        'Retention of AI diagnostic data in the item, such as summary and validation errors; '
        'separate JSONL log files have their own deadlines. 1–3650 means full days since the '
        'last update of the completed item. Smaller values remove content earlier. disabled '
        'removes them on the next cleanup run, unlimited keeps them without a deadline. Open '
        'items remain protected. Removed content cannot be restored by later extending the '
        'deadline.'
    ),
    (
        'Aufbewahrung archivierter Analysen. null übernimmt die Frist für KI-Diagnosedaten '
        '(debug_llm_days). 1–3650 bedeutet volle Tage seit der letzten Aktualisierung des '
        'abgeschlossenen Vorgangs. Kleinere Werte entfernen Inhalte früher. disabled '
        'entfernt sie beim nächsten Bereinigungslauf, unlimited bewahrt sie ohne Frist auf. '
        'Offene Vorgänge bleiben geschützt. Entfernte Inhalte lassen sich durch späteres '
        'Verlängern der Frist nicht wiederherstellen.'
    ):
        (
        'Retention of archived analyses. null adopts the deadline for AI diagnostic data '
        '(debug_llm_days). 1–3650 means full days since the last update of the completed '
        'item. Smaller values remove content earlier. disabled removes them on the next '
        'cleanup run, unlimited keeps them without a deadline. Open items remain protected. '
        'Removed content cannot be restored by later extending the deadline.'
    ),
    (
        'Aufbewahrung des Vorgangsverlaufs und der Inhalte historischer Vorschlagsversionen; '
        'Kennungen zum Schutz vor Doppelanlagen bleiben erhalten. Standard 90 Tage. 1–3650 '
        'bedeutet volle Tage seit der letzten Aktualisierung des abgeschlossenen Vorgangs. '
        'Kleinere Werte entfernen Inhalte früher. disabled entfernt sie beim nächsten '
        'Bereinigungslauf, unlimited bewahrt sie ohne Frist auf. Offene Vorgänge bleiben '
        'geschützt. Entfernte Inhalte lassen sich durch späteres Verlängern der Frist nicht '
        'wiederherstellen.'
    ):
        (
        'Retention of the item history and the content of historical proposal versions; '
        'identifiers to protect against duplicate creations are retained. Default 90 days. '
        '1–3650 means full days since the last update of the completed item. Smaller values '
        'remove content earlier. disabled removes them on the next cleanup run, unlimited '
        'keeps them without a deadline. Open items remain protected. Removed content cannot '
        'be restored by later extending the deadline.'
    ),
    (
        'ja (true) speichert Originaldokumente (PDF, Word, Excel, OpenDocument, Text, '
        'Bilder) neu verarbeiteter Mails zum Herunterladen in der Weboberfläche. nein '
        '(false) speichert nur Bildvorschauen. Gespeicherte Originale werden mit der '
        'Aufbewahrungsfrist für Mailinhalte gelöscht.'
    ):
        (
        'yes (true) stores original documents (PDF, Word, Excel, OpenDocument, text, images) '
        'of newly processed Mails for download in the Web interface. no (false) stores only '
        'image previews. Stored originals are deleted with the retention period for email '
        'content.'
    ),
    (
        'Höchstens so viele Bytes an Originalen je Mail: 1024–524288000 (Standard 50 MB). '
        'Weitere Anhänge derselben Mail werden nicht gespeichert.'
    ):
        (
        'At most this many bytes of originals per email: 1024–524288000 (default 50 MB). '
        'Additional attachments of the same email are not stored.'
    ),
    (
        'Höchstens so viele Bilder je Mail werden ausgewertet: 1–10; Standard 3. Mehr Bilder '
        'erfassen umfangreiche Scans vollständiger und erhöhen Kosten und Laufzeit.'
    ):
        (
        'At most this many images per email are evaluated: 1–10; default 3. More images '
        'capture extensive scans more completely and increase costs and runtime.'
    ),
    (
        'Zusätzliche Größengrenze für die Bildauswertung: 10240–50000000 Bytes; Standard '
        '5000000 (5 MB). Die Texterkennungsgrenze limits.max_attachment_bytes gilt '
        'zusätzlich; bei ihrer Überschreitung entsteht eine manuelle Prüfaufgabe.'
    ):
        (
        'Additional size limit for image evaluation: 10240–50000000 bytes; default 5000000 '
        '(5 MB). The text recognition limit limits.max_attachment_bytes applies '
        'additionally; exceeding it creates a manual review task.'
    ),
    (
        'Bilder werden vor der Übertragung auf diese längste Kante verkleinert: 512–4096 '
        'Pixel; Standard 1600. Größere Werte erhalten feine Schrift besser und erhöhen '
        'Datenmenge und Kosten.'
    ):
        (
        'Images are scaled down to this longest edge before transmission: 512–4096 pixels; '
        'default 1600. Larger values preserve fine text better and increase data volume and '
        'costs.'
    ),
    (
        'Ein Bericht pausiert nach so vielen gelesenen Mails: 1–20000; Standard 2000. '
        'Größere Werte erfassen längere Zeiträume und erhöhen Laufzeit und KI-Kosten.'
    ):
        (
        'A report pauses after this many read Mails: 1–20000; default 2000. Larger values '
        'capture longer periods and increase runtime and AI costs.'
    ),
    (
        'Zusätzliche Obergrenze je Bericht; Standard 7500. Es gelten höchstens 1,5 KI-Aufrufe '
        'je gezählter Mail innerhalb der Mailgrenze, abgerundet, und insgesamt höchstens 7500. '
        'Kleinere konfigurierte Grenzen gelten weiterhin; alte Werte bis 50000 bleiben lesbar. '
        'Reparaturen und nachgeforderte Terminsuchen zählen mit; Fortsetzen setzt den Zähler nicht zurück.'
    ):
        (
        'Additional ceiling per report; default 7500. At most 1.5 AI calls per listed email within '
        'the mail limit, rounded down, and at most 7500 in total. Smaller configured limits still '
        'apply; legacy values up to 50000 remain readable. Repairs and requested event extractions '
        'count towards the limit; resuming does not reset the counter.'
    ),
    (
        'Anteil von limits.llm_calls_per_minute, den ein laufender Bericht nutzen darf: '
        'größer als 0 bis 1; Standard 0.5. Kleinere Werte lassen der normalen '
        'Mailverarbeitung mehr Spielraum und verlangsamen den Bericht.'
    ):
        (
        'Share of limits.llm_calls_per_minute that a running report may use: greater than 0 '
        'up to 1; default 0.5. Smaller values leave more room for normal email processing '
        'and slow down the report.'
    ),
    (
        'Volltexte im Export werden auf so viele Zeichen gekürzt: 1000–32000; Standard '
        '30000, passend zur Zellgrenze von Excel.'
    ):
        (
        'Full texts in the export are truncated to this many characters: 1000–32000; default '
        "30000, matching Excel's cell limit."
    ),
    (
        'ja (true) schreibt Meldungen ins Terminal bzw. in das Containerprotokoll. nein '
        '(false) unterdrückt die Konsolenausgabe; die Logdatei bleibt davon unberührt.'
    ):
        (
        'yes (true) writes messages to the terminal or the container log. no (false) '
        'suppresses console output; the log file remains unaffected.'
    ),
    (
        'Aufbewahrung des Lernbestands manueller Entscheidungen (Mail, KI-Ergebnisse, '
        'Vorschlag vorher und nachher): 1–3650 bedeutet volle Tage seit der Entscheidung. '
        'unlimited (Standard) bewahrt ohne Frist auf, disabled zeichnet nichts mehr auf und '
        'leert den Bestand beim nächsten Bereinigungslauf. Entfernte Datensätze lassen sich '
        'nicht wiederherstellen.'
    ):
        (
        'Retention of the learning store of manual decisions (Email, AI results, proposal '
        'before and after): 1–3650 means full days since the decision. unlimited (default) '
        'retains without a Deadline, disabled records nothing further and clears the store '
        'on the next cleanup run. Removed records cannot be restored.'
    ),
    (
        'Abstand der Aufbewahrungsbereinigung in Minuten: 0–1440; Standard 60. Die '
        'Bereinigung läuft im Verarbeitungsablauf und hält währenddessen Mailabruf und '
        'Web-Aktionen kurz an. 0 bereinigt bei jedem Abrufzyklus; größere Werte entfernen '
        'abgelaufene Inhalte entsprechend später.'
    ):
        (
        'Interval of retention cleanup in minutes: 0–1440; default 60. The cleanup runs in '
        'the processing flow and briefly pauses mail retrieval and web actions during it. 0 '
        'cleans up on every retrieval cycle; larger values remove expired contents '
        'correspondingly later.'
    ),
    (
        'ja (true) übernimmt vollständige KI-Anfragen und -Antworten aus dem KI-Log in jeden '
        'Datensatz des Entscheidungs-Lernbestands; sie sind nur vorhanden, wenn das KI-Log '
        'diese Inhalte protokolliert. nein (false, Standard) speichert nur die Aufruf-IDs.'
    ):
        (
        'yes (true) copies full AI requests and responses from the AI log into each record '
        'of the decision learning store; they are present only if the AI log logs these '
        'contents. no (false, default) stores only the call IDs.'
    ),
    (
        'OpenRouter: Zeitlimit eines Aufrufversuchs: 1–300 Sekunden. Kleine Werte erkennen '
        'nicht antwortende Dienste schneller, können aber langsame Antworten abbrechen. '
        'Große Werte geben dem Dienst mehr Zeit und verlängern mögliche Wartezeiten.'
    ):
        (
        'OpenRouter: Time limit for a call attempt: 1–300 seconds. Small values detect '
        'unresponsive services faster, but can abort slow responses. Large values give the '
        'service more time and extend possible wait times.'
    ),
    (
        'Ollama: Zeitlimit eines Aufrufversuchs: 1–1800 Sekunden. Kleine Werte erkennen '
        'nicht antwortende Dienste schneller, können aber langsame Antworten abbrechen. '
        'Große Werte geben dem Dienst mehr Zeit und verlängern mögliche Wartezeiten.'
    ):
        (
        'Ollama: Time limit for a call attempt: 1–1800 seconds. Small values detect '
        'unresponsive services faster, but can abort slow responses. Large values give the '
        'service more time and extend possible wait times.'
    ),
    (
        'Todoist: Zeitlimit eines Aufrufversuchs: 1–300 Sekunden. Kleine Werte erkennen '
        'nicht antwortende Dienste schneller, können aber langsame Antworten abbrechen. '
        'Große Werte geben dem Dienst mehr Zeit und verlängern mögliche Wartezeiten.'
    ):
        (
        'Todoist: Time limit for a call attempt: 1–300 seconds. Small values detect '
        'unresponsive services faster, but can abort slow responses. Large values give the '
        'service more time and extend possible wait times.'
    ),
    (
        'CalDAV: Zeitlimit eines Aufrufversuchs: 1–300 Sekunden. Kleine Werte erkennen nicht '
        'antwortende Dienste schneller, können aber langsame Antworten abbrechen. Große '
        'Werte geben dem Dienst mehr Zeit und verlängern mögliche Wartezeiten.'
    ):
        (
        'CalDAV: Time limit for a call attempt: 1–300 seconds. Small values detect '
        'unresponsive services faster, but can abort slow responses. Large values give the '
        'service more time and increase possible wait times.'
    ),
    'Web-Zugang und Zeitzone': 'Web access and time zone',
    'Protokollierung': 'Logging',
    'Aktionserkennung nicht nachholbar – Analyse-Daten nach Aufbewahrung entfernt.':
        'Action detection cannot be repeated: retained analysis data has been removed.',
    'Der Mailinhalt wurde nach der Aufbewahrungsregel entfernt.':
        'The email content was removed according to the retention rule.',
    (
        'Zeitlimit eines Aufrufversuchs: 1–{p0} Sekunden. Kleine Werte erkennen nicht '
        'antwortende Dienste schneller, können aber langsame Antworten abbrechen. Große '
        'Werte geben dem Dienst mehr Zeit und verlängern mögliche Wartezeiten.'
    ):
        (
        'Time limit of a call attempt: 1–{p0} seconds. Small values detect unresponsive '
        'services faster but can abort slow responses. Large values give the service more '
        'time and lengthen possible wait times.'
    ),
    'Das KI-Aufrufbudget ist gerade ausgeschöpft. Bitte in einer Minute erneut fragen.':
        'The AI call budget is currently exhausted. Please ask again in one minute.',
    '&einstellung=': '&einstellung=',
    'Allgemeine Einstellungen': 'General settings',
    'Aufbewahrung archivierter Analysen. null übernimmt die Frist für KI-Diagnosedaten (debug_llm_days).':
        'Retention of archived analyses. null adopts the deadline for AI diagnostic data (debug_llm_days).',
    (
        'Aufbewahrung des Vorgangsverlaufs und der Inhalte historischer Vorschlagsversionen; '
        'Kennungen zum Schutz vor Doppelanlagen bleiben erhalten. Standard 90 Tage.'
    ):
        (
        'Retention of the action history and contents of historical proposal versions; '
        'identifiers to protect against duplicate creation are retained. Default 90 days.'
    ),
    (
        'Aufbewahrung von KI-Diagnosedaten im Vorgang, etwa Zusammenfassung und '
        'Validierungsfehlern; separate JSONL-Logdateien haben eigene Fristen.'
    ):
        (
        'Retention of AI diagnostic data in the action, such as summary and validation '
        'errors; separate JSONL log files have their own deadlines.'
    ),
    (
        'Beschädigte Zeilen konnten nicht gelesen werden; Erfassungsfehler sind Aufrufe, '
        'deren Messwerte nicht geschrieben werden konnten. Details stehen in den Protokollen '
        '(logs/mailhelp.jsonl).'
    ):
        (
        'Damaged lines could not be read; capture errors are calls whose measured values '
        'could not be written. Details are in the logs (logs/mailhelp.jsonl).'
    ),
    'Die Änderung ist veraltet oder wurde bereits anders gesendet. Bitte die Einstellungen neu laden.':
        'The change is outdated or was already sent differently. Please reload the settings.',
    'Einstellungen geändert; Vorschau erneut öffnen.': 'Settings changed; reopen preview.',
    'Einstellungen noch nicht übernommen': 'Settings not applied yet',
    'Einstellungen übernehmen': 'Apply settings',
    'Einstellungsdatei geändert; bitte neu laden.': 'Settings file changed; please reload.',
    'Einstellung prüfen': 'Check the setting',
    'Diese Einstellung ist hier nicht änderbar.': 'This setting cannot be changed here.',
    'Historische Inhalte nach Aufbewahrung entfernt.': 'Historical content removed after retention.',
    'Nicht vorhanden, noch nicht erstellt oder nach Aufbewahrung entfernt.':
        'Not present, not yet created, or removed after retention.',
    'Profil nicht verfügbar; Einstellungen prüfen.': 'Profile unavailable; check Settings.',
    'Regeln lernen, Themen verbessern, Themenregeln aus protokollierten Entscheidungen':
        'Learn rules, improve topics, topic rules from logged decisions',
    (
        'Sinnvoll nach wiederholten Korrekturen oder Ablehnungen: Verbessere Regeln mit den '
        'bereits protokollierten Entscheidungen. Vorschläge werden vor jeder Übernahme '
        'einzeln geprüft.'
    ):
        (
        'Useful after repeated corrections or rejections: improve rules with the already '
        'logged decisions. Proposals are checked individually before each take.'
    ),
    'Unbekannter Einstellungsbereich.': 'Unknown Settings area.',
    'Ungültige oder inzwischen geänderte Einstellung; bitte neu prüfen.':
        'Invalid or meanwhile changed setting; please check again.',
    'aufbewahrung': 'retention',
    'einstellung-': 'setting-',
    'protokoll': 'log',
    'zeitlimit': 'time limit',
    'Anbietereinstellungen laden': 'Load provider settings',
    '<nav class="settings-index" aria-label="Einstellungsbereiche"><p class="eyebrow">Bereiche</p>':
        '<nav class="settings-index" aria-label="Settings areas"><p class="eyebrow">Areas</p>',
    '<p class="meta">Bereich <a href="/einstellungen?bereich={p0}">{p1}</a> · {p2}</p>':
        '<p class="meta">Area <a href="/einstellungen?bereich={p0}">{p1}</a> · {p2}</p>',
    (
        'Anzahl der Minuten vor Terminbeginn für die Kalendererinnerung (Standard: 5; '
        'zulässig: 0 bis 1440; 0 erinnert zum Beginn). Bleibt bei deaktivierter Erinnerung '
        'als Vorbereitung gespeichert. Das Speichern löst keinen Schreibzugriff aus.'
    ):
        (
        'Number of minutes before event start for the calendar reminder (default: 5; '
        'allowed: 0 to 1440; 0 reminds at start). Remains saved as preparation when the '
        'reminder is disabled. Saving does not trigger any write access.'
    ),
    'Zeitlimits': 'Timeouts',
    'Alle Einstellungen': 'All settings',
    'Auf Standard zurücksetzen': 'Reset to default',
    'Aufrufbudget, Mailgrenzen, Zeitlimits, Wiederholungen, Weboberfläche und System':
        'Call budget, mail limits, timeouts, retries, web interface and system',
    'Einstellung': 'Setting',
    'Sprache, Zeitzone, Abrufintervall und Trockenlauf': 'Language, time zone, polling interval and dry run',
    'Standard': 'Default',
    'angepasst (Standard: {p0})': 'customised (default: {p0})',
}
