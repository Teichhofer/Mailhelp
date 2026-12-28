"""English translations: common domain (Planung 9.1)."""
from __future__ import annotations

CATALOG: dict[str, str] = {
    'Löschung in Mailhelp nicht wiederherstellbar. Bitte beim Anbieter prüfen.':
        'Mailhelp cannot restore this deletion. Please check with the provider.',
    'Keine sichere Rücknahme verfügbar. Bitte beim Anbieter prüfen.':
        'No safe reversal available. Please check with the provider.',
    'Terminänderung zurückgenommen.': 'Event change reversed.',
    'Korrektur beim Anbieter prüfen.': 'Check the correction with the provider.',
    'Termin inzwischen geändert.': 'Event has changed.',
    'Ziel geändert.': 'Target changed.',
    'Korrektur nicht mehr verfügbar.': 'Correction no longer available.',
    'Geänderte Termine können hier nicht gelöscht werden.': 'Changed events cannot be deleted here.',
    'Diese Korrektur bestätigen': 'Confirm this correction',
    'Rücknahme prüfen': 'Check reversal',
    'Zuletzt geprüft': 'Last checked',
    'Korrektur': 'Correction',
    'Vorher': 'Before',
    'Terminänderung zurücknehmen': 'Undo event change',
    'Ausfallwarnungen mit Zustellproblemen: {n}': 'Outage alerts with delivery problems: {n}',
    'Ausfallwarnung nach Minuten': 'Outage alert after minutes',
    'Alle Probleme anzeigen': 'Show all problems',
    'Keine aktuellen Probleme in dieser Ansicht.': 'No active problems in this view.',
    'Ursachen und nächste Schritte': 'Causes and next steps',
    'Eintragung prüfen': 'Check entry',
    'Problemübersicht': 'Problem overview',
    'Verarbeitet {a} · ausstehend {b} · ausgeschlossen {c} · Lücken {d}':
        'Processed {a} · pending {b} · excluded {c} · gaps {d}',
    'Verarbeitungslücken': 'Processing gaps',
    'Keine Lücken in {p0}.': 'No gaps in {p0}.',
    'geprüften Ordner': 'checked folder',
    'geprüften Ordnern': 'checked folders',
    'Alle geprüften Ordner anzeigen': 'Show all checked folders',
    'Prüfung unvollständig': 'Check incomplete',
    'Abruf': 'Retrieval',
    'Fortsetzung': 'Resumed',
    'Wiederverwendet': 'Reused',
    'Verarbeitung über alle Versuche': 'Processing attempts',
    'Keine gespeicherten Versuchszeiten.': 'No attempt times available.',
    'Zeitlimit erreicht': 'Time limit reached',
    'Zuletzt erfolgreich': 'Last successful check',
    'Backupfrist unbekannt': 'Backup retention unknown',
    'Separate Sicherung · Wiederherstellung': 'Separate backup · recovery',
    'Backups': 'Backups',
    'Sicherungen': 'Backup copies',
    'Protokolle': 'Logs',
    'Fristen ab letzter Änderung. Offene Vorgänge bleiben geschützt.':
        'Periods start at last change. Open items stay protected.',
    'Protokolldateien · Diagnose ab Dateiänderung': 'Log files · diagnostics from last modification',
    'Sitzungsende oder 24 h inaktiv': 'Session ends or 24 h idle',
    'Sitzungsspeicher · Hilfedialoge': 'Session storage · help conversations',
    'Sitzungsende oder Quellenentzug': 'Session ends or sources are withdrawn',
    'Arbeitsspeicher · gespeicherte Antworten': 'Memory · cached answers',
    'Archivchat': 'Archive chat',
    'Lernbeispiele zählen ab Entscheidung. Regeln bleiben davon unabhängig.':
        'Learning examples age from the decision date. Rules are independent.',
    'Kennungen, Kopfzeilen und Aktionsergebnisse können erhalten bleiben.':
        'Identifiers, headers and action results may remain.',
    'Letzter erfolgreicher Mail-Löschlauf seit Dienststart: {stamp}':
        'Last successful mail cleanup since startup: {stamp}',
    'Für Protokolle, Chats und Sicherungen ist der letzte Löschlauf unbekannt.':
        'Last cleanup of logs, chats and backups is unknown.',
    'Abrechnung · Aufrufversuche': 'Billing · call attempts',
    'Nutzungsjournal': 'Usage ledger',
    'KI': 'AI',
    'Anwendung': 'Application',
    'Der Bestand ist derzeit nicht zuverlässig lesbar.': 'Stored data cannot be read reliably right now.',
    'Aufbewahrung unbekannt': 'Retention unknown',
    'Bis zur Entfernung der Regel': 'Until the rule is removed',
    'Einstellungen · auch übergreifende Absenderregeln': 'Settings · includes shared sender rules',
    'Lernregeln': 'Learned rules',
    'Lernprotokoll · manuelle Entscheidungen': 'Learning log · manual decisions',
    'Lernbeispiele': 'Learning examples',
    'Archiv · Entscheidungen nachvollziehen': 'Archive · reviewing decisions',
    'Mailzustand · Ergebnisse und Aufrufverweise': 'Mail state · results and call references',
    'KI-Diagnosen': 'AI diagnostics',
    'Archiv · Relevanz und Zusammenfassung': 'Archive · relevance and summary',
    'Analysen': 'Analyses',
    'Lokale Dateien · Originale und Vorschauen': 'Local files · originals and previews',
    'Anhangsdateien': 'Attachment files',
    'Postfach · erfasste Anhänge für die Analyse': 'Mailbox · attachments recorded for analysis',
    'Postfach · Nachrichten lesen und erneut prüfen': 'Mailbox · reading and retrying messages',
    'Mailtexte': 'Mail bodies',
    'Löschung fällig: {n}': 'Pending deletion: {n}',
    'Diese Sitzung': 'This session',
    'Nur lesend · Stand dieser Instanz': 'Read only · this instance',
    'Datenschutz': 'Privacy',
    'Gespeicherte Daten und Löschfristen': 'Stored data and retention',
    'Ohne aktives Postfach': 'No active mailbox',
    'Geschützt trotz Fristablauf: {n}': 'Protected past expiry: {n}',
    'Unbekannt': 'Unknown',
    'Keine automatische Löschung': 'No automatic deletion',
    'Beim nächsten Löschlauf': 'On next cleanup',
    'Verarbeitet': 'Processed',
    'Im Lauf gefunden': 'Found in this run',
    'Postfach Nr. {n}': 'Mailbox no. {n}',
    'Abruf beendet': 'Retrieval finished',
    'Mit Fehlern beendet': 'Finished with errors',
    'Wartet auf deine Entscheidung': 'Waiting for your decision',
    'Wartet auf den nächsten Verarbeitungsschritt': 'Waiting for the next processing step',
    'Verarbeitung offen · Dienststatus': 'Processing incomplete · last service step',
    'Bewertung im laufenden Monat geändert.': 'Valuation changed this month.',
    'Daten unvollständig. Nur bekannte Werte berücksichtigt.': 'Partial data. Known values only.',
    'Noch kein abgeschlossener Tag mit bewertetem Verbrauch.': 'No complete day with valued usage yet.',
    'Basis: Tagesmittel und Spanne bisheriger ganzer Tage.': 'Daily mean and range over completed days.',
    'Anbieterkosten bisher und erwartet': 'Provider costs so far and projected',
    'Verbleibende Tage nach heute: {days}': 'Days after today: {days}',
    'Monatsprognose': 'Monthly forecast',
    '<p>Davon relevant oder unklar: {count}</p>': '<p>Relevant or unclear matches: {count}</p>',
    'List-Id, Abmeldelink und Massenversand zusammen. Zuerst im Probelauf prüfen.':
        'Requires List-Id, unsubscribe header and bulk delivery. Test in trial mode first.',
    'Vorfilter: eindeutiger Newsletter': 'Prefilter: high-confidence newsletter',
    'Eindeutige Newsletter': 'High-confidence newsletters',
    'Die ursprüngliche Mail ist im Ordner nicht mehr vorhanden.': 'The original message is no longer in the folder.',
    'Ursprüngliche Mail nicht mehr vorhanden': 'Original message no longer available',
    'Die Mail wurde gelöscht oder verschoben. Vorhandene Vorschläge bleiben erhalten; bei Bedarf manuell prüfen.':
        'The message was deleted or moved. Existing proposals are retained; review them manually if needed.',
    'Zum Inhalt springen': 'Skip to content',
    'Hauptnavigation': 'Main navigation',
    'Schnellnavigation': 'Quick navigation',
    'Mehr': 'More',
    'Offen': 'Open',
    'Status': 'Status',
    'Auswertung': 'Statistics',
    'Berichte': 'Reports',
    'Abgleich': 'Review',
    'Lernen': 'Learning',
    'Arbeitsbereich': 'Workspace',
    'Einblicke': 'Insights',
    'Verwaltung': 'Administration',
    'offene Entscheidung': 'open decision',
    'offene Entscheidungen': 'open decisions',
    'English': 'English',
    'Deutsch': 'Deutsch',
    'unbekannt ({value})': 'unknown ({value})',
    '{n} Min.': '{n} min',
    '{n} Std.': '{n} h',
    '{n} Tag': '{n} day',
    '{n} Tage': '{n} days',
    'ganztägig': 'all-day',
    'höchstens {duration}': 'at most {duration}',
    'Manuell prüfen': 'Check manually',
    'Verwerfen': 'Dismiss',
    'Ändern': 'Edit',
    'Simulieren': 'Simulate',
    '✓ Schon erledigt': '✓ Already done',
    'Zu diesem Eintrag hinzufügen': 'Add to this entry',
    'übernehmen': 'take',
    'behalten': 'keep',
    '- {field}: bisher {before} → neu {after}': '- {field}: was {before} → now {after}',
    '⚠️ Widerspruch: {field} – welcher Wert soll gelten?': '⚠️ Conflict: {field} – which value applies?',
    'Version {number}': 'Version {number}',
    '🕒 Fällig: {due}': '🕒 Due: {due}',
    'Zuständig: {value}': 'Responsible: {value}',
    'Sicherheit: {value}': 'Certainty: {value}',
    'Einordnung: {value}': 'Classification: {value}',
    '⚠️ Kann nicht automatisch angelegt werden – bitte manuell prüfen.':
        '⚠️ Cannot be created automatically – please check manually.',
    '🧪 Testmodus: Der Eintrag wird nur simuliert, nicht extern angelegt.':
        '🧪 Test mode: the entry is only simulated, not created externally.',
    '❓ Offen:': '❓ Open:',
    '✏️ Was soll an „{title}“ geändert werden?': '✏️ What should be changed in “{title}”?',
    '„Titel: Elternabend“ oder „Ort: Raum 3“': "“Title: Parents' evening” or “Location: Room 3”",
    'fällig {date}': 'due {date}',
    'z. B. {example} · ': 'e.g. {example} · ',
    '/abbrechen beendet die Bearbeitung': '/abbrechen ends the editing',
    'Übernommen – keine sichtbare Änderung.': 'Applied – no visible change.',
    'Übernommen': 'Applied',
    'Neu offen:': 'Newly open:',
    '„16:00“ oder „nach 2 Stunden“': '“16:00” or “after 2 hours”',
    '„21.10.2026 14:00“': '“21.10.2026 14:00”',
    '„ja“ oder „nein“': '“yes” or “no”',
    '„Raum 3“': '“Room 3”',
    'Du': 'You',
    'Andere Person': 'Someone else',
    'Noch unklar': 'Not yet clear',
    'Eindeutig': 'Certain',
    'Unsicher': 'Uncertain',
    'Widersprüchlich': 'Contradictory',
    'Neu': 'New',
    'Unverbindlicher Hinweis': 'Non-binding note',
    'Bereits erledigt': 'Already done',
    'Änderung eines bestehenden Eintrags': 'Change of an existing entry',
    'Absage': 'Cancellation',
    'Wiederkehrend': 'Recurring',
    'Bist du dafür zuständig?': 'Are you responsible for this?',
    'Stimmen die Angaben so?': 'Are these details correct?',
    'Ist nur ein Hinweis – trotzdem anlegen?': 'This is only a note – create it anyway?',
    'Welches Datum ist gemeint?': 'Which date is meant?',
    'Als irrelevant eingestuft': 'Rated as irrelevant',
    'Als relevant eingestuft': 'Rated as relevant',
    'Als schon erledigt erfasst': 'Recorded as already done',
    'Altbestand': 'Earlier record',
    'Altbestand – Ablauf nicht vollständig erfasst': 'Earlier record – history not complete',
    'Angelegt': 'Created',
    'Angelegter Eintrag wieder entfernt': 'Created entry removed again',
    'Anlage fehlgeschlagen': 'Creation failed',
    'Bereits vorhanden': 'Already exists',
    'Eintrag beim Anbieter geprüft': 'Entry checked with the provider',
    'Erneut versucht': 'Retried',
    'Erneuter Versuch angefordert': 'Retry requested',
    'Felder bearbeitet': 'Fields edited',
    'Gespeichert – Eintrag wird geprüft': 'Saved – entry being verified',
    'Klärung abgebrochen': 'Clarification cancelled',
    'Klärung begonnen': 'Clarification started',
    'Klärung nötig': 'Needs clarification',
    'Nicht verarbeitet – abgelegt': 'Not processed – filed',
    'Relevanz entschieden': 'Relevance decided',
    'Rückfrage beantwortet': 'Question answered',
    'Simuliert (Testmodus)': 'Simulated (test mode)',
    'Status geändert': 'Status changed',
    'Verworfen': 'Dismissed',
    'Vorschläge getrennt': 'Proposals separated',
    'Vorschläge zusammengeführt': 'Proposals merged',
    'Weboberfläche': 'Web interface',
    'Wert aus einem Konflikt gewählt': 'Value chosen from a conflict',
    'Wieder entfernt': 'Removed again',
    'Wird abgeglichen': 'Being reconciled',
    'Wird angelegt': 'Being created',
    'Ziel geändert': 'Target changed',
    'Zusammengeführt': 'Merged',
    'unbekannt': 'unknown',
    'Offene Entscheidungen': 'Open decisions',
    'Vorschläge': 'Proposals',
    'Nichts zu entscheiden. Neue Vorschläge erscheinen hier automatisch.':
        'Nothing to decide. New proposals appear here automatically.',
    'Zuletzt erledigt': 'Recently done',
    'Nach rechts wischen: anlegen · nach links: verwerfen': 'Swipe right: accept · left: dismiss',
    'Nach rechts wischen: relevant · nach links: irrelevant': 'Swipe right: relevant · left: irrelevant',
    'Hinweis schließen': 'Close hint',
    'Zeit': 'Time',
    'Frist': 'Deadline',
    'Ort': 'Location',
    'Videolink': 'Video link',
    'Zuständig': 'Responsible',
    'Sicherheit': 'Certainty',
    'Einordnung': 'Classification',
    'Beschreibung': 'Description',
    'Fällig: {due}': 'Due: {due}',
    'Kann nicht automatisch angelegt werden – bitte manuell prüfen.':
        'Cannot be created automatically – please check manually.',
    'Testmodus: Der Eintrag wird nur simuliert.': 'Test mode: the entry is only simulated.',
    'Offene Fragen ({count})': 'Open questions ({count})',
    'Beginn': 'Start',
    'Ende': 'End',
    'Eintrag wieder entfernen': 'Remove entry again',
    'Details': 'Details',
    '❔ Relevanz': '❔ Relevance',
    'Per Bilderkennung gelesen': 'Read by image recognition',
    'Bild ohne lesbaren Text': 'Image without readable text',
    'Bilderkennung fehlgeschlagen': 'Image recognition failed',
    'Übersprungen (Symbol oder Logo)': 'Skipped (icon or logo)',
    'Übersprungen (Bild zu groß)': 'Skipped (image too large)',
    'Bild nicht lesbar': 'Image not readable',
    'Von': 'From',
    'Betreff': 'Subject',
    'Datum': 'Date',
    '{count} Anhang/Anhänge nicht ausgewertet und nicht gespeichert.':
        '{count} attachment(s) not analysed and not stored.',
    'Der Text wurde für die Auswertung gekürzt.': 'The text was shortened for the analysis.',
    'Text extrahiert': 'Text extracted',
    'Kein Text gefunden': 'No text found',
    'Übersprungen (zu groß)': 'Skipped (too large)',
    'Fehler beim Lesen': 'Error while reading',
    'Nicht unterstütztes Format': 'Unsupported format',
    'Original herunterladen': 'Download original',
    'Erkannten Text anzeigen': 'Show recognised text',
    'Kein erkannter Text gespeichert.': 'No recognised text stored.',
    '{name} vergrößern': 'Enlarge {name}',
    'Anhänge ({count}):': 'Attachments ({count}):',
    '1 Bild': '1 image',
    '{count} Bilder': '{count} images',
    'Zur Übersicht': 'To the overview',
    'übernommen': 'applied',
    'Die Verarbeitung ist pausiert. Bitte den Betreiber prüfen lassen.':
        'Processing is paused. Please ask the operator to check.',
    'Dublettenprüfung wiederholen': 'Repeat duplicate check',
    'Schon erledigt': 'Already done',
    'Bearbeitung beenden': 'End editing',
    'Legt den Eintrag beim Anbieter an.': 'Creates the entry with the provider.',
    'Relevant, aber bereits erledigt; es wird kein neuer Eintrag angelegt.':
        'Relevant, but already done; no new entry is created.',
    'Was bedeuten diese Entscheidungen?': 'What do these decisions mean?',
    'Diese Aktion ist für diesen Vorgang nicht möglich.': 'This action is not possible for this item.',
    'Erst die Rückfrage beantworten.': 'Answer the question first.',
    'Erst die Dublettenprüfung wiederholen.': 'Repeat the duplicate check first.',
    'Angabe': 'Field',
    'Beim Anbieter': 'At the provider',
    'Erneut prüfen': 'Check again',
    'Liest den Eintrag nur erneut; es wird nichts geändert oder angelegt.':
        'Only reads the entry again; nothing is changed or created.',
    'Was soll geändert werden?': 'What should be changed?',
    'z. B. {example}': 'e.g. {example}',
    'Ja': 'Yes',
    'Nein': 'No',
    'Antwort senden': 'Send answer',
    'Erneut versuchen': 'Try again',
    'Ignorieren': 'Ignore',
    'Relevant': 'Relevant',
    'Irrelevant': 'Irrelevant',
    'Wird ausgeführt … Danach geht es automatisch zur Übersicht.':
        'Running … You will return to the overview automatically.',
    'Die Anlage im Ziel {target} kann einen Moment dauern.':
        'Creating the entry in the target “{target}” can take a moment.',
    'Aktion läuft': 'Action running',
    '„{title}“ wurde schon einmal angelegt.': '“{title}” was already created once.',
    'Erneut anlegen': 'Create again',
    'Nicht erneut anlegen': 'Do not create again',
    'Ergebnis': 'Result',
    'gespeichert: {reason}': 'saved: {reason}',
    'Verworfen. Warum?': 'Dismissed. Why?',
    '(freiwillig, verbessert künftige Vorschläge)': '(optional, improves future proposals)',
    'Betrifft mich nicht': 'Does not concern me',
    'Nur zur Information': 'For information only',
    'Werbung oder Rundschreiben': 'Advertising or newsletter',
    'Falsch erkannt (Datum, Inhalt)': 'Misrecognised (date, content)',
    'Anderer Grund': 'Other reason',
    'Aktueller Stand: Version {number} – {state}.': 'Current state: version {number} – {state}.',
    'Veraltet': 'Outdated',
    'Nicht mehr aktuell': 'No longer current',
    'Aktuellen Stand anzeigen': 'Show current state',
    'Zeit: {value}': 'Time: {value}',
    'Eintrag wirklich entfernen': 'Really remove entry',
    'Abbrechen': 'Cancel',
    'Ziel: {target}': 'Target: {target}',
    'Eintrag entfernen': 'Remove entry',
    'Wird verarbeitet …': 'Processing …',
    'Zur Kenntnis genommen': 'Noted',
    'Ansehen': 'View',
    'Deine Aktion': 'Your action',
    'Verarbeitung pausiert – bitte Betreiber prüfen lassen': 'Processing paused – please ask the operator to check',
    'Antwort gespeichert – wird verarbeitet': 'Answer saved – being processed',
    'Rückfrage offen': 'Question open',
    'Freigabe des Altbestands nicht prüfbar – Anlage gesperrt':
        'Approval of the old record cannot be checked – creation blocked',
    'relevant': 'relevant',
    'irrelevant': 'irrelevant',
    'Eintrag entfernt und geprüft.': 'Entry removed and checked.',
    'Bearbeitung gestartet – bitte die Rückfrage beantworten.': 'Editing started – please answer the question.',
    'Diese Aktion wurde bereits früher angelegt. Wirklich erneut anlegen?':
        'This action was already created earlier. Really create it again?',
    'Konfigurationsdienst nicht verfügbar.': 'Configuration service not available.',
    'Nicht autorisiert.': 'Not authorised.',
    'Grund gespeichert: {label}.': 'Reason saved: {label}.',
    'Zeitraum': 'Time range',
    'Endzeit': 'End time',
    'Fälligkeit': 'Due date',
    'Erneuter Versuch beim nächsten Abruf.': 'New attempt at the next fetch.',
    'Erneute Prüfung ist in diesem Betrieb nicht verfügbar.': 'Checking again is not available in this mode.',
    'Für diesen Eintrag läuft bereits eine Prüfung oder sie ist abgeschlossen':
        'A check is already running for this entry or has finished',
    'Eine andere Antwort wird gerade verarbeitet; bitte gleich erneut senden.':
        'Another answer is being processed; please send again shortly.',
    'Antwort gespeichert – die Auswertung wird automatisch wiederholt.':
        'Answer saved – the analysis is repeated automatically.',
    'Die Eingabe ist ungültig.': 'The input is invalid.',
    'Bereits entfernt.': 'Already removed.',
    'Simulierte Vorschläge können nicht extern entfernt werden.': 'Simulated proposals cannot be removed externally.',
    'Nur angelegte Einträge können wieder entfernt werden.': 'Only created entries can be removed again.',
    'Keine externe ID vorhanden.': 'No external ID available.',
    'Die Frist zum Entfernen des Eintrags ist abgelaufen (maximal 10 Minuten nach dem Anlegen).':
        'The time for removing the entry has expired (at most 10 minutes after creating it).',
    'Nicht entfernt – Eintrag wurde beim Anbieter geändert.': 'Not removed – the entry was changed at the provider.',
    'Entfernt und geprüft.': 'Removed and checked.',
    'Entfernen fehlgeschlagen.': 'Removal failed.',
    'Gespeicherten Befund wiederhergestellt.': 'Stored result restored.',
    'Quellversion inzwischen geändert': 'Source version changed in the meantime',
    'Zielversion inzwischen geändert': 'Target version changed in the meantime',
    'Serienschlüssel bereits für eine andere Entscheidung verwendet': 'Series key already used for another decision',
    'Serie während der Vorprüfung geändert; Liste erneut prüfen':
        'Series changed during the pre-check; check the list again',
    'Zuordnung geändert; gesamte Serie erneut prüfen': 'Assignment changed; check the whole series again',
    'Dublettenprüfung geändert; gesamte Serie erneut prüfen': 'Duplicate check changed; check the whole series again',
    'Bitte eine eindeutige Uhrzeit oder ein Zeitintervall angeben': 'Please give an unambiguous time or time range',
    'Bereits abgeschlossen.': 'Already finished.',
    '🌐 Im Web: {message}': '🌐 On the web: {message}',
    '📊 Bisher {count} {value} verarbeitet.': '📊 {count} {value} processed so far.',
    'Aktuelle Entscheidung: {value}': 'Current decision: {value}',
    '{held_back} weitere Vorschläge folgen nacheinander.': '{held_back} more proposals follow one after another.',
    'Zurückgehaltene Nachrichten bis zur Erledigung der aktuellen Entscheidung: {held}':
        'Messages held back until the current decision is done: {held}',
    'Relevanz „{subject}“ · Version {version}': 'Relevance “{subject}” · version {version}',
    'Relevanzentscheidung: {subject} · Version {version}': 'Relevance decision: {subject} · version {version}',
    '„{title}“ · Version {version}': '“{title}” · version {version}',
    'Noch nicht gesendet – folgt nach Erledigung der aktuellen Entscheidung':
        'Not sent yet – follows once the current decision is done',
    'Verarbeitung pausiert; Betreiber muss den gespeicherten Zustand prüfen':
        'Processing paused; the operator has to check the stored state',
    'Antwort gespeichert; Verarbeitung läuft oder wird automatisch fortgesetzt':
        'Answer saved; processing is running or continues automatically',
    'Antwort gespeichert; Verarbeitung wird automatisch fortgesetzt':
        'Answer saved; processing continues automatically',
    '„{title}“ · Version {version}: {status}': '“{title}” · version {version}: {status}',
    'Warte auf Antwort zur angezeigten Frage': 'Waiting for an answer to the question shown',
    'Die Weboberfläche ist nicht aktiviert.': 'The web interface is not enabled.',
    'Keine aktive Bearbeitung. Offene Entscheidungen: /offen': 'No active editing. Open decisions: /offen',
    'Die Bearbeitung ist nicht mehr aktuell. Offene Entscheidungen: /offen':
        'The editing is no longer current. Open decisions: /offen',
    'Die Antwort ist bereits gespeichert. Die Verarbeitung kann hier nicht abgebrochen werden. Status: /status':
        'The answer is already saved. Processing cannot be cancelled here. Status: /status',
    'Zuerst müssen die offenen Fragen beantwortet werden': 'The open questions have to be answered first',
    'Offene Entscheidungen haben sich geändert; neue Version prüfen':
        'Open decisions have changed; check the new version',
    '✅ Doppelanlage-Prüfung wurde entgegengenommen.': '✅ Duplicate creation check received.',
    'Diese Schaltfläche ist veraltet': 'This button is outdated',
    '✏️ Änderungsmodus läuft bereits – bitte die Rückfrage oben beantworten.':
        '✏️ Edit mode is already running – please answer the question above.',
    'Quellangaben nicht mehr verfügbar.': 'Source details no longer available.',
    'Bereits angelegt: {value} „{title}“.': 'Already created: {value} “{title}”.',
    'Frühere Quelle (Version {proposal_version}):\n{source_text}':
        'Earlier source (version {proposal_version}):\n{source_text}',
    'Soll die Aktion wirklich ein zweites Mal angelegt bzw. versendet werden?':
        'Should the action really be created or sent a second time?',
    'Nicht erneut': 'Not again',
    (
        'ℹ️ Bereits entschieden oder geändert (z. B. in der Weboberfläche) – diese '
        'Schaltfläche ist veraltet. Aktueller Stand: /offen'
    ):
        'ℹ️ Already decided or changed (e.g. in the web interface) – this button is outdated. Current state: /offen',
    'Aktion wird verarbeitet …': 'Processing action …',
    '❌ Nicht autorisierte Aktion.': '❌ Unauthorised action.',
    '❌ Aktion ist syntaktisch ungültig; bitte erneut versuchen.':
        '❌ Action is syntactically invalid; please try again.',
    'Entfernen abgebrochen; der Eintrag bleibt erhalten.': 'Removal cancelled; the entry is kept.',
    '❌ Aktion konnte nicht verarbeitet werden. Bitte erneut versuchen.':
        '❌ The action could not be processed. Please try again.',
    '❌ Relevanzantwort ist syntaktisch ungültig; bitte erneut versuchen.':
        '❌ Relevance answer is syntactically invalid; please try again.',
    'Dieser Eintrag wurde inzwischen geändert oder bereits entfernt.':
        'This entry was changed or already removed in the meantime.',
    'Die Frist zum Entfernen des Eintrags ist abgelaufen.': 'The time for removing the entry has expired.',
    'Wirklich entfernen: „{title}“?': 'Really remove: “{title}”?',
    'Diese Relevanzantwort wurde bereits verarbeitet.': 'This relevance answer was already processed.',
    ' · {date}, ganztägig': ' · {date}, all day',
    'Wieder entfernen': 'Remove again',
    'Unklarer Schreiberfolg bei „{title}“; wird weiter abgeglichen und nicht automatisch wiederholt.':
        'Unclear whether “{title}” was written; reconciliation continues and it is not repeated automatically.',
    'Erstellen von „{title}“ fehlgeschlagen.': 'Creating “{title}” failed.',
    '✅ Angelegt {where}: „{title}“{details}': '✅ Created {where}: “{title}”{details}',
    '✅ Angelegt und geprüft {where}: „{title}“{details}': '✅ Created and checked {where}: “{title}”{details}',
    'Welche Änderung soll übernommen werden?': 'Which change should be applied?',
    'Die Rückfrage ist veraltet; es wurde nichts geändert.': 'The question is outdated; nothing was changed.',
    'Keine offene Rückfrage. Die vorherige Antwort ist bereits gespeichert.':
        'No open question. The previous answer is already saved.',
    'Die autorisierte Antwort ist bereits sicher gespeichert und wird verarbeitet.':
        'The authorised answer is already stored safely and is being processed.',
    'Die interne Verarbeitung der gespeicherten Antwort ist verzögert.':
        'Internal processing of the stored answer is delayed.',
    'Nur diesen': 'Only this one',
    '{title} · {event_time} · ID {id}, Version {version}': '{title} · {event_time} · ID {id}, version {version}',
    'Ungültige Serienentscheidung': 'Invalid series decision',
    'Serienauswahl nicht vorhanden oder nicht autorisiert': 'Series choice missing or not authorised',
    'Relevanzverarbeitung ist nicht verfügbar': 'Relevance processing is not available',
    'Zusätzliche Quelle fehlt; Abgleich prüfen': 'Additional source missing; check the review',
    'Eingegangen – wird bearbeitet …': 'Received – being processed …',
    '({count} aktiv)': '({count} active)',
    'Aktion nicht möglich': 'Action not possible',
    'Alle': 'All',
    'Anhang nicht vorhanden.': 'Attachment not available.',
    'Anzeigen': 'Show',
    'Aussortiert': 'Sorted out',
    'Die Aktion ist unvollständig oder ungültig.': 'The action is incomplete or invalid.',
    'Die Aktion konnte nicht sicher gespeichert werden. Bitte denselben Versuch erneut senden.':
        'The action could not be saved safely. Please send the same attempt again.',
    'Diese Aktion ist nicht (mehr) bekannt.': 'This action is not known (any more).',
    'Diese Aktion wurde bereits mit anderen Angaben gesendet.': 'This action was already sent with other details.',
    'Diese Relevanzfrage ist bereits beantwortet oder veraltet.':
        'This relevance question is already answered or outdated.',
    'Diese abgeschlossene Aktion ist nicht bekannt.': 'This finished action is not known.',
    'Dieser Eintrag kann nicht wieder entfernt werden.': 'This entry cannot be removed again.',
    'Dieser Eintrag wird bereits geprüft oder wurde inzwischen geändert.':
        'This entry is already being checked or was changed in the meantime.',
    'Duplikate': 'Duplicates',
    'Felder bearbeiten': 'Edit fields',
    'Keine passenden Entscheidungen.': 'No matching decisions.',
    'Mehr Filter': 'More filters',
    'Mit Anhängen': 'With attachments',
    'Nach Bearbeitungsbedarf gruppieren': 'Group by what is needed',
    'Nicht gefunden': 'Not found',
    'Nicht möglich': 'Not possible',
    'Nur Formulardaten werden angenommen.': 'Only form data is accepted.',
    'Original nicht vorhanden.': 'Original not available.',
    'Revisionshistorie & Differenzen': 'Revision history & differences',
    'Rückfrage nötig': 'Question needed',
    'Schnellfilter': 'Quick filters',
    'Sicherheitsprüfung fehlgeschlagen': 'Security check failed',
    'Sortierung': 'Sort order',
    'Suchen': 'Search',
    'Suchen und sortieren': 'Search and sort',
    'Ungültige Formulardaten.': 'Invalid form data.',
    'Ungültiger Filter.': 'Invalid filter.',
    'Weitere Prüfung nötig': 'Further check needed',
    'Wird verarbeitet': 'Processing',
    'Zurück': 'Back',
    'Zurücksetzen': 'Reset',
    'gruppiert': 'grouped',
    '{shown} von {total}': '{shown} of {total}',
    'Beschreibung vollständig anzeigen': 'Show full description',
    'Als VIP einstufen': 'Mark as VIP',
    'Als VIP übernehmen': 'Make VIP',
    'Art': 'Kind',
    'Ausnahmen': 'Exceptions',
    'Ausschalten': 'Switch off',
    'Diese Regel gibt es bereits.': 'This rule already exists.',
    'Diese Regel gibt es nicht mehr.': 'This rule no longer exists.',
    'Diese Regel ist ungültig. Muster dürfen nur * als Platzhalter enthalten, höchstens dreimal.':
        'This rule is invalid. Patterns may only use * as a wildcard, at most three times.',
    'Domain wird ignoriert': 'Domain is ignored',
    'Domain {domain} ignorieren': 'Ignore domain {domain}',
    'Einschalten': 'Switch on',
    'Entfernen': 'Remove',
    'Immer relevant, auch wenn eine Sperre passt.': 'Always relevant, even if a block matches.',
    'Keine Ausnahmen.': 'No exceptions.',
    'Neue Regel': 'New rule',
    'Notiz': 'Note',
    'Regel ausgeschaltet.': 'Rule switched off.',
    'Regel eingeschaltet.': 'Rule switched on.',
    'Regel für „{value}“ entfernt.': 'Rule for “{value}” removed.',
    'Regel für „{value}“ geändert.': 'Rule for “{value}” changed.',
    'Regel nicht geändert: ungültig oder nicht schreibbar.': 'Rule not changed: invalid or not writable.',
    'Regel speichern': 'Save rule',
    'Regeln verwalten': 'Manage rules',
    'Treffer prüfen': 'Check matches',
    'Werden ohne KI-Aufruf und ohne Benachrichtigung aussortiert. Neue Domainregeln umfassen auch Subdomains.':
        'Sorted out without an AI call and without a notification. New domain rules include subdomains.',
    'Wert': 'Value',
    'Wird durch eine Regel ignoriert': 'Ignored by a rule',
    'Wirkung': 'Effect',
    'aus': 'off',
    'hebt nur die Sperre auf': 'only lifts the block',
    'nie': 'never',
    'z. B. newsletter@shop.de, shop.de, no-reply@* oder einen Betreff':
        'e.g. newsletter@shop.com, shop.com, no-reply@* or a subject',
    '{scope} · Treffer: {count} · zuletzt: {when}': '{scope} · matches: {count} · last: {when}',
    '„{value}“ gilt künftig ohne Relevanzprüfung als relevant.':
        '“{value}” will count as relevant without the relevance check from now on.',
    '„{value}“ wird künftig ohne KI-Aufruf aussortiert.':
        '“{value}” will be sorted out without an AI call from now on.',
    '„{value}“ wird nie vorgefiltert.': '“{value}” is never prefiltered.',
    'Adresse': 'Address',
    'Domain': 'Domain',
    'Muster': 'Pattern',
    'VIP – immer relevant': 'VIP – always relevant',
    'Nur Ausnahme': 'Exception only',
    'Die Relevanzfrage ist veraltet oder bereits beantwortet':
        'The relevance question is outdated or already answered',
    'Rückgängig': 'Undo',
    'Ausnahme für Verteiler {list} entfernt.': 'Exception for mailing list {list} removed.',
    'Ausnahme hinzufügen': 'Add exception',
    'Diese Verteiler sortiert der Filter für Newsletter nie aus.':
        'The filter for newsletters never sorts out these mailing lists.',
    'Keine Verteiler-Ausnahmen.': 'No mailing list exceptions.',
    'Kopfzeilen-Vorfilter': 'Header prefilter',
    'List-Id': 'List-Id',
    'Verteiler {list} wird nie vorgefiltert.': 'Mailing list {list} is never prefiltered.',
    'Verteiler-Ausnahmen': 'Mailing list exceptions',
    '{filter}: {mode}.': '{filter}: {mode}.',
    'Übernehmen': 'Apply',
    'Newsletter und Verteiler': 'Newsletters and mailing lists',
    'Probelauf': 'Trial',
    'an': 'on',
    'Auto-Submitted (z. B. Abwesenheitsnotizen) oder Precedence: bulk, junk, list.':
        'Auto-Submitted (e.g. out-of-office replies) or Precedence: bulk, junk, list.',
    'List-Id oder List-Unsubscribe – auch Rundbriefe von Schule oder Verein.':
        'List-Id or List-Unsubscribe – including newsletters from school or club.',
    'Als Regel übernehmen': 'Take over as a rule',
    'Aus gespeicherten Entscheidungen, ohne KI-Aufruf ermittelt.': 'Found in stored decisions, without an AI call.',
    'Ersparnis nicht schätzbar: In diesem Zeitraum gab es keine echte Relevanzprüfung zum Vergleich.':
        'Saving cannot be estimated: there was no real relevance check in this period to compare with.',
    (
        'Geschätzt gespart: etwa {tokens} Tokens und {euros} € (Median je echter '
        'Relevanzprüfung im Zeitraum × vermiedene Aufrufe).'
    ):
        (
        'Estimated saving: about {tokens} tokens and €{euros} (median per real relevance '
        'check in the period × avoided calls).'
    ),
    'Hinweise für Vorfilter-Regeln': 'Suggested prefilter rules',
    'Regeln mit den meisten Treffern': 'Rules with the most matches',
    'Seit {days} Tagen ohne Treffer': 'No match for {days} days',
    'Vorfilter': 'Prefilter',
    'Vorschläge für neue Regeln aus deinen Entscheidungen': 'Suggestions for new rules from your decisions',
    'Sperrregel': 'Ignore rule',
    'Eigene Notiz': 'Own note',
    'Produktiv': 'Production',
    'Testmodus – Einträge werden nur simuliert': 'Test mode – entries are only simulated',
    'Sicherheitsprüfung fehlgeschlagen.': 'Security check failed.',
    'Zu viele Demo-Starts in kurzer Zeit. Bitte später erneut versuchen.':
        'Too many demo starts. Please try again later.',
    'Die Demo konnte nicht gestartet werden. Bitte später erneut versuchen.':
        'The demo could not be started. Please try again later.',
    'Ungültige Sprachwahl.': 'Invalid language choice.',
    'Demo starten': 'Start demo',
    'Demo neu starten': 'Restart demo',
    'Demo jetzt neu starten': 'Restart demo now',
    'In der Demo nicht verfügbar': 'Unavailable in the demo',
    'In der Demo anlegen': 'Create in demo',
    'In der Demo angelegt': 'Created in demo',
    'In der Demo angelegt – nichts extern eingetragen': 'Created in demo – nothing added to external services',
    'Demo: Der Eintrag wird nur in der Demo angelegt.': 'Demo: this item will only be created in the demo.',
    'In der Demo gespeichert.': 'Saved in demo.',
    'Demo – Einträge werden nur in der Demo angelegt': 'Demo – items are only created in the demo',
    'In der Demo vorbereitet: „{answer}“': 'Prepared for the demo: “{answer}”',
    (
        '<p class="hint demo-keys-hint">Tipp: Mit den Tasten <kbd>1</kbd> (anlegen) und '
        '<kbd>2</kbd> (verwerfen) entscheidest du die ausgewählte Karte am schnellsten.</p>'
    ):
        (
        '<p class="hint demo-keys-hint">Tip: press <kbd>1</kbd> (create) or <kbd>2</kbd> '
        '(discard) to decide on the selected card quickly.</p>'
    ),
    '<p><a class="button primary" href="/demo/neu-starten">Demo zurücksetzen und nochmals testen</a></p>':
        '<p><a class="button primary" href="/demo/neu-starten">Reset demo and try again</a></p>',
    'Gefunden': 'Found',
    'In Warteschlange': 'Queued',
    'In Bearbeitung': 'Processing',
    'Abgeschlossen': 'Completed',
    'Warten auf dich': 'Waiting for you',
    'Fehlgeschlagen': 'Failed',
    'Übersprungen': 'Skipped',
    'Relevant und ausgewertet': 'Relevant and analysed',
    'Doppelt erhalten': 'Duplicate email',
    'wartend': 'queued',
    'laufend': 'running',
    'erledigt': 'done',
    'abgelehnt': 'rejected',
    'fehlgeschlagen': 'failed',
    'Wartet auf deine Relevanzentscheidung': 'Waiting for your relevance decision',
    'Letzte Verarbeitung fehlgeschlagen': 'Last processing attempt failed',
    'Unbekannter Schritt': 'Unknown step',
    'Schritt': 'Stage',
    'Seit': 'Elapsed',
    '<h2>Aktuelle Verarbeitung</h2>': '<h2>Current processing</h2>',
    '<h2>Dienste</h2>': '<h2>Services</h2>',
    'zuletzt erfolgreich ': 'last successful ',
    'Hauptordner': 'Primary folder',
    'zusätzlicher Ordner': 'Additional folder',
    'Offene Vorschläge': 'Open proposals',
    'Relevanzfragen': 'Relevance questions',
    'Wartende Web-Aktionen': 'Queued web actions',
    '<nav class="stats" aria-label="Statusübersichten">': '<nav class="stats" aria-label="Status summaries">',
    'Gestartet': 'Started',
    'Stand': 'State',
    'abgeschlossen': 'completed',
    'läuft noch': 'still running',
    '<h3>Ergebnis der Analyse</h3>': '<h3>Analysis results</h3>',
    '<h2>Letzte Fehler und Handlungsbedarf</h2>': '<h2>Recent errors and required action</h2>',
    ' · wird automatisch wiederholt': ' · will retry automatically',
    ' · aufgegeben': ' · abandoned',
    ' · wird erneut versucht': ' · will retry',
    'Abruffehler': 'Polling error',
    'beschädigter Datensatz': 'damaged record',
    'beschädigte Datensätze': 'damaged records',
    'Version': 'Version',
    'Modus': 'Mode',
    'Läuft seit': 'Running since',
    '<h2>Kosten im laufenden Monat</h2>': '<h2>Costs this month</h2>',
    'Erfasste Cloudkosten (USD)': 'Recorded cloud costs (USD)',
    'Aufrufe ohne Kostenangabe': 'Calls without cost information',
    '<h2>Konfigurierte Konten</h2>': '<h2>Configured accounts</h2>',
    'Verarbeitet (abgeschlossen)': 'Processed (completed)',
    'Gespeichert (alle Zustände)': 'Stored (all states)',
    'Zuletzt verarbeitet': 'Last processed',
    'Warten auf Relevanzentscheidung': 'Waiting for a relevance decision',
    'Zurückgestellt (neuer Versuch später)': 'Deferred (retry later)',
    '<h2>Vorschläge</h2>': '<h2>Proposals</h2>',
    '<p class="meta">Noch keine Vorschläge gespeichert.</p>': '<p class="meta">No proposals stored yet.</p>',
    'Web-Aktionen: Annahmezeit (letzte 20 gemessene)': 'Web actions: acceptance time (last 20 measurements)',
    'Web-Aktionen: Wartezeit bis Beginn (letzte 20 gemessene)':
        'Web actions: time until execution (last 20 measurements)',
    'Web-Aktionen (letzte 24 Std.)': 'Web actions (last 24 hours)',
    'KI-Aufrufe in der letzten Minute': 'AI calls in the last minute',
    '<details class="status-details"><summary>Betriebsdetails und Zähler anzeigen</summary>':
        '<details class="status-details"><summary>Show operating details and counters</summary>',
    'Die Demo wurde neu gestartet. Bitte die Seite neu laden.': 'The demo was restarted. Please reload this page.',
    'Dieser Demo-Auftrag wurde bereits mit anderen Angaben verwendet.':
        'This demo request has already been used with different details.',
    'Verzeichnis mit config.yaml, prompts.yaml, topics.yaml und irrelevant_topics.yaml':
        'Directory containing config.yaml, prompts.yaml, topics.yaml and irrelevant_topics.yaml',
    'Logverzeichnis aus config.yaml für diesen Aufruf überschreiben':
        'Override the log directory for this invocation',
    'Demo-Modus mit vorbereiteten Beispieldaten in einem eigenen, leeren Verzeichnis starten':
        'Start the demo with prepared sample data in a separate, empty directory',
    'Konfiguration validieren und beenden': 'Validate configuration and exit',
    (
        '5.2: vor der Rückkehr zu einer Version vor 5.2.0 alle Einträge „wird geprüft“ auf '
        '„angelegt“ umstellen; nur bei beendetem Dienst'
    ):
        (
        '5.2: before returning to a release older than 5.2.0, convert verifying entries to '
        'created; stop the service first'
    ),
    (
        'EXPERIMENTELL: alle LLM-Schritte statt über OpenRouter über den lokalen '
        'Ollama-Server HOST:PORT ausführen (IPv6 als [::1]:11434)'
    ):
        'EXPERIMENTAL: run all LLM stages on the local Ollama server HOST:PORT (IPv6: [::1]:11434)',
    'Ollama-Modell für --ollama; überschreibt ollama.model aus prompts.yaml':
        'Ollama model for --ollama; overrides ollama.model in prompts.yaml',
    'neue JSON-Testdatei für --decision-test (relativ zu --config-directory)':
        'New JSON file for --decision-test (relative to --config-directory)',
    (
        'EXPERIMENTELL: Relevanzprüfung des Ollama-Pfads im --decision-test mit dem '
        'Entscheidungsmodell Laya auf diesem Ollama-Server (/v1/systemone)'
    ):
        (
        'EXPERIMENTAL: use the Laya decision model on this Ollama server (/v1/systemone) for '
        'the Ollama relevance stage of --decision-test'
    ),
    'Laya-Modell für --decision-test-laya; überschreibt model aus laya_prompts.yaml':
        'Laya model for --decision-test-laya; overrides model in laya_prompts.yaml',
    'im --decision-test ausschließlich die Relevanzprüfung beider Pfade vergleichen':
        'Compare only the relevance stages of both pipelines in --decision-test',
    'muss mindestens 1 sein': 'must be at least 1',
    'Profilnummer muss zwischen 1 und 99 liegen': 'Profile number must be between 1 and 99',
    '--decision-test-file ist nur zusammen mit --decision-test zulässig':
        '--decision-test-file requires --decision-test',
    '--decision-test-laya und --decision-test-relevance-only sind nur zusammen mit --decision-test zulässig':
        '--decision-test-laya and --decision-test-relevance-only require --decision-test',
    '--decision-test-laya-model ist nur zusammen mit --decision-test-laya zulässig':
        '--decision-test-laya-model requires --decision-test-laya',
    '--decision-test benötigt --ollama HOST:PORT': '--decision-test requires --ollama HOST:PORT',
    '--yes ist nur zusammen mit --clear zulässig': '--yes requires --clear',
    '--ollama-model ist nur zusammen mit --ollama zulässig': '--ollama-model requires --ollama',
    '--ollama benötigt ein Modell: --ollama-model NAME oder ollama.model in prompts.yaml':
        '--ollama requires a model: --ollama-model NAME or ollama.model in prompts.yaml',
    '\nBeenden angefordert.': '\nShutdown requested.',
    'Löschen abgebrochen.': 'Deletion cancelled.',
    'Alle Zustandsdaten, Decision-Test-Berichte und Logs wurden gelöscht.':
        'All state, decision-test reports and logs have been deleted.',
    'Konfiguration ist gültig.': 'Configuration is valid.',
    '● Verbunden': '● Connected',
    'PC nicht erreichbar': 'Computer unreachable',
    'Neue Daten – bitte neu laden': 'New data – please reload',
    'Erneut abrufen': 'Fetch again',
    'Status gerade nicht verfügbar.': 'Status currently unavailable.',
    'Verbindung unterbrochen. Die Aktion wird nicht erneut gesendet; der Status wird weiter geprüft.':
        'Connection interrupted. The action will not be sent again; its status is still being checked.',
    ' – vergrößert': ' – enlarged',
    'Bildanhang vergrößert': 'Enlarged image attachment',
    'Klicken zum Vergrößern': 'Click to enlarge',
    'Schließen': 'Close',
    'Nächster Vorgang': 'Next item',
    'Tastenkürzel': 'Keyboard shortcuts',
    'Navigation einklappen': 'Collapse navigation',
    'Navigation ausklappen': 'Expand navigation',
    'Alle {total} Ergebnisse anzeigen': 'Show all {total} results',
    '{count} von {total} Themen angezeigt.': '{count} of {total} topics shown.',
    'Bericht kopiert.': 'Report copied.',
    'Antworttext kopiert.': 'Reply text copied.',
    'Zu viele Testaufrufe. Eine Minute warten.': 'Too many test requests. Wait one minute.',
    'Das Abonnement ist abgelaufen. Push neu aktivieren.': 'The subscription has expired. Reactivate push.',
    'Push aktivieren, um Benachrichtigungen zu erlauben.': 'Enable push to allow notifications.',
    'Push aktivieren': 'Enable push',
    'Neu aktivieren': 'Reactivate',
    '<span aria-hidden="true">?</span><span class="nav-label">Tastenkürzel</span>':
        '<span aria-hidden="true">?</span><span class="nav-label">Keyboard shortcuts</span>',
    'Aktionen werden sofort angenommen. Weitere Vorgänge bleiben bedienbar.':
        'Actions are accepted immediately. You can continue working on other items.',
    'Bitte den Antworttext markieren und manuell kopieren.': 'Please select the reply text and copy it manually.',
    'Bitte den Bericht markieren und manuell kopieren.': 'Please select the report and copy it manually.',
    'Kopieren nicht erlaubt. Bitte den Antworttext manuell kopieren.':
        'Copying is not allowed. Please copy the reply text manually.',
    'Kopieren nicht erlaubt. Bitte den Bericht manuell kopieren.':
        'Copying is not allowed. Please copy the report manually.',
    'Diese Aktion ist für den ausgewählten Vorgang nicht möglich.':
        'This action is unavailable for the selected item.',
    'Filter nicht geladen. Bitte Verbindung prüfen.': 'Filters could not be loaded. Please check your connection.',
    'Zuerst die laufende Aktion oder Eingabe abschließen.': 'Finish the current action or input first.',
    'Anfrage fehlgeschlagen. Bitte erneut versuchen.': 'Request failed. Please try again.',
    'Anfrage wird gesendet …': 'Sending request …',
    'Gespräch aktualisiert.': 'Conversation updated.',
    ' zum Verwerfen markiert.': ' marked for discarding.',
    ' zur Übernahme ausgewählt · ': ' selected for adoption · ',
    ' – wird verarbeitet …': ' – processing …',
    'Antwort unterbrochen. Der Annahmestatus wird geprüft; es wird nichts erneut gesendet.':
        'Response interrupted. Acceptance is being checked; nothing will be sent again.',
    'Ausgewählter Vorgang': 'Selected item',
    'Offene Vorgänge': 'Open items',
    'Die Aktion wurde nicht angenommen.': 'The action was not accepted.',
    'Ergebnis noch nicht sichtbar': 'Result not visible yet',
    'Status nicht verfügbar': 'Status unavailable',
    'Übersicht nicht verfügbar': 'Overview unavailable',
    'Erst die Antwort senden oder das Feld leeren.': 'Send the answer or clear the field first.',
    'Ungespeicherte Änderungen zuerst speichern oder die Seite neu laden.':
        'Save unsaved changes or reload the page first.',
    'Am Server deaktiviert; das Browser-Abonnement konnte nicht entfernt werden. Websitedaten löschen.':
        'Disabled on the server; the browser subscription could not be removed. Clear this site’s data.',
    'Auf dem iPhone zuerst zum Home-Bildschirm hinzufügen und von dort öffnen.':
        'On iPhone, add Mailhelp to your Home Screen and open it there first.',
    'Das Browser-Abonnement ist ungültig. Websitedaten löschen und neu aktivieren.':
        'The browser subscription is invalid. Clear this site’s data and enable push again.',
    'Das alte Abonnement konnte nicht abgemeldet werden. Websitedaten löschen und neu aktivieren.':
        'The old subscription could not be removed. Clear this site’s data and enable push again.',
    'Der Hintergrunddienst startet nicht innerhalb von zehn Sekunden. Seite neu laden.':
        'The background service did not start within ten seconds. Reload the page.',
    'Der Prüfstand wurde geändert. Seite neu laden und erneut testen.':
        'The test configuration changed. Reload the page and test again.',
    'Der Test konnte nicht ausgeführt werden. Verbindungen prüfen und erneut testen.':
        'The test could not run. Check your connections and test again.',
    'Die Sicherheitsprüfung ist abgelaufen. Seite neu laden und erneut versuchen.':
        'The security check expired. Reload the page and try again.',
    'Die Testanfrage ist unvollständig. Seite neu laden.': 'The test request is incomplete. Reload the page.',
    'Zuletzt an den Anbieter übergeben: ': 'Last handed to the provider: ',
    'noch nicht geprüft': 'not checked yet',
    'wird geprüft': 'being checked',
    'Die Sofortsuche ist gerade nicht verfügbar – „Suchen“ funktioniert weiterhin.':
        'Live search is currently unavailable – the Search button still works.',
    'Wird geprüft … das kann bis zu 15 Sekunden je Dienst dauern.':
        'Checking … this can take up to 15 seconds per service.',
    'Dein Tagesüberblick ist verfügbar.': 'Your daily briefing is available.',
    'Ein Betriebsproblem benötigt deine Aufmerksamkeit.': 'An operating problem needs your attention.',
    'Kopiert.': 'Copied.',
    'Text kopieren': 'Copy text',
    'Bericht kopieren': 'Copy report',
    'Antwort kopieren': 'Copy reply',
    'Neuer Bericht': 'New report',
    '<p><a class="button" href="/berichte/{p0}/export.xlsx">Als xlsx-Liste herunterladen</a></p>':
        '<p><a class="button" href="/berichte/{p0}/export.xlsx">Download as xlsx list</a></p>',
    '<p class="meta">Anhänge: {p0}</p>': '<p class="meta">Attachments: {p0}</p>',
    '<p><a class="button primary" href="/berichte/neu">Neuer Bericht</a></p>':
        '<p><a class="button primary" href="/berichte/neu">New report</a></p>',
    '<p class="meta">Noch keine Berichte.</p>': '<p class="meta">No reports yet.</p>',
    (
        '<details class="disclosure"><summary>Als nicht relevant bewertet '
        '({p0})</summary><ul class="recent">{p1}</ul></details>'
    ):
        (
        '<details class="disclosure"><summary>Rated as not relevant ({p0})</summary><ul '
        'class="recent">{p1}</ul></details>'
    ),
    (
        '<p><a href="/berichte">← Alle Berichte</a></p><h1>{p0}</h1><p '
        'class="meta">{p1}</p><section class="card"><h2>{p2}</h2>{p3}{p4}{p5}<p '
        'class="meta">{p6}</p>{p7}</section>'
    ):
        (
        '<p><a href="/berichte">← All reports</a></p><h1>{p0}</h1><p '
        'class="meta">{p1}</p><section class="card"><h2>{p2}</h2>{p3}{p4}{p5}<p '
        'class="meta">{p6}</p>{p7}</section>'
    ),
    'Bericht gelöscht': 'Report deleted',
    '<p><a href="/berichte">Zu den Berichten</a></p>': '<p><a href="/berichte">Go to reports</a></p>',
    'Der Bericht wurde gelöscht.': 'The report was deleted.',
    (
        '<h2 id="nach-modell">Nach Modell und Schritt</h2><div class="table-scroll" '
        'tabindex="0" role="region" aria-label="Nach Modell und '
        'Schritt"><table><thead><tr><th>Modell</th><th>Schritt</th><th>Anbieter</th><th>Aufruf'
        'e</th><th>Fehler</th><th>Summe</th><th>Median</th><th>95 '
        '%</th><th>$Cent</th></tr></thead><tbody>'
    ):
        (
        '<h2 id="nach-modell">By model and stage</h2><div class="table-scroll" tabindex="0" '
        'role="region" aria-label="By model and '
        'stage"><table><thead><tr><th>Model</th><th>Stage</th><th>Provider</th><th>Calls</th><'
        'th>Errors</th><th>Total</th><th>Median</th><th>95%</th><th>$Cent</th></tr></thead><tb'
        'ody>'
    ),
    '<p class="search-hit"><span class="meta">Gefunden in {p0}:</span> {p1}<mark>{p2}</mark>{p3}</p>':
        '<p class="search-hit"><span class="meta">Found in {p0}:</span> {p1}<mark>{p2}</mark>{p3}</p>',
    '<p class="meta">{p0} · Seite {p1}</p>': '<p class="meta">{p0} · Page {p1}</p>',
    '<p>Menschliche Entscheidung: {p0}</p><h2>Erkannte Aktionen</h2><ul>':
        '<p>Human decision: {p0}</p><h2>Detected actions</h2><ul>',
    '<p>{p0} · Seite {p1}</p><ul class="row-list">': '<p>{p0} · Page {p1}</p><ul class="row-list">',
    '<section class="card"><h2>Änderungen gegenüber vorheriger Version</h2>':
        '<section class="card"><h2>Changes compared to previous version</h2>',
    'Kosten und Zeiten der KI-Aufrufe und Verarbeitungsschritte.':
        'Costs and times of AI calls and processing stages.',
    '<p class="card-links"><a class="button primary" href="':
        '<p class="card-links"><a class="button primary" href="',
    '<p class="empty">Für diese Auswahl gibt es keine erfassten Aufrufe.</p>':
        '<p class="empty">No recorded calls for this selection.</p>',
    '<p class="meta">Noch keine Revisionen erfasst.</p>': '<p class="meta">No revisions recorded yet.</p>',
    '<p>Vorherige Version nicht vorhanden.</p>': '<p>Previous version not available.</p>',
    '</section><p>Historische Version – ausschließlich lesend.</p>':
        '</section><p>Historical version – read-only.</p>',
    (
        '<p class="empty">Für diese Auswahl gibt es keine erfassten Aufrufe. Einen längeren '
        'Zeitraum wählen oder die Filter zurücksetzen.</p>'
    ):
        (
        '<p class="empty">No recorded calls for this selection. Choose a longer time range '
        'or reset the filters.</p>'
    ),
    '<label>Bis<input type="date" name="until" value="{p0}"></label>':
        '<label>Until<input type="date" name="until" value="{p0}"></label>',
    '<span class="badge warn">wartet auf dich</span>': '<span class="badge warn">waiting for you</span>',
    '{p0} gespeicherte Datensätze sind beschädigt und werden nicht angezeigt.':
        '{p0} stored records are damaged and are not shown.',
    '<a class="fact-link" href="{p0}" aria-label="Langsamste Durchläufe anzeigen">{p1} ›</a>':
        '<a class="fact-link" href="{p0}" aria-label="Show slowest runs">{p1} ›</a>',
    '<label>Von<input type="date" name="since" value="{p0}"></label>':
        '<label>From<input type="date" name="since" value="{p0}"></label>',
    (
        '<p class="meta" id="suche-hinweis">Alle Wörter müssen vorkommen; „genaue Wortfolge“ '
        'in Anführungszeichen. Groß-/Kleinschreibung und ä/ae, ö/oe, ü/ue, ß/ss sind '
        'gleichwertig.</p>'
    ):
        (
        '<p class="meta" id="suche-hinweis">All words must be present; “exact phrase” in '
        'quotation marks. Case and ä/ae, ö/oe, ü/ue, ß/ss are equivalent.</p>'
    ),
    '{p0} beschädigte Zeilen, {p1} Erfassungsfehler': '{p0} damaged rows, {p1} capture errors',
    '<p>{p0} beschädigte Zeilen, {p1} Erfassungsfehler. Zu diesen Fällen gibt es keine Einzelaufrufe.</p>':
        '<p>{p0} damaged rows, {p1} capture errors. There are no individual calls for these cases.</p>',
    '</select></label><button class="button">Anzeigen</button></form>':
        '</select></label><button class="button">Show</button></form>',
    '<a href="{p0}">‹ Vorherige Seite</a>': '<a href="{p0}">‹ Previous page</a>',
    '<a href="{p0}">Nächste Seite ›</a>': '<a href="{p0}">Next page ›</a>',
    'Einzelaufrufe liegen nur für die letzten {p0} Tage vor; die Summen der Auswertung enthalten ältere Tage.':
        'Individual calls are available only for the last {p0} days; the statistics totals include older days.',
    '</select></label><label>Sortierung (absteigend)<select name="sort">':
        '</select></label><label>Sort order (descending)<select name="sort">',
    (
        '<div class="table-scroll" tabindex="0" role="region" aria-label="Aufrufe"><table '
        'class="calls-table"><thead><tr>'
    ):
        (
        '<div class="table-scroll" tabindex="0" role="region" aria-label="Calls"><table '
        'class="calls-table"><thead><tr>'
    ),
    (
        '<figure class="chart" aria-labelledby="{p0}-title"><figcaption><span '
        'id="{p1}-title">{p2}</span><button type="button" class="button small chart-zoom" '
        'aria-label="{p3} vergrößern" aria-haspopup="dialog" '
        'hidden>Vergrößern</button></figcaption>'
    ):
        (
        '<figure class="chart" aria-labelledby="{p0}-title"><figcaption><span '
        'id="{p1}-title">{p2}</span><button type="button" class="button small chart-zoom" '
        'aria-label="Enlarge {p3}" aria-haspopup="dialog" '
        'hidden>Enlarge</button></figcaption>'
    ),
    (
        '<details><summary>Werte als Tabelle</summary><div class="table-scroll" tabindex="0" '
        'role="region" aria-label="Wertetabelle: {p0}"><table><thead><tr>'
    ):
        (
        '<details><summary>Values as table</summary><div class="table-scroll" tabindex="0" '
        'role="region" aria-label="Value table: {p0}"><table><thead><tr>'
    ),
    (
        '<label for="{p0}">Neuer Wert für {p1}</label><input id="{p2}" type="password" '
        'name="value" autocomplete="new-password" maxlength="4000" required>'
    ):
        (
        '<label for="{p0}">New value for {p1}</label><input id="{p2}" type="password" '
        'name="value" autocomplete="new-password" maxlength="4000" required>'
    ),
    (
        'Eine Prozessvariable überschreibt diesen Wert aus .env. Für die Verwendung des '
        'neuen Werts auch die Prozessumgebung anpassen.'
    ):
        (
        'A process variable overrides this value from .env. To use the new value, also '
        'adjust the process environment.'
    ),
    '<p class="meta">… und {p0} weitere.</p>': '<p class="meta">… and {p0} more.</p>',
    '<nav class="filter-chips" aria-label="Schnellfilter">': '<nav class="filter-chips" aria-label="Quick filters">',
    (
        '<div class="help-answer help-answer-short">{p0}</div><details '
        'class="help-answer-full"><summary>Ausführliche Antwort anzeigen</summary><div '
        'class="help-answer-text">{p1}</div></details>'
    ):
        (
        '<div class="help-answer help-answer-short">{p0}</div><details '
        'class="help-answer-full"><summary>Show detailed answer</summary><div '
        'class="help-answer-text">{p1}</div></details>'
    ),
    '<p class="notice info" role="status" data-help-job="{p0}">Antwort wird vorbereitet …</p>':
        '<p class="notice info" role="status" data-help-job="{p0}">Preparing answer …</p>',
    '<article class="help-turn"><p class="help-question"><strong>Frage:</strong> {p0}</p>{p1}{p2}</article>':
        '<article class="help-turn"><p class="help-question"><strong>Question:</strong> {p0}</p>{p1}{p2}</article>',
    'Diesen Abschnitt gibt es nicht.': 'This section does not exist.',
    (
        '</div><p id="help-window-status" role="status" aria-live="polite"></p><div '
        'id="help-document" hidden><button type="button" data-help-back>Zurück zum '
        'Gespräch</button><div class="help-document-text"></div></div></section></div>'
    ):
        (
        '</div><p id="help-window-status" role="status" aria-live="polite"></p><div '
        'id="help-document" hidden><button type="button" data-help-back>Back to '
        'conversation</button><div class="help-document-text"></div></div></section></div>'
    ),
    '<h3>Direkt aktivieren</h3>': '<h3>Activate directly</h3>',
    'The status as the same badge on every page, e.g. ``<span class="badge warn">Klärung nötig</span>``.':
        'The status as the same badge on every page, e.g. ``<span class="badge warn">Needs clarification</span>``.',
    '</div><p class="meta">Status wird automatisch lesend aktualisiert. ':
        '</div><p class="meta">Status is updated automatically in read-only mode. ',
    '<p><a class="button" href="{p0}">{p1} öffnen</a></p></section>':
        '<p><a class="button" href="{p0}">Open {p1}</a></p></section>',
    'Lernseite aktualisiert': 'Learning page updated',
    (
        '<details class="help-cost-hint"><summary>Kostenpflichtig</summary><p>Eine Analyse '
        'überträgt die auf der Unterseite genannten Daten an den aktiven KI-Anbieter. Kosten '
        'entstehen erst nach deiner ausdrücklichen Startfreigabe. Das Öffnen dieser Seite '
        'startet keine Analyse.</p></details>'
    ):
        (
        '<details class="help-cost-hint"><summary>Paid</summary><p>An analysis transfers the '
        'data named on the subpage to the active AI provider. Costs are incurred only after '
        'your explicit start approval. Opening this page does not start an '
        'analysis.</p></details>'
    ),
    (
        '</fieldset><label for="learning-folders">Weitere Ordner (ein Name je '
        'Zeile)</label><textarea id="learning-folders" '
        'name="folders">{p0}</textarea></fieldset><fieldset><legend>2. Umfang</legend>'
    ):
        (
        '</fieldset><label for="learning-folders">Additional folders (one name per '
        'line)</label><textarea id="learning-folders" '
        'name="folders">{p0}</textarea></fieldset><fieldset><legend>2. Scope</legend>'
    ),
    '<h2>Zusätzliche Abrufordner</h2>': '<h2>Additional retrieval folders</h2>',
    '<p role="status">{p0}: {p1} geprüft, {p2} Fehler.</p>': '<p role="status">{p0}: {p1} checked, {p2} errors.</p>',
    '<p><a class="button" href="/dienst/neu-laden">Konfiguration neu laden</a></p>':
        '<p><a class="button" href="/dienst/neu-laden">Reload configuration</a></p>',
    (
        'Die Konfiguration wurde seit dem Start geändert. Dieser Lauf kann nicht fortgesetzt '
        'werden; ein neuer Lernlauf ersetzt ihn.'
    ):
        'The configuration has changed since startup. This run cannot be continued; a new learning run replaces it.',
    (
        '<input type="hidden" name="name" value="{p0}"><label><input type="checkbox" '
        'name="selected"{p1}>{p2}</label><button class="button">Ordnerauswahl '
        'speichern</button>'
    ):
        (
        '<input type="hidden" name="name" value="{p0}"><label><input type="checkbox" '
        'name="selected"{p1}>{p2}</label><button class="button">Save folder '
        'selection</button>'
    ),
    'Lernstand prüfen': 'Check learning state',
    'Angaben für die Schätzung prüfen.': 'Check fields for the estimate.',
    (
        '<section class="card error-card" id="fehlerbericht" '
        'aria-labelledby="fehlerbericht-titel"><h2 '
        'id="fehlerbericht-titel">Verarbeitungsfehler</h2><p>{p0} – Stufe: {p1}. '
        '{p2}</p>{p3}<details class="error-report"><summary>Fehlerbericht '
        'anzeigen</summary><dl class="facts">{p4}</dl><div class="report-box"><textarea '
        'readonly rows="8" aria-label="Fehlerbericht als Text">{p5}</textarea><button '
        'class="button small" type="button" data-copy-report>Bericht kopieren</button><p '
        'class="meta" role="status" data-copy-status></p></div></details></section>'
    ):
        (
        '<section class="card error-card" id="fehlerbericht" '
        'aria-labelledby="fehlerbericht-titel"><h2 id="fehlerbericht-titel">Processing '
        'error</h2><p>{p0} – Stage: {p1}. {p2}</p>{p3}<details '
        'class="error-report"><summary>Show error report</summary><dl '
        'class="facts">{p4}</dl><div class="report-box"><textarea readonly rows="8" '
        'aria-label="Error report as text">{p5}</textarea><button class="button small" '
        'type="button" data-copy-report>Copy report</button><p class="meta" role="status" '
        'data-copy-status></p></div></details></section>'
    ),
    'Nicht verarbeitet – bewusst abgelegt.': 'Not processed – intentionally filed.',
    '</fieldset><fieldset><legend>Abruf</legend>': '</fieldset><fieldset><legend>Retrieval</legend>',
    '</dl><p><a href="/diagnose">Zugriffe prüfen</a></p>': '</dl><p><a href="/diagnose">Check accesses</a></p>',
    '<p>Vor dem Übernehmen diese Verbindungen lesend prüfen:</p>':
        '<p>Before applying, check these connections (read-only):</p>',
    (
        '<label><input type="checkbox" name="confirm" value="yes" required> Änderungen '
        'ausdrücklich übernehmen</label>'
    ):
        '<label><input type="checkbox" name="confirm" value="yes" required> Explicitly apply changes</label>',
    '<p>Verwendet von: ': '<p>Used by: ',
    '<p>Eigene Sperren und Ausnahmen: ': '<p>Own blocks and exceptions: ',
    (
        '<label for="filter-action">Änderung</label><select id="filter-action" '
        'name="action"><option value="add">Hier ignorieren</option><option '
        'value="remove">Eigene Sperre entfernen</option><option value="allow">Globale Sperre '
        'hier ausnehmen</option><option value="unallow">Ausnahme entfernen</option></select>'
    ):
        (
        '<label for="filter-action">Change</label><select id="filter-action" '
        'name="action"><option value="add">Ignore here</option><option value="remove">Remove '
        'own block</option><option value="allow">Exclude global block here</option><option '
        'value="unallow">Remove exception</option></select>'
    ),
    '<fieldset><legend>Gilt als erledigt</legend>': '<fieldset><legend>Counts as done</legend>',
    '<h1>Konto verbinden</h1><p role="status">Status: {p0}</p>':
        '<h1>Connect account</h1><p role="status">Status: {p0}</p>',
    '<h1>{p0} auswählen</h1>': '<h1>Select {p0}</h1>',
    'Konto verbinden': 'Connect account',
    (
        '<div class="pipeline-part"><span class="pipeline-name">{p0}. {p1}</span><span '
        'class="meta">lokal · nicht gemessen</span></div>'
    ):
        (
        '<div class="pipeline-part"><span class="pipeline-name">{p0}. {p1}</span><span '
        'class="meta">local · not measured</span></div>'
    ),
    '<span class="meta">davon KI {p0}</span>': '<span class="meta">of which AI {p0}</span>',
    '<span class="pipeline-mark">⏱ größte Wartezeit</span>': '<span class="pipeline-mark">⏱ longest wait time</span>',
    '<p class="meta pipeline-branch">je nach Aktion</p>': '<p class="meta pipeline-branch">depending on action</p>',
    (
        '<li class="{p0}"><div class="pipeline-part"><span class="pipeline-name">{p1}. '
        'Weitere KI-Aufrufe</span>{p2}<ul class="pipeline-others">{p3}</ul></div></li>'
    ):
        (
        '<li class="{p0}"><div class="pipeline-part"><span class="pipeline-name">{p1}. Other '
        'AI calls</span>{p2}<ul class="pipeline-others">{p3}</ul></div></li>'
    ),
    '<p class="meta">Dauer jedes Schritts mit dem Anteil der KI-Aufrufe.</p>':
        '<p class="meta">Duration of each stage with the share of AI calls.</p>',
    '<p class="meta">Gemessen werden nur KI-Aufrufe; lokale Schritte erzeugen keine relevante Wartezeit.</p>':
        '<p class="meta">Only AI calls are measured; local stages do not create relevant wait time.</p>',
    'Bearbeiten': 'Edit',
    (
        '<dl class="kpi-grid"><div '
        'class="kpi-tile"><dt>Annahmequote</dt><dd><strong>{p0}</strong> <span '
        'class="meta">({p1} von {p2} angenommen)</span></dd></div><div '
        'class="kpi-tile"><dt>Häufigster Grund</dt><dd><strong>{p3}</strong></dd></div><div '
        'class="kpi-tile"><dt>Empfohlene '
        'Maßnahme</dt><dd><strong>{p4}</strong></dd></div></dl>'
    ):
        (
        '<dl class="kpi-grid"><div class="kpi-tile"><dt>Acceptance '
        'rate</dt><dd><strong>{p0}</strong> <span class="meta">({p1} of {p2} '
        'accepted)</span></dd></div><div class="kpi-tile"><dt>Most common '
        'reason</dt><dd><strong>{p3}</strong></dd></div><div '
        'class="kpi-tile"><dt>Recommended '
        'action</dt><dd><strong>{p4}</strong></dd></div></dl>'
    ),
    'Annahmequote messen: Wie viele Vorschläge nimmst du an, wie viele verwirfst du?':
        'Measure acceptance rate: How many proposals do you accept, how many do you reject?',
    '<p class="empty">In diesem Zeitraum liegen keine entschiedenen Vorschläge vor.</p>':
        '<p class="empty">There are no decided proposals in this time range.</p>',
    '<li>{p0}: bisher {p1}; neu {p2}</li>': '<li>{p0}: previously {p1}; new {p2}</li>',
    (
        '<p role="status"><strong>Nachanalyse:</strong> {p0} <span class="meta">{p1} von '
        '{p2} Modellaufrufen</span></p>'
    ):
        '<p role="status"><strong>Reanalysis:</strong> {p0} <span class="meta">{p1} of {p2} model calls</span></p>',
    '<h3>Vorher und nachher</h3><ul class="reanalysis-changes">{p0}</ul>':
        '<h3>Before and after</h3><ul class="reanalysis-changes">{p0}</ul>',
    ' <span class="meta">Geändert: {p0}</span>': ' <span class="meta">Changed: {p0}</span>',
    '<p role="status">Die Übernahme wird ausgeführt – bitte die Seite gleich neu laden.</p>':
        '<p role="status">The application is running – please reload the page shortly.</p>',
    '<p>Die Nachanalyse ergab nichts Neues; es gibt nichts zu übernehmen.</p>':
        '<p>Reanalysis found nothing new; there is nothing to apply.</p>',
    (
        '<label for="nachanalyse-hinweis">Hinweis für die Analyse '
        '(optional)</label><textarea id="nachanalyse-hinweis" name="hint" rows="2" '
        'maxlength="500" placeholder="z. B. Bitte die Rückmeldefrist prüfen"></textarea>'
    ):
        (
        '<label for="nachanalyse-hinweis">Analysis note (optional)</label><textarea '
        'id="nachanalyse-hinweis" name="hint" rows="2" maxlength="500" placeholder="e.g. '
        'Please check the response deadline"></textarea>'
    ),
    '<button class="button primary" type="submit">Erneut analysieren</button>':
        '<button class="button primary" type="submit">Analyze again</button>',
    '<section><h2>Quellen und zugehörige Vorgänge</h2><ul>': '<section><h2>Sources and related cases</h2><ul>',
    '<section><h2>Erkannte Vorgänge</h2><ul>': '<section><h2>Detected cases</h2><ul>',
    '<p class="meta">Version {p0} · Ziel: {p1}</p>': '<p class="meta">Version {p0} · Target: {p1}</p>',
    '</ul><p><a href="/abgleich">Zusammenführungen und Dauerannahmen prüfen</a></p></section>':
        '</ul><p><a href="/abgleich">Review merges and duration assumptions</a></p></section>',
    '</ul><p><a href="/abgleich">Gespeicherte Befunde prüfen</a></p></section>':
        '</ul><p><a href="/abgleich">Review saved findings</a></p></section>',
    '<p>Beide bleiben getrennte Vorschläge unter Offen.</p>': '<p>Both remain separate Proposals under Open.</p>',
    '<section class="card"><h2>{p0}</h2><p>Einzelakte fehlt; Befund {p1}.</p>':
        '<section class="card"><h2>{p0}</h2><p>Individual record missing; finding {p1}.</p>',
    (
        '<h1>Selbsttest</h1><p>Alle Komponenten lesend prüfen. Ergebnisse und '
        'Handlungsempfehlungen stehen in der Diagnose.</p><form method="post" '
        'action="/dienst/selbsttest"><input type="hidden" name="csrf" value="{p0}"><input '
        'type="hidden" name="version" value="{p1}"><input type="hidden" name="key" '
        'value="{p2}"><button class="button">Lesenden Selbsttest starten</button></form>'
    ):
        (
        '<h1>Self-test</h1><p>Check all components read-only. Results and recommended '
        'actions are in the diagnostics.</p><form method="post" '
        'action="/dienst/selbsttest"><input type="hidden" name="csrf" value="{p0}"><input '
        'type="hidden" name="version" value="{p1}"><input type="hidden" name="key" '
        'value="{p2}"><button class="button">Start read-only self-test</button></form>'
    ),
    '<h1>Konfiguration neu laden</h1>': '<h1>Reload configuration</h1>',
    'Konfiguration neu laden': 'Reload configuration',
    'Neuladen prüfen': 'Review reload',
    'Selbsttest prüfen': 'Review self-test',
    '<li class="diff-removed"><span class="diff-mark">− entfernt:</span> <del>{p0}</del></li>':
        '<li class="diff-removed"><span class="diff-mark">− removed:</span> <del>{p0}</del></li>',
    '<p>Keine Feldänderung gegenüber der bisherigen Regel.</p>':
        '<p>No field change compared to the previous rule.</p>',
    (
        '<details class="compare-unchanged"><summary>Unveränderte Felder anzeigen '
        '({p0})</summary><dl>{p1}</dl></details>'
    ):
        '<details class="compare-unchanged"><summary>Show unchanged fields ({p0})</summary><dl>{p1}</dl></details>',
    '<li>Keine</li>': '<li>None</li>',
    (
        '<details class="rule-rejected" id="verworfen"><summary>Zuvor verworfene Vorschläge '
        'anzeigen ({p0})</summary><ul>'
    ):
        (
        '<details class="rule-rejected" id="verworfen"><summary>Show previously rejected '
        'Proposals ({p0})</summary><ul>'
    ),
    '<fieldset class="rule-scope"><legend>Welche Entscheidungen?</legend>':
        '<fieldset class="rule-scope"><legend>Which decisions?</legend>',
    '<p><a href="/lernen/entscheidungen">Weiter bearbeiten (anschließend erneut prüfen)</a></p>':
        '<p><a href="/lernen/entscheidungen">Continue editing (then review again)</a></p>',
    '<details class="rule-reanalyze"><summary>Neue kostenpflichtige Analyse vorbereiten</summary>':
        '<details class="rule-reanalyze"><summary>Prepare new paid analysis</summary>',
    'Regellernen': 'Rule learning',
    (
        '<form method="post" action="/lernen/entscheidungen"><input type="hidden" '
        'name="csrf" value="{p0}"><input type="hidden" name="key" value="{p1}"><input '
        'type="hidden" name="action" value="readmit"><input type="hidden" '
        'name="rejected_version" value="{p2}"><input type="hidden" name="fingerprint" '
        'value="{p3}"><button class="button small" type="submit" aria-label="{p4} wieder '
        'zulassen">Wieder zulassen</button></form></li>'
    ):
        (
        '<form method="post" action="/lernen/entscheidungen"><input type="hidden" '
        'name="csrf" value="{p0}"><input type="hidden" name="key" value="{p1}"><input '
        'type="hidden" name="action" value="readmit"><input type="hidden" '
        'name="rejected_version" value="{p2}"><input type="hidden" name="fingerprint" '
        'value="{p3}"><button class="button small" type="submit" aria-label="allow {p4} '
        'again">Allow again</button></form></li>'
    ),
    '</section><section><h4>Vorgeschlagene Regel · bearbeiten</h4>':
        '</section><section><h4>Proposed rule · edit</h4>',
    'Änderungen prüfen': 'Review changes',
    '<li><p><strong>{p0}</strong> · {p1} · {p2} · verworfen am {p3}</p>':
        '<li><p><strong>{p0}</strong> · {p1} · {p2} · dismissed on {p3}</p>',
    '<p>Antwort: {p0}</p>': '<p>Answer: {p0}</p>',
    'Regellernen ist nicht verfügbar.': 'Rule learning is not available.',
    '<details><summary>Auszug anzeigen</summary><p class="compare-text">{p0}</p>':
        '<details><summary>Show excerpt</summary><p class="compare-text">{p0}</p>',
    '<section class="card rule-summary"><h2>Vorschläge prüfen</h2><p>':
        '<section class="card rule-summary"><h2>Review proposals</h2><p>',
    '<section class="card rule-rejecting"><h2>Wird verworfen und nicht wieder vorgeschlagen</h2><ul>':
        '<section class="card rule-rejecting"><h2>Will be dismissed and not proposed again</h2><ul>',
    '<p class="meta">In der Prozessumgebung gesetzt; dieser Wert hat Vorrang vor .env.</p>':
        '<p class="meta">Set in the process environment; this value takes precedence over .env.</p>',
    (
        '<label for="{p0}">Neuer Wert für {p1}</label><input id="{p2}" type="{p3}" '
        'name="value" autocomplete="off" maxlength="4096" required><label><input '
        'type="checkbox" name="confirm" value="yes" required> Wert ausdrücklich in .env '
        'speichern</label>'
    ):
        (
        '<label for="{p0}">New value for {p1}</label><input id="{p2}" type="{p3}" '
        'name="value" autocomplete="off" maxlength="4096" required><label><input '
        'type="checkbox" name="confirm" value="yes" required> Explicitly save value in '
        '.env</label>'
    ),
    (
        '<span class="setting-help"><button type="button" class="info-trigger" '
        'aria-label="Info zu {p0}" aria-describedby="{p1}"><span '
        'aria-hidden="true">i</span></button><span class="setting-tooltip" role="tooltip" '
        'id="{p2}">{p3}</span></span>'
    ):
        (
        '<span class="setting-help"><button type="button" class="info-trigger" '
        'aria-label="Info about {p0}" aria-describedby="{p1}"><span '
        'aria-hidden="true">i</span></button><span class="setting-tooltip" role="tooltip" '
        'id="{p2}">{p3}</span></span>'
    ),
    '<p class="meta" role="status">{p0} Treffer für „{p1}“</p>':
        '<p class="meta" role="status">{p0} results for “{p1}”</p>',
    (
        '<dl class="facts-table"><dt>Bisher gespeichert</dt><dd '
        'class="compare-text">{p0}</dd><dt>Neu</dt><dd class="compare-text">{p1}</dd></dl>'
    ):
        (
        '<dl class="facts-table"><dt>Previously saved</dt><dd '
        'class="compare-text">{p0}</dd><dt>New</dt><dd class="compare-text">{p1}</dd></dl>'
    ),
    '<p class="meta">Keine Modellangaben verfügbar.</p>': '<p class="meta">No model information available.</p>',
    (
        '<div class="setting-row" id="{p0}"><details '
        'class="setting"><summary><span>{p1}</span><strong>{p2}</strong></summary><p '
        'class="meta">Gespeichert: {p3} · {p4} · Änderungen wirken {p5}.</p>{p6}</details>'
    ):
        (
        '<div class="setting-row" id="{p0}"><details '
        'class="setting"><summary><span>{p1}</span><strong>{p2}</strong></summary><p '
        'class="meta">Saved: {p3} · {p4} · Changes take effect {p5}.</p>{p6}</details>'
    ),
    '<section class="settings-section"><div class="setting-row"><h2>Modelle (nur lesend)</h2>':
        '<section class="settings-section"><div class="setting-row"><h2>Models (read-only)</h2>',
    '<p><a class="button" href="/dienst/selbsttest">Alles auf einmal prüfen (Selbsttest)</a></p>':
        '<p><a class="button" href="/dienst/selbsttest">Check all at once (self-test)</a></p>',
    '<p><a href="/diagnose/bericht">Bereinigten Diagnosebericht herunterladen</a></p>':
        '<p><a href="/diagnose/bericht">Download cleaned diagnostic report</a></p>',
    'uncertain wird ohne belastbaren Abgleich nicht automatisch wiederholt.</p><ul>':
        'uncertain is not automatically repeated without reliable review.</p><ul>',
    '<p role="status">Konfiguration neu einlesen und die Differenz erneut prüfen.</p>':
        '<p role="status">Reload configuration and review the difference again.</p>',
    (
        '<label><input type="checkbox" name="confirm" value="yes" required> Gezeigte '
        'Änderungen ausdrücklich übernehmen</label>'
    ):
        '<label><input type="checkbox" name="confirm" value="yes" required> Explicitly take shown changes</label>',
    '<p>Vorhandene Ordner aus der letzten Diagnose: ': '<p>Existing folders from the last diagnosis: ',
    '<h1>Verbindungen prüfen</h1>': '<h1>Check connections</h1>',
    'Verbindungen prüfen': 'Check connections',
    '<h1>{p0} nicht ausgeführt</h1>': '<h1>{p0} not executed</h1>',
    '<p class="empty">Für diese Auswahl gibt es keine gemessenen Durchläufe.</p>':
        '<p class="empty">There are no measured runs for this selection.</p>',
    (
        '<p class="meta">{p0}</p><section class="card '
        'calls-explanation"><p>{p1}</p></section><p class="calls-pages">Sortierung: '
    ):
        (
        '<p class="meta">{p0}</p><section class="card '
        'calls-explanation"><p>{p1}</p></section><p class="calls-pages">Sort order: '
    ),
    (
        '<h1>{p0}</h1><p><a href="/status">Zur Statusseite</a></p><p>Aktueller gespeicherter '
        'Stand. Das Öffnen dieser Übersicht führt keine Aktion aus.</p>'
    ):
        (
        '<h1>{p0}</h1><p><a href="/status">To the status page</a></p><p>Current saved state. '
        'Opening this overview does not perform any action.</p>'
    ),
    '<p role="status">{p0} wartende Web-Aktionen.</p>': '<p role="status">{p0} queued web actions.</p>',
    '<h2>Einträge in diesem Status</h2>': '<h2>Entries in this status</h2>',
    '<p>Aktuell keine Einträge in diesem Status.</p>': '<p>Currently no entries in this status.</p>',
    '<p role="status">{p0} Einträge.</p>': '<p role="status">{p0} entries.</p>',
    '<li><a href="/aktion/{p0}">Wartende Aktion ansehen</a> · wartet seit {p1}</li>':
        '<li><a href="/aktion/{p0}">View queued action</a> · queued since {p1}</li>',
    (
        '<label for="topic-enabled"><input id="topic-enabled" type="checkbox" name="enabled" '
        'value="yes"{p0}{p1}> Aktiv</label>'
    ):
        (
        '<label for="topic-enabled"><input id="topic-enabled" type="checkbox" name="enabled" '
        'value="yes"{p0}{p1}> Active</label>'
    ),
    (
        '<label><input type="checkbox" name="confirm" value="yes" required> Änderung '
        'ausdrücklich speichern</label><button class="button">Änderung '
        'speichern</button></form><p><a href="{p0}">Weiter bearbeiten</a></p>'
    ):
        (
        '<label><input type="checkbox" name="confirm" value="yes" required> Explicitly save '
        'change</label><button class="button">Save change</button></form><p><a '
        'href="{p0}">Continue editing</a></p>'
    ),
    (
        '<section id="form-errors" class="notice notice-error" tabindex="-1" autofocus '
        'aria-labelledby="form-errors-title"><h2 id="form-errors-title">Eingaben '
        'prüfen</h2><ul>'
    ):
        (
        '<section id="form-errors" class="notice notice-error" tabindex="-1" autofocus '
        'aria-labelledby="form-errors-title"><h2 id="form-errors-title">Check '
        'entries</h2><ul>'
    ),
    '<p><a href="{p0}">Neu laden</a></p>': '<p><a href="{p0}">Reload</a></p>',
    '<p id="topic-enabled-error" class="notice notice-error" role="alert">Aktiv: {p0}</p>':
        '<p id="topic-enabled-error" class="notice notice-error" role="alert">Active: {p0}</p>',
    'Änderung prüfen': 'Review change',
    'Unverändert': 'Unchanged',
    (
        '</td><td data-label="Status"><span class="badge">{p0}</span></td><td '
        'data-label="Geltungsbereich">{p1}</td><td data-label="Beispiele / Ausschlüsse">{p2} '
        '/ {p3}</td><td data-label="Beschreibung">{p4}</td><td class="topic-action"><a '
        'class="button" href="{p5}" aria-label="{p6} bearbeiten">Bearbeiten</a></td></tr>'
    ):
        (
        '</td><td data-label="Status"><span class="badge">{p0}</span></td><td '
        'data-label="Scope">{p1}</td><td data-label="Examples / exclusions">{p2} / '
        '{p3}</td><td data-label="Description">{p4}</td><td class="topic-action"><a '
        'class="button" href="{p5}" aria-label="Edit {p6}">Edit</a></td></tr>'
    ),
    '<span class="badge">Änderung ausstehend</span>': '<span class="badge">Change pending</span>',
    'Nicht gefunden.': 'Not found.',
    'Unbekannter Host.': 'Unknown host.',
    'Methode nicht erlaubt.': 'Method not allowed.',
    'Ungültiger Pfad.': 'Invalid path.',
    'Eigene Seite': 'Separate page',
    'Datei': 'File',
    'Bereit – wartet auf den Start': 'Ready – waiting to start',
    'Läuft': 'Running',
    'Pausiert': 'Paused',
    'Abgebrochen': 'Cancelled',
    'Bericht kostenpflichtig starten': 'Start chargeable report',
    'Fortsetzen': 'Resume',
    'Bericht löschen': 'Delete report',
    'zu groß': 'too large',
    'nicht lesbar': 'unreadable',
    'Betrieb mit Ollama': 'Operation with Ollama',
    'Heute (24 Std.)': 'Today (24 hours)',
    '7 Tage': '7 days',
    '30 Tage': '30 days',
    '90 Tage': '90 days',
    'unklar': 'unclear',
    'nicht mehr bekannt': 'no longer known',
    'wartet auf dich': 'waiting for you',
    'mit Fehler': 'with error',
    'zuletzt bearbeitet': 'last edited',
    (
        '<nav class="page-sections" aria-label="Abschnitte der Auswertung"><a '
        'href="#kennzahlen">Kennzahlen</a><a href="#diagramme">Diagramme</a><a '
        'href="#pipeline-title">Ablauf</a><a href="#nach-modell">Nach Modell und '
        'Schritt</a></nav>'
    ):
        (
        '<nav class="page-sections" aria-label="Statistics sections"><a '
        'href="#kennzahlen">Key metrics</a><a href="#diagramme">Charts</a><a '
        'href="#pipeline-title">Flow</a><a href="#nach-modell">By model and stage</a></nav>'
    ),
    'Dauer': 'Duration',
    'Kosten': 'Costs',
    'alle': 'all',
    'erfolgreich': 'successful',
    'Anfragelimit des Anbieters erreicht': 'Provider request limit reached',
    'Fehler oder ungültige Antwort des Anbieters': 'Provider error or invalid response',
    'Antwort war kein JSON': 'Response was not JSON',
    'Antwort passte nicht zum erwarteten Schema': 'Response did not match the expected schema',
    'abgebrochen': 'cancelled',
    'sonstige Ursache': 'other cause',
    'Ursache nicht erfasst (vor 5.9)': 'Cause not recorded (before 5.9)',
    'Balken für Details berühren, mit der Maus zeigen oder per Tab fokussieren.':
        'Touch bars for details, hover with the mouse, or focus via Tab.',
    'Alle erneut versuchen': 'Retry all',
    '<p>Wenn Analysedaten fehlen, ruft Mailhelp die Originalmail erneut ab. '
    'Die neue Analyse kann KI-Punkte verbrauchen.</p>':
        '<p>If analysis data is missing, Mailhelp retrieves the original email again. '
        'The new analysis may use AI points.</p>',
    'Mit „Erneut versuchen“ die Originalmail neu abrufen und analysieren.':
        'Select “Try again” to retrieve and analyse the original email again.',
    'Alle ignorieren': 'Ignore all',
    'KI-Anbieter': 'AI provider',
    'Abschluss': 'Completion',
    'Posteingang': 'Inbox',
    'Ollama-Adresse (HOST:PORT)': 'Ollama address (HOST:PORT)',
    'Bereit': 'Ready',
    'Ergebnisse prüfen': 'Review results',
    'Übernahme wird abgeschlossen': 'Application is being completed',
    'Unverschlüsselt (nur im eigenen Netz)': 'Unencrypted (only on your own network)',
    'Ordner': 'Folder',
    'Verbindungsart': 'Connection type',
    'Antworten': 'Replies',
    'Signatur, Rolle und Anrede': 'Signature, role and salutation',
    'Ruhezeit aktiv': 'Quiet hours active',
    'Ruhe ab': 'Quiet from',
    'Ruhe bis': 'Quiet until',
    'Betriebsprobleme von der Ruhezeit ausnehmen': 'Exclude operational issues from quiet hours',
    'Kanäle für Entscheidungen': 'Channels for decisions',
    'Kanäle für Aktionsergebnisse': 'Channels for action results',
    'Kanäle für Tagesüberblicke': 'Channels for daily overviews',
    'Kanäle für Betriebsprobleme': 'Channels for operational issues',
    'Outlook im Browser (Suche nach der Message-ID)': 'Outlook in browser (search by Message-ID)',
    'Keinen Link einfügen': 'Do not insert a link',
    'Neuen Code senden': 'Send new code',
    'Code in der Konsole anzeigen': 'Show code in the console',
    'Neuen Code anzeigen': 'Show new code',
    'Ziel': 'Target',
    'Ganztägig (true/false)': 'All-day (true/false)',
    'Videolink (HTTPS)': 'Video link (HTTPS)',
    'Sichere Verbindung': 'Secure connection',
    'Berechtigung': 'Permission',
    'Hintergrunddienst aktiv': 'Background service active',
    'Abonnement passt zum Server': 'Subscription matches the server',
    'Am Server gespeichert': 'Stored on the server',
    'Letzte Zustellung': 'Last delivery',
    'Wartet auf den Start.': 'Waiting to start.',
    'Läuft – die Seite zeigt das Ergebnis nach dem Neuladen.':
        'Running – the page will show the result after reloading.',
    'Abgeschlossen.': 'Completed.',
    'Fehlgeschlagen.': 'Failed.',
    'Abgebrochen.': 'Cancelled.',
    'Das Modell hat wiederholt keine verwertbare Antwort geliefert.':
        'The model repeatedly did not provide a usable response.',
    'Das Tageslimit für Nachanalysen ist erreicht.': 'The daily limit for re-analyses has been reached.',
    'Diese Nachanalyse ist nicht abgeschlossen.': 'This re-analysis is not completed.',
    'Dieses Ergebnis wurde bereits übernommen.': 'This result has already been applied.',
    'Geändert – wird als neue Version übernommen': 'Changed – applied as a new version',
    'Bereits angelegt oder in Anlage – bleibt unverändert': 'Already created or being created – remains unchanged',
    'Früher verworfen – bleibt verworfen': 'Previously dismissed – remains dismissed',
    'Nicht mehr erkannt – bleibt erhalten': 'No longer recognized – remains retained',
    'Ganztägig': 'All-day',
    'Offene Fragen': 'Open questions',
    '<p><a href="/abgleich">Alle Vorschläge im Abgleich anzeigen</a></p>':
        '<p><a href="/abgleich">Show all proposals in Review</a></p>',
    'Aktiv': 'Active',
    'Beispiele (ein Eintrag je Zeile)': 'Examples (one entry per line)',
    'Ausschlüsse (ein Eintrag je Zeile)': 'Exclusions (one entry per line)',
    'Bereits erledigt (relevant)': 'Already done (relevant)',
    'Von Hand korrigiert': 'Corrected manually',
    'Relevanz korrigiert': 'Relevance corrected',
    'nur neue seit der letzten Analyse': 'only new since the last analysis',
    'alle bisherigen': 'all previous',
    'Wartet': 'Waiting',
    'Analyse läuft': 'Analysis running',
    'Vorschläge prüfen': 'Review proposals',
    'Übernahme unvollständig': 'Application incomplete',
    'Analyse fehlgeschlagen': 'Analysis failed',
    'Analyse unterbrochen': 'Analysis interrupted',
    'Offen lassen': 'Leave open',
    'Änderung': 'Change',
    'KI-Aufrufe pro Minute': 'AI calls per minute',
    'KI-Diagnosedaten aufbewahren (Tage)': 'Retain AI diagnostic data (days)',
    'Analysen aufbewahren (Tage)': 'Retain analyses (days)',
    'Ollama-Leistung (Watt)': 'Ollama power (watts)',
    'Strompreis (EUR/kWh)': 'Electricity price (EUR/kWh)',
    'Einzelmessungen aufbewahren (Tage)': 'Retain individual measurements (days)',
    'Persönliche Angaben für Antworten': 'Personal details for replies',
    'OpenRouter': 'OpenRouter',
    'Wiederholungen': 'Retries',
    'erste Wartezeit (s)': 'Initial wait time (s)',
    'längste Wartezeit (s)': 'Maximum wait time (s)',
    'Abgleich: höchstens KI-Kandidaten': 'Review: maximum AI candidates',
    'Originale speichern': 'Save originals',
    'Höchstgröße je Datei (Bytes)': 'Maximum size per file (bytes)',
    'Antworten verstehen: Versuche': 'Understand replies: attempts',
    'Antworten verstehen: Wartezeit (s)': 'Understand replies: wait time (s)',
    'Überarbeitung: Versuche': 'Revision: attempts',
    'Überarbeitung: Wartezeit (s)': 'Revision: wait time (s)',
    'Bildanhänge und Scans auswerten': 'Evaluate image attachments and scans',
    'Bildauswertung: Höchstgröße je Bild (Bytes)': 'Image evaluation: maximum size per image (bytes)',
    'Tagesüberblick: offene Entscheidungen': 'Daily overview: open decisions',
    'Web: Zugriff im eigenen Netzwerk': 'Web: access within own network',
    'Konsolenausgabe aktivieren': 'Enable console output',
    'Logdatei aktivieren': 'Enable log file',
    'KI-Log aktivieren': 'Enable AI log',
    'Lernbestand der Entscheidungen aufbewahren (Tage)': 'Retain decision learning data (days)',
    'Bereinigung alle (Minuten)': 'Cleanup every (minutes)',
    'Lernbestand: vollständige KI-Inhalte übernehmen': 'Learning data: include full AI content',
    'Tagesüberblick': 'Daily overview',
    'KI und Auswertung': 'AI and statistics',
    'Kosten und Messung': 'Costs and measurement',
    'Weboberfläche und System': 'Web interface and system',
    'Analyse und Ziele': 'Analysis and goals',
    'Prüfen und übernehmen': 'Review and take',
    'Quellordner (JSON-Liste)': 'Source folders (JSON list)',
    'Ruhezeiten aktivieren': 'Enable quiet hours',
    'Betriebsprobleme von Ruhezeiten ausnehmen': 'Exempt operational issues from quiet hours',
    'Bündelungsfenster (Sekunden)': 'Bundling window (seconds)',
    'Tagesüberblick aktivieren': 'Enable daily overview',
    'Tagesüberblick um': 'Daily overview at',
    '{action} wurde bereits angefordert und läuft.': '{action} has already been requested and is running.',
    'zurückgestellt': 'deferred',
    'Höchstens 200 Zeichen.': 'Maximum 200 characters.',
    'Ein typischer Betreff oder Satz je Zeile; höchstens 30 Einträge mit je 500 Zeichen.':
        'A typical subject or sentence per line; maximum 30 entries with 500 characters each.',
    'Was trotz Ähnlichkeit nicht dazugehört, je Zeile; höchstens 30 Einträge mit je 500 Zeichen.':
        'What does not belong despite similarity, per line; maximum 30 entries with 500 characters each.',
    (
        'Größengrenze für den Nachrichtentext ohne Anhänge: 1024–100000000 Bytes. Anhänge '
        'haben eine eigene Grenze für die Texterkennung.'
    ):
        (
        'Size limit for the message text without attachments: 1024–100000000 bytes. '
        'Attachments have their own limit for text recognition.'
    ),
    (
        'Mindeststufe der allgemeinen Logdatei: DEBUG enthält Diagnoseangaben, INFO den '
        'normalen Ablauf, WARNING Warnungen und schwerere Meldungen, ERROR Fehler und '
        'CRITICAL nur schwerste Fehler. Höhere Stufen reduzieren die Datenmenge. Separate '
        'KI-Inhaltslogs werden damit nicht aktiviert oder deaktiviert.'
    ):
        (
        'Minimum level of the general log file: DEBUG contains diagnostic information, INFO '
        'the normal flow, WARNING warnings and more severe messages, ERROR errors, and '
        'CRITICAL only the most severe errors. Higher levels reduce the amount of data. '
        'Separate AI content logs are not enabled or disabled by this.'
    ),
    (
        'ja (true) erlaubt vollständige KI-Antworten im separaten KI-Log, sofern dieses '
        'aktiviert ist. Das hilft bei der Fehlersuche, kann aber private Inhalte speichern. '
        'nein (false) lässt vollständige Antwortinhalte weg. Bereits geschriebene Logs '
        'werden dadurch nicht gelöscht.'
    ):
        (
        'yes (true) allows complete AI responses in the separate AI log, provided it is '
        'enabled. This helps with troubleshooting but can store private content. no (false) '
        'omits complete response content. Logs already written are not deleted by this.'
    ),
    (
        'US-Dollar je Euro, größer als 0: Bei 1.1 werden 11 USD als 10 EUR angezeigt. Ein '
        'höherer Kurs ergibt für denselben Dollarbetrag weniger Euro. null deaktiviert die '
        'Euro-Umrechnung; dann muss auch das Kursdatum null sein. Der Kurs wird manuell '
        'gepflegt, nicht automatisch abgerufen.'
    ):
        (
        'US dollars per euro, greater than 0: At 1.1, 11 USD is displayed as 10 EUR. A '
        'higher rate yields fewer euros for the same dollar amount. null disables euro '
        'conversion; then the rate date must also be null. The rate is maintained manually, '
        'not retrieved automatically.'
    ),
    (
        'Angenommene Leistungsaufnahme während lokaler KI-Aufrufe: 0–100000 Watt. 300 steht '
        'für 300 W; doppelte Leistung ergibt bei gleicher Dauer doppelte geschätzte '
        'Stromkosten. 0 ergibt keine geschätzten Stromkosten. Dies misst oder begrenzt die '
        'tatsächliche Hardwareleistung nicht.'
    ):
        (
        'Assumed power consumption during local AI calls: 0–100000 watts. 300 stands for 300 '
        'W; double power yields double estimated electricity costs at the same duration. 0 '
        'yields no estimated electricity costs. This does not measure or limit actual '
        'hardware power.'
    ),
    (
        'ja (true) zeigt jeweils nur die aktuelle Entscheidung mit Schaltflächen; weitere '
        'folgen nacheinander. nein (false) sendet alle offenen Vorschläge sofort. '
        'Nacheinander verhindert verwechselte Antworten, wenn viele Fragen gleichzeitig '
        'offen sind.'
    ):
        (
        'yes (true) shows only the current decision with buttons at a time; further ones '
        'follow one after another. no (false) sends all open Proposals immediately. One '
        'after another prevents confused answers when many questions are open at the same '
        'time.'
    ),
    (
        'ja (true) nennt im Tagesüberblick die offenen Vorschläge und Rückfragen. nein '
        '(false) lässt sie weg. Wirkt nur bei aktiviertem Tagesüberblick.'
    ):
        (
        'yes (true) names the open Proposals and follow-up questions in the daily overview. '
        'no (false) omits them. Only effective when daily overview is enabled.'
    ),
    (
        'ja (true) macht die Weboberfläche im eigenen WLAN unter der privaten IP-Adresse des '
        'PCs erreichbar (unverschlüsseltes HTTP); erfordert web.host 0.0.0.0, sonst wird die '
        'Änderung abgelehnt. nein (false) beschränkt den Zugriff auf diesen PC und die '
        'freigegebenen Adressen.'
    ):
        (
        "yes (true) makes the Web interface reachable on your own Wi-Fi at the PC's private "
        'IP address (unencrypted HTTP); requires web.host 0.0.0.0, otherwise the change is '
        'rejected. no (false) restricts access to this PC and the allowed addresses.'
    ),
    (
        'ja (true) schreibt die allgemeine Logdatei im Logverzeichnis. nein (false) schreibt '
        'keine allgemeine Logdatei; die Fehlersuche wird dadurch erschwert.'
    ):
        (
        'yes (true) writes the general log file in the log directory. no (false) does not '
        'write a general log file; this makes troubleshooting harder.'
    ),
    (
        'ja (true) schreibt das separate KI-Log mit Aufrufmetadaten; vollständige Inhalte '
        'nur, wenn zusätzlich Anfragen oder Antworten freigegeben sind. nein (false) '
        'schreibt kein KI-Log.'
    ):
        (
        'yes (true) writes the separate AI log with call metadata; full contents only if '
        'requests or responses are additionally enabled. no (false) does not write an AI log.'
    ),
    (
        'Mindeststufe des KI-Logs: DEBUG enthält Diagnoseangaben, INFO den normalen Ablauf, '
        'WARNING Warnungen und schwerere Meldungen, ERROR Fehler und CRITICAL nur schwerste '
        'Fehler. Höhere Stufen reduzieren die Datenmenge.'
    ):
        (
        'Minimum level of the AI log: DEBUG contains diagnostic information, INFO the normal '
        'flow, WARNING warnings and more severe messages, ERROR errors, and CRITICAL only '
        'the most severe errors. Higher levels reduce the amount of data.'
    ),
    (
        'OpenRouter: Zusätzliche Wiederholungen bei wiederholbaren Dienstfehlern: 0–10. 0 '
        'bedeutet nur den ersten Versuch, 2 erlaubt bis zu drei Versuche insgesamt. Mehr '
        'Wiederholungen können vorübergehende Fehler überbrücken, erhöhen aber Laufzeit und '
        'gegebenenfalls Kosten. Unklare externe Schreibresultate werden vor einer erneuten '
        'Anlage abgeglichen.'
    ):
        (
        'OpenRouter: Additional retries for retryable service errors: 0–10. 0 means only the '
        'first attempt, 2 allows up to three attempts in total. More retries can bridge '
        'temporary errors, but increase runtime and possibly costs. Unclear external write '
        'results are reconciled before a new creation.'
    ),
    (
        'OpenRouter: Erste Wartezeit vor einem Wiederholungsversuch: 0–30 Sekunden. 0 wartet '
        'zunächst nicht; größere Werte lassen dem Dienst mehr Erholungszeit. Weitere '
        'Wartezeiten steigen bis zur längsten Wartezeit. Ohne Wiederholungen hat dieser Wert '
        'keine Wirkung.'
    ):
        (
        'OpenRouter: Initial wait time before a retry: 0–30 seconds. 0 means no initial '
        'wait; larger values give the service more recovery time. Subsequent wait times '
        'increase up to the longest wait time. Without retries, this value has no effect.'
    ),
    (
        'OpenRouter: Obergrenze der Wartezeit zwischen Wiederholungsversuchen: 0–60 Sekunden '
        'und mindestens so groß wie die erste Wartezeit. Größere Werte erlauben längere '
        'Pausen, kleinere begrenzen die Verzögerung. Ohne Wiederholungen hat dieser Wert '
        'keine Wirkung.'
    ):
        (
        'OpenRouter: Upper limit of the wait time between retries: 0–60 seconds and at least '
        'as large as the initial wait time. Larger values allow longer pauses, smaller '
        'values limit the delay. Without retries, this value has no effect.'
    ),
    (
        'Ollama: Zusätzliche Wiederholungen bei wiederholbaren Dienstfehlern: 0–10. 0 '
        'bedeutet nur den ersten Versuch, 2 erlaubt bis zu drei Versuche insgesamt. Mehr '
        'Wiederholungen können vorübergehende Fehler überbrücken, erhöhen aber Laufzeit und '
        'gegebenenfalls Kosten. Unklare externe Schreibresultate werden vor einer erneuten '
        'Anlage abgeglichen.'
    ):
        (
        'Ollama: Additional retries for retryable service errors: 0–10. 0 means only the '
        'first attempt, 2 allows up to three attempts in total. More retries can bridge '
        'temporary errors, but increase runtime and possibly costs. Unclear external write '
        'results are reconciled before a new creation.'
    ),
    (
        'Ollama: Erste Wartezeit vor einem Wiederholungsversuch: 0–30 Sekunden. 0 wartet '
        'zunächst nicht; größere Werte lassen dem Dienst mehr Erholungszeit. Weitere '
        'Wartezeiten steigen bis zur längsten Wartezeit. Ohne Wiederholungen hat dieser Wert '
        'keine Wirkung.'
    ):
        (
        'Ollama: Initial wait time before a retry: 0–30 seconds. 0 means no initial wait; '
        'larger values give the service more recovery time. Subsequent wait times increase '
        'up to the longest wait time. Without retries, this value has no effect.'
    ),
    (
        'Ollama: Obergrenze der Wartezeit zwischen Wiederholungsversuchen: 0–60 Sekunden und '
        'mindestens so groß wie die erste Wartezeit. Größere Werte erlauben längere Pausen, '
        'kleinere begrenzen die Verzögerung. Ohne Wiederholungen hat dieser Wert keine '
        'Wirkung.'
    ):
        (
        'Ollama: Upper limit of the wait time between retries: 0–60 seconds and at least as '
        'large as the initial wait time. Larger values allow longer pauses, smaller values '
        'limit the delay. Without retries, this value has no effect.'
    ),
    (
        'Die Tabelle zeigt die tatsächlich verwendeten KI-Modelle, Parameter und deren '
        'Quelle. Andere Modelle können Qualität, Geschwindigkeit und Kosten verändern. '
        'Parameter und Modelle werden in prompts.yaml gepflegt; ein Start mit --ollama kann '
        'die Modellwahl ersetzen. Hier ist die Anzeige nur lesbar.'
    ):
        (
        'The table shows the AI models, parameters, and their source actually used. Other '
        'models can change quality, speed, and costs. Parameters and models are maintained '
        'in prompts.yaml; starting with --ollama can override the model selection. Here the '
        'display is read-only.'
    ),
    'Fertig': 'Done',
    'Pausieren': 'Pause',
    'verdächtiger Link': 'Suspicious link',
    'Duplikat': 'Duplicate',
    'Vergleichsläufe (Decision-Tests)': 'Comparison runs (decision tests)',
    'Empfangszeit': 'Received time',
    'Zeitüberschreitung': 'Timeout',
    'Port': 'Port',
    'Verschlüsselung': 'Encryption',
    'Ollama-Modell': 'Ollama model',
    'starttls': 'starttls',
    'plain': 'plain',
    'ollama': 'ollama',
    'outlook': 'outlook',
    'apple_reminders': 'apple_reminders',
    'Startgrenze': 'Start boundary',
    'Anzeigename': 'Display name',
    'SSL/TLS (meist Port 993)': 'SSL/TLS (usually port 993)',
    'STARTTLS (meist Port 143)': 'STARTTLS (usually port 143)',
    'Ziele': 'Targets',
    'Filter': 'Filters',
    'Benachrichtigungen': 'Notifications',
    'Titel': 'Title',
    'Vorgangsschlüssel': 'Process key',
    'Status (optional)': 'Status (optional)',
    'bedarf': 'need',
    'no_topic': 'no_topic',
    'Teilnahmeart': 'Participation type',
    'Zuständigkeit': 'Responsibility',
    'Name': 'Name',
    'Beispiele': 'Examples',
    'Ausschlüsse': 'Exclusions',
    'Geltungsbereich': 'Scope',
    'Trockenlauf': 'Dry run',
    'Texterkennung: maximale Anhanggröße (Bytes)': 'Text recognition: maximum attachment size (bytes)',
    'Maximale KI-Anfragegröße (Bytes)': 'Maximum AI request size (bytes)',
    'Ollama': 'Ollama',
    'Konsole: Mindeststufe': 'Console: minimum level',
    'Logdatei: Mindeststufe': 'Log file: minimum level',
    'Bildauswertung: längste Kante (Pixel)': 'Image analysis: longest edge (pixels)',
    'KI-Log: Mindeststufe': 'AI log: minimum level',
    'Apple Erinnerungen (iCloud)': 'Apple Reminders (iCloud)',
    'Bildauswertung': 'Image analysis',
    'Originalanhänge': 'Original attachments',
    'Betriebsart': 'Operating mode',
    'Meldungen bündeln': 'Bundle notifications',
    'topics.yaml': 'topics.yaml',
    'irrelevant_topics.yaml': 'irrelevant_topics.yaml',
    ' Ein neuer Versuch folgt automatisch.': ' A new attempt will follow automatically.',
    ' eine Klärung': ' a clarification',
    ' seit der letzten Analyse, {p0} verwertbare insgesamt.': ' since the last analysis, {p0} usable in total.',
    ' {p0} übersprungen (bereits eingereiht oder inzwischen geändert).':
        ' {p0} skipped (already queued or changed in the meantime).',
    ' · nächster Versuch: {p0}': ' · next attempt: {p0}',
    ' · seit {p0}': ' · since {p0}',
    ' · üblich {p0}': ' · usually {p0}',
    '; {p0} ältere wegen der Nutzlastgrenze nicht übertragen':
        '; {p0} older ones not transmitted due to the payload limit',
    (
        'ACHTUNG: Alle Zustandsdaten, Decision-Test-Berichte und Logs werden unwiderruflich '
        'gelöscht.\nZum Fortfahren exakt {p0} eingeben: '
    ):
        (
        'WARNING: All state data, decision test reports, and logs will be irrevocably '
        'deleted.\nTo continue, enter exactly {p0}: '
    ),
    'Aktionsentscheidung': 'Action decision',
    'Als irrelevant abgelegt; keine Aktion nötig.': 'Filed as irrelevant; no action needed.',
    'Als irrelevant eingeordnet; die Aktionsanalyse wurde ausgelassen.':
        'Classified as irrelevant; action analysis was omitted.',
    'Als relevant eingestuft.': 'Classified as relevant.',
    'Ausgelassen': 'Omitted',
    'Ausgelassen.': 'Omitted.',
    'Ausstehend': 'Pending',
    'Bisher {p0} {p1} verarbeitet': 'Processed {p0} {p1} so far',
    'Das Abfragelimit des Modellanbieters war erreicht.': "The model provider's query limit was reached.",
    'Das Ergebnis wird nicht mehr aufbewahrt.': 'The result is no longer retained.',
    'Das Modell lieferte wiederholt keine gültige Antwort.': 'The model repeatedly did not provide a valid response.',
    'Der Modellanbieter lieferte eine unbrauchbare Antwort.': 'The model provider returned an unusable response.',
    'Die Aktionsentscheidung ist fehlgeschlagen.': 'The action decision failed.',
    'Die Auswertung ist wegen eines Fehlers unvollständig.': 'The analysis is incomplete because of an error.',
    'Die Extraktion ist fehlgeschlagen.': 'Extraction failed.',
    'Die Modellantwort passte nicht zum erwarteten Format.': 'The model response did not match the expected format.',
    'Die Modellantwort war kein gültiges JSON.': 'The model response was not valid JSON.',
    'Die Verarbeitung läuft noch.': 'Processing is still running.',
    'Die Vorschläge konnten nicht gebildet werden.': 'The proposals could not be generated.',
    'Eigene Notiz: immer relevant.': 'Own note: always relevant.',
    'Eigener automatisch erzeugter Inhalt erkannt.': 'Own automatically generated content detected.',
    'Ein Dienst lehnte die Anfrage dauerhaft ab.': 'A service permanently rejected the request.',
    'Eingang und Vorfilter': 'Intake and prefilter',
    'Einmalcode: {p0} – 10 Minuten gültig. In /anmelden eingeben.':
        'One-time code: {p0} – valid for 10 minutes. Enter in /anmelden.',
    'Erfolgreiche und fehlgeschlagene Aufrufe je {p0} im gewählten Zeitraum.':
        'Successful and failed calls per {p0} in the selected time range.',
    'Erkannt: {p0} und {p1}.': 'Detected: {p0} and {p1}.',
    'Erledigt': 'Done',
    'Extraktion': 'Extraction',
    'Fällig: {p0}': 'Due: {p0}',
    (
        'Gesamtzahl der Versuche beim {p0}: 1–20, einschließlich des ersten Versuchs. 1 '
        'erlaubt keinen erneuten Versuch; 3 erlaubt bis zu drei Versuche. Höhere Werte '
        'können vorübergehende KI-Fehler auffangen, verlängern aber die Verarbeitung und '
        'können mehr KI-Aufrufe verursachen.'
    ):
        (
        'Total number of attempts for {p0}: 1–20, including the first attempt. 1 allows no '
        'retry; 3 allows up to three attempts. Higher values can absorb temporary AI errors '
        'but lengthen processing and can cause more AI calls.'
    ),
    'Geänderte Felder ({p0})': 'Changed fields ({p0})',
    'Großer Anhang: manuelle Prüfung nötig.': 'Large attachment: manual review needed.',
    'Heute {p0} {p1} verarbeitet: {p2}.': 'Processed {p0} {p1} today: {p2}.',
    'Höchstens {p0} Einträge sind erlaubt.': 'At most {p0} entries are allowed.',
    'Höchstens {p0} Zeichen sind erlaubt.': 'At most {p0} characters are allowed.',
    'Höchstens {p0}, neueste zuerst; bereits analysierte werden übersprungen.':
        'At most {p0}, newest first; already analyzed ones are skipped.',
    'Interner Fehler bei der Verarbeitung.': 'Internal error during processing.',
    'Keine Aktion erkannt.': 'No action detected.',
    'Keine Vorschläge gebildet.': 'No proposals generated.',
    'Nicht geprüft.': 'Not checked.',
    'Nicht mehr aufbewahrt': 'No longer retained',
    'Nicht nötig, weil keine Aktion erkannt wurde.': 'Not needed because no action was detected.',
    'Noch keine Vorschläge gebildet.': 'No proposals generated yet.',
    'Noch nicht extrahiert.': 'Not yet extracted.',
    'Noch nicht geprüft.': 'Not yet checked.',
    'Nur neue Entscheidungen seit der letzten Analyse ({p0})': 'Only new decisions since the last analysis ({p0})',
    'Relevanz': 'Relevance',
    'Relevanz unklar.': 'Relevance unclear.',
    'Router erwartete {expected}; {actual} {verb} extrahiert.':
        'Router expected {expected}; {actual} {verb} extracted.',
    (
        'Rückkehr vorbereitet: {p0} Eintrag/Einträge von „wird geprüft“ auf „angelegt“ '
        'umgestellt (externe ID bleibt; nichts wird erneut angelegt).'
    ):
        (
        'Return prepared: {p0} entry/entries changed from “being checked” to “created” '
        '(external ID remains; nothing is created again).'
    ),
    'Unklar: {p0} und {p1} zur Prüfung.': 'Unclear: {p0} and {p1} for review.',
    'Von dir entschieden.': 'Decided by you.',
    'Von dir selbst gesendet (eigene Notiz).': 'Sent by you yourself (own note).',
    'Vorschläge brauchen': 'Proposals need',
    'Vorschläge warten': 'Proposals waiting',
    (
        'Wartezeit vor einem erneuten Versuch beim {p0}: 1–86400 Sekunden. 60 bedeutet eine '
        'Minute, 300 fünf Minuten. Größere Werte geben dem Dienst mehr Erholungszeit und '
        'verzögern die Fortsetzung. Wenn nur ein Versuch erlaubt ist, entsteht keine '
        'Wiederholung.'
    ):
        (
        'Wait time before a retry for {p0}: 1–86400 seconds. 60 means one minute, 300 five '
        'minutes. Larger values give the service more recovery time and delay continuation. '
        'If only one attempt is allowed, no retry occurs.'
    ),
    'Weiterleitung mit eigener Notiz erkannt.': 'Forwarding with own note detected.',
    'wurde': 'was',
    'wurden': 'were',
    '{p0} ist in dieser Instanz nicht verfügbar.': '{p0} is not available in this instance.',
    '{p0} prüfen': 'Check {p0}',
    '{p0} und {p1} extrahiert.': '{p0} and {p1} extracted.',
    '{p0} von höchstens {p1}': '{p0} of at most {p1}',
    '{p0} von {p1} Vorschlägen angenommen.': '{p0} of {p1} proposals accepted.',
    '{p0} zur Übernahme ausgewählt · {p1} zum Verwerfen markiert.':
        '{p0} selected for adoption · {p1} marked for discarding.',
    '{p0} × {p1}': '{p0} × {p1}',
    '{p0}: {p1} geprüft': '{p0}: {p1} checked',
    '{text} {reason} – ohne KI-Aufruf.': '{text} {reason} – without an AI call.',
    'Übersprungen: {p0}.': 'Skipped: {p0}.',
    'Vorfilter: ': 'Prefilter: ',
    'Vorgang': 'action',
    'Vorgänge': 'actions',
    '{days} T {hours} Std.': '{days} d {hours} h',
    '{hours} Std. {minutes} Min.': '{hours} h {minutes} min',
    '{minutes} Min.': '{minutes} min',
    'Die Frage gehört zu einem geleerten Chat und wird nicht erneut gesendet.':
        'The question belongs to a cleared chat and will not be sent again.',
    'Der KI-Anbieter hat die Anfrage abgelehnt (Zugang prüfen).':
        'The AI provider rejected the request (check credentials).',
    'Der KI-Anbieter ist gerade nicht erreichbar. Bitte später erneut fragen.':
        'The AI provider is currently unreachable. Please try again later.',
    'Die KI hat keine verwendbare Antwort mit gültigen Quellen geliefert.':
        'The AI did not provide a usable answer with valid sources.',
    'Die Frage konnte nicht beantwortet werden.': 'The question could not be answered.',
    '{decision} {reason} – ohne KI-Aufruf.': '{decision} {reason} – without an AI call.',
    (
        '\n\nDieser Link funktioniert nur am PC. Fürs Telefon im selben WLAN web.lan_access: '
        'true und web.host: 0.0.0.0 setzen (oder Tailscale Serve einrichten).'
    ):
        (
        '\n\nThis link only works on the PC. For phone on same Wi-Fi set web.lan_access: true '
        'and web.host: 0.0.0.0 (or set up Tailscale Serve).'
    ),
    '\n\nNur im selben Netzwerk wie der PC erreichbar.': '\n\nOnly reachable on the same network as the PC.',
    ' (KI, Sicherheit: {p0}) – {p1}': ' (AI, Certainty: {p0}) – {p1}',
    ' (Kurs vom {p0})': ' (Exchange rate as of {p0})',
    ' (von dir festgelegt)': ' (set by you)',
    ' ({p0} von 5 Versuchen)': ' ({p0} of 5 attempts)',
    (
        ' 1–3650 bedeutet volle Tage seit der letzten Aktualisierung des abgeschlossenen '
        'Vorgangs. Kleinere Werte entfernen Inhalte früher. disabled entfernt sie beim '
        'nächsten Bereinigungslauf, unlimited bewahrt sie ohne Frist auf. Offene Vorgänge '
        'bleiben geschützt. Entfernte Inhalte lassen sich durch späteres Verlängern der '
        'Frist nicht wiederherstellen.'
    ):
        (
        ' 1–3650 means full days since the last update of the completed action. Smaller '
        'values remove content earlier. disabled removes it on the next cleanup run, '
        'unlimited keeps it without a deadline. Open items remain protected. Removed content '
        'cannot be restored by later extending the deadline.'
    ),
    ' <a href="#feld-{p0}">Feld „{p1}“</a>': ' <a href="#feld-{p0}">Field “{p1}”</a>',
    ' aria-describedby="offen-zahl"': ' aria-describedby="offen-zahl"',
    ' bis ': ' to ',
    ' id="feld-{p0}"': ' id="feld-{p0}"',
    ' · Fehler': ' · Error',
    ' · aus {p0} ({p1}': ' · from {p0} ({p1}',
    ' · fortgesetzt': ' · continued',
    ' – leer: hinterlegten verwenden': ' – empty: use stored one',
    ' – leer: hinterlegtes verwenden': ' – empty: use stored one',
    '">Übersicht aktualisieren</a></p>': '">Refresh overview</a></p>',
    '%d.%m.%Y, %H:%M Uhr': '%d.%m.%Y, %H:%M',
    '(ohne Betreff)': '(no subject)',
    '); {p0} beschädigte, doppelte oder ungeeignete Zeilen übersprungen.</p><ol>':
        '); {p0} damaged, duplicate or unsuitable lines skipped.</p><ol>',
    '+ Beispiel': '+ Example',
    '.env ist nicht beschreibbar; in Docker beschreibbar einbinden.':
        '.env is not writable; mount it writable in Docker.',
    '.env wurde inzwischen geändert; Seite neu laden.': '.env was changed in the meantime; reload page.',
    '7-Tage-Mittel': '7-day average',
    '</dd><dt>Geltungsbereich</dt><dd>': '</dd><dt>Scope</dt><dd>',
    '<button class="button primary" type="submit" disabled>Tageslimit erreicht</button>':
        '<button class="button primary" type="submit" disabled>Daily limit reached</button>',
    '<button class="button" type="submit">Nachanalyse abbrechen</button></form>':
        '<button class="button" type="submit">Cancel post-analysis</button></form>',
    (
        '<button type="button" class="button" data-copy-draft>Antworttext '
        'kopieren</button><p class="meta" data-copy-status role="status" '
        'aria-live="polite"></p>'
    ):
        (
        '<button type="button" class="button" data-copy-draft>Copy reply text</button><p '
        'class="meta" data-copy-status role="status" aria-live="polite"></p>'
    ),
    (
        '<div class="notice info learning-hint"><p><strong>Lernlauf empfohlen:</strong> '
        '{p0}</p><div class="actions"><a class="button small primary" '
        'href="/lernen/entscheidungen">Lernlauf vorbereiten</a><form method="post" '
        'action="/lernen/hinweis-ausblenden" style="display:inline;"><input type="hidden" '
        'name="csrf" value="{p1}"><button class="button small" '
        'type="submit">Ausblenden</button></form></div></div>'
    ):
        (
        '<div class="notice info learning-hint"><p><strong>Learning run '
        'recommended:</strong> {p0}</p><div class="actions"><a class="button small primary" '
        'href="/lernen/entscheidungen">Prepare learning run</a><form method="post" '
        'action="/lernen/hinweis-ausblenden" style="display:inline;"><input type="hidden" '
        'name="csrf" value="{p1}"><button class="button small" '
        'type="submit">Hide</button></form></div></div>'
    ),
    (
        '<div class="table-scroll" tabindex="0" role="region" aria-label="Durchläufe"><table '
        'class="calls-table"><thead><tr>'
    ):
        (
        '<div class="table-scroll" tabindex="0" role="region" aria-label="Runs"><table '
        'class="calls-table"><thead><tr>'
    ),
    (
        '<div class="table-scroll"><table><thead><tr><th>Schritt</th><th>Modell</th><th>Parame'
        'ter</th><th>Quelle</th></tr></thead><tbody>'
    ):
        (
        '<div class="table-scroll"><table><thead><tr><th>Stage</th><th>Model</th><th>Parameter'
        '</th><th>Source</th></tr></thead><tbody>'
    ),
    '<em class="badge warn">{p0} {p1} ausstehend</em>': '<em class="badge warn">{p0} {p1} pending</em>',
    '<h1>Benachrichtigungsprofil</h1>': '<h1>Notification profile</h1>',
    '<h1>Tagesüberblick</h1><pre>': '<h1>Daily overview</h1><pre>',
    '<h1>Zustellhistorie</h1>': '<h1>Delivery history</h1>',
    '<h2 id="kennzahlen" class="visually-hidden">Kennzahlen</h2><dl class="kpi-grid">{p0}</dl>':
        '<h2 id="kennzahlen" class="visually-hidden">Metrics</h2><dl class="kpi-grid">{p0}</dl>',
    (
        '<input type="hidden" name="selection" value="{p0}"><button class="button">Lesenden '
        'Lernlauf kostenpflichtig starten</button>'
    ):
        (
        '<input type="hidden" name="selection" value="{p0}"><button class="button">Start '
        'read-only learning run (chargeable)</button>'
    ),
    (
        '<label for="draft-preview">Antworttext</label><textarea id="draft-preview" '
        'rows="10" readonly>{p0}</textarea>'
    ):
        (
        '<label for="draft-preview">Reply text</label><textarea id="draft-preview" rows="10" '
        'readonly>{p0}</textarea>'
    ),
    (
        '<label>{p0}<input type="password" name="{p1}" maxlength="4096" '
        'autocomplete="new-password" placeholder="Leer: gespeicherten Wert behalten"></label>'
    ):
        (
        '<label>{p0}<input type="password" name="{p1}" maxlength="4096" '
        'autocomplete="new-password" placeholder="Empty: keep saved value"></label>'
    ),
    (
        '<label>{p0}<input type="text" name="verteiler" maxlength="200" required '
        'autocomplete="off" placeholder="&lt;eltern.schule.de&gt;"></label>'
    ):
        (
        '<label>{p0}<input type="text" name="verteiler" maxlength="200" required '
        'autocomplete="off" placeholder="&lt;eltern.schule.de&gt;"></label>'
    ),
    (
        '<li class="device">\n<div><strong>{p0}</strong>{p1}<br>\n<span class="meta">Zuletzt '
        'aktiv: {p2} ·\ngültig bis {p3}</span></div>\n<form method="post" '
        'action="/geraete/{p4}/abmelden"{p5}>\n<input type="hidden" name="csrf" '
        'value="{p6}">\n<button class="button danger small" '
        'type="submit">Abmelden</button>\n</form>\n</li>'
    ):
        (
        '<li class="device">\n<div><strong>{p0}</strong>{p1}<br>\n<span class="meta">Last '
        'active: {p2} ·\nvalid until {p3}</span></div>\n<form method="post" '
        'action="/geraete/{p4}/abmelden"{p5}>\n<input type="hidden" name="csrf" '
        'value="{p6}">\n<button class="button danger small" type="submit">Sign '
        'out</button>\n</form>\n</li>'
    ),
    '<li class="diff-added"><span class="diff-mark">+ neu:</span> {p0}</li>':
        '<li class="diff-added"><span class="diff-mark">+ new:</span> {p0}</li>',
    '<li>Keine Vorschläge.</li>': '<li>No proposals.</li>',
    '<p class="meta stage-links">Langsamste Durchläufe: ': '<p class="meta stage-links">Slowest runs: ',
    '<p class="meta">Quellen</p><ul class="help-sources">{p0}</ul>':
        '<p class="meta">Sources</p><ul class="help-sources">{p0}</ul>',
    '<p class="notice notice-{p0} status-verdict" role="alert"><strong>Handlungsbedarf:</strong> ':
        '<p class="notice notice-{p0} status-verdict" role="alert"><strong>Action required:</strong> ',
    '<p>Geltungsbereich: {p0}</p>': '<p>Scope: {p0}</p>',
    '<p>Globale Sperren: ': '<p>Global locks: ',
    (
        '<progress class="run-progress" max="{p0}" value="{p1}" aria-label="Fortschritt des '
        'Durchlaufs">{p2} von {p3}</progress>'
    ):
        '<progress class="run-progress" max="{p0}" value="{p1}" aria-label="Run progress">{p2} of {p3}</progress>',
    (
        '<section class="card narrow">\n<h1>{p0}</h1>\n{p1}\n<p><a class="button" href="/">Zur '
        'Übersicht</a></p>\n</section>'
    ):
        (
        '<section class="card narrow">\n<h1>{p0}</h1>\n{p1}\n<p><a class="button" href="/">To '
        'the overview</a></p>\n</section>'
    ),
    '<section class="card"><h2>Zusammenfassung</h2><p>{p0}</p>': '<section class="card"><h2>Summary</h2><p>{p0}</p>',
    '<section class="settings-section"><h2>Seiten</h2><ul class="search-pages">{p0}</ul></section>':
        '<section class="settings-section"><h2>Pages</h2><ul class="search-pages">{p0}</ul></section>',
    (
        '<select id="rule-{p0}-{p1}" name="{p2}-{p3}"><option '
        'value="true"{p4}>Ja</option><option value="false"{p5}>Nein</option></select>'
    ):
        (
        '<select id="rule-{p0}-{p1}" name="{p2}-{p3}"><option '
        'value="true"{p4}>Yes</option><option value="false"{p5}>No</option></select>'
    ),
    '<span class="badge danger">Fehler</span>': '<span class="badge danger">Error</span>',
    '<span class="badge warn">Fehler</span> <span class="meta">{p0}</span>':
        '<span class="badge warn">Error</span> <span class="meta">{p0}</span>',
    (
        '<table class="compare-table"><caption>{p0}</caption><thead><tr><th '
        'scope="col">Feld</th><th scope="col">Bisher</th><th '
        'scope="col">Neu</th></tr></thead><tbody>'
    ):
        (
        '<table class="compare-table"><caption>{p0}</caption><thead><tr><th '
        'scope="col">Field</th><th scope="col">Previous</th><th '
        'scope="col">New</th></tr></thead><tbody>'
    ),
    (
        '<text class="chart-legend" {p0} x="{p1}" y="{p2}" text-anchor="end"><tspan '
        'class="chart-ok-text" fill="{p3}">● erfolgreich</tspan><tspan '
        'class="chart-failed-text" fill="{p4}" dx="12">× fehlgeschlagen</tspan><tspan '
        'class="chart-trend-text" fill="{p5}" dx="12">— Median je {p6}</tspan></text>'
    ):
        (
        '<text class="chart-legend" {p0} x="{p1}" y="{p2}" text-anchor="end"><tspan '
        'class="chart-ok-text" fill="{p3}">● successful</tspan><tspan '
        'class="chart-failed-text" fill="{p4}" dx="12">× failed</tspan><tspan '
        'class="chart-trend-text" fill="{p5}" dx="12">— Median per {p6}</tspan></text>'
    ),
    '<th>Grund</th><th>Anzahl</th><th>Anteil</th>': '<th>Reason</th><th>Count</th><th>Share</th>',
    (
        '<th>Woche</th><th>Entschieden</th><th>Angenommen</th><th>Verworfen</th><th>Wieder '
        'entfernt</th><th>Annahmequote</th>'
    ):
        (
        '<th>Week</th><th>Decided</th><th>Accepted</th><th>Dismissed</th><th>Removed '
        'again</th><th>Acceptance rate</th>'
    ),
    '?aktiviert=1': '?aktiviert=1',
    '?vorhanden=1': '?vorhanden=1',
    '?zurueck=fehlerliste': '?zurueck=fehlerliste',
    'Abonnement abgelaufen – neu aktivieren.': 'Subscription expired – reactivate.',
    'Absagen': 'Cancellations',
    'Aktivieren': 'Activate',
    'Alle Komponenten und Handlungsempfehlungen': 'All components and recommended actions',
    'Alle bisherigen verwertbaren Entscheidungen ({p0})': 'All previous usable decisions ({p0})',
    'Anbieter': 'Provider',
    'Angemeldete Browser verwalten': 'Manage signed-in browsers',
    'Angenommen': 'Accepted',
    'Anhänge und Vorschauen': 'Attachments and previews',
    'Anteil': 'Share',
    'Antwort': 'Reply',
    'Aufruf': 'Call',
    'Aufrufdauer': 'Call duration',
    'Aufrufe': 'Calls',
    'Aufrufe (einzelne Versuche)': 'Calls (individual attempts)',
    'Aufrufe mit Kostenangabe anzeigen': 'Show calls with cost information',
    'Aus Entscheidungen lernen': 'Learn from decisions',
    'Aus dem Namen vorgeschlagen; vor dem Speichern änderbar.': 'Suggested from the name; editable before saving.',
    'Auswahl bereits verwendet oder Warteschlange voll; Seite neu öffnen.':
        'Selection already used or queue full; reopen page.',
    'Auswahl ungültig oder inzwischen geändert.': 'Selection invalid or changed in the meantime.',
    'Auswerten': 'Evaluate',
    'Auswählen': 'Select',
    'Bedeutung der unvollständigen Erfassung anzeigen': 'Show meaning of incomplete capture',
    'Beenden': 'Quit',
    'Benachrichtigungsprofil': 'Notification profile',
    'Benutzername (leer: vorhandenen verwenden)': 'Username (empty: use existing)',
    'Bereits anders eingereicht oder Warteschlange voll.': 'Already submitted differently or queue full.',
    'Bericht nicht vorhanden': 'Report not available',
    'Bestand beschädigt oder inzwischen geändert; Abgleich blockiert.':
        'Inventory damaged or changed in the meantime; review blocked.',
    'Betroffener Schritt': 'Affected stage',
    'Bewertet': 'Rated',
    'Bilderkennung': 'Image recognition',
    'Bis': 'To',
    'Bitte eine Beginnzeit angeben.': 'Please specify a start time.',
    'Bitte mindestens {p0} Zeichen eingeben.': 'Please enter at least {p0} characters.',
    'Bitte prüfen und bei Bedarf bearbeiten.': 'Please check and edit if necessary.',
    'Cloudaufruf ohne Kostenangabe': 'Cloud call without cost information',
    'Cloudaufrufe ohne Kostenangabe': 'Cloud calls without cost information',
    'Cloudkosten in Euro': 'Cloud costs in euros',
    'Das Formular ist unvollständig. Bitte die Seite neu laden.': 'The form is incomplete. Please reload the page.',
    'Das Formular ist unvollständig. Bitte neu laden.': 'The form is incomplete. Please reload.',
    'Das Öffnen dieser Seite startet keine Analyse.</p>': 'Opening this page does not start an analysis.</p>',
    'Datei oder Befehl geändert; bitte neu laden.': 'File or command changed; please reload.',
    'Datenquelle': 'Data source',
    'Datum früherer Läufe nicht verfügbar.': 'Date of previous runs not available.',
    'Datum offen': 'Date open',
    'Dauer je Aufruf': 'Duration per call',
    'Dauer je Aufruf (Mittel / Median / 95 %)': 'Duration per call (mean / median / 95%)',
    'Dauer {p0} zum genauen Zeitpunkt auf logarithmischer Achse mit dem Median je {p1}.':
        'Duration {p0} at the exact time on a logarithmic axis with the median per {p1}.',
    'Dauerannahme übernehmen': 'Apply duration assumption',
    'Deaktivieren': 'Deactivate',
    'Deaktiviert': 'Deactivated',
    'Der Anbieter hat keine Nutzungsdaten gemeldet; die Kosten sind unbekannt, nicht null.':
        'The provider has not reported usage data; the costs are unknown, not zero.',
    'Der Antworttext muss 1 bis 8000 Zeichen lang sein.': 'The reply text must be 1 to 8000 characters long.',
    'Diagnose: Zugriffe je Dienst lesend prüfen, mit Selbsttest für alles':
        'Diagnostics: Check access per service read-only, with self-test for everything',
    'Die Frage ist unvollständig.': 'The question is incomplete.',
    'Die KI-Antwort war unbrauchbar. Bitte selbst entscheiden.':
        'The AI response was unusable. Please decide yourself.',
    'Die Ordnerliste ist gerade nicht erreichbar. Bitte erneut versuchen.':
        'The folder list is currently unavailable. Please try again.',
    'Die Sammelaktion ist unvollständig oder ungültig.': 'The bulk action is incomplete or invalid.',
    'Die gemeldeten Kosten in US-Dollar, umgerechnet mit dem eingestellten Kurs.':
        'The reported costs in US dollars, converted using the configured rate.',
    'Die Übernahme wurde abgelehnt.': 'The application was rejected.',
    'Dienst kontrolliert anhalten': 'Stop service in a controlled manner',
    'Dieser Bericht ist nicht (mehr) vorhanden.': 'This report is not (or no longer) available.',
    'Dieser Name wird von der Konfiguration nicht verwendet.': 'This name is not used by the configuration.',
    'Doch relevant': 'Relevant after all',
    'Duplikat vorab abgeglichen': 'Duplicate pre-matched',
    'Duplikate vorab abgeglichen': 'Duplicates pre-matched',
    'Durchlauf': 'Run',
    'Eigener Wert': 'Custom value',
    'Eingabe': 'Input',
    'Elternbriefe': 'Parent letters',
    'Elternbriefe abrufen': 'Fetch parent letters',
    'Empfangszeit unbekannt': 'Received time unknown',
    'Deine persönlichen Werte. Sie werden nach dem Prüfen ausdrücklich gespeichert.':
        'Your personal values. They are saved explicitly after the review.',
    '<h1>Bitte kurz warten</h1>': '<h1>Please wait a moment</h1>',
    'Bitte kurz warten': 'Please wait a moment',
    'erreichbar': 'reachable',
    'nicht eingerichtet': 'not set up',
    'eingeschränkt erreichbar': 'partly reachable',
    'Später erneut prüfen.': 'Check again later.',
    'vorübergehend nicht erreichbar': 'temporarily unreachable',
    'Adresse, Ordner oder Ziel der Verbindung prüfen.': 'Check the address, folders or target of the connection.',
    'Eigene Verbindungen prüfen': 'Check own connections',
    'Die Verbindungen wurden gerade geprüft. In einigen Sekunden erneut versuchen.':
        'The connections were just checked. Try again in a few seconds.',
    'Eine Prüfung läuft bereits. In einigen Sekunden erneut versuchen.':
        'A check is already running. Try again in a few seconds.',
    'Beispielzeitraum': 'Example period',
    'Ereignisse': 'Events',
    'Erste Auswertungen nach den ersten Entscheidungen.': 'Initial statistics after the first decisions.',
    (
        'Erste Wartezeit vor einem Wiederholungsversuch: 0–30 Sekunden. 0 wartet zunächst '
        'nicht; größere Werte lassen dem Dienst mehr Erholungszeit. Weitere Wartezeiten '
        'steigen bis zur längsten Wartezeit. Ohne Wiederholungen hat dieser Wert keine '
        'Wirkung.'
    ):
        (
        'Initial wait time before a retry: 0–30 seconds. 0 does not wait initially; larger '
        'values give the service more recovery time. Further wait times increase up to the '
        'longest wait time. Without retries, this value has no effect.'
    ),
    'Fehler': 'Error',
    'Fehler aufgetreten': 'Error occurred',
    'Fehler beim letzten Verbindungsversuch': 'Error on last connection attempt',
    'Fehlgeschlagene Aufrufe': 'Failed calls',
    'Fehlgeschlagene Versuche, nach Ursache gezählt.': 'Failed attempts, counted by cause.',
    'Fensterstand veraltet oder ungültig.': 'Window state outdated or invalid.',
    'Filtern': 'Filter',
    'Gemeldete Cloudkosten': 'Reported cloud costs',
    'Gemeldete Cloudkosten je {p0}': 'Reported cloud costs per {p0}',
    'Gemeldete Kosten je Modell': 'Reported costs per model',
    'Geprüft – alles in Ordnung': 'Checked – all good',
    'Geprüft – mit Hinweisen': 'Checked – with notes',
    'Gerundete Anteile ergeben nicht immer genau 100 %.': 'Rounded shares do not always add up to exactly 100 %.',
    'Geschätzte Stromkosten Ollama': 'Estimated electricity costs Ollama',
    'Gesendete Benachrichtigungen': 'Sent notifications',
    'Gespeicherten Befund wiederherstellen': 'Restore saved finding',
    'Gilt global': 'Applies globally',
    'Heute noch keine Vorgänge abgeschlossen.': 'No actions completed today yet.',
    'Hier ausschließen': 'Exclude here',
    'Hinweis': 'Note',
    'Idempotenzschlüssel bereits verwendet.': 'Idempotency key already used.',
    (
        'In prompts.yaml fehlt der Schritt decision_rule_learning. Den Block aus dem '
        'mitgelieferten Beispiel übernehmen und die Konfiguration neu laden.'
    ):
        (
        'The stage decision_rule_learning is missing in prompts.yaml. Take the block from '
        'the supplied example and reload the configuration.'
    ),
    'Inhalte': 'Content',
    'Inhalte und Benachrichtigungen': 'Content and notifications',
    'Jeder Versuch zählt einzeln, auch Wiederholungen.': 'Each attempt counts individually, including retries.',
    'KI-Aufrufe': 'AI calls',
    'KI-Aufrufe je {p0}': 'AI calls per {p0}',
    'Kein Textauszug.': 'No text excerpt.',
    'Keine': 'None',
    'Keine Angabe': 'Not specified',
    'Keine Begründung mehr verfügbar': 'No reason available anymore',
    'Konfiguration neu einlesen': 'Reload configuration',
    'Konfiguration nicht verfügbar.': 'Configuration unavailable.',
    'Konten und Verbindungen': 'Accounts and connections',
    'Konto nicht aktiviert. ': 'Account not activated. ',
    'Lernlauf derzeit nicht verfügbar.': 'Learning run currently unavailable.',
    'Lesend prüfen: einzelne Dienste oder alles auf einmal':
        'Check read-only: individual services or everything at once',
    'Lesender Selbsttest': 'Read-only self-test',
    'Letzter Lauf: ': 'Last run: ',
    'Letzter Versuch': 'Last attempt',
    'Lokale Kopplung nicht autorisiert.': 'Local pairing not authorized.',
    'Längste Aufrufe anzeigen': 'Show longest calls',
    'Modell': 'Model',
    'Modell / Anbieter': 'Model / Provider',
    'Modellaufrufe': 'Model calls',
    'Modelle': 'Models',
    'Möglicherweise dasselbe': 'Possibly the same',
    'Neuer Wert': 'New value',
    'Neues Profil vormerken': 'Register new profile',
    'Nicht erforderlich (irrelevant).': 'Not required (irrelevant).',
    'Nicht relevant': 'Not relevant',
    'Nicht übernehmen': 'Do not take',
    'Noch kein Lernlauf gestartet.': 'No learning run started yet.',
    'Noch kein Lernlauf.': 'No learning run yet.',
    'Noch kein Tagesüberblick verfügbar.': 'No daily overview available yet.',
    'Noch keine Analyse.': 'No analysis yet.',
    'Noch keine entschiedenen Vorschläge.': 'No decided proposals yet.',
    'Noch nicht bewertet.': 'Not yet evaluated.',
    'Noch nicht geprüft': 'Not yet checked',
    'Nur offene Vorschläge sind bearbeitbar.': 'Only open proposals are editable.',
    'Nächste Seite': 'Next page',
    (
        'Obergrenze der Wartezeit zwischen Wiederholungsversuchen: 0–60 Sekunden und '
        'mindestens so groß wie die erste Wartezeit. Größere Werte erlauben längere Pausen, '
        'kleinere begrenzen die Verzögerung. Ohne Wiederholungen hat dieser Wert keine '
        'Wirkung.'
    ):
        (
        'Upper limit of the wait time between retries: 0–60 seconds and at least as large as '
        'the first wait time. Larger values allow longer pauses, smaller ones limit the '
        'delay. Without retries, this value has no effect.'
    ),
    'Ohne Betreff': 'No subject',
    'Ohne Frist': 'No deadline',
    'Ollama-Aufrufe und Berechnung anzeigen': 'Show Ollama calls and calculation',
    'Ollama-Modell (nur für lokalen Betrieb)': 'Ollama model (local operation only)',
    'Ordner (kommagetrennt, der erste ist der Posteingang)': 'Folders (comma-separated, the first is the Inbox)',
    'Passwörter und API-Schlüssel': 'Passwords and API keys',
    'Passwörter und API-Schlüssel hinterlegen; angezeigt wird nur hinterlegt oder fehlt':
        'Store passwords and API keys; only stored or missing is displayed',
    'Preisobergrenze USD je Million Tokens': 'Price cap USD per million tokens',
    'Profil entfernen': 'Remove profile',
    'Präsenz': 'Presence',
    'Prüfen': 'Check',
    'Prüfstand nicht lesbar. Bitte Eingaben erneut prüfen.': 'Test bench unreadable. Please check inputs again.',
    'Prüfung fehlgeschlagen': 'Check failed',
    'Quellordner (kommagetrennt)': 'Source folders (comma-separated)',
    'Regellernen derzeit nicht verfügbar.': 'Rule learning currently unavailable.',
    'Regeln nicht gespeichert: {p0}': 'Rules not saved: {p0}',
    'Rückfrage': 'Follow-up question',
    'Schreiben unterbrochen; Übernahme nach Prüfung abschließen.': 'Writing interrupted; complete take after check.',
    'Schritt „{p0}“': 'Stage “{p0}”',
    'Selbsttest': 'Self-test',
    'Serie nicht vorhanden.': 'Series not present.',
    'Serienauswahl nicht vorhanden.': 'Series selection not present.',
    'Speichern': 'Save',
    'Speichern und starten': 'Save and start',
    'Speichern und weiter': 'Save and continue',
    'Speicherung im Testmodus simuliert.': 'Saving simulated in test mode.',
    'Status neuer Seiten': 'Status of new pages',
    'Stunde': 'Hour',
    'Suche': 'Search',
    'Suchen in': 'Search in',
    'Summe': 'Sum',
    'Summe aller Versuche; keine Durchlaufzeit.': 'Sum of all attempts; no throughput time.',
    'Summe der gemeldeten Kosten in US-Dollar je Modell, größtes zuerst.':
        'Sum of reported costs in US dollars per model, largest first.',
    'Summierte Aufrufdauer': 'Summed call duration',
    'Summierte Dauer der KI-Aufrufe, größter Anteil zuerst; parallele Aufrufe werden addiert.':
        'Summed duration of AI calls, largest share first; parallel calls are added.',
    'Summierte Dauer der Teile der Aufbereitung, größter zuerst.':
        'Summed duration of the preparation parts, largest first.',
    'Synthetischen LLM-Test starten (kann Kosten verursachen)': 'Start synthetic LLM test (may incur costs)',
    'TT.MM.JJJJ': 'DD.MM.YYYY',
    'Tag': 'Day',
    'Tatsächliche Dauer jedes Schritts von der Aufbereitung bis zum Abschluss, größter Anteil zuerst.':
        'Actual duration of each stage from preparation to completion, largest share first.',
    'Tokens (Eingabe / Ausgabe)': 'Tokens (input / output)',
    'Umrechnung und Aufrufe anzeigen': 'Show conversion and calls',
    'Ungültige Auswertungsfilter.': 'Invalid Statistics filters.',
    'Ungültige Eingaben; bitte prüfen.': 'Invalid inputs; please check.',
    'Ungültige Serienaktion.': 'Invalid series action.',
    'Ungültige Suche oder Filter.': 'Invalid search or filters.',
    'Ungültige Zeitangabe.': 'Invalid time specification.',
    'Ungültige Zielwahl.': 'Invalid target selection.',
    'Ungültiger Abgleichbefehl oder Versionsstand.': 'Invalid review command or version state.',
    'Ungültiger Prüfschritt.': 'Invalid check step.',
    'Ungültiges oder veraltetes Formular.': 'Invalid or outdated form.',
    'Unklar': 'Unclear',
    'Verarbeitung': 'Processing',
    (
        'Verbindung oder Speichern fehlgeschlagen. Konto nicht vollständig aktiviert; '
        'gespeicherten Stand prüfen und erneut versuchen.'
    ):
        'Connection or saving failed. Account not fully activated; check saved state and try again.',
    'Verbindung prüfen und Konto aktivieren': 'Check connection and activate account',
    'Verbindungen Schritt für Schritt einrichten': 'Set up connections step by step',
    'Version nicht mehr vorhanden.': 'Version no longer available.',
    'Version {p0} · Ziel: {p1}': 'Version {p0} · Target: {p1}',
    'Verteilung der Aufrufdauer anzeigen': 'Show distribution of call duration',
    'Verteilung der Dauer einzelner Versuche, längste zuerst.':
        'Distribution of duration of individual attempts, longest first.',
    'Videokonferenz': 'Video conference',
    'Vom Anbieter abgelehnt – neu aktivieren.': 'Rejected by provider – reactivate.',
    'Vom Anbieter gemeldete Kosten in US-Dollar je {p0}; Aufrufe ohne Angabe fehlen.':
        'Provider-reported costs in US dollars per {p0}; calls without a field are missing.',
    'Vom Anbieter gemeldete Kosten, teuerste Aufrufe zuerst.': 'Provider-reported costs, most expensive calls first.',
    'Vorherige Seite': 'Previous page',
    'Vorschläge verworfen': 'Proposals discarded',
    'Vorschlägen': 'Proposals',
    'Wartezeit': 'Wait time',
    'Wartezeit auf Entscheidungen (Median)': 'Wait time for decisions (median)',
    'Weitere': 'More',
    'Weitere KI-Aufrufe: {p0}': 'More AI calls: {p0}',
    'Wert leer, zu lang oder mit Steuerzeichen.': 'Value empty, too long or contains control characters.',
    'Wieder aufnehmen': 'Resume',
    'Wiederholung': 'Retry',
    'Wird an der nächsten sicheren Stelle übernommen.': 'Will be applied at the next safe point.',
    'Zeit je Verarbeitungsschritt': 'Time per processing stage',
    'Zeit nicht angegeben': 'Time not specified',
    'Zeitraum: {p0} {p1}': 'Time range: {p0} {p1}',
    'Zu viele Kopplungsversuche.': 'Too many pairing attempts.',
    'Zugang speichern': 'Save credential',
    'Zuletzt an den Anbieter übergeben': 'Last submitted to provider',
    'Zur Lernübersicht': 'To learning overview',
    'Zurück zu Lernen': 'Back to Learning',
    'Zurück zu Vorschläge': 'Back to Proposals',
    'Zurück zur Auswertung': 'Back to Statistics',
    'Zurücksetzen auf global': 'Reset to global',
    'Zusagen': 'Acceptances',
    'Zustellhistorie': 'Delivery history',
    (
        'Zusätzliche Wiederholungen bei wiederholbaren Dienstfehlern: 0–10. 0 bedeutet nur '
        'den ersten Versuch, 2 erlaubt bis zu drei Versuche insgesamt. Mehr Wiederholungen '
        'können vorübergehende Fehler überbrücken, erhöhen aber Laufzeit und gegebenenfalls '
        'Kosten. Unklare externe Schreibresultate werden vor einer erneuten Anlage '
        'abgeglichen.'
    ):
        (
        'Additional retries for retryable service errors: 0–10. 0 means only the first '
        'attempt, 2 allows up to three attempts in total. More retries can bridge temporary '
        'errors but increase runtime and possibly costs. Unclear external write results are '
        'reviewed before a new creation.'
    ),
    'abgesagt': 'cancelled',
    'abruf': 'fetch',
    'abrufen': 'fetch',
    'aktiv': 'active',
    'aktivieren-': 'activate-',
    'antwort': 'reply',
    'antworten': 'replies',
    'außerhalb des Zeitraums': 'outside the time range',
    'beim nächsten Start': 'on next start',
    'benachrichtigung': 'notification',
    'benachrichtigungen': 'notifications',
    'bis': 'to',
    'daten': 'data',
    'davon KI': 'of which AI',
    'davon fehlgeschlagen': 'of which failed',
    'deaktiviert': 'disabled',
    'erstem erfassten Tag': 'first recorded day',
    'erster erfasster Stunde': 'first recorded hour',
    'fehlerliste': 'error list',
    'fehlgeschlagene Aufrufe': 'failed calls',
    'fehlgeschlagenen Aufruf': 'failed call',
    'fehlt': 'missing',
    'frist': 'deadline',
    'gemessen': 'measured',
    'gespeichert – wird an der nächsten sicheren Stelle übernommen': 'saved – will be applied at the next safe point',
    'geändert': 'changed',
    'hinterlegt': 'stored',
    'hinweis': 'note',
    'hinzufügen, prüfen und anpassen': 'add, review and adjust',
    'jedes KI-Aufrufs': 'each AI call',
    'keine': 'none',
    'konto': 'account',
    'korrigiert': 'corrected',
    'lernbestand': 'learning data',
    'lernen': 'learning',
    'lernlauf': 'learning run',
    'lokal, nicht gemessen': 'local, not measured',
    'modell': 'model',
    'nein': 'no',
    'neu': 'new',
    'neu starten': 'restart',
    'neue verwertbare Entscheidung': 'new usable decision',
    'neue verwertbare Entscheidungen': 'new usable decisions',
    'nicht angemeldet': 'not signed in',
    'nicht gesetzt': 'not set',
    'nicht verwendet': 'not used',
    'noch keine': 'none yet',
    'page:beenden': 'page:beenden',
    'page:benachrichtigungsprofil': 'page:benachrichtigungsprofil',
    'page:diagnose': 'page:diagnose',
    'page:lernen': 'page:lernen',
    'page:lernlauf': 'page:lernlauf',
    'page:neu-laden': 'page:neu-laden',
    'page:regellernen': 'page:regellernen',
    'page:selbsttest': 'page:selbsttest',
    'page:zustellhistorie': 'page:zustellhistorie',
    'regellernen': 'rule learning',
    'ruhezeit': 'quiet hours',
    'sofort nach dem Speichern': 'immediately after saving',
    'suche-hinweis': 'search hint',
    'und Abonnements nicht steuerbar. Auf iOS zuerst zum Home-Bildschirm hinzufügen.</p>':
        'and subscriptions cannot be controlled. On iOS, first add to Home Screen.</p>',
    'unsicher': 'uncertain',
    'von Hand ergänzt': 'manually added',
    'vorhanden': 'available',
    'wartezeit': 'wait time',
    '{p0} % Annahmequote': '{p0}% acceptance rate',
    '{p0} angefordert': '{p0} requested',
    '{p0} eingerichtet · ': '{p0} set up · ',
    '{p0} von {p1} Aufrufen dargestellt': '{p0} of {p1} calls displayed',
    '{p0} {p1} anzeigen': 'Show {p0} {p1}',
    '{p0} {p1} · Seite {p2} von {p3}': '{p0} {p1} · Page {p2} of {p3}',
    '{p0} · Seite {p1} von {p2}': '{p0} · Page {p1} of {p2}',
    '{p0} · Versuche: {p1} · {p2}</li>': '{p0} · Attempts: {p1} · {p2}</li>',
    '{p0}, zuletzt am {p1}.': '{p0}, last on {p1}.',
    '{p0}. Bitte die Seite neu laden.': '{p0}. Please reload the page.',
    '{p0}/(?P<step>entfernen|enable|disable)': '{p0}/(?P<step>entfernen|enable|disable)',
    '{p0}/verteiler/(?P<step>hinzufuegen|entfernen)': '{p0}/verteiler/(?P<step>hinzufuegen|entfernen)',
    'Änderung ausdrücklich speichern': 'Explicitly save change',
    'Änderungen': 'Changes',
    'Übersicht': 'Overview',
    '– bitte wählen –': '– please select –',
    '– ohne Status –': '– without Status –',
    '− Beispiel': '− Example',
    '🗑️ Verworfen': '🗑️ Dismissed',
    'von': 'from',
    'FEHLER: {error}': 'ERROR: {error}',
    'FATALER FEHLER: {error}': 'FATAL ERROR: {error}',
    'FEHLER': 'ERROR',
    'Demo nicht gestartet: {reason}': 'Demo not started: {reason}',
    'Authentifizierungscode: {code} – 10 Minuten gültig, einmal verwendbar.':
        'Authentication code: {code} – valid for 10 minutes, single use.',
    'Die Demo-Markierung {marker} ist nicht lesbar.': 'The demo marker {marker} cannot be read.',
    'Die Demo-Markierung {marker} gehört zu keiner bekannten Demo-Version.':
        'The demo marker {marker} does not belong to a known demo version.',
    'Ereignis': 'Event',
    'Gesamter Zeitraum': 'Entire period',
    'Stabile Nummer': 'Stable number',
    '- bisher: {link}': '- before: {link}',
    '- neu: {link}': '- new: {link}',
    'Apple Erinnerungen': 'Apple Reminders',
    'Neue Elternbriefe werden derzeit nicht abgerufen.': 'New parent letters are not being retrieved at the moment.',
    'Verbindung prüfen': 'Check connection',
    'Verbindungsprobleme': 'Connection problems',
    'Zugriff verweigert – eine nötige Berechtigung fehlt.': 'Access denied – a required permission is missing.',
    'Zuletzt fehlgeschlagen: {when}.': 'Last failed: {when}.',
    'Die Anfrage war unvollständig. Bitte erneut versuchen.': 'The request was incomplete. Please try again.',
    (
        'Die Verbindung wurde inzwischen geändert oder ist abgelaufen. Bitte erneut starten; '
        'die bisherige Verbindung bleibt unverändert.'
    ):
        (
        'The connection has changed or expired in the meantime. Please start again; the '
        'previous connection stays unchanged.'
    ),
    'Verbindung übernehmen': 'Adopt connection',
    'Beim Anbieter anmelden': 'Sign in with provider',
    'Automatisch erkennen': 'Detect automatically',
    'Anderer Anbieter / Manuell': 'Other provider / Manual',
    'Anleitung des Anbieters': 'Provider instructions',
    '<p role="status">✓ Zielsystem geprüft: {summary}</p>': '<p role="status">✓ Target system checked: {summary}</p>',
    '<p>Erkannter Anbieter: <strong>{label}</strong> ({host}:{port}).</p>':
        '<p>Detected provider: <strong>{label}</strong> ({host}:{port}).</p>',
    'Beruf & Projekte': 'Work & Projects',
    'Die Anfrage war unvollständig oder veraltet. Bitte erneut versuchen.':
        'The request was incomplete or outdated. Please try again.',
    'Die Ziele konnten nicht gelesen werden oder der Vorgang ist abgelaufen.':
        'The targets could not be read or the operation has expired.',
    'Onboarding': 'Onboarding',
    'Onboarding überspringen': 'Skip onboarding',
    'Onboarding-Schritt nicht möglich': 'Onboarding step not possible',
    'Onboarding-Stand wurde inzwischen geändert.': 'Onboarding state has changed meanwhile.',
    'Privat & Familie': 'Personal & Family',
    'Produktiven Betrieb aktivieren': 'Activate production mode',
    'Schritt 2: Zielsystem verbinden': 'Step 2: Connect target system',
    'Verein & Ehrenamt': 'Club & Volunteering',
    'Weiter zum Anbieter': 'Continue to provider',
    'Ziel auswählen und übernehmen': 'Select and adopt target',
    'Zielprüfung fehlgeschlagen. Zuerst Schritt 1 abschließen.': 'Target check failed. Complete step 1 first.',
    'Zielsystem prüfen und weiter': 'Check target system and continue',
    'Zielverbindung nicht möglich': 'Target connection not possible',
    'Zielverbindung prüfen': 'Check target connection',
    'Zielverbindung übernehmen': 'Adopt target connection',
    'Anhang „{p0}“': 'Attachment “{p0}”',
    'Anhänge': 'Attachments',
    'Anmelden': 'Sign in',
    'Ausschließen': 'Exclude',
    'Bitte später erneut versuchen': 'Please try again later',
    'Code nicht gesendet': 'Code not sent',
    'Decision-Modell: typisierte Aktionsart und Kandidatenzahlen.':
        'Decision model: typed action kind and candidate counts.',
    'Die Auswertung brach mit einem Fehler ab; ihr Ergebnis ist unvollständig.':
        'Analysis stopped with an error; its result is incomplete.',
    'Ein Anhang konnte nicht gelesen werden.': 'An attachment could not be read.',
    'Filteränderung': 'Filter change',
    'Filteränderung vormerken': 'Stage filter change',
    'Gespeicherter Verarbeitungsfehler': 'Stored processing error',
    'Lokalen Code anfordern': 'Request local code',
    'Mindestens 12 Zeichen verwenden und bei einem Versionskonflikt die Seite neu laden.':
        'Use at least 12 characters and reload the page in case of a version conflict.',
    'Profiländerung vormerken': 'Stage profile change',
    'Prüfhinweise': 'Review hints',
    'Router und Extraktion': 'Router and extraction',
    'Zeit nicht mehr gespeichert': 'Time no longer stored',
    'Zusammenfassung: {p0}': 'Summary: {p0}',
    'sofort': 'immediate',
    '{p0} Anhänge wurden wegen der Grenze nicht gelesen.': '{p0} attachments were not read due to the limit.',
    'Änderungsliste': 'Change list',
    'Jev (Relevanz)': 'Jev (relevance)',
    'OpenRouter API-Schlüssel': 'OpenRouter API key',
    'Zielsystem lesend geprüft': 'Target system checked read-only',
    'Frist: Freitag · Simuliert': 'Deadline: Friday · Simulated',
    'Erinnerung': 'Reminder',
    'Erinnerung: keine': 'Reminder: none',
    'Erinnerung: zum Beginn': 'Reminder: at start',
    'Erinnerung: 1 Minute vor Beginn': 'Reminder: 1 minute before start',
    'Erinnerung: {minutes} Minuten vor Beginn': 'Reminder: {minutes} minutes before start',
    'Minuten vor Beginn': 'Minutes before start',
    'Aktionsergebnisse melden über': 'Report action results via',
    'Betriebsprobleme melden über': 'Report operating problems via',
    'Entscheidungen melden über': 'Report decisions via',
    'Keinen Kanal': 'No channel',
    'OpenRouter-API-Schlüssel': 'OpenRouter API key',
    'Tagesüberblick senden über': 'Send daily overview via',
    'Zustellhistorie aufbewahren (Tage)': 'Keep delivery history (days)',
    'Zustellung: erste Wartezeit (Sekunden)': 'Delivery: first wait (seconds)',
    'Zustellung: höchstens Versuche': 'Delivery: maximum attempts',
    'Zustellung: höchstens wartende Meldungen': 'Delivery: maximum pending messages',
    'Zustellung: längste Wartezeit (Sekunden)': 'Delivery: longest wait (seconds)',
    ' Änderungen': ' changes',
    '1 Änderung': '1 change',
    '<h1>Keine Änderung</h1>': '<h1>No change</h1>',
    '<h1>Nicht übernommen</h1>': '<h1>Not applied</h1>',
    '<h1>Änderungen prüfen</h1><p>{p0} Änderung wird übernommen.</p>':
        '<h1>Review changes</h1><p>{p0} change will be applied.</p>',
    '<h1>Änderungen prüfen</h1><p>{p0} Änderungen werden gemeinsam übernommen.</p>':
        '<h1>Review changes</h1><p>{p0} changes will be applied together.</p>',
    'Abbrechen und zurück': 'Cancel and go back',
    'Alle Werte entsprechen dem gespeicherten Stand.': 'All values match the saved state.',
    'Allgemein': 'General',
    'Bereich': 'Section',
    'Bereiche': 'Sections',
    'Bisher': 'Before',
    'Daten und Datenschutz': 'Data and privacy',
    'Dazu fragen': 'Ask about this',
    'Dienst': 'Service',
    'Erweitert': 'Advanced',
    'Gespeichert, noch nicht aktiv': 'Saved, not active yet',
    'Handlungsbedarf': 'Needs attention',
    'Keine Änderung': 'No change',
    'Nicht übernommen': 'Not applied',
    'Technische Details': 'Technical details',
    'Ungültiger Wert bei: {p0}. Es wurde nichts gespeichert.': 'Invalid value for: {p0}. Nothing was saved.',
    'Wirkt': 'Takes effect',
    'gespeichert': 'saved',
    'gespeichert, noch nicht aktiv': 'saved, not active yet',
    'wirkt sofort': 'takes effect immediately',
    'Änderungen ausdrücklich speichern': 'Explicitly save changes',
    'Öffnen': 'Open',
    'Stand {revision}: {rate} USD je EUR, Aufschlag {markup} %, gültig ab {start}':
        'Revision {revision}: {rate} USD per EUR, markup {markup} %, valid from {start}',
    'FEHLER: Kurs muss positiv und Aufschlag mindestens 0 sein, beide endlich ({error}).':
        'ERROR: the rate must be positive and the markup at least 0, both finite ({error}).',
    'Bisher: {old}': 'Previously: {old}',
    'Neu: {new}': 'New: {new}',
    'Beispiel: {usd} USD ergeben {points}': 'Example: {usd} USD give {points}',
    ' (bisher {points})': ' (previously {points})',
    'Zum Übernehmen exakt {word} eingeben: ': 'Type exactly {word} to apply: ',
    'Nicht geändert.': 'Not changed.',
    'Gespeichert: {new}': 'Saved: {new}',
    '--operator ist nur zusammen mit --pair zulässig': '--operator is only allowed together with --pair',
    'Heute': 'Today',
    'Laufender Monat': 'This month',
    'Zeitraum {start} bis {end}': 'Period {start} to {end}',
    'Nach Verarbeitungsschritt': 'By processing step',
    'Weitere KI-Schritte': 'Other AI steps',
    'Nach Tag': 'By day',
    'Einzelwerte gerundet; Summen aus den genauen Werten.': 'Values rounded; totals from the exact values.',
    'Erfassung seit {start}.': 'Recorded since {start}.',
    'Bekannte Teilsumme; {count} Aufruf(e) noch nicht bewertbar.':
        'Known partial total; {count} call(s) cannot be valued yet.',
    'Zeitraum anzeigen': 'Show period',
    'Nur für den Betreiber': 'Operator only',
    'Lernen aus Entscheidungen ist vom Betreiber noch nicht eingerichtet.':
        'The operator has not set up learning from decisions yet.',
    'Reserviert: {reserved}.': 'Reserved: {reserved}.',
    'Was für dich relevant ist und was ausgeblendet wird.': 'What is relevant to you and what is hidden.',
    'Noch keine ausreichenden Messwerte für beide Schritte; nur die Zahl der Aufrufe ist bekannt.':
        'Not enough measurements for both steps yet; only the number of calls is known.',
    (
        '{status}: selbst betriebene Instanz ohne Kundenmodus ({file} fehlt oder '
        'customer_mode: false); nichts weiter zu prüfen.'
    ):
        (
        '{status}: self-operated instance without customer mode ({file} missing or '
        'customer_mode: false); nothing more to check.'
    ),
    'Kundenmodus aktiv, Instanz {instance}': 'Customer mode active, instance {instance}',
    'Bereit für die Abnahme.': 'Ready for acceptance.',
    '{count} Schritt(e) offen.': '{count} step(s) open.',
    '{status}: {error}': '{status}: {error}',
    'Preisannahme für Lernläufe: {price} USD je Million Tokens':
        'Price assumption for learning runs: {price} USD per million tokens',
    'Preisannahme für Lernläufe fehlt: learning_usd_per_million_tokens in {file}':
        'Price assumption for learning runs missing: learning_usd_per_million_tokens in {file}',
    'Abrufbeginn': 'Retrieval start',
    'Angemeldet – Ziel auswählen': 'Signed in – select target',
    'Angemeldet – bitte Ziel auswählen.': 'Signed in – please select a target.',
    'Anmeldestatus': 'Sign-in status',
    'Ordner auswählen': 'Select folders',
    'Sicher fortsetzen': 'Continue securely',
    'Verbunden': 'Connected',
    'Ziel auswählen': 'Select target',
    'Zugang aktiviert.': 'Access activated.',
    'Zugang wird aktiviert': 'Activating access',
    # 9.8.9: page-wide problem notices
    'Neue Mails können derzeit nicht ausgewertet werden.': 'New emails cannot be analysed at the moment.',
    'Nachrichten und Freigaben über Telegram sind derzeit nicht möglich.':
        'Telegram messages and approvals are not possible at the moment.',
    'Angemeldet, aber noch kein Ziel gewählt.': 'Signed in, but no target chosen yet.',
    'Die Schnittstelle ist im Projekt des Anbieters nicht aktiviert.':
        "The interface is not enabled in the provider's project.",
    'Das gewählte Ziel wurde nicht gefunden.': 'The chosen target was not found.',
    'Die Freigabe ist nicht mehr gültig.': 'The authorisation is no longer valid.',
    'Eine nötige Berechtigung fehlt.': 'A required permission is missing.',
    'Das gewählte Ziel ist schreibgeschützt.': 'The chosen target is read-only.',
    'Schreibrecht geprüft': 'write access verified',
    'Schreibrecht ungeprüft': 'write access not verified',
    'Abgleich und Änderungen der damit verbundenen Kalender und Aufgabenlisten sind nicht möglich.':
        'Syncing and changing the connected calendars and task lists is not possible.',
    'Anmeldung beim Anbieter':
        'Sign-in with the provider',
    'Auswirkung':
        'Effect',
    'Betroffene Funktion':
        'Affected function',
    'Das gewählte Ziel wurde gelöscht oder ist nicht mehr sichtbar. Ein vorhandenes Ziel auswählen.':
        'The chosen target was deleted or is no longer visible. Choose an existing target.',
    'Den Betreiber informieren; die Mail bleibt erhalten.':
        'Inform the operator; the email is kept.',
    'Den KI-Schlüssel (OPENROUTER_API_KEY) prüfen oder erneuern, dann erneut versuchen.':
        'Check or renew the AI key (OPENROUTER_API_KEY), then try again.',
    ('Der KI-Anbieter hat die Anfrage als ungültig abgelehnt. Modell und Parameter des genannten Schritts in '
     'prompts.yaml prüfen, etwa ein nicht unterstütztes Antwortschema, dann erneut versuchen.'):
        ('The AI provider refused the request as invalid. Check model and parameters of the named step in '
         'prompts.yaml, for example an unsupported response schema, then try again.'),
    'Der betroffene Vorgang ist angehalten; Mailhelp hat dabei nichts geschrieben.':
        'The affected operation is paused; Mailhelp wrote nothing in doing so.',
    'Die Auswertung wartet auf das Abfragelimit.':
        'The analysis waits for the request limit.',
    'Die Freigabe gilt nicht mehr. Erneut verbinden und dasselbe Konto wählen.':
        'The authorisation is no longer valid. Reconnect and choose the same account.',
    ('Die Ursache ließ sich nicht eindeutig zuordnen. Erneut versuchen; bleibt es dabei, den kopierten Bericht '
     'an den Betreiber geben.'):
        'The cause could not be determined clearly. Try again; if it persists, give the copied report to the operator.',
    'Diese Mail wird nicht ausgewertet; eine Wiederholung allein ändert nichts. Andere Mails laufen weiter.':
        'This email is not analysed; retrying alone changes nothing. Other emails continue.',
    'Diese Mail wird nicht weiter ausgewertet; andere Mails laufen weiter.':
        'This email is not analysed further; other emails continue.',
    'Ein Ziel auswählen, in das dieses Konto schreiben darf.':
        'Choose a target this account may write to.',
    'Erneut verbinden und auf der Zustimmungsseite alle angefragten Berechtigungen erteilen.':
        'Reconnect and grant every requested permission on the consent page.',
    'Gewähltes Ziel (Kalender oder Aufgabenliste)':
        'Chosen target (calendar or task list)',
    'Guthaben beim KI-Anbieter aufladen, dann erneut versuchen.':
        'Top up the credit with the AI provider, then try again.',
    'Im Anwendungsprotokoll die Zeile zu diesem Zeitpunkt prüfen.':
        'Check the application log entry at this time.',
    'Im Projekt des Anbieters die benötigte Schnittstelle aktivieren und nach einigen Minuten erneut prüfen.':
        "Enable the required interface in the provider's project and check again after a few minutes.",
    'KI-Auswertung der Mail':
        'AI analysis of the email',
    'Keine Mail wird ausgewertet, bis der Zugang wieder gilt.':
        'No email is analysed until the access is valid again.',
    'Keine Mail wird ausgewertet, bis wieder Guthaben vorhanden ist.':
        'No email is analysed until credit is available again.',
    'Unter Zielprofile ein Ziel auswählen.':
        'Choose a target under Target profiles.',
    'Verarbeitung der Mail':
        'Processing of the email',
    'Zugangsdaten prüfen oder erneut verbinden.':
        'Check the credentials or reconnect.',
    'Die Freigabe läuft am {when} ab.': 'The authorisation expires on {when}.',
    'Danach sind Abgleich und Änderungen der damit verbundenen Kalender und Aufgabenlisten nicht mehr möglich. '
    'Vorher erneut verbinden.': 'After that, syncing and changing the connected calendars and task lists is no '
    'longer possible. Reconnect before then.',
    'Zuletzt geprüft: {when}.': 'Last checked: {when}.',
    'KI-Zugang': 'AI access',
    'Zugangsdaten prüfen': 'Check credentials',
    'Neue Mails dieser Ordner werden derzeit nicht abgerufen.':
        'New emails in these folders are not being fetched at the moment.',
    'Nur zusätzlich abgerufene Ordner sind betroffen.': 'Only additionally fetched folders are affected.',
    'Sie werden übersprungen. Bitte die Protokolle prüfen.': 'They are skipped. Please check the logs.',
    'Status öffnen': 'Open status',
    'Details anzeigen': 'Show details',
    'Postfächer prüfen': 'Check mailboxes',
    'Die Verarbeitung wurde unterbrochen; behebbare Fehler wiederholt Mailhelp automatisch.':
        'Processing stopped; Mailhelp retries recoverable errors automatically.',
    'Fehler ansehen': 'View errors',
    'Benachrichtigungen öffnen': 'Open notifications',
    'Mailabruf: {count} Ordner nicht lesbar.': 'Mail retrieval: {count} folder(s) unreadable.',
    # 9.9.7: stalled background workers
    'Der Mailabruf': 'Mail retrieval',
    'Die Mailanalyse': 'Email analysis',
    'Die Befehlsverarbeitung': 'Command processing',
    '{activity} kam nicht weiter.': '{activity} made no progress.',
    ' {count}-mal in 24 Stunden; bitte die Protokolle prüfen.': ' {count} times in 24 hours; please check the logs.',
    'Mailhelp hat sich am {when} neu gestartet und setzt beim gespeicherten Stand fort.':
        'Mailhelp restarted itself on {when} and continues from the saved state.',
    'Seit dem {when} ohne Fortschritt; Mailhelp wurde danach neu gestartet.':
        'No progress since {when}; Mailhelp was restarted afterwards.',
    'Seit dem {when} ohne Fortschritt. Mailhelp konnte sich nicht selbst neu starten.':
        'No progress since {when}. Mailhelp could not restart itself.',
    # 9.9.8: self-test after an update
    'Konfiguration': 'Configuration',
    'Gespeicherte Zustände': 'Stored states',
    'Hilfeindex': 'Help index',
    'Statusseite': 'Status page',
    'Hintergrundprozesse': 'Background processes',
    'Mailabruf und Mailanalyse': 'Mail retrieval and email analysis',
    'Befehlsverarbeitung': 'Command processing',
    '{count} gespeicherte Zustände sind nicht lesbar: {names}': '{count} stored state(s) cannot be read: {names}',
    'Rückkehr: Mailhelp {version} wieder installieren': 'Return: reinstall Mailhelp {version}',
    'Rückkehr: die zuvor installierte Version wieder installieren':
        'Return: reinstall the previously installed version',
    'Selbsttest nach dem Update auf {version} fehlgeschlagen. {causes} Mailhelp verarbeitet nichts, '
    'bis der Fehler behoben ist. {back} oder die genannten Dateien aus der Sicherung zurückspielen; '
    'der Selbsttest hat nichts verändert.':
        'Self-test after the update to {version} failed. {causes} Mailhelp processes nothing until the '
        'error is fixed. {back} or restore the named files from the backup; the self-test changed nothing.',
    'Ohne Aktivität nach dem Start: {names}': 'No activity after the start: {names}',
    'Hilfechat nicht verfügbar ({languages})': 'Help chat not available ({languages})',
    'Statusseite nicht darstellbar ({error})': 'Status page cannot be shown ({error})',
    'Statusseite antwortet mit {status}': 'Status page answers with {status}',
    'Selbsttest nach dem Update auf {version} eingeschränkt.': 'Self-test after the update to {version} limited.',
    'beschädigter Datensatz.': 'damaged record.',
    'beschädigte Datensätze.': 'damaged records.',
    'Mail mit Fehler.': 'email with an error.',
    'Mails mit Fehler.': 'emails with an error.',
}
