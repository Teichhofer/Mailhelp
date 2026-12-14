# Mailhelp 9.8 – Tests überarbeiten und beschleunigen

Lokale Umsetzung der [Planung 9.8](Planung-9.8.md) vom 14. Dezember 2026 auf Basis
von 9.7.1 (`94a96c5d`). Die Arbeitspakete wurden einzeln als 9.8.0 bis 9.8.5
committet. Alle Prüfungen liefen lokal unter Windows 11 (12 Threads, Python 3.12.10)
und das Mutationsaudit in WSL 2 Ubuntu. Es gab keinen Push; Windows- und Linux-CI,
der Linux-Browserjob und der wöchentliche Mutationsworkflow liefen deshalb nicht.
Der Plan umfasst keine Serveränderung.

## Laufzeit

Gemessen wurde mit `python -m devtools.timing run`: beide Abnahmebefehle nacheinander,
reale Zeit einschließlich Paketbau, Lasttests, Sammlung und Aufräumen.
Die Berichte stehen in [tests-9.8-vorher.json](../quality-reports/tests-9.8-vorher.json)
und [tests-9.8-nachher.json](../quality-reports/tests-9.8-nachher.json).

| Messung | Vorher (9.7.1) | Nachher (9.8) | Einsparung |
| --- | ---: | ---: | ---: |
| Median vollständiger Läufe | 1.321,29 s (2 Läufe) | 1.043,73 s (2 Läufe) | 21,0 % |
| davon Python | 730,68 s | 429,58 s | |
| davon Browser | 590,61 s | 614,15 s | |
| Gegenprobe: Median aller Läufe unter gleichen Bedingungen | 1.332,09 s (3 Läufe, alle gescheitert) | 1.074,72 s (5 Läufe, 3 gescheitert Läufe) | 19,3 % |

Die Einsparung ist `100 × (1 − Median nachher / Median vorher)`. Die beiden
vollständigen Vorher-Läufe entstanden zu Beginn unter einem anderen Sandbox-Benutzer.
Die Wiederholung unter gleichen Bedingungen scheiterte in allen drei Läufen: an
dem in 9.8.0 behobenen Windows-Fehler beim Ersetzen von Dateien im Anmeldedienst,
an dem in den Export kopierten Messwerkzeug ohne seine Tests (Abdeckung 99,75 %)
und je einmal an Browserfehlern. Nach dem Python-Fehler bricht `devtools.check` ab;
den Vorher-Zeiten der Gegenprobe fehlen deshalb die Lasttests (nachher 41 bis 52 s).
Beide Vergleiche führen zum selben Ergebnis.

**Das Ziel von 50 % ist verfehlt.** Gemessene Ursachen:

- Die Python-Phase sank um rund 40 %. Ihr größter Posten waren die Neustartprozesse
  der Abbruchmatrizen; jeder lud unter Coverage `pypdf` mit großen Schrifttabellen.
  Sie starten jetzt in 1,9 bis 2,1 s statt 9,6 bis 10,8 s.
- Die Browserphase blieb gleich (vorher 579 bis 648 s, nachher 607 bis 627 s) und macht
  jetzt mehr als die Hälfte der Gesamtzeit aus. Selbst eine Python-Phase von null
  Sekunden ergäbe höchstens rund 54 %. Die in der Diagnose gefundenen Posten
  Serverstopp (etwa 44 s) und feste Wartezeiten (etwa 20 s) wurden beseitigt, ohne dass
  die Gesamtzeit messbar sank. Eine Ursache dafür wurde nicht gemessen. Die größten
  verbleibenden Kosten sind Screenshots (271 Worker-Sekunden) und Barrierefreiheits-
  prüfungen (211 Worker-Sekunden).
- Testqualität hatte Vorrang: Keine Variante entfiel, und 9.8 fügt Tests hinzu
  (Python 7.361 statt 7.265, Browser 1.293 statt 1.288 Varianten).

## Effekte je Schritt

