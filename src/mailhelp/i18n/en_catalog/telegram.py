"""English translations: telegram domain (Planung 9.1)."""
from __future__ import annotations

CATALOG: dict[str, str] = {
    'Telegram': 'Telegram',
    'Aktuell in Telegram': 'Current in Telegram',
    'Folgt in Telegram': 'Next in Telegram',
    'Keine offene Telegram-Entscheidung.': 'No open Telegram decision.',
    'Nicht autorisierte Telegram-Anfrage': 'Unauthorised Telegram request',
    'Telegram-Eingabe ist syntaktisch ungültig und wurde verworfen.':
        'Telegram input is syntactically invalid and was discarded.',
    (
        '❌ Eine Telegram-Eingabe konnte nicht verarbeitet werden und wurde verworfen. Bitte '
        '/offen öffnen und die Aktion erneut wählen.'
    ):
        (
        '❌ A Telegram input could not be processed and was discarded. Please open /offen and '
        'choose the action again.'
    ),
    'Eigenes Briefing': 'Own briefing',
    (
        'Diese Instanz zeigt Mailhelp mit 30 vorbereiteten Beispielmails. Es wird kein '
        'Postfach, kein Telegram und kein Kalender verbunden; jede Besucherin und jeder '
        'Besucher erhält eine eigene Kopie, die zwei Stunden gilt.'
    ):
        (
        'Explore Mailhelp with 30 prepared sample emails. No mailbox, Telegram or calendar '
        'is connected. Each visitor gets a private copy that lasts for two hours.'
    ),
    (
        '<p class="meta">Stand aus offenen Anmeldeproblemen, der letzten Verbindungsprüfung und den '
        'Kontakten seit Dienststart, auf allen Seiten gleich; diese Seite führt keine '
        'Verbindungsprüfung aus. Geänderte Verbindungen werden über „Konfiguration neu '
        'laden“ aktiviert; nicht übernommene Einrichtungsentwürfe sind nicht enthalten.</p>'
    ):
        (
        '<p class="meta">State from open sign-in problems, the last connection check and the '
        'contacts since service startup, the same on every page; this page does not test '
        'connections. Activate changed connections with “Reload configuration”. Unsaved '
        'setup drafts are not included.</p>'
    ),
    '<h2>Telegram, Web und KI</h2>': '<h2>Telegram, web and AI</h2>',
    'Zurückgehaltene Telegram-Nachrichten': 'Held Telegram messages',
    'Unverarbeitete Telegram-Eingänge': 'Unprocessed Telegram updates',
    'Zugänge prüfen, Telegram-Testnachricht senden und beenden':
        'Check access, send a Telegram test message and exit',
    'Entwurf wird erstellt …': 'Creating draft …',
    'Auf diesem Gerät zuerst Push aktivieren.': 'Enable push on this device first.',
    'Der Push-Anbieter ist vorübergehend nicht erreichbar. Später erneut testen.':
        'The push provider is temporarily unavailable. Test again later.',
    'Der Serverschlüssel wurde geändert. Seite neu laden und Push neu aktivieren.':
        'The server key changed. Reload the page and enable push again.',
    'Dieser Browser unterstützt kein Web-Push.': 'This browser does not support web push.',
    'Dieser Push-Anbieter ist nicht erlaubt. Einen unterstützten Browser verwenden.':
        'This push provider is not allowed. Use a supported browser.',
    'Neue Vorschläge werden nicht per Push gemeldet.': 'New proposals will not trigger push notifications.',
    'Push ist auf diesem Gerät aktiviert.': 'Push is enabled on this device.',
    'Push ist auf diesem Gerät deaktiviert.': 'Push is disabled on this device.',
    'Test-Push wird an den Anbieter übergeben.': 'Handing the test push to the provider.',
    'Test-Push: auf diesem Gerät angekommen. Systemmeldung bitte prüfen.':
        'Test push received on this device. Please check the system notification.',
    'Web-Push ist auf dem Server nicht eingeschaltet. Unter Einrichtung einschalten und neu starten.':
        'Web push is disabled on the server. Enable it under Setup and restart.',
    'Test: Web-Push funktioniert auf diesem Gerät.': 'Test: web push works on this device.',
    (
        '<section class="card inbox-zero" aria-labelledby="inbox-zero"><p><span class="badge '
        'ok">✓</span></p><h2 id="inbox-zero">Alles erledigt! Keine offenen '
        'Entscheidungen.</h2><p>{p0}</p><dl class="kpi-tiles" aria-label="Heute">{p1}</dl><p '
        'class="meta">Letzte verarbeitete Mail: {p2} · <a href="/status">Serverstatus</a> · '
        '<a href="/briefing">Tagesüberblick</a></p></section>'
    ):
        (
        '<section class="card inbox-zero" aria-labelledby="inbox-zero"><p><span class="badge '
        'ok">✓</span></p><h2 id="inbox-zero">All done! No open decisions.</h2><p>{p0}</p><dl '
        'class="kpi-tiles" aria-label="Today">{p1}</dl><p class="meta">Last processed email: '
        '{p2} · <a href="/status">Server status</a> · <a href="/briefing">Daily '
        'overview</a></p></section>'
    ),
    (
        '<section class="card draft-box kind-draft" id="antwort" '
        'aria-labelledby="antwort-titel"><p class="kind"><span class="kind-label">✍️ '
        'Antwortentwurf</span></p><h2 id="antwort-titel">Antworten</h2><form method="post" '
        'action="/mail/{p0}/entwurf" class="draft-intents">{p1}<input type="hidden" '
        'name="mode" value="generate"><div class="actions">{p2}</div><p class="meta" '
        'role="status">Mailhelp formuliert einen Entwurf, den du vor dem Speichern prüfst. '
        'Mailhelp sendet keine E-Mails.</p></form>'
    ):
        (
        '<section class="card draft-box kind-draft" id="antwort" '
        'aria-labelledby="antwort-titel"><p class="kind"><span class="kind-label">✍️ Draft '
        'reply</span></p><h2 id="antwort-titel">Reply</h2><form method="post" '
        'action="/mail/{p0}/entwurf" class="draft-intents">{p1}<input type="hidden" '
        'name="mode" value="generate"><div class="actions">{p2}</div><p class="meta" '
        'role="status">Mailhelp drafts a reply for you to review before saving. Mailhelp '
        'does not send emails.</p></form>'
    ),
    (
        '<form method="post" action="/mail/{p0}/entwurf">{p1}<h3>Entwurf: {p2}</h3><label '
        'for="draft-editor">Antworttext</label><textarea id="draft-editor" name="text" '
        'rows="10" maxlength="8000" required{p3}>{p4}</textarea><div class="actions"><button '
        'class="button primary" name="mode" value="save">Als Entwurf im Postfach '
        'speichern</button>{p5}</div></form>'
    ):
        (
        '<form method="post" action="/mail/{p0}/entwurf">{p1}<h3>Draft: {p2}</h3><label '
        'for="draft-editor">Reply text</label><textarea id="draft-editor" name="text" '
        'rows="10" maxlength="8000" required{p3}>{p4}</textarea><div class="actions"><button '
        'class="button primary" name="mode" value="save">Save as draft in '
        'mailbox</button>{p5}</div></form>'
    ),
    'Entwurf nicht gespeichert': 'Draft not saved',
    '<h1>Entwurf nicht gespeichert</h1><p>{p0}</p>': '<h1>Draft not saved</h1><p>{p0}</p>',
    '<details><summary>Weitere Aktionen und Entwurf</summary>': '<details><summary>More actions and draft</summary>',
    '<details><summary>Stattdessen als Entwurf speichern</summary>':
        '<details><summary>Save as draft instead</summary>',
    '</ul><p>Absender: {p0}</p><button class="button">Auswahl als Entwurf speichern</button>':
        '</ul><p>Sender: {p0}</p><button class="button">Save selection as draft</button>',
    (
        '<p>Speichern ändert den Entwurf. Übernehmen erteilt keine externe Anlagefreigabe. '
        'Verbindungs- und Zieländerungen wirken nach dem nächsten Dienststart.</p>'
    ):
        (
        '<p>Saving changes the draft. Apply does not grant external creation approval. '
        'Connection and target changes take effect after the next service start.</p>'
    ),
    '<section class="card"><h2>Entwurf prüfen</h2><dl>': '<section class="card"><h2>Review draft</h2><dl>',
    (
        '<details class="card"><summary>Stattdessen nur als Entwurf hinzufügen</summary><p '
        'class="meta">Ohne Verbindungsprüfung; Zugangsdaten danach unter Zugangsdaten '
        'eintragen, den Entwurf übernehmen und Mailhelp neu starten.</p>'
    ):
        (
        '<details class="card"><summary>Add as draft instead</summary><p '
        'class="meta">Without connection check; enter credentials afterwards under '
        'Credentials, take the draft, and restart Mailhelp.</p>'
    ),
    (
        '<section class="card"><h2>Benachrichtigungen</h2><div id="push-controls" '
        'data-csrf="{p0}" data-offered="{p1}"><ol>{p2}</ol><div class="actions">{p3}</div><p '
        'id="push-status" role="status">{p4}</p>{p5}{p6}<p>{p7} Vorschläge warten schon. <a '
        'href="/offen">Offen lesen</a></p><noscript>Push aktivieren benötigt JavaScript. Die '
        'Serverstufen stehen oben.</noscript></div><p><a href="/briefing">Tagesüberblick '
        'lesen</a></p></section>'
    ):
        (
        '<section class="card"><h2>Notifications</h2><div id="push-controls" '
        'data-csrf="{p0}" data-offered="{p1}"><ol>{p2}</ol><div class="actions">{p3}</div><p '
        'id="push-status" role="status">{p4}</p>{p5}{p6}<p>{p7} proposals are already '
        'waiting. <a href="/offen">Read Open</a></p><noscript>Enabling push requires '
        'JavaScript. The server levels are shown above.</noscript></div><p><a '
        'href="/briefing">Read daily overview</a></p></section>'
    ),
    (
        '<button type="button" class="button primary" id="push-enable">Push '
        'aktivieren</button><button type="button" class="button" id="push-disable">Push '
        'deaktivieren</button><button type="button" class="button" id="push-test" '
        'disabled>Test-Push an dieses Gerät senden</button>'
    ):
        (
        '<button type="button" class="button primary" id="push-enable">Enable '
        'push</button><button type="button" class="button" id="push-disable">Disable '
        'push</button><button type="button" class="button" id="push-test" disabled>Send test '
        'push to this device</button>'
    ),
    ' <a class="button" href="/push/kanaele">Web-Push für neue Vorschläge einschalten</a>':
        ' <a class="button" href="/push/kanaele">Enable web push for new proposals</a>',
    (
        '<p>{p0}: Neue Vorschläge werden nicht per Push gemeldet. <a '
        'href="/push/kanaele?postfach={p1}">Web-Push einschalten</a></p>'
    ):
        (
        '<p>{p0}: New proposals are not reported via push. <a '
        'href="/push/kanaele?postfach={p1}">Enable web push</a></p>'
    ),
    'Web-Push bestätigen': 'Confirm web push',
    (
        '<h1>Web-Push für neue Vorschläge einschalten</h1><p>Entscheidungen und '
        'Tagesüberblick zusätzlich per Web-Push melden. Bisherige Kanäle bleiben '
        'erhalten.</p><ul>{p0}</ul><form method="post" action="/push/kanaele">{p1}<button '
        'type="submit" class="button primary">Änderung bestätigen</button></form><a '
        'href="/einstellungen?bereich=benachrichtigungen">Abbrechen</a>'
    ):
        (
        '<h1>Enable web push for new proposals</h1><p>Also report decisions and the daily '
        'overview via web push. Existing channels remain unchanged.</p><ul>{p0}</ul><form '
        'method="post" action="/push/kanaele">{p1}<button type="submit" class="button '
        'primary">Confirm change</button></form><a '
        'href="/einstellungen?bereich=benachrichtigungen">Cancel</a>'
    ),
    (
        '<p>Die gewählten Entscheidungen werden mit den aktuellen Themenregeln analysiert. '
        'Betreff, begrenzte Textauszüge und Korrekturen gehen an den aktiven KI-Anbieter. '
        'Das kann Kosten verursachen. Es werden keine Mails abgerufen oder externen Einträge '
        'angelegt.</p><label><input type="checkbox" name="confirm" value="yes" required> '
        'Datenübertragung und kostenpflichtige Analyse ausdrücklich starten</label><p>Eine '
        'neue Analyse ersetzt einen noch offenen Prüfentwurf.</p><button class="button" '
        'type="submit">Entscheidungen analysieren</button>'
    ):
        (
        '<p>The selected decisions are analyzed with the current topic rules. Subject, '
        'limited text excerpts, and corrections are sent to the active AI provider. This may '
        'incur costs. No Mails are retrieved or external entries created.</p><label><input '
        'type="checkbox" name="confirm" value="yes" required> Explicitly start data transfer '
        'and paid analysis</label><p>A new analysis replaces a still-open review '
        'draft.</p><button class="button" type="submit">Analyze decisions</button>'
    ),
    (
        '<form method="get" action="/einstellungen" class="settings-search" '
        'role="search"><label for="settings-search">Einstellung suchen</label><div '
        'class="settings-search-row"><input id="settings-search" type="search" name="suche" '
        'value="{p0}" maxlength="80" autocomplete="off" '
        'data-live-search="/api/einstellungen/suche" aria-controls="settings-live-results" '
        'placeholder="z. B. Zeitzone, Aufbewahrung, Telegram"><button '
        'class="button">Suchen</button></div><p class="meta settings-live-status" '
        'id="settings-live-status" role="status" aria-live="polite"></p><ul '
        'class="settings-live-results" id="settings-live-results" aria-label="Sofort '
        'gefundene Einstellungen" hidden></ul></form>'
    ):
        (
        '<form method="get" action="/einstellungen" class="settings-search" '
        'role="search"><label for="settings-search">Search setting</label><div '
        'class="settings-search-row"><input id="settings-search" type="search" name="suche" '
        'value="{p0}" maxlength="80" autocomplete="off" '
        'data-live-search="/api/einstellungen/suche" aria-controls="settings-live-results" '
        'placeholder="e.g. time zone, retention, Telegram"><button '
        'class="button">Search</button></div><p class="meta settings-live-status" '
        'id="settings-live-status" role="status" aria-live="polite"></p><ul '
        'class="settings-live-results" id="settings-live-results" aria-label="Immediately '
        'found settings" hidden></ul></form>'
    ),
    '<p>Aktueller Schritt: {p0} · Entwurfsversion: {p1}</p>': '<p>Current stage: {p0} · Draft version: {p1}</p>',
    (
        '<p>Windows 11 oder Docker unter Linux. Zugangsdaten unter <a '
        'href="/einstellungen/zugangsdaten">Zugangsdaten</a> eintragen (oder in .env bzw. '
        'der Prozessumgebung). Entwurf speichern verändert die aktive Konfiguration noch '
        'nicht.</p>'
    ):
        (
        '<p>Windows 11 or Docker on Linux. Enter credentials under <a '
        'href="/einstellungen/zugangsdaten">Credentials</a> (or in .env or the process '
        'environment). Saving draft does not yet change the active configuration.</p>'
    ),
    (
        '<p>Verbindungsänderungen benötigen eine aktuelle erfolgreiche Diagnose des '
        'Entwurfs. Verbindungseinstellungen benötigen nach Übernahme einen Neustart. '
        'Übernahme autorisiert keine Kalendertermine oder Aufgaben.</p>'
    ):
        (
        '<p>Connection changes require a current successful diagnosis of the draft. '
        'Connection settings require a restart after takeover. Takeover does not authorize '
        'calendar events or tasks.</p>'
    ),
    (
        '<p>Die lokale Anzeige bleibt verfügbar. Web-Push ist immer neutral. Telegram '
        'summary übermittelt Betreffzeilen und den Tagesüberblick an Telegram. Diese '
        'Inhaltsfreigabe bewusst auswählen. Bestehende Inhaltsfreigaben werden beim Upgrade '
        'übernommen.</p>'
    ):
        (
        '<p>The local display remains available. Web push is always neutral. Telegram '
        'summary transmits subject lines and the daily overview to Telegram. Choose this '
        'content sharing deliberately. Existing content sharing settings are applied during '
        'upgrade.</p>'
    ),
    '<p>sent bei Push bedeutet an den Dienst übergeben; kein Nachweis über Lesen am Endgerät. ':
        '<p>sent for push means handed over to the service; no proof of reading on the device. ',
    '<p>Push benötigt HTTPS oder localhost, Browserunterstützung, Berechtigung und ein ':
        '<p>Push requires HTTPS or localhost, browser support, permission, and a ',
    '<li><a href="/themen/entwurf/{p0}">{p1}: Vorschau anzeigen</a></li>':
        '<li><a href="/themen/entwurf/{p0}">{p1}: Show preview</a></li>',
    'Antwortentwürfe automatisch im Postfach ablegen': 'Automatically save reply drafts in the mailbox',
    'Der Code wurde an deinen Telegram-Chat gesendet.': 'The code was sent to your Telegram chat.',
    'Code aus Telegram': 'Code from Telegram',
    'Mailhelp sendet dir einen einmaligen Code in deinen Telegram-Chat.':
        'Mailhelp sends you a one-time code in your Telegram chat.',
    'Code per Telegram senden': 'Send code via Telegram',
    'Web-Push ist am Server ausgeschaltet. Unter Einrichtung einschalten und Mailhelp neu starten.':
        'Web push is disabled on the server. Enable it under Setup and restart Mailhelp.',
    'Browser kann Push': 'Browser supports push',
    'Neue Vorschläge werden per Push gemeldet': 'New proposals are notified via push',
    (
        'Zum Beispiel Name, Rolle, Signatur oder gewünschte Anrede. Die Angaben gehen nur in '
        'Antwort-Entwürfe ein und werden dafür an das KI-Modell übergeben.'
    ):
        (
        'For example name, role, signature, or preferred salutation. The details are used '
        'only in reply drafts and are passed to the AI model for that purpose.'
    ),
    'Telegram: Chat für Nachrichten': 'Telegram: chat for messages',
    'Telegram: Entscheidungen nacheinander': 'Telegram: decisions one after another',
    'Briefings als Postfachentwurf aktivieren': 'Enable briefings as mailbox draft',
    'Uhrzeiten für Postfach-Briefings': 'Times for mailbox briefings',
    'Zielpostfach für Briefings': 'Target mailbox for briefings',
    'Leere Postfach-Briefings auslassen': 'Skip empty mailbox briefings',
    'Entwurfsordner überschreiben (null: Postfachvorgabe)': 'Override draft folder (null: mailbox default)',
    'Telegram-Log aktivieren': 'Enable Telegram log',
    'Uhrzeiten, Zielpostfach und leere Briefings': 'Times, target mailbox, and empty briefings',
    'Telegram, Push und Tagesüberblick': 'Telegram, push, and daily overview',
    'Antwortentwürfe, persönliche Angaben, Termindauern und Ziele':
        'Reply drafts, personal details, event durations, and goals',
    'Telegram verwenden': 'Use Telegram',
    'Web-Push am Server aktivieren': 'Enable web push on server',
    'Telegram-Inhalte': 'Telegram content',
    (
        'Aktiviert zeitgesteuerte Briefings als IMAP-Entwürfe, Standard aus. Kein '
        'SMTP-Versand. Das Aktivieren autorisiert nur die Entwurfsablage; Kalender- und '
        'Aufgabenaktionen erfordern weiterhin eine eigene versionsbezogene Bestätigung.'
    ):
        (
        'Enables scheduled briefings as IMAP drafts, default off. No SMTP sending. Enabling '
        'authorizes only draft storage; calendar and task actions still require their own '
        'version-specific confirmation.'
    ),
    (
        'Zielpostfach für die Briefing-Entwürfe. default verwendet das erste aktive '
        'Postfach; alternativ eine aktive Postfachnummer. Das Briefing sammelt offene '
        'Entscheidungen aller Postfächer. Es wird nie an fremde Empfänger versendet.'
    ):
        (
        'Target mailbox for the briefing drafts. default uses the first active mailbox; '
        'alternatively an active mailbox number. The briefing collects open decisions from '
        'all mailboxes. It is never sent to external recipients.'
    ),
    (
        'Standard true: Ohne offene Entscheidungen und ohne relevante Zusammenfassungen wird '
        'kein leerer Entwurf angelegt. false legt stattdessen ein kurzes '
        'Alles-ruhig-Briefing ab.'
    ):
        (
        'Default true: Without open decisions and without relevant summaries, no empty draft '
        'is created. false instead creates a short all-quiet briefing.'
    ),
    (
        'Bis zu 2000 Zeichen, z. B. Name, Rolle, Signatur oder gewünschte Anrede. Diese '
        'Angaben erhält das KI-Modell beim Erstellen eines Antwort-Entwurfs. Leer bedeutet '
        'keine persönlichen Zusatzangaben. Mehr Kontext kann Ton und Inhalt des Entwurfs '
        'verändern; die Angaben werden nicht für die Mailanalyse verwendet.'
    ):
        (
        'Up to 2000 characters, e.g. name, role, signature, or desired salutation. The AI '
        'model receives this information when creating a reply draft. Empty means no '
        'personal additional information. More context can change the tone and content of '
        'the draft; the information is not used for email analysis.'
    ),
    (
        'Aufbewahrung gespeicherter Mailtexte, Bildvorschauen und lokaler Entwurfstexte; die '
        'Originalmail im Postfach wird nicht gelöscht. Standard 30 Tage. 1–3650 bedeutet '
        'volle Tage seit der letzten Aktualisierung des abgeschlossenen Vorgangs. Kleinere '
        'Werte entfernen Inhalte früher. disabled entfernt sie beim nächsten '
        'Bereinigungslauf, unlimited bewahrt sie ohne Frist auf. Offene Vorgänge bleiben '
        'geschützt. Entfernte Inhalte lassen sich durch späteres Verlängern der Frist nicht '
        'wiederherstellen.'
    ):
        (
        'Retention of stored email texts, image previews and local draft texts; the original '
        'email in the mailbox is not deleted. Default 30 days. 1–3650 means full days since '
        'the last update of the completed item. Smaller values remove content earlier. '
        'disabled removes them on the next cleanup run, unlimited keeps them without a '
        'deadline. Open items remain protected. Removed content cannot be restored by later '
        'extending the deadline.'
    ),
    (
        'Numerische Telegram-ID des einzigen Kontos, dessen Eingaben Mailhelp annimmt; '
        'größer als 0. Nachrichten anderer Konten werden ignoriert. Eine falsche ID sperrt '
        'die Bedienung über Telegram aus; die Weboberfläche bleibt nutzbar.'
    ):
        (
        'Numeric Telegram ID of the only account whose inputs Mailhelp accepts; greater than '
        '0. Messages from other accounts are ignored. A wrong ID locks out operation via '
        'Telegram; the Web interface remains usable.'
    ),
    (
        'ja (true) bietet KI-Antwortentwürfe an; benötigt drafts.enabled und den Schritt '
        'draft_reply in prompts.yaml. Ohne auto_draft wird nur nach ausdrücklichem Speichern '
        'im Entwurfsordner abgelegt. Mailhelp versendet nie selbst. Postfächer können den '
        'Wert einzeln überschreiben.'
    ):
        (
        'yes (true) offers AI reply drafts; requires drafts.enabled and the Stage '
        'draft_reply in prompts.yaml. Without auto_draft, drafts are stored only after '
        'explicit saving in the drafts folder. Mailhelp never sends itself. Mailboxes can '
        'override the Value individually.'
    ),
    (
        'ja (true) legt bei erkanntem schriftlichem Antwortbedarf automatisch einen Entwurf '
        'ab; benötigt smart_reply und drafts.enabled. Standard aus. Mailhelp versendet nie '
        'selbst. Pro Postfach überschreibbar; wird am nächsten sicheren Verarbeitungspunkt '
        'übernommen.'
    ):
        (
        'yes (true) automatically stores a draft when a written reply need is detected; '
        'requires smart_reply and drafts.enabled. Default off. Mailhelp never sends itself. '
        'Overridable per mailbox; applied at the next safe processing point.'
    ),
    (
        'Globaler Schalter für manuelle und automatische Antwortentwürfe, Standard an. false '
        'verhindert neue Entwürfe und neue Ablagen. Bereits im Postfach abgelegte Entwürfe '
        'bleiben erhalten. smart_reply und auto_draft behalten ihre eigenen Einstellungen.'
    ):
        (
        'Global switch for manual and automatic reply drafts, default on. false prevents new '
        'drafts and new stores. Drafts already stored in the mailbox are kept. smart_reply '
        'and auto_draft keep their own settings.'
    ),
    (
        'Optionaler IMAP-Entwurfsordner für alle Postfächer. null verwendet deren '
        'drafts_folder. Fehlt der bevorzugte Ordner, sucht Mailhelp nach der '
        'SPECIAL-USE-Kennzeichnung oder üblichen Entwurfsordnernamen. Keine Ordner werden '
        'angelegt. Gilt für künftige Ablagen ohne Neustart.'
    ):
        (
        'Optional IMAP drafts folder for all mailboxes. null uses their drafts_folder. If '
        'the preferred folder is missing, Mailhelp searches for the SPECIAL-USE flag or '
        'common drafts folder names. No folders are created. Applies to future stores '
        'without restart.'
    ),
    (
        'ja (true) schreibt ein separates Prüfprotokoll der Telegram-Nachrichten '
        'einschließlich Inhalten. nein (false) verzichtet darauf; Zustellungen bleiben im '
        'allgemeinen Log ohne Inhalte sichtbar.'
    ):
        (
        'yes (true) writes a separate audit log of Telegram messages including contents. no '
        '(false) omits this; deliveries remain visible in the general log without contents.'
    ),
    (
        'Mindeststufe des Telegram-Logs: DEBUG enthält Diagnoseangaben, INFO den normalen '
        'Ablauf, WARNING Warnungen und schwerere Meldungen, ERROR Fehler und CRITICAL nur '
        'schwerste Fehler.'
    ):
        (
        'Minimum level of the Telegram log: DEBUG contains diagnostic information, INFO the '
        'normal flow, WARNING warnings and more severe messages, ERROR errors, and CRITICAL '
        'only the most severe errors.'
    ),
    (
        'Telegram: Zeitlimit eines Aufrufversuchs: 1–300 Sekunden. Kleine Werte erkennen '
        'nicht antwortende Dienste schneller, können aber langsame Antworten abbrechen. '
        'Große Werte geben dem Dienst mehr Zeit und verlängern mögliche Wartezeiten.'
    ):
        (
        'Telegram: Time limit for a call attempt: 1–300 seconds. Small values detect '
        'unresponsive services faster, but can abort slow responses. Large values give the '
        'service more time and extend possible wait times.'
    ),
    (
        'Telegram: Zusätzliche Wiederholungen bei wiederholbaren Dienstfehlern: 0–10. 0 '
        'bedeutet nur den ersten Versuch, 2 erlaubt bis zu drei Versuche insgesamt. Mehr '
        'Wiederholungen können vorübergehende Fehler überbrücken, erhöhen aber Laufzeit und '
        'gegebenenfalls Kosten. Unklare externe Schreibresultate werden vor einer erneuten '
        'Anlage abgeglichen.'
    ):
        (
        'Telegram: Additional retries for retryable service errors: 0–10. 0 means only the '
        'first attempt, 2 allows up to three attempts in total. More retries can bridge '
        'temporary errors, but increase runtime and possibly costs. Unclear external write '
        'results are reconciled before a new creation.'
    ),
    (
        'Telegram: Erste Wartezeit vor einem Wiederholungsversuch: 0–30 Sekunden. 0 wartet '
        'zunächst nicht; größere Werte lassen dem Dienst mehr Erholungszeit. Weitere '
        'Wartezeiten steigen bis zur längsten Wartezeit. Ohne Wiederholungen hat dieser Wert '
        'keine Wirkung.'
    ):
        (
        'Telegram: Initial wait time before a retry: 0–30 seconds. 0 means no initial wait; '
        'larger values give the service more recovery time. Subsequent wait times increase '
        'up to the longest wait time. Without retries, this value has no effect.'
    ),
    (
        'Telegram: Obergrenze der Wartezeit zwischen Wiederholungsversuchen: 0–60 Sekunden '
        'und mindestens so groß wie die erste Wartezeit. Größere Werte erlauben längere '
        'Pausen, kleinere begrenzen die Verzögerung. Ohne Wiederholungen hat dieser Wert '
        'keine Wirkung.'
    ):
        (
        'Telegram: Upper limit of the wait time between retries: 0–60 seconds and at least '
        'as large as the initial wait time. Larger values allow longer pauses, smaller '
        'values limit the delay. Without retries, this value has no effect.'
    ),
    (
        'Gesamtzahl der Versuche beim Verstehen einer Telegram-Antwort: 1–20, einschließlich '
        'des ersten Versuchs. 1 erlaubt keinen erneuten Versuch; 3 erlaubt bis zu drei '
        'Versuche. Höhere Werte können vorübergehende KI-Fehler auffangen, verlängern aber '
        'die Verarbeitung und können mehr KI-Aufrufe verursachen.'
    ):
        (
        'Total number of attempts when understanding a Telegram reply: 1–20, including the '
        'first attempt. 1 allows no retry; 3 allows up to three attempts. Higher values can '
        'absorb temporary AI errors, but lengthen processing and can cause more AI calls.'
    ),
    (
        'Wartezeit vor einem erneuten Versuch beim Verstehen einer Telegram-Antwort: 1–86400 '
        'Sekunden. 60 bedeutet eine Minute, 300 fünf Minuten. Größere Werte geben dem Dienst '
        'mehr Erholungszeit und verzögern die Fortsetzung. Wenn nur ein Versuch erlaubt ist, '
        'entsteht keine Wiederholung.'
    ):
        (
        'Wait time before a retry when understanding a Telegram reply: 1–86400 seconds. 60 '
        'means one minute, 300 five minutes. Larger values give the service more recovery '
        'time and delay continuation. If only one attempt is allowed, no retry occurs.'
    ),
    (
        'Push aktivieren meldet diesen Browser für inhaltsneutrale Hinweise an; Mailbetreff '
        'und Mailtext werden nicht übertragen. Push deaktivieren beendet das Abonnement '
        'dieses Browsers. Andere Geräte bleiben unverändert. Die Funktion benötigt '
        'serverseitig aktiviertes Web-Push und deine Browserfreigabe; HTTPS oder localhost '
        'ist erforderlich.'
    ):
        (
        'Enable push registers this browser for content-neutral notifications; email subject '
        "and email body are not transmitted. Disable push ends this browser's subscription. "
        'Other devices remain unchanged. The feature requires Web Push enabled on the server '
        'and your browser permission; HTTPS or localhost is required.'
    ),
    'Entwurfsordner': 'Drafts folder',
    'Antwortentwürfe anbieten': 'Offer reply drafts',
    'briefing': 'briefing',
    'Server bietet Push an': 'Server offers push',
    'Telegram: berechtigte Benutzer-ID': 'Telegram: authorized user ID',
    'Antwortentwürfe zulassen': 'Allow reply drafts',
    'Telegram-Log: Mindeststufe': 'Telegram log: minimum level',
    'Postfach-Briefings': 'Mailbox briefings',
    'Prüfentwurf mit {p0} wartet.': 'Review draft with {p0} is waiting.',
    (
        '\n{p0}\n<ul class="devices">{p1}</ul>\n<form method="post" '
        'action="/geraete/alle-abmelden" class="stack" data-ends-session>\n<input '
        'type="hidden" name="csrf" value="{p2}">\n<button class="button danger" '
        'type="submit">Alle Geräte abmelden</button>\n</form>\n<p class="meta">Auch per '
        'Telegram: <code>/web_abmelden</code> meldet alle Geräte ab.</p>'
    ):
        (
        '\n{p0}\n<ul class="devices">{p1}</ul>\n<form method="post" '
        'action="/geraete/alle-abmelden" class="stack" data-ends-session>\n<input '
        'type="hidden" name="csrf" value="{p2}">\n<button class="button danger" '
        'type="submit">Sign out all devices</button>\n</form>\n<p class="meta">Also via '
        'Telegram: <code>/web_abmelden</code> signs out all devices.</p>'
    ),
    ' · Änderungen im Entwurf': ' · Changes in draft',
    (
        '<details><summary>Code aus dem Terminal verwenden</summary><p>Am Host '
        '<code>mailhelp --pair</code> ausführen; bei Docker <code>docker compose exec '
        'mailhelp mailhelp --pair --config-directory /config</code>. Der Code funktioniert '
        'auch ohne Telegram.</p></details>'
    ):
        (
        '<details><summary>Use code from the terminal</summary><p>Run <code>mailhelp '
        '--pair</code> on the host; with Docker <code>docker compose exec mailhelp mailhelp '
        '--pair --config-directory /config</code>. The code also works without '
        'Telegram.</p></details>'
    ),
    'Als Entwurf im Postfach abgelegt.': 'Saved as draft in mailbox.',
    'Als Entwurf speichern': 'Save as draft',
    'Antwort-Entwürfe sind deaktiviert.': 'Reply drafts are disabled.',
    (
        'Aufbewahrung gespeicherter Mailtexte, Bildvorschauen und lokaler Entwurfstexte; die '
        'Originalmail im Postfach wird nicht gelöscht. Standard 30 Tage.'
    ):
        (
        'Retention of stored email texts, image previews and local draft texts; the original '
        'email in the mailbox is not deleted. Default 30 days.'
    ),
    'Ein Push-Abonnement gilt nur für sein Gerät.</p>': 'A push subscription applies only to its device.</p>',
    (
        'Der Entwurf ändert eine Verbindung, die seit der Änderung noch nicht erfolgreich '
        'geprüft wurde. Bitte zuerst die Verbindungen prüfen und danach die Einstellungen '
        'übernehmen.'
    ):
        (
        'The draft changes a connection that has not been checked successfully since the '
        'change. Please check the connections first and then apply the settings.'
    ),
    'Entwurf konnte nicht erstellt werden. Bitte später erneut versuchen.':
        'Draft could not be created. Please try again later.',
    'Entwurf nicht gespeichert. ': 'Draft not saved. ',
    'Entwurf nicht gespeichert: Themendatei oder Ablage nicht lesbar.':
        'Draft not saved: topics file or storage unreadable.',
    'Entwurf nicht gespeichert; Angaben und Sitzung prüfen.': 'Draft not saved; check fields and session.',
    'Entwurf nicht gespeichert; Angaben, Version und Sitzung prüfen.':
        'Draft not saved; check fields, version, and session.',
    'Entwurf nicht lesbar.': 'Draft unreadable.',
    'Entwurf nicht verworfen; Version und Sitzung prüfen.': 'Draft not discarded; check version and session.',
    'Entwurf speichern': 'Save draft',
    'Entwurf verwerfen': 'Discard draft',
    'Entwurf übernehmen': 'Apply draft',
    'Sprache, Zeitzone, persönliche Angaben, Termindauern, Kalendererinnerung, Entwürfe und Briefings.':
        'Language, time zone, personal details, event durations, calendar reminder, drafts and briefings.',
    'Entwurf – noch nicht aktiviert': 'Draft – not yet activated',
    'Filterentwurf nicht gespeichert.': 'Filter draft not saved.',
    'IServ-Konto als Entwurf hinzufügen': 'Add IServ account as draft',
    'Im Entwurf speichern': 'Save in draft',
    'Kein eigener Entwurf.': 'No custom draft.',
    'Kein eigener Themenentwurf.': 'No custom topic draft.',
    'Kein gültiger Prüfentwurf; neu laden.': 'No valid review draft; reload.',
    'Konfiguration oder Entwurf geändert; Differenz erneut prüfen.':
        'Configuration or draft changed; check difference again.',
    'Konfiguration oder Entwurf geändert; neu einlesen und Differenz prüfen.':
        'Configuration or draft changed; reload and check difference.',
    'Konfiguration oder Entwurf geändert; neu einlesen und Änderungen prüfen.':
        'Configuration or draft changed; reload and review changes.',
    'Konfiguration, Zugangsdaten oder Entwurf geändert; Seite neu laden und prüfen.':
        'Configuration, credentials, or draft changed; reload page and check.',
    'Neutrale Telegram-Testnachricht senden': 'Send neutral Telegram test message',
    'Ordner für Antwortentwürfe': 'Folder for reply drafts',
    'Postfach als Entwurf hinzufügen': 'Add mailbox as draft',
    'Profilentwurf nicht gespeichert; Verweise, Angaben und Version prüfen.':
        'Profile draft not saved; check references, fields, and version.',
    'Prüfentwurf in einer anderen Sitzung.': 'Review draft in another session.',
    'Push-Zustand wird geprüft.': 'Push state is being checked.',
    'Ruhezeiten, Bündelung, Kanäle je Kategorie und Telegram-Inhalte':
        'Quiet hours, bundling, channels per category, and Telegram content',
    (
        'Schreibresultat unklar. Erneut speichern gleicht zuerst mit dem Postfach ab und '
        'legt den Entwurf nur an, wenn er dort fehlt.'
    ):
        (
        'Write result unclear. Saving again first reconciles with the mailbox and creates '
        'the draft only if it is missing there.'
    ),
    'Sitzung oder Entwurf nicht gültig.': 'Session or draft not valid.',
    'Telegram und Web-Push': 'Telegram and web push',
    'Test-Push an dieses Gerät senden': 'Send test push to this device',
    'Themendatei oder Entwurf nicht lesbar.': 'Topic file or draft unreadable.',
    'Themenentwurf nicht gespeichert.': 'Topic draft not saved.',
    'Verstehen einer Telegram-Antwort': 'Understanding a Telegram reply',
    'Web-Push ist deaktiviert.': 'Web push is disabled.',
    'Web-Push: Serverschlüssel wurde geändert. Geräte müssen neu aktiviert werden.':
        'Web push: server key was changed. Devices must be reactivated.',
    'Web-Push: VAPID-Absender ist ein Beispielwert. Kontaktadresse unter Einrichtung eintragen.':
        'Web push: VAPID sender is an example value. Enter contact address under Setup.',
    'entwurf': 'draft',
    'Änderung im Entwurf speichern': 'Save change in draft',
    (
        '<h1>Web-Passwort ändern</h1><p>Alternativ bleiben Terminal- und Telegram-Codes '
        'verfügbar. Am Host setzt mailhelp --reset-web-password das Passwort zurück und '
        'meldet alle Geräte ab.</p><form method="post" action="/einstellungen/web-passwort" '
        'class="stack"><input type="hidden" name="csrf" value="{p0}"><input type="hidden" '
        'name="version" value="{p1}"><label for="new-password">Neues Passwort (mindestens 12 '
        'Zeichen)</label><input id="new-password" type="password" name="password" '
        'minlength="12" maxlength="1024" autocomplete="new-password" required><button '
        'type="submit">Passwort speichern</button></form>'
    ):
        (
        '<h1>Change web password</h1><p>Terminal and Telegram codes remain available as '
        'alternatives. On the host, mailhelp --reset-web-password resets the password and '
        'signs out all devices.</p><form method="post" action="/einstellungen/web-passwort" '
        'class="stack"><input type="hidden" name="csrf" value="{p0}"><input type="hidden" '
        'name="version" value="{p1}"><label for="new-password">New password (at least 12 '
        'characters)</label><input id="new-password" type="password" name="password" '
        'minlength="12" maxlength="1024" autocomplete="new-password" required><button '
        'type="submit">Save password</button></form>'
    ),
    'Der Code konnte nicht über Telegram gesendet werden. Bitte später erneut versuchen.':
        'The code could not be sent via Telegram. Please try again later.',
    'Telegram Bot-Token': 'Telegram bot token',
    'Telegram-Bot-Token': 'Telegram bot token',
    'Push im Browser': 'Browser push',
    'Zusammenfassung (Betreffzeilen an Telegram)': 'Summary (subject lines to Telegram)',
    'Telegram, Tagesüberblick und Postfach-Briefings': 'Telegram, daily overview and mailbox briefings',
    (
        '<p>Die gewählten Entscheidungen werden mit den aktuellen Themenregeln analysiert. '
        'Betreff, begrenzte Textauszüge und Korrekturen gehen an den KI-Anbieter. Die '
        'Analyse verbraucht Punkte. Es werden keine Mails abgerufen oder externen Einträge '
        'angelegt.</p><label><input type="checkbox" name="confirm" value="yes" required> '
        'Datenübertragung und Analyse ausdrücklich starten (verbraucht '
        'Punkte)</label><p>Eine neue Analyse ersetzt einen noch offenen '
        'Prüfentwurf.</p><button class="button" type="submit">Entscheidungen '
        'analysieren</button>'
    ):
        (
        '<p>The chosen decisions are analysed with the current topic rules. Subject, limited '
        'text excerpts and corrections go to the AI provider. The analysis uses points. No '
        'emails are fetched and no external entries are created.</p><label><input '
        'type="checkbox" name="confirm" value="yes" required> Explicitly start the data '
        'transfer and analysis (uses points)</label><p>A new analysis replaces a review '
        'draft that is still open.</p><button class="button" type="submit">Analyse '
        'decisions</button>'
    ),
    'Kanäle, Zeiten und Push-Mitteilungen.': 'Channels, times and push notifications.',
}
