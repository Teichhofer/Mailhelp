# Mailhelp 9.7.0 – Refactoring und Prüfnachweis

Lokale Umsetzung der [Planung 9.7](Planung-9.7.md) vom 12. Dezember 2026
auf Basis von 9.6.1 (`6d3f70a0`). Die vollständigen Prüfungen unten beziehen
sich auf 9.7.0. Das Release 9.7.1 vom 13. Dezember ergänzt die Versionsangaben,
den Betriebsnachweis, die Servervorlagen und die daraus erzeugte Hilfe.
Die Serverprüfungen stehen im [Betriebsnachweis](Betrieb.md).

## Struktur

| Prüfung | 9.6.1 | 9.7.0 |
| --- | ---: | ---: |
| Importe entgegen der Schichtrichtung | 13 | 0 |
| Verzögerte Importe | 13 | 5 |
| Funktionen über 80 Zeilen | 1 | 0 |
| Funktionen mit mehr als zehn Parametern | 6 | 0 |
| Gemessene Anwendungsskripte | 11 von 13 | 13 von 13 |
| Implementierungen der gemeinsamen Fensterabfrage für CalDAV und Outlook | 2 | 1 |

Die Messung mit `python -m devtools.code_metrics` umfasst ausschließlich
`src/mailhelp/`. Die Berichte [vorher](../quality-reports/refactoring-9.7-vorher.json)
und [nachher](../quality-reports/refactoring-9.7-nachher.json) enthalten
Funktionsgrößen und Importbeziehungen. Die Schichtrichtung prüft
`tests/unit/test_layers.py` unabhängig davon.

## Gezielte Prüfungen

- Auf der Basis scheiterten der bestehende Längentest für `create_initial`
  und der neue Vergleich der ausgelieferten Skripte mit der Browsermessung.
  Nach A bestanden die 36 Einrichtungstests einschließlich Größenprüfung und
  15 ausgewählte Browserfälle. OAuth und Demo-Statistik erreichten in diesem
  Lauf vollständige Blockabdeckung.
- Nach B bestanden 194 gezielte Tests zu Struktur, Mailabruf, Wiederaufnahme und Hilfe.
- Nach C1, C2 und C3 bestanden jeweils 418 Fälle der Matrix aus dem Plan,
  einschließlich der fünf Lasttests. Die Simulationen umfassen konkurrierende
  Web- und Telegram-Befehle, widerrufene Sitzungen und Neustarts nach unklarem Schreiben.
- Für D prüft `tests/external/test_calendar_search.py` die gemeinsame Fensterabfrage
  bei beiden Anbietern. `tests/services/test_mailbox_reload.py` prüft unter anderem
  den Wechsel von einer ausstehenden OAuth-Ordnerauswahl zum aktiven IMAP-Leser
  bei unveränderter Konto-ID. Alle zwölf Nachladetests bestanden.
- Der synthetische Bestand aus `tests/release/test_refactoring_tools.py`
  lieferte vor und nach dem Umbau dieselben fünf Klassifizierungen
  (ein gültiger Zustand, drei bewusst ungültige, eine nicht modellierte Datei).
  Der SHA-256-Wert blieb `dbea525638a4b709d8d24bdc45a6ba1d45225d214ef16715eacfee72eec11113`.

## Vollständige Windows-Prüfung und Linux-Stichprobe

Unter Windows 11 mit Python 3.12.10 bestand `python -m devtools.check full --workers 12`.
Das Werkzeug baute das Wheel und die Quelldistribution. Der parallele Teil
bestand mit 7.259 erfolgreichen Tests, einem plattformbedingten Überspringen
und 21 Warnungen zu Modulstarts, HTTPX und Pydantic. Anschließend bestanden
die fünf getrennt ausgeführten Lasttests. Die Abdeckung über `mailhelp`,
`inboxstride_auth`, `devtools` und `landing` erreichte jeweils 100 % für
Zeilen (47.120 von 47.120 Anweisungen) und Zweige (13.138 von 13.138).

Das gebaute Wheel enthielt alle Python-Module des Hauptpakets, die beiden
aktuellen Hilfebestände und 13 Anwendungsskripte. Sein SHA-256-Wert war
`7eb81499748b54879469cf695c0f5d07afe9e076b0020c6e9ad044278ca06582`.

