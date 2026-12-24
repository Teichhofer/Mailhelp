"""Help texts for general, mail, replies, briefings, vision, help chat and web settings."""
from __future__ import annotations

from ...i18n import msg

GENERAL_HELP: dict[str, str] = {
    'follow_ups.enabled': msg(
        'Erinnert an offene Mails, Aufgaben und Termine nach den Stufen unten, Standard aus. Kanäle und '
        'Ruhezeiten gelten wie unter Benachrichtigungen (Kategorie Wiedervorlagen). Lokale Erinnerungen legen'
        ' nie einen Eintrag beim Kalender- oder Aufgabendienst an.'
    ),
    'follow_ups.mail_normal': msg(
        'Für offene Mails mit Wiedervorlage. Stufen als Tage vor dem Fälligkeitstag und lokale Uhrzeit, durch'
        ' Komma getrennt, etwa 2d@09:00, 0d@09:00. 0d ist der Fälligkeitstag, -1d der Tag danach (Erinnerung,'
        ' solange nichts erledigt ist). Höchstens vier Stufen von -7 bis 30 Tagen; leer erinnert nicht. '
        'Standard: 0d@09:00.'
    ),
    'follow_ups.mail_high': msg(
        'Für wichtige Mails mit Wiedervorlage. Stufen als Tage vor dem Fälligkeitstag und lokale Uhrzeit, '
        'durch Komma getrennt, etwa 2d@09:00, 0d@09:00. 0d ist der Fälligkeitstag, -1d der Tag danach '
        '(Erinnerung, solange nichts erledigt ist). Höchstens vier Stufen von -7 bis 30 Tagen; leer erinnert '
        'nicht. Standard: 2d@09:00, 0d@09:00, -1d@09:00.'
    ),
    'follow_ups.task_normal': msg(
        'Für Aufgaben mit Fälligkeit. Stufen als Tage vor dem Fälligkeitstag und lokale Uhrzeit, durch Komma '
        'getrennt, etwa 2d@09:00, 0d@09:00. 0d ist der Fälligkeitstag, -1d der Tag danach (Erinnerung, '
        'solange nichts erledigt ist). Höchstens vier Stufen von -7 bis 30 Tagen; leer erinnert nicht. '
        'Standard: 1d@09:00, 0d@09:00.'
    ),
    'follow_ups.task_high': msg(
        'Für Aufgaben, die die Mail als wichtig nennt. Stufen als Tage vor dem Fälligkeitstag und lokale '
        'Uhrzeit, durch Komma getrennt, etwa 2d@09:00, 0d@09:00. 0d ist der Fälligkeitstag, -1d der Tag '
        'danach (Erinnerung, solange nichts erledigt ist). Höchstens vier Stufen von -7 bis 30 Tagen; leer '
        'erinnert nicht. Standard: 3d@09:00, 1d@09:00, 0d@09:00, -1d@09:00.'
    ),
    'follow_ups.event_normal': msg(
        'Für Termine. Stufen als Tage vor dem Fälligkeitstag und lokale Uhrzeit, durch Komma getrennt, etwa '
        '2d@09:00, 0d@09:00. 0d ist der Fälligkeitstag, -1d der Tag danach (Erinnerung, solange nichts '
        'erledigt ist). Höchstens vier Stufen von -7 bis 30 Tagen; leer erinnert nicht. Standard: 1d@18:00.'
    ),
    'follow_ups.event_high': msg(
        'Für Termine, die die Mail als wichtig nennt. Stufen als Tage vor dem Fälligkeitstag und lokale '
        'Uhrzeit, durch Komma getrennt, etwa 2d@09:00, 0d@09:00. 0d ist der Fälligkeitstag, -1d der Tag '
        'danach (Erinnerung, solange nichts erledigt ist). Höchstens vier Stufen von -7 bis 30 Tagen; leer '
        'erinnert nicht. Standard: 2d@09:00, 1d@18:00.'
    ),
    'briefings.enabled': msg(
        'Aktiviert zeitgesteuerte Briefings als IMAP-Entwürfe, Standard aus. Kein SMTP-Versand. '
        'Das Aktivieren autorisiert nur die Entwurfsablage; Kalender- und Aufgabenaktionen '
        'erfordern weiterhin eine eigene versionsbezogene Bestätigung.'
    ),
    'briefings.times': msg(
        'Eindeutige lokale Uhrzeiten im Format HH:MM, durch Komma, Semikolon oder Leerzeichen '
        'getrennt, etwa 07:00, 13:00, 18:00. Verwendet die konfigurierte Zeitzone. Aktiviert '
        'muss mindestens eine Uhrzeit angegeben sein.'
    ),
    'briefings.mailbox': msg(
        'Zielpostfach für die Briefing-Entwürfe. default verwendet das erste aktive Postfach; '
        'alternativ eine aktive Postfachnummer. Das Briefing sammelt offene Entscheidungen aller '
        'Postfächer. Es wird nie an fremde Empfänger versendet.'
    ),
    'briefings.skip_empty': msg(
        'Standard true: Ohne offene Entscheidungen und ohne relevante Zusammenfassungen wird '
        'kein leerer Entwurf angelegt. false legt stattdessen ein kurzes Alles-ruhig-Briefing ab.'
    ),
    'poll_interval_seconds': msg(
        'Abstand zwischen Mailabrufen: 5–86400 Sekunden. 60 prüft etwa jede Minute, 300 etwa '
        'alle fünf Minuten. Kleinere Werte erkennen neue Mails früher, größere entlasten den '
        'Mailserver. Ein laufender Durchlauf kann den nächsten Abruf verzögern.'
    ),
    'language': msg(
        'Standardsprache der Weboberfläche: de (Deutsch) oder en (Englisch). Ein Browser, der '
        'eine Sprache gewählt hat oder Englisch bevorzugt, sieht diese. Die KI-Prompts, Themen '
        'und die Auswertung der Mails bleiben deutsch. Der Wechsel wirkt nach einem Neustart.'
    ),
    'timezone': msg(
        'Zeitzone für lokale Datums- und Zeitangaben, z. B. Europe/Berlin mit automatischer '
        'Sommerzeit oder UTC ohne Zeitumstellung. Verwende einen gültigen IANA-Zeitzonennamen. '
        'Eine andere Zone verändert die Interpretation lokaler Terminzeiten und deren Anzeige.'
    ),
    'test_mode': msg(
        'ja (true) aktiviert den Trockenlauf: bestätigte Kalender- und Todoist-Aktionen werden '
        'simuliert; Testdaten werden getrennt gespeichert. nein (false) aktiviert echte '
        'Schreibaktionen nach ausdrücklicher Bestätigung. Der Trockenlauf verhindert nicht '
        'sämtliche Netzwerkzugriffe, etwa Mailabruf und KI-Aufrufe.'
    ),
    'personal_info': msg(
        'Bis zu 2000 Zeichen, z. B. Name, Rolle, Signatur oder gewünschte Anrede. Diese Angaben '
        'erhält das KI-Modell beim Erstellen eines Antwort-Entwurfs. Leer bedeutet keine '
        'persönlichen Zusatzangaben. Mehr Kontext kann Ton und Inhalt des Entwurfs verändern; '
        'die Angaben werden nicht für die Mailanalyse verwendet.'
    ),
    'imap.batch_size': msg(
        'Höchstens so viele neue Mails nimmt ein Abrufdurchlauf über alle Postfächer auf: '
        '1–1000; Standard 25. Größere Werte arbeiten Rückstände schneller ab, verlängern aber '
        'einen einzelnen Durchlauf; kleinere verteilen die Arbeit auf mehr Durchläufe. '
        '--max-mails ersetzt den Wert für einen einzelnen Lauf.'
    ),
    'imap.global_newest_first': msg(
        'ja (true) wählt je Durchlauf die neuesten Mails über alle Postfächer und Ordner nach '
        'Empfangszeit. nein (false) arbeitet Postfach für Postfach und Ordner für Ordner in der '
        'konfigurierten Reihenfolge. Die Einstellung bestimmt nur die Reihenfolge, nicht welche '
        'Mails verarbeitet werden.'
    ),
    'smart_reply': msg(
        'ja (true) bietet KI-Antwortentwürfe an; benötigt drafts.enabled und den Schritt '
        'draft_reply in prompts.yaml. Ohne auto_draft wird nur nach ausdrücklichem Speichern im '
        'Entwurfsordner abgelegt. Mailhelp versendet nie selbst. Postfächer können den Wert '
        'einzeln überschreiben.'
    ),
    'auto_draft': msg(
        'ja (true) legt bei erkanntem schriftlichem Antwortbedarf automatisch einen Entwurf ab; '
        'benötigt smart_reply und drafts.enabled. Standard aus. Mailhelp versendet nie selbst. '
        'Pro Postfach überschreibbar; wird am nächsten sicheren Verarbeitungspunkt übernommen.'
    ),
    'drafts.enabled': msg(
        'Globaler Schalter für manuelle und automatische Antwortentwürfe, Standard an. false '
        'verhindert neue Entwürfe und neue Ablagen. Bereits im Postfach abgelegte Entwürfe '
        'bleiben erhalten. smart_reply und auto_draft behalten ihre eigenen Einstellungen.'
    ),
    'drafts.folder': msg(
        'Optionaler IMAP-Entwurfsordner für alle Postfächer. null verwendet deren drafts_folder. '
        'Fehlt der bevorzugte Ordner, sucht Mailhelp nach der SPECIAL-USE-Kennzeichnung oder '
        'üblichen Entwurfsordnernamen. Keine Ordner werden angelegt. Gilt für künftige Ablagen '
        'ohne Neustart.'
    ),
    'vision.enabled': msg(
        'ja (true) lässt Bildanhänge und gescannte PDFs vom KI-Modell lesen (Schritt vision_ocr '
        'in prompts.yaml), damit Termine und Aufgaben darin erkannt werden; die Bilder werden '
        'dafür übertragen und verursachen Kosten. nein (false) wertet nur Text aus.'
    ),
    'vision.max_images_per_mail': msg(
        'Höchstens so viele Bilder je Mail werden ausgewertet: 1–10; Standard 3. Mehr Bilder '
        'erfassen umfangreiche Scans vollständiger und erhöhen Kosten und Laufzeit.'
    ),
    'vision.max_image_bytes': msg(
        'Zusätzliche Größengrenze für die Bildauswertung: 10240–50000000 Bytes; Standard 5000000 '
        '(5 MB). Die Texterkennungsgrenze limits.max_attachment_bytes gilt zusätzlich; bei ihrer '
        'Überschreitung entsteht eine manuelle Prüfaufgabe.'
    ),
    'vision.max_edge_pixels': msg(
        'Bilder werden vor der Übertragung auf diese längste Kante verkleinert: 512–4096 Pixel; '
        'Standard 1600. Größere Werte erhalten feine Schrift besser und erhöhen Datenmenge und '
        'Kosten.'
    ),
    'daily_briefing.include_calendar': msg(
        'ja (true) nimmt die heutigen Termine des Zielkalenders in den Tagesüberblick auf. nein '
        '(false) lässt sie weg. Wirkt nur bei aktiviertem Tagesüberblick.'
    ),
    'daily_briefing.include_tasks': msg(
        'ja (true) nimmt fällige Aufgaben der Aufgabenliste in den Tagesüberblick auf. nein '
        '(false) lässt sie weg. Wirkt nur bei aktiviertem Tagesüberblick.'
    ),
    'daily_briefing.include_open': msg(
        'ja (true) nennt im Tagesüberblick die offenen Vorschläge und Rückfragen. nein (false) '
        'lässt sie weg. Wirkt nur bei aktiviertem Tagesüberblick.'
    ),
    'activity_report.enabled': msg(
        'ja (true) erlaubt Tätigkeitsberichte in der Weboberfläche: ein reiner Lesedurchlauf '
        'durch ein Postfach zu einem Thema mit XLSX-Export; benötigt die Schritte '
        'activity_relevance und activity_events in prompts.yaml. nein (false) blendet die '
        'Funktion aus.'
    ),
    'activity_report.max_mails': msg(
        'Ein Bericht pausiert nach so vielen gelesenen Mails: 1–20000; Standard 2000. Größere '
        'Werte erfassen längere Zeiträume und erhöhen Laufzeit und KI-Kosten.'
    ),
    'activity_report.max_llm_calls': msg(
        'Zusätzliche Obergrenze je Bericht; Standard 7500. Es gelten höchstens 1,5 KI-Aufrufe '
        'je gezählter Mail innerhalb der Mailgrenze, abgerundet, und insgesamt höchstens 7500. '
        'Kleinere konfigurierte Grenzen gelten weiterhin; alte Werte bis 50000 bleiben lesbar. '
        'Reparaturen und nachgeforderte Terminsuchen zählen mit; Fortsetzen setzt den Zähler nicht zurück.'
    ),
    'activity_report.max_share_of_llm_budget': msg(
        'Anteil von limits.llm_calls_per_minute, den ein laufender Bericht nutzen darf: größer '
        'als 0 bis 1; Standard 0.5. Kleinere Werte lassen der normalen Mailverarbeitung mehr '
        'Spielraum und verlangsamen den Bericht.'
    ),
    'activity_report.max_fulltext_chars': msg(
        'Volltexte im Export werden auf so viele Zeichen gekürzt: 1000–32000; Standard 30000, '
        'passend zur Zellgrenze von Excel.'
    ),
    'activity_report.export_mails_without_events': msg(
        'ja (true) exportiert auch relevante Mails ohne erkannte Termine. nein (false) '
        'exportiert nur Mails mit erkannten Terminen.'
    ),
    'learning.parallel_llm_calls': msg(
        'Gleichzeitige KI-Aufrufe im Lernmodus (--learn): 1–100; Standard 4. Mehr parallele '
        'Aufrufe beschleunigen das Lernen und erhöhen Lastspitzen; das Minutenbudget '
        'limits.llm_calls_per_minute gilt weiterhin.'
    ),
    'web.session_days': msg(
        'So lange bleibt ein gekoppeltes Gerät angemeldet, bevor es neu gekoppelt werden muss: '
        '1–365 Tage; Standard 30. Kürzere Werte verringern das Risiko verlorener Geräte, längere '
        'ersparen Kopplungen.'
    ),
    'web.lan_access': msg(
        'ja (true) macht die Weboberfläche im eigenen WLAN unter der privaten IP-Adresse des PCs '
        'erreichbar (unverschlüsseltes HTTP); erfordert web.host 0.0.0.0, sonst wird die '
        'Änderung abgelehnt. nein (false) beschränkt den Zugriff auf diesen PC und die '
        'freigegebenen Adressen.'
    ),
    'learning.decision_llm_content': msg(
        'ja (true) übernimmt vollständige KI-Anfragen und -Antworten aus dem KI-Log in jeden '
        'Datensatz des Entscheidungs-Lernbestands; sie sind nur vorhanden, wenn das KI-Log diese '
        'Inhalte protokolliert. nein (false, Standard) speichert nur die Aufruf-IDs.'
    ),
    'help_chat.enabled': msg(
        'ja (true) bietet den Hilfschat an: Er erklärt Einstellungen und Bedienwege mit der '
        'mitgelieferten Dokumentation über die aktive KI-Anbindung; Frage, kurzer Verlauf und '
        'passende Abschnitte gehen dafür an den KI-Anbieter und verursachen Kosten. nein (false) '
        'nimmt keine neuen Fragen an; die Dokumentation bleibt lesbar. Standard ja.'
    ),
    'help_chat.max_question_chars': msg(
        'Längste Frage an den Hilfschat: 100–8000 Zeichen; Standard 4000. Längere Fragen werden '
        'mit Hinweis abgewiesen, nicht gekürzt.'
    ),
    'help_chat.max_context_bytes': msg(
        'Höchstens so viele Bytes Dokumentation gehen je Frage mit: 2000–48000; Standard 24000. '
        'Mehr Kontext kann Antworten vollständiger machen und erhöht Kosten.'
    ),
    'help_chat.requests_per_minute_per_session': msg(
        'Neue Fragen je Sitzung und Minute: 1–20; Standard 6. Das globale KI-Aufruflimit gilt '
        'zusätzlich; eine wiederholte Abfrage derselben Frage zählt nicht.'
    ),
}
