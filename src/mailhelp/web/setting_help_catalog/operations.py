"""Help texts for telegram, limits, timeouts, retries, retention, logging, metrics and extras."""
from __future__ import annotations

from ...i18n import msg

OPERATIONS_HELP: dict[str, str] = {
    'logging.verbose': msg(
        'Ausführliches Protokoll: alle Routineanfragen und wiederholten Fehler aufzeichnen. '
        'Standard aus; unveränderte Ordnerzahlen erscheinen einmal pro Stunde und wiederholte '
        'Fehler alle 15 Minuten. Vollständige KI-Inhalte bleiben separat zuschaltbar.'
    ),
    'limits.llm_calls_per_minute': msg(
        'Budget von 1–600 KI-Aufrufen pro Minute. Ein kleinerer Wert bremst die Verarbeitung und '
        'reduziert Lastspitzen; ein größerer erlaubt mehr Aufrufe, soweit Anbieter und übrige '
        'Grenzen dies zulassen. Dies ist keine feste Geld- oder Tageskostengrenze.'
    ),
    'limits.max_mail_bytes': msg(
        'Größengrenze für den Nachrichtentext ohne Anhänge: 1024–100000000 Bytes. Anhänge haben '
        'eine eigene Grenze für die Texterkennung.'
    ),
    'limits.max_attachment_bytes': msg(
        'Maximale Größe je Anhang für lokale Textextraktion und OCR: 1024–100000000 Bytes; '
        'Standard 5000000 Bytes (5 MB). Größere Anhänge werden nicht ausgewertet. Die Nachricht '
        'erhält immer einen Vorschlag zur manuellen Prüfung; weitere Nachrichten werden weiter '
        'abgerufen.'
    ),
    'limits.max_llm_payload_bytes': msg(
        'Größengrenze für aufbereitete Maildaten an die KI: 1–100000000 Bytes, keine Tokenzahl; '
        'Standard 500000. Größere Werte erlauben mehr Inhalt und können Kosten und Laufzeit '
        'erhöhen. Zu große aufbereitete Inhalte werden abgewiesen; ein kleinerer Wert ist keine '
        'automatische Zusammenfassung.'
    ),
    'logging.console.level': msg(
        'Mindeststufe der Konsolenmeldungen: DEBUG zeigt auch Diagnoseangaben, INFO den normalen '
        'Ablauf, WARNING nur Warnungen und schwerere Meldungen, ERROR Fehler und CRITICAL nur '
        'schwerste Fehler. Höhere Stufen reduzieren die Ausgabe und erschweren die Fehlersuche. '
        'Inhaltsprotokolle werden separat gesteuert.'
    ),
    'logging.file.level': msg(
        'Mindeststufe der allgemeinen Logdatei: DEBUG enthält Diagnoseangaben, INFO den normalen '
        'Ablauf, WARNING Warnungen und schwerere Meldungen, ERROR Fehler und CRITICAL nur '
        'schwerste Fehler. Höhere Stufen reduzieren die Datenmenge. Separate KI-Inhaltslogs '
        'werden damit nicht aktiviert oder deaktiviert.'
    ),
    'logging.llm.include_requests': msg(
        'ja (true) erlaubt vollständige KI-Anfragen im separaten KI-Log, sofern dieses aktiviert '
        'ist. Das kann Prompts und private Mailinhalte speichern und benötigt mehr Speicher. '
        'nein (false) lässt die vollständigen Anfrageinhalte weg. Bereits geschriebene Logs '
        'werden dadurch nicht gelöscht.'
    ),
    'logging.llm.include_responses': msg(
        'ja (true) erlaubt vollständige KI-Antworten im separaten KI-Log, sofern dieses '
        'aktiviert ist. Das hilft bei der Fehlersuche, kann aber private Inhalte speichern. nein '
        '(false) lässt vollständige Antwortinhalte weg. Bereits geschriebene Logs werden dadurch '
        'nicht gelöscht.'
    ),
    'metrics.enabled': msg(
        'ja (true) erfasst Messwerte zu KI-Aufrufen, Laufzeiten und Kosten ohne Mailinhalte. '
        'nein (false) stoppt neue Messungen; bereits erfasste Werte bleiben bis zur Bereinigung '
        'vorhanden. Diese Einstellung schaltet weder KI-Aufrufe noch die allgemeinen Logs ab.'
    ),
    'metrics.retention_days': msg(
        'Aufbewahrung einzelner Messungen: 1–3650 Tage. 30 hält ungefähr einen Monat, 90 '
        'ungefähr drei Monate vor. Kürzere Fristen sparen Speicher, schränken aber rückblickende '
        'Auswertungen ein. Ältere Messungen werden bereinigt; disabled und unlimited sind hier '
        'nicht erlaubt.'
    ),
    'metrics.usd_per_eur': msg(
        'US-Dollar je Euro, größer als 0: Bei 1.1 werden 11 USD als 10 EUR angezeigt. Ein '
        'höherer Kurs ergibt für denselben Dollarbetrag weniger Euro. null deaktiviert die '
        'Euro-Umrechnung; dann muss auch das Kursdatum null sein. Der Kurs wird manuell '
        'gepflegt, nicht automatisch abgerufen.'
    ),
    'metrics.warning_points_per_day': msg(
        'Hinweis auf der Seite „Verbrauch“, sobald der Tagesverbrauch diese Punktzahl erreicht; größer '
        'als 0. null schaltet die feste Schwelle ab. Der Vergleich mit den sieben Vortagen bleibt aktiv. '
        'Der Hinweis stoppt keine Verarbeitung und ändert kein Budget.'
    ),
    'metrics.exchange_rate_date': msg(
        'Bezugsdatum des manuell gepflegten Wechselkurses im Format JJJJ-MM-TT, z. B. '
        '2026-10-12. null lässt das Datum offen. Es kennzeichnet die Aktualität des Kurses und '
        'verändert den Umrechnungsfaktor nicht. Ein Datum ist nur mit gesetztem Wechselkurs '
        'erlaubt.'
    ),
    'metrics.ollama_power_watts': msg(
        'Angenommene Leistungsaufnahme während lokaler KI-Aufrufe: 0–100000 Watt. 300 steht für '
        '300 W; doppelte Leistung ergibt bei gleicher Dauer doppelte geschätzte Stromkosten. 0 '
        'ergibt keine geschätzten Stromkosten. Dies misst oder begrenzt die tatsächliche '
        'Hardwareleistung nicht.'
    ),
    'metrics.electricity_eur_per_kwh': msg(
        'Strompreis für lokale KI-Kostenschätzungen: 0–100 EUR/kWh. 0.30 bedeutet 30 Cent je '
        'kWh. Ein höherer Preis erhöht die Schätzung proportional; 0 ergibt keine geschätzten '
        'Stromkosten. Der Wert beeinflusst weder Cloudpreise noch den Stromverbrauch.'
    ),
    'retention.full_mail_days': msg(
        'Aufbewahrung gespeicherter Mailtexte, Bildvorschauen und lokaler Entwurfstexte; die '
        'Originalmail im Postfach wird nicht gelöscht. Standard 30 Tage. 1–3650 bedeutet volle '
        'Tage seit der letzten Aktualisierung des abgeschlossenen Vorgangs. Kleinere Werte '
        'entfernen Inhalte früher. disabled entfernt sie beim nächsten Bereinigungslauf, '
        'unlimited bewahrt sie ohne Frist auf. Offene Vorgänge bleiben geschützt. Entfernte '
        'Inhalte lassen sich durch späteres Verlängern der Frist nicht wiederherstellen.'
    ),
    'retention.debug_llm_days': msg(
        'Aufbewahrung von KI-Diagnosedaten im Vorgang, etwa Zusammenfassung und '
        'Validierungsfehlern; separate JSONL-Logdateien haben eigene Fristen. 1–3650 bedeutet '
        'volle Tage seit der letzten Aktualisierung des abgeschlossenen Vorgangs. Kleinere Werte '
        'entfernen Inhalte früher. disabled entfernt sie beim nächsten Bereinigungslauf, '
        'unlimited bewahrt sie ohne Frist auf. Offene Vorgänge bleiben geschützt. Entfernte '
        'Inhalte lassen sich durch späteres Verlängern der Frist nicht wiederherstellen.'
    ),
    'retention.analysis_days': msg(
        'Aufbewahrung archivierter Analysen. null übernimmt die Frist für KI-Diagnosedaten '
        '(debug_llm_days). 1–3650 bedeutet volle Tage seit der letzten Aktualisierung des '
        'abgeschlossenen Vorgangs. Kleinere Werte entfernen Inhalte früher. disabled entfernt '
        'sie beim nächsten Bereinigungslauf, unlimited bewahrt sie ohne Frist auf. Offene '
        'Vorgänge bleiben geschützt. Entfernte Inhalte lassen sich durch späteres Verlängern der '
        'Frist nicht wiederherstellen.'
    ),
    'retention.history_days': msg(
        'Aufbewahrung des Vorgangsverlaufs und der Inhalte historischer Vorschlagsversionen; '
        'Kennungen zum Schutz vor Doppelanlagen bleiben erhalten. Standard 90 Tage. 1–3650 '
        'bedeutet volle Tage seit der letzten Aktualisierung des abgeschlossenen Vorgangs. '
        'Kleinere Werte entfernen Inhalte früher. disabled entfernt sie beim nächsten '
        'Bereinigungslauf, unlimited bewahrt sie ohne Frist auf. Offene Vorgänge bleiben '
        'geschützt. Entfernte Inhalte lassen sich durch späteres Verlängern der Frist nicht '
        'wiederherstellen.'
    ),
    'telegram.user_id': msg(
        'Numerische Telegram-ID des einzigen Kontos, dessen Eingaben Mailhelp annimmt; größer '
        'als 0. Nachrichten anderer Konten werden ignoriert. Eine falsche ID sperrt die '
        'Bedienung über Telegram aus; die Weboberfläche bleibt nutzbar.'
    ),
    'telegram.chat_id': msg(
        'Numerische ID des Chats, in den Mailhelp schreibt; bei einem Privatchat meist gleich '
        'der Benutzer-ID. Eine falsche ID führt zu Zustellfehlern; Diagnose und --check-access '
        'melden sie und nennen gefundene Chats.'
    ),
    'telegram.sequential_questions': msg(
        'ja (true) zeigt jeweils nur die aktuelle Entscheidung mit Schaltflächen; weitere folgen '
        'nacheinander. nein (false) sendet alle offenen Vorschläge sofort. Nacheinander '
        'verhindert verwechselte Antworten, wenn viele Fragen gleichzeitig offen sind.'
    ),
    'logging.console.enabled': msg(
        'ja (true) schreibt Meldungen ins Terminal bzw. in das Containerprotokoll. nein (false) '
        'unterdrückt die Konsolenausgabe; die Logdatei bleibt davon unberührt.'
    ),
    'logging.file.enabled': msg(
        'ja (true) schreibt die allgemeine Logdatei im Logverzeichnis. nein (false) schreibt '
        'keine allgemeine Logdatei; die Fehlersuche wird dadurch erschwert.'
    ),
    'logging.llm.enabled': msg(
        'ja (true) schreibt das separate KI-Log mit Aufrufmetadaten; vollständige Inhalte nur, '
        'wenn zusätzlich Anfragen oder Antworten freigegeben sind. nein (false) schreibt kein '
        'KI-Log.'
    ),
    'logging.llm.level': msg(
        'Mindeststufe des KI-Logs: DEBUG enthält Diagnoseangaben, INFO den normalen Ablauf, '
        'WARNING Warnungen und schwerere Meldungen, ERROR Fehler und CRITICAL nur schwerste '
        'Fehler. Höhere Stufen reduzieren die Datenmenge.'
    ),
    'logging.telegram.enabled': msg(
        'ja (true) schreibt ein separates Prüfprotokoll der Telegram-Nachrichten einschließlich '
        'Inhalten. nein (false) verzichtet darauf; Zustellungen bleiben im allgemeinen Log ohne '
        'Inhalte sichtbar.'
    ),
    'logging.telegram.level': msg(
        'Mindeststufe des Telegram-Logs: DEBUG enthält Diagnoseangaben, INFO den normalen '
        'Ablauf, WARNING Warnungen und schwerere Meldungen, ERROR Fehler und CRITICAL nur '
        'schwerste Fehler.'
    ),
    'retention.decision_learning_days': msg(
        'Aufbewahrung des Lernbestands manueller Entscheidungen (Mail, KI-Ergebnisse, Vorschlag '
        'vorher und nachher): 1–3650 bedeutet volle Tage seit der Entscheidung. unlimited '
        '(Standard) bewahrt ohne Frist auf, disabled zeichnet nichts mehr auf und leert den '
        'Bestand beim nächsten Bereinigungslauf. Entfernte Datensätze lassen sich nicht '
        'wiederherstellen.'
    ),
    'retention.cleanup_interval_minutes': msg(
        'Abstand der Aufbewahrungsbereinigung in Minuten: 0–1440; Standard 60. Die Bereinigung '
        'läuft im Verarbeitungsablauf und hält währenddessen Mailabruf und Web-Aktionen kurz an. '
        '0 bereinigt bei jedem Abrufzyklus; größere Werte entfernen abgelaufene Inhalte '
        'entsprechend später.'
    ),
    'retention.activity_report_days': msg(
        'Aufbewahrung gespeicherter Tätigkeitsberichte und ihrer Exporte; das Postfach bleibt '
        'unverändert. 1–3650 bedeutet volle Tage seit der letzten Aktualisierung des '
        'abgeschlossenen Vorgangs. Kleinere Werte entfernen Inhalte früher. disabled entfernt '
        'sie beim nächsten Bereinigungslauf, unlimited bewahrt sie ohne Frist auf. Offene '
        'Vorgänge bleiben geschützt. Entfernte Inhalte lassen sich durch späteres Verlängern der '
        'Frist nicht wiederherstellen.'
    ),
    'timeouts.imap.timeout_seconds': msg(
        'IMAP: Zeitlimit eines Aufrufversuchs: 1–300 Sekunden. Kleine Werte erkennen nicht '
        'antwortende Dienste schneller, können aber langsame Antworten abbrechen. Große Werte '
        'geben dem Dienst mehr Zeit und verlängern mögliche Wartezeiten.'
    ),
    'timeouts.imap.retries': msg(
        'IMAP: Zusätzliche Wiederholungen bei wiederholbaren Dienstfehlern: 0–10. 0 bedeutet nur '
        'den ersten Versuch, 2 erlaubt bis zu drei Versuche insgesamt. Mehr Wiederholungen '
        'können vorübergehende Fehler überbrücken, erhöhen aber Laufzeit und gegebenenfalls '
        'Kosten. Unklare externe Schreibresultate werden vor einer erneuten Anlage abgeglichen.'
    ),
    'timeouts.imap.initial_backoff_seconds': msg(
        'IMAP: Erste Wartezeit vor einem Wiederholungsversuch: 0–30 Sekunden. 0 wartet zunächst '
        'nicht; größere Werte lassen dem Dienst mehr Erholungszeit. Weitere Wartezeiten steigen '
        'bis zur längsten Wartezeit. Ohne Wiederholungen hat dieser Wert keine Wirkung.'
    ),
    'timeouts.imap.max_backoff_seconds': msg(
        'IMAP: Obergrenze der Wartezeit zwischen Wiederholungsversuchen: 0–60 Sekunden und '
        'mindestens so groß wie die erste Wartezeit. Größere Werte erlauben längere Pausen, '
        'kleinere begrenzen die Verzögerung. Ohne Wiederholungen hat dieser Wert keine Wirkung.'
    ),
    'timeouts.telegram.timeout_seconds': msg(
        'Telegram: Zeitlimit eines Aufrufversuchs: 1–300 Sekunden. Kleine Werte erkennen nicht '
        'antwortende Dienste schneller, können aber langsame Antworten abbrechen. Große Werte '
        'geben dem Dienst mehr Zeit und verlängern mögliche Wartezeiten.'
    ),
    'timeouts.telegram.retries': msg(
        'Telegram: Zusätzliche Wiederholungen bei wiederholbaren Dienstfehlern: 0–10. 0 bedeutet '
        'nur den ersten Versuch, 2 erlaubt bis zu drei Versuche insgesamt. Mehr Wiederholungen '
        'können vorübergehende Fehler überbrücken, erhöhen aber Laufzeit und gegebenenfalls '
        'Kosten. Unklare externe Schreibresultate werden vor einer erneuten Anlage abgeglichen.'
    ),
    'timeouts.telegram.initial_backoff_seconds': msg(
        'Telegram: Erste Wartezeit vor einem Wiederholungsversuch: 0–30 Sekunden. 0 wartet '
        'zunächst nicht; größere Werte lassen dem Dienst mehr Erholungszeit. Weitere Wartezeiten '
        'steigen bis zur längsten Wartezeit. Ohne Wiederholungen hat dieser Wert keine Wirkung.'
    ),
    'timeouts.telegram.max_backoff_seconds': msg(
        'Telegram: Obergrenze der Wartezeit zwischen Wiederholungsversuchen: 0–60 Sekunden und '
        'mindestens so groß wie die erste Wartezeit. Größere Werte erlauben längere Pausen, '
        'kleinere begrenzen die Verzögerung. Ohne Wiederholungen hat dieser Wert keine Wirkung.'
    ),
    'timeouts.openrouter.timeout_seconds': msg(
        'OpenRouter: Zeitlimit eines Aufrufversuchs: 1–300 Sekunden. Kleine Werte erkennen nicht '
        'antwortende Dienste schneller, können aber langsame Antworten abbrechen. Große Werte '
        'geben dem Dienst mehr Zeit und verlängern mögliche Wartezeiten.'
    ),
    'timeouts.openrouter.retries': msg(
        'OpenRouter: Zusätzliche Wiederholungen bei wiederholbaren Dienstfehlern: 0–10. 0 '
        'bedeutet nur den ersten Versuch, 2 erlaubt bis zu drei Versuche insgesamt. Mehr '
        'Wiederholungen können vorübergehende Fehler überbrücken, erhöhen aber Laufzeit und '
        'gegebenenfalls Kosten. Unklare externe Schreibresultate werden vor einer erneuten '
        'Anlage abgeglichen.'
    ),
    'timeouts.openrouter.initial_backoff_seconds': msg(
        'OpenRouter: Erste Wartezeit vor einem Wiederholungsversuch: 0–30 Sekunden. 0 wartet '
        'zunächst nicht; größere Werte lassen dem Dienst mehr Erholungszeit. Weitere Wartezeiten '
        'steigen bis zur längsten Wartezeit. Ohne Wiederholungen hat dieser Wert keine Wirkung.'
    ),
    'timeouts.openrouter.max_backoff_seconds': msg(
        'OpenRouter: Obergrenze der Wartezeit zwischen Wiederholungsversuchen: 0–60 Sekunden und '
        'mindestens so groß wie die erste Wartezeit. Größere Werte erlauben längere Pausen, '
        'kleinere begrenzen die Verzögerung. Ohne Wiederholungen hat dieser Wert keine Wirkung.'
    ),
    'timeouts.ollama.timeout_seconds': msg(
        'Ollama: Zeitlimit eines Aufrufversuchs: 1–1800 Sekunden. Kleine Werte erkennen nicht '
        'antwortende Dienste schneller, können aber langsame Antworten abbrechen. Große Werte '
        'geben dem Dienst mehr Zeit und verlängern mögliche Wartezeiten.'
    ),
    'timeouts.ollama.retries': msg(
        'Ollama: Zusätzliche Wiederholungen bei wiederholbaren Dienstfehlern: 0–10. 0 bedeutet '
        'nur den ersten Versuch, 2 erlaubt bis zu drei Versuche insgesamt. Mehr Wiederholungen '
        'können vorübergehende Fehler überbrücken, erhöhen aber Laufzeit und gegebenenfalls '
        'Kosten. Unklare externe Schreibresultate werden vor einer erneuten Anlage abgeglichen.'
    ),
    'timeouts.ollama.initial_backoff_seconds': msg(
        'Ollama: Erste Wartezeit vor einem Wiederholungsversuch: 0–30 Sekunden. 0 wartet '
        'zunächst nicht; größere Werte lassen dem Dienst mehr Erholungszeit. Weitere Wartezeiten '
        'steigen bis zur längsten Wartezeit. Ohne Wiederholungen hat dieser Wert keine Wirkung.'
    ),
    'timeouts.ollama.max_backoff_seconds': msg(
        'Ollama: Obergrenze der Wartezeit zwischen Wiederholungsversuchen: 0–60 Sekunden und '
        'mindestens so groß wie die erste Wartezeit. Größere Werte erlauben längere Pausen, '
        'kleinere begrenzen die Verzögerung. Ohne Wiederholungen hat dieser Wert keine Wirkung.'
    ),
    'timeouts.todoist.timeout_seconds': msg(
        'Todoist: Zeitlimit eines Aufrufversuchs: 1–300 Sekunden. Kleine Werte erkennen nicht '
        'antwortende Dienste schneller, können aber langsame Antworten abbrechen. Große Werte '
        'geben dem Dienst mehr Zeit und verlängern mögliche Wartezeiten.'
    ),
    'timeouts.todoist.retries': msg(
        'Todoist: Zusätzliche Wiederholungen bei wiederholbaren Dienstfehlern: 0–10. 0 bedeutet '
        'nur den ersten Versuch, 2 erlaubt bis zu drei Versuche insgesamt. Mehr Wiederholungen '
        'können vorübergehende Fehler überbrücken, erhöhen aber Laufzeit und gegebenenfalls '
        'Kosten. Unklare externe Schreibresultate werden vor einer erneuten Anlage abgeglichen.'
    ),
    'timeouts.todoist.initial_backoff_seconds': msg(
        'Todoist: Erste Wartezeit vor einem Wiederholungsversuch: 0–30 Sekunden. 0 wartet '
        'zunächst nicht; größere Werte lassen dem Dienst mehr Erholungszeit. Weitere Wartezeiten '
        'steigen bis zur längsten Wartezeit. Ohne Wiederholungen hat dieser Wert keine Wirkung.'
    ),
    'timeouts.todoist.max_backoff_seconds': msg(
        'Todoist: Obergrenze der Wartezeit zwischen Wiederholungsversuchen: 0–60 Sekunden und '
        'mindestens so groß wie die erste Wartezeit. Größere Werte erlauben längere Pausen, '
        'kleinere begrenzen die Verzögerung. Ohne Wiederholungen hat dieser Wert keine Wirkung.'
    ),
    'timeouts.google_calendar.timeout_seconds': msg(
        'Google Kalender: Zeitlimit eines Aufrufversuchs: 1–300 Sekunden. Kleine Werte erkennen '
        'nicht antwortende Dienste schneller, können aber langsame Antworten abbrechen. Große '
        'Werte geben dem Dienst mehr Zeit und verlängern mögliche Wartezeiten.'
    ),
    'timeouts.google_calendar.retries': msg(
        'Google Kalender: Zusätzliche Wiederholungen bei wiederholbaren Dienstfehlern: 0–10. 0 '
        'bedeutet nur den ersten Versuch, 2 erlaubt bis zu drei Versuche insgesamt. Mehr '
        'Wiederholungen können vorübergehende Fehler überbrücken, erhöhen aber Laufzeit und '
        'gegebenenfalls Kosten. Unklare externe Schreibresultate werden vor einer erneuten '
        'Anlage abgeglichen.'
    ),
    'timeouts.google_calendar.initial_backoff_seconds': msg(
        'Google Kalender: Erste Wartezeit vor einem Wiederholungsversuch: 0–30 Sekunden. 0 '
        'wartet zunächst nicht; größere Werte lassen dem Dienst mehr Erholungszeit. Weitere '
        'Wartezeiten steigen bis zur längsten Wartezeit. Ohne Wiederholungen hat dieser Wert '
        'keine Wirkung.'
    ),
    'timeouts.google_calendar.max_backoff_seconds': msg(
        'Google Kalender: Obergrenze der Wartezeit zwischen Wiederholungsversuchen: 0–60 '
        'Sekunden und mindestens so groß wie die erste Wartezeit. Größere Werte erlauben längere '
        'Pausen, kleinere begrenzen die Verzögerung. Ohne Wiederholungen hat dieser Wert keine '
        'Wirkung.'
    ),
    'timeouts.caldav.timeout_seconds': msg(
        'CalDAV: Zeitlimit eines Aufrufversuchs: 1–300 Sekunden. Kleine Werte erkennen nicht '
        'antwortende Dienste schneller, können aber langsame Antworten abbrechen. Große Werte '
        'geben dem Dienst mehr Zeit und verlängern mögliche Wartezeiten.'
    ),
    'timeouts.caldav.retries': msg(
        'CalDAV: Zusätzliche Wiederholungen bei wiederholbaren Dienstfehlern: 0–10. 0 bedeutet '
        'nur den ersten Versuch, 2 erlaubt bis zu drei Versuche insgesamt. Mehr Wiederholungen '
        'können vorübergehende Fehler überbrücken, erhöhen aber Laufzeit und gegebenenfalls '
        'Kosten. Unklare externe Schreibresultate werden vor einer erneuten Anlage abgeglichen.'
    ),
    'timeouts.caldav.initial_backoff_seconds': msg(
        'CalDAV: Erste Wartezeit vor einem Wiederholungsversuch: 0–30 Sekunden. 0 wartet '
        'zunächst nicht; größere Werte lassen dem Dienst mehr Erholungszeit. Weitere Wartezeiten '
        'steigen bis zur längsten Wartezeit. Ohne Wiederholungen hat dieser Wert keine Wirkung.'
    ),
    'timeouts.caldav.max_backoff_seconds': msg(
        'CalDAV: Obergrenze der Wartezeit zwischen Wiederholungsversuchen: 0–60 Sekunden und '
        'mindestens so groß wie die erste Wartezeit. Größere Werte erlauben längere Pausen, '
        'kleinere begrenzen die Verzögerung. Ohne Wiederholungen hat dieser Wert keine Wirkung.'
    ),
    'timeouts.microsoft.timeout_seconds': msg(
        'Microsoft 365: Zeitlimit eines Aufrufversuchs: 1–300 Sekunden. Kleine Werte erkennen '
        'nicht antwortende Dienste schneller, können aber langsame Antworten abbrechen. Große '
        'Werte geben dem Dienst mehr Zeit und verlängern mögliche Wartezeiten.'
    ),
    'timeouts.microsoft.retries': msg(
        'Microsoft 365: Zusätzliche Wiederholungen bei wiederholbaren Dienstfehlern: 0–10. 0 '
        'bedeutet nur den ersten Versuch, 2 erlaubt bis zu drei Versuche insgesamt. Mehr '
        'Wiederholungen können vorübergehende Fehler überbrücken, erhöhen aber Laufzeit und '
        'gegebenenfalls Kosten. Unklare externe Schreibresultate werden vor einer erneuten '
        'Anlage abgeglichen.'
    ),
    'timeouts.microsoft.initial_backoff_seconds': msg(
        'Microsoft 365: Erste Wartezeit vor einem Wiederholungsversuch: 0–30 Sekunden. 0 wartet '
        'zunächst nicht; größere Werte lassen dem Dienst mehr Erholungszeit. Weitere Wartezeiten '
        'steigen bis zur längsten Wartezeit. Ohne Wiederholungen hat dieser Wert keine Wirkung.'
    ),
    'timeouts.microsoft.max_backoff_seconds': msg(
        'Microsoft 365: Obergrenze der Wartezeit zwischen Wiederholungsversuchen: 0–60 Sekunden '
        'und mindestens so groß wie die erste Wartezeit. Größere Werte erlauben längere Pausen, '
        'kleinere begrenzen die Verzögerung. Ohne Wiederholungen hat dieser Wert keine Wirkung.'
    ),
    'timeouts.google_tasks.timeout_seconds': msg(
        'Google Tasks: Zeitlimit eines Aufrufversuchs: 1–300 Sekunden. Kleine Werte erkennen '
        'nicht antwortende Dienste schneller, können aber langsame Antworten abbrechen. Große '
        'Werte geben dem Dienst mehr Zeit und verlängern mögliche Wartezeiten.'
    ),
    'timeouts.google_tasks.retries': msg(
        'Google Tasks: Zusätzliche Wiederholungen bei wiederholbaren Dienstfehlern: 0–10. 0 '
        'bedeutet nur den ersten Versuch, 2 erlaubt bis zu drei Versuche insgesamt. Mehr '
        'Wiederholungen können vorübergehende Fehler überbrücken, erhöhen aber Laufzeit und '
        'gegebenenfalls Kosten. Unklare externe Schreibresultate werden vor einer erneuten '
        'Anlage abgeglichen.'
    ),
    'timeouts.google_tasks.initial_backoff_seconds': msg(
        'Google Tasks: Erste Wartezeit vor einem Wiederholungsversuch: 0–30 Sekunden. 0 wartet '
        'zunächst nicht; größere Werte lassen dem Dienst mehr Erholungszeit. Weitere Wartezeiten '
        'steigen bis zur längsten Wartezeit. Ohne Wiederholungen hat dieser Wert keine Wirkung.'
    ),
    'timeouts.google_tasks.max_backoff_seconds': msg(
        'Google Tasks: Obergrenze der Wartezeit zwischen Wiederholungsversuchen: 0–60 Sekunden '
        'und mindestens so groß wie die erste Wartezeit. Größere Werte erlauben längere Pausen, '
        'kleinere begrenzen die Verzögerung. Ohne Wiederholungen hat dieser Wert keine Wirkung.'
    ),
    'timeouts.notion.timeout_seconds': msg(
        'Notion: Zeitlimit eines Aufrufversuchs: 1–300 Sekunden. Kleine Werte erkennen nicht '
        'antwortende Dienste schneller, können aber langsame Antworten abbrechen. Große Werte '
        'geben dem Dienst mehr Zeit und verlängern mögliche Wartezeiten.'
    ),
    'timeouts.notion.retries': msg(
        'Notion: Zusätzliche Wiederholungen bei wiederholbaren Dienstfehlern: 0–10. 0 bedeutet '
        'nur den ersten Versuch, 2 erlaubt bis zu drei Versuche insgesamt. Mehr Wiederholungen '
        'können vorübergehende Fehler überbrücken, erhöhen aber Laufzeit und gegebenenfalls '
        'Kosten. Unklare externe Schreibresultate werden vor einer erneuten Anlage abgeglichen.'
    ),
    'timeouts.notion.initial_backoff_seconds': msg(
        'Notion: Erste Wartezeit vor einem Wiederholungsversuch: 0–30 Sekunden. 0 wartet '
        'zunächst nicht; größere Werte lassen dem Dienst mehr Erholungszeit. Weitere Wartezeiten '
        'steigen bis zur längsten Wartezeit. Ohne Wiederholungen hat dieser Wert keine Wirkung.'
    ),
    'timeouts.notion.max_backoff_seconds': msg(
        'Notion: Obergrenze der Wartezeit zwischen Wiederholungsversuchen: 0–60 Sekunden und '
        'mindestens so groß wie die erste Wartezeit. Größere Werte erlauben längere Pausen, '
        'kleinere begrenzen die Verzögerung. Ohne Wiederholungen hat dieser Wert keine Wirkung.'
    ),
    'retries.interpretation_attempts': msg(
        'Gesamtzahl der Versuche beim Verstehen einer Telegram-Antwort: 1–20, einschließlich des '
        'ersten Versuchs. 1 erlaubt keinen erneuten Versuch; 3 erlaubt bis zu drei Versuche. '
        'Höhere Werte können vorübergehende KI-Fehler auffangen, verlängern aber die '
        'Verarbeitung und können mehr KI-Aufrufe verursachen.'
    ),
    'retries.interpretation_backoff_seconds': msg(
        'Wartezeit vor einem erneuten Versuch beim Verstehen einer Telegram-Antwort: 1–86400 '
        'Sekunden. 60 bedeutet eine Minute, 300 fünf Minuten. Größere Werte geben dem Dienst '
        'mehr Erholungszeit und verzögern die Fortsetzung. Wenn nur ein Versuch erlaubt ist, '
        'entsteht keine Wiederholung.'
    ),
    'retries.revision_attempts': msg(
        'Gesamtzahl der Versuche beim Überarbeiten eines Vorschlags: 1–20, einschließlich des '
        'ersten Versuchs. 1 erlaubt keinen erneuten Versuch; 3 erlaubt bis zu drei Versuche. '
        'Höhere Werte können vorübergehende KI-Fehler auffangen, verlängern aber die '
        'Verarbeitung und können mehr KI-Aufrufe verursachen.'
    ),
    'retries.revision_backoff_seconds': msg(
        'Wartezeit vor einem erneuten Versuch beim Überarbeiten eines Vorschlags: 1–86400 '
        'Sekunden. 60 bedeutet eine Minute, 300 fünf Minuten. Größere Werte geben dem Dienst '
        'mehr Erholungszeit und verzögern die Fortsetzung. Wenn nur ein Versuch erlaubt ist, '
        'entsteht keine Wiederholung.'
    ),
}

EXTRA_HELP: dict[str, str] = {
    'models': msg(
        'Die Tabelle zeigt die tatsächlich verwendeten KI-Modelle, Parameter und deren Quelle. '
        'Andere Modelle können Qualität, Geschwindigkeit und Kosten verändern. Parameter und '
        'Modelle werden in prompts.yaml gepflegt; ein Start mit --ollama kann die Modellwahl '
        'ersetzen. Hier ist die Anzeige nur lesbar.'
    ),
    'push': msg(
        'Push aktivieren meldet diesen Browser für inhaltsneutrale Hinweise an; Mailbetreff und '
        'Mailtext werden nicht übertragen. Push deaktivieren beendet das Abonnement dieses '
        'Browsers. Andere Geräte bleiben unverändert. Die Funktion benötigt serverseitig '
        'aktiviertes Web-Push und deine Browserfreigabe; HTTPS oder localhost ist erforderlich.'
    ),
}