Unter Linux lief das Wheel im lokalen Docker-Testimage `mailhelp-test:5.6.0`
mit Python 3.12.10 und separat bereitgestelltem ReportLab 4.4.10. Der Container
hatte keinen Netzwerkzugang. Beim Import aus dem frisch installierten Paket
wurde die Version 9.7.0 geprüft. Die Stichprobe umfasste 116 erfolgreiche Fälle.

- 88 Tests zu CLI-Start und Neustart, PDF-Originalen, Einladungen, fehlenden
  Mails, Kalenderfenstern, Nachladen und Dateirechten. Der unter Windows
  übersprungene Test `test_new_lock_files_are_private_even_with_a_permissive_umask`
  bestand hier.
- 28 Fälle aus `test_provider_safety_matrix.py` mit Prozessabbruch und zwei
  Neustarts. Die Auswahl `-k hard_kill_matrix` ließ die übrigen 111 Fälle
  dieser Datei aus. Die komplette Matrix lief unter Windows.

Ohne die Projektkonfiguration meldete pytest im Container die beiden
unbekannten Markierungen `e2e` und `process`. Die markierten Tests liefen mit.
Ein neues Produktionsimage wurde nicht gebaut.

## Browserprüfung

Nach den Python- und Containerprüfungen bestand
`python -m pytest ui_tests -n 6 --dist worksteal --no-cov` unter Windows.
Von 1.288 Varianten bestanden 1.054. Die 234 planmäßig übersprungenen
Varianten verteilen sich auf 214 Touch- und Wischfälle außerhalb der
Telefonansicht, 16 Wiederholungen geräteunabhängiger Abläufe, zwei
Laufzeitmessungen außerhalb der Referenzansicht und zwei Desktop-Tastenkürzel
auf Mobilansichten. Alle 13 Anwendungsskripte erreichten 100 % Blockabdeckung,
einschließlich `oauth.js` und `demo-analytics.js`.

Die Sprachprüfung erwartet pro Seite die gewählte Sprache. Die deutschen
und englischen Fälle umfassen die Postfacheinrichtung, die normale Webansicht,
Kunden- und Betreiberrechte, die Demo, Einladungen und den PDF-Download.
Die zwölf Varianten von `ui_tests/test_ui_release96.py` prüfen auf Desktop,
Mobilansicht und schmalem Bildschirm die Einladung mit ausdrücklicher
Bestätigung sowie den PDF-Bericht. Beim Download stimmen das PDF mit dem
gespeicherten Bericht und die eingebettete Mail und ihr Anhang bytegenau
mit ihren Originalen überein.

## Prüfumfang und Grenzen

Ruff bestand für `src`, `devtools`, `landing`, `tests`, `ui_tests` und
`.github/scripts`. Die Prüfung des gesamten Arbeitsverzeichnisses meldete
zusätzlich 31 Befunde in sechs unversionierten Skripten unter `.tmp/deploy96/`.
Diese lokalen Skripte blieben unverändert. mypy bestand für 482 Dateien.

Der erste vollständige Python-Lauf fand einen fehlenden Versionsvermerk,
eine als festes Bedienelement zitierte dynamische Trefferzahl und drei
überholte Einträge in der Liste der Telegram-Importeure. Außerdem fehlten
die Abdeckung der ausstehenden Ordnerauswahl und eines mehrzeiligen
Protokollrumpfs. Der Vertrag beschreibt jetzt nur die tatsächlich im
Postfach benötigten Argumente. Im zweiten Lauf behandelte die Prüfung der
Bedienungsanleitung das fett gesetzte Zahlenbeispiel als Bedienelement.
Das Beispiel steht nun in beiden Sprachen im Fließtext. Die Grenzwerte
und Coverage-Regeln blieben bestehen.

Die öffentlichen Bedienabläufe, Konfigurationen und Datenformate bleiben gleich.
Wer interne Python-Klassen direkt instanziiert, muss die geänderten Signaturen
beachten, insbesondere bei `ImapReader`, `HelpChat`, `DraftService` und
`ReviewService`. Alle Tests verwenden synthetische Daten und simulierte Anbieter.
Eine Prüfung gegen produktive Postfächer oder einen laufenden Server gehört
nicht zu dieser lokalen Abnahme.

## Rückkehr

Die gespeicherten Zustände und das Konfigurationsformat bleiben kompatibel.
Vor einer Rückkehr die Verarbeitung geordnet stoppen und den aktuellen Datenbestand
einschließlich der Quittungen sichern. Die vorherige Programmversion mit diesem
Stand starten. Offene Schreibvorgänge zuerst anhand ihrer Schlüssel abgleichen.
