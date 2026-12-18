"""English translations: setup domain (Planung 9.1)."""
from __future__ import annotations

CATALOG: dict[str, str] = {
    'Geräte': 'Devices',
    'Auf Zielprofil {name} umstellen': 'Switch to target profile {name}',
    'Zielprofil: {profile} · {target}': 'Target profile: {profile} · {target}',
    'Postfach': 'Mailbox',
    'Verschlüsselt / Passwortgeschützt': 'Encrypted / password protected',
    'Zielprofil nicht verfügbar – Zugriff prüfen oder Ziel umstellen':
        'Target profile not available – check access or switch the target',
    'Nach einem Neustart abgeglichen; der aktuelle Stand wird angezeigt.':
        'Reconciled after a restart; the current state is shown.',
    'Durch einen Neustart unterbrochen – bitte prüfen und erneut auslösen.':
        'Interrupted by a restart – please check and trigger again.',
    'Sitzung abgelaufen; verbleibende Serientermine bleiben unverändert.':
        'Session expired; the remaining events of the series stay unchanged.',
    'Zielprofil nicht verfügbar; gesamte Serie bleibt unverändert':
        'Target profile not available; the whole series stays unchanged',
    '🔐 Alle Geräte der Weboberfläche wurden abgemeldet ({count}).':
        '🔐 All devices of the web interface were signed out ({count}).',
    'Zielprofil nicht mehr konfiguriert oder nicht verfügbar': 'Target profile no longer configured or not available',
    'Websitzung vor Ausführung ungültig geworden': 'Web session became invalid before execution',
    'Anlage blockiert: Freigabe, Vorschlagsversion oder Websitzung ist nicht mehr gültig.':
        'Creation blocked: approval, proposal version or web session is no longer valid.',
    'Nur für Postfach (leer: alle)': 'Only for mailbox (empty: all)',
    'Postfach {number}': 'Mailbox {number}',
    'Sitzung inzwischen abgelaufen.': 'The session has expired in the meantime.',
    'alle Postfächer': 'all mailboxes',
    'alle Postfächer · Treffer: {count} · zuletzt: {when}': 'all mailboxes · matches: {count} · last: {when}',
    'IServ-Konto': 'IServ account',
    'Postfach ohne Thema': 'Mailbox without a topic',
    '<h2 id="imap-fehler">Aktuelle IMAP-Abruffehler</h2>': '<h2 id="imap-fehler">Current IMAP polling errors</h2>',
    'Gekoppelte Geräte': 'Paired devices',
    '<h2>Letzte Abfrage je Postfach</h2>': '<h2>Last poll per mailbox</h2>',
    'Der Neustart ist fehlgeschlagen. Deine bisherige Demo bleibt erhalten.':
        'The restart failed. Your existing demo has been preserved.',
    'Am Host Web-Passwort zurücksetzen und alle Websitzungen abmelden':
        'Reset the web password on this host and sign out all web sessions',
    'bei --check-access den tatsächlich verwendeten IMAP-Benutzernamen und das Passwort im Terminal ausgeben':
        'With --check-access, display the IMAP username and password actually used in this terminal',
    (
        'konfiguriertes imap.historical_start und den gespeicherten historischen Startpunkt '
        'für diesen Abruf aufheben'
    ):
        'Ignore imap.historical_start and the saved historical starting point for this invocation',
    (
        'Postfach (imap.mailboxes.id) oder alle aktivierten Postfächer für --learn und '
        '--decision-test; bei mehreren aktivierten Postfächern erforderlich'
    ):
        (
        'Mailbox (imap.mailboxes.id) or all enabled mailboxes for --learn and '
        '--decision-test; required when several mailboxes are enabled'
    ),
    'Nummer eines Postfachs oder „alle“ erwartet': 'Expected a mailbox number or “all”',
    'Zielprofil ist nicht konfiguriert': 'Target profile is not configured',
    '--show-imap-credentials ist nur zusammen mit --check-access zulässig':
        '--show-imap-credentials requires --check-access',
    'Mehrere Postfächer aktiviert: --mailbox NUMMER oder --mailbox alle angeben':
        'Several mailboxes are enabled: use --mailbox NUMMER or --mailbox all',
    'ACHTUNG: IMAP-Zugangsdaten werden nur in diesem Terminal ausgegeben.':
        'WARNING: IMAP credentials will be displayed only in this terminal.',
    'Web-Passwort zurückgesetzt; alle Websitzungen abgemeldet. Neuen Code mit mailhelp --pair anfordern.':
        'Web password reset; all web sessions signed out. Request a new code with mailhelp --pair.',
    'Sitzung abgelaufen. Bitte erneut anmelden.': 'Session expired. Please sign in again.',
    'An den Anbieter übergeben. Warte auf dieses Gerät.': 'Handed to the provider. Waiting for this device.',
    (
        'Der Anbieter hat angenommen, das Gerät hat nichts angezeigt. Fokus-Modus, '
        'Systemeinstellungen und Energiesparen prüfen.'
    ):
        (
        'The provider accepted the push but the device displayed nothing. Check Focus mode, '
        'system settings and power saving.'
    ),
    'Dieses Gerät muss neu aktiviert werden.': 'Enable push on this device again.',
    'Vom Anbieter abgelehnt. Gerät neu aktivieren und Kontaktadresse des Servers prüfen.':
        'Rejected by the provider. Enable this device again and check the server’s contact address.',
    '<p class="meta">Postfach: {p0}</p>': '<p class="meta">Mailbox: {p0}</p>',
    (
        '<section class="settings-section" id="settings-credentials" '
        'aria-labelledby="credentials-title"><h2 '
        'id="credentials-title">Zugangsdaten</h2><p>Passwörter und API-Schlüssel verwalten. '
        'Bestehende Werte bleiben verborgen. Ein neuer Wert ersetzt nur den gewählten Zugang '
        'in <code>.env</code> und wirkt nach einem Neustart.</p>'
    ):
        (
        '<section class="settings-section" id="settings-credentials" '
        'aria-labelledby="credentials-title"><h2 '
        'id="credentials-title">Credentials</h2><p>Manage passwords and API keys. Existing '
        'values remain hidden. A new value replaces only the selected credential in '
        '<code>.env</code> and takes effect after a restart.</p>'
    ),
    (
        '<p class="card-links"><a class="button" href="/einstellungen/zugangsdaten">Alle '
        'Zugangsdaten und neue Konten</a> <a class="button" href="/einrichtung">Verbindungen '
        'einrichten</a> <a class="button" href="/diagnose">Zugriffe prüfen</a></p></section>'
    ):
        (
        '<p class="card-links"><a class="button" href="/einstellungen/zugangsdaten">All '
        'credentials and new accounts</a> <a class="button" href="/einrichtung">Set up '
        'connections</a> <a class="button" href="/diagnose">Check access</a></p></section>'
    ),
    '<p class="meta">Der Zugang wird bisher aus den globalen Zugangsdaten geerbt.</p>':
        '<p class="meta">The credential is currently inherited from the global credentials.</p>',
    'Die Zugangsdatenverwaltung ist derzeit nicht verfügbar.': 'Credential management is currently unavailable.',
    (
        '<button type="submit" class="button" formaction="/einrichtung/pruefen" data-check '
        'formnovalidate>Prüfen</button>'
    ):
        (
        '<button type="submit" class="button" formaction="/einrichtung/pruefen" data-check '
        'formnovalidate>Check</button>'
    ),
    (
        '<button type="submit" class="button" formaction="/einrichtung/pruefen" data-check '
        'formnovalidate>Alles prüfen</button>'
    ):
        (
        '<button type="submit" class="button" formaction="/einrichtung/pruefen" data-check '
        'formnovalidate>Check all</button>'
    ),
    '<h3>{p0} Schritt {p1}: {p2} <a href="/einrichtung/schritt/{p3}">Zu Schritt {p4}</a></h3>':
        '<h3>{p0} Stage {p1}: {p2} <a href="/einrichtung/schritt/{p3}">Go to stage {p4}</a></h3>',
    (
        '<label>Web-Passwort (mindestens 12 Zeichen)<input type="password" name="password" '
        'minlength="12" maxlength="1024" autocomplete="new-password"></label>'
    ):
        (
        '<label>Web password (at least 12 characters)<input type="password" name="password" '
        'minlength="12" maxlength="1024" autocomplete="new-password"></label>'
    ),
    'Einrichtung nicht gespeichert': 'Setup not saved',
    (
        'Eingaben und Verbindungsdaten prüfen. Bei einem Versionskonflikt die Einrichtung '
        'neu laden. Gespeicherte Zugangsdaten bleiben erhalten; Passwörter werden nicht '
        'erneut angezeigt.'
    ):
        (
        'Check entries and connection data. In case of a version conflict, reload the setup. '
        'Saved credentials are retained; passwords are not shown again.'
    ),
    'Einrichtung abgeschlossen': 'Setup completed',
    (
        '<p>Schuladresse, Postfach und Zugangsdaten gemeinsam prüfen und aktivieren. Der '
        'Abruf startet ohne manuellen Neustart. Leere Zugangsfelder verwenden vorhandene '
        'Werte. Elternbriefe gelten immer als relevant.</p><p>Ein Datum wie 01.09.2026 oder '
        '2026-09-01 gilt ab 00:00 Uhr in {p0}. Ein ISO-8601-Zeitpunkt benötigt einen '
        'UTC-Offset, z. B. 2026-09-01T00:00:00+02:00.</p>'
    ):
        (
        '<p>Check and activate school address, mailbox, and credentials together. Retrieval '
        'starts without a manual restart. Empty credential fields use existing values. '
        'Parent letters are always considered relevant.</p><p>A date such as 01.09.2026 or '
        '2026-09-01 applies from 00:00 in {p0}. An ISO 8601 timestamp requires a UTC offset, '
        'e.g. 2026-09-01T00:00:00+02:00.</p>'
    ),
    (
        '<label for="iserv-mailbox-{p0}">Einstellungen und Zielprofil von '
        'Postfach</label><select id="iserv-mailbox-{p1}" name="mailbox">{p2}</select>'
    ):
        (
        '<label for="iserv-mailbox-{p0}">Settings and target profile of '
        'mailbox</label><select id="iserv-mailbox-{p1}" name="mailbox">{p2}</select>'
    ),
    '<section class="card"><h2>{p0} · {p1}</h2><p class="meta">{p2} · Postfach {p3} · {p4}</p>':
        '<section class="card"><h2>{p0} · {p1}</h2><p class="meta">{p2} · Mailbox {p3} · {p4}</p>',
    '<p class="meta">Es sind bereits zehn IServ-Konten eingerichtet.</p>':
        '<p class="meta">Ten IServ accounts are already set up.</p>',
    '<section class="card"><h2>IServ-Konto hinzufügen</h2><p class="meta">Nummer {p0}</p>':
        '<section class="card"><h2>Add IServ account</h2><p class="meta">Number {p0}</p>',
    '<p class="meta">Zugangsdaten ISERV_{p0}_USERNAME und ISERV_{p1}_PASSWORD.</p>':
        '<p class="meta">Credentials ISERV_{p0}_USERNAME and ISERV_{p1}_PASSWORD.</p>',
    (
        'Verbindung geprüft und Konto gespeichert. Der Abruf startet ohne Neustart im '
        'nächsten sicheren Mailzyklus; offene Rückfragen gegebenenfalls zuerst beantworten.'
    ):
        (
        'Connection checked and account saved. Retrieval starts without a restart in the '
        'next safe mail cycle; answer any open questions first if applicable.'
    ),
    '<p><a class="button" href="/lernen/postfach">Aus dem Postfach lernen</a></p>':
        '<p><a class="button" href="/lernen/postfach">Learn from mailbox</a></p>',
    (
        '<h2>Neuer Lernlauf</h2><form method="get" action="/lernen/postfach" '
        'class="learning-steps"><fieldset><legend>1. Postfach und Ordner</legend><label '
        'for="learning-mailbox">Postfach</label><select id="learning-mailbox" '
        'name="mailbox">{p0}</select><button class="button small" name="prepare" value="1" '
        'formnovalidate>Ordner laden</button><p class="meta">Nach einem Postfachwechsel '
        'zuerst dessen gespeicherte Ordner laden. Dabei werden keine Mails '
        'abgerufen.</p><fieldset><legend>Ordner auswählen</legend>'
    ):
        (
        '<h2>New learning run</h2><form method="get" action="/lernen/postfach" '
        'class="learning-steps"><fieldset><legend>1. Mailbox and folders</legend><label '
        'for="learning-mailbox">Mailbox</label><select id="learning-mailbox" '
        'name="mailbox">{p0}</select><button class="button small" name="prepare" value="1" '
        'formnovalidate>Load folders</button><p class="meta">After changing mailbox, first '
        'load its saved folders. No Mails are retrieved in the '
        'process.</p><fieldset><legend>Select folders</legend>'
    ),
    (
        '<p>Konfigurierte Modelle (einschließlich Ausweichrouten): {p0}.</p><p>Aktuelle '
        'Modellpreise einschließlich Ausgabe und Reasoning selbst prüfen. Die '
        'Preisobergrenze ist deine manuelle Annahme; Anbieterabrechnungen können abweichen. '
        'Gelesen wird ohne Änderung am Postfach. Es entstehen keine Termine oder '
        'Aufgaben.</p></fieldset><p>4. Die Schätzung zeigt Tokens und Kosten, bevor du den '
        'Lauf ausdrücklich startest.</p><button class="button">Schätzung '
        'anzeigen</button></form>'
    ):
        (
        '<p>Configured models (including fallback routes): {p0}.</p><p>Check current model '
        'prices including output and reasoning yourself. The price cap is your manual '
        'assumption; provider billing may differ. Reading is done without changes to the '
        'mailbox. No events or tasks are created.</p></fieldset><p>4. The estimate shows '
        'tokens and costs before you explicitly start the run.</p><button '
        'class="button">Show estimate</button></form>'
    ),
    '<option value="{p0}" selected>Postfach nicht verfügbar</option>':
        '<option value="{p0}" selected>Mailbox not available</option>',
    'Kein aktives Postfach. Bitte zuerst ein Postfach aktivieren.':
        'No active mailbox. Please activate a mailbox first.',
    (
        '<p>Auswahl: Postfach {p0}, {p1} Mails, Ordner {p2}.</p><p>Typische Schätzung: {p3} '
        'Tokens, etwa {p4} USD zur Preisannahme. Ungünstigster Fall (jede Mail an der '
        'Größengrenze, alle Wiederholungen): {p5} Tokens, {p6} USD. Das Budget wird vor '
        'jedem Aufruf geprüft; der Lauf hält an, bevor es überschritten würde.</p>'
    ):
        (
        '<p>Selection: mailbox {p0}, {p1} mails, folder {p2}.</p><p>Typical estimate: {p3} '
        'tokens, about {p4} USD at the assumed price. Worst case (every email at the size '
        'limit, all retries): {p5} tokens, {p6} USD. The budget is checked before each call; '
        'the run stops before it would be exceeded.</p>'
    ),
    (
        '<h3>{p0}</h3><input type="hidden" name="index" value="{p1}"><label>Titel<input '
        'name="name" value="{p2}" required></label><label '
        'for="learning-description-{p3}">Beschreibung</label><textarea '
        'id="learning-description-{p4}" name="description" required>{p5}</textarea><label '
        'for="learning-kind-{p6}">Übernahme</label><select id="learning-kind-{p7}" '
        'name="kind">{p8}</select><label><input type="checkbox" name="global"{p9}>Für alle '
        'Postfächer</label><label><input type="checkbox" name="block_senders"{p10}>Absender '
        'bei Ausschlussthema ignorieren</label><ul>'
    ):
        (
        '<h3>{p0}</h3><input type="hidden" name="index" value="{p1}"><label>Title<input '
        'name="name" value="{p2}" required></label><label '
        'for="learning-description-{p3}">Description</label><textarea '
        'id="learning-description-{p4}" name="description" required>{p5}</textarea><label '
        'for="learning-kind-{p6}">Apply</label><select id="learning-kind-{p7}" '
        'name="kind">{p8}</select><label><input type="checkbox" name="global"{p9}>For all '
        'mailboxes</label><label><input type="checkbox" name="block_senders"{p10}>Ignore '
        'senders for exclusion topic</label><ul>'
    ),
    '<p><a href="/lernen/postfach">Lernlauf neu laden</a></p>':
        '<p><a href="/lernen/postfach">Reload learning run</a></p>',
    '<p class="meta">Es sind bereits {p0} Postfächer eingerichtet.</p>':
        '<p class="meta">There are already {p0} mailboxes set up.</p>',
    (
        '<section class="card" id="postfach-hinzufuegen"><h2>Postfach '
        'hinzufügen</h2><p>Mailhelp meldet sich an, prüft die Ordner und startet den Abruf '
        'ohne Neustart. Erst nach erfolgreicher Prüfung werden Postfach {p0} und die '
        'Zugangsdaten <code>{p1}</code>/<code>{p2}</code> gespeichert. Ein Datum gilt ab '
        '00:00 Uhr in {p3}.</p>'
    ):
        (
        '<section class="card" id="postfach-hinzufuegen"><h2>Add mailbox</h2><p>Mailhelp '
        'signs in, checks the folders, and starts retrieval without a restart. Only after '
        'successful verification are mailbox {p0} and the credentials '
        '<code>{p1}</code>/<code>{p2}</code> saved. A date applies from 00:00 in {p3}.</p>'
    ),
    '<dt>Laufende Mails in Postfach {p0}</dt><dd>{p1} werden mit configuration_changed zurückgehalten.</dd>':
        '<dt>In-progress mails in mailbox {p0}</dt><dd>{p1} are held with configuration_changed.</dd>',
    '<dt>Postfach</dt><dd>{p0}</dd>': '<dt>Mailbox</dt><dd>{p0}</dd>',
    '<dt>Postfach {p0} ({p1})</dt><dd>': '<dt>Mailbox {p0} ({p1})</dt><dd>',
    '<dt>IServ-Konto {p0} ({p1})</dt><dd>': '<dt>IServ account {p0} ({p1})</dt><dd>',
    '<dt>Zielprofil {p0} ({p1})</dt><dd>': '<dt>Target profile {p0} ({p1})</dt><dd>',
    '<section class="card"><h2>Zielprofil hinzufügen</h2>': '<section class="card"><h2>Add target profile</h2>',
    (
        '<p class="settings-shortcuts"><a class="button small" '
        'href="#postfach-hinzufuegen">Postfach hinzufügen</a> <a class="button small" '
        'href="/einstellungen/iserv">IServ-Konten</a> <a class="button small" '
        'href="/einstellungen/zielprofile">Zielprofile</a> <a class="button small" '
        'href="/einstellungen/absender">Globale Absenderfilter</a> <a class="button small" '
        'href="/einstellungen/zugangsdaten">Zugangsdaten</a></p>'
    ):
        (
        '<p class="settings-shortcuts"><a class="button small" '
        'href="#postfach-hinzufuegen">Add mailbox</a> <a class="button small" '
        'href="/einstellungen/iserv">IServ accounts</a> <a class="button small" '
        'href="/einstellungen/zielprofile">Target profiles</a> <a class="button small" '
        'href="/einstellungen/absender">Global sender filters</a> <a class="button small" '
        'href="/einstellungen/zugangsdaten">Credentials</a></p>'
    ),
    (
        'Verbindung geprüft und Postfach gespeichert. Der Abruf startet ohne Neustart im '
        'nächsten sicheren Mailzyklus.'
    ):
        'Connection checked and mailbox saved. Retrieval starts without restart in the next safe mail cycle.',
    '<a class="button" href="/einrichtung">Einrichtung öffnen</a>':
        '<a class="button" href="/einrichtung">Open setup</a>',
    (
        '<p class="notice warn">VAPID-Absender ist ein Beispielwert. Eine gültige '
        'Kontaktadresse unter Einrichtung eintragen.</p>'
    ):
        '<p class="notice warn">VAPID sender is an example value. Enter a valid contact address under Setup.</p>',
    (
        '<li>Die Kopie gehört zu einem anderen Zielprofil. Es gilt die zuerst verarbeitete '
        'Mail; hier wurde kein weiterer Vorschlag erzeugt.</li>'
    ):
        (
        '<li>The copy belongs to a different target profile. The first processed Email '
        'applies; no further Proposal was generated here.</li>'
    ),
    (
        '<p>Themen, Prompts, Postfächer, Zugangsdaten und Zielprofile am nächsten sicheren '
        'Zeitpunkt übernehmen. Unfertige Analysen werden zuvor abgeschlossen. Web-Zugang und '
        'Datenverzeichnis benötigen einen Neustart.</p><form method="post" '
        'action="/dienst/neu-laden"><input type="hidden" name="csrf" value="{p0}"><input '
        'type="hidden" name="version" value="{p1}"><input type="hidden" name="key" '
        'value="{p2}"><input type="hidden" name="revision" value="{p3}"><button '
        'class="button">Konfiguration ausdrücklich neu laden</button></form>'
    ):
        (
        '<p>Take Topics, Prompts, mailboxes, credentials and target profiles at the next '
        'safe Time. Unfinished analyses are completed beforehand. Web access and data '
        'directory require a restart.</p><form method="post" '
        'action="/dienst/neu-laden"><input type="hidden" name="csrf" value="{p0}"><input '
        'type="hidden" name="version" value="{p1}"><input type="hidden" name="key" '
        'value="{p2}"><input type="hidden" name="revision" value="{p3}"><button '
        'class="button">Explicitly reload configuration</button></form>'
    ),
    'Stand oder Sitzung geändert; neu laden.': 'State or session changed; reload.',
    'Stand oder Sitzung geändert.': 'State or session changed.',
    '<h1>Zugangsdaten</h1>': '<h1>Credentials</h1>',
    (
        '<p>Gespeicherte Werte werden nie angezeigt. Ein neuer Wert ersetzt den bisherigen '
        'in der Datei .env im Konfigurationsverzeichnis. MAILHELP_WEB_SECRET wird hier nicht '
        'geändert, weil das alle Sitzungen beenden würde.</p>'
    ):
        (
        '<p>Stored values are never displayed. A new value replaces the previous one in the '
        '.env file in the configuration directory. MAILHELP_WEB_SECRET is not changed here '
        'because that would end all sessions.</p>'
    ),
    '<p><a class="button" href="/einstellungen/iserv">IServ-Verbindung prüfen und aktivieren</a></p>':
        '<p><a class="button" href="/einstellungen/iserv">Check and activate IServ connection</a></p>',
    (
        '{p0} gespeichert. Diagnose und Einrichtung verwenden den Wert sofort, der Mailabruf '
        'nach dem nächsten Neustart.'
    ):
        '{p0} saved. Diagnostics and setup use the value immediately, mail retrieval after the next restart.',
    'Zugangsdaten': 'Credentials',
    (
        'Konten verbinden, allgemeine Regeln festlegen und gezielt je Postfach anpassen. '
        'Jede Änderung wird vor dem Speichern noch einmal angezeigt.'
    ):
        (
        'Connect accounts, define general rules, and customize per mailbox. Every change is '
        'shown again before saving.'
    ),
    (
        '<p class="settings-shortcuts"><a class="button small" href="/geraete">Geräte</a> <a '
        'class="button small" href="/einstellungen/neustarten">Mailhelp neu starten</a> <a '
        'class="button small danger" href="/einstellungen/beenden">Mailhelp beenden</a></p>'
    ):
        (
        '<p class="settings-shortcuts"><a class="button small" href="/geraete">Devices</a> '
        '<a class="button small" href="/einstellungen/neustarten">Restart Mailhelp</a> <a '
        'class="button small danger" href="/einstellungen/beenden">Quit Mailhelp</a></p>'
    ),
    'Zugangsdaten gespeichert': 'Credentials saved',
    '<p><a class="button" href="/einstellungen?bereich=zugangsdaten">Zurück zu Zugangsdaten</a></p>':
        '<p><a class="button" href="/einstellungen?bereich=zugangsdaten">Back to Credentials</a></p>',
    '<h1>Zugangsdaten gespeichert</h1>': '<h1>Credentials saved</h1>',
    (
        'Zugangsdaten in .env gespeichert. Sie werden nach einem Neustart verwendet; '
        'Prozessvariablen haben weiterhin Vorrang.'
    ):
        'Credentials saved in .env. They are used after a restart; process variables still take precedence.',
    (
        '<p class="card-links"><a class="button" href="/einrichtung">Einrichtung</a> <a '
        'class="button" href="/einstellungen/postfaecher">Postfächer</a> <a class="button" '
        'href="/einstellungen/iserv">IServ-Konten</a> <a class="button" '
        'href="/einstellungen/zugangsdaten">Zugangsdaten</a> <a class="button" '
        'href="/einstellungen/zielprofile">Zielprofile</a> <a class="button" '
        'href="/diagnose">Verbindungen prüfen</a> <a class="button" '
        'href="/einstellungen/benachrichtigungen">Benachrichtigungsprofil</a> <a '
        'class="button" href="/benachrichtigungen">Zustellhistorie</a></p>'
    ):
        (
        '<p class="card-links"><a class="button" href="/einrichtung">Setup</a> <a '
        'class="button" href="/einstellungen/postfaecher">Mailboxes</a> <a class="button" '
        'href="/einstellungen/iserv">IServ accounts</a> <a class="button" '
        'href="/einstellungen/zugangsdaten">Credentials</a> <a class="button" '
        'href="/einstellungen/zielprofile">Target profiles</a> <a class="button" '
        'href="/diagnose">Check connections</a> <a class="button" '
        'href="/einstellungen/benachrichtigungen">Notification profile</a> <a class="button" '
        'href="/benachrichtigungen">Delivery history</a></p>'
    ),
    '<p>Fehlende Kanäle zuerst in der <a href="/diagnose">Diagnose</a> und Einrichtung aktivieren. ':
        '<p>Activate missing channels first in the <a href="/diagnose">Diagnosis</a> and Setup. ',
    '<p><a class="button primary" href="/einrichtung">Differenz prüfen und ausdrücklich übernehmen</a></p>':
        '<p><a class="button primary" href="/einrichtung">Review difference and explicitly take</a></p>',
    (
        '. Lesbarkeit beweist keine Schreibberechtigung. Postfächer hinzufügen oder '
        'entfernen: <a href="/einstellungen/postfaecher">Einstellungen → Postfächer</a>.</p>'
    ):
        (
        '. Readability does not prove write permission. Add or remove mailboxes: <a '
        'href="/einstellungen/postfaecher">Settings → Mailboxes</a>.</p>'
    ),
    '<h1>Einrichtung</h1>': '<h1>Setup</h1>',
    '<p>Unabhängige Prüfungen mit Zeitlimit. Zugangsdaten ': '<p>Independent checks with time limit. Credentials ',
    '<a href="/einstellungen">Geräteabonnement</a>. Ohne JavaScript sind Browserberechtigungen ':
        '<a href="/einstellungen">Device subscription</a>. Without JavaScript, browser permissions are ',
    'Einrichtung': 'Setup',
    '<li>Aktion einer anderen Sitzung · wartet seit {p0}</li>':
        '<li>Action from another session · queued since {p0}</li>',
    '--mailbox {mailbox}: kein aktiviertes Postfach mit dieser Nummer':
        '--mailbox {mailbox}: no enabled mailbox with this number',
    'Web-Passwort': 'Web password',
    'IServ-Adresse': 'IServ address',
    'Zielprofil': 'Target profile',
    'Dieses Postfach im Tagesüberblick zeigen': 'Show this mailbox in the daily overview',
    'Die Mail ist im Postfach nicht mehr abrufbar.': 'The email is no longer retrievable in the mailbox.',
    'Das Postfach wurde neu nummeriert; die ursprüngliche Mail ist nicht mehr eindeutig.':
        'The mailbox was renumbered; the original email is no longer unambiguous.',
    'Das Postfach ist nicht erreichbar.': 'The mailbox is unreachable.',
    'Die Sitzung, die die Nachanalyse gestartet hat, wurde beendet.':
        'The session that started the re-analysis has ended.',
    'Die Sitzung wurde inzwischen beendet. Bitte erneut anmelden und neu starten.':
        'The session has since ended. Please sign in again and restart.',
    'Neueste Mails zuerst (alle Postfächer)': 'Newest Mails first (all mailboxes)',
    'Web: Sitzungsdauer (Tage)': 'Web: session duration (days)',
    'Sitzungen, Netzwerkzugriff, Geräte, Neustart und Beenden':
        'Sessions, network access, devices, restart, and shutdown',
    'Web und Geräte': 'Web and devices',
    'IMAP-Verbindungsart': 'IMAP connection type',
    (
        'Die Bestätigung stammte von einem früheren Mailhelp-Start, zum Beispiel von vor '
        'einem Neustart. Bitte hier erneut bestätigen.'
    ):
        (
        'The confirmation came from an earlier Mailhelp start, for example from before a '
        'restart. Please confirm again here.'
    ),
    (
        'Standardsprache der Weboberfläche: de (Deutsch) oder en (Englisch). Ein Browser, '
        'der eine Sprache gewählt hat oder Englisch bevorzugt, sieht diese. Die KI-Prompts, '
        'Themen und die Auswertung der Mails bleiben deutsch. Der Wechsel wirkt nach einem '
        'Neustart.'
    ):
        (
        'Default language of the web interface: de (Deutsch) or en (English). A browser that '
        'has selected a language or prefers English sees that one. The AI prompts, topics, '
        'and the statistics of the Mails remain German. The change takes effect after a '
        'restart.'
    ),
    (
        'Größte Datei, die als Original gespeichert wird: 1024–104857600 Bytes (Standard '
        '26214400 Bytes = 25 MiB). Größere Anhänge bleiben nur im Postfach.'
    ):
        (
        'Largest file stored as original: 1024–104857600 bytes (default 26214400 bytes = 25 '
        'MiB). Larger attachments remain only in the mailbox.'
    ),
    (
        'Höchstens so viele neue Mails nimmt ein Abrufdurchlauf über alle Postfächer auf: '
        '1–1000; Standard 25. Größere Werte arbeiten Rückstände schneller ab, verlängern '
        'aber einen einzelnen Durchlauf; kleinere verteilen die Arbeit auf mehr Durchläufe. '
        '--max-mails ersetzt den Wert für einen einzelnen Lauf.'
    ):
        (
        'At most this many new Mails a fetch run across all mailboxes ingests: 1–1000; '
        'default 25. Larger values process backlogs faster but lengthen a single run; '
        'smaller values spread the work over more runs. --max-mails overrides the value for '
        'a single run.'
    ),
    (
        'ja (true) wählt je Durchlauf die neuesten Mails über alle Postfächer und Ordner '
        'nach Empfangszeit. nein (false) arbeitet Postfach für Postfach und Ordner für '
        'Ordner in der konfigurierten Reihenfolge. Die Einstellung bestimmt nur die '
        'Reihenfolge, nicht welche Mails verarbeitet werden.'
    ):
        (
        'yes (true) selects the newest Mails across all mailboxes and folders by received '
        'time for each run. no (false) processes mailbox by mailbox and folder by folder in '
        'the configured order. The setting determines only the order, not which Mails are '
        'processed.'
    ),
    (
        'So lange bleibt ein gekoppeltes Gerät angemeldet, bevor es neu gekoppelt werden '
        'muss: 1–365 Tage; Standard 30. Kürzere Werte verringern das Risiko verlorener '
        'Geräte, längere ersparen Kopplungen.'
    ):
        (
        'A paired device remains signed in for this long before it must be paired again: '
        '1–365 days; default 30. Shorter values reduce the risk of lost Devices, longer ones '
        'save pairings.'
    ),
    (
        'IMAP: Zeitlimit eines Aufrufversuchs: 1–300 Sekunden. Kleine Werte erkennen nicht '
        'antwortende Dienste schneller, können aber langsame Antworten abbrechen. Große '
        'Werte geben dem Dienst mehr Zeit und verlängern mögliche Wartezeiten.'
    ):
        (
        'IMAP: Timeout of a call attempt: 1–300 seconds. Small values detect unresponsive '
        'services faster but can abort slow responses. Large values give the service more '
        'time and extend possible wait times.'
    ),
    (
        'IMAP: Zusätzliche Wiederholungen bei wiederholbaren Dienstfehlern: 0–10. 0 bedeutet '
        'nur den ersten Versuch, 2 erlaubt bis zu drei Versuche insgesamt. Mehr '
        'Wiederholungen können vorübergehende Fehler überbrücken, erhöhen aber Laufzeit und '
        'gegebenenfalls Kosten. Unklare externe Schreibresultate werden vor einer erneuten '
        'Anlage abgeglichen.'
    ):
        (
        'IMAP: Additional retries for retryable service errors: 0–10. 0 means only the first '
        'attempt, 2 allows up to three attempts in total. More retries can bridge temporary '
        'errors but increase runtime and possibly costs. Unclear external write results are '
        'reconciled before a new creation.'
    ),
    (
        'IMAP: Erste Wartezeit vor einem Wiederholungsversuch: 0–30 Sekunden. 0 wartet '
        'zunächst nicht; größere Werte lassen dem Dienst mehr Erholungszeit. Weitere '
        'Wartezeiten steigen bis zur längsten Wartezeit. Ohne Wiederholungen hat dieser Wert '
        'keine Wirkung.'
    ):
        (
        'IMAP: Initial wait time before a retry: 0–30 seconds. 0 means no initial wait; '
        'larger values give the service more recovery time. Subsequent wait times increase '
        'up to the longest wait time. Without retries, this value has no effect.'
    ),
    (
        'IMAP: Obergrenze der Wartezeit zwischen Wiederholungsversuchen: 0–60 Sekunden und '
        'mindestens so groß wie die erste Wartezeit. Größere Werte erlauben längere Pausen, '
        'kleinere begrenzen die Verzögerung. Ohne Wiederholungen hat dieser Wert keine '
        'Wirkung.'
    ):
        (
        'IMAP: Upper limit of the wait time between retries: 0–60 seconds and at least as '
        'large as the initial wait time. Larger values allow longer pauses, smaller values '
        'limit the delay. Without retries, this value has no effect.'
    ),
    (
        'Neue Fragen je Sitzung und Minute: 1–20; Standard 6. Das globale KI-Aufruflimit '
        'gilt zusätzlich; eine wiederholte Abfrage derselben Frage zählt nicht.'
    ):
        (
        'New questions per session and minute: 1–20; default 6. The global AI call limit '
        'applies additionally; a repeated query of the same question does not count.'
    ),
    'IMAP-Server': 'IMAP server',
    'iserv': 'iserv',
    'IMAP': 'IMAP',
    'IMAP-Port': 'IMAP port',
    'Postfach abrufen': 'Fetch mailbox',
    'Für dieses Postfach ist kein Thema eingeschaltet.': 'No topic is enabled for this mailbox.',
    'IServ-Elternbrief: immer relevant.': 'IServ parent letter: always relevant.',
    'Postfach {p0}': 'Mailbox {p0}',
    'Postfach {p0} · {p1}: {p2}': 'Mailbox {p0} · {p1}: {p2}',
    'Postfach {p0} – ': 'Mailbox {p0} – ',
    'Postfach {p0}: ': 'Mailbox {p0}: ',
    '{p0} · Postfach {p1} · ': '{p0} · Mailbox {p1} · ',
    '{p0} – Postfach {p1} ({p2})': '{p0} – Mailbox {p1} ({p2})',
    (
        '🌐 Mailhelp-Weboberfläche öffnen:\n{p0}/anmelden?code={p1}\n\nCode: {p2} – 10 Minuten '
        'gültig, für ein Gerät. Nicht weitergeben.'
    ):
        (
        '🌐 Open Mailhelp web interface:\n{p0}/anmelden?code={p1}\n\nCode: {p2} – valid for 10 '
        'minutes, for one device. Do not share.'
    ),
    (
        '🔐 Neues Gerät für die Mailhelp-Weboberfläche gekoppelt: „{p0}“.\nWarst du das nicht? '
        '/web_abmelden meldet alle Geräte ab.'
    ):
        (
        "🔐 New device linked to the Mailhelp web interface: “{p0}”.\nWasn't that you? "
        '/web_abmelden logs out all devices.'
    ),
    'Die Sitzung ist abgelaufen; die Frage wurde nicht gesendet.':
        'The session has expired; the question was not sent.',
    ' <span class="badge">dieses Gerät</span>': ' <span class="badge">this device</span>',
    ' Mailhelp liest das Postfach dafür nur, verändert nichts und legt nichts an.':
        ' Mailhelp only reads the mailbox for this, changes nothing and creates nothing.',
    '<dt>IServ-Konten</dt><dd>keine</dd>': '<dt>IServ accounts</dt><dd>none</dd>',
    (
        '<form method="post" action="/anmelden/passwort" class="stack"><input type="hidden" '
        'name="csrf" value="{p0}"><label for="password">Web-Passwort</label><input '
        'id="password" type="password" name="password" maxlength="1024" '
        'autocomplete="current-password" required><button '
        'type="submit">Anmelden</button></form>'
    ):
        (
        '<form method="post" action="/anmelden/passwort" class="stack"><input type="hidden" '
        'name="csrf" value="{p0}"><label for="password">Web password</label><input '
        'id="password" type="password" name="password" maxlength="1024" '
        'autocomplete="current-password" required><button type="submit">Sign '
        'in</button></form>'
    ),
    '<p><a href="/einstellungen/web-passwort">Web-Passwort festlegen oder ändern</a></p>':
        '<p><a href="/einstellungen/web-passwort">Set or change web password</a></p>',
    (
        '<p>Dieses Gerät ist noch nicht gekoppelt. {p0}</p>\n<form method="post" '
        'action="/anmelden/code" class="stack">\n<input type="hidden" name="csrf" '
        'value="{p1}">\n<button class="button primary" type="submit">{p2}</button>\n</form>'
    ):
        (
        '<p>This device is not yet paired. {p0}</p>\n<form method="post" '
        'action="/anmelden/code" class="stack">\n<input type="hidden" name="csrf" '
        'value="{p1}">\n<button class="button primary" type="submit">{p2}</button>\n</form>'
    ),
    (
        '<p>{p0} Er gilt 10 Minuten.</p>\n<form method="post" action="/anmelden" '
        'class="stack">\n<input type="hidden" name="csrf" value="{p1}">\n<label '
        'for="code">{p2}</label>\n<input id="code" name="code" inputmode="numeric" '
        'autocomplete="one-time-code" pattern="[0-9 ]{{4,5}}"\n maxlength="5" required '
        'autofocus value="{p3}">\n<label for="geraet">Gerätename <span '
        'class="hint">(optional)</span></label>\n<input id="geraet" name="geraet" '
        'maxlength="60" autocomplete="off" placeholder="z. B. iPhone">\n<button class="button '
        'primary" type="submit">Gerät koppeln</button>\n</form>\n<form method="post" '
        'action="/anmelden/code" class="secondary-form">\n<input type="hidden" name="csrf" '
        'value="{p4}">\n<button class="button link" type="submit">{p5}</button>\n</form>'
    ):
        (
        '<p>{p0} It is valid for 10 minutes.</p>\n<form method="post" action="/anmelden" '
        'class="stack">\n<input type="hidden" name="csrf" value="{p1}">\n<label '
        'for="code">{p2}</label>\n<input id="code" name="code" inputmode="numeric" '
        'autocomplete="one-time-code" pattern="[0-9 ]{{4,5}}"\n maxlength="5" required '
        'autofocus value="{p3}">\n<label for="geraet">Device name <span '
        'class="hint">(optional)</span></label>\n<input id="geraet" name="geraet" '
        'maxlength="60" autocomplete="off" placeholder="e.g. iPhone">\n<button class="button '
        'primary" type="submit">Pair device</button>\n</form>\n<form method="post" '
        'action="/anmelden/code" class="secondary-form">\n<input type="hidden" name="csrf" '
        'value="{p4}">\n<button class="button link" type="submit">{p5}</button>\n</form>'
    ),
    '<section class="card narrow">\n<h1>Gerät koppeln</h1>\n{p0}{p1}\n</section>':
        '<section class="card narrow">\n<h1>Pair device</h1>\n{p0}{p1}\n</section>',
    'Alle Postfächer': 'All mailboxes',
    'Angaben und Zugangsdaten prüfen. Bei gesetzten Prozessvariablen haben deren Werte Vorrang.':
        'Check fields and credentials. If process variables are set, their values take precedence.',
    (
        'Angaben und Zugangsdaten prüfen. Bei gesetzten Prozessvariablen haben deren Werte '
        'Vorrang. Das Postfach muss bereits aktiv sein.'
    ):
        (
        'Check fields and credentials. If process variables are set, their values take '
        'precedence. The mailbox must already be active.'
    ),
    'Angaben, Version und Sitzung prüfen.': 'Check fields, version and session.',
    'Auf Zielprofil {p0} umstellen': 'Switch to target profile {p0}',
    'Aus dem Postfach lernen': 'Learn from mailbox',
    (
        'Danach ist diese Weboberfläche nicht erreichbar. Laufende Requests können bis zum '
        'Timeout dauern. Offene Vorgänge bleiben gespeichert. Neustart erfolgt am PC oder '
        'über den Container/Dienst; ein Supervisor kann automatisch neu starten. Windows und '
        'andere Prozesse werden nicht beendet.'
    ):
        (
        'After that, this web interface is not reachable. Running requests may take until '
        'timeout. Open items remain saved. Restart occurs on the PC or via the '
        'container/service; a supervisor can restart automatically. Windows and other '
        'processes are not terminated.'
    ),
    'Einrichtungsdienst nicht verfügbar.': 'Setup service unavailable.',
    'Einstellungen nicht übernommen; Bestätigung und Sitzung prüfen.':
        'Settings not applied; check confirmation and session.',
    'Elternbriefe aus IServ abrufen; Schuladresse, Postfach und Startgrenze':
        'Fetch parent letters from IServ; school address, mailbox, and start boundary',
    'Entferntes Postfach': 'Removed mailbox',
    'Kalender (Zielprofil {p0})': 'Calendar (target profile {p0})',
    'Aufgaben (Zielprofil {p0})': 'Tasks (target profile {p0})',
    'Die Verbindung erneut verbinden oder das Passwort neu eintragen.': 'Connect again or enter the password again.',
    (
        '<section class="card"><h2>Eigene Verbindungen</h2><p>Prüft lesend, ob Postfächer, '
        'Kalender und Aufgabenlisten erreichbar sind. Es wird nichts angelegt oder '
        'gesendet.</p>'
    ):
        (
        '<section class="card"><h2>Own connections</h2><p>Checks read-only whether '
        'mailboxes, calendars and task lists are reachable. Nothing is created or sent.</p>'
    ),
    'Gespeicherte Änderungen werden erst nach einem Neustart aktiv.':
        'Saved changes take effect only after a restart.',
    'Erstes aktives Postfach': 'First active mailbox',
    'Für alle Postfächer': 'For all mailboxes',
    'IServ-Adresse der Schule (https://…)': 'IServ address of the school (https://…)',
    'IServ-Konten': 'IServ accounts',
    'IServ-Konto entfernen': 'Remove IServ account',
    'Kalender und Aufgabenlisten je Postfach': 'Calendars and task lists per mailbox',
    'Kontrollierter Neustart mit Bestätigung': 'Controlled restart with confirmation',
    'Kontrollierter Neustart mit Bestätigung, damit gespeicherte Änderungen wirken':
        'Controlled restart with confirmation so saved changes take effect',
    'Lernübersicht: Postfach und Entscheidungen': 'Learning overview: mailbox and decisions',
    (
        'Mailhelp stoppt kontrolliert und startet anschließend mit den gespeicherten '
        'Einstellungen und Zugangsdaten neu. Offene Vorgänge bleiben erhalten. Die '
        'Weboberfläche ist kurz nicht erreichbar; danach die Seite neu laden.'
    ):
        (
        'Mailhelp stops in a controlled manner and then restarts with the saved settings and '
        'credentials. Open items are preserved. The web interface is briefly unavailable; '
        'reload the page afterwards.'
    ),
    'Neustart': 'Restart',
    'Neustart erforderlich ({p0})': 'Restart required ({p0})',
    'Nur dieses Postfach': 'Only this mailbox',
    'Passwort (leer: vorhandenes verwenden)': 'Password (empty: use existing one)',
    'Passwort oder App-Passwort': 'Password or app password',
    'Postfach derzeit nicht erreichbar. Schreibstatus vor Wiederholung prüfen.':
        'Mailbox currently unreachable. Check write status before retrying.',
    'Postfach entfernen': 'Remove mailbox',
    (
        'Postfach hinzufügen, Verbindung prüfen, Ordner, Startgrenze, Ziele, Filter, Themen, '
        'Antworten und Benachrichtigungen je Postfach'
    ):
        (
        'Add mailbox, check connection, folders, start boundary, targets, filters, topics, '
        'replies, and notifications per mailbox'
    ),
    'Postfach nicht aktiviert. ': 'Mailbox not activated. ',
    'Postfach nicht vorhanden.': 'Mailbox not present.',
    'Postfächer': 'Mailboxes',
    'Postfächer: ': 'Mailboxes: ',
    'Prüfung nicht gestartet; Seite neu laden und Sitzung prüfen.':
        'Check not started; reload page and check session.',
    'Sitzung abgelaufen.': 'Session expired.',
    'Sitzung abgelaufen; erneut anmelden.': 'Session expired; sign in again.',
    'Sitzung nicht mehr gültig.': 'Session no longer valid.',
    'Sitzung nicht mehr gültig. Bitte erneut anmelden.': 'Session no longer valid. Please sign in again.',
    (
        'Speichern fehlgeschlagen. Postfach nicht vollständig aktiviert; gespeicherten Stand '
        'prüfen und erneut versuchen.'
    ):
        'Save failed. Mailbox not fully activated; check saved state and try again.',
    'Ungültige Zugangsdatenänderung. Bitte einen angebotenen Zugang und einen einzeiligen neuen Wert verwenden.':
        'Invalid credential change. Please use an offered credential and a single-line new value.',
    (
        'Verbessere deine Themenregeln: mit einem Lernlauf aus dem Postfach oder mit den '
        'bereits protokollierten Entscheidungen.'
    ):
        'Improve your topic rules: with a learning run from the mailbox or with the already logged decisions.',
    'Verbindung prüfen und Postfach aktivieren': 'Check connection and activate mailbox',
    'Verbindungen ohne Prozessneustart wechseln': 'Switch connections without restarting the process',
    'Wird nach einem Neustart verwendet.': 'Will be used after a restart.',
    'Zielprofil „{p0}“': 'Target profile “{p0}”',
    'Zielprofile': 'Target profiles',
    (
        'Zugangsdaten konnten nicht sicher gespeichert werden. Bitte Dateizugriff prüfen und '
        'mit demselben Formular erneut versuchen.'
    ):
        'Credentials could not be saved securely. Please check file access and try again with the same form.',
    'Zugangsdatenverwaltung nicht verfügbar.': 'Credential management not available.',
    'gespeichert – wirkt erst nach einem Neustart': 'saved – takes effect only after a restart',
    'keine Postfächer': 'no mailboxes',
    'neustart': 'restart',
    'page:einrichtung': 'page:einrichtung',
    'page:zielprofile': 'page:zielprofile',
    'page:zugangsdaten': 'page:zugangsdaten',
    'passwort': 'password',
    'werden nicht angezeigt. Kalender, Todoist und IMAP werden ausschließlich gelesen.</p>':
        'are not displayed. Calendar, Todoist and IMAP are read-only.</p>',
    'zugangsdaten': 'credentials',
    'Ältere Briefe nicht verarbeiten vor (leer: Postfachgrenze)':
        'Do not process older emails before (empty: Mailbox limit)',
    'Neustart fehlgeschlagen: {error}': 'Restart failed: {error}',
    '{prefix}IMAP-Benutzername: {value}': '{prefix}IMAP username: {value}',
    '{prefix}IMAP-Passwort: {value}': '{prefix}IMAP password: {value}',
    'Mailhelp-Ersteinrichtung: http://localhost:{port}/anmelden':
        'Mailhelp initial setup: http://localhost:{port}/anmelden',
    'IServ-Konto {number}': 'IServ account {number}',
    'Neue Mails dieses Postfachs werden derzeit nicht abgerufen.':
        'New emails of this mailbox are not being retrieved at the moment.',
    '{service} (Zielprofil {number})': '{service} (target profile {number})',
    'Dieses Zielprofil gibt es nicht.': 'This target profile does not exist.',
    (
        '<h1>Anderen Kalender wählen</h1><p>Zielprofil {profile}. Offene Vorschläge brauchen '
        'nach dem Wechsel eine neue Bestätigung.</p>'
    ):
        (
        '<h1>Choose another calendar</h1><p>Target profile {profile}. Open proposals need a '
        'new confirmation after the change.</p>'
    ),
    (
        '<h1>Postfach nicht verbunden</h1><p>Verbindung, Berechtigungen oder '
        'Einrichtungsstand prüfen und den Vorgang erneut starten. Der Betreiber muss den '
        'Postfachzugang beim Anbieter freischalten.</p>'
    ):
        (
        '<h1>Mailbox not connected</h1><p>Check the connection, permissions or setup state '
        'and start again. The operator must enable mailbox access with the provider.</p>'
    ),
    (
        '<h1>Postfach verbinden</h1><p>Diese Freigabe betrifft den Mailabruf. '
        'Kalenderverbindungen bleiben getrennt. Erst nach der Ordnerprüfung übernimmst du '
        'den Zugang.</p>'
    ):
        (
        '<h1>Connect mailbox</h1><p>This permission concerns email access. Calendar '
        'connections remain separate. Adopt the connection after checking its folders.</p>'
    ),
    'Postfach prüfen': 'Check mailbox',
    'Postfach verbinden': 'Connect mailbox',
    'Postfachverbindung übernehmen': 'Adopt mailbox connection',
    'Postfach erneut verbinden': 'Reconnect mailbox',
    'Passwortpostfach nicht vorhanden.': 'Password mailbox not found.',
    'Verbindung prüfen und Postfach aktualisieren': 'Check connection and update mailbox',
    'E-Mail-Adresse des Postfachs': 'Mailbox email address',
    '<h1>Ziel auswählen und übernehmen</h1><p>Zielprofil {profile}.</p>':
        '<h1>Select and adopt target</h1><p>Target profile {profile}.</p>',
    '<h1>Zielverbindung prüfen</h1><p>Mit deiner aktuellen Sitzung bestätigen.</p>':
        '<h1>Check target connection</h1><p>Confirm with your current session.</p>',
    '<p role="status">✓ Postfach geprüft: {summary}</p>': '<p role="status">✓ Mailbox checked: {summary}</p>',
    (
        '<p>Geführte Ersteinrichtung ohne manuelle Server- oder Token-Dateien. Jederzeit <a '
        'href="{expert}">zur Expertenansicht</a> wechselbar.</p>'
    ):
        (
        '<p>Guided initial setup without manual server or token files. You can switch to the '
        '<a href="{expert}">expert view</a> at any time.</p>'
    ),
    'Einrichtung übernehmen und produktiven Betrieb aktivieren': 'Apply setup and activate production mode',
    'Postfach prüfen und weiter': 'Check mailbox and continue',
    'Postfachprüfung fehlgeschlagen oder Einrichtungsstand veraltet.':
        'Mailbox check failed or setup state is outdated.',
    'Schritt 1: Postfach verbinden': 'Step 1: Connect mailbox',
    'Ersteinrichtung': 'Initial setup',
    'Neustart erforderlich': 'Restart required',
    'Passwort nicht gespeichert': 'Password not saved',
    'Passwort prüfen oder einen Code verwenden. Nach mehreren Fehlversuchen später erneut versuchen.':
        'Check your password or use a code. After several failed attempts, please try again later.',
    'IMAP-Postfach': 'IMAP mailbox',
    'Postfach {p0} ({p1})': 'Mailbox {p0} ({p1})',
    'Postfach {p0} · {p1}': 'Mailbox {p0} · {p1}',
    'IServ-Konto {p0} ({p1})': 'IServ account {p0} ({p1})',
    'Zielprofil {p0}': 'Target profile {p0}',
    'Zielprofil {p0} · {p1}': 'Target profile {p0} · {p1}',
    'IMAP-Benutzername': 'IMAP username',
    'IMAP-Passwort': 'IMAP password',
    'CalDAV-Passwort': 'CalDAV password',
    'IMAP-Postfach lesend geprüft': 'IMAP mailbox checked read-only',
    (
        'Legt fest, ob neu angelegte zeitgebundene Kalendereinträge dieses Zielprofils eine '
        'Erinnerung beim Kalenderanbieter erhalten (Standard: ja). Ganztägige Termine und '
        'bestehende Einträge ohne bestätigte Aktualisierung bleiben unverändert. Das '
        'Speichern löst keinen Schreibzugriff auf den Kalender aus.'
    ):
        (
        'Determines whether newly created timed calendar events of this target profile '
        'receive a reminder from the calendar provider (default: yes). All-day events and '
        'existing entries without a confirmed update remain unchanged. Saving does not '
        'trigger any calendar write access.'
    ),
    'IServ-Zugang ({p0})': 'IServ access ({p0})',
    'Postfachzugang ({p0})': 'Mailbox access ({p0})',
    '<li>{p0} Zugangsdaten fehlen. <a href="/einstellungen?bereich=zugangsdaten">Zugangsdaten ansehen</a></li>':
        '<li>{p0} credentials are missing. <a href="/einstellungen?bereich=zugangsdaten">View credentials</a></li>',
    (
        '<li>{p0} gespeicherte Änderungen sind noch nicht aktiv. <a '
        'href="/dienst/neu-laden">Konfiguration neu laden</a> oder <a '
        'href="/einstellungen/neustarten">Mailhelp neu starten</a>.</li>'
    ):
        (
        '<li>{p0} saved changes are not active yet. <a href="/dienst/neu-laden">Reload '
        'configuration</a> or <a href="/einstellungen/neustarten">restart Mailhelp</a>.</li>'
    ),
    'Zeitlimits und Wartezeiten in Sekunden; wirken nach einem Neustart.':
        'Timeouts and waiting times in seconds; they take effect after a restart.',
    'Zielprofile: Kalender und Aufgabenlisten je Postfach': 'Target profiles: calendars and task lists per mailbox',
    'nach Neustart': 'after restart',
    'wirkt nach Neustart': 'takes effect after restart',
    'mit --pair im Kundenmodus: Einmalcode für eine Betreibersitzung':
        'with --pair in customer mode: one-time code for an operator session',
    '<p>Auswahl: Postfach {p0}, {p1} Mails, Ordner {p2}.</p>':
        '<p>Selection: mailbox {p0}, {p1} emails, folders {p2}.</p>',
    'Lernen aus dem Postfach ist vom Betreiber noch nicht eingerichtet.':
        'The operator has not set up learning from the mailbox yet.',
    'Eigene Postfächer, Abrufordner und Regeln je Postfach.':
        'Your mailboxes, fetched folders and rules per mailbox.',
    'Themen und Regeln aus Postfach und Entscheidungen vorschlagen lassen.':
        'Get topic and rule suggestions from your mailbox and decisions.',
    'Angemeldete Geräte ansehen und abmelden.': 'See signed-in devices and sign them out.',
    'Deine Bereiche. Zugangsdaten, Modelle und den Betrieb verwaltet der Betreiber.':
        'Your areas. The operator manages credentials, models and operation.',
    '{count} gültige Kundensitzung(en); Kundenzugang mit mailhelp --pair':
        '{count} valid customer session(s); customer access with mailhelp --pair',
    'Ersteinrichtung abgeschlossen': 'First setup finished',
    'Ersteinrichtung offen: Code aus dem Protokoll des Dienstes im Browser eingeben':
        'First setup open: enter the code from the service log in the browser',
    '{count} gültige Betreibersitzung(en)': '{count} valid operator session(s)',
    'Angemeldet – Postfachordner auswählen': 'Signed in – select mailbox folders',
    'Name des Postfachs': 'Mailbox name',
    'Postfach aktivieren': 'Enable mailbox',
    'Zur Einrichtung': 'Back to setup',
    # 9.3: first setup of a customer instance
    '<h3>{mark} KI-Zugang des Betreibers</h3>': "<h3>{mark} Operator's AI access</h3>",
    (
        "<p>Den KI-Zugang dieser Kundeninstanz stellt der Betreiber am Host bereit. Hier lässt er sich nur "
        "prüfen; Schlüssel, Anbieter und Modelle werden nicht im Browser eingegeben.</p>"
    ): (
        "<p>The operator provides the AI access of this customer instance on the host. It can only be "
        "checked here; keys, provider and models are never entered in the browser.</p>"
    ),
    # 9.4: messages of the setup checks (runtime/setup_messages.py), shown untranslated before
    'Die Zeitzone ist nicht bekannt.': 'The time zone is not known.',
    'Schreibweise wie „Europe/Berlin“ oder „Europe/Vienna“ verwenden (englisch, mit Schrägstrich).': (
        'Use a spelling like “Europe/Berlin” or “Europe/Vienna” (English, with a slash).'
    ),
    'Das Web-Passwort ist zu kurz.': 'The web password is too short.',
    'Mindestens 12 Zeichen verwenden; ein Satz aus mehreren Wörtern ist leicht zu merken.': (
        'Use at least 12 characters; a sentence of several words is easy to remember.'
    ),
    'Das Web-Passwort enthält Tabulatoren oder Zeilenumbrüche.': 'The web password contains tabs or line breaks.',
    'Nur druckbare Zeichen verwenden.': 'Use printable characters only.',
    'Es ist noch kein Web-Passwort gespeichert.': 'No web password has been saved yet.',
    'Ein Passwort mit mindestens 12 Zeichen eingeben.': 'Enter a password with at least 12 characters.',
    'Das gespeicherte Web-Passwort bleibt erhalten.': 'The saved web password is kept.',
    'Zeitzone und Web-Passwort sind in Ordnung.': 'Time zone and web password are fine.',
    'Für das Postfach fehlen Angaben.': 'Details for the mailbox are missing.',
    'Server, Port, Verschlüsselung, Posteingang, Benutzername und Passwort ausfüllen.': (
        'Fill in server, port, encryption, inbox, user name and password.'
    ),
    'Der IMAP-Server ist unter diesem Namen nicht bekannt.': 'The IMAP server is not known under this name.',
    'Schreibweise prüfen, zum Beispiel „imap.gmx.net“ oder „outlook.office365.com“.': (
        'Check the spelling, for example “imap.gmx.net” or “outlook.office365.com”.'
    ),
    'Nur den Servernamen eintragen, ohne „https://“ oder Port.': (
        'Enter only the server name, without “https://” or a port.'
    ),
    'Der IMAP-Server antwortet auf diesem Port nicht.': 'The IMAP server does not answer on this port.',
    'Übliche Ports: 993 mit „SSL“ oder 143 mit „STARTTLS“.': 'Usual ports: 993 with “SSL” or 143 with “STARTTLS”.',
    'Eine Firewall oder ein Netzwerk ohne Internetzugang kann die Verbindung blockieren.': (
        'A firewall or a network without internet access can block the connection.'
    ),
    'Port und Verschlüsselung passen nicht zusammen.': 'Port and encryption do not match.',
    'Port 993 erwartet „SSL“, Port 143 erwartet „STARTTLS“.': 'Port 993 expects “SSL”, port 143 expects “STARTTLS”.',
    'Die Angaben des Mailanbieters zu IMAP verwenden.': 'Use the mail provider’s IMAP details.',
    'Das TLS-Zertifikat des Servers ist nicht gültig.': 'The server’s TLS certificate is not valid.',
    'Den Servernamen genau so eintragen, wie ihn der Anbieter angibt.': (
        'Enter the server name exactly as the provider states it.'
    ),
    'Datum und Uhrzeit dieses Rechners prüfen.': 'Check the date and time of this computer.',
    'Der Server hat die Anmeldung abgelehnt.': 'The server rejected the sign-in.',
    'Als Benutzername meist die vollständige E-Mail-Adresse verwenden, keinen Alias.': (
        'Usually use the full email address as user name, not an alias.'
    ),
    'Bei Gmail, Outlook, iCloud, GMX oder Web.de mit Zwei-Faktor-Anmeldung ein App-Passwort erzeugen.': (
        'With Gmail, Outlook, iCloud, GMX or Web.de and two-factor sign-in, create an app '
        'password.'
    ),
    'Im Webmail prüfen, ob IMAP für dieses Postfach freigeschaltet ist.': (
        'Check in the webmail whether IMAP is enabled for this mailbox.'
    ),
    'Der angegebene Posteingang wurde nicht gefunden.': 'The given inbox was not found.',
    'Einen der gefundenen Ordner wählen; der Posteingang heißt meist „INBOX“.': (
        'Choose one of the folders found; the inbox is usually called “INBOX”.'
    ),
    'Der Entwurfsordner wurde nicht gefunden.': 'The drafts folder was not found.',
    (
        'Den vorgeschlagenen Ordner wählen oder das Feld leer lassen; ohne Entwurfsordner legt '
        'Mailhelp keine Antwortentwürfe ab.'
    ): (
        'Choose the suggested folder or leave the field empty; without a drafts folder Mailhelp '
        'stores no reply drafts.'
    ),
    'Das Postfach ist erreichbar und lesbar.': 'The mailbox is reachable and readable.',
    'Der OpenRouter-Schlüssel fehlt.': 'The OpenRouter key is missing.',
    'Unter openrouter.ai bei „Keys“ einen Schlüssel anlegen und hier einfügen.': (
        'Create a key at openrouter.ai under “Keys” and paste it here.'
    ),
    'OpenRouter hat den Schlüssel nicht angenommen.': 'OpenRouter did not accept the key.',
    'Den Schlüssel vollständig kopieren; er beginnt mit „sk-or-“.': 'Copy the whole key; it starts with “sk-or-”.',
    'Prüfen, ob der Schlüssel widerrufen oder abgelaufen ist.': 'Check whether the key was revoked or has expired.',
    'Für diesen Schlüssel ist kein Guthaben oder Limit mehr übrig.': 'No credit or limit is left for this key.',
    'Guthaben bei OpenRouter aufladen oder das Limit des Schlüssels erhöhen.': (
        'Top up the credit at OpenRouter or raise the key’s limit.'
    ),
    'Mindestens ein konfiguriertes Modell ist bei OpenRouter nicht verfügbar.': (
        'At least one configured model is not available at OpenRouter.'
    ),
    'Die genannten Modelle in prompts.yaml durch verfügbare ersetzen.': (
        'Replace the named models in prompts.yaml with available ones.'
    ),
    'Der KI-Anbieter ist gerade überlastet oder nicht erreichbar.': (
        'The AI provider is overloaded or unreachable right now.'
    ),
    'Später erneut prüfen; die Eingaben bleiben erhalten.': 'Check again later; the entries are kept.',
    'Ollama antwortet unter dieser Adresse nicht.': 'Ollama does not answer at this address.',
    'Prüfen, ob Ollama läuft („ollama serve“).': 'Check that Ollama is running (“ollama serve”).',
    'Adresse im Format „http://rechner:11434“; aus Docker heraus „http://host.docker.internal:11434“.': (
        'Address in the form “http://host:11434”; from inside Docker '
        '“http://host.docker.internal:11434”.'
    ),
    'In Ollama ist noch kein Modell installiert.': 'No model is installed in Ollama yet.',
    'Ein Modell laden, zum Beispiel „ollama pull qwen3:8b“, und erneut prüfen.': (
        'Pull a model, for example “ollama pull qwen3:8b”, and check again.'
    ),
    'Das gewählte Ollama-Modell ist nicht installiert.': 'The chosen Ollama model is not installed.',
    'Eines der installierten Modelle wählen.': 'Choose one of the installed models.',
    'Der KI-Anbieter ist erreichbar.': 'The AI provider is reachable.',
    'Der Betreiber muss den KI-Zugang dieser Instanz noch einrichten.': (
        'The operator still has to set up this instance’s AI access.'
    ),
    'Den Betreiber informieren; die bisherigen Schritte bleiben gespeichert.': (
        'Inform the operator; the previous steps stay saved.'
    ),
    'Danach die Einrichtung hier erneut abschließen.': 'Then complete the setup here again.',
    'Der KI-Zugang des Betreibers ist gerade nicht nutzbar.': 'The operator’s AI access cannot be used right now.',
    'Später erneut versuchen; die bisherigen Schritte bleiben gespeichert.': (
        'Try again later; the previous steps stay saved.'
    ),
    'Bleibt der Fehler, den Betreiber informieren.': 'If the error persists, inform the operator.',
    'Der KI-Zugang des Betreibers ist bereit.': 'The operator’s AI access is ready.',
    'Für ein Ziel fehlen Zugangsdaten.': 'Credentials for a target are missing.',
    'Die genannten Felder ausfüllen oder das Ziel abwählen.': 'Fill in the named fields or deselect the target.',
    'Der Anbieter hat die Zugangsdaten abgelehnt.': 'The provider rejected the credentials.',
    'Token oder Passwort neu erzeugen und eintragen.': 'Create and enter a new token or password.',
    'Bei Google oder Microsoft die Verbindung über „verbinden“ neu herstellen.': (
        'For Google or Microsoft, reconnect via “connect”.'
    ),
    'Kalender, Liste oder Projekt wurde nicht gefunden.': 'Calendar, list or project was not found.',
    (
        'Die Auswahl des Kalenders beziehungsweise Projekts prüfen; bei Google hilft „Google-'
        'Kalender auswählen“, die Todoist-Projekt-ID steht in der Adresse des Projekts.'
    ): (
        'Check the chosen calendar or project; for Google use “Choose Google Calendar”, the '
        'Todoist project ID is in the project’s address.'
    ),
    'Bei CalDAV die vollständige Kalender-URL eintragen.': 'For CalDAV enter the full calendar URL.',
    'Der Zugang hat keine Berechtigung für dieses Ziel.': 'The access has no permission for this target.',
    'Beim Verbinden alle angefragten Berechtigungen erteilen.': 'Grant every requested permission when connecting.',
    'Die Google Calendar API ist für das Google-Projekt deaktiviert.': (
        'The Google Calendar API is disabled for the Google project.'
    ),
    (
        'In der Google Cloud Console unter „APIs und Dienste“ die Google Calendar API aktivieren '
        'und nach einigen Minuten erneut prüfen.'
    ): (
        'Enable the Google Calendar API in the Google Cloud Console under “APIs & Services” and '
        'check again after a few minutes.'
    ),
    'Die Google Tasks API ist für das Google-Projekt deaktiviert.': (
        'The Google Tasks API is disabled for the Google project.'
    ),
    (
        'In der Google Cloud Console unter „APIs und Dienste“ die Google Tasks API aktivieren und'
        ' nach einigen Minuten erneut prüfen.'
    ): (
        'Enable the Google Tasks API in the Google Cloud Console under “APIs & Services” and '
        'check again after a few minutes.'
    ),
    'Das Passwort des Postfachs ist nicht gespeichert.': 'The mailbox password is not saved.',
    'Im Schritt Postfach das Passwort erneut eingeben und speichern.': (
        'Enter the password again in the mailbox step and save.'
    ),
    'Die Google-Freigabe ist abgelaufen oder wurde widerrufen.': 'The Google grant has expired or was revoked.',
    '„Google verbinden“ erneut ausführen.': 'Run “Connect Google” again.',
    'Solange die Google-App im Testmodus ist, laufen Freigaben nach 7 Tagen ab.': (
        'While the Google app is in testing mode, grants expire after 7 days.'
    ),
    'Kalender und Aufgabenziel sind erreichbar.': 'Calendar and task target are reachable.',
    'Der Kalender ist erreichbar. Ohne Aufgabendienst werden keine Aufgaben übernommen; dieser Teil ist übersprungen.':
        'The calendar is reachable. Without a task service no tasks are taken over; this part is skipped.',
    'Kein Aufgabendienst': 'No task service',
    'offen': 'open',
    'gespeichert, noch nicht geprüft': 'saved, not checked yet',
    'Aufgaben übersprungen: kein Aufgabendienst': 'tasks skipped: no task service',
    'Einrichtungsschritte': 'Setup steps',
    '<p id="einrichtung-fortschritt">{share} % erledigt</p>': '<p id="einrichtung-fortschritt">{share} % done</p>',
    'Der Dienst ist über das Netzwerk nicht erreichbar.': 'The service cannot be reached over the network.',
    'Internetverbindung, Proxy und Firewall prüfen.': 'Check the internet connection, proxy and firewall.',
    'Die verschlüsselte Verbindung kam nicht zustande.': 'The encrypted connection could not be established.',
    'Die Prüfung hat das Zeitlimit von 15 Sekunden überschritten.': 'The check exceeded the time limit of 15 seconds.',
    'Verbindung prüfen und erneut versuchen.': 'Check the connection and try again.',
    'Der Dienst hat mit einem Fehler geantwortet.': 'The service answered with an error.',
    'Eine Eingabe hat ein ungültiges Format.': 'An entry has an invalid format.',
    'Die markierten Felder korrigieren.': 'Correct the marked fields.',
    'Zu viele Prüfungen in kurzer Zeit.': 'Too many checks in a short time.',
    'Eine Minute warten; so werden Kontosperren beim Mailanbieter vermieden.': (
        'Wait a minute; this avoids account locks at the mail provider.'
    ),
    'Die Einrichtung wurde inzwischen geändert.': 'The setup has been changed in the meantime.',
    'Die Seite neu laden.': 'Reload the page.',
    'Unerwarteter Fehler bei der Prüfung.': 'Unexpected error during the check.',
    'Erneut prüfen; bleibt der Fehler, steht die Kennung im Protokoll.': (
        'Check again; if the error persists, the identifier is in the log.'
    ),
}
