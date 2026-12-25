# Mailhelp 10.7 – Dashboard und Bedienkomfort

Stand 25. Dezember 2026 · [Versionsplan](Planung-10.7.md) · [Bedienung](Bedienung.md#ansicht) · [Gesamtplan](Planung-bis-11.0.md)

Die Reihe baut auf 10.6.6 auf. Die Abnahme verwendet synthetische Mails und simulierte Dienste. Die Ergebnisse gelten für den lokalen Quellstand; ein Produktivbetrieb ist damit nicht belegt. Nichts davon ist gepusht, veröffentlicht oder ausgeliefert.

## Arbeitspakete

| Paket | Stand und Commit | Testfälle und Ergebnis |
| --- | --- | --- |
| [47](Planung-10.7.md#ap-47) | 10.7.0 · `265f51b0` | [Darstellung](../tests/web/test_personal_theme_107.py), [Browser](../ui_tests/test_ui_personal_view_107.py): hell, dunkel und automatisch auf allen Seiten, Wechsel des Systems bei offener Seite, Druck auf hellem Grund. Bestanden. |
| [48](Planung-10.7.md#ap-48) | 10.7.1 · `f31d5b8a` | [Browser](../ui_tests/test_ui_personal_view_107.py): Ordnen mit Tastatur, Maus und Finger, Standard wiederherstellen, unbekannte und nicht erlaubte Einträge. Dabei gefunden und behoben: „Mehr“ stand auf dem Telefon 8 Pixel zu tief. Bestanden. |
| [46](Planung-10.7.md#ap-46) | 10.7.2 · `885da668` | [Startseite](../tests/web/test_personal_start_107.py), [Browser](../ui_tests/test_ui_personal_start_107.py): zwei Rollen mit eigenen Karten, neue Anmeldung, Vorschau ohne Kalenderabruf, ausgefallener Kalender. Bestanden. |
| [51](Planung-10.7.md#ap-51) | 10.7.3 · `f406dc84` | [Rang](../tests/unit/test_ranking_107.py), [Suche](../tests/web/test_search_ranking_107.py), [Browser](../ui_tests/test_ui_search_107.py): „Elternabned“, ähnliche Vertragsnummern, Adressen, Blättern bei neuen Mails, entzogenes Postfach. Bestanden. |
| [50](Planung-10.7.md#ap-50) | 10.7.4 · `8858fea1` | [Gespeicherte Suchen](../tests/web/test_saved_searches_107.py), [Browser](../ui_tests/test_ui_saved_search_107.py): am Freitag gespeichert und am Montag mit neuem Zeitraum geöffnet, festes Datum unverändert, entzogenes und neu nummeriertes Postfach, Löschen ohne Wirkung auf Mails. Bestanden. |
| [58](Planung-10.7.md#ap-58) | 10.7.5 · `5414440c` | [Vereinfachte Ansicht](../tests/web/test_simple_view_107.py), [Browser](../ui_tests/test_ui_simple_view_107.py): fehlende Kalenderwahl über „Probleme“ behoben, Vorschlag geprüft, unklare Eintragung gefunden, frühere Anordnung nach dem Zurückschalten, entzogene Sitzung in beiden Ansichten abgewiesen. Bestanden. |
| Gemeinsam | 10.7.6 | [Rollen und Sitzung](../tests/web/test_joint_acceptance_107.py), [Browserweg](../ui_tests/test_ui_acceptance_107.py), siehe unten. Bestanden. |

## Gemeinsame Abnahme (10.7.6)

Der Browserweg läuft auf Desktop, 390 und 320 Pixel, als Betreiber auf Deutsch und als Kunde auf Englisch, bedient mit der Tastatur.

| Schritt | Ergebnis |
| --- | --- |
| Dunkel wählen, vereinfachte Ansicht einschalten, Suche speichern und öffnen | Jede Seite bleibt dunkel, die gespeicherte Suche zeigt denselben Treffer |
| Antwort tippen, während eine Mail und ein neuer Hinweis eintreffen | Text und Fokus bleiben, die Seite lädt nicht neu |
| Im selben Browser die Rolle wechseln | Weder dunkle Darstellung noch gespeicherte Suche der anderen Rolle; der Kunde erhält auf `/status` weiterhin 403 |
| Sitzung entziehen und ein offenes Formular absenden | 403, die gespeicherte Ansicht bleibt unverändert |
| Mails, Vorschläge und externe Schreibaufrufe | Unverändert, 0 Schreibaufrufe |

**Leistung.** 2.000 synthetische Mails, Entwicklungsrechner unter Windows, Messung neben anderer Last: Einordnen eines Suchworts mit Tippfehler 46 ms beim ersten und 11 ms beim zweiten Mal, sinngleiche Mails 532 und 18 ms. Das Einlesen des Bestands nach einem Start ist darin nicht enthalten. Die Werte sind eine Momentaufnahme, keine zugesicherte Grenze.

## Prüfungen

Windows mit Python 3.12.10 am 25. Dezember 2026. Jeder Stand wurde in einem getrennten Arbeitsverzeichnis geprüft.

| Stand | Prüfung | Ergebnis |
| --- | --- | --- |
| 10.7.0 | `python -m devtools.check full --workers 12`, ruff, mypy | 8.464 Tests bestanden, 1 übersprungen, 56.819 Anweisungen und 15.618 Verzweigungen zu 100 % abgedeckt. Von den 5 Lasttests überschritt einer unter gleichzeitiger anderer Last seine Grenze (669 statt höchstens 500 ms); allein wiederholt bestanden alle 5. |
| 10.7.0 | Browsersuite | Bestanden: 1.246 bestanden, 234 übersprungen, JavaScript-Abdeckung 100 %. |
| 10.7.1 | `python -m devtools.check full --workers 12`, ruff, mypy | 8.473 Tests bestanden, 1 übersprungen, 56.892 Anweisungen und 15.628 Verzweigungen zu 100 % abgedeckt. Derselbe Lasttest überschritt unter anderer Last seine Grenze (504 ms); allein wiederholt bestanden alle 5. |
| 10.7.1 | Browsersuite | 1.255 bestanden, 234 übersprungen, aber zwei Zeilen JavaScript nicht abgedeckt. Test ergänzt, die Testdatei bestand mit diesen Zeilen. Keine vollständige Wiederholung für diesen Stand; siehe 10.7.4. |
| 10.7.2 | `python -m devtools.check full --workers 12`, ruff, mypy | 8.488 Tests bestanden, 1 übersprungen, 57.047 Anweisungen und 15.652 Verzweigungen zu 100 % abgedeckt. Derselbe Lasttest überschritt unter anderer Last seine Grenze (512 ms); allein wiederholt bestanden alle 5. |
| 10.7.2 | Browsersuite | 1.260 bestanden, 1 fehlgeschlagen, 234 übersprungen: Zeitkonflikt in einem bestehenden Test des Hilfefensters. Der Test ist mit 10.7.4 korrigiert, seine Datei bestand. Keine vollständige Wiederholung für diesen Stand; siehe 10.7.4. |
| 10.7.3 | `python -m devtools.check full --workers 12`, ruff, mypy | Erster Lauf: 8.519 Tests bestanden, aber eine Verzweigung nicht abgedeckt. Nach ergänztem Test bestanden: 8.520 Tests, 1 übersprungen, 57.225 Anweisungen und 15.708 Verzweigungen zu 100 % abgedeckt, 5 Lasttests. |
| 10.7.3 | Browsersuite | 1.266 bestanden, 1 fehlgeschlagen, 234 übersprungen: Windows meldete `ERR_NO_BUFFER_SPACE` beim Laden einer Datei. Die Testdatei bestand danach. Keine vollständige Wiederholung für diesen Stand; siehe 10.7.4. |
| 10.7.4 | `python -m devtools.check full --workers 12`, ruff, mypy | Bestanden: 8.537 Tests, 1 übersprungen, 57.439 Anweisungen und 15.774 Verzweigungen zu 100 % abgedeckt, 5 Lasttests. |
| 10.7.4 | Browsersuite | Bestanden: 1.270 bestanden, 234 übersprungen, JavaScript-Abdeckung 100 %, Exit-Code 0. Der Stand enthält 10.7.1 bis 10.7.3. |
| 10.7.5 | `python -m devtools.check full --workers 12`, ruff, mypy | Bestanden: 8.548 Tests, 1 übersprungen, 57.471 Anweisungen und 15.786 Verzweigungen zu 100 % abgedeckt, 5 Lasttests. Danach änderte sich nur eine Zeile in einem Browsertest. |
| 10.7.5 | Browsersuite | Erster Lauf: 10 fehlgeschlagen (neunmal ein zu ungenauer Suchtext in einem Test, einmal `ERR_NO_BUFFER_SPACE`). Nach der Korrektur vollständig wiederholt und bestanden: 1.273 bestanden, 234 übersprungen, JavaScript-Abdeckung 100 %, Exit-Code 0. |
| 10.7.6 | `python -m devtools.check full --workers 12`, ruff, mypy | Bestanden: 8.550 Tests, 1 übersprungen, 57.471 Anweisungen und 15.786 Verzweigungen zu 100 % abgedeckt, 5 Lasttests. Danach kamen nur diese Ergebniszeilen und Commit-Nummern hinzu, geprüft mit den Dokumenttests. |
| 10.7.6 | Browsersuite | Bestanden: 1.279 bestanden, 234 übersprungen, JavaScript-Abdeckung 100 %, Exit-Code 0. |
| Docker | Containerlauf unter Linux | **Nicht ausgeführt:** Auf dem Entwicklungsrechner ist kein Docker verfügbar. |

## Bekannte Grenzen

- Die Ansicht gilt je Rolle, nicht je Person. Mehrere Personen mit derselben Rolle teilen Darstellung, Navigation, Karten und gespeicherte Suchen.
- Anmeldeseite und Offline-Seite folgen immer dem Gerät, weil dort keine Anmeldung bekannt ist.
- Tippfehler verzeiht die Suche in Betreff, Absender, Zusammenfassung und Titeln, nicht im vollen Mailtext.
- Zeiträume zählen nach der eingestellten Zeitzone. Einträge ohne Datum fehlen, sobald ein Zeitraum gewählt ist.
- Der Rückweg aus der vereinfachten Ansicht braucht zwei Schritte: Link in der Navigation, dann Schaltfläche.
- Echte Konten bei Google, Microsoft und CalDAV-Anbietern wurden nicht verwendet.

## Daten und Rückkehr

Neu ist nur `state/web-personal-views.json`. Mails, Vorschläge und Schreibnachweise behalten ihr Format. Vor jeder Rückkehr die Verarbeitung anhalten und Programmstand, `config.yaml`, `state/` und die getrennt aufbewahrten Geheimnisse sichern.

| Bei einem Fehler in | Zurück auf | Wirkung |
| --- | --- | --- |
| Darstellung (AP 47) | 10.6.6 · `3f5183e3` | Standardansicht für alle; die Datei bleibt liegen und wird ignoriert |
| Navigation (AP 48) | 10.7.0 · `265f51b0` | Gruppierte Standardnavigation |
| Startseite (AP 46) | 10.7.1 · `f31d5b8a` | Startseite mit der Tageskarte |
| Suche (AP 51) | 10.7.2 · `885da668` | Frühere Wortsuche ohne Tippfehlertoleranz |
| Gespeicherte Suchen (AP 50) | 10.7.3 · `f406dc84` | Suche ohne Zeitraum; gespeicherte Suchen bleiben in der Datei |
| Vereinfachte Ansicht (AP 58) | 10.7.4 · `8858fea1` | Vollständige Ansicht mit der eigenen Anordnung |

Geprüft: 10.6.6 öffnete einen Bestand mit einer in 10.7.5 erzeugten Ansichtsdatei. Acht Seiten antworteten normal, Ansichtsdatei, Mails und Vorschläge blieben unverändert.
