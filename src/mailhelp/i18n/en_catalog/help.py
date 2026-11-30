"""English translations: help domain (Planung 9.1)."""
from __future__ import annotations

CATALOG: dict[str, str] = {
    'Hilfschat öffnen': 'Open help chat',
    (
        'Mailhelp – Befehle\n/offen – aktuelle Entscheidung erneut zeigen\n/status – Zahl '
        'verarbeiteter Mails und alle offenen Vorgänge\n/abbrechen – laufende Rückfrage '
        'beenden\n/web – Link und Code für die Weboberfläche\n/web_abmelden – alle Geräte der '
        'Weboberfläche abmelden\n/hilfe – diese Übersicht\n\nVorschläge kommen einzeln '
        'nacheinander. Rückfragen beantwortest du einfach mit einer Nachricht; die nächste '
        'offene Frage folgt automatisch. Angelegt wird erst, wenn du „Im Kalender anlegen“ '
        'bzw. „Als Aufgabe anlegen“ drückst.'
    ):
        (
        'Mailhelp – commands\n/offen – show the current decision again\n/status – number of '
        'processed emails and all open items\n/abbrechen – end the running question\n/web – '
        'link and code for the web interface\n/web_abmelden – sign out all devices of the web '
        'interface\n/hilfe – this overview\n\nProposals come one after another. Answer '
        'questions simply with a message; the next open question follows automatically. '
        'Nothing is created until you press “Add to calendar” or “Add as task”.'
    ),
    '👋 Mailhelp gestartet. Befehle: /hilfe': '👋 Mailhelp started. Commands: /hilfe',
    'Unbekannter Befehl. Verfügbare Befehle: /hilfe': 'Unknown command. Available commands: /hilfe',
    (
        '<p class="notice notice-info" role="status">Tätigkeitsberichte sind ausgeschaltet. '
        'Einschalten unter <a href="{p0}">Einstellungen → Tätigkeitsberichte aktivieren</a>. '
        'Die KI-Schritte <code>activity_relevance</code> und <code>activity_events</code> '
        'müssen in <code>prompts.yaml</code> stehen (<a href="{p1}">Hilfe zu '
        'Tätigkeitsberichten</a>).</p>'
    ):
        (
        '<p class="notice notice-info" role="status">Activity reports are off. Switch on '
        'under <a href="{p0}">Settings → Enable activity reports</a>. The AI stages '
        '<code>activity_relevance</code> and <code>activity_events</code> must be in '
        '<code>prompts.yaml</code> (<a href="{p1}">Help on activity reports</a>).</p>'
    ),
    (
        '<section class="card"><h2>Manuelle Entscheidungen im aktuellen Bestand</h2><p><span '
        'class="badge ok">Schon erledigt: {p0}</span> <span class="badge">Verworfen: '
        '{p1}</span></p><p>Schon erledigte Aufgaben bleiben relevant. Diese Bestandszahlen '
        'sind unabhängig vom Zeitraum eines Tätigkeitsberichts.</p></section>'
    ):
        (
        '<section class="card"><h2>Manual decisions in the current inventory</h2><p><span '
        'class="badge ok">Already done: {p0}</span> <span class="badge">Dismissed: '
        '{p1}</span></p><p>Already done tasks remain relevant. These inventory figures are '
        'independent of the time range of an activity report.</p></section>'
    ),
    '<p>Modellbewertung: {p0} · Quelle: {p1}</p>': '<p>Model rating: {p0} · Source: {p1}</p>',
    '<p class="model-reason"><span class="meta">Modellbewertung, keine geprüfte Tatsache:</span> „{p0}“</p>':
        '<p class="model-reason"><span class="meta">Model assessment, not a verified fact:</span> “{p0}”</p>',
    '<p>Kein Wechselkurs hinterlegt.</p>': '<p>No exchange rate stored.</p>',
    (
        '<form method="post" action="/hilfe/frage" class="stack help-form"><input '
        'type="hidden" name="csrf" value="{p0}"><input type="hidden" name="key" '
        'value="{p1}"><input type="hidden" name="version" value="{p2}">{p3}<input '
        'type="hidden" name="return_to" value="{p4}"><input type="hidden" '
        'name="window_version" value="{p5}"><label for="help-question">Deine Frage zu '
        'Einstellungen und Bedienung</label><textarea id="help-question" name="frage" '
        'rows="3" maxlength="8000" required>{p6}</textarea>{p7}<button class="button '
        'primary" type="submit">Frage senden</button></form>'
    ):
        (
        '<form method="post" action="/hilfe/frage" class="stack help-form"><input '
        'type="hidden" name="csrf" value="{p0}"><input type="hidden" name="key" '
        'value="{p1}"><input type="hidden" name="version" value="{p2}">{p3}<input '
        'type="hidden" name="return_to" value="{p4}"><input type="hidden" '
        'name="window_version" value="{p5}"><label for="help-question">Your question about '
        'settings and operation</label><textarea id="help-question" name="frage" rows="3" '
        'maxlength="8000" required>{p6}</textarea>{p7}<button class="button primary" '
        'type="submit">Send question</button></form>'
    ),
    (
        '<details class="help-cost-hint"><summary>Kostenpflichtig</summary><p '
        'class="meta">Frage, kurzer Verlauf und passende Abschnitte der '
        'Mailhelp-Dokumentation gehen an den aktiven KI-Anbieter und können Kosten '
        'verursachen. Keine Passwörter oder Tokens eingeben. Der Hilfschat erklärt nur; er '
        'ändert keine Einstellungen.</p></details>'
    ):
        (
        '<details class="help-cost-hint"><summary>May incur costs</summary><p '
        'class="meta">The question, short history, and relevant sections of the Mailhelp '
        'documentation are sent to the active AI provider and may incur costs. Do not enter '
        'passwords or tokens. The help chat only explains; it does not change '
        'settings.</p></details>'
    ),
    (
        '<details class="help-cost-hint"><summary>Verbraucht Punkte</summary><p '
        'class="meta">Frage, kurzer Verlauf und passende Abschnitte der '
        'Mailhelp-Dokumentation gehen an den KI-Anbieter; jede Antwort verbraucht Punkte. '
        'Keine Passwörter oder Zugangsdaten eingeben. Der Hilfschat erklärt nur; er ändert '
        'keine Einstellungen.</p></details>'
    ):
        (
        '<details class="help-cost-hint"><summary>Uses points</summary><p class="meta">The '
        'question, short history and relevant sections of the Mailhelp documentation are '
        'sent to the AI provider; every answer uses points. Do not enter passwords or '
        'credentials. The help chat only explains; it does not change settings.</p></details>'
    ),
    (
        '<form method="post" action="/hilfe/leeren"><input type="hidden" name="csrf" '
        'value="{p0}"><input type="hidden" name="version" value="{p1}"><input type="hidden" '
        'name="key" value="{p2}"><input type="hidden" name="return_to" value="{p3}"><button '
        'class="button" type="submit">Chat leeren</button></form>'
    ):
        (
        '<form method="post" action="/hilfe/leeren"><input type="hidden" name="csrf" '
        'value="{p0}"><input type="hidden" name="version" value="{p1}"><input type="hidden" '
        'name="key" value="{p2}"><input type="hidden" name="return_to" value="{p3}"><button '
        'class="button" type="submit">Clear chat</button></form>'
    ),
    '<h1>Hilfe und Dokumentation</h1>{p0}': '<h1>Help and documentation</h1>{p0}',
    (
        '<p class="eyebrow">{p0}</p><h1>{p1}</h1><pre class="help-text">{p2}</pre><p '
        'class="meta">Quelle: {p3} · <a href="/hilfe/dokumentation">Alle Abschnitte</a></p>'
    ):
        (
        '<p class="eyebrow">{p0}</p><h1>{p1}</h1><pre class="help-text">{p2}</pre><p '
        'class="meta">Source: {p3} · <a href="/hilfe/dokumentation">All sections</a></p>'
    ),
    '<li>{p0} (frühere Dokumentationsfassung)</li>': '<li>{p0} (previous documentation version)</li>',
    '<a href="/hilfe/dokumentation">Alle Abschnitte</a>': '<a href="/hilfe/dokumentation">All sections</a>',
    (
        'Die mitgelieferte Dokumentation ist nicht verfügbar oder gehört zu einer anderen '
        'Version. Einstellungen und Suche funktionieren weiterhin.'
    ):
        (
        'The bundled documentation is not available or belongs to a different version. '
        'Settings and search still work.'
    ),
    'Der Hilfschat ist in dieser Installation nicht aktiv. Die Dokumentation bleibt lesbar.':
        'The help chat is not active in this installation. The documentation remains readable.',
    (
        '<button name="window_action" value="close" aria-label="Hilfschat '
        'schließen">×</button></form></header><div id="help-window-content">'
    ):
        (
        '<button name="window_action" value="close" aria-label="Close help '
        'chat">×</button></form></header><div id="help-window-content">'
    ),
    (
        '<button class="help-fab" name="window_action" value="open" aria-label="Hilfschat '
        'öffnen" title="Hilfschat öffnen" aria-controls="help-window"><svg viewBox="0 0 24 '
        '24" aria-hidden="true" class="nav-icon"><path d="M4 5h16v11H9l-5 4z M8 9h8 M8 '
        '12h5"/></svg></button></form><section id="help-window" class="help-{p0}" '
        'role="region" aria-label="Hilfe zu Einstellungen"{p1}><header '
        'class="help-window-head"><h2 tabindex="0" title="Zum Verschieben ziehen oder '
        'Pfeiltasten verwenden" aria-keyshortcuts="ArrowLeft ArrowRight ArrowUp '
        'ArrowDown">Hilfe zu Einstellungen</h2><form method="post" action="/hilfe/fenster">'
    ):
        (
        '<button class="help-fab" name="window_action" value="open" aria-label="Open help '
        'chat" title="Open help chat" aria-controls="help-window"><svg viewBox="0 0 24 24" '
        'aria-hidden="true" class="nav-icon"><path d="M4 5h16v11H9l-5 4z M8 9h8 M8 '
        '12h5"/></svg></button></form><section id="help-window" class="help-{p0}" '
        'role="region" aria-label="Help with settings"{p1}><header '
        'class="help-window-head"><h2 tabindex="0" title="Drag to move or use arrow keys" '
        'aria-keyshortcuts="ArrowLeft ArrowRight ArrowUp ArrowDown">Help with '
        'settings</h2><form method="post" action="/hilfe/fenster">'
    ),
    (
        '<p>Die Verbindungen werden erneut lesend geprüft. Danach wird die Konfiguration '
        'aktiviert und der Normalbetrieb im selben Prozess gestartet. Anschließend steht der '
        'Web-Lernmodus bereit.</p><label><input type="checkbox" name="confirm" value="yes" '
        'required> Konfiguration speichern und Normalbetrieb starten</label>'
    ):
        (
        '<p>The connections are checked again in read-only mode. Then the configuration is '
        'activated and normal operation is started in the same process. After that, the web '
        'learning mode is ready.</p><label><input type="checkbox" name="confirm" value="yes" '
        'required> Save configuration and start normal operation</label>'
    ),
    (
        '<h1>Einrichtung abgeschlossen</h1><p>Mailhelp aktiviert jetzt den '
        'Normalbetrieb.</p><p><a class="button" href="/lernen">Zum Lernmodus</a></p>'
    ):
        (
        '<h1>Setup completed</h1><p>Mailhelp is now activating normal operation.</p><p><a '
        'class="button" href="/lernen">Go to learning mode</a></p>'
    ),
    '<p><a href="{p0}">Hilfe zum Lernen aus Entscheidungen</a></p>':
        '<p><a href="{p0}">Help on learning from decisions</a></p>',
    '<a class="ask-help" href="/hilfe?einstellung={p0}">Dazu fragen</a></div>':
        '<a class="ask-help" href="/hilfe?einstellung={p0}">Ask about this</a></div>',
    '<p><a class="button" href="/hilfe">Hilfe zu Einstellungen</a></p>':
        '<p><a class="button" href="/hilfe">Help for settings</a></p>',
    'Tätigkeitsberichte: Welche Termine gehörten im Zeitraum zu einem Thema?':
        'Activity reports: Which events belonged to a topic in the time range?',
    'Standardordner für Tätigkeitsberichte': 'Default folder for activity reports',
    'Wechselkurs (USD je EUR)': 'Exchange rate (USD per EUR)',
    'Wechselkurs vom': 'Exchange rate as of',
    'Hilfschat anbieten': 'Offer help chat',
    'Hilfschat: längste Frage (Zeichen)': 'Help chat: longest question (characters)',
    'Hilfschat: Dokumentation je Frage (Bytes)': 'Help chat: documentation per question (bytes)',
    'Hilfschat: Fragen je Minute': 'Help chat: questions per minute',
    'Tätigkeitsberichte aktivieren': 'Enable activity reports',
    'Tätigkeitsbericht: höchstens Mails': 'Activity report: maximum Mails',
    'Tätigkeitsbericht: höchstens KI-Aufrufe': 'Activity report: maximum AI calls',
    'Tätigkeitsbericht: Anteil am KI-Budget': 'Activity report: share of AI budget',
    'Tätigkeitsbericht: Zeichen je Volltext': 'Activity report: characters per full text',
    'Tätigkeitsbericht: Mails ohne Termine exportieren': 'Activity report: export Mails without events',
    'Lernmodus: parallele KI-Aufrufe': 'Learning mode: parallel AI calls',
    'Tätigkeitsberichte aufbewahren (Tage)': 'Retain activity reports (days)',
    'Modelle, Bildauswertung, Lernmodus, Hilfschat, Tätigkeitsberichte und Kosten':
        'Models, image evaluation, learning mode, help chat, activity reports, and costs',
    'Lernmodus': 'Learning mode',
    'Hilfschat': 'Help chat',
    'Tätigkeitsberichte': 'Activity reports',
    (
        'Bezugsdatum des manuell gepflegten Wechselkurses im Format JJJJ-MM-TT, z. B. '
        '2026-10-12. null lässt das Datum offen. Es kennzeichnet die Aktualität des Kurses '
        'und verändert den Umrechnungsfaktor nicht. Ein Datum ist nur mit gesetztem '
        'Wechselkurs erlaubt.'
    ):
        (
        'Reference date of the manually maintained exchange rate in YYYY-MM-DD format, e.g. '
        '2026-10-12. null leaves the date open. It indicates how current the rate is and '
        'does not change the conversion factor. A date is only allowed with an exchange rate '
        'set.'
    ),
    (
        'Strompreis für lokale KI-Kostenschätzungen: 0–100 EUR/kWh. 0.30 bedeutet 30 Cent je '
        'kWh. Ein höherer Preis erhöht die Schätzung proportional; 0 ergibt keine '
        'geschätzten Stromkosten. Der Wert beeinflusst weder Cloudpreise noch den '
        'Stromverbrauch.'
    ):
        (
        'Electricity price for local AI cost estimates: 0–100 EUR/kWh. 0.30 means 30 cents '
        'per kWh. A higher price increases the estimate proportionally; 0 yields no '
        'estimated electricity costs. The value affects neither cloud prices nor electricity '
        'consumption.'
    ),
    (
        'ja (true) erlaubt Tätigkeitsberichte in der Weboberfläche: ein reiner Lesedurchlauf '
        'durch ein Postfach zu einem Thema mit XLSX-Export; benötigt die Schritte '
        'activity_relevance und activity_events in prompts.yaml. nein (false) blendet die '
        'Funktion aus.'
    ):
        (
        'yes (true) allows activity reports in the Web interface: a read-only pass through a '
        'Mailbox on a topic with XLSX export; requires the Stages activity_relevance and '
        'activity_events in prompts.yaml. no (false) hides the feature.'
    ),
    (
        'Gleichzeitige KI-Aufrufe im Lernmodus (--learn): 1–100; Standard 4. Mehr parallele '
        'Aufrufe beschleunigen das Lernen und erhöhen Lastspitzen; das Minutenbudget '
        'limits.llm_calls_per_minute gilt weiterhin.'
    ):
        (
        'Concurrent AI calls in learning mode (--learn): 1–100; default 4. More parallel '
        'calls speed up learning and increase load spikes; the per-minute budget '
        'limits.llm_calls_per_minute still applies.'
    ),
    (
        'Aufbewahrung gespeicherter Tätigkeitsberichte und ihrer Exporte; das Postfach '
        'bleibt unverändert. 1–3650 bedeutet volle Tage seit der letzten Aktualisierung des '
        'abgeschlossenen Vorgangs. Kleinere Werte entfernen Inhalte früher. disabled '
        'entfernt sie beim nächsten Bereinigungslauf, unlimited bewahrt sie ohne Frist auf. '
        'Offene Vorgänge bleiben geschützt. Entfernte Inhalte lassen sich durch späteres '
        'Verlängern der Frist nicht wiederherstellen.'
    ):
        (
        'Retention of saved activity reports and their exports; the Mailbox remains '
        'unchanged. 1–3650 means full days since the last update of the completed item. '
        'Smaller values remove contents earlier. disabled removes them on the next cleanup '
        'run, unlimited retains them without a Deadline. Open items remain protected. '
        'Removed contents cannot be restored by later extending the Deadline.'
    ),
    (
        'ja (true) bietet den Hilfschat an: Er erklärt Einstellungen und Bedienwege mit der '
        'mitgelieferten Dokumentation über die aktive KI-Anbindung; Frage, kurzer Verlauf '
        'und passende Abschnitte gehen dafür an den KI-Anbieter und verursachen Kosten. nein '
        '(false) nimmt keine neuen Fragen an; die Dokumentation bleibt lesbar. Standard ja.'
    ):
        (
        'yes (true) offers the help chat: It explains settings and operating procedures '
        'using the included documentation via the active AI connection; the question, short '
        'history, and matching sections are sent to the AI provider for this and incur '
        'costs. no (false) does not accept new questions; the documentation remains '
        'readable. Default yes.'
    ),
    (
        'Längste Frage an den Hilfschat: 100–8000 Zeichen; Standard 4000. Längere Fragen '
        'werden mit Hinweis abgewiesen, nicht gekürzt.'
    ):
        (
        'Longest question to the help chat: 100–8000 characters; default 4000. Longer '
        'questions are rejected with a notice, not shortened.'
    ),
    (
        'Höchstens so viele Bytes Dokumentation gehen je Frage mit: 2000–48000; Standard '
        '24000. Mehr Kontext kann Antworten vollständiger machen und erhöht Kosten.'
    ):
        (
        'At most this many bytes of documentation are included per question: 2000–48000; '
        'default 24000. More context can make answers more complete and increases costs.'
    ),
    'Bewertung und Abgleich': 'Assessment and matching',
    'Der Hilfschat ist ausgeschaltet; es wird kein weiterer KI-Aufruf gestartet.':
        'The help chat is disabled; no further AI call will be started.',
    (
        'Dazu enthält die Mailhelp-Dokumentation keinen passenden Abschnitt. Bitte die Frage '
        'genauer fassen oder in der Hilfe unter „Alle Abschnitte“ nachsehen.'
    ):
        (
        'The Mailhelp documentation has no matching section. Please make the question more '
        'specific or open “All sections” in Help.'
    ),
    'Die mitgelieferte Dokumentation ist nicht verfügbar; der Hilfschat antwortet nicht.':
        'The included documentation is unavailable; the help chat cannot answer.',
    (
        'Der Hilfschat ist nicht eingerichtet: In prompts.yaml fehlt der Schritt '
        'settings_help. Den Block aus der mitgelieferten prompts.yaml übernehmen.'
    ):
        (
        'The help chat is not configured: settings_help is missing in prompts.yaml. Copy the '
        'block from the included prompts.yaml.'
    ),
    ' (Wechselkurs vom {p0})': ' (Exchange rate as of {p0})',
    'Aufbewahrung gespeicherter Tätigkeitsberichte und ihrer Exporte; das Postfach bleibt unverändert.':
        'Retention of stored activity reports and their exports; the mailbox remains unchanged.',
    'Der Hilfschat ist nicht aktiv.': 'The help chat is not active.',
    'Beispielwerte der Demo. In deiner eigenen Instanz stehen hier deine verbrauchten Punkte.':
        'Example values of the demo. In your own instance this page shows the points you used.',
    'Punkte für Details berühren oder mit der Maus zeigen; alle Werte in der Tabelle.':
        'Touch or hover over points for details; all values in the table.',
    'Ungültige Angabe. Bitte Format und Feldhilfe beachten.': 'Invalid field. Please observe format and field help.',
    'kein Wechselkurs hinterlegt': 'no exchange rate stored',
    'lernmodus': 'learning mode',
    '<h1>Hilfe</h1>': '<h1>Help</h1>',
    'Hilfe': 'Help',
    'Keine offenen Punkte: alle Einstellungen sind aktiv.': 'Nothing open: all settings are active.',
    'kein Bewertungsstand (Verbrauch wird nicht erfasst)': 'no valuation (usage is not recorded)',
    'Gilt nur für danach beginnende Aufrufe; erfasster Verbrauch wird nicht neu bewertet.':
        'Applies only to calls that begin afterwards; recorded usage is not revalued.',
    'Betreiber: neuen Bewertungsstand für den Punkteverbrauch festlegen (gilt für danach beginnende KI-Aufrufe)':
        'Operator: set a new valuation for the usage in points (applies to AI calls that begin afterwards)',
    'Verbrauch': 'Usage',
    'KI-Verarbeitung für dich, in Punkten. Schätzungen erscheinen getrennt davon.':
        'AI processing for you, in points. Estimates are shown separately.',
    'Die Verbrauchserfassung ist für diese Instanz noch nicht eingerichtet.':
        'Usage recording has not been set up for this instance yet.',
    'Betreiber: Bewertungsstand {revision}, {rate} USD je EUR, Aufschlag {markup} %.':
        'Operator: valuation {revision}, {rate} USD per EUR, markup {markup} %.',
    'Punkte': 'Points',
    (
        '</fieldset><fieldset><legend>3. Punktegrenze</legend><label>Punktegrenze für diesen '
        'Lauf<input name="points" type="number" min="1" max="10000000" step="1" value="{p0}" '
        'required></label><p>Der Lauf hält an, bevor er die Grenze überschreiten würde. '
        'Gelesen wird ohne Änderung am Postfach. Es entstehen keine Termine oder '
        'Aufgaben.</p></fieldset><p>4. Die Schätzung zeigt den Verbrauch in Punkten, bevor '
        'du den Lauf ausdrücklich startest.</p><button class="button">Schätzung '
        'anzeigen</button></form>'
    ):
        (
        '</fieldset><fieldset><legend>3. Points limit</legend><label>Points limit for this '
        'run<input name="points" type="number" min="1" max="10000000" step="1" value="{p0}" '
        'required></label><p>The run stops before it would exceed the limit. Mail is read '
        'without changing the mailbox. No events or tasks are created.</p></fieldset><p>4. '
        'The estimate shows the usage in points before you explicitly start the '
        'run.</p><button class="button">Show estimate</button></form>'
    ),
    (
        '<details class="help-cost-hint"><summary>Verbraucht Punkte</summary><p>Eine Analyse '
        'überträgt die auf der Unterseite genannten Daten an den KI-Anbieter und verbraucht '
        'Punkte erst nach deiner ausdrücklichen Startfreigabe. Das Öffnen dieser Seite '
        'startet keine Analyse.</p></details>'
    ):
        (
        '<details class="help-cost-hint"><summary>Uses points</summary><p>An analysis sends '
        'the data named on the subpage to the AI provider and uses points only after you '
        'explicitly start it. Opening this page does not start an analysis.</p></details>'
    ),
    '<details class="rule-reanalyze"><summary>Neue Analyse vorbereiten (verbraucht Punkte)</summary>':
        '<details class="rule-reanalyze"><summary>Prepare a new analysis (uses points)</summary>',
    (
        '<input type="hidden" name="selection" value="{p0}"><button class="button">Lesenden '
        'Lernlauf starten (verbraucht Punkte)</button>'
    ):
        (
        '<input type="hidden" name="selection" value="{p0}"><button class="button">Start '
        'read-only learning run (uses points)</button>'
    ),
    'Angehalten: Punktegrenze, Sitzung oder Konfiguration prüfen.':
        'Stopped: check the points limit, session or configuration.',
    'Bewertung geändert, bitte Schätzung prüfen.': 'Valuation changed, please check the estimate.',
    'Die Punktegrenze reicht für die Schätzung nicht aus.': 'The points limit does not cover the estimate.',
    'Die Punktegrenze reicht für die Schätzung nicht aus. Bitte mindestens {p0} angeben.':
        'The points limit does not cover the estimate. Please enter at least {p0}.',
    'Die Punktegrenze wird vor jedem Aufruf geprüft; der Lauf hält an, bevor sie überschritten würde.':
        'The points limit is checked before every call; the run stops before it would be exceeded.',
    (
        'Entdecke neue Themen in vorhandenen Mails. Prüfe erst Auswahl und Verbrauch, dann '
        'gib den lesenden Lauf ausdrücklich frei.'
    ):
        (
        'Discover new topics in existing emails. Check the selection and usage first, then '
        'explicitly approve the read-only run.'
    ),
    'Geschätzter Verbrauch: etwa {estimate}; ungünstigster Fall: höchstens {worst}.':
        'Estimated usage: about {estimate}; worst case: at most {worst}.',
    'Reserviert: {reserved} der Punktegrenze von {limit}.': 'Reserved: {reserved} of the points limit of {limit}.',
    'Tatsächlich verbraucht: {points}.': 'Actually used: {points}.',
    'Verbrauchte Punkte nach Tag und Schritt.': 'Points used by day and step.',
    (
        'Geschätzter Verbrauch: bis etwa {points} bei vollständig relevanten Mails. Basis: '
        '{relevance} Relevanz- und {events} Terminmessungen; andere Textlängen und '
        'Wiederholungen verändern den Verbrauch.'
    ):
        (
        'Estimated usage: up to about {points} if all emails are relevant. Basis: '
        '{relevance} relevance and {events} date measurements; other text lengths and '
        'retries change the usage.'
    ),
    'Der Verbrauch in Punkten lässt sich noch nicht schätzen.': 'The usage in points cannot be estimated yet.',
    'Bericht starten (verbraucht Punkte)': 'Start report (uses points)',
    'Tätigkeitsberichte sind in dieser Instanz ausgeschaltet; der Betreiber kann sie einschalten.':
        'Activity reports are switched off in this instance; the operator can switch them on.',
    (
        '<p>Mailhelp analysiert diese Mail (Analyserunde {p0}) mit den aktuellen '
        'Einstellungen erneut. Bestehende Vorschläge und Entscheidungen bleiben erhalten; '
        'neue Befunde erscheinen nur als unbestätigte Vorschläge, nichts wird automatisch '
        'angelegt.</p><p class="meta">Höchstens {p1} KI-Aufrufe, die Punkte verbrauchen; '
        'heute noch {p2} von {p3} Nachanalysen möglich. Den tatsächlichen Verbrauch zeigt '
        'die Seite „Verbrauch“.</p><form method="post" action="/mail/{p4}/nachanalyse">'
    ):
        (
        '<p>Mailhelp analyzes this Email (analysis round {p0}) again with the current '
        'Settings. Existing Proposals and decisions are retained; new findings appear only '
        'as unconfirmed Proposals, nothing is created automatically.</p><p class="meta">At '
        'most {p1} AI calls that use points; today {p2} of {p3} reanalyses still possible. '
        'The “Usage” page shows the actual usage.</p><form method="post" '
        'action="/mail/{p4}/nachanalyse">'
    ),
    'Bewertungsstand {revision}: {rate} USD je EUR, Aufschlag {markup} %':
        'Valuation {revision}: {rate} USD per EUR, markup {markup} %',
    'Bewertungsstand fehlt: mailhelp --set-valuation USD_JE_EUR AUFSCHLAG_PROZENT':
        'Valuation missing: mailhelp --set-valuation USD_PER_EUR MARKUP_PERCENT',
    (
        'Betreiber: Einrichtung der Kundeninstanz prüfen (Kundenmodus, Bewertungsstand, '
        'Preisannahme, KI-Zugang, zentrale Anmeldung, Ersteinrichtung, Betreiberzugang); ändert nichts'
    ):
        (
        'Operator: check the setup of the customer instance (customer mode, valuation, price '
        'assumption, AI access, central sign-in, first setup, operator access); changes nothing'
    ),
    # 9.3: operator's AI access and central sign-in
    'Mit --check-instance: KI-Zugang und zentrale Anmeldung zusätzlich über das Netz prüfen':
        'With --check-instance: also check AI access and central sign-in over the network',
    'KI-Zugang des Betreibers gesetzt (OPENROUTER_API_KEY)': "Operator's AI access set (OPENROUTER_API_KEY)",
    'KI-Zugang fehlt: OPENROUTER_API_KEY in operator.env bereitstellen':
        'AI access missing: provide OPENROUTER_API_KEY in operator.env',
    'Zentrale Anmeldung fehlt: MAILHELP_HOSTED_AUTH_* in operator.env bereitstellen':
        'Central sign-in missing: provide MAILHELP_HOSTED_AUTH_* in operator.env',
    'Zentrale Anmeldung: Datei nicht lesbar ({files})': 'Central sign-in: file not readable ({files})',
    'Zentrale Anmeldung konfiguriert, Instanz {instance}': 'Central sign-in configured, instance {instance}',
    'Online: OpenRouter nimmt den Schlüssel an, Modelle verfügbar':
        'Online: OpenRouter accepts the key, models available',
    'Online: KI-Zugang nicht nutzbar ({code})': 'Online: AI access not usable ({code})',
    'Online: zentrale Anmeldung über mTLS erreichbar': 'Online: central sign-in reachable over mTLS',
    'Online: zentrale Anmeldung nicht erreichbar ({reason})': 'Online: central sign-in not reachable ({reason})',
}
