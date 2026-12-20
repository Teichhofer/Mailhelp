# Mailhelp 9.13 – Kosten und Geschwindigkeit

Lokaler Stand vom 20. Dezember 2026 auf Basis von 9.12.4 (`da6ad3cf`). Die vier Pakete aus der
[Planung](Planung-9.13.md) sind getrennt versioniert. Die gemeinsame Abnahme erfolgt auf 9.13.4.
Die Messung verwendet synthetische Nachrichten und einen simulierten Anbieter. Es gab für 9.13
keinen Zugriff auf Produktivdaten, keinen Push und kein Deployment.

## Funktionen und Nachweise

| Paket und Commit | Ausgangslage und Änderung | Test und Grenze |
| --- | --- | --- |
| AP 47 · 9.13.0 · `780a3d43` | Die bisherigen Filter für Verteiler und automatische Mails erfassten auch Rundbriefe. „Eindeutige Newsletter“ verlangt List-ID, Abmeldemöglichkeit und Massenversand gemeinsam, ohne widersprechendes Auto-Submitted. | `test_strict_newsletter_trial_activation_and_exceptions` prüft Probelauf, Konflikt, Aktivierung, VIP, Ausnahme und Abschalten. Header allein garantieren keine Irrelevanz. |
| AP 48 · 9.13.1 · `dda50378` | Die Duplikatprüfung überspringt eindeutige Dubletten. Bei mehrdeutiger Identität wurde jeder Schritt wiederholt. Jetzt können Relevanz, Zusammenfassung, Aktionsentscheidung, Aufgaben- und Terminextraktion das unveränderte validierte Ergebnis referenzieren. | `test_reuse_identity_retention_and_permissions` und `test_repair_explicit_round_and_changed_attachment` prüfen Änderungen, Löschung, beschädigte Quellen, Rechte, Neuanalyse und Anhänge. Bis zu 4096 Verweise pro Worker im Arbeitsspeicher. |
| AP 50 · 9.13.2 · `a6720fb9` | „Verbrauch“ zeigte bisher nur vergangene Werte. Die Monatsprognose ergänzt eine Spanne und Hinweise auf Datenlücken und Bewertungswechsel. | `test_forecast_december_includes_zero_days_and_only_operator_sees_costs` prüft die Rechnung und Rollen. Keine Prognose ohne bewerteten Vortag im Monat. |
| AP 53 · 9.13.3 · `6b98e1a0` | Die Statusseite fasste Postfächer zusammen. Sie zeigt jetzt je Postfach den letzten gespeicherten Lauf mit Startzeit, Kurzkennung, Warteschlange, Verarbeitung, Entscheidungen und Fehlern. | `test_status_counts_once_per_run_after_restart` prüft zwei Postfächer, erneutes Lesen, Wartezustände und Fehler. Gefunden zählt den erfassten Stapel. Der Dienststatus bezieht sich auf den gemeinsamen Prozess. |

Die Newsletterregel ist zunächst aus. Bei der ersten Aktivierung startet ein Probelauf, bei dem die
normale Verarbeitung weiter entscheidet. Vor dem zweiten Einschalten die Zahl relevanter oder unklarer
Treffer prüfen und wichtige Absender ausnehmen. Die Trefferstatistik wird über Probeläufe hinweg geführt.

Die Wiederverwendung ist an die Instanz des verarbeitenden Dienstes, das Postfach und den Ordner,
die vollständige Rohmail, die effektiven Schritteingaben einschließlich mitgeliefertem Kontext,
Konfiguration, Regeln, Modellrouten, Parameter, Prompt und Schema gebunden. Der Index enthält keine
Mailtexte. Bei jedem Treffer wird das gespeicherte Ergebnis erneut aus dem Ursprungszustand gelesen
und gegen seine Prüfsumme geprüft. Bei fehlenden Rohdaten oder ausgelassenen großen Anhängen bleibt
der Index ungenutzt. Externe Schreibvorgänge und Bestätigungen sind von der Wiederverwendung ausgeschlossen.

## Gemeinsame Messung

`python -m pytest tests/services/test_month_913.py -s --no-cov` verarbeitet 30 Nachrichten im
synthetischen November. Zehn erfüllen die aktive Newsletterregel. Zwanzig Nachrichten desselben
Absenders sind relevant und benötigen jeweils drei Analyseschritte. Die zweite Runde verwendet andere
IMAP-UIDs und erneut dieselben Inhalte ohne eindeutige Message-ID. Dadurch greift die vorgelagerte
Duplikatprüfung dem Test der Wiederverwendung nicht vor. Jeder Anbieteraufruf kostet im Test einen Punkt.

