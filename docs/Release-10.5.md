# Mailhelp 10.5 – KI-Qualität und persönliche Intelligenz

Stand 24. Dezember 2026 · [Versionsplan](Planung-10.5.md) · [Bedienung](Bedienung.md) · [Gesamtplan](Planung-bis-11.0.md)

Die Reihe baut auf 10.4.2 auf. Die Abnahme verwendet synthetische Mails und simulierte Dienste für Kalender und Aufgaben. Die Ergebnisse gelten für den lokalen Quellstand. Ein Produktivbetrieb ist damit nicht belegt. Bis zu diesem Bericht ist nichts gepusht oder ausgeliefert. Der Bericht wird mit jedem Paket fortgeschrieben und mit der gemeinsamen Abnahme abgeschlossen.

## Ausgangslage

Vor 10.5 zeigte eine Vorschlagskarte die erkannten Angaben und einen Beleg als Ganzes. Ob ein Datum wörtlich in der Mail stand, erschlossen war oder einer zweiten Angabe widersprach, musste man selbst im Text suchen.

## Entscheidungen

- **AP 26:** Teilschritte entstehen regelbasiert aus Beschreibung und Beleg der Aufgabe. `prompts.yaml` bleibt unverändert; eine Erweiterung des Analyseschritts braucht eine eigene Modellbewertung und Freigabe (Entscheidung vom 24. Dezember 2026).
- **AP 25:** Die Suche nach Bedeutung arbeitet mit einem lokalen Wortfeld (Grundformen, Wortbestandteile, gepflegtes deutsch-englisches Synonymverzeichnis), ohne Embeddings und ohne neue Abhängigkeit (Entscheidung vom 24. Dezember 2026).

## Arbeitspakete

| Paket | Stand und Commit | Abnahme und Grenze |
| --- | --- | --- |
| [29](Planung-10.5.md#ap-29) | 10.5.0 | [Beleglage](../tests/web/test_field_evidence_105.py): Ein Brief nennt den 6.11.2026, „17 Uhr“ und „17:30 Uhr“ und keinen Ort. Das Datum ist „ausdrücklich genannt“ mit der Stelle, die Uhrzeit „widersprüchlich“ mit beiden Stellen (auch als Hinweis auf der geschlossenen Karte), der Ort „nicht genannt“. Nach einer Korrektur der Uhrzeit ist nur die Uhrzeit „von dir eingetragen“; Datum und Ort bleiben unverändert. Ist der Mailtext entfernt oder die Freigabe der gesendeten Nachricht widerrufen, bleiben die Hinweise ohne jede Textstelle. Geprüft sind außerdem Datums- und Uhrzeitformen in Deutsch und Englisch, Zeitspannen, Endzeiten und Uhrzeiten anderer Vorschläge derselben Mail (kein Widerspruch), Widersprüche zusammengeführter Quellen, bekannte Teilangaben, ganztägige Termine, Aufgaben, Orte in Teilen, Obergrenzen, die Übersicht, Englisch und dass die Karte keinen Prozentwert zeigt. [Browser](../ui_tests/test_ui_field_evidence.py): Desktop, 390 und 320 Pixel, Deutsch und die englische Kundenansicht. |

## Prüfungen

Protokoll für Windows mit Python 3.12.10 am 24. Dezember 2026.

| Stand | Prüfung | Ergebnis |
| --- | --- | --- |
| 10.5.0 | `python -m devtools.check full --workers 12` | Bestanden: ruff und mypy ohne Befund, 8.234 Tests bestanden, 1 übersprungen, 54.846 Anweisungen und 15.140 Verzweigungen zu 100 % abgedeckt, 5 Lasttests bestanden. |
| 10.5.0 | Browsersuite | Bestanden: 1.186 bestanden, 234 übersprungen, JavaScript-Abdeckung 100 %, Exit-Code 0. |

## Bekannte Grenzen

- Die Beleglage prüft den gespeicherten Text der Quellmail mit festen Mustern. Angaben, die nur in einem Anhang oder einer früheren Mail des Verlaufs stehen, gelten als „abgeleitet“.
- Eine zweite Uhrzeit in der Mail gilt als Widerspruch, auch wenn sie etwas anderes meint (etwa Treffpunkt und Beginn). Die Endzeit und Uhrzeiten anderer Vorschläge derselben Mail sind ausgenommen. Der Hinweis fordert zum Prüfen auf und verhindert nichts.
- Ändert der Nutzer den Beginn, gilt der ganze Beginn als eigene Eingabe. Solange der Mailtext vorliegt, bleibt ein dort belegtes Datum „ausdrücklich genannt“.

## Daten und Rückkehr

- **Vor jeder Rückkehr:** Verarbeitung anhalten und Programmstand, `config.yaml`, `state/` und die getrennt aufbewahrten Geheimnisse sichern.
- **10.5.0:** Kein neuer Bestand. Die Beleglage wird bei jeder Anzeige aus Vorschlag und Mailtext abgeleitet und nur im Arbeitsspeicher zwischengespeichert. Eine Rückkehr auf 10.4.2 entfernt nur die Anzeige.
