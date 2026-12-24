# Mailhelp 10.4 – Vorgangsverwaltung und Fristen

Stand 24. Dezember 2026 · [Versionsplan](Planung-10.4.md) · [Bedienung](Bedienung.md) · [Gesamtplan](Planung-bis-11.0.md)

Die Reihe baut auf 10.3.3 auf. Die Abnahme verwendet synthetische Mails und simulierte Dienste für Kalender und Aufgaben. Die Ergebnisse gelten für den lokalen Quellstand. Ein Produktivbetrieb ist damit nicht belegt. Bis zu diesem Bericht ist nichts gepusht oder ausgeliefert. Der Bericht wird mit jedem Paket fortgeschrieben und mit der gemeinsamen Abnahme abgeschlossen.

## Ausgangslage

Vor 10.4 zeigte Mailhelp Mails, Vorschläge, Wiedervorlagen und die Woche jeweils für sich. Der Mailverlauf (9.11.0) verband nur die Mails eines Gesprächs. Was zu einem Anlass gehört, etwa Elternbrief, Formular und Ausflug, musste man selbst zusammensuchen.

## Arbeitspakete

| Paket | Stand und Commit | Abnahme und Grenze |
| --- | --- | --- |
| [19](Planung-10.4.md#ap-19) | 10.4.0 | [Vorgänge](../tests/web/test_cases_104.py): Ein Elternbrief mit Ausflug und ein Formularhinweis als Antwort darauf werden als ein Vorgang vorgeschlagen und übernommen. Er zeigt die Rückmeldefrist als nächste Frist, den Ausflug als nächsten Termin, „Du“ als Zuständigkeit und zwei offene Punkte. Die Woche nennt die Frist genau einmal mit „Vorgang: …“. Nach „Erledigt“ unter Wiedervorlage entfällt die Frist, der Ausflug bleibt sichtbar. Trennen verschiebt den Ausflug in einen eigenen Vorgang, ohne einen Vorschlag zu ändern, etwas anzulegen oder geplante Erinnerungen zu verändern. Geprüft sind außerdem abgelehnte und veraltete Vorschläge, veraltete Revision, wiederholtes Formular, Anlegen und Hinzufügen auf der Mailseite, die Abweisung eines anderen Postfachs, Zuordnung lösen, Zusammenführen, Auflösen, Obergrenzen, zusammengeführte, verworfene, fehlende und beschädigte Elemente, Aufbewahrung, Kundenrechte und Englisch. [Browser](../ui_tests/test_ui_cases.py): Desktop, 390 und 320 Pixel, Deutsch und die englische Kundenansicht. |

## Prüfungen

Protokoll für Windows mit Python 3.12.10 am 24. Dezember 2026.

| Stand | Prüfung | Ergebnis |
| --- | --- | --- |
| 10.4.0 | `python -m devtools.check full --workers 12` | Bestanden: ruff und mypy ohne Befund, 8.179 Tests bestanden, 1 übersprungen, 54.241 Anweisungen und 14.970 Verzweigungen zu 100 % abgedeckt, 5 Lasttests bestanden. |
| 10.4.0 | Browsersuite | 1.173 bestanden, 234 übersprungen, 1 Fehler: `test_evaluation59_charts_and_pipeline_fit_every_screen[desktop]` scheiterte an der bekannten Windows-Netzwerkmeldung `net::ERR_NO_BUFFER_SPACE`. Die Datei ist durch 10.4.0 unverändert, einzeln wiederholt 6 von 6 bestanden. |

## Bekannte Grenzen

- Vorschläge entstehen nur aus Gesprächen (Message-ID, In-Reply-To, References, Betreffregel). Zusammengehöriges ohne gemeinsames Gespräch ordnest du auf der Mailseite zu.
- Ein Vorgang umfasst nur ein Postfach. Postfachübergreifende Bündel folgen frühestens mit den Projekten aus AP 31 und erweitern auch dann keine Rechte.
- **Erledigt** bleibt ein lokaler Vermerk der Wiedervorlage (10.2.0). Eine beim Anbieter abgehakte Aufgabe erkennt Mailhelp nicht.
- Nach Trennen gibt es keine Rückgängig-Funktion. Zusammenführen stellt den vorherigen Zuschnitt wieder her.
- Der persönliche Datenexport folgt mit AP 69. Die Datenschutzseite führt den neuen Bestand bereits.

## Daten und Rückkehr

- **Vor jeder Rückkehr:** Verarbeitung anhalten und Programmstand, `config.yaml`, `state/` und die getrennt aufbewahrten Geheimnisse sichern.
- **10.4.0:** Neu ist nur `state/cases.json` (`CaseState`). Ältere Stände lesen die Datei nicht und lassen sie unbeachtet liegen. Bei einer Rückkehr auf 10.3.3 bleiben alle Vorschläge, Termine, Aufgaben und Wiedervorlagen unverändert. Die Datei kann liegen bleiben oder gelöscht werden; beim erneuten Umstieg sind die Vorgänge wieder da.
