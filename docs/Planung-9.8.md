# Mailhelp 9.8 – Tests überarbeiten und beschleunigen

**Plan vom 14. Dezember 2026 · Basis 9.7.1 (`94a96c5d`) · Umsetzung je Arbeitspaket ab 9.8.0**

Stand der Umsetzung: A in 9.8.0, B in 9.8.1, C in 9.8.2, D in 9.8.3, E in 9.8.4, F in 9.8.5.
Ergebnis im [Release-Bericht](Release-9.8.md): 21,0 % kürzere Abnahme, das Laufzeitziel ist verfehlt.

Zuerst zwei reproduzierte Fehler absichern und beheben, dann das Verhalten bei
unvollständigen PDF-Quellen präzisieren. Die weiteren Tests konzentrieren sich auf
Situationen, in denen eine einzelne erfolgreiche Ausführung wenig aussagt, etwa
einen Neustart nach einer verlorenen Antwort. Parallel dazu die Kosten der
Testläufe messen und die größten Zeitverluste einzeln beseitigen.

**Laufzeitziel** ist eine Halbierung der lokalen Gesamtdauer für die vollständige
Abnahme einschließlich der neuen Fälle. Das ist ein Optimierungsziel. Ob es
erreichbar ist, entscheidet der Vergleich mit einer neuen Messung auf 9.7.1.
Die [Entwicklungsregeln](../AGENTS.md) und die fachlichen Grenzen bleiben verbindlich.

| Reihenfolge | Arbeitspaket | Ergebnis |
| --- | --- | --- |
| A | Bestand und Laufzeiten erfassen | Vergleichbare Messungen, Testinventar und Liste der größten Zeitverluste |
| B | Drei reproduzierte Fälle bearbeiten | Dauerhafte Regressionstests und nachgewiesene Korrekturen |
| C | Tests gezielt beschleunigen | Schnellere lokale Rückmeldung und gemessene Einsparungen im vollständigen Lauf |
| D | Fehlende Kombinationen prüfen | Nachweise für Freigaben, parallele Zugriffe, Upgrade, Wiederherstellung und Langzeitbetrieb |
| E | Bestehende Mutationstests auswerten | Offene Befunde priorisiert, unveränderter Prüfumfang und Zeitplan |
| F | Abnahme und Dokumentation | Vergleich vor und nach dem Umbau, verbleibende Risiken und Rückkehrverfahren |

## A – Ausgangsstand und Messverfahren

### Was bereits bekannt ist

Die folgenden Werte stammen aus dem erfolgreichen lokalen Windows-Lauf für
[9.7.0](Release-9.7.md). Die Zeiten sind die von pytest gemeldeten Laufzeiten.

| Teil | Ergebnis | Dauer |
| --- | --- | ---: |
| Python mit zwölf Workern | 7.259 bestanden, ein POSIX-Fall unter Windows übersprungen | 664,50 s |
| Isolierte Lasttests | 5 bestanden | 38,19 s |
| Browser mit sechs Workern | 1.054 bestanden, 234 gerätebedingte Varianten übersprungen | 579,99 s |
| Summe der drei Testphasen | Ohne gesonderten Paketbau und Prozessstart des Werkzeugs | 1.282,68 s |

