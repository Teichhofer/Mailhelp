"""English translations: review domain (Planung 9.1)."""
from __future__ import annotations

CATALOG: dict[str, str] = {
    'Mails': 'emails',
    'Verlauf': 'History',
    'Vorschlagsabgleich': 'Proposal review',
    'Klären': 'Clarify',
    'Termin absagen': 'Cancel event',
    'Termin aktualisieren': 'Update event',
    'Im Kalender anlegen': 'Add to calendar',
    'Als Aufgabe anlegen': 'Add as task',
    'Termin {number} meinen': 'I mean event {number}',
    '📧 Original-Mail öffnen': '📧 Open original email',
    'Als eigenen Vorschlag behalten': 'Keep as a separate proposal',
    '❌ Termin im Kalender stornieren: Der bestehende Eintrag wird nach Bestätigung abgesagt':
        '❌ Cancel the calendar event: the existing entry is cancelled after confirmation',
    '🔄 Terminänderung gegenüber Kalender:': '🔄 Change against the calendar:',
    '🔄 Terminänderung gegenüber Kalender': '🔄 Change against the calendar',
    '📅 Passende Kalendertermine:': '📅 Matching calendar events:',
    '📅 Termin': '📅 Event',
    '✅ Aufgabe': '✅ Task',
    '📧 Original-Mail (Apple Mail): {link}': '📧 Original email (Apple Mail): {link}',
    'Wann beginnt der Termin?': 'When does the event start?',
    'Wann endet der Termin?': 'When does the event end?',
    'Wochentag und Kalenderdatum widersprechen sich.': 'Weekday and calendar date contradict each other.',
    'Aufgabe': 'Task',
    'Bestätigt': 'Confirmed',
    'Bestätigt – wird angelegt': 'Confirmed – being created',
    'Grund der Ablehnung gespeichert': 'Reason for rejection saved',
    'Kalendereintrag gewählt': 'Calendar entry chosen',
    'Mail erneut geprüft': 'Mail checked again',
    'Mailhelp': 'Mailhelp',
    'Termin': 'Event',
    'Terminserie beantwortet': 'Event series answered',
    'Terminserie bestätigt': 'Event series confirmed',
    'Trotz möglicher Dublette bestätigt': 'Confirmed despite a possible duplicate',
    'Vorschlag erneut geprüft': 'Proposal checked again',
    'Vorschlag wiederhergestellt': 'Proposal restored',
    'Wartet auf Bestätigung': 'Pending confirmation',
    'Vorschläge prüfen, Rückfragen klären und Entscheidungen treffen.':
        'Review proposals, answer questions and make decisions.',
    'Relevanz klären': 'Clarify relevance',
    'Aufgabenziel': 'Task target',
    'Termin im Kalender stornieren: Der bestehende Eintrag wird nach deiner Bestätigung abgesagt.':
        'Cancel event in calendar: the existing entry is cancelled after your confirmation.',
    'Passende Kalendertermine:': 'Matching calendar events:',
    'Terminänderung gegenüber dem Kalender:': 'Change compared with the calendar:',
    '🔄 Terminänderung': '🔄 Event change',
    '🚫 Terminabsage': '🚫 Event cancellation',
    'Im Kalender öffnen': 'Open in calendar',
    'Aufgabe öffnen': 'Open task',
    'Ist diese Mail für dich relevant? Bis zur Antwort wartet die Mailanalyse.':
        'Is this email relevant to you? The analysis waits for your answer.',
    'Serie: {title} ({count} Termine)': 'Series: {title} ({count} events)',
    'Serie bearbeiten und bestätigen': 'Edit and confirm series',
    'Übersprungen (Bildlimit je Mail)': 'Skipped (image limit per email)',
    '{count} ICS-Kalenderanhang/-anhänge erkannt': '{count} ICS calendar attachment(s) detected',
    'Mail': 'email',
    'Mail von {name}': 'Email from {name}',
    (
        'Die Auswahl ändert nur den Vorschlag; angelegt wird erst nach deiner Bestätigung. '
        'Für einen anderen Wert den Vorschlag ändern.'
    ):
        (
        'The choice only changes the proposal; nothing is created before your confirmation. '
        'For another value, edit the proposal.'
    ),
    'Antwort gespeichert – der Vorschlag wird aktualisiert.': 'Answer saved – the proposal is being updated.',
    'Diesen Termin meinen: {label}': 'I mean this event: {label}',
    (
        'Mailhelp hält diesen Vorschlag für möglicherweise dieselbe Sache wie einen anderen. '
        'Im Vorschlagsabgleich entscheidest du: zuordnen oder als eigenen Vorschlag behalten.'
    ):
        (
        'Mailhelp thinks this proposal may be the same matter as another one. Decide in the '
        'proposal review: assign it or keep it as a proposal of its own.'
    ),
    'Im Vorschlagsabgleich entscheiden': 'Decide in the proposal review',
    'Bestehenden Termin aktualisieren': 'Update existing event',
    'Lehnt diesen Vorschlag ab; es wird nichts angelegt.': 'Rejects this proposal; nothing is created.',
    'Erst den Widerspruch klären.': 'Resolve the conflict first.',
    'Erst im Vorschlagsabgleich entscheiden.': 'Decide in the proposal review first.',
    'Erst den gemeinten Termin wählen.': 'Choose the event you mean first.',
    (
        'Relevant: Mail weiter auswerten. Irrelevant: nicht weiter auswerten. Die '
        'Entscheidung kann später zum Regellernen verwendet werden.'
    ):
        (
        'Relevant: keep analysing the email. Irrelevant: stop analysing it. The decision can '
        'later be used to learn rules.'
    ),
    'Kalender': 'Calendar',
    'Aufgabenliste (z. B. Todoist)': 'Task list (e.g. Todoist)',
    'Aufgaben': 'Tasks',
    'Der Eintrag wird im Kalender gelöscht. Der Vorschlag bleibt als ‚wieder entfernt‘ im Verlauf.':
        'The entry is deleted from the calendar. The proposal stays in the history as ‘removed again’.',
    'Der Eintrag wird in den Aufgaben gelöscht. Der Vorschlag bleibt als ‚wieder entfernt‘ im Verlauf.':
        'The entry is deleted from the tasks. The proposal stays in the history as ‘removed again’.',
    'Zurück zum Vorschlag': 'Back to the proposal',
    'Diese Mail ist nicht (mehr) vorhanden.': 'This email no longer exists.',
    'Diese Mail ist nicht als irrelevant aussortiert.': 'This email was not sorted out as irrelevant.',
    'Diese Mail wird bereits erneut geprüft oder wurde inzwischen geändert.':
        'This email is already being checked again or has changed in the meantime.',
    'Diese Mail wird noch verarbeitet.': 'This email is still being processed.',
    'Vorschlag verworfen.': 'Proposal dismissed.',
    'Als schon erledigt erfasst (Aufgabe bleibt als relevant vermerkt)':
        'Recorded as already done (kept as relevant)',
    'Antwort übernommen – der Vorschlag wird aktualisiert.': 'Answer applied – the proposal is being updated.',
    'Bearbeitung beendet; der Vorschlag ist unverändert.': 'Editing ended; the proposal is unchanged.',
    'Bestätigt; die externe Anlage ist noch unklar und wird abgeglichen.':
        'Confirmed; whether the entry was created is still unclear and is being reconciled.',
    'Bestätigt; die externe Anlage ist fehlgeschlagen.': 'Confirmed; creating the entry failed.',
    'Bestätigt; keine externe Anlage ausgeführt.': 'Confirmed; no entry was created.',
    'Vorschlag inzwischen geändert': 'Proposal changed in the meantime',
    'Erneut geprüft; separat bestätigen.': 'Checked again; confirm separately.',
    'Ziel umgestellt; neue Version separat bestätigen.': 'Target switched; confirm the new version separately.',
    'Neue Version gespeichert; bitte separat bestätigen.': 'New version saved; please confirm separately.',
    'Vorschlag inzwischen geändert oder nicht gefunden': 'Proposal changed in the meantime or not found',
    '{label} {value} übernommen; neue Version bitte separat bestätigen.':
        '{label} {value} applied; please confirm the new version separately.',
    '{label} {value} behalten; neue Version bitte separat bestätigen.':
        '{label} {value} kept; please confirm the new version separately.',
    'Kalendertermin zugeordnet; separat bestätigen.': 'Calendar event assigned; confirm separately.',
    'Vorschlag inzwischen geändert oder entschieden': 'Proposal changed or decided in the meantime',
    'Mail als {label} eingestuft.': 'Email classified as {label}.',
    'Mail als nicht verarbeitet abgelegt; sie bleibt im Archiv.':
        'Email filed as not processed; it stays in the archive.',
    'Die Mail wird beim nächsten Abruf mit den aktuellen Themen erneut geprüft.':
        'The email is checked again with the current topics at the next fetch.',
    'Vorschlag wurde nicht gefunden': 'Proposal not found',
    'Der Vorschlag wurde inzwischen geändert oder entschieden': 'The proposal was changed or decided in the meantime',
    'Erneute Prüfung gestartet – Mailhelp liest den Eintrag nur erneut.':
        'Check started again – Mailhelp only reads the entry again.',
    'Antwort nicht übernommen; der Vorschlag ist unverändert.': 'Answer not applied; the proposal is unchanged.',
    'Für diesen Vorschlag läuft keine Bearbeitung': 'No editing is running for this proposal',
    'Entfernen noch nicht bestätigt; Abgleich läuft.': 'Removal not yet confirmed; reconciliation running.',
    'Kein Schreibdienst für diesen Vorschlag konfiguriert.': 'No writing service configured for this proposal.',
    '{label}: Einträge lassen sich in Mailhelp nicht wieder entfernen; bitte direkt beim Anbieter bearbeiten.':
        '{label}: entries cannot be removed in Mailhelp; please edit them directly at the provider.',
    'Mailbefund inzwischen geändert': 'Email result changed in the meantime',
    'Mailbefund inzwischen geändert oder wiederhergestellt': 'Email result changed or restored in the meantime',
    'Vorschlag nicht mehr offen': 'Proposal no longer open',
    'Vorschlagsversion gespeichert; separat bestätigen.': 'Proposal version saved; confirm separately.',
    'Frühere Anlage gefunden; betroffenen Termin separat prüfen':
        'Earlier creation found; check the affected event separately',
    'Serie geändert; gesamte angezeigte Liste neu prüfen und bestätigen':
        'Series changed; check and confirm the whole list shown again',
    'Die angezeigten Termine gehören nicht zu derselben Serie': 'The events shown do not belong to the same series',
    'Zuerst alle offenen Fragen der ausgewählten Termine klären':
        'First answer all open questions of the chosen events',
    'Serie während der Anlage geändert; verbleibende Termine neu prüfen und bestätigen.':
        'Series changed while creating it; check and confirm the remaining events again.',
    '{abandoned} aufgegebene Mails – Handlungsbedarf im Webstatus.':
        '{abandoned} abandoned emails – action needed on the web status page.',
    'Mail ohne Betreff': 'Email without subject',
    'Klärung erforderlich – bitte „Klären“ bzw. „Ändern“ oder „Manuell prüfen“ wählen':
        'Clarification needed – please choose “Clarify”, “Edit” or “Check manually”',
    'Warte auf Bestätigung oder Verwerfen': 'Waiting for confirmation or dismissal',
    'Bearbeitung geschlossen. Vorschlag unverändert; bitte erneut auswählen.':
        'Editing closed. Proposal unchanged; please choose it again.',
    'Dublettenprüfung hat den Vorschlag geändert; neue Version prüfen':
        'The duplicate check changed the proposal; check the new version',
    'Die Doppelanlage-Bestätigung ist veraltet': 'The duplicate creation confirmation is outdated',
    '✅ Als schon erledigt erfasst (Aufgabe bleibt als relevant vermerkt)':
        '✅ Recorded as already done (kept as relevant)',
    '✅ Vorschlag wurde verworfen.': '✅ Proposal dismissed.',
    'Absender: {sender}\nBetreff: {subject}': 'Sender: {sender}\nSubject: {subject}',
    '⚠️ Vorschlag bestätigt; externe Anlage ist noch unklar.':
        '⚠️ Proposal confirmed; whether the entry was created is still unclear.',
    '❌ Vorschlag bestätigt; externe Anlage fehlgeschlagen.': '❌ Proposal confirmed; creating the entry failed.',
    '⚠️ Vorschlag intern bestätigt; keine externe Anlage ausgeführt.':
        '⚠️ Proposal confirmed internally; no entry was created.',
    'Relevanz bitte bestätigen:': 'Please confirm the relevance:',
    'Freitext ist nicht eindeutig zuordenbar; bitte die Schaltfläche der gewünschten Mail verwenden.':
        'The free text cannot be assigned unambiguously; please use the button of the email you mean.',
    '✅ Termin „{title}“ war im Kalender bereits abgesagt oder gelöscht (geprüft); nichts geändert.':
        '✅ Event “{title}” was already cancelled or deleted in the calendar (checked); nothing changed.',
    '✅ Termin „{title}“ im Kalender abgesagt und geprüft.':
        '✅ Event “{title}” cancelled in the calendar and checked.',
    'bestätigte Angaben übernommen': 'confirmed details applied',
    (
        '✅ Bestehender Termin „{title}“ geändert und geprüft: {changes}. Titel und '
        'Beschreibung bleiben erhalten; die Änderung ist in der Beschreibung vermerkt.'
    ):
        (
        '✅ Existing event “{title}” changed and checked: {changes}. Title and description '
        'are kept; the change is noted in the description.'
    ),
    (
        '✅ Bestehender Termin „{title}“ aktualisiert und geprüft: {changes}. Die Änderung '
        'ist in der Terminbeschreibung vermerkt.'
    ):
        '✅ Existing event “{title}” updated and checked: {changes}. The change is noted in the event description.',
    (
        'Bereits vorhandener gleicher Termin „{title}“ wurde erkannt; fehlende Informationen '
        'wurden ergänzt und geprüft. Kein neuer Termin wurde angelegt.'
    ):
        (
        'An identical existing event “{title}” was recognised; missing details were added '
        'and checked. No new event was created.'
    ),
    (
        'Bereits vorhandener gleicher Termin „{title}“ wurde erkannt und frisch geprüft. '
        'Kein neuer Termin wurde angelegt.'
    ):
        'An identical existing event “{title}” was recognised and checked again. No new event was created.',
    (
        '⚠️ Eintrag vorhanden, Angaben weichen ab: „{title}“ – {differences_text}. Mailhelp '
        'ändert den Eintrag nicht automatisch und legt keinen neuen an.'
    ):
        (
        '⚠️ Entry exists, details differ: “{title}” – {differences_text}. Mailhelp does not '
        'change the entry automatically and creates no new one.'
    ),
    (
        '⚠️ Eintragung noch nicht bestätigt: „{title}“ wurde gespeichert, aber '
        '{reason_text}. Mailhelp legt den Eintrag nicht erneut an.'
    ):
        (
        '⚠️ Entry not yet confirmed: “{title}” was saved, but {reason_text}. Mailhelp does '
        'not create the entry again.'
    ),
    (
        'Ziel geändert: „{title}“ bleibt gesperrt. Das konfigurierte Ziel stimmt nicht mit '
        'dem angezeigten Vorschlagsziel überein. Ursprüngliches Ziel wiederherstellen oder '
        'einen neuen Vorschlag für das neue Ziel ausdrücklich bestätigen.'
    ):
        (
        'Target changed: “{title}” stays blocked. The configured target does not match the '
        'target shown in the proposal. Restore the original target or explicitly confirm a '
        'new proposal for the new target.'
    ),
    (
        '📎 Kalenderdatei für „{title}“{event_time_details} bereitgestellt – Übernahme in den '
        'Kalender nicht prüfbar.'
    ):
        (
        '📎 Calendar file for “{title}”{event_time_details} provided – whether it reached the '
        'calendar cannot be checked.'
    ),
    '🧪 Testmodus: {kind} „{title}“ bestätigt, aber nicht angelegt (nur simuliert).':
        '🧪 Test mode: {kind} “{title}” confirmed but not created (only simulated).',
    '✅ Termin „{title}“ im Kalender abgesagt.': '✅ Event “{title}” cancelled in the calendar.',
    '✅ Termin „{title}“ war im Kalender bereits abgesagt oder gelöscht; nichts geändert.':
        '✅ Event “{title}” was already cancelled or deleted in the calendar; nothing changed.',
    (
        '✅ Bestehender Termin „{title}“ geändert: {changes}. Titel und Beschreibung bleiben '
        'erhalten; die Änderung ist in der Beschreibung vermerkt.'
    ):
        (
        '✅ Existing event “{title}” changed: {changes}. Title and description are kept; the '
        'change is noted in the description.'
    ),
    (
        '✅ Bestehender Termin „{title}“ aktualisiert: {changes}. Die Änderung ist in der '
        'Terminbeschreibung vermerkt.'
    ):
        '✅ Existing event “{title}” updated: {changes}. The change is noted in the event description.',
    (
        'Bereits vorhandener gleicher Termin „{title}“ wurde erkannt; fehlende Informationen '
        'wurden ergänzt. Kein neuer Termin wurde angelegt.'
    ):
        (
        'An identical existing event “{title}” was recognised; missing details were added. '
        'No new event was created.'
    ),
    'Bereits vorhandener gleicher Termin „{title}“ wurde erkannt. Kein neuer Termin wurde angelegt.':
        'An identical existing event “{title}” was recognised. No new event was created.',
    'als Aufgabe': 'as a task',
    'im Kalender': 'in the calendar',
    (
        'Keine offene Rückfrage. Bitte /offen öffnen und beim gewünschten Vorschlag '
        '„Klären“, „Ändern“ oder „Manuell prüfen“ wählen.'
    ):
        (
        'No open question. Please open /offen and choose “Clarify”, “Edit” or “Check '
        'manually” on the proposal you want.'
    ),
    'Die Überarbeitung ist derzeit nicht verfügbar; der Vorschlag blieb unverändert.':
        'Revising is currently not available; the proposal stayed unchanged.',
    'Der zugehörige Vorschlag wurde nicht gefunden.': 'The related proposal was not found.',
    (
        'Die Überarbeitung der gespeicherten Antwort wurde nach mehreren Versuchen pausiert. '
        'Die Antwort bleibt erhalten. Zur Wiederaufnahme muss ein Betreiber den '
        'Revisionsstatus auf retry_required setzen und Mailhelp neu starten.'
    ):
        (
        'Revising the stored answer was paused after several attempts. The answer is kept. '
        'To resume, an operator has to set the revision status to retry_required and restart '
        'Mailhelp.'
    ),
    'Für alle {count} offenen Termine dieser Serie übernehmen? Antwort: {answer}':
        'Apply to all {count} open events of this series? Answer: {answer}',
    'Angezeigte Termine und Versionen prüfen. Erst diese Bestätigung autorisiert die Anlage.':
        'Check the events and versions shown. Only this confirmation authorises creating them.',
    'Alle {count} Termine anlegen': 'Create all {count} events',
    '✅ E-Mail wurde als {decision} eingestuft.': '✅ Email classified as {decision}.',
    'Bereit zum Bestätigen': 'Ready to confirm',
    'Die Anfrage konnte nicht bestätigt werden. Bitte die Seite neu laden und erneut versuchen.':
        'The request could not be verified. Please reload the page and try again.',
    'Die Mail wurde inzwischen geändert oder verarbeitet.': 'The email was changed or processed in the meantime.',
    'Dieser Vorschlag ist nicht (mehr) vorhanden.': 'This proposal no longer exists.',
    'Dieser Vorschlag wurde inzwischen geändert oder entschieden.':
        'This proposal was changed or decided in the meantime.',
    'Dieser Vorschlag wurde inzwischen geändert oder ist nicht angelegt.':
        'This proposal was changed in the meantime or is not created.',
    'Dieser Vorschlag wurde inzwischen geändert oder ist nicht verworfen.':
        'This proposal was changed in the meantime or is not dismissed.',
    (
        'Mailhelp hat diese Mail als nicht relevant eingestuft. Nach einer Änderung der '
        'Themen kann sie mit der aktuellen Konfiguration erneut geprüft werden; das Ergebnis '
        'erscheint nach dem nächsten Abruf.'
    ):
        (
        'Mailhelp classified this email as not relevant. After changing the topics it can be '
        'checked again with the current configuration; the result appears after the next '
        'fetch.'
    ),
    'Mailhelp ist gerade ausgelastet. Bitte gleich erneut versuchen.':
        'Mailhelp is busy right now. Please try again shortly.',
    'Mailhelp wird beendet; keine neuen Aktionen möglich.': 'Mailhelp is shutting down; no new actions possible.',
    'Neueste Mail zuerst': 'Newest email first',
    'Nächster Termin / nächste Frist zuerst': 'Next event / next deadline first',
    'Termine': 'Events',
    'Titel, Betreff oder Absender': 'Title, subject or sender',
    'Ungültige kanonische Vorschlagsreferenz.': 'Invalid canonical proposal reference.',
    'Älteste Mail zuerst': 'Oldest email first',
    'Absender ignorieren': 'Ignore sender',
    'Absender wieder zulassen': 'Allow sender again',
    'Absender wird ignoriert': 'Sender is ignored',
    'Absender-Regeln': 'Sender rules',
    'Absenderverwaltung nicht verfügbar.': 'Sender management is not available.',
    'Achtung: Das ist ein großer Mailanbieter; die Regel träfe sehr viele Absender.':
        'Caution: this is a large email provider; the rule would match very many senders.',
    'Als VIP gelten sie ohne Relevanzprüfung als relevant; jeder Eintrag braucht weiterhin deine Bestätigung.':
        'As VIPs they count as relevant without the relevance check; every entry still needs your confirmation.',
    'Bitte eine gültige E-Mail-Adresse oder Domain angeben, z. B. newsletter@example.com oder example.com.':
        'Please enter a valid email address or domain, e.g. newsletter@example.com or example.com.',
    'Derzeit wird kein Absender ignoriert.': 'No sender is ignored at the moment.',
    'Die Mail hat keine gültige Absenderadresse.': 'The email has no valid sender address.',
    'Diese Regel würde {matched} der letzten {total} Mails treffen.':
        'This rule would match {matched} of the last {total} emails.',
    (
        'Diese Regeln entscheiden vor jedem KI-Aufruf. Ein VIP-Absender spart nur die '
        'Relevanzprüfung; Termine und Aufgaben brauchen weiterhin deine Bestätigung.'
    ):
        (
        'These rules decide before any AI call. A VIP sender only skips the relevance check; '
        'events and tasks still need your confirmation.'
    ),
    'Für diesen Absender ist diese Regel nicht möglich.': 'This rule is not possible for this sender.',
    'Heben jede Sperre für diesen Absender auf, ohne ihn zum VIP zu machen.':
        'Lift every block for this sender without making it a VIP.',
    'Ignorierte Absender': 'Ignored senders',
    'Keine Absenderadresse erkennbar.': 'No sender address recognisable.',
    'Neue Mails von {senders} werden dann ohne KI-Aufruf und ohne Benachrichtigung aussortiert.':
        'New emails from {senders} are then sorted out without an AI call and without a notification.',
    'Noch kein VIP-Absender.': 'No VIP sender yet.',
    'VIP-Absender': 'VIP senders',
    '„{value}“ gilt jetzt als VIP-Absender.': '“{value}” is now a VIP sender.',
    'Absender immer ignorieren': 'Always ignore sender',
    'Absender {address} wird künftig ignoriert.': 'Sender {address} will be ignored from now on.',
    (
        'Probelauf seit {since}: {count} Mails wären aussortiert worden (zuletzt: {when}). '
        'Entschieden hat weiter die KI.'
    ):
        'Trial since {since}: {count} emails would have been sorted out (last: {when}). The AI still decided.',
    'Automatische Systemmails': 'Automated system emails',
    'Absender-Regeln verwalten': 'Manage sender rules',
    'Nicht mehr vorschlagen': 'Do not suggest again',
    'Ohne Relevanzprüfung entschieden: {count} Mails.': 'Decided without a relevance check: {count} emails.',
    (
        '{count} Mails von Adressen der Domain {value} wurden von der KI als irrelevant '
        'eingestuft. Ganze Domain künftig ohne KI-Aufruf aussortieren?'
    ):
        (
        'The AI judged {count} emails from addresses of the domain {value} irrelevant. Sort '
        'out the whole domain without an AI call from now on?'
    ),
    '{count} Mails von {value} führten jeweils zu bestätigten Vorschlägen. Als VIP einstufen?':
        '{count} emails from {value} each led to confirmed proposals. Mark as VIP?',
    (
        '{count} Mails von {value} wurden von der KI als irrelevant eingestuft. Künftig ohne '
        'KI-Aufruf aussortieren?'
    ):
        'The AI judged {count} emails from {value} irrelevant. Sort them out without an AI call from now on?',
    (
        'Alle Änderungen in deiner Demo werden verworfen, und die 30 Beispielmails werden '
        'neu geladen. Andere Besucher sind davon nicht betroffen.'
    ):
        'Your demo changes will be discarded and the 30 sample emails reloaded. Other visitors are unaffected.',
    'Demo – Beispieldaten. Es werden keine echten Termine oder Aufgaben angelegt.':
        'Demo – sample data. No real events or tasks are created.',
    'Leerlauf – wartet auf den nächsten Mailabruf': 'Idle – waiting for the next mailbox poll',
    'Nächster Mailabruf': 'Next mailbox poll',
    (
        'Mindestens ein Mailordner konnte nicht gelesen werden. Der letzte Durchlauf kann '
        'deshalb unvollständig sein.'
    ):
        'At least one mail folder could not be read. The last processing run may therefore be incomplete.',
    'Mails mit Fehler': 'Failed emails',
    '<h2>Letzter Mail-Durchlauf</h2>': '<h2>Last mailbox run</h2>',
    'Keine Mails im aktuellen Durchlauf': 'No emails in the current run',
    '<p class="meta">Keine Fehler bei gespeicherten Mails.</p>': '<p class="meta">No errors in stored emails.</p>',
    'Mail mit Fehler': 'Failed email',
    (
        '<p class="notice notice-ok status-verdict" role="status"><strong>Alles in '
        'Ordnung.</strong> Keine Mailfehler, keine Abruffehler und keine beschädigten '
        'Datensätze.</p>'
    ):
        (
        '<p class="notice notice-ok status-verdict" role="status"><strong>Everything is '
        'fine.</strong> No mail errors, polling errors or damaged records.</p>'
    ),
    '<h2>Mails</h2>': '<h2>Emails</h2>',
    'Ob Mailhelp arbeitet und wo etwas zu tun ist.': 'See whether Mailhelp is working and what needs attention.',
    (
        '<p><a class="button" href="/dienst/selbsttest">Verbindungen lesend prüfen</a> <a '
        'class="button" href="/">Offene Entscheidungen bearbeiten</a></p><p '
        'class="meta">„Verbunden“ bezeichnet nur die Verbindung zwischen Browser und '
        'Mailhelp. Kalender, Aufgabenanbieter und Mailzugänge sind damit nicht '
        'geprüft.</p></section>'
    ):
        (
        '<p><a class="button" href="/dienst/selbsttest">Check connections without '
        'writing</a> <a class="button" href="/">Review open decisions</a></p><p '
        'class="meta">“Connected” refers only to the connection between your browser and '
        'Mailhelp. Calendars, task services and mail accounts have not been '
        'checked.</p></section>'
    ),
    (
        '<p class="meta">Die Seite zeigt den gespeicherten Stand dieses PCs und aktualisiert '
        'sich, sobald sich offene Entscheidungen ändern. Schläft der PC oder läuft Mailhelp '
        'nicht, ist die Weboberfläche nicht erreichbar.</p>'
    ):
        (
        '<p class="meta">This page shows the state stored on this computer and updates when '
        'open decisions change. The web interface is unavailable when the computer is asleep '
        'or Mailhelp is not running.</p>'
    ),
    'Mailhelp E-Mail-Assistent': 'Mailhelp email assistant',
    'höchstens ANZAHL Mails in einem einzelnen Abrufdurchlauf bearbeiten und beenden':
        'Process at most ANZAHL emails in one polling run and exit',
    'ANZAHL Mails frei klassifizieren und Themen interaktiv im Terminal lernen':
        'Classify ANZAHL emails and learn topics interactively in the terminal',
    'alle Zustandsdaten, Decision-Test-Berichte und Logs nach ausdrücklicher Bestätigung löschen':
        'Delete all state, decision-test reports and logs after explicit confirmation',
    'Bestätigungsabfrage für --clear überspringen': 'Skip the confirmation prompt for --clear',
    '--decision-test ist nicht mit anderen Modi, --max-mails oder --log-directory kombinierbar':
        '--decision-test cannot be combined with other modes, --max-mails or --log-directory',
    '--mailbox ist nur zusammen mit --learn oder --decision-test zulässig':
        '--mailbox requires --learn or --decision-test',
    'Bestätigen': 'Confirm',
    'Der Hintergrunddienst startet nicht. Seite neu laden; hilft das nicht, Websitedaten für Mailhelp löschen.':
        'The background service did not start. Reload the page; if that does not help, clear Mailhelp’s site data.',
    'Diese Adresse ist nicht per HTTPS erreichbar. Mailhelp über die HTTPS-Adresse öffnen.':
        'This address does not use HTTPS. Open Mailhelp at its HTTPS address.',
    'Mailhelp ist nicht erreichbar. Verbindung prüfen und erneut versuchen.':
        'Mailhelp is unreachable. Check your connection and try again.',
    'Ein Aktionsergebnis ist in Mailhelp verfügbar.': 'An action result is available in Mailhelp.',
    'Neue Aufgaben oder Termine zur Entscheidung.': 'New tasks or events are ready for your decision.',
    'Neue Informationen in Mailhelp.': 'New information in Mailhelp.',
    (
        '<form method="get" class="filters"><label>Monat<input type="month" name="month" '
        'value="{p0}"></label><label>Absender<input name="sender" '
        'value="{p1}"></label><label><input type="checkbox" name="uncertain"{p2}> Nur '
        'unsichere</label><label><input type="checkbox" name="excluded"{p3}> Ausgeschlossene '
        'anzeigen</label><button class="button">Filtern</button></form>'
    ):
        (
        '<form method="get" class="filters"><label>Month<input type="month" name="month" '
        'value="{p0}"></label><label>Sender<input name="sender" '
        'value="{p1}"></label><label><input type="checkbox" name="uncertain"{p2}> Only '
        'uncertain</label><label><input type="checkbox" name="excluded"{p3}> Show '
        'excluded</label><button class="button">Filter</button></form>'
    ),
    (
        '<p><a href="/berichte/{p0}">← Zum Bericht</a></p><h1>{p1}</h1><dl '
        'class="facts"><dt>Absender</dt><dd>{p2}</dd><dt>Eingang</dt><dd>{p3}</dd><dt>Ordner</'
        'dt><dd>{p4}</dd></dl><section '
        'class="card"><p>{p5}</p>{p6}</section><h2>Termine</h2><ul '
        'class="event-list">{p7}{p8}</ul><h2>Mail</h2>{p9}{p10}'
    ):
        (
        '<p><a href="/berichte/{p0}">← To report</a></p><h1>{p1}</h1><dl '
        'class="facts"><dt>Sender</dt><dd>{p2}</dd><dt>Received</dt><dd>{p3}</dd><dt>Folder</d'
        't><dd>{p4}</dd></dl><section '
        'class="card"><p>{p5}</p>{p6}</section><h2>Events</h2><ul '
        'class="event-list">{p7}{p8}</ul><h2>Email</h2>{p9}{p10}'
    ),
    (
        '{p0} Mails im Zeitraum. Relevanzprüfung, Terminsuche und Reparaturen teilen sich '
        'ein Budget von höchstens 1,5 KI-Aufrufen je gezählter Mail innerhalb der '
        'Mailgrenze, abgerundet, insgesamt maximal 7500. Kleinere konfigurierte '
        'Grenzen gelten weiterhin.'
    ):
        (
        '{p0} emails in the time range. Relevance checks, event extraction and repairs share '
        'a budget of at most 1.5 AI calls per listed email within the mail limit, rounded down, '
        'and at most 7500 in total. Smaller configured limits still apply.'
    ),
    '<p class="meta">Noch keine Termine erkannt.</p>': '<p class="meta">No events detected yet.</p>',
    (
        '<details><summary>Mit anderem Thema neu bewerten</summary><form method="post" '
        'action="/berichte/{p0}/aktion" class="stack">{p1}<label>Neues Thema<textarea '
        'name="topic" minlength="10" maxlength="2000" '
        'required>{p2}</textarea></label><p>Geladene Mailtexte werden wiederverwendet. Die '
        'neue KI-Analyse beginnt erst nach deiner Bestätigung.</p><button '
        'class="button">Neuen Bericht vorbereiten</button></form></details>'
    ):
        (
        '<details><summary>Re-evaluate with a different topic</summary><form method="post" '
        'action="/berichte/{p0}/aktion" class="stack">{p1}<label>New topic<textarea '
        'name="topic" minlength="10" maxlength="2000" '
        'required>{p2}</textarea></label><p>Loaded email texts are reused. The new AI '
        'analysis starts only after your confirmation.</p><button class="button">Prepare new '
        'report</button></form></details>'
    ),
    (
        '<li><span><a href="/berichte/{p0}">{p1}</a><br><span class="meta">{p2} – {p3} · '
        '{p4} · {p5} von {p6} Mails</span></span></li>'
    ):
        (
        '<li><span><a href="/berichte/{p0}">{p1}</a><br><span class="meta">{p2} – {p3} · '
        '{p4} · {p5} of {p6} Mails</span></span></li>'
    ),
    '<h2>Termine</h2>{p0}{p1}': '<h2>Events</h2>{p0}{p1}',
    '<h2>Relevante Mails ohne Termin</h2><ul class="recent">{p0}</ul>':
        '<h2>Relevant Mails without event</h2><ul class="recent">{p0}</ul>',
    'Die KI konnte die Termine nicht auslesen. Bitte von Hand ergänzen.':
        'The AI could not read the events. Please add them manually.',
    '<p>Fristen: {p0}</p><h2>Relevanz und Themen</h2>': '<p>Deadlines: {p0}</p><h2>Relevance and topics</h2>',
    '<p>{p0}</p><p>Themen: {p1}</p>': '<p>{p0}</p><p>Topics: {p1}</p>',
    (
        '<li class="card">{p0}<form method="post" action="/berichte/{p1}/mail/{p2}" '
        'class="filters">{p3}<label>Termin<input name="title" maxlength="200" required '
        'value="{p4}"></label><label>Datum<input type="date" name="day" required '
        'value="{p5}"></label><label>Beginn<input type="time" name="start_time" '
        'value="{p6}"></label><label>Ende<input type="time" name="end_time" '
        'value="{p7}"></label><label>Ort<input name="location" maxlength="300" '
        'value="{p8}"></label><button class="button small">{p9}</button></form>{p10}</li>'
    ):
        (
        '<li class="card">{p0}<form method="post" action="/berichte/{p1}/mail/{p2}" '
        'class="filters">{p3}<label>Event<input name="title" maxlength="200" required '
        'value="{p4}"></label><label>Date<input type="date" name="day" required '
        'value="{p5}"></label><label>Start<input type="time" name="start_time" '
        'value="{p6}"></label><label>End<input type="time" name="end_time" '
        'value="{p7}"></label><label>Location<input name="location" maxlength="300" '
        'value="{p8}"></label><button class="button small">{p9}</button></form>{p10}</li>'
    ),
    (
        '<div class="table-scroll"><table class="report-events"><thead><tr><th>Nr.</th><th>Datum</th><th>Uhrzeit</th'
        '><th>Termin</th><th>Ort</th><th>Quelle</th><th>Hinweis</th></tr></thead><tbody>{p0}</'
        'tbody></table></div>'
    ):
        (
        '<div class="table-scroll"><table class="report-events"><thead><tr><th>No.</th><th>Date</th><th>Time</th><th'
        '>Event</th><th>Location</th><th>Source</th><th>Note</th></tr></thead><tbody>{p0}</tbo'
        'dy></table></div>'
    ),
    (
        '<li><span>{p0}<br><span class="meta">{p1}</span></span><form method="post" '
        'action="/berichte/{p2}/mail/{p3}">{p4}<button class="button small">Doch '
        'relevant</button></form></li>'
    ):
        (
        '<li><span>{p0}<br><span class="meta">{p1}</span></span><form method="post" '
        'action="/berichte/{p2}/mail/{p3}">{p4}<button class="button small">Relevant after '
        'all</button></form></li>'
    ),
    (
        '<p class="meta">Kosten in USD stammen aus den Angaben des Anbieters; fehlt eine '
        'Angabe, ist sie unbekannt, nicht null. Stromkosten sind eine Schätzung aus der '
        'eingestellten Leistung und dem Strompreis (überlappende Aufrufe einmal gezählt); '
        'Leerlauf, Hardware und andere Serverlast sind nicht enthalten. Die summierte '
        'Aufrufdauer ist keine Durchlaufzeit; die Durchlaufzeit je Mail steht darüber (ab '
        '6.1.6 erfasst).</p>'
    ):
        (
        '<p class="meta">Costs in USD come from the provider\'s fields; if a field is '
        'missing, it is unknown, not zero. Electricity costs are an estimate from the '
        'configured power and electricity price (overlapping calls counted once); idle time, '
        'hardware, and other server load are not included. The summed call duration is not '
        'elapsed time; the elapsed time per email is shown above (recorded from 6.1.6).</p>'
    ),
    '<p class="row-detail">Erneuter Versuch angefordert; die Mail wird beim nächsten Abruf verarbeitet.</p>':
        '<p class="row-detail">Retry requested; the email will be processed on the next fetch.</p>',
    '<p class="empty">Keine gespeicherte Mail passt zu dieser Suche.</p>':
        '<p class="empty">No stored email matches this search.</p>',
    '</ul><a class="button" href="/verlauf?q={p0}">Verlauf dieser Mail</a></section>':
        '</ul><a class="button" href="/verlauf?q={p0}">History of this email</a></section>',
    '<p>Themen: {p0}</p>': '<p>Topics: {p0}</p>',
    '<a class="button" href="/verlauf?{p0}">Vorherige Seite</a>':
        '<a class="button" href="/verlauf?{p0}">Previous page</a>',
    '<a class="button" href="/verlauf?{p0}">Weitere Ereignisse</a>':
        '<a class="button" href="/verlauf?{p0}">More events</a>',
    'Was mit Vorschlägen und Mails geschehen ist.': 'What happened to proposals and Mails.',
    'Von Mailhelp gespeicherte Mails durchsuchen.': 'Search Mails stored by Mailhelp.',
    (
        '<section class="card processing-path" aria-labelledby="verarbeitung-titel"><h2 '
        'id="verarbeitung-titel">So wurde diese Mail verarbeitet</h2><p '
        'class="meta">Analyserunde {p0} · aus gespeicherten Ergebnissen, ohne erneute '
        'Modellabfrage</p><ol class="path-steps">{p1}</ol>'
    ):
        (
        '<section class="card processing-path" aria-labelledby="verarbeitung-titel"><h2 '
        'id="verarbeitung-titel">How this email was processed</h2><p class="meta">Analysis '
        'round {p0} · from stored results, without a new model query</p><ol '
        'class="path-steps">{p1}</ol>'
    ),
    (
        '<details class="chart-section" id="diagramme" open '
        'data-fold-phone><summary><h2>Verlauf und Verteilung</h2></summary><div '
        'class="chart-grid-layout">'
    ):
        (
        '<details class="chart-section" id="diagramme" open '
        'data-fold-phone><summary><h2>History and distribution</h2></summary><div '
        'class="chart-grid-layout">'
    ),
    '<p><a href="{p0}">Zurück zur Fehlerliste</a></p>': '<p><a href="{p0}">Back to error list</a></p>',
    # 9.9.5: recheck after a recovered connection
    '{p0} (Profil {p1})': '{p0} (profile {p1})',
    '{p0} ist wieder erreichbar ({p1}).': '{p0} is reachable again ({p1}).',
    '{p0} erneut eingereiht.': '{p0} queued again.',
    'Zur Prüfung: {p0}, {p1}.': 'For review: {p0}, {p1}.',
    ' <a href="/abgleich">Vorschläge prüfen</a>': ' <a href="/abgleich">Review proposals</a>',
    # 9.9.3: failures grouped by cause
    'KI-Dienst': 'AI service',
    'Kalender und Aufgabenlisten': 'Calendars and task lists',
    'Benachrichtigung': 'Notification',
    'KI-Anfrage ungültig': 'AI request invalid',
    'KI-Zugang abgelehnt': 'AI access refused',
    'KI-Guthaben aufgebraucht': 'AI credit used up',
    'Ursache nicht zugeordnet': 'Cause not assigned',
    'Stufe: {p0}': 'Stage: {p0}',
    'Dienst: {p0}': 'Service: {p0}',
    'Postfach: {p0}': 'Mailbox: {p0}',
    'zuletzt {p0}': 'last {p0}',
    '<span class="badge">angezeigt</span>': '<span class="badge">shown</span>',
    '<p><a href="{p0}">Alle Fehler anzeigen</a></p>': '<p><a href="{p0}">Show all errors</a></p>',
    ('<section class="failure-groups" aria-labelledby="fehlergruppen">'
     '<h2 id="fehlergruppen">Fehler nach Ursache</h2>'):
        '<section class="failure-groups" aria-labelledby="fehlergruppen"><h2 id="fehlergruppen">Errors by cause</h2>',
    'Keine fehlgeschlagene Mail ist für diese Aktion offen.': 'No failed email is open for this action.',
    '<h1>Mailhelp einrichten: {p0}</h1><p>Schritt {p1} von {p3}</p>{p2}':
        '<h1>Set up Mailhelp: {p0}</h1><p>Stage {p1} of {p3}</p>{p2}',
    (
        '<p>Alle gespeicherten Auswahlen gemeinsam übernehmen?</p><button '
        'class="button">Ausgewählte Themen, Filter und Ordner ausdrücklich '
        'übernehmen</button>'
    ):
        (
        '<p>Apply all saved selections together?</p><button class="button">Explicitly apply '
        'selected topics, filters, and folders</button>'
    ),
    '<p>Diese Mail hat einen Verarbeitungsfehler; Ursache und Aktionen stehen oben im Fehlerbericht.</p>':
        '<p>This email has a processing error; cause and actions are shown above in the error report.</p>',
    '<dt>Thema</dt><dd>': '<dt>Topic</dt><dd>',
    '<span class="meta">Median je Mail {p0}</span>': '<span class="meta">Median per email {p0}</span>',
    (
        '<figure class="chart pipeline-figure" '
        'aria-labelledby="pipeline-title"><figcaption><span id="pipeline-title">Ablauf der '
        'Mailverarbeitung</span></figcaption>'
    ):
        (
        '<figure class="chart pipeline-figure" '
        'aria-labelledby="pipeline-title"><figcaption><span id="pipeline-title">Email '
        'processing flow</span></figcaption>'
    ),
    (
        '<details><summary>Werte als Tabelle</summary><div class="table-scroll" tabindex="0" '
        'role="region" aria-label="Wertetabelle: Ablauf der '
        'Mailverarbeitung"><table><thead><tr>'
    ):
        (
        '<details><summary>Values as table</summary><div class="table-scroll" tabindex="0" '
        'role="region" aria-label="Value table: Email processing flow"><table><thead><tr>'
    ),
    (
        '<h1>Vorschlag bearbeiten</h1><p>Zeiten als ISO-Datum oder ISO-Datum mit Uhrzeit '
        'eingeben. Bei Zeitumstellungen UTC-Offset angeben. Speichern legt nichts extern '
        'an.</p>'
    ):
        (
        '<h1>Edit suggestion</h1><p>Enter times as ISO date or ISO date with time. For '
        'daylight saving changes, specify UTC offset. Saving does not create anything '
        'externally.</p>'
    ),
    (
        '<section class="stack"><h2>Gespeicherte Mails dieses Absenders ({p0})</h2><div '
        'class="table-scroll" tabindex="0" role="region" aria-label="Gespeicherte '
        'Mails"><table><thead><tr><th>Betreff</th><th>Datum</th><th>Vorschläge</th></tr></thea'
        'd><tbody>{p1}</tbody></table></div></section>'
    ):
        (
        '<section class="stack"><h2>Saved Mails from this sender ({p0})</h2><div '
        'class="table-scroll" tabindex="0" role="region" aria-label="Saved '
        'Mails"><table><thead><tr><th>Subject</th><th>Date</th><th>Proposals</th></tr></thead>'
        '<tbody>{p1}</tbody></table></div></section>'
    ),
    (
        '<div class="actions"><form method="post" '
        'action="/lernen/absender-hinweis/uebernehmen"><input type="hidden" name="csrf" '
        'value="{p0}"><input type="hidden" name="key" value="{p1}"><input type="hidden" '
        'name="sender" value="{p2}"><input type="hidden" name="expected_hash" '
        'value="{p3}"><button class="button primary" type="submit">In Vorfilter '
        'aufnehmen</button></form><form method="post" '
        'action="/lernen/absender-hinweis/nicht-mehr-vorschlagen"><input type="hidden" '
        'name="csrf" value="{p4}"><input type="hidden" name="sender" value="{p5}"><button '
        'class="button" type="submit">Nicht mehr vorschlagen</button></form><p '
        'class="card-links"><a class="button link" '
        'href="/lernen/vorschlaege">Zurück</a></p></div>'
    ):
        (
        '<div class="actions"><form method="post" '
        'action="/lernen/absender-hinweis/uebernehmen"><input type="hidden" name="csrf" '
        'value="{p0}"><input type="hidden" name="key" value="{p1}"><input type="hidden" '
        'name="sender" value="{p2}"><input type="hidden" name="expected_hash" '
        'value="{p3}"><button class="button primary" type="submit">Add to '
        'prefilter</button></form><form method="post" '
        'action="/lernen/absender-hinweis/nicht-mehr-vorschlagen"><input type="hidden" '
        'name="csrf" value="{p4}"><input type="hidden" name="sender" value="{p5}"><button '
        'class="button" type="submit">Do not suggest again</button></form><p '
        'class="card-links"><a class="button link" '
        'href="/lernen/vorschlaege">Back</a></p></div>'
    ),
    '<section class="stack" id="absender-hinweise"><h2>Hinweise zu Absendern</h2>{p0}</section>':
        '<section class="stack" id="absender-hinweise"><h2>Sender hints</h2>{p0}</section>',
    (
        '<details class="stack" id="verworfene-hinweise"><summary>Zuvor verworfene '
        'Absender-Hinweise ({p0})</summary><ul>{p1}</ul></details>'
    ):
        (
        '<details class="stack" id="verworfene-hinweise"><summary>Previously dismissed '
        'sender hints ({p0})</summary><ul>{p1}</ul></details>'
    ),
    'Absender: {p0}': 'Sender: {p0}',
    (
        '<dl class="kpi-grid"><div class="kpi-tile"><dt>Annahmequote '
        'gesamt</dt><dd><strong>{p0}</strong> <span class="meta">({p1} von {p2} '
        'angenommen)</span></dd></div><div '
        'class="kpi-tile"><dt>Aufgaben</dt><dd><strong>{p3}</strong> <span '
        'class="meta">({p4} von {p5} angenommen)</span></dd></div><div '
        'class="kpi-tile"><dt>Termine</dt><dd><strong>{p6}</strong> <span class="meta">({p7} '
        'von {p8} angenommen)</span></dd></div>'
    ):
        (
        '<dl class="kpi-grid"><div class="kpi-tile"><dt>Overall acceptance '
        'rate</dt><dd><strong>{p0}</strong> <span class="meta">({p1} of {p2} '
        'accepted)</span></dd></div><div '
        'class="kpi-tile"><dt>Tasks</dt><dd><strong>{p3}</strong> <span class="meta">({p4} '
        'of {p5} accepted)</span></dd></div><div '
        'class="kpi-tile"><dt>Events</dt><dd><strong>{p6}</strong> <span class="meta">({p7} '
        'of {p8} accepted)</span></dd></div>'
    ),
    (
        '<div class="notice warn sender-hint"><p><strong>Hinweis zum Absender:</strong> '
        '{p0}</p><p class="card-links"><a class="button primary small" '
        'href="/lernen/absender-hinweis?sender={p1}">Ansehen</a></p></div>'
    ):
        (
        '<div class="notice warn sender-hint"><p><strong>Sender hint:</strong> {p0}</p><p '
        'class="card-links"><a class="button primary small" '
        'href="/lernen/absender-hinweis?sender={p1}">View</a></p></div>'
    ),
    (
        '<li><span>{p0}</span> <form method="post" '
        'action="/lernen/absender-hinweis/wieder-zulassen" style="display:inline;"><input '
        'type="hidden" name="csrf" value="{p1}"><input type="hidden" name="sender" '
        'value="{p2}"><button class="button small" type="submit">Wieder '
        'zulassen</button></form></li>'
    ):
        (
        '<li><span>{p0}</span> <form method="post" '
        'action="/lernen/absender-hinweis/wieder-zulassen" style="display:inline;"><input '
        'type="hidden" name="csrf" value="{p1}"><input type="hidden" name="sender" '
        'value="{p2}"><button class="button small" type="submit">Allow '
        'again</button></form></li>'
    ),
    (
        '<div class="kpi-tile"><dt>Wieder entfernt</dt><dd><strong>{p0}</strong> <span '
        'class="meta">({p1} Aufgaben, {p2} Termine)</span></dd></div>'
    ):
        (
        '<div class="kpi-tile"><dt>Removed again</dt><dd><strong>{p0}</strong> <span '
        'class="meta">({p1} tasks, {p2} events)</span></dd></div>'
    ),
    'Kein Absender angegeben.': 'No sender specified.',
    'Kein Hinweis für Absender „{p0}“ gefunden.': 'No hint found for sender “{p0}”.',
    (
        '<section class="card reanalysis" id="nachanalyse" '
        'aria-labelledby="nachanalyse-titel"><h2 id="nachanalyse-titel">Aufgabe oder Termin '
        'übersehen?</h2>'
    ):
        (
        '<section class="card reanalysis" id="nachanalyse" '
        'aria-labelledby="nachanalyse-titel"><h2 id="nachanalyse-titel">Missed a task or '
        'event?</h2>'
    ),
    (
        '<p class="meta">Die Übernahme legt nichts an. Jeder Vorschlag braucht danach deine '
        'Bestätigung.</p><button class="button primary" type="submit">Ergebnis '
        'übernehmen</button></form>'
    ):
        (
        '<p class="meta">Applying does not create anything. Afterward, each proposal needs '
        'your confirmation.</p><button class="button primary" type="submit">Apply '
        'result</button></form>'
    ),
    '<p>Übernommen. Die Vorschläge warten auf deine Bestätigung.</p>':
        '<p>Applied. The proposals are waiting for your confirmation.</p>',
    'Kein anderer Vorschlag steht mehr zum Vergleich an.': 'No other Proposal remains for comparison.',
    'Dieser Vorschlag steht nicht mehr zum Abgleich an.': 'This Proposal is no longer available for Review.',
    (
        '<p>Fügt die Angaben aus „{p0}“ zu „{p1}“ hinzu. Es entsteht kein zweiter Eintrag; '
        'den ergänzten Vorschlag bestätigst du danach unter Offen.</p>'
    ):
        (
        '<p>Adds the Fields from “{p0}” to “{p1}”. No second entry is created; you then '
        'confirm the supplemented Proposal under Open.</p>'
    ),
    (
        '<div class="confirm-bar"><p role="status" data-rule-count>{p0}</p><p>Im nächsten '
        'Schritt siehst du deine bearbeiteten Änderungen vor der Bestätigung.</p><button '
        'class="button" type="submit">Ausgewählte Änderungen prüfen</button></div><script '
        'src="/static/learning.js" defer></script>'
    ):
        (
        '<div class="confirm-bar"><p role="status" data-rule-count>{p0}</p><p>In the next '
        'Stage you will see your edited changes before confirmation.</p><button '
        'class="button" type="submit">Review selected changes</button></div><script '
        'src="/static/learning.js" defer></script>'
    ),
    '<fieldset class="rule-decision"><legend>Entscheidung zu diesem Vorschlag</legend>':
        '<fieldset class="rule-decision"><legend>Decision on this Proposal</legend>',
    (
        '<details><summary>Vollständiges Themen-YAML bearbeiten (optional)</summary><label '
        'for="rule-{p0}-yaml">YAML ersetzt die Feldwerte vollständig</label><textarea '
        'id="rule-{p1}-yaml" name="yaml-{p2}" '
        'rows="8">{p3}</textarea></details></section></div></section>'
    ):
        (
        '<details><summary>Edit complete topic YAML (optional)</summary><label '
        'for="rule-{p0}-yaml">YAML completely replaces the field values</label><textarea '
        'id="rule-{p1}-yaml" name="yaml-{p2}" '
        'rows="8">{p3}</textarea></details></section></div></section>'
    ),
    (
        '<p>Eine bereits bestätigte lokale Übernahme ist unvollständig. Fortsetzen prüft '
        'alle Dateirevisionen erneut und startet keinen KI-Aufruf.</p><label><input '
        'type="checkbox" name="confirm" value="yes" required> Bereits bestätigte Übernahme '
        'ausdrücklich abschließen</label><button class="button" type="submit">Übernahme '
        'abschließen</button>'
    ):
        (
        '<p>An already confirmed local takeover is incomplete. Continuing checks all file '
        'revisions again and does not start an AI call.</p><label><input type="checkbox" '
        'name="confirm" value="yes" required> Explicitly complete already confirmed '
        'takeover</label><button class="button" type="submit">Complete takeover</button>'
    ),
    (
        'Ausgewählte Regeländerungen ausdrücklich bestätigen</label><button '
        'class="button">Geprüfte Änderungen übernehmen</button>'
    ):
        'Explicitly confirm selected rule changes</label><button class="button">Apply reviewed changes</button>',
    'Verwerfen ausdrücklich bestätigen</label><button class="button">Vorschläge verwerfen</button>':
        'Explicitly confirm dismissal</label><button class="button">Dismiss proposals</button>',
    '<div class="rule-diff"><section><h4>Bisherige Regel und Vorschlag</h4>':
        '<div class="rule-diff"><section><h4>Previous rule and proposal</h4>',
    (
        '<section class="rule-final"><h1>Bearbeitete Änderungen prüfen</h1><p>Dieser '
        'Vergleich zeigt die tatsächlich ausgewählten Feld- oder YAML-Werte. Noch wurden '
        'keine Themenregeln gespeichert.</p>'
    ):
        (
        '<section class="rule-final"><h1>Review edited changes</h1><p>This comparison shows '
        'the actually selected field or YAML values. No topic rules have been saved yet.</p>'
    ),
    (
        '<p><label><input type="checkbox" name="omit_{p0}" value="yes"> Ausnehmen: {p1} · '
        '{p2} · ID {p3}, Version {p4}</label> <a href="/vorschlag/{p5}/{p6}">Einzeln '
        'bearbeiten</a></p>'
    ):
        (
        '<p><label><input type="checkbox" name="omit_{p0}" value="yes"> Exclude: {p1} · {p2} '
        '· ID {p3}, Version {p4}</label> <a href="/vorschlag/{p5}/{p6}">Edit '
        'individually</a></p>'
    ),
    '<button class="button primary" name="action" value="confirm">Alle {p0} Termine anlegen</button>':
        '<button class="button primary" name="action" value="confirm">Create all {p0} events</button>',
    '<p>Vor der Anlage müssen die offenen Fragen aller ausgewählten Termine geklärt sein.</p>':
        '<p>Before creation, the open questions of all selected events must be resolved.</p>',
    (
        '<h1>Terminserie: {p0}</h1><p>Jede Zeile zeigt die freizugebende Vorschlagsversion. '
        'Ausnahmen auswählen und die Auswahl aktualisieren. Jeder Termin kann auch einzeln '
        'bearbeitet werden.</p>'
    ):
        (
        '<h1>Event series: {p0}</h1><p>Each row shows the proposal version to be approved. '
        'Select exceptions and update the selection. Each event can also be edited '
        'individually.</p>'
    ),
    'Terminserie': 'Event series',
    '<h1>Änderung bestätigen</h1><h2>{p0}</h2><p>{p1}</p>': '<h1>Confirm change</h1><h2>{p0}</h2><p>{p1}</p>',
    'Inhaltslogging speichert vollständige LLM-Inhalte einschließlich Maildaten.':
        'Content logging stores complete LLM content including email data.',
    'Produktivbetrieb: ausdrücklich bestätigte Aktionen können extern angelegt werden.':
        'Production mode: explicitly confirmed actions can be created externally.',
    (
        'Mailhelp startet nach dem kontrollierten Stopp neu. Anschließend <a '
        'href="/">Weboberfläche erneut öffnen</a>.'
    ):
        'Mailhelp restarts after the controlled stop. Then <a href="/">open the web interface again</a>.',
    (
        '</p><h1>{p0}</h1></div><p><a href="/themen?art={p1}">Zur '
        'Themenübersicht</a></p><p>Geltungsbereich: {p2}</p>'
    ):
        '</p><h1>{p0}</h1></div><p><a href="/themen?art={p1}">Back to topic overview</a></p><p>Scope: {p2}</p>',
    '<details><summary>Erweitert</summary><p>Themen-YAML nur zum Lesen und Kopieren.</p><pre>':
        '<details><summary>Advanced</summary><p>Topic YAML for reading and copying only.</p><pre>',
    'Thema bearbeiten': 'Edit topic',
    (
        '</p><h1>Änderung prüfen</h1><p>Bisherige und neue Regel im Vergleich. Gespeichert '
        'wird erst nach deiner ausdrücklichen Bestätigung.</p></div><p>Themen-ID: '
        '<code>{p0}</code></p>'
    ):
        (
        '</p><h1>Review change</h1><p>Previous and new rule in comparison. Saving occurs '
        'only after your explicit confirmation.</p></div><p>Topic ID: <code>{p0}</code></p>'
    ),
    '<p>Themen-ID: <code>{p0}</code></p>': '<p>Topic ID: <code>{p0}</code></p>',
    (
        '</p><h1>Keine Änderung</h1><p>Es gibt nichts zu bestätigen.</p></div><p><a '
        'href="/themen">Zur Themenübersicht</a></p>'
    ):
        (
        '</p><h1>No change</h1><p>There is nothing to confirm.</p></div><p><a '
        'href="/themen">Back to topic overview</a></p>'
    ),
    (
        '</nav><div class="topic-toolbar"><form method="get" action="/themen" '
        'id="topic-filter"><input type="hidden" name="art" value="{p0}"><div '
        'class="topic-search"><label for="topic-query">Themen durchsuchen</label><input '
        'id="topic-query" name="suche" value="{p1}" maxlength="80" type="search"></div><div '
        'class="topic-state"><label for="topic-status">Status filtern</label><select '
        'id="topic-status" name="status">'
    ):
        (
        '</nav><div class="topic-toolbar"><form method="get" action="/themen" '
        'id="topic-filter"><input type="hidden" name="art" value="{p0}"><div '
        'class="topic-search"><label for="topic-query">Search topics</label><input '
        'id="topic-query" name="suche" value="{p1}" maxlength="80" type="search"></div><div '
        'class="topic-state"><label for="topic-status">Filter status</label><select '
        'id="topic-status" name="status">'
    ),
    (
        '</select></div><button class="button">Themen suchen</button></form><a class="button '
        'primary topic-new" href="/themen/{p0}/neu">Neues Thema</a></div>'
    ):
        (
        '</select></div><button class="button">Search topics</button></form><a class="button '
        'primary topic-new" href="/themen/{p0}/neu">New topic</a></div>'
    ),
    (
        '<p role="status" id="topic-count" aria-live="polite">{p0} von {p1} Themen '
        'angezeigt.</p><p id="topic-empty"{p2}>Keine passenden Themen.</p><table '
        'class="topic-table"><caption>Themenübersicht</caption><thead><tr><th '
        'scope="col">Thema</th><th scope="col">Status</th><th '
        'scope="col">Geltungsbereich</th><th scope="col">Beispiele / Ausschlüsse</th><th '
        'scope="col">Beschreibung</th><th scope="col" class="topic-action"><span '
        'class="visually-hidden">Bearbeiten</span></th></tr></thead><tbody>'
    ):
        (
        '<p role="status" id="topic-count" aria-live="polite">{p0} of {p1} topics '
        'shown.</p><p id="topic-empty"{p2}>No matching topics.</p><table '
        'class="topic-table"><caption>Topic overview</caption><thead><tr><th '
        'scope="col">Topic</th><th scope="col">Status</th><th scope="col">Scope</th><th '
        'scope="col">Examples / Exclusions</th><th scope="col">Description</th><th '
        'scope="col" class="topic-action"><span '
        'class="visually-hidden">Edit</span></th></tr></thead><tbody>'
    ),
    (
        '</tbody></table><details class="topic-guidance"><summary>Hinweise und '
        'Lernen</summary><p>Themen auf einen Blick. Deaktivieren statt löschen; Änderungen '
        'gelten für neue Analysen.</p><p>{p0}</p></details><p><a '
        'href="/lernen/entscheidungen">Aus Entscheidungen lernen</a></p><script '
        'src="/static/topics.js" defer></script>'
    ):
        (
        '</tbody></table><details class="topic-guidance"><summary>Notes and '
        'Learning</summary><p>Topics at a glance. Deactivate instead of delete; changes '
        'apply to new analyses.</p><p>{p0}</p></details><p><a '
        'href="/lernen/entscheidungen">Learn from decisions</a></p><script '
        'src="/static/topics.js" defer></script>'
    ),
    'Themen': 'Topics',
    (
        'Mailhelp läuft bereits mit diesem Datenverzeichnis: {directory}\nDie laufende '
        'Instanz zuerst beenden (Weboberfläche: Beenden, oder Strg+C in ihrem Terminal) und '
        'Mailhelp dann erneut starten.'
    ):
        (
        'Mailhelp is already running with this data directory: {directory}\nStop the running '
        'instance first (web interface: Stop, or Ctrl+C in its terminal), then start '
        'Mailhelp again.'
    ),
    (
        'Konfigurationsdatei fehlt: {path}\nMailhelp erwartet config.yaml und prompts.yaml im '
        'Konfigurationsverzeichnis {directory}.\nAls Vorlage config.example.yaml aus dem '
        'Mailhelp-Verzeichnis nach config.yaml kopieren und anpassen; prompts.yaml liegt dem '
        'Projekt bei. Ein anderes Verzeichnis wählt --config-directory.'
    ):
        (
        'Configuration file missing: {path}\nMailhelp expects config.yaml and prompts.yaml in '
        'the configuration directory {directory}.\nCopy config.example.yaml from the Mailhelp '
        'directory to config.yaml and edit it; prompts.yaml is included in the project. Use '
        '--config-directory to choose another directory.'
    ),
    (
        '{directory} ist ein Demo-Verzeichnis. Die Demo mit mailhelp --demo starten; für den '
        'normalen Betrieb ein eigenes Konfigurationsverzeichnis verwenden.'
    ):
        (
        '{directory} is a demo directory. Start the demo with mailhelp --demo; use a '
        'separate configuration directory for normal operation.'
    ),
    'Zählt die Mails des Zeitraums …': 'Counts the mails in the time range …',
    'automatische Mail': 'automatic email',
    'ohne Vorschlag': 'without proposal',
    'allem – auch Mailtext und Anhänge': 'everything – including email text and attachments',
    'nur Absender, Betreff und Zusammenfassung': 'only sender, subject and summary',
    'Möchtest du alle {n} fehlgeschlagenen Mails erneut zur Verarbeitung einreihen?':
        'Do you want to queue all {n} failed mails for processing again?',
    'Möchtest du alle {n} fehlgeschlagenen Mails als nicht verarbeitet ablegen?':
        'Do you want to mark all {n} failed mails as unprocessed?',
    'Kalender und Aufgaben': 'Calendar and tasks',
    'Seite wurde aktualisiert, bitte erneut bestätigen.': 'The page was refreshed; please confirm again.',
    'Mailinhalt aufbewahren (Tage, disabled oder unlimited)': 'Retain email content (days, disabled or unlimited)',
    'Link „Original-Mail öffnen“ öffnet': 'The “Open original email” link opens',
    'Automatisch (Gmail-Server: Gmail im Browser, sonst Apple Mail)':
        'Automatic (Gmail server: Gmail in browser, otherwise Apple Mail)',
    'Gmail im Browser': 'Gmail in browser',
    'Quelle (Link zur Mail)': 'Source (link to email)',
    (
        'Der Code steht im aufrufenden Terminal von <code>mailhelp --pair</code> (bei '
        'Docker: <code>docker compose exec mailhelp mailhelp --pair --config-directory '
        '/config</code>).'
    ):
        (
        'The code is shown in the terminal that invoked <code>mailhelp --pair</code> (for '
        'Docker: <code>docker compose exec mailhelp mailhelp --pair --config-directory '
        '/config</code>).'
    ),
    'Code aus der Mailhelp-Konsole': 'Code from the Mailhelp console',
    'Am lokalen Host mailhelp --pair starten und den Einmalcode hier eingeben.':
        'Start mailhelp --pair on the local host and enter the one-time code here.',
    'Die Mail wurde inzwischen erneut ausgewertet.': 'The email has since been re-evaluated.',
    'Die Mail wurde inzwischen erneut ausgewertet. Bitte die Seite neu laden.':
        'The email has since been re-evaluated. Please reload the page.',
    'Die Mail wird gerade noch verarbeitet.': 'The email is still being processed.',
    'Das Formular gehört zu einer anderen Mail. Bitte die Seite neu laden.':
        'The form belongs to a different email. Please reload the page.',
    'Die Mail ist nicht mehr vorhanden.': 'The email no longer exists.',
    'Neu – wird als unbestätigter Vorschlag übernommen': 'New – applied as an unconfirmed proposal',
    'Vorschlag abgelehnt': 'Proposal rejected',
    'Bestätigt ohne Thema': 'Confirmed without topic',
    'Verwerfen – nicht wieder vorschlagen': 'Dismiss – do not propose again',
    'Neues Thema': 'New topic',
    'Mailtexte aufbewahren (Tage)': 'Retain email texts (days)',
    'Verlauf aufbewahren (Tage)': 'Retain history (days)',
    'CalDAV-Kalender (Adresse)': 'CalDAV calendar (address)',
    'CalDAV-Aufgabenliste (Adresse)': 'CalDAV task list (address)',
    'Höchstgröße je Mail (Bytes)': 'Maximum size per email (bytes)',
    'Mails je Abrufdurchlauf': 'Mails per fetch run',
    'Bildauswertung: Bilder je Mail': 'Image evaluation: images per email',
    'Tagesüberblick: Termine': 'Daily overview: events',
    'Tagesüberblick: Aufgaben': 'Daily overview: tasks',
    'CalDAV-Aufgaben (VTODO)': 'CalDAV tasks (VTODO)',
    'Mailabruf': 'Email fetch',
    'Antworten und Termine': 'Replies and events',
    'Termindauern und Vorschlagsabgleich': 'Event durations and proposal review',
    'Ältere Mails nicht verarbeiten vor (ISO 8601; null: keine Grenze)':
        'Do not process older Mails before (ISO 8601; null: no limit)',
    'VAPID-Kontaktadresse (mailto:name@domain)': 'VAPID contact address (mailto:name@domain)',
    'Die Bestätigung war unvollständig. Bitte hier erneut bestätigen.':
        'The confirmation was incomplete. Please confirm again here.',
    'Relevante Themen': 'Relevant topics',
    'Woran erkennt man das Thema? Höchstens 1000 Zeichen.': 'How is the topic recognized? Maximum 1000 characters.',
    (
        'Abstand zwischen Mailabrufen: 5–86400 Sekunden. 60 prüft etwa jede Minute, 300 etwa '
        'alle fünf Minuten. Kleinere Werte erkennen neue Mails früher, größere entlasten den '
        'Mailserver. Ein laufender Durchlauf kann den nächsten Abruf verzögern.'
    ):
        (
        'Interval between email retrievals: 5–86400 seconds. 60 checks about every minute, '
        '300 about every five minutes. Smaller values detect new Mails earlier, larger '
        'values reduce load on the mail server. A running pass can delay the next retrieval.'
    ),
    (
        'ja (true) aktiviert den Trockenlauf: bestätigte Kalender- und Todoist-Aktionen '
        'werden simuliert; Testdaten werden getrennt gespeichert. nein (false) aktiviert '
        'echte Schreibaktionen nach ausdrücklicher Bestätigung. Der Trockenlauf verhindert '
        'nicht sämtliche Netzwerkzugriffe, etwa Mailabruf und KI-Aufrufe.'
    ):
        (
        'yes (true) activates dry run: confirmed calendar and Todoist actions are simulated; '
        'test data is stored separately. no (false) activates real write actions after '
        'explicit confirmation. The dry run does not prevent all network access, such as '
        'email retrieval and AI calls.'
    ),
    (
        'ID des Todoist-Projekts für neue Aufgabenvorschläge, nicht dessen Anzeigename. Eine '
        'andere ID lenkt neue Vorschläge in ein anderes Projekt; bestehende Aufgaben werden '
        'nicht verschoben. Nicht leer, höchstens 500 Zeichen. Die Anlage erfordert weiterhin '
        'deine ausdrückliche Bestätigung.'
    ):
        (
        'ID of the Todoist project for new task proposals, not its display name. A different '
        'ID directs new proposals to another project; existing tasks are not moved. Not '
        'empty, at most 500 characters. Creation still requires your explicit confirmation.'
    ),
    (
        'ID des Zielkalenders für neue Terminvorschläge. primary bezeichnet den '
        'Hauptkalender; eine konkrete Kalender-ID wählt einen anderen zugänglichen Kalender. '
        'Bestehende Termine werden nicht verschoben. Nicht leer, höchstens 500 Zeichen. Die '
        'Anlage erfordert weiterhin deine ausdrückliche Bestätigung.'
    ):
        (
        'ID of the target calendar for new event proposals. primary denotes the main '
        'calendar; a specific calendar ID selects another accessible calendar. Existing '
        'events are not moved. Not empty, at most 500 characters. Creation still requires '
        'your explicit confirmation.'
    ),
    (
        'ja (true) erlaubt vollständige KI-Anfragen im separaten KI-Log, sofern dieses '
        'aktiviert ist. Das kann Prompts und private Mailinhalte speichern und benötigt mehr '
        'Speicher. nein (false) lässt die vollständigen Anfrageinhalte weg. Bereits '
        'geschriebene Logs werden dadurch nicht gelöscht.'
    ):
        (
        'yes (true) allows complete AI requests in the separate AI log, provided it is '
        'enabled. This can store prompts and private email content and requires more '
        'storage. no (false) omits the complete request content. Logs already written are '
        'not deleted by this.'
    ),
    (
        'Vollständige https-Adresse der CalDAV-Aufgabenliste (VTODO), z. B. '
        'https://cloud.example.org/remote.php/dav/calendars/anna/tasks/. Bei Apple '
        'Erinnerungen eine Adresse unter https://caldav.icloud.com. Bestehende Einträge '
        'werden nicht verschoben. Die Anlage erfordert weiterhin deine ausdrückliche '
        'Bestätigung.'
    ):
        (
        'Full https address of the CalDAV task list (VTODO), e.g. '
        'https://cloud.example.org/remote.php/dav/calendars/anna/tasks/. For Apple '
        'Reminders, an address under https://caldav.icloud.com. Existing entries are not '
        'moved. Creation still requires your explicit confirmation.'
    ),
    (
        'Numerische ID des Chats, in den Mailhelp schreibt; bei einem Privatchat meist '
        'gleich der Benutzer-ID. Eine falsche ID führt zu Zustellfehlern; Diagnose und '
        '--check-access melden sie und nennen gefundene Chats.'
    ):
        (
        'Numeric ID of the chat to which Mailhelp writes; for a private chat usually the '
        'same as the user ID. A wrong ID leads to delivery errors; diagnostics and '
        '--check-access report it and name found chats.'
    ),
    (
        'ja (true) lässt Bildanhänge und gescannte PDFs vom KI-Modell lesen (Schritt '
        'vision_ocr in prompts.yaml), damit Termine und Aufgaben darin erkannt werden; die '
        'Bilder werden dafür übertragen und verursachen Kosten. nein (false) wertet nur Text '
        'aus.'
    ):
        (
        'yes (true) lets the AI model read image attachments and scanned PDFs (Stage '
        'vision_ocr in prompts.yaml) so that Events and Tasks in them are detected; the '
        'images are transmitted for this and incur costs. no (false) evaluates only text.'
    ),
    (
        'ja (true) nimmt die heutigen Termine des Zielkalenders in den Tagesüberblick auf. '
        'nein (false) lässt sie weg. Wirkt nur bei aktiviertem Tagesüberblick.'
    ):
        (
        "yes (true) includes today's Events of the target calendar in the daily overview. no "
        '(false) omits them. Only effective when the daily overview is enabled.'
    ),
    (
        'ja (true) nimmt fällige Aufgaben der Aufgabenliste in den Tagesüberblick auf. nein '
        '(false) lässt sie weg. Wirkt nur bei aktiviertem Tagesüberblick.'
    ):
        (
        'yes (true) includes due Tasks of the task list in the daily overview. no (false) '
        'omits them. Only effective when the daily overview is enabled.'
    ),
    (
        'ja (true) exportiert auch relevante Mails ohne erkannte Termine. nein (false) '
        'exportiert nur Mails mit erkannten Terminen.'
    ):
        (
        'yes (true) also exports relevant Mails without detected Events. no (false) exports '
        'only Mails with detected Events.'
    ),
    (
        'Todoist: Zusätzliche Wiederholungen bei wiederholbaren Dienstfehlern: 0–10. 0 '
        'bedeutet nur den ersten Versuch, 2 erlaubt bis zu drei Versuche insgesamt. Mehr '
        'Wiederholungen können vorübergehende Fehler überbrücken, erhöhen aber Laufzeit und '
        'gegebenenfalls Kosten. Unklare externe Schreibresultate werden vor einer erneuten '
        'Anlage abgeglichen.'
    ):
        (
        'Todoist: Additional retries for retryable service errors: 0–10. 0 means only the '
        'first attempt, 2 allows up to three attempts in total. More retries can bridge '
        'temporary errors, but increase runtime and possibly costs. Unclear external write '
        'results are reconciled before a new creation.'
    ),
    (
        'Todoist: Erste Wartezeit vor einem Wiederholungsversuch: 0–30 Sekunden. 0 wartet '
        'zunächst nicht; größere Werte lassen dem Dienst mehr Erholungszeit. Weitere '
        'Wartezeiten steigen bis zur längsten Wartezeit. Ohne Wiederholungen hat dieser Wert '
        'keine Wirkung.'
    ):
        (
        'Todoist: Initial wait time before a retry: 0–30 seconds. 0 means no initial wait; '
        'larger values give the service more recovery time. Subsequent wait times increase '
        'up to the longest wait time. Without retries, this value has no effect.'
    ),
    (
        'Todoist: Obergrenze der Wartezeit zwischen Wiederholungsversuchen: 0–60 Sekunden '
        'und mindestens so groß wie die erste Wartezeit. Größere Werte erlauben längere '
        'Pausen, kleinere begrenzen die Verzögerung. Ohne Wiederholungen hat dieser Wert '
        'keine Wirkung.'
    ):
        (
        'Todoist: Upper limit of the wait time between retries: 0–60 seconds and at least as '
        'large as the initial wait time. Larger values allow longer pauses, smaller values '
        'limit the delay. Without retries, this value has no effect.'
    ),
    (
        'CalDAV: Zusätzliche Wiederholungen bei wiederholbaren Dienstfehlern: 0–10. 0 '
        'bedeutet nur den ersten Versuch, 2 erlaubt bis zu drei Versuche insgesamt. Mehr '
        'Wiederholungen können vorübergehende Fehler überbrücken, erhöhen aber Laufzeit und '
        'gegebenenfalls Kosten. Unklare externe Schreibresultate werden vor einer erneuten '
        'Anlage abgeglichen.'
    ):
        (
        'CalDAV: Additional retries for retryable service errors: 0–10. 0 means only the '
        'first attempt, 2 allows up to three attempts total. More retries can bridge '
        'temporary errors but increase runtime and possibly costs. Unclear external write '
        'results are reconciled before a new creation.'
    ),
    (
        'CalDAV: Erste Wartezeit vor einem Wiederholungsversuch: 0–30 Sekunden. 0 wartet '
        'zunächst nicht; größere Werte lassen dem Dienst mehr Erholungszeit. Weitere '
        'Wartezeiten steigen bis zur längsten Wartezeit. Ohne Wiederholungen hat dieser Wert '
        'keine Wirkung.'
    ):
        (
        'CalDAV: Initial wait time before a retry: 0–30 seconds. 0 does not wait initially; '
        'larger values give the service more recovery time. Further wait times increase up '
        'to the longest wait time. Without retries, this value has no effect.'
    ),
    (
        'CalDAV: Obergrenze der Wartezeit zwischen Wiederholungsversuchen: 0–60 Sekunden und '
        'mindestens so groß wie die erste Wartezeit. Größere Werte erlauben längere Pausen, '
        'kleinere begrenzen die Verzögerung. Ohne Wiederholungen hat dieser Wert keine '
        'Wirkung.'
    ):
        (
        'CalDAV: Upper limit of wait time between retries: 0–60 seconds and at least as '
        'large as the initial wait time. Larger values allow longer pauses, smaller ones '
        'limit the delay. Without retries, this value has no effect.'
    ),
    (
        'Gesamtzahl der Versuche beim Überarbeiten eines Vorschlags: 1–20, einschließlich '
        'des ersten Versuchs. 1 erlaubt keinen erneuten Versuch; 3 erlaubt bis zu drei '
        'Versuche. Höhere Werte können vorübergehende KI-Fehler auffangen, verlängern aber '
        'die Verarbeitung und können mehr KI-Aufrufe verursachen.'
    ):
        (
        'Total number of attempts when revising a suggestion: 1–20, including the first '
        'attempt. 1 allows no retry; 3 allows up to three attempts. Higher values can absorb '
        'temporary AI errors, but lengthen processing and can cause more AI calls.'
    ),
    (
        'Wartezeit vor einem erneuten Versuch beim Überarbeiten eines Vorschlags: 1–86400 '
        'Sekunden. 60 bedeutet eine Minute, 300 fünf Minuten. Größere Werte geben dem Dienst '
        'mehr Erholungszeit und verzögern die Fortsetzung. Wenn nur ein Versuch erlaubt ist, '
        'entsteht keine Wiederholung.'
    ):
        (
        'Wait time before a retry when revising a suggestion: 1–86400 seconds. 60 means one '
        'minute, 300 five minutes. Larger values give the service more recovery time and '
        'delay continuation. If only one attempt is allowed, no retry occurs.'
    ),
    'ignorierter Absender': 'Ignored sender',
    'Kalenderdienst': 'Calendar service',
    'Aufgabendienst': 'Task service',
    'Todoist-Projekt-ID': 'Todoist project ID',
    'CalDAV-Kalenderadresse': 'CalDAV calendar address',
    'CalDAV-Aufgabenadresse': 'CalDAV task address',
    'Outlook-Kalender-ID': 'Outlook calendar ID',
    'caldav': 'caldav',
    'Apple Mail (message://)': 'Apple Mail (message://)',
    'self_mail': 'self_mail',
    'Themen-ID': 'Topic ID',
    'Maximale Mailgröße (Bytes)': 'Maximum email size (bytes)',
    'Todoist': 'Todoist',
    'CalDAV': 'CalDAV',
    'Todoist-Projekt': 'Todoist project',
    'Outlook-Kalender': 'Outlook calendar',
    'CalDAV (Nextcloud, iCloud, …)': 'CalDAV (Nextcloud, iCloud, …)',
    'Mailabruf und Betrieb': 'Email fetch and operation',
    'Ausschlussthemen': 'Exclusion topics',
    (
        'Lokale Vorschläge und Quellen vergleichen. Übernehmen legt nichts extern an; eine '
        'neue Version muss separat bestätigt werden.'
    ):
        (
        'Compare local proposals and sources. Applying changes creates nothing externally; a '
        'new version must be confirmed separately.'
    ),
    (
        'Nur dieser Vorschlag und die Vorschläge, mit denen Mailhelp ihn verwechseln könnte. '
        'Übernehmen legt nichts extern an; eine neue Version muss separat bestätigt werden.'
    ):
        (
        'Only this proposal and proposals Mailhelp might confuse it with. Applying changes '
        'creates nothing externally; a new version must be confirmed separately.'
    ),
    ' auf deine Bestätigung': ' for your confirmation',
    ' von {p0} ausgewählten Mails': ' of {p0} selected emails',
    '; {p0} gleichartige Ablehnungen nur als Anzahl übertragen':
        '; {p0} similar rejections transmitted only as a count',
    'Absender durch deine Ausschlussregel gefiltert.': 'Sender filtered by your exclusion rule.',
    'Alle Vorschläge dieser Mail sind entschieden.': 'All proposals for this email have been decided.',
    'Aufgaben · {p0} · {p1}': 'Tasks · {p0} · {p1}',
    'Ausgelassen, weil die Mail als irrelevant gilt.': 'Omitted because the email is considered irrelevant.',
    'Die Mail wird noch vorbereitet.': 'The email is still being prepared.',
    'Die Mail überschreitet die Größen- oder Teilegrenze.': 'The email exceeds the size or part limit.',
    'Doppelt empfangen; es gilt die zuerst verarbeitete Mail.': 'Received twice; the first processed email applies.',
    'Erkannt: {p0}, kein Termin.': 'Detected: {p0}, no event.',
    'Erkannt: {p0}, keine Aufgabe.': 'Detected: {p0}, no task.',
    'Kein Vorschlag; die Gründe werden nicht mehr vollständig aufbewahrt.':
        'No proposal; the reasons are no longer fully retained.',
    'Keine Aufgabe und kein Termin erkannt; die Mail gilt als Information ohne Handlungsbedarf.':
        'No task and no event detected; the email is considered information requiring no action.',
    'Mail empfangen und gelesen.': 'Email received and read.',
    'Möglicherweise doppelt empfangen; Mailhelp hat sie vorsorglich einzeln geprüft.':
        'Possibly received twice; Mailhelp checked it individually as a precaution.',
    'Nicht ausgewertet, weil die Mail doppelt empfangen wurde.':
        'Not evaluated because the email was received twice.',
    (
        'Rückkehr nicht vorbereitet: {p0} „Erneut prüfen“-Aktion(en) warten noch. Mailhelp '
        'kurz laufen lassen und erneut versuchen.'
    ):
        'Return not prepared: {p0} “Check again” action(s) still waiting. Let Mailhelp run briefly and try again.',
    'The stored processing path of one mail, step by step, with fixed texts.':
        'The stored processing path of one mail, step by step, with fixed texts.',
    'Vorschlag braucht': 'Proposal needs',
    'Vorschlag wartet': 'Proposal waiting',
    'Wartet auf deine Entscheidung, ob die Mail relevant ist.':
        'Waiting for your decision on whether the email is relevant.',
    'mögliche Aufgabe': 'possible task',
    'mögliche Aufgaben': 'possible tasks',
    'mögliche Termine': 'possible events',
    'möglichen Termin': 'possible event',
    '{p0} Mails, davon {p1} relevant': '{p0} emails, of which {p1} are relevant',
    '{p0} nicht bestätigt oder Anforderung veraltet.': '{p0} not confirmed or request outdated.',
    'VIP-Absender: ': 'VIP sender: ',
    (
        'Mailhelp wurde während der Antwort beendet. Die Frage wird nicht automatisch erneut '
        'gesendet; ein bereits begonnener Aufruf kann trotzdem Kosten verursacht haben.'
    ):
        (
        'Mailhelp stopped while answering. The question will not be sent again '
        'automatically; a call that had already started may still have incurred costs.'
    ),
    '<p><a href="/mail/{p0}">Bearbeitete Mail öffnen</a></p>': '<p><a href="/mail/{p0}">Open edited email</a></p>',
    (
        '<section class="card status-summary"><p>{p0}</p><p><a class="button" '
        'href="/dienst/selbsttest">Verbindungen lesend prüfen</a> <a class="button" '
        'href="/">Offene Entscheidungen bearbeiten</a></p><p class="meta">„Verbunden“ '
        'bezeichnet nur die Verbindung zwischen Browser und Mailhelp. Kalender, '
        'Aufgabenanbieter und Mailzugänge sind damit nicht geprüft.</p></section>'
    ):
        (
        '<section class="card status-summary"><p>{p0}</p><p><a class="button" '
        'href="/dienst/selbsttest">Check connections without writing</a> <a class="button" '
        'href="/">Review open decisions</a></p><p class="meta">“Connected” refers only to '
        'the connection between your browser and Mailhelp. Calendars, task services and mail '
        'accounts have not been checked.</p></section>'
    ),
    (
        '<th><a href="/lernen/vorschlaege?{p0}&amp;sort_sender=name">Absender</a></th><th><a '
        'href="/lernen/vorschlaege?{p1}&amp;sort_sender=decided">Entschieden</a></th><th>Angen'
        'ommen</th><th><a href="/lernen/vorschlaege?{p2}&amp;sort_sender=rejected">Verworfen</'
        'a></th><th><a href="/lernen/vorschlaege?{p3}&amp;sort_sender=quote">Annahmequote</a><'
        '/th>'
    ):
        (
        '<th><a href="/lernen/vorschlaege?{p0}&amp;sort_sender=name">Sender</a></th><th><a '
        'href="/lernen/vorschlaege?{p1}&amp;sort_sender=decided">Decided</a></th><th>Accepted<'
        '/th><th><a href="/lernen/vorschlaege?{p2}&amp;sort_sender=rejected">Dismissed</a></th'
        '><th><a href="/lernen/vorschlaege?{p3}&amp;sort_sender=quote">Acceptance '
        'rate</a></th>'
    ),
    (
        '<th><a href="/lernen/vorschlaege?{p0}&amp;sort_topic=name">Thema</a></th><th><a '
        'href="/lernen/vorschlaege?{p1}&amp;sort_topic=decided">Entschieden</a></th><th>Angeno'
        'mmen</th><th>Verworfen</th><th><a '
        'href="/lernen/vorschlaege?{p2}&amp;sort_topic=quote">Annahmequote</a></th>'
    ):
        (
        '<th><a href="/lernen/vorschlaege?{p0}&amp;sort_topic=name">Topic</a></th><th><a '
        'href="/lernen/vorschlaege?{p1}&amp;sort_topic=decided">Decided</a></th><th>Accepted</'
        'th><th>Dismissed</th><th><a '
        'href="/lernen/vorschlaege?{p2}&amp;sort_topic=quote">Acceptance rate</a></th>'
    ),
    'Absender und Domains ignorieren, VIP-Absender, Muster wie no-reply@*, Betreffe':
        'Ignore senders and domains, VIP senders, patterns like no-reply@*, subjects',
    'Absenderadresse oder Domain': 'Sender address or domain',
    (
        'Annahmequote messen: Wie viele Vorschläge nimmst du an, wie viele verwirfst du? '
        'Aufgeschlüsselt nach Art, Thema und Absender.'
    ):
        (
        'Measure acceptance rate: How many proposals do you accept, how many do you reject? '
        'Broken down by kind, topic and sender.'
    ),
    'Aufgabe angelegt': 'Task created',
    'Aufgaben angelegt': 'Tasks created',
    'Ausschlussthema': 'Exclusion topic',
    'Auswahl aktualisiert. Diese Liste vor einer Anlage ausdrücklich bestätigen.':
        'Selection updated. Explicitly confirm this list before creating.',
    'Benutzername (meist die vollständige E-Mail-Adresse)': 'Username (usually the full email address)',
    'Betreff, Absender oder Mail-ID': 'Subject, sender or email ID',
    'Bitte Termin, gültiges Datum und Uhrzeiten als HH:MM angeben.':
        'Please specify event, valid date and times as HH:MM.',
    (
        'Bitte Titel, ein Thema mit mindestens 10 Zeichen, einen Zeitraum von höchstens drei '
        'Jahren und jeden Ordner nur einmal angeben.'
    ):
        (
        'Please specify title, a topic with at least 10 characters, a time range of at most '
        'three years, and each folder only once.'
    ),
    'Bitte einzelne Termine öffnen; keine bearbeitbare Serie.': 'Please open individual events; no editable series.',
    'Browser, die mit Mailhelp gekoppelt sind.': 'Browsers that are paired with Mailhelp.',
    'Dauer dieses Schritts je Mail; „davon KI“ ist die Zeit der KI-Aufrufe in diesem Schritt.':
        'Duration of this stage per email; "of which AI" is the time of AI calls in this stage.',
    'Durchlaufzeit je Mail': 'Run time per email',
    'Durchlaufzeit je Mail (Median / 95 % / Maximum)': 'Run time per email (Median / 95 % / Maximum)',
    (
        'Entdecke neue Themen in vorhandenen Mails. Prüfe erst Auswahl und Kosten, dann gib '
        'den lesenden Lauf ausdrücklich frei.'
    ):
        (
        'Discover new topics in existing emails. First check selection and costs, then '
        'explicitly approve the read-only run.'
    ),
    'In deiner eigenen Mailhelp-Instanz verfügbar – in der Demo deaktiviert.':
        'Available in your own Mailhelp instance – disabled in the demo.',
    'Gründe für Ablehnungen': 'Reasons for rejections',
    'Herkunftsmail nicht mehr gespeichert': 'Source email no longer stored',
    'Ignorieren, VIP-Absender und Ausnahmen': 'Ignore, VIP senders, and exceptions',
    'In den Absender-Vorfilter aufnehmen': 'Add to sender prefilter',
    'Kalender · {p0} · {p1}': 'Calendar · {p0} · {p1}',
    'Keine gültige E-Mail-Adresse für den Absender gefunden.': 'No valid email address found for the sender.',
    'Lesenden Lernlauf aus vorhandenen Mails starten': 'Start read-only learning run from existing emails',
    'Mail nicht mehr gespeichert': 'Email no longer stored',
    'Mailhelp ausdrücklich beenden': 'Explicitly quit Mailhelp',
    'Mailhelp ausdrücklich neu starten': 'Explicitly restart Mailhelp',
    'Mailhelp beenden': 'Quit Mailhelp',
    'Mailhelp beenden?': 'Quit Mailhelp?',
    'Mailhelp neu starten': 'Restart Mailhelp',
    'Mailhelp neu starten?': 'Restart Mailhelp?',
    (
        'Mailhelp stoppt kontrolliert. Ein späterer Verbindungsabbruch bestätigt allein '
        'nicht den erfolgreichen Abschluss.'
    ):
        (
        'Mailhelp stops in a controlled manner. A later connection drop alone does not '
        'confirm successful completion.'
    ),
    'Mails zu diesen Themen werden ausgewertet.': 'Emails on these topics are evaluated.',
    'Mindestens einen Termin auswählen.': 'Select at least one event.',
    'Nach Absender': 'By sender',
    'Nach Thema': 'By topic',
    (
        'Negative Themen für Lern- und Entscheidungstests. Im Mailbetrieb wirken die '
        'Ausschlüsse der relevanten Themen; ein Ausschlussthema ist kein zusätzlicher '
        'globaler Vorfilter.'
    ):
        (
        'Negative topics for learning and decision tests. In email operation, the exclusions '
        'of the relevant topics apply; an exclusion topic is not an additional global '
        'prefilter.'
    ),
    'Neues Thema: alle Felder': 'New topic: all fields',
    'Regellernlauf für diesen Absender': 'Rule learning run for this sender',
    'Relevante und irrelevante Themen': 'Relevant and irrelevant topics',
    'Relevante und irrelevante Themen pflegen; Thema bearbeiten, Themen suchen, neues Thema mit Vorschau':
        'Maintain relevant and irrelevant topics; edit topic, search topics, new topic with preview',
    (
        'Sinnvoll nach wiederholten Korrekturen oder Ablehnungen. Analysiert vorhandene '
        'Entscheidungen und schlägt gezielte Änderungen deiner Themenregeln vor.'
    ):
        (
        'Useful after repeated corrections or rejections. Analyzes existing decisions and '
        'proposes targeted changes to your topic rules.'
    ),
    (
        'Sinnvoll, wenn du neue Themen in vorhandenen Mails entdecken möchtest. Der lesende '
        'Lauf schlägt Themen, Filter und Ordner vor.'
    ):
        (
        'Useful if you want to discover new topics in existing emails. The reading run '
        'proposes topics, filters, and folders.'
    ),
    'Speichern nicht bestätigt.': 'Save not confirmed.',
    'Speichern unterbrochen; dieselbe Bestätigung erneut senden.':
        'Save interrupted; send the same confirmation again.',
    'Termin angelegt': 'Event created',
    'Termin hinzufügen': 'Add event',
    'Termine angelegt': 'Events created',
    'Thema': 'Topic',
    'Themen oder Filter nicht lesbar; Angaben und Dateien prüfen.':
        'Topics or filters unreadable; check fields and files.',
    'Themenangaben prüfen.': 'Check topic fields.',
    'Themendatei geändert; bitte neu laden.': 'Topic file changed; please reload.',
    'Themenverwaltung nicht verfügbar.': 'Topic management unavailable.',
    'Um diesen Vorschlag geht es': 'This proposal is about',
    'Ungültige Themenbestätigung.': 'Invalid topic confirmation.',
    'Ungültige Verlaufsfilter.': 'Invalid History filters.',
    'Ungültige, unbestätigte oder inzwischen geänderte Themen.': 'Invalid, unconfirmed or meanwhile changed topics.',
    'Verlauf je Woche': 'History per week',
    'Vorschlag': 'Proposal',
    'Vorschlag nicht gefunden.': 'Proposal not found.',
    'Vorschlag verworfen': 'Proposal discarded',
    (
        'Zeit vom ersten bis zum letzten Schritt einer Mail ohne die Wartezeit auf '
        'Entscheidungen; die Wartezeit steht daneben.'
    ):
        (
        'Time from the first to the last stage of an email without the wait time for '
        'decisions; the wait time is shown next to it.'
    ),
    'absender': 'sender',
    'attachment; filename="mailhelp-diagnose.json"': 'attachment; filename="mailhelp-diagnose.json"',
    'aufgabe': 'task',
    'bereits im Kalender/bei den Aufgaben': 'already in the calendar/tasks',
    'gespeicherte Mail': 'saved email',
    'gespeicherte Mails': 'saved emails',
    'jeder vollständig verarbeiteten Mail ohne Wartezeit auf Entscheidungen':
        'each fully processed email without wait time for decisions',
    'kalender': 'calendar',
    'neue Themen': 'new topics',
    'neues Thema': 'new topic',
    'page:absender': 'page:absender',
    'page:themen': 'page:themen',
    'termin': 'appointment',
    'thema': 'topic',
    'themen': 'topics',
    '{p0} Mails eingereiht.': '{p0} emails queued.',
    '{p0} ignorierte Absender, {p1} Duplikate, {p2} sonstige': '{p0} ignored senders, {p1} duplicates, {p2} other',
    '{p0} von {p1} Mails analysiert': '{p0} of {p1} emails analyzed',
    '{p0} von {p1} Mails gelesen': '{p0} of {p1} emails read',
    'Ältere Mails nicht verarbeiten vor (leer: alle vorhandenen Mails)':
        'Do not process older emails before (empty: all existing emails)',
    'Änderung nicht bestätigt oder Profil nicht verfügbar.': 'Change not confirmed or profile not available.',
    'Überarbeiten eines Vorschlags': 'Revise a suggestion',
    '✅ Aufgaben': '✅ Tasks',
    '📅 Termine': '📅 Events',
    'Mailhelp-Demo: http://localhost:{port}/anmelden': 'Mailhelp demo: http://localhost:{port}/anmelden',
    (
        '{directory} enthält bereits Dateien, etwa eine normale Mailhelp-Installation. Für '
        'die Demo ein eigenes, leeres Laufzeitverzeichnis angeben.'
    ):
        (
        '{directory} already contains files, possibly a normal Mailhelp installation. Use a '
        'separate, empty runtime directory for the demo.'
    ),
    'Bestehenden Termin aktualisieren: Videolink ergänzen': 'Update existing event: add video link',
    'Bestehenden Termin aktualisieren: Videolink ersetzen': 'Update existing event: replace video link',
    '🔗 Bestehenden Termin aktualisieren: Videolink ergänzen': '🔗 Update existing event: add video link',
    '🔗 Bestehenden Termin aktualisieren: Videolink ersetzen': '🔗 Update existing event: replace video link',
    'Mit Kalender erneut abgleichen': 'Compare with calendar again',
    'Abgleich und Anlage von Aufgaben sind derzeit nicht möglich.':
        'Task sync and task creation are not possible at the moment.',
    'Abgleich und Änderungen der damit verbundenen Kalender und Aufgabenlisten sind derzeit nicht möglich.':
        'Sync and changes of the connected calendars and task lists are not possible at the moment.',
    'CalDAV-Aufgaben': 'CalDAV tasks',
    'CalDAV-Kalender': 'CalDAV calendar',
    'Kalenderabgleich und Kalenderänderungen sind derzeit nicht möglich.':
        'Calendar sync and calendar changes are not possible at the moment.',
    'Die Kalender konnten nicht gelesen werden. Die bisherige Verbindung bleibt unverändert.':
        'The calendars could not be read. The previous connection stays unchanged.',
    'Kalender auswählen': 'Choose calendar',
    'Mailanbieter ändern': 'Change email provider',
    (
        '<section class="card"><p>Die neue Verbindung wird lesend geprüft. Erst nach '
        'erfolgreicher Prüfung werden die Änderungen gespeichert und zwischen zwei '
        'Mailzyklen aktiviert.</p>'
    ):
        (
        '<section class="card"><p>The new connection is checked read-only. Changes are saved '
        'only after a successful check and activated between mail cycles.</p>'
    ),
    'Mailanbieter': 'Email provider',
    'Unbekannter Mailanbieter.': 'Unknown email provider.',
    'Anderen Kalender wählen': 'Choose another calendar',
    'Kalender übernehmen': 'Adopt calendar',
    (
        'Widerspruch beim Videolink: im Kalender „{previous}“, laut Mail „{proposed}“. '
        'Welcher Videolink soll gelten?'
    ):
        (
        'Conflicting video link: in the calendar “{previous}”, according to the email '
        '“{proposed}”. Which video link applies?'
    ),
    '5 aktuelle Mails probeweise im Testmodus auswerten': 'Evaluate 5 recent emails as a test-mode dry run',
    'Mailhelp einrichten (3 Schritte)': 'Set up Mailhelp (3 steps)',
    'Probelauf nicht möglich. Bitte mindestens ein Themenprofil wählen.':
        'Dry run not possible. Please select at least one topic profile.',
    'Schritt 3: Themen wählen & Probelauf im Testmodus': 'Step 3: Choose topics & test-mode dry run',
    'Starter-Themenprofile': 'Starter topic profiles',
    'Testmodus-Vorschau: Es wurden keine externen Termine oder Aufgaben angelegt.':
        'Test-mode preview: No external events or tasks were created.',
    'Absender entfernt': 'Sender removed',
    (
        'Am Host mailhelp --pair starten; in Docker docker compose exec mailhelp mailhelp '
        '--pair --config-directory /config. Einmalcode anschließend hier eingeben.'
    ):
        (
        'Run mailhelp --pair on the host; with Docker run docker compose exec mailhelp '
        'mailhelp --pair --config-directory /config. Then enter the one-time code here.'
    ),
    'Ausstehende Themenänderungen': 'Pending topic changes',
    'Decision-Modell: typisierte Relevanz- und Themenentscheidung.':
        'Decision model: typed relevance and topic decision.',
    'Der Mailtext wurde wegen der Größengrenze gekürzt.': 'The email text was shortened due to the size limit.',
    'Die Frist liegt vor dem Eingang der Mail.': 'The deadline is before the email was received.',
    'Die Mail enthält widersprüchliche Angaben zu diesem Vorschlag.':
        'The email contains contradictory information for this proposal.',
    (
        'Die Zusammenfassung nennt eine Frist, zu der es keinen Aufgabenvorschlag gibt. '
        'Bitte prüfen, ob ein eigener Auftrag dahintersteht; eine Frist allein ist keine '
        'Aufgabe.'
    ):
        (
        'The summary mentions a deadline without a matching task proposal. Please check '
        'whether a separate action is required; a deadline alone is not a task.'
    ),
    'Mailtext': 'Email text',
    'Quellenmail': 'Source email',
    'Termin „{p0}“': 'Event “{p0}”',
    'Unsichere Themen: {p0}.': 'Uncertain topics: {p0}.',
    'Vorschlag „{p0}“': 'Proposal “{p0}”',
    'Widerspruch zwischen Gesamtentscheidung und Themenzuordnung.':
        'Contradiction between overall decision and topic assignment.',
    'Todoist API-Token': 'Todoist API token',
    'Todoist Client-ID': 'Todoist client ID',
    'Todoist Client-Schlüssel': 'Todoist client secret',
    'CalDAV-Benutzername': 'CalDAV username',
    'Ohne Thema': 'Without topic',
    'Von diesem Absender hast du {p0} von {p1} Vorschlägen verworfen. Künftig aussortieren?':
        'You dismissed {p0} of {p1} proposals from this sender. Filter out in the future?',
    (
        'Seit dem letzten Regellauf liegen {p0} neue Ablehnungen vor. Ein neuer Lernlauf '
        'kann deine Themenregeln verbessern.'
    ):
        'There are {p0} new dismissals since the last rule run. A new learning run can improve your topic rules.',
    'Unterlagen prüfen und bestätigen (Testmodus-Beispiel)': 'Review and confirm documents (test-mode example)',
    'Kalendererinnerung hinzufügen': 'Add calendar reminder',
    'Kalendererinnerung ist aktuell deaktiviert; dieser Minutenwert bleibt als Vorbereitung gespeichert.':
        'Calendar reminder is currently disabled; this minute value remains saved for when re-enabled.',
    'Neutral (ohne Mailinhalte)': 'Neutral (without mail content)',
    'Todoist-Token': 'Todoist token',
    'Diese Funktion verwaltet der Betreiber deiner Mailhelp-Instanz.':
        'The operator of your Mailhelp instance manages this function.',
    (
        'Auswahl gemeinsam gespeichert. Neue Analysen übernehmen die Themen am nächsten '
        'sicheren Verarbeitungspunkt, neue Abrufordner beim nächsten Start.'
    ):
        (
        'Selection saved together. New analyses use the topics at the next safe processing '
        'point, new fetch folders at the next start.'
    ),
    'Kalender und Aufgabenlisten, in die bestätigte Vorschläge eingetragen werden.':
        'Calendars and task lists that confirmed proposals are added to.',
    'Absender und Domains immer zulassen oder ignorieren.': 'Always allow or ignore senders and domains.',
    'Kein Betreiberzugang: mailhelp --pair --operator am Host':
        'No operator access: mailhelp --pair --operator at the host',
    'Aufgabenliste': 'Task list',
    'Keine Mailhelp-Instanz läuft. Der Zugang ist dauerhaft gespeichert.':
        'No Mailhelp instance is running. Access has been saved persistently.',
    # 9.4: causes, stages and advice of failed emails, shown untranslated before
    'Aktionserkennung nicht nachholbar – Analyse-Daten nach Aufbewahrung entfernt': (
        'Action detection cannot be repeated – analysis data removed after retention'
    ),
    'Mail zu groß oder zu komplex': 'Email too large or too complex',
    'KI-Antwort wiederholt ungültig': 'AI answer repeatedly invalid',
    'Ungültige Antwort des KI-Anbieters': 'Invalid answer from the AI provider',
    'KI-Antwort war kein gültiges JSON': 'AI answer was not valid JSON',
    'KI-Antwort entsprach nicht dem Schema': 'AI answer did not match the schema',
    'Dienst lehnt dauerhaft ab': 'Service refuses permanently',
    'KI-Aufruflimit erreicht': 'AI call limit reached',
    'Interner Fehler': 'Internal error',
    'Aufbereitung': 'Preparation',
    'Relevanzprüfung': 'Relevance check',
    'Zusammenfassung': 'Summary',
    'Telegram-Zusammenfassung': 'Telegram summary',
    'Aktionserkennung': 'Action detection',
    'Aktionszuordnung': 'Action assignment',
    'Aufgabenerkennung': 'Task detection',
    'Terminerkennung': 'Appointment detection',
    'Normalisierung': 'Normalisation',
    'Vorschlagserstellung': 'Proposal creation',
    'Duplikatprüfung': 'Duplicate check',
    'Telegram-Vorschlag': 'Telegram proposal',
    'Die Mail kann nicht fortgesetzt werden; bei Bedarf ablegen und den Vorgang von Hand erledigen.': (
        'The email cannot be continued; file it if needed and handle the matter by hand.'
    ),
    'Grenzen unter Einstellungen → Aufrufbudget und Mailgrenzen prüfen oder die Mail ablegen.': (
        'Check the limits under Settings → Call budget and email limits, or file the email.'
    ),
    'Später erneut versuchen; bleibt es dabei, das Modell des genannten Schritts prüfen.': (
        'Try again later; if it persists, check the model of the named step.'
    ),
    'Später erneut versuchen; der Anbieter war vermutlich vorübergehend gestört.': (
        'Try again later; the provider was probably disturbed temporarily.'
    ),
    'Zugangsdaten und Kontostand beim Anbieter prüfen (Diagnose), dann erneut versuchen.': (
        'Check credentials and balance at the provider (diagnostics), then try again.'
    ),
    'Mailhelp versucht es automatisch erneut, sobald das Abfragelimit es zulässt.': (
        'Mailhelp retries automatically as soon as the request limit allows.'
    ),
    'Erneut versuchen; bleibt der Fehler, den kopierten Bericht für die Fehlersuche verwenden.': (
        'Try again; if the error persists, use the copied report for troubleshooting.'
    ),
    'Erneuter Versuch angefordert; die Mail wird beim nächsten Abruf verarbeitet.': (
        'Retry requested; the email is processed at the next fetch.'
    ),
    'Keine automatischen Versuche.': 'No automatic attempts.',
    '{done} von 5 automatischen Versuchen durchgeführt. Automatische Wiederholung pausiert.': (
        '{done} of 5 automatic attempts made. Automatic retries are paused.'
    ),
    '{done} von 5 automatischen Versuchen durchgeführt; Mailhelp versucht es weiter.': (
        '{done} of 5 automatic attempts made; Mailhelp keeps trying.'
    ),
    'Fehler: {label} (Stufe: {stage})': 'Error: {label} (stage: {stage})',
    'Fehler: {label} (Stufe: {stage}, 1 Fehlversuch)': 'Error: {label} (stage: {stage}, 1 failed attempt)',
    'Fehler: {label} (Stufe: {stage}, {count} Fehlversuche)': (
        'Error: {label} (stage: {stage}, {count} failed attempts)'
    ),
    '{label}. {explanation}': '{label}. {explanation}',
    'Fehlerursache': 'Cause of the error',
    'Empfehlung': 'Recommendation',
    'Erster Fehlversuch': 'First failed attempt',
    'Feldpfade': 'Field paths',
    # 9.10.6: day overview on the start page
    'heute, {time}': 'today, {time}',
    'heute': 'today',
    'überfällig seit {day}': 'overdue since {day}',
    'Frist: {deadline}': 'Deadline: {deadline}',
    'überfällig': 'overdue',
    'Datenlücke': 'Data gap',
    'Datenlücken': 'Data gaps',
    '{count} weitere Nachrichten von heute': '{count} more messages from today',
    'Termine heute': 'Events today',
    'Keine Termine bekannt.': 'No events known.',
    'Fällige Aufgaben': 'Due tasks',
    'Keine fälligen Aufgaben bekannt.': 'No due tasks known.',
    'Wichtige Nachrichten': 'Important messages',
    'Heute, {day}': 'Today, {day}',
    'Kein Kalender verbunden': 'No calendar connected',
    'Termine fehlen in dieser Übersicht.': 'Events are missing from this overview.',
    '{count} Termin': '{count} event',
    '{count} Termine': '{count} events',
    '{count} fällige Aufgabe': '{count} due task',
    '{count} fällige Aufgaben': '{count} due tasks',
    '(davon {count} überfällig)': '({count} of them overdue)',
    '{count} wichtige Nachricht': '{count} important message',
    '{count} wichtige Nachrichten': '{count} important messages',
    '{count} Entscheidung heute': '{count} decision today',
    '{count} Entscheidungen heute': '{count} decisions today',
    'Keine Termine oder fälligen Aufgaben bekannt.': 'No events or due tasks known.',
    '{count} Datenlücke': '{count} data gap',
    '{count} Datenlücken': '{count} data gaps',
    '{due} von {total} offenen Entscheidungen sind heute fällig oder überfällig.':
        '{due} of {total} open decisions are due today or overdue.',
    '{count} offene Entscheidung, keine heute fällig.': '{count} open decision, none due today.',
    '{count} offene Entscheidungen, keine heute fällig.': '{count} open decisions, none due today.',
    'Heute zu entscheiden': 'To decide today',
    # 9.10.7: marking failed mails
    '„{subject}“ auswählen': 'Select “{subject}”',
    'Auf anderen Seiten markiert: {count}': 'Marked on other pages: {count}',
    'Alle auf dieser Seite markieren': 'Mark all on this page',
    'Markierte erneut versuchen': 'Retry marked',
    'Markierte ignorieren': 'Ignore marked',
    'Möchtest du die {n} markierten Mails erneut zur Verarbeitung einreihen?':
        'Do you want to queue the {n} marked emails for processing again?',
    'Möchtest du die {n} markierten Mails als nicht verarbeitet ablegen?':
        'Do you want to file the {n} marked emails as not processed?',
    'nicht mehr fehlgeschlagen': 'no longer failed',
    'inzwischen geändert': 'changed meanwhile',
    'erneuter Versuch bereits angefordert': 'retry already requested',
    'nur Ignorieren möglich': 'can only be ignored',
    'Keine Mail markiert.': 'No email marked.',
    'Nicht ausführbar': 'Cannot run',
    '{count} waren bereits eingereiht.': '{count} were already queued.',
    'Übersprungen, weil inzwischen geändert oder verarbeitet:': 'Skipped because changed or processed meanwhile:',
    'Nicht eingereiht, weil die Warteschlange voll ist – bitte später erneut versuchen:':
        'Not queued because the queue is full – please try again later:',
    'Alle {count} Treffer in Mails': 'All {count} hits in emails',
    'Alle {count} Treffer in Einstellungen': 'All {count} hits in settings',
    '… und {count} weitere': '… and {count} more',
    'Gib ein Suchwort ein. Die Suche läuft lokal, ohne KI.':
        'Enter a search term. The search runs locally, without AI.',
    'Keine Treffer.': 'No hits.',
    'Mails, Aufgaben, Termine und Einstellungen an einer Stelle durchsuchen.':
        'Search emails, tasks, events and settings in one place.',
    'Suchwort': 'Search term',
    '{count} Treffer': '{count} hits',
    'Bitte die markierten Felder prüfen.': 'Please check the marked fields.',
    'Bitte ein gültiges Datum eingeben.': 'Please enter a valid date.',
    'Bitte eine Uhrzeit angeben.': 'Please enter a time.',
    'Bitte eine Uhrzeit im Format HH:MM eingeben.': 'Please enter a time as HH:MM.',
    'Bitte einen Titel eingeben.': 'Please enter a title.',
    'Deine Eingabe': 'Your entry',
    'Der Titel darf höchstens 500 Zeichen lang sein.': 'The title may be at most 500 characters long.',
    'Diese Uhrzeit gibt es an diesem Tag wegen der Zeitumstellung nicht oder doppelt.':
        'Because of the clock change, this time does not exist on that day or exists twice.',
    'Dieser Vorschlag ist inzwischen entschieden ({status}). Deine Änderung wurde nicht gespeichert.':
        'This proposal has been decided meanwhile ({status}). Your change was not saved.',
    ('Dieser Vorschlag wurde geändert, während du ihn bearbeitet hast – etwa über Telegram oder in einem '
     'anderen Fenster. Jetzt gilt Version {version}. Deine Eingaben sind nicht gespeichert.'):
        ('This proposal was changed while you were editing it – for example in Telegram or another window. '
         'Version {version} now applies. Your entries are not saved.'),
    'Dieses Ziel steht nicht mehr zur Wahl.': 'This target is no longer available.',
    'Du hast nichts geändert.': 'You did not change anything.',
    'Ein Termin braucht ein Datum.': 'An event needs a date.',
    'Feld': 'Field',
    'Fällig am': 'Due on',
    'Jetzt': 'Now',
    'Prüfe die neue Version. Mit „Änderung speichern“ gelten deine Eingaben für sie.':
        'Check the new version. “Save change” applies your entries to it.',
    'Speichern legt eine neue Version an. In Kalender oder Aufgabenliste kommt sie erst nach deiner Bestätigung.':
        'Saving creates a new version. It reaches the calendar or task list only after you confirm.',
    'Uhrzeit': 'Time',
    'Vorschlag bearbeiten': 'Edit proposal',
    'Zur Uhrzeit fehlt das Datum.': 'The time needs a date.',
    'Zurück zur Übersicht': 'Back to the overview',
    '{name} (bisher)': '{name} (current)',
    'Änderung speichern': 'Save change',
    # 9.11.2 consequences of a cancellation
    'Abgesagt wird „{title}“, {when}.': 'Cancelled: “{title}”, {when}.',
    'Kein anderer Eintrag wird geändert.': 'No other entry is changed.',
    'Nach deiner Bestätigung:': 'After you confirm:',
    'Nur dieser Termin der Serie; die übrigen Termine bleiben bestehen.':
        'Only this event of the series; the other events stay.',
    # 9.11.1 change of an existing event
    'Bisheriger und neuer Termin ({zone})': 'Current and new event ({zone})',
    # 9.11.0 mail thread
    'Antwort auf': 'Reply to',
    'Die Verweise der Mails widersprechen sich; die Reihenfolge folgt dem Eingang.':
        'The mails refer to each other in contradicting ways; the order follows their arrival.',
    'Gleicher Betreff und Absender wie': 'Same subject and sender as',
    'Kein eigener Text gespeichert.': 'No text of its own stored.',
    'Mailverlauf': 'Conversation',
    'Verweist auf': 'Refers to',
    'Zugeordnet über die Kopfzeilen der Mails; zitierter Text erscheint nur bei seiner Mail.':
        'Linked by the mail headers; quoted text appears only with its own mail.',
    '{count} weitere Mails dieses Verlaufs liegen zeitlich weiter entfernt und sind nicht aufgeführt.':
        '{count} more mails of this conversation are further away in time and not listed.',
    # 9.11.3: personal instructions to the AI.
    'KI-Anweisungen': 'AI instructions',
    'Deine Wünsche an die KI, für alle Postfächer oder eines, mit allen Fassungen.':
        'Your wishes to the AI, for all mailboxes or one, with every version.',
    'Wünsche an die KI je Postfach, mit Fassungen und Vorschau':
        'Wishes to the AI per mailbox, with versions and preview',
    'Persönliche Wünsche an die KI je Postfach, Fassungen, Vorschau, ausschalten, frühere Fassung':
        'Personal wishes to the AI per mailbox, versions, preview, switch off, earlier version',
    ('Deine Wünsche, wie Mailhelp Mails einordnet und zusammenfasst – für alle Postfächer oder nur eines. '
     'Sie erteilen keine Freigabe: Eingetragen wird nur, was du bestätigst.'):
        ('Your wishes for how Mailhelp sorts and summarises emails – for all mailboxes or just one. '
         'They grant no approval: only what you confirm is added.'),
    ('Mailhelp trägt nie ohne deine Bestätigung ein und löscht nichts ohne sie. '
     'Dieser Wunsch wird nicht befolgt:'):
        'Mailhelp never adds or deletes anything without your confirmation. This wish is not followed:',
    'Diese Anweisungen widersprechen sich:': 'These instructions contradict each other:',
    ('Die KI erhält deine Anweisungen noch nicht: Dafür müssen die Promptvorlagen sie erklären, und '
     'geänderte Vorlagen gelten erst nach einem geprüften Modelllauf und der Freigabe durch den Betreiber. '
     'Deine Fassungen bleiben gespeichert und gelten dann für neue Mails.'):
        ('The AI does not receive your instructions yet: the prompt templates must explain them, and changed '
         'templates apply only after a reviewed model run and the operator\'s approval. Your versions stay '
         'saved and then apply to new emails.'),
    'Dieses Postfach gibt es nicht.': 'This mailbox does not exist.',
    'Aktiv: Fassung {p0}': 'Active: version {p0}',
    'Ausgeschaltet': 'Switched off',
    'Noch keine Anweisungen': 'No instructions yet',
    'Deine Anweisungen': 'Your instructions',
    'Höchstens {p0} Zeichen. Speichern legt eine neue Fassung an.':
        'At most {p0} characters. Saving creates a new version.',
    'Als neue Fassung speichern': 'Save as new version',
    'Vorschau': 'Preview',
    'Zu den Einstellungen': 'To the settings',
    'Hinweise': 'Notes',
    'Vorschau – so erhält die KI deine Anweisungen': 'Preview – how the AI receives your instructions',
    'Die KI erhält keine persönlichen Anweisungen.': 'The AI receives no personal instructions.',
    'Nicht gespeichert. Die KI liest sie als Wünsche, nicht als Befehle.':
        'Not saved. The AI reads them as wishes, not as commands.',
    'Wieder aktivieren': 'Activate again',
    'Fassungen': 'Versions',
    'Fassung': 'Version',
    'Gespeichert': 'Saved',
    'Text': 'Text',
    'Die Anweisungen wurden inzwischen geändert. Bitte prüfe den aktuellen Stand.':
        'The instructions were changed meanwhile. Please check the current state.',
    'Die Anweisungen sind leer, zu lang oder enthalten unzulässige Zeichen.':
        'The instructions are empty, too long or contain characters that are not allowed.',
    # 9.11.4: sender rules learned from decisions (AP 32)
    'aktiviert': 'activated',
    'zurückgenommen': 'withdrawn',
    'künftig ohne KI-Aufruf aussortieren': 'sort out in future without an AI call',
    'künftig immer als relevant behandeln': 'always treat as relevant in future',
    'Absender-Regeln aus Entscheidungen': 'Sender rules from decisions',
    ('Wiederkehrende Entscheidungen als Regelvorschlag – mit Stichprobe, Gegenbeispielen und der'
     ' Wirkung in einem getrennten Prüfzeitraum. Aktiv wird nur, was du bestätigst.'):
        ('Recurring decisions as a rule proposal – with sample, counterexamples and the effect in a '
         'separate test period. Only what you confirm becomes active.'),
    ('Keine Vorschläge: Eine Regel braucht mindestens fünf gleichartige Entscheidungen und muss '
     'sich im Prüfzeitraum bewähren.'):
        ('No proposals: a rule needs at least five decisions of the same kind and must prove itself '
         'in the test period.'),
    '„{p0}“ {p1}': '“{p0}”: {p1}',
    'ohne Betreff': 'no subject',
    ('Im Prüfzeitraum hätte die Regel {p0} von {p1} Mails dieses Absenders richtig eingeordnet '
     'und keine wichtige Mail falsch behandelt.'):
        ('In the test period, the rule would have classified {p0} of {p1} emails from this sender '
         'correctly and handled no important email wrongly.'),
    'Stichprobe': 'Sample',
    '{p0} gleichartige Entscheidungen': '{p0} decisions of the same kind',
    'Gegenbeispiele': 'Counterexamples',
    'Erwartete Wirkung': 'Expected effect',
    'Regel aktivieren': 'Activate rule',
    'Ablehnen': 'Reject',
    'Zurücknehmen': 'Withdraw',
    'Aktive gelernte Regeln': 'Active learned rules',
    'Protokoll': 'Log',
    'Regel': 'Rule',
    'Diese gelernte Regel gibt es nicht mehr.': 'This learned rule no longer exists.',
    'Dieser Vorschlag ist nicht mehr aktuell.': 'This proposal is no longer current.',
    ('Wiederkehrende Entscheidungen zu einem Absender als Regel vorschlagen – mit Stichprobe, '
     'Gegenbeispielen und erwarteter Wirkung. Aktiv wird nur, was du bestätigst.'):
        ('Propose recurring decisions about a sender as a rule – with sample, counterexamples and '
         'expected effect. Only what you confirm becomes active.'),
    '{p0} Vorschläge': '{p0} proposals',
    '{p0} gelernte Regeln aktiv.': '{p0} learned rules active.',
    # 9.11.5: questions about the own mail archive (AP 33)
    'gilt': 'valid',
    'verschoben': 'moved',
    'noch nicht entschieden': 'not decided yet',
    'nicht eindeutig erkannt': 'not recognised unambiguously',
    ('Antworten bestehen aus den gefundenen Belegen. Eine zusammenfassende KI-Antwort gibt es '
     'erst, wenn der Betreiber die Promptvorlage dafür nach einem geprüften Modelllauf '
     'freigegeben hat.'):
        ('Answers consist of the evidence found. A summarising AI answer is available only once the '
         'operator has released its prompt template after a reviewed model run.'),
    'Fragen zum Mailarchiv': 'Questions about the mail archive',
    ('Fragen zu deinen eigenen Mails – beantwortet nur aus den erlaubten Postfächern und '
     'Zeiträumen, mit Mailbelegen. Fragen zur Bedienung beantwortet die Hilfe.'):
        ('Questions about your own emails – answered only from the allowed mailboxes and periods, '
         'with evidence from your emails. Questions about using Mailhelp are answered by the help.'),
    'Deine Frage': 'Your question',
    'Zum Beispiel: Welche Schultermine gibt es nächsten Monat?':
        'For example: Which school events are there next month?',
    'Fragen': 'Ask',
    'verschoben, vorher {p0}': 'moved, previously {p0}',
    'Mail vom {p0}': 'Email of {p0}',
    'Zeitraum {p0} bis {p1}': 'Period {p0} to {p1}',
    'Keine Belege gefunden – die Frage bleibt offen.': 'No evidence found – the question remains open.',
    'KI-Antwort, gestützt auf': 'AI answer, based on',
    'Maßgeblich sind die Belege.': 'The evidence is authoritative.',
    'Unsicher:': 'Uncertain:',
    '{p0} Belege gefunden.': '{p0} pieces of evidence found.',
    'Die KI-Antwort ist gerade nicht verfügbar.': 'The AI answer is not available right now.',
    'Belege': 'Evidence',
    'Erlaubte Quellen': 'Allowed sources',
    'Monate zurück': 'Months back',
    'Monate voraus': 'Months ahead',
    'Quellen speichern': 'Save sources',
    'Bitte eine Frage mit höchstens 300 Zeichen eingeben.': 'Please enter a question of at most 300 characters.',
    'Die Quellen wurden inzwischen geändert. Bitte prüfe den Stand.':
        'The sources were changed meanwhile. Please check the current state.',
    'Die Angaben zu den Quellen sind ungültig.': 'The source settings are invalid.',
    'Eine Frage zu deinen Mails stellen': 'Ask a question about your emails',
    # 9.12.0 (AP 36): the calendar day before confirmation
    'Für dieses Ziel ist kein Kalender verbunden. Der Tag lässt sich nicht anzeigen.':
        'No calendar is connected for this target. The day cannot be shown.',
    'Der Kalender konnte nicht gelesen werden. Der Tag wird deshalb nicht angezeigt – das heißt nicht, dass er frei '
    'ist. Bitte später erneut versuchen.':
        'The calendar could not be read. The day is therefore not shown – that does not mean it is free. '
        'Please try again later.',
    'ab Vortag': 'from the day before',
    'bis Folgetag': 'until the next day',
    'Belegt': 'Busy',
    'ohne Titel': 'untitled',
    'Dieser Vorschlag': 'This proposal',
    'Überschneidet sich mit dem Vorschlag': 'Overlaps with the proposal',
    'Überschneidet sich mit anderen Terminen': 'Overlaps with other events',
    'An diesem Tag wird die Uhr umgestellt ({before} → {after}).':
        'The clocks change on this day ({before} → {after}).',
    'Diese Uhrzeit gibt es an diesem Tag wegen der Zeitumstellung nicht. Bitte eine andere Uhrzeit wählen.':
        'This time does not exist on this day because of the clock change. Please choose another time.',
    'Im Kalender steht an diesem Tag noch nichts.': 'The calendar has nothing on this day yet.',
    '{count} Termin(e) überschneiden sich mit dem Vorschlag.': '{count} event(s) overlap with the proposal.',
    'Nur Termine mit Datum haben einen Kalendertag.': 'Only events with a date have a calendar day.',
    'Kalendertag': 'Calendar day',
    'Kalendertag ansehen': 'View calendar day',
    'Das Datum ist ungültig.': 'The date is invalid.',
    'Die Uhrzeit ist ungültig.': 'The time is invalid.',
    'Dieses Ziel steht nicht zur Wahl.': 'This target is not available.',
    'Vorschau aktualisieren': 'Update preview',
    'Vortag': 'Previous day',
    'Folgetag': 'Next day',
    'Nur lesend: Mailhelp trägt hier nichts ein.': 'Read only: Mailhelp adds nothing here.',
    'Der Vorschlag wurde inzwischen geändert. Angezeigt wird Version {version}.':
        'The proposal has changed meanwhile. Version {version} is shown.',
    'Diese Angaben übernehmen': 'Use these details',
    'Dieser Vorschlag ist bereits entschieden und lässt sich nicht mehr ändern.':
        'This proposal has already been decided and can no longer be changed.',
    # 9.12.1 (AP 44): possible matches in the calendar.
    'gleicher Titel': 'same title',
    'ähnlicher Titel': 'similar title',
    'gleiche Klasse oder Gruppe': 'same class or group',
    'gleiche Uhrzeit': 'same time',
    'Uhrzeit höchstens zwei Stunden entfernt': 'time at most two hours apart',
    'beide ganztägig': 'both all-day',
    'gleicher Ort': 'same place',
    'Absender der Mail nimmt teil': 'sender of the email takes part',
    'aus einer früheren Mail desselben Verlaufs angelegt': 'created from an earlier email of the same thread',
    'Möglicherweise schon im Kalender – bitte selbst entscheiden.':
        'Possibly already in the calendar – please decide yourself.',
    'Trotzdem anlegen': 'Create anyway',
    'Schon im Kalender': 'Already in the calendar',
    '„{title}“ steht möglicherweise schon im Kalender.': '“{title}” may already be in the calendar.',
    'Möglicherweise schon im Kalender: „{title}“.': 'Possibly already in the calendar: “{title}”.',
    'Soll der Termin trotzdem neu angelegt werden?': 'Should the event be created anyway?',
    '🔁 Möglicherweise schon im Kalender: „{title}“': '🔁 Possibly already in the calendar: “{title}”',
    # 9.12.2 (AP 39): reminders by kind of event.
    'Vorlauf für Reisen': 'lead for travel',
    'Vorlauf für Arzttermine': 'lead for doctor appointments',
    'Vorlauf für Ämter und Prüfungen': 'lead for offices and exams',
    'Vorlauf für Schultermine': 'lead for school events',
    'Vorlauf für Videotermine': 'lead for video calls',
    'von dir gewählt': 'chosen by you',
    'als wichtig genannt': 'called important',
    'Erinnerung: bleibt wie im Kalender': 'Reminder: stays as in the calendar',
    'Erinnerung: zum Beginn des Tages': 'Reminder: at the start of the day',
    'Erinnerung: am Vortag um {clock} Uhr': 'Reminder: the day before at {clock}',
    'Erinnerung: {days} Tage vorher um {clock} Uhr': 'Reminder: {days} days before at {clock}',
    'Zum Beginn': 'At the start',
    '10 Minuten vorher': '10 minutes before',
    '30 Minuten vorher': '30 minutes before',
    '1 Stunde vorher': '1 hour before',
    '2 Stunden vorher': '2 hours before',
    '3 Stunden vorher': '3 hours before',
    '1 Tag vorher': '1 day before',
    'Am Vortag um 18:00 Uhr': 'The day before at 18:00',
    'Am Vortag um 9:00 Uhr': 'The day before at 9:00',
    '2 Tage vorher um 18:00 Uhr': '2 days before at 18:00',
    'Zum Beginn des Tages': 'At the start of the day',
    'Vorschlag von Mailhelp': 'Suggestion by Mailhelp',
    'Keine Erinnerung': 'No reminder',
    '{minutes} Minuten vorher': '{minutes} minutes before',
    'Diese Erinnerung steht nicht zur Wahl.': 'This reminder is not available.',
    # 9.12.3: steps of a task
    'Teilschritte zu „{title}“: {created} von {total} angelegt.': 'Steps of “{title}”: {created} of {total} created.',
    '{count} unklar – Mailhelp gleicht sie weiter ab und sendet sie nicht erneut.':
        '{count} unclear – Mailhelp keeps looking them up and does not send them again.',
    '{count} nicht angelegt, weil die Freigabe nicht mehr gilt.':
        '{count} not created because the release no longer holds.',
    '{count} vom Dienst abgelehnt.': '{count} refused by the service.',
    '☑️ Teilschritte:': '☑️ Steps:',
    'Teilschritte': 'Steps',
    'Teilschritte bearbeiten': 'Edit steps',
    'Nur Aufgaben haben Teilschritte.': 'Only tasks have steps.',
    'Teilschritt {number}': 'Step {number}',
    'Quelle in der Mail': 'Source in the email',
    'Neuer Teilschritt': 'New step',
    'Speichern legt nichts an: Es entsteht eine neue Fassung, die du erneut freigibst. Ein leerer Text entfernt '
    'den Teilschritt.': 'Saving creates nothing: it makes a new version that you release again. An empty text '
                       'removes the step.',
    'Vorschlag aus der Beschreibung – erst Speichern übernimmt ihn.':
        'Suggestion from the description – only saving takes it over.',
    'Hauptaufgabe': 'Main task',
    'Vorschau beim Anbieter': 'Preview at the provider',
    'Dieser Dienst kennt keine Unteraufgaben. Die Teilschritte stehen als Liste im Text der Aufgabe:':
        'This service has no subtasks. The steps appear as a list in the text of the task:',
    'Der Vorschlag wurde inzwischen geändert. Bitte neu laden.': 'The proposal has changed in the meantime. '
                                                                 'Please reload.',
    'Höchstens {count} Teilschritte.': 'At most {count} steps.',
    'Die Hauptaufgabe braucht einen Text.': 'The main task needs a text.',
}
