# Mailhelp 10.6 – Kalender und intelligente Zeitplanung

Stand 25. Dezember 2026 · [Versionsplan](Planung-10.6.md) · [Bedienung](Bedienung.md#kalender) · [Gesamtplan](Planung-bis-11.0.md)

Die Reihe baut auf 10.5.6 auf. Die Abnahme verwendet synthetische Mails und simulierte Kalender. Die Ergebnisse gelten für den lokalen Quellstand; ein Produktivbetrieb ist damit nicht belegt. Nichts davon ist gepusht, veröffentlicht oder ausgeliefert.

## Ausgangslage

Vor 10.6 zeigte Mailhelp die nächsten sieben Tage aus dem eigenen Bestand und zu einem Vorschlag den betroffenen Kalendertag. Eine beliebige Woche, einen Monat oder die Mails zu einem Termin musste man an anderer Stelle suchen.

## Arbeitspakete

| Paket | Stand und Commit | Abnahme und Grenze |
| --- | --- | --- |
| [42a](Planung-10.6.md#ap-42) | 10.6.0 · `07151c85` | [Zeiträume](../tests/review/test_calendar_period_106.py): K01–K04. ISO-KW 53/2026 vom 28.12.2026 bis 03.01.2027, Monate mit 28, 35 und 42 Tagen, der 29.02.2028, Tage mit 23 und 25 Stunden mit zwei unterscheidbaren Zeitpunkten um 02:30, mehrtägige Einträge einmal gezählt. |
| [42b](Planung-10.6.md#ap-42) | 10.6.1 · `26272e16` | [Adapter](../tests/external/test_calendar_windows_106.py) und [Quellen](../tests/review/test_calendar_sources_106.py): K05–K07. 51 Einträge auf zwei Seiten, Fehler auf Seite zwei, wiederholtes Seitentoken, verschobene Einzelinstanz bei Google, Outlook und CalDAV, nicht auflösbare Serie. Ein Kalender mit Zeitüberschreitung lässt den anderen lesbar; zwei Profile mit demselben Kalender ergeben einen Abruf. |
| [42c](Planung-10.6.md#ap-42) | 10.6.2 · `47f0ccaa` | [Zusammenführung](../tests/review/test_calendar_merge_106.py), [Wochenseite](../tests/web/test_calendar_week_106.py), [Browser](../ui_tests/test_ui_calendar_106.py): alle Zeilen der Statustabelle, Filter, ungültige Adressen (422 ohne Abruf), Belegtzeiten ohne Einzelheiten, Sitzungsende und Zielwechsel während des Abrufs. |
| [42d](Planung-10.6.md#ap-42) | 10.6.3 · `e6345771` | [Monatsseite](../tests/web/test_calendar_month_106.py), [Browser](../ui_tests/test_ui_calendar_106.py): Tabelle und Tagesliste nennen für jeden Tag gleich viele Einträge aus einem Abruf, 31. Januar wird zum letzten Tag im Februar, Tastaturweg über „3 weitere“, Zurück im Browser, Handy ohne Tabelle. Dabei gefunden und behoben: Die Kästchen der Kalenderauswahl quetschten die Namen auf mehrere Zeilen; der Test schlug vor der Korrektur fehl. |
| [45a](Planung-10.6.md#ap-45) | 10.6.4 · `aaafeef7` | [Zuordnung](../tests/review/test_event_context_106.py): V01–V05. Gleicher Titel, gleiche ID in zwei Konten, verlegtes Serienvorkommen mit unveränderter Folgewoche, neuere und ältere Einladung, fremder Absender mit gleicher Kennung, gesperrter Anhang, eine Mail über Vorgang und Einladung. |
| [45b](Planung-10.6.md#ap-45) | 10.6.5 · `82886999` | [Terminseite](../tests/web/test_event_context_site_106.py), [Browser](../ui_tests/test_ui_event_context_106.py): Weg Termin → Mail → Termin → Kalender, Quellenwahl ohne dauerhafte Änderung, entzogene Unterlage, V06 mit Ablauf, Neustart, fremder Sitzung und fremder Rücksprungadresse, verschobener, gelöschter, privat gewordener und nicht erreichbarer Eintrag. |
| Gemeinsam | 10.6.6 | [Integrationstest](../tests/services/test_joint_acceptance_106.py) und [Browserweg](../ui_tests/test_ui_acceptance_106.py), siehe unten. |

## Gemeinsame Abnahme (10.6.6)

Der Bestand enthält Mails aus zwei Postfächern, zwei Kalender, einen privaten Fremdtermin, zwei Sitzungen mit gleichem Namen und einen offenen Änderungsvorschlag.

| Schritt | Ergebnis |
| --- | --- |
| Siebentageblick `/woche` | 0 Kalenderabrufe |
| Monat → Woche → Vorbereitung → neueste Mail → Termin → Kalender | Datum, Auswahl und Tag bleiben gleich; der Tag erhält den Fokus. Je Seitenaufruf ein Abruf je gewähltem Kalender |
| Kalender B fällt aus und kehrt zurück | Die Termine von A bleiben lesbar, der Hinweis verschwindet nach dem nächsten Laden |
| Unterlage entziehen | Direkter Download 404, auf der Terminseite verschwunden |
| Neustart | Alte Terminlinks führen zur neutralen Antwort, der neu geöffnete Termin zeigt denselben Bestand |
| Schreibaufrufe und Modellaufrufe | 0. Der gespeicherte Bestand ist nach dem Weg bytegleich (Sitzungsdaten ausgenommen) |

Der Browserweg läuft auf Desktop, 390 und 320 Pixel als Betreiber auf Deutsch und als Kunde auf Englisch, einschließlich eines Kalenderausfalls auf der Terminseite.

**Leistung.** Synthetischer Bestand mit 100 offenen Vorschlägen, simulierte Kalender ohne Netzwerkzeit, Entwicklungsrechner unter Windows. Angegeben sind Erstaufruf und Median der Wiederholungen. Die Werte sind eine Momentaufnahme neben anderer Last, keine zugesicherte Grenze.

| Seite | 10.5.6 | 10.6.5 | Gelesene lokale Dateien |
| --- | --- | --- | --- |
| Siebentageblick | 23 ms · 7 ms | 19 ms · 9 ms | – |
| Kalendertag eines Vorschlags | 4 ms · 4 ms | 3 ms · 4 ms | – |
| Monat, 42 Tage, 3 Kalender, 1.000 Einträge | – | 164 ms · 190 ms (521 KB) | 100 Vorschläge |
| Woche aus demselben Bestand | – | 41 ms · 47 ms (121 KB) | 26 Vorschläge |
| Terminvorbereitung | – | 8 ms · 10 ms | – |

Je Kalender und Aufruf gibt es einen Fensterabruf. Im Raster werden weder Mails noch Anhänge gelesen; der Integrationstest prüft das.

**Upgrade und Rückkehr.** Ein mit dem Code von 10.5.6 erzeugter Bestand mit offener Verschiebung, ungeklärtem Schreibvorgang, Vorgang und gesperrtem Anhang wurde mit 10.6.5 geöffnet, durchlaufen und nach einem Neustart erneut durchlaufen. Der gesperrte Anhang blieb gesperrt, die offene Verschiebung und die ausstehende Prüfung waren sichtbar, es gab keinen Schreibaufruf. Die Seiten änderten keine Datei. Beim ersten Start änderten sich acht Dateien; dieselben ändert auch ein Start mit 10.5.6. Danach las 10.5.6 den Bestand mit denselben Zuständen, Vorschlagsversionen und Vorgängen.

## Prüfungen

Windows mit Python 3.12.10 am 25. Dezember 2026. Jeder Stand wurde in einem getrennten Arbeitsverzeichnis geprüft und genau so committet; bei 10.6.6 kamen danach nur diese Ergebniszeilen hinzu, geprüft mit den Dokumenttests.

| Stand | Prüfung | Ergebnis |
| --- | --- | --- |
| 10.6.0 | `python -m devtools.check full --workers 12`, ruff, mypy | Bestanden: 8.330 Tests, 1 übersprungen, 55.597 Anweisungen und 15.336 Verzweigungen zu 100 % abgedeckt, 5 Lasttests. |
| 10.6.1 | wie oben | Bestanden: 8.367 Tests, 1 übersprungen, 55.819 Anweisungen und 15.400 Verzweigungen zu 100 % abgedeckt, 5 Lasttests. |
| 10.6.0, 10.6.1 | Browsersuite | Nicht ausgeführt. Beide Teile ändern keine Seite; die Suite lief mit 10.6.2. |
| 10.6.2 | `python -m devtools.check full --workers 12`, ruff, mypy | Erster Lauf: 8.411 bestanden, 2 fehlgeschlagen (Schriftgrößen ohne Design-Token, Seite fehlte im Verzeichnis). Nach der Korrektur bestanden: 8.413 Tests, 1 übersprungen, 56.123 Anweisungen und 15.476 Verzweigungen zu 100 % abgedeckt, 5 Lasttests. |
| 10.6.2 | Browsersuite | Bestanden: 1.216 bestanden, 234 übersprungen, JavaScript-Abdeckung 100 %, Exit-Code 0. |
| 10.6.3 | `python -m devtools.check full --workers 12`, ruff, mypy | Erster Lauf: 8.420 bestanden, 2 fehlgeschlagen (Bedienelement in der Anleitung, Reihenfolge einer Stilregel). Nach der Korrektur bestanden: 8.422 Tests, 1 übersprungen, 56.163 Anweisungen und 15.484 Verzweigungen zu 100 % abgedeckt. Von den 5 Lasttests überschritt dabei einer seine Grenze (Median 541 statt höchstens 500 ms). Im abwechselnden Vergleich über je drei Läufe lag 10.6.3 bei 428 bis 467 ms und 10.5.6 bei 450 bis 477 ms, also ohne messbaren Unterschied; die Wiederholung der 5 Lasttests bestand. |
| 10.6.3 | Browsersuite | Bestanden: 1.225 bestanden, 234 übersprungen, JavaScript-Abdeckung 100 %, Exit-Code 0. |
| 10.6.4 | `python -m devtools.check full --workers 12`, ruff, mypy | Erster Lauf: dieselben 2 Fehler wie 10.6.3. Nach der Korrektur bestanden: 8.434 Tests, 1 übersprungen, 56.451 Anweisungen und 15.558 Verzweigungen zu 100 % abgedeckt, 5 Lasttests. |
| 10.6.4 | Browsersuite | Nach der Korrektur einmal 1 Fehler in einem bestehenden Wischtest: Windows meldete `ERR_NO_BUFFER_SPACE` beim Laden einer Datei. Vollständige Wiederholung bestanden: 1.225 bestanden, 234 übersprungen, Exit-Code 0. |
| 10.6.5 | `python -m devtools.check full --workers 12`, ruff, mypy | Erster Lauf: 8.443 bestanden, 4 fehlgeschlagen (die beiden Fehler aus 10.6.3, gemeinsame Testhilfen am falschen Ort, neuer Hilfeabschnitt verdrängte einen anderen Treffer). Nach der Korrektur bestanden: 8.447 Tests, 1 übersprungen, 56.693 Anweisungen und 15.600 Verzweigungen zu 100 % abgedeckt, 5 Lasttests. |
| 10.6.5 | Browsersuite | Bestanden: 1.231 bestanden, 234 übersprungen, JavaScript-Abdeckung 100 %, Exit-Code 0. |
| 10.6.6 | `python -m devtools.check full --workers 12`, ruff, mypy | Bestanden: 8.452 Tests, 1 übersprungen, 56.693 Anweisungen und 15.600 Verzweigungen zu 100 % abgedeckt, 5 Lasttests. |
| 10.6.6 | Browsersuite | Bestanden: 1.237 bestanden, 234 übersprungen, JavaScript-Abdeckung 100 %, Exit-Code 0. |
| Linux | Kalendertests aller Teile und angrenzende Regressionen, Ubuntu unter WSL 2, Python 3.12.3 | 207 bestanden. |
| Docker | Containerlauf unter Linux | **Nicht ausgeführt:** Auf dem Entwicklungsrechner ist kein Docker verfügbar. Die vollständige Suite lief nur unter Windows. |

## Bekannte Grenzen

- Echte Konten bei Google, Microsoft und CalDAV-Anbietern wurden nicht verwendet. Serien, Zeitzonen und Rechte sind mit nachgestellten Antworten geprüft.
- Löst ein CalDAV-Server Serien nicht auf, nennt die Seite den Kalender „nicht vollständig gelesen“. Mailhelp berechnet Wiederholungen nicht selbst. Ein verlegtes Serienvorkommen außerhalb seiner bisherigen Woche lässt sich dort nicht einzeln nachlesen; die Terminseite bietet dann nur eine neue Prüfung an.
- Fehlt zu einem Vorschlag der Schreibbeleg, etwa nach der Aufbewahrungsfrist, gilt die Bindung an Zielprofil, Anbieter und Kalender. Ein Kontowechsel ist dann nicht mehr nachweisbar.
- Links zur Terminvorbereitung gelten zwei Stunden, nur in der eigenen Anmeldung und nicht über einen Neustart oder ein Neuladen der Verbindungen hinweg.
- „Was hat sich geändert?“ kennt nur Änderungen, die Mailhelp gespeichert hat, und bei Serien den ursprünglichen Beginn. Änderungen, die direkt im Kalender vorgenommen wurden, erscheinen als Abweichung oder gar nicht.
- Unterlagen sind Anhänge gespeicherter Mails. Ein Dokumentenarchiv folgt mit [10.8](Planung-10.8.md).

## Daten und Rückkehr

- **Vor jeder Rückkehr:** Verarbeitung anhalten und Programmstand, `config.yaml`, `state/` und die getrennt aufbewahrten Geheimnisse sichern.
- **10.6.0 bis 10.6.6:** Kein neuer Bestand und keine Änderung am Datenformat. Terminlinks liegen nur im Arbeitsspeicher.
- Bei einem Fehler in der Terminvorbereitung ist 10.6.3 der Rückkehrpunkt, bei einem Fehler in den Kalenderquellen 10.5.6 (`58f4bc8f`). Unklare externe Aktionen vor der Wiederaufnahme gesondert abgleichen.