Das entspricht etwa 21 Minuten 23 Sekunden. Die Hälfte wären rund 10 Minuten
41 Sekunden für diese drei Phasen. Der [CI-Lauf für 9.7.1](https://github.com/Teichhofer/Mailhelp/actions/runs/49075066843)
bestand unter Windows und Linux in beiden Python-Jobs sowie bei statischer Analyse,
Paket- und Containerprüfung. Im Browserjob schlug der mobile Abmeldetest aus B2 fehl.
Die Laufzeiten anderer Runner getrennt ausweisen.

- [x] **A1 · Testinventar sichern.** Auf dem unveränderten Stand 9.7.1 die gesammelten
  Test-IDs, Parameter, Marker und Skip-Gründe für Python und Browser erfassen.
  Pro kritischem Verhalten die erwartete Wirkung, Fehlerfälle und zuständigen Tests
  benennen. Vorhandene Fälle aus [Planung 9.7](Planung-9.7.md) wiederverwenden.
  Die beiden Abbruchmatrizen, die Lasttests und die Browsergeräte getrennt zählen.
- [x] **A2 · Vergleichsmessung durchführen.** Auf demselben Windows-11-Rechner mit
  Python 3.12, denselben Paketständen und Browsern vor und nach dem Umbau je drei
  vollständige Durchläufe nacheinander messen. Kalte und warme Caches kennzeichnen,
  Rechnerlast und Versionen festhalten. Pro Lauf die reale Zeit beider Befehle
  aus F einschließlich Paketbau, Testvorbereitung, Auswertung und Aufräumen addieren.
  Den Median dieser drei Summen vergleichen. Einzelzeiten, Streuung, Ausfälle und
  Wiederholungen mitliefern. Ein fehlerhafter Lauf ist kein Abnahmenachweis.
- [x] **A3 · Ursachen messen.** Für einen separaten Diagnoselauf pytest mit
  `--durations=50 --durations-min=0.1` ergänzen, etwa über temporäres
  `PYTEST_ADDOPTS`. Sammlung, Fixture-Aufbau, Testkörper, Abbau, Prozessstarts,
  Serverstart, Screenshots und Barrierefreiheitsprüfungen unterscheiden. Je Worker
  Laufzeit und Leerlauf am Ende vergleichen. Die Summe paralleler Einzelzeiten
  darf nicht als Gesamtdauer ausgegeben werden. Vor jedem Umbau festhalten,
  welchen Anteil an der tatsächlichen Wartezeit er voraussichtlich spart.

Messwerte in `quality-reports/tests-9.8-vorher.json` und
`quality-reports/tests-9.8-nachher.json` ablegen. Die Berichte enthalten nur
technische Messdaten und synthetische Testkennungen. Messhilfen in `devtools/`
erhalten eigene Tests für vollständige, fehlende und widersprüchliche Ergebnisse.

**Ergebnis A (9.8.0).** [`devtools/timing.py`](../devtools/timing.py) führt beide
Abnahmebefehle nacheinander aus, bildet den Median vollständiger Läufe, weist
fehlgeschlagene Läufe getrennt aus und lehnt fehlende Phasen, ungültige Dauern,
doppelte Läufe und widersprüchliche Summen ab
([Tests](../tests/release/test_timing.py)). Der
[Vorher-Bericht](../quality-reports/tests-9.8-vorher.json) enthält Inventar,
Messläufe auf 9.7.1 und die Diagnose. Ergebnisse:

- Inventar 9.7.1: 7.265 Python-Tests, davon 261 in den drei Abbruchmatrizen und
  5 Lasttests; 1.288 Browserfälle, davon je 392 für Desktop, Mobil und schmal,
  27 mit `smoke` und 234 gerätebedingt übersprungen.
- Die 50 langsamsten Python-Fälle stammen alle aus den Abbruchmatrizen (68 bis
  74 s). Ursache ist vor allem der Import von `pypdf` in jedem Kindprozess unter
  Coverage, gemessen 8,9 bis 10,0 s statt 1,3 s ohne diesen Import.
- Im Browserlauf warten die Worker beim Serverstopp insgesamt 264 s, weil der
  Server das Ende nur alle 500 ms prüft. Screenshots kosten 271 s,
  Barrierefreiheitsprüfungen 211 s. Zwei Worker sind etwa 22 s vor den anderen fertig.
- Die Messläufe 1 bis 3 entstanden unter einem anderen Sandbox-Benutzer. Unter
  diesem Benutzer verweigert git den Zugriff auf das damalige Exportverzeichnis.
  Für den Vergleich in F wird der Vorher-Stand daher unter denselben Bedingungen
  wie der Nachher-Stand erneut gemessen.
- Dabei fiel ein zeitabhängiger Fehler auf: `os.replace` der Zustands- und
  Geheimnisdatei des Anmeldedienstes scheiterte unter Windows gelegentlich mit `[WinError 5]`.
  Korrigiert mit begrenzter Wiederholung und
  [Regressionstest](../tests/auth/test_auth_state_file.py).

## B – Reproduzierte Fälle zuerst beheben

Die lokale Diagnose auf 9.7.1 umfasste 136 erfolgreiche Bestandstests und acht
zusätzliche Varianten. Sieben Varianten zeigten die folgenden Lücken, ein gültiger
IMAP-Treffer bestand als Kontrolle. Die Entwürfe unter `.test-tmp/review971/`
sind temporär und nicht in Git. Die folgenden Beschreibungen genügen zur
Reproduktion in einem frischen Checkout.

Für jeden Fehler zuerst einen aussagekräftigen Test in die reguläre Suite
übernehmen. Sein Fehlschlagen auf dem Ausgangsstand und den Erfolg nach der
Korrektur getrennt festhalten. Änderungen am Verhalten in Spezifikation und
betroffenen Anleitungen nachführen. Ausschließlich synthetische Daten verwenden.

### B1 – Doppelte IMAP-Entwürfe verhindern · höchste Priorität

- [x] In [test_reply_drafts_end_to_end.py](../tests/e2e/test_reply_drafts_end_to_end.py)
  den ersten `APPEND` vom simulierten Server annehmen lassen und die Antwort
  verlieren. Zustand `uncertain` auf Datenträger prüfen. Dienst und Speicher neu
  öffnen, dann die Suche nach derselben Message-ID gezielt variieren.
- [x] Im Testdoppel jeden Aufruf und jede angenommene Nachricht separat zählen.
  Ein Wörterbuch nach Message-ID überschreibt Duplikate. Bei `OK` mit `[None]`
  oder `[]` kam es im Versuch zu zwei angenommenen Schreibvorgängen, obwohl das
  Wörterbuch nur einen Eintrag enthielt. Ungültige UID-Daten führten dagegen
  irrtümlich zum Status `saved`.
- [x] In [draft_writer.py](../src/mailhelp/mailbox/draft_writer.py) die möglichen
  Suchergebnisse fachlich unterscheiden. Automatische und manuelle Antworten
  sowie [Briefing-Entwürfe](../tests/notifications/test_briefing_drafts.py)
  über den gemeinsamen Writer prüfen. Bei unklarem Ergebnis bleiben ursprüngliches
  Konto, Ordner, Message-ID und Text gebunden. Keine erneute KI-Generierung.

| Suchergebnis nach Neustart | Erwartung |
| --- | --- |
| Gültiger Treffer, etwa `OK` mit `[b"81"]` | `saved`, insgesamt genau ein angenommener Entwurf |
| Eindeutig leer, etwa `OK` mit `[b""]`, erster Versuch nachweislich nicht angekommen | Genau ein weiterer Versuch nach erneuter Autorisierung, insgesamt ein angenommener Entwurf |
| Fehlende Antwortdaten, ungültige UID, widersprüchliche Antwort, Abbruch oder Zeitüberschreitung | `uncertain` bleibt erhalten, kein weiterer Schreibaufruf, späteren eindeutigen Abgleich zulassen |
| Sitzung entzogen, Automatik deaktiviert oder ursprünglicher Ordner nicht verfügbar | Kein Schreibaufruf und kein Ausweichen auf ein anderes Ziel |

### B2 – Hilfschat-Entwurf nach Abmeldung dauerhaft entfernen · höchste Priorität

- [x] Den [bestehenden Abmeldetest](../ui_tests/test_ui_help_window_completion.py)
  um eine kontrolliert verzögerte Antwort von `/api/hilfe/fenster` ergänzen.
  Entwurf eingeben, Geräteansicht öffnen, Antwort zurückhalten, Abmeldung absenden
  und deren Antwort abbrechen. Direkt nach dem POST und nach Freigabe der alten
  Antwort muss `mailhelp.help-window.v1` aus `sessionStorage` verschwunden bleiben.
  Die Diagnose reproduzierte die Wiederherstellung auf Desktop, Mobilansicht und
  schmalem Bildschirm.
- [x] In [help.js](../src/mailhelp/web/static/help.js) prüfen, welche laufenden
  Anfragen, Zeitgeber und Speicherpfade nach dem Abmelden noch schreiben können.
  Auch verzögertes Scroll-Speichern, `pagehide`, Rückkehr aus dem Browsercache,
  Abmeldung aller Geräte, Widerruf in einem zweiten Tab und blockierten Speicher
  testen. Alte Antworten dürfen nach einer neuen Anmeldung keine alten Inhalte
  einblenden oder den neuen Entwurf überschreiben.
- [x] Als Gegenprobe bleibt der Entwurf bei normaler Navigation in derselben
  Sitzung erhalten. Bestehende Tab-Isolation und Barrierefreiheit prüfen.
  Die Reihenfolge über Ereignisse und kontrollierte Antworten steuern.
  Alle drei Ansichten wiederholt und im vollständigen Linux-Browserjob prüfen.
  Keine automatische Wiederholung zum Verdecken eines Fehlschlags.

### B3 – PDF-Suche bei einer verschwundenen Mail fortsetzen · Verhaltensvorschlag

Die [bisherige Beschreibung](Version-9.6.md) verlangt einen Hinweis auf
unvollständige Quellen. Diesen Hinweis gibt es bereits. Für 9.8 ist zusätzlich
folgendes Verhalten vorgesehen.

- [x] In [test_pdf_reports_96.py](../tests/reports/test_pdf_reports_96.py)
  drei passende UIDs im selben Ordner anbieten. Für UID 2 meldet der Leser
  `MessageNotFound` nach bestätigter Abwesenheit in derselben Ordnergeneration.
  Heute endet die Schleife bei UID 2. Künftig müssen UID 1 und 3 in Vorschau
  und PDF erscheinen, inklusive Originalbytes und sichtbarer Warnung.
- [x] In [reports/source.py](../src/mailhelp/reports/source.py) nur diesen
  bestätigten Einzelfall überspringen. Bei geänderter `UIDVALIDITY`, unklarer
  Suche oder Verbindungsfehler keine weiteren UIDs der fraglichen Generation
  verwenden. Andere Quellen bleiben prüfbar. Zeit-, Größen- und Mengenlimits
  müssen weiterhin ausdrücklich abbrechen. Keine Verarbeitungscursor verändern.

**Ergebnis B (9.8.1).** Alle drei Fälle sind mit Regressionstests belegt, die auf
9.7.1 scheitern und mit der Korrektur bestehen (lokal 15 rote Python-Fälle und
6 rote Browserfälle vor, alle grün nach der Korrektur).

- B1: `_has_match` in [draft_writer.py](../src/mailhelp/mailbox/draft_writer.py)
  akzeptiert als Abwesenheit nur `OK` mit genau einer leeren SEARCH-Zeile und als
  Treffer nur gültige positive 32-Bit-UIDs. Zwölf ungültige oder widersprüchliche
  Antworten lassen den Vorgang `uncertain` mit unverändertem Konto, Ordner und Text;
  der Neustarttest zählt angenommene Nachrichten getrennt. Automatische, manuelle
  und Briefing-Entwürfe sind abgedeckt.
- B2: [help.js](../src/mailhelp/web/static/help.js) beendet beim Absenden der
  Abmeldung, bei Sitzungsentzug und Bereichswechsel alle laufenden Anfragen über
  einen `AbortController`, verwirft Zeitgeber und speichert danach nichts mehr.
  Geprüft mit zurückgehaltener Antwort, abgebrochener Abmeldung, Abmeldung aller
  Geräte bei blockiertem Speicher, verzögertem Scrollen, Rückkehr aus dem
  Browsercache und Widerruf aus einem zweiten Tab, jeweils in allen drei Ansichten.
- B3: [reports/source.py](../src/mailhelp/reports/source.py) überspringt nur eine
  UID mit `MessageNotFound`, warnt und prüft die folgenden. Geänderte UIDVALIDITY,
  Verbindungs- und Zeitfehler beenden den Ordner; das Mengenlimit zählt die
  verschwundene UID mit.

## C – Laufzeit verkürzen und Tests wartbarer machen

Nach A und B die folgenden Schritte nach gemessener Zeitersparnis sortieren.
Pro Schritt genau eine Änderung messen und die zugehörigen Verhaltensnachweise
vergleichen. Bei höherer Fehlerquote oder fehlendem Nachweis den Schritt zurücknehmen.

- [x] **C1 · Prozess- und Neustarttests.** In [safety_harness.py](../tests/fakes/safety_harness.py)
  Startzeit, Importkosten und Wartezeit bis zum Prüfpunkt getrennt messen.
  Unveränderliche Eingaben einmal erzeugen, pro Test isoliert kopieren. Echte
  Prozessabbrüche und frische Prozesse in [Anbietermatrix](../tests/external/test_provider_safety_matrix.py)
  und [Verifikationsmatrix](../tests/external/test_verification_matrix.py)
  beibehalten. Die vorhandene 120-Sekunden-Grenze ist eine Obergrenze.
  Sie zu senken beschleunigt erfolgreiche Fälle nicht.
- [x] **C2 · Browserabläufe.** Die Bestandsaufnahme fand 45 Aufrufstellen für
  `sleep` oder `wait_for_timeout` in 19 Python-Dateien unter `ui_tests/`.
  Zuerst die beiden Wischtestdateien mit je acht Stellen sowie die Hilfefenster
  prüfen. Wo eine Antwort, ein DOM-Zustand oder ein Signal genügt, darauf warten.
  Echte Gestendauer und gemessene Latenz weiter real prüfen. Für Ablaufzeiten
  und verzögerte Suche die kontrollierbare Browseruhr verwenden.
- [x] **C3 · Doppelte Arbeit und Isolation.** Der Browser wird bereits je Worker
  wiederverwendet. In [ui_tests/conftest.py](../ui_tests/conftest.py) jeden
  Browserkontext, Speicher, Serverzustand und Benutzer weiterhin isolieren.
  Wiederverwendbare synthetische Vorlagen und reine Berechnungen zuerst messen.
  Geräteunabhängige Varianten nur bei identischem Prüfziel zusammenführen.
  Für jede entfallende Variante Ersatztest und erhaltene Aussage dokumentieren.
  Mobilgesten, Tastatur, deutsche und englische Texte, WebKit, Screenshots und
  Barrierefreiheitsprüfungen in der jeweils relevanten Ansicht erhalten.
- [x] **C4 · Parallelisierung.** Python verwendet lokal zwölf Worker mit
  `loadgroup`, die Browserprüfung sechs mit `worksteal`. Lange Restläufe je
  Worker mit der Verteilung der teuren Fälle abgleichen. Nur wirklich gemeinsam
  genutzte Ressourcen gruppieren. Die bestehende Containergruppe aus
  [tests/conftest.py](../tests/conftest.py) schützen. Lasttests weiter separat
  ausführen, alle bestehenden Zeitbudgets einschließlich der 300-ms-Grenze bei
  gesperrtem Speicher erhalten. Lokale und CI-Werte getrennt optimieren.
- [x] **C5 · Schnelle Rückmeldung.** Die vorhandenen Befehle aus
  [devtools/check.py](../devtools/check.py) nach Einsatzzweck dokumentieren
  und testen. Die Auswahl für häufige Änderungen an Mailabruf, Befehlen,
  Entwürfen und Browsern mit konkreten Testpfaden ergänzen. Ein fehlender
  Testpfad oder eine leere Auswahl muss erkennbar fehlschlagen.

| Zeitpunkt | Befehl für die Entwicklung |
| --- | --- |
| Einzelne Korrektur, bestehendes 15-Sekunden-Budget | `python -m devtools.check tdd tests/services/test_draft_recovery.py` |
| Breite schnelle Python-Prüfung ohne langsame, Prozess- und E2E-Fälle | `python -m devtools.check fast --workers 12` |
| Kurzer Browserlauf mit dem Marker `smoke` | `python -m devtools.check ui` |
| Vollständige Abnahme | Beide Befehle aus F nacheinander |

**Ergebnis C (9.8.2).** Jeder Schritt ändert nur die Teststeuerung oder die
Ladezeit, nicht das geprüfte Verhalten.

- C1: `pypdf` lädt erst, wenn ein Prozess tatsächlich eine PDF-Datei verarbeitet.
  Ein Neustartprozess der Abbruchmatrix brauchte unter Coverage bis zum Prüfpunkt
  1,9 bis 2,1 s statt 9,6 bis 10,8 s. Ein Prozesstest sichert, dass der
  Befehlsprozess `pypdf` nicht vorab lädt. Echte Abbrüche und frische Prozesse
  bleiben unverändert. Die Grenze für späte Importe steigt deshalb von 5 auf 7.
- C2: Feste Wartezeiten in den Wischtests, im Hilfefenster und beim Scroll-Speichern
  durch Warten auf DOM-Zustand, gespeicherten Zustand, Ereignisse oder die
  kontrollierbare Browseruhr ersetzt. Gestendauern, Abfrageabstände und gemessene
  Latenzen bleiben real. Der Diagrammtest rollt das Diagramm vor dem Zeigen in
  die Ansicht. Die OAuth-Browsertests scheiterten gelegentlich, weil der
  HTTPS-Testserver mit der Standardwarteschlange von 5 Verbindungen parallele
  Anfragen von Chrome abwies und Seiten ohne Stylesheet blieben. Die
  Tableiste verdeckte dann den Knopf. Mit 128 Plätzen bestanden 48 Einzelläufe
  statt 2 von 6.
- Prüfung: Python 7.312 bestanden in 357 s Testzeit statt rund 700 s, 100 %
  Abdeckung, Lasttests bestanden. Browser 1.056 bestanden; ein Fall scheiterte
  einmal an `net::ERR_NO_BUFFER_SPACE` (Socketpuffer von Windows erschöpft, schon
  in einem 9.6.1-Lauf gesehen) und bestand einzeln. Offen, siehe F.
- C3: Der Testserver prüft sein Ende alle 20 ms statt alle 500 ms. Kontexte,
  Speicher, Serverzustand und Benutzer bleiben je Test getrennt.
- C4 (9.8.5 bewertet, ohne Änderung): Die Browser-Worker endeten höchstens 22 s
  auseinander; in Python dominierten die Neustartprozesse, die C1 verkürzte. Eine
  andere Verteilung hätte Containergruppe und Lasttests berührt, ohne gemessenen Gewinn.
- C5: `python -m devtools.check tdd mailbox|commands|drafts` wählt feste Testpfade;
  `ui` akzeptiert einzelne Browserdateien. Fehlende Pfade und leere Auswahlen
  scheitern über pytest ([Tests](../tests/release/test_quality_commands.py)).

## D – Fehlende Kombinationen mit hohem Risiko

Vor jedem neuen Test vorhandene Fälle vergleichen und möglichst eine bestehende
Matrix erweitern. Ein erfolgreicher HTTP-Status allein belegt keine korrekte
Wirkung. Anbieteraufrufe, dauerhafte Zustände und sichtbares Ergebnis prüfen.

- [x] **D1 · Freigaben und Kalender.** Zwei Clients bearbeiten dieselbe Version.
  Speichern allein führt zu null Schreibaufrufen. Sitzung oder Rolle zwischen
  Annahme und Ausführung entziehen, fehlendes CSRF-Token, alte Version und
  widersprüchliche Idempotenzschlüssel prüfen. Web und Telegram dürfen zusammen
  höchstens eine Wirkung für die ausdrücklich bestätigte Version auslösen.
  In [test_calendar_search.py](../tests/external/test_calendar_search.py)
  und [test_review_write_safety.py](../tests/services/test_review_write_safety.py)
  ein leeres Zeitfenster zwischenspeichern, anschließend einen konkurrierenden
  Termin einfügen. Die strikte Dublettenprüfung muss ihn frisch lesen.
  Lesefehler dürfen keine Anlage erlauben. Nach simulierter Anlage, Änderung
  oder Löschung den nächsten Lesezugriff und die Cache-Aktualisierung prüfen.
- [x] **D2 · PDF-Lebensdauer.** Mit kontrollierbarer Uhr die Aufbewahrungsfrist
  während der Konvertierung überschreiten. Gleichzeitig Bereinigung und Downloads
  aus eigener und fremder Sitzung auslösen. Kein erneutes Speichern abgelaufener
  Daten, keine Teildatei und kein Abruf nach Entzug. Zwei berechtigte Downloads
  eines gültigen Berichts liefern identische Bytes ohne erneute Konvertierung.
- [x] **D3 · Upgrade von 9.6.1 auf 9.7.1 und 9.8.** Aus `6d3f70a0` einen festen
  synthetischen Bestand unter `tests/upgrade/` erzeugen und seine Herkunft,
  Prüfsummen und Sollwerte dokumentieren. Enthalten sind ein teilweise gelesener
  Mailstapel, ausstehende Bestätigung, ausgelassenes und explizit geleertes
  Formularfeld, angenommener Befehl, Quittung und unklarer Schreibvorgang.
  Nach dem Laden und zwei Neustarts bleiben Version, Kontozuordnung, Schlüssel
  und Cursor korrekt. Abgleich vor Wiederholung, keine doppelten Einträge oder
  KI-Aufrufe. [Altformatprüfung](../tests/upgrade/test_upgrade_mounts.py) erhalten.
- [x] **D4 · Wiederherstellung.** Den Bestand aus D3 über den Sicherungsablauf
  mit simulierten Diensten archivieren und in ein leeres temporäres Verzeichnis
  zurückspielen. [test_server_backup.py](../tests/release/test_server_backup.py)
  um einen tatsächlichen lokalen Lese- und Startversuch ergänzen. Das simulierte
  Anbieterverzeichnis bleibt unabhängig und enthält eine bereits erfolgte Aktion.
  Vor erneutem Schreiben abgleichen. Bei beschädigtem Archiv oder falscher
  Prüfsumme vor Aktivierung abbrechen. Keine echten Backups, Schlüssel oder Hosts.
- [x] **D5 · Langzeitbetrieb.** Mehrere simulierte Tage mit wiederkehrenden
  Abrufen, Verbindungsabbrüchen, Tageswechsel, Aufräumen und Neustarts durchlaufen.
  Im gleichen Prozess nach der Aufwärmphase Speicherverbrauch, offene Verbindungen,
  Hintergrundaufgaben und Anzahl der Zustandsdateien pro Zyklus messen. Wachstum
  anhand der Aufbewahrungsregeln erklären. Ausgelaufene Einträge werden entfernt,
  offene Vorgänge und nötige Quittungen bleiben erhalten. Einen kurzen funktionalen
  Fall in der regulären Suite und das längere Messszenario getrennt ausführen.

**Ergebnis D (9.8.3).** Neue Fälle erweitern bestehende Matrizen und prüfen
Anbieteraufrufe, gespeicherten Zustand und sichtbares Ergebnis.

- D1: Zwei Kanäle, Sitzungsentzug nach Annahme, fehlendes CSRF-Token, alte Version,
  gleicher Schlüssel mit anderem Inhalt und Speichern ohne Bestätigung waren bereits
  abgedeckt, etwa in [test_web_actions.py](../tests/web/test_web_actions.py),
  [test_actions.py](../tests/web/test_actions.py),
  [test_incoming.py](../tests/services/test_incoming.py) und der Anbietermatrix.
  Neu: Ein zwischengespeichertes leeres Zeitfenster verdeckt keinen später
  eingefügten Termin; die strikte Dublettenprüfung liest frisch, Lesefehler
  verhindern die Anlage. Nach Anlage, Änderung und Absage liest der nächste
  Zugriff frisch und füllt den Zwischenspeicher neu. Das Google-Testdoppel blendet
  abgesagte Termine wie der echte Dienst aus dem Zeitfenster aus.
- D2: Ablauf der Frist während einer gehaltenen Konvertierung, gleichzeitige
  Bereinigung und Abrufe aus eigener und fremder Sitzung: keine Teildatei, kein
  erneutes Speichern, kein Abruf. Zwei gleichzeitige Downloads liefern identische
  Bytes ohne zweite Konvertierung.
- D3: [Fester 9.6.1-Bestand](../tests/upgrade/state-9.6.1.md) mit Herkunft,
  Prüfsumme und Sollwerten. Nach dem Laden und zwei Neustarts genau ein externer
  Eintrag, korrekte Quittungen, Formularfelder und Cursor.
- D4: Der Bestand aus D3 wird über den Sicherungsablauf archiviert, nach
  Prüfsummenkontrolle in ein leeres Verzeichnis zurückgespielt und gegen ein
  unabhängiges Anbieterverzeichnis wieder angefahren. Falsche Prüfsumme und
  beschädigtes Archiv brechen vor der Aktivierung ab.
- D5: Vier simulierte Tage mit Verbindungsabbruch, Tageswechsel, Aufräumen und
  Neustart in der regulären Suite. Das längere Messszenario läuft getrennt mit
  `python -m tests.scenarios.retention_cycles`: 32 Tage ohne offene Verbindungen
  oder zusätzliche Threads. Die Zahl der Mail-Dateien wächst um genau eine je Tag,
  weil die Dublettensperre je UID nach der Aufbewahrungsregel erhalten bleibt;
  ausgelaufene Volltexte werden entfernt, offene Vorgänge bleiben erhalten.
  Der belegte Python-Speicher springt einmalig um etwa 0,95 MB, wenn `pathlib`
  seinen Zwischenspeicher für Suchmuster anlegt. Nach dieser Aufwärmphase wächst
  er um weniger als 1 KB je Tag, erklärt durch die Messreihe selbst und die
  zusätzliche Mail-Datei.

## E – Bestehende Mutationstests gezielt nutzen

Der [Lauf vom 7. Dezember](https://github.com/Teichhofer/Mailhelp/actions/runs/47815227345)
auf einem früheren Stand benötigte für die Mutationsprüfung rund 100 Sekunden.
Von 1.655 Mutanten wurden 1.166 erkannt, 225 überlebten, 264 hatten keinen
zugeordneten Test. Das Ergebnis von 70,45 % unterschritt die bestehende Grenze.
Die separat gemessenen regulären Tests in `test_mutation_invariants.py` benötigten
lokal 0,69 Sekunden ohne Coverage. Der [Mutationsworkflow](../.github/workflows/mutation.yml)
läuft wöchentlich oder manuell und gehört nicht zur täglichen Laufzeit aus A.

- [x] **E1 · Umfang beibehalten.** Keine pauschale Erweiterung oder Kürzung.
  Ausführung nur für die bisherigen Bereiche aus [pyproject.toml](../pyproject.toml)
  unter Linux oder WSL mit `python -m devtools.check mutation`. Zuerst auf
  9.7.1 neu messen. Testauswahl, Aufruftiefe und fehlende Zuordnungen prüfen.
- [x] **E2 · Nach Wirkung sortieren.** Zuerst Freigabe, Zielbindung, Quittungen,
  Abgleich und atomare Speicherung untersuchen. Für beobachtbare Fehlwirkungen
  präzise Prüfungen ergänzen. Gleichwertige Änderungen mit Begründung dokumentieren
  und im Nenner belassen. Keine Tests bloß für interne Implementierungsdetails.
- [x] **E3 · Getrennt berichten.** Die bisherigen Grenzen von mindestens 90 %
  insgesamt und je Kernbereich sowie die Prüfung auf unvollständige Ergebnisse
  erhalten. Nicht zugeordnete, übersprungene und abgebrochene Mutanten offen
  ausweisen. Ein fehlgeschlagenes Audit bleibt als solches sichtbar.

**Ergebnis E (9.8.4).** Der [Mutationsbericht](../quality-reports/mutation-9.8.json)
enthält alle Läufe, die Anteile je Kernbereich und die Einstufung jedes Überlebenden.
Gemessen in WSL 2 Ubuntu mit mutmut 3.8.0 und `python -m devtools.check mutation`.

| Stand | Erkannt | Überlebt | Ohne Test | Ergebnis | Audit |
| --- | ---: | ---: | ---: | ---: | --- |
| 9.7.1 | 1.167 | 224 | 363 | 66,53 % | gescheitert |
| 9.8.3 | 1.193 | 198 | 363 | 68,02 % | gescheitert |
| 9.8.4 | 1.682 | 63 | 0 | 96,39 % | bestanden |

- E1: Mutierte Bereiche, Aufruftiefe und Grenzen bleiben gleich. Die Testauswahl
  enthielt nur 12 Dateien; die vorhandenen Tests für Nachprüfung, Abgleich,
  Wiederholungen beim Ersetzen und mehrere Domainmodule fehlten. Eine Gegenprobe
  jedes Überlebenden gegen die zuständigen bestehenden Tests erkannte 71 von 87
  in `confirmed.py`, 23 von 76 in `storage.py` und 9 von 35 in der Domain. Die
  Auswahl umfasst jetzt diese 21 bestehenden Dateien zusätzlich. Ein Lauf dauert
  rund 250 s statt 156 s.
- E2: 39 neue Fälle in `test_mutation_invariants.py` prüfen beobachtbare Wirkungen:
  Abgleich einer unklaren Absage über den Zieltermin, Übergabe des Lesers an die
  Nachprüfung, Erstellzeit der Quittung, genau acht Ersetzungsversuche, verborgene
  Zwischendatei, Signatur nach jedem Speichern, Beobachter, Zwischenspeicher,
  gespeicherte Fingerabdrücke und Serienschlüssel, Prüfregeln mit exaktem Text und
  ein mehrtägiges Terminende. `confirmed.py` liest `target_profile` direkt; der
  frühere Standardwert von `getattr` war unerreichbar. Je Kernbereich: Freigabe
  und Abgleich 100 %, Speicherung 95,06 %, Domain 96,14 %.
- E3: Von 63 Überlebenden sind 24 begründet gleichwertig und bleiben im Nenner,
  etwa Codecnamen in anderer Schreibweise oder `None` statt `False`. 39 sind offen:
  30 in nicht priorisierten Helfern (Listen-ID, Hilfeantwort, Videolinks, Mail-Links),
  9 Beschriftungen der Lockwartezeit nur für die Diagnose und 2 nur in seltenen
  Rennen beobachtbare Fälle. Die Zuordnung der Tests durch mutmut ist nicht
  deterministisch: Zwischen 9.7.1 und 9.8.3 wechselten bei identischem Code 36 Mutanten ihren Status,
  zwei Läufe desselben Stands ergaben 95,99 % und 96,45 %.

## F – Abnahme und Rückkehr

Für die vollständige lokale Abnahme auf Windows 11 beide Befehle nacheinander
ausführen. Python- und Browserprüfung dürfen sich lokal nicht überschneiden.

```text
python -m devtools.check full --workers 12
python -m pytest ui_tests -n 6 --dist worksteal --no-cov
```

- [x] Alle Korrekturen mit vorher fehlschlagendem Regressionstest belegt.
  Die Schutzregeln für externe Schreibaktionen gelten unverändert. Kein
  produktiver Anbieter wird durch die Tests kontaktiert.
- [x] 100 % Zeilen- und 100 % Zweigabdeckung für den eigenen Python-Code
  einschließlich Werkzeuge, Auth-Dienst und Landingpage. 100 % JavaScript-
  Blockabdeckung aller ausgelieferten Anwendungsskripte, derzeit 13.
  Auch nie geladene Skripte und fehlende Worker-Ergebnisse lassen den Lauf scheitern.
  Keine neuen Coverage-Ausnahmen, pauschalen Skips oder gelockerten Zeitgrenzen.
- [ ] Ruff, mypy, Paketbau, Windows- und Linux-CI, Browser und Containerneustart
  mit synthetischen Daten bestanden. Änderungen an Teststeuerung und Messung
  durch [test_quality_commands.py](../tests/release/test_quality_commands.py)
  und zugehörige Fehlerfälle abgesichert. Mutationsaudit separat nach E ausgewiesen.
- [x] In `docs/Release-9.8.md` die Messberichte, Änderungen an der Fallauswahl,
  Laufzeiteffekte je Schritt und verbleibende Risiken verlinken. Einsparung als
  `100 × (1 − Median nachher / Median vorher)` ausweisen. Unter 50 % das
  verfehlte Ziel und die gemessenen Ursachen festhalten. Testqualität hat Vorrang.
  Versionsangaben, README und Changelog beim späteren Release nachführen.

**Ergebnis F (9.8.5).** Der [Release-Bericht](Release-9.8.md) und die Berichte
[vorher](../quality-reports/tests-9.8-vorher.json) und
[nachher](../quality-reports/tests-9.8-nachher.json) weisen 21,0 % Einsparung aus
(1.321,29 s auf 1.043,73 s, Median vollständiger Läufe); unter gleichen Bedingungen
über alle Läufe 19,3 %. Das Ziel von 50 % ist verfehlt, weil die Browserphase mit
rund 615 s unverändert blieb. Der Abnahmelauf auf 9.8.5 bestand vollständig: Python
7.355 Tests mit 100 % Abdeckung und Lasttests, Browser 1.059 Varianten mit 100 %
Blockabdeckung, Ruff, mypy und Paketbau. Offen bleibt der dritte Punkt: Windows- und
Linux-CI, der Linux-Browserjob und der Containerneustart der CI liefen nicht, weil
nichts gepusht wurde. Während der Messung gefunden und mit Regressionstest behoben:
ein Portkonflikt beim Start des Browsertestservers und zu kurze Wiederholungen beim
Ersetzen von Befehlsquittungen. Von fünf Nachher-Läufen waren drei nicht fehlerfrei
(knappe Lastgrenzen, `ERR_NO_BUFFER_SPACE`, Portkonflikt); siehe Release-Bericht.

**Rückkehr.** Änderungen an Teststeuerung, Testdaten und Anwendung getrennt
halten. Bei flackernden Ergebnissen, verlorener Isolation, zusätzlichem
Schreibaufruf oder schlechterer Abdeckung die betroffene Optimierung zurücknehmen
und den letzten zuverlässigen Lauf wiederholen. Regressionstests und verifizierte
Fehlerkorrekturen bleiben erhalten. Der Plan umfasst keine Serveränderung.