| Durchgang | Aufrufe | Neue Punkte | Wiederverwendete Schritte | Newsletter gefiltert | Fehlfilterungen | Zeit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Erster Abruf | 60 | 60 | 0 | 10 | 0 | 3,283 s |
| Wiederholung | 0 | 0 | 60 | 10 | 0 | 3,144 s |

Einzelmessung unter Windows mit lokalem Testanbieter ohne Netzlaufzeit. Daraus lässt sich keine
Produktivlaufzeit ableiten. Die Prüfung vergleicht die Aufrufkennungen je Mail und liest nach einem
unterbrochenen erneuten Abruf den gespeicherten Zustand und das Journal neu. Bei Wiederaufnahme
bereits abgeschlossener UIDs bleiben die ursprünglichen Kennungen und die Summe von 60 Punkten erhalten.
Ein neu gestarteter Worker baut den flüchtigen Index für neue UIDs wieder auf.

## Referenzrechnung

Am 3. Dezember sind 20, 0 und 5 Punkte erfasst. Der Istwert von 25 Punkten plus 28 verbleibende Tage
mal 10 Punkte Tagesmittel ergibt 305 Punkte. Minimum und Maximum der zwei vergangenen Tage liefern
25 bis 585 Punkte. Die Spanne beschreibt einfache Szenarien. Der laufende Tag zählt nur mit dem
bisherigen Verbrauch. Im Kundenmodus sieht ausschließlich der Betreiber zusätzlich die bekannten
Anbieterkosten von 0,0300 USD und die Prognose von 0,3100 USD. Wartungsaufrufe bleiben außen vor.

## Rückkehr

Für AP 47 kann die Regel unter den Kopfzeilenfiltern ausgeschaltet werden. Ein Dienstneustart leert
den flüchtigen Index von AP 48. AP 50 und 53 lesen vorhandene Daten. Für die vollständige Rückkehr
den Dienst stoppen, den aktuellen Zustand separat sichern und 9.12.4 mit dem dazugehörigen Stand
von vor dem Update in einer getrennten Umgebung prüfen. Insbesondere die neue Newsletter-Einstellung
ist dem alten strikten Datenmodell unbekannt. Neuere Journalbuchungen und externe Schreibresultate
vor einer Wiederaufnahme abgleichen, damit keine Freigabe oder Buchung doppelt ausgeführt wird.

## Prüfergebnisse auf 9.13.4

Die Gesamtprüfung erfolgte gemeinsam für alle vier Pakete. Zwischenstände wurden gezielt geprüft.
Die ersten Läufe zeigten veraltete Referenzausgaben, eine veraltete Erwartung zur Filterkonfiguration,
einen unerlaubten Import zwischen Testmodulen und einen Wortumbruch auf großen Bildschirmen.
Nach der Verkürzung auf „Warten auf dich“ prüft `test_detail_and_status_pages` den Zähler je Postfach
und die Gesamtsumme getrennt. `test_core_pages_on_wide_screens` deckt den Umbruch ab.

| Lokale Prüfung | Ergebnis |
| --- | --- |
| `python -m devtools.check full --workers 12` | Paketbau erfolgreich, 8.031 bestanden, 1 übersprungen, 22 Warnungen. 52.007 Anweisungen und 14.392 Zweige vollständig abgedeckt. Anschließend 5 Lasttests bestanden. |
| `python -m pytest ui_tests -n 6 --dist worksteal --no-cov` | Separater Lauf erfolgreich, 1.144 bestanden, 234 übersprungen. 100 % Blockabdeckung der geprüften JavaScript-Dateien. |
| `python -m ruff check` und `python -m mypy` | Beide erfolgreich. |

Im Arbeitsverzeichnis lagen zusätzlich Änderungen zum Betrieb von 9.12.4 vor. Die lokalen Prüfungen
einschließlich Paketbau nutzten diesen Dokumentationsstand. Der 9.13-Commit enthält nur die zugehörigen
Versionszeilen in den Hilfemanifesten. Vor einer Veröffentlichung Pakete aus dem gewünschten Git-Stand bauen.