| Schritt | Änderung | Gemessener Effekt |
| --- | --- | --- |
| C1 | `pypdf` lädt erst bei Bedarf | Neustartprozess unter Coverage 1,9 bis 2,1 s statt 9,6 bis 10,8 s; Python-Testzeit 357 s statt rund 700 s im Prüflauf von 9.8.2 |
| C2 | Warten auf Ereignis, Zustand oder Browseruhr statt fester Zeiten | In der Gesamtzeit nicht messbar; Gestendauern und Latenzen bleiben real |
| C3 | Testserver prüft sein Ende alle 20 ms statt alle 500 ms | In der Gesamtzeit nicht messbar |
| C4 | Keine Änderung der Parallelisierung | Siehe unten |
| C5 | Gezielte Testgruppen `tdd mailbox|commands|drafts` und einzelne Browserdateien | Schnelle Rückmeldung, nicht Teil der Abnahmezeit |

C4 blieb ohne Änderung. Die Diagnose zeigte bei der Browserprüfung höchstens 22 s
ungleiches Ende der sechs Worker; in der Python-Phase dominierten die Neustartprozesse,
die C1 verkürzte. Eine andere Verteilung hätte die Containergruppe und die getrennten
Lasttests berührt, ohne einen gemessenen Gewinn in Aussicht zu stellen.

## Änderungen an der Fallauswahl

- Keine Test- oder Gerätevariante entfiel, keine Grenze wurde gelockert, es gibt keine
  neuen Coverage-Ausnahmen oder pauschalen Skips.
- Neu: Regressionstests für B1 bis B3, die auf 9.7.1 scheiterten (15 Python- und
  6 Browserfälle), Kombinationen aus D, 39 Fälle aus dem Mutationsaudit und je ein
  Regressionstest für die drei Fehler, die während der Messung auftraten.
- Das Mutationsaudit wählt 21 bestehende Testdateien zusätzlich aus, der mutierte
  Bereich ist unverändert.

## Korrekturen mit Regressionstest

Jede Korrektur hat einen Test, der vor ihr scheiterte und danach besteht.

| Version | Fehler | Korrektur |
| --- | --- | --- |
| 9.8.0 | Anmeldedienst: `os.replace` scheiterte unter Windows an kurz gesperrten Dateien (`[WinError 5]`) | Begrenzte Wiederholung wie im Mailhelp-Speicher |
| 9.8.1 | B1: Ungültige oder fehlende IMAP-Suchantwort konnte einen zweiten Entwurf erzeugen oder fälschlich `saved` melden | Nur `OK` mit genau einer leeren Zeile gilt als Abwesenheit |
| 9.8.1 | B2: Verspätete Hilfschat-Antworten stellten den Entwurf nach der Abmeldung wieder her | Abmeldung bricht Anfragen ab und verwirft Zeitgeber |
| 9.8.1 | B3: Eine verschwundene Mail beendete die PDF-Suche im Ordner | Nur diese UID wird übersprungen, mit Warnung |
| 9.8.2 | HTTPS-Testserver wies parallele Anfragen ab; OAuth-Browsertests scheiterten zufällig | Warteschlange mit 128 statt 5 Plätzen |
| 9.8.5 | Browsertestserver: geprüfter Port wurde vor dem Binden von einem anderen Socket belegt (`WinError 10048`) | Neuer Port statt Abbruch; nur die Portwahl wird wiederholt |
| 9.8.5 | Befehlsquittung: Ersetzen scheiterte, wenn der andere Kanal sie länger als 35 ms las | Dieselbe Wiederholung wie der Zustandsspeicher (acht Versuche, etwa 1,3 s) |

Die Schutzregeln für externe Schreibaktionen gelten unverändert. Kein Test kontaktiert
einen produktiven Anbieter.

## Mutationsaudit

Der [Mutationsbericht](../quality-reports/mutation-9.8.json) enthält alle Läufe und
die Einstufung jedes Überlebenden. Auf 9.7.1 scheiterte das Audit mit 66,53 %,
auf 9.8.3 mit 68,02 %. Mit 9.8.4 erreicht es 96,39 % (Freigabe und Abgleich 100 %,
Speicherung 95,06 %, Domain 96,14 %). Von 63 Überlebenden sind 24 begründet
gleichwertig und 39 offen, davon 30 in nicht priorisierten Helfern. Ein Lauf dauert
rund 250 s statt 156 s. mutmut ordnet Tests nicht deterministisch zu; zwei Läufe
desselben Stands ergaben 95,99 % und 96,45 %.

## Abnahme

Der Abnahmelauf `nachher5` auf dem Stand von 9.8.5 bestand vollständig:

