# Mailhelp 10.2 – Wiedervorlage und Nachverfolgung

Stand 24. Dezember 2026 · [Versionsplan](Planung-10.2.md) · [Bedienung](Bedienung.md) · [Gesamtplan](Planung-bis-11.0.md)

Die Reihe baut auf 10.1.6 auf. Die Abnahme verwendet synthetische Mails, lokale Browser und simulierte Dienste für Telegram, Kalender und Aufgaben. Die Ergebnisse gelten für den lokalen Quellstand. Ein Produktivbetrieb ist damit nicht belegt. Bis zu diesem Bericht ist nichts gepusht oder ausgeliefert.

## Ausgangslage

Vor 10.2 kannte Mailhelp Erinnerungen nur als Vorlauf eines Termins beim Anbieter und die Karte **Heute**. Lokale Erinnerungen an offene Mails, Aufgaben und Termine fehlten, ebenso eine Sicht über mehrere Tage.

## Arbeitspakete

| Paket | Stand und Commit | Abnahme und Grenze |
| --- | --- | --- |
| [22](Planung-10.2.md#ap-22) | 10.2.0 · `ee22c047` | [Wiedervorlage](../tests/notifications/test_follow_ups_102.py) prüft eine Freitagsfrist mit Erinnerungen am Mittwoch und Freitag. Nach dem Erledigen am Donnerstag folgt keine zweite Nachricht. Geprüft sind außerdem Neustart, Ruhezeit, verschobene Fälligkeit, Zeitumstellung, CSRF, veraltete Revision, wiederholtes Formular und Kundenrechte. Der [Browserablauf](../ui_tests/test_ui_follow_ups.py) deckt Desktop, 390 und 320 Pixel, Deutsch und die englische Kundenansicht ab. Kein Schreibzugriff auf Anbieter. |
| [16](Planung-10.2.md#ap-16) | 10.2.1 · `ba605278` | Die [Siebentageübersicht](../tests/web/test_week_overview_102.py) läuft von Freitag bis Donnerstag, auch über die Zeitumstellung am 25.10.2026 und über einen Monatswechsel. Ein mehrtägiger Termin erscheint an jedem Tag und zählt einmal. Überfälliges steht gesondert, ein unerreichbarer Kalender als Datenlücke. Der [Browserablauf](../ui_tests/test_ui_week.py) führt von der Karte **Heute** zu `/woche`. |

## Zusammenspiel und Regressionen

[`test_week_view_moved_reminder_other_device_and_restart_agree`](../tests/notifications/test_acceptance_102.py) legt am Desktop eine Rückmeldefrist für Freitag, den 16.10.2026, an. Die Wochenansicht nennt die Frist am Freitag und die Erinnerungen am Mittwoch und Freitag. Danach wird die zweite Erinnerung auf 15:00 Uhr verschoben, was die Woche sofort zeigt. Am Mittwoch geht genau eine Nachricht hinaus. Am Donnerstag erledigt ein zweites Gerät den Vorgang, und das ältere Formular des Desktops wird mit 409 abgewiesen. Nach einem Neustart der Benachrichtigungen am Freitag um 15:05 Uhr geht keine weitere Nachricht hinaus. Wochenansicht, Wiedervorlage und fällige Nachrichten stimmen überein. Kalender und Aufgabendienst wurden nicht angesprochen.

Die Browserprüfung fand drei Fehler, die mit Regressionstests behoben sind:

- Mail-Wiedervorlagen trugen das Abzeichen „Mail“ doppelt.
- Kunden sahen einen Link auf die Betreiberseite für Benachrichtigungen.
- Die Kopfzeile der Woche meldete bei nur überfälligen Einträgen eine leere Woche.

Außerdem erhielt die Regeltabelle die Tastaturbedienbarkeit scrollbarer Bereiche.

## Prüfungen

Protokoll für Windows mit Python 3.12.10 am 24. Dezember 2026.

| Stand | Prüfung | Ergebnis |
| --- | --- | --- |
| 10.2.0 | `python -m devtools.check full --workers 12` | 8.110 Tests bestanden, ein POSIX-Test übersprungen, 100 % Zeilen- und Zweigabdeckung. Der Lasttest zur Ergebnislatenz scheiterte knapp (Median 590 ms bei 500 ms Grenze). Einzeln bestand er dreimal. Ein A/B-Vergleich gegen 10.1.6 ergab gleiche Werte (496/471 ms gegenüber 504/475 ms). |
| 10.2.0 | Browsersuite | 1.159 bestanden, 234 übersprungen, Exit 0, JavaScript-Blockabdeckung 100 %. |
| 10.2.1 | `python -m devtools.check full --workers 12` | 8.119 Tests bestanden, 53.181 Anweisungen und 14.706 Zweige zu 100 % abgedeckt, fünf Lasttests bestanden. |
| 10.2.1 | Browsersuite | Erster Lauf: 1.165 bestanden, aber `topics.js` Zeile 37 ungedeckt (unverändert, im Lauf davor gedeckt). Zweiter Lauf: volle JavaScript-Abdeckung, aber zwei Ladefehler `ERR_NO_BUFFER_SPACE` auf 320 Pixel in unveränderten Tests. Einzeln bestanden beide auf allen Geräten. |
| 10.2.2 | `python -m devtools.check full --workers 12` | 8.120 Tests bestanden einschließlich der gemeinsamen Abnahme, 53.181 Anweisungen und 14.706 Zweige zu 100 % abgedeckt. Der Lasttest zur Ergebnislatenz scheiterte erneut knapp. Gegenüber 10.2.1, wo alle fünf Lasttests bestanden, änderten sich nur Test und Dokumentation. |
| 10.2.2 | Browsersuite | 1.165 bestanden, 234 übersprungen, Exit 0, JavaScript-Blockabdeckung 100 %. |

`python -m ruff check` und `python -m mypy` liefen für jeden Stand ohne Befund.

## Bekannte Grenzen

- Fristen im Freitext einer Zusammenfassung werden nicht ausgelesen. Rückmeldefristen sind von Hand gesetzte Mail-Wiedervorlagen.
- Als wichtig gilt ein Vorschlag, dessen Text die Mail als wichtig oder dringend bezeichnet. Eine Mail-Wiedervorlage erhält ihre Wichtigkeit von Hand.
- Zugestellt wird nur die jüngste Stufe, die in den letzten 24 Stunden fällig wurde. Nach längerem Stillstand entfallen ältere Stufen.
- **Erledigt** ist ein lokaler Vermerk. Er ändert keinen Eintrag beim Anbieter. Eine beim Anbieter abgehakte Aufgabe erkennt Mailhelp nicht.
- Die Wochenansicht liest nur den gespeicherten Stand. Änderungen, die direkt im Kalender gemacht wurden, fehlen dort.
- Der vollständige persönliche Datenexport folgt mit AP 69. Die Datenschutzseite führt den neuen Bestand bereits.

## Daten und Rückkehr

Neu ist `state/follow-ups.json` (`FollowUpState`): eigene Stufen, Erledigt-Vermerke und bis zu 500 Mail-Wiedervorlagen. Einträge enden mit der gelöschten Mail. Hinzu kommen der Konfigurationsabschnitt `follow_ups`, die Kanal-Kategorie `notifications.categories.follow_ups` und Einträge der Kategorie `follow_ups` in der Benachrichtigungswarteschlange.

Ältere Stände weisen diese Daten ab. Unbekannte Konfigurationsschlüssel sind dort verboten, und die Warteschlange kennt die Kategorie nicht. Vor einem Umstieg deshalb Programmstand, Konfiguration, Zustand und die getrennt aufbewahrten Geheimnisse sichern. Bei einer Rückkehr auf 10.1.6:

1. Die Verarbeitung anhalten und den aktuellen Bestand getrennt sichern.
2. Den Zustand aus der Sicherung vor 10.2 zurückspielen, oder die Abschnitte `follow_ups` und `notifications.categories.follow_ups` entfernen und Warteschlangeneinträge der Kategorie `follow_ups` löschen.
3. `state/follow-ups.json` kann liegen bleiben; 10.1.6 liest die Datei nicht.

Wiedervorlagen schreiben nie zu Anbietern. Eine Rückkehr setzt deshalb keine externen Einträge zurück. Wie bei jeder Rückkehr sind offene oder unklare Schreibaufträge aus anderen Funktionen vorher mit dem Anbieter abzugleichen.