- `python -m devtools.check full --workers 12` baute Wheel und Quelldistribution von
  9.8.5. 7.355 Tests bestanden, einer wurde plattformbedingt übersprungen. Die
  Abdeckung über `mailhelp`, `inboxstride_auth`, `devtools` und `landing` erreichte
  100 % für Zeilen (47.249 Anweisungen) und Zweige (13.178). Die fünf getrennt
  ausgeführten Lasttests bestanden.
- `python -m pytest ui_tests -n 6 --dist worksteal --no-cov`: 1.059 Varianten
  bestanden, 234 gerätebedingt übersprungen. Alle 13 Anwendungsskripte erreichten
  100 % Blockabdeckung.
- Ruff für `src`, `devtools`, `landing`, `tests`, `ui_tests` und `.github/scripts`
  sowie mypy für 483 Dateien bestanden.
- Das Mutationsaudit bestand separat (siehe oben).

Von fünf Nachher-Messläufen waren nur zwei fehlerfrei. Gescheitert sind ein Lasttest
mit 524 ms statt höchstens 500 ms (9.8.3), der inzwischen behobene Portkonflikt (9.8.3)
und auf 9.8.5 ein Lasttest, in dem einer von fünf Browsern 2.008 ms statt höchstens
1.000 ms wartete, zusammen mit `net::ERR_NO_BUFFER_SPACE` im Browser. Zehn
Wiederholungen der Lasttests zeigten kein einziges Wiederholen beim Ersetzen einer
Datei; die neue Quittungswiederholung war also nicht beteiligt. Der Ergebnistest liegt
auf 9.7.1 und 9.8.5 gleich (Median je 408 ms bei zehn abwechselnden Einzelläufen),
scheiterte aber in drei von zehn Läufen nach den übrigen Lasttests knapp (506 bis
526 ms). Keine Grenze wurde gelockert; die Einzelheiten stehen im
[Nachher-Bericht](../quality-reports/tests-9.8-nachher.json).

## Verbleibende Risiken

- `net::ERR_NO_BUFFER_SPACE`: Windows meldete in je einem Browserlauf auf 9.7.1 und
  9.8.2 erschöpfte Socketpuffer. Der Fall bestand jeweils einzeln. Es gibt keine
  automatische Wiederholung.
- Der Lasttest `test_an_action_shows_its_result_within_half_a_second_with_two_thousand_mails`
  liegt nahe an seiner Grenze von 500 ms: gemessen 336 bis 526 ms, überschritten auf
  9.7.1 (506 ms), 9.8.3 (524 ms) und in drei von zehn Wiederholungen auf 9.8.5. Einzeln
  ausgeführt sind beide Stände gleich schnell. Die Grenze bleibt unverändert.
- `test_five_browsers_begin_their_actions_within_one_second_under_load` scheiterte
  einmal mit einem Ausreißer von 2.008 ms; in 17 weiteren Läufen bestand er.
- Ein Demo-Browsertest meldete auf 9.7.1 einmal eine fehlende Ressource (404); auf 9.8
  trat das nicht auf.
- `read_file` für Befehlsquittungen wiederholt das Lesen weiterhin nur 35 ms lang. Ein
  Fehlschlag dort wurde nicht beobachtet.
- 39 Mutanten bleiben offen (siehe oben). mutmut kann bei identischem Stand um etwa
  einen halben Prozentpunkt schwanken.
- Windows- und Linux-CI, der Linux-Browserjob, der Containerneustart der CI und der
  Mutationsworkflow liefen nicht, weil nichts gepusht wurde.

## Rückkehr

Die gespeicherten Zustände, Konfigurationen und Datenformate bleiben kompatibel.
Anwendungsänderungen sind B1 bis B3, die Wiederholungen beim Ersetzen von Dateien im
Anmeldedienst und bei Befehlsquittungen, der späte Import von `pypdf` und der direkte
Zugriff auf `target_profile`. Alle übrigen Änderungen betreffen Tests, Testdaten
und Messwerkzeuge. Bei flackernden Ergebnissen, verlorener Isolation, zusätzlichem
Schreibaufruf oder schlechterer Abdeckung den betroffenen Commit zurücknehmen und den
letzten zuverlässigen Lauf wiederholen; Regressionstests und Fehlerkorrekturen bleiben
erhalten. Für eine Rückkehr der Anwendung auf 9.7.1 die Verarbeitung geordnet
stoppen, den Datenbestand mit Quittungen sichern, 9.7.1 starten und offene
Schreibvorgänge zuerst anhand ihrer Schlüssel abgleichen.
