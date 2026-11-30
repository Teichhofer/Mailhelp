# Plan: fehlgeschlagene Admission-Prüfung in GitHub Actions reparieren

Stand: 30.11.2026. Status: in 9.2.5 umgesetzt und lokal vollständig geprüft; GitHub-Lauf nach Push ausstehend.

## Umsetzungsnachweis

- Regression der Teststeuerung vor der Korrektur: erwarteter Fehlschlag wegen fehlender
  Isolation von `tests/services/test_load_admission.py`.
- Nach Korrektur: 39 gezielte Tests bestanden; gemessene Admission-Zeit 7,387 ms.
- Der ursprüngliche Test bestand lokal dreimal. Der GitHub-Timeout ist lokal damit nicht
  reproduziert; die fehlerhafte Einordnung der Zeitmessung ist hingegen nachgewiesen.
- Negative Kontrolle: Ein nur im Prüfprozess injizierter Zugriff auf die gehaltene Store-Sperre
  lässt den funktionalen Test nach zehn Sekunden erwartungsgemäß fehlschlagen; der Prozess
  beendet sich sauber. Keine Änderung des Anwendungscodes für diese Kontrolle.
- Funktionale Sperrprüfung bleibt unter Coverage, Zeitmessung läuft separat; das Maximum
  bleibt auch auf GitHub unverändert 300 ms. Keine Änderung an Autorisierung oder Anwendungscode.
- Vollständige Python-Prüfung (30.11.2026, Windows 11, Python 3.12.10, `check full --workers 12`):
  7.053 bestanden, 1 übersprungen, 100 % (46.034 Anweisungen, 12.864 Branches), 12:09 Minuten;
  separate Lasttests 5 bestanden, Admission-Zeit 14,365 ms bei 300 ms Grenze.
- Browsersuite (`ui_tests -n 6 --dist worksteal --no-cov`): 1.034 bestanden, 234 übersprungen,
  100 % der JavaScript-Blöcke, 9:25 Minuten.
- Statisch: `ruff check` ohne Befund, `mypy` ohne Befund (463 Quelldateien).
- Commit als 9.2.5 und Push auf `main`; Ergebnis der GitHub-Jobs wird nachgetragen. Kein Deployment.

## Ziel und Ausgangslage

Die vollständige Prüfung soll unter Windows und Linux zuverlässig bestehen und weiterhin
erkennen, wenn `POST /aktion` auf die Anwendungssperre wartet. Antwortzeit-Anforderungen,
Autorisierung und 100 % Zeilen- sowie Branch-Abdeckung bleiben verbindlich.

Das bereitgestellte Protokoll gehört zum Paketbau von 9.2.3. Der lokale Versionsstand
ist inzwischen 9.2.4; vor der Umsetzung deshalb Änderungen seit dem fehlgeschlagenen
Commit prüfen. Ein späterer Commit erhält die dann nächste freie Patch-Version.

### Gesicherte Befunde

- Windows, Python 3.12.10: 7.052 Tests bestanden, einer fehlgeschlagen, einer übersprungen;
  Laufzeit 26 Minuten 13 Sekunden.
- Ausschließlich `tests/services/test_admission.py::test_web_acknowledges_while_another_thread_holds_the_store_lock_for_five_seconds`
  schlägt fehl. `future.result(timeout=0.3)` erreicht sein Zeitlimit.
- Die Abdeckung beträgt bereits 100 %: 46.034 Anweisungen und 12.864 Branches ohne Lücken.
- `.github/workflows/ci.yml` startet die vollständige Prüfung mit acht Workern.
- `devtools/check.py` führt drei andere Antwortzeit-Testdateien bereits separat ohne
  parallele Worker und Coverage-Messung aus. Die Admission-Datei fehlt in dieser Auswahl.
- `tests/services/test_load_store_lock.py` dokumentiert bereits langsamere Windows-Runner:
  lokal gelten 100 ms Median und 300 ms Maximum, auf GitHub 1.000/2.000 ms bei fünf
  Sekunden Sperrdauer. Der fehlgeschlagene Admission-Test verwendet dagegen stets 300 ms.

### Arbeitshypothese und offene Frage

Die parallele Ausführung mit Coverage und Thread-Start kann das enge Zeitbudget
überschreiten. Die Fehlermeldung behauptet eine Sperrblockade, weist sie aber nicht nach.
Ein tatsächlicher Fehler im Anfragepfad bleibt möglich und muss vor einer Änderung
der Anwendung ausgeschlossen beziehungsweise reproduziert werden.

## 1. Fehler eingrenzen

1. Fehlgeschlagenen Commit, Job und Runner-Daten dem Protokoll zuordnen; Änderungen bis
   zum aktuellen Stand insbesondere an Admission, Sperren und Teststeuerung vergleichen.
2. Den betroffenen Test unter Windows zunächst allein ohne Coverage, anschließend mit
   Coverage ausführen. Danach mit repräsentativer paralleler Last und acht Workern prüfen.
   Je Konfiguration zunächst drei Läufe dokumentieren; Wiederholungen dienen der Diagnose,
   nicht dem automatischen Überdecken fehlgeschlagener Tests.
3. Bei Bedarf mit synthetischen Testdaten messen: Start des Request-Threads, Eintritt in
   `web.submit`, Ende der Anfrage, Freigabe der Anwendungssperre. Keine Sitzungstokens,
   Formulargeheimnisse oder produktiven Inhalte protokollieren.
4. Ergebnis unterscheiden: verspäteter Thread-Start, langsame Verarbeitung ohne Store-Lock
   oder tatsächlicher Zugriff auf die gehaltene Sperre. Ein bestandener Einzellauf allein
   beweist noch nicht, dass es sich ausschließlich um einen Timing-Effekt handelt.

## 2. Funktion und Antwortzeit getrennt absichern

In `tests/services/test_admission.py` einen funktionalen Regressionstest unter Coverage
behalten: Ein anderer Thread hält nachweislich die Store-Sperre, die authentifizierte
Anfrage liefert trotzdem HTTP 202, bevor diese Sperre freigegeben wird.

- Den Ablauf mit Events koordinieren. Die Sperre bis zur kontrollierten Freigabe halten;
  `holder.is_alive()` allein genügt nicht als Beleg.
- Einen großzügigen, begrenzten Test-Watchdog nur zum Erkennen eines Hängers verwenden.
  Dieser ist keine neue erlaubte Produktantwortzeit.
- Sämtliche Thread-Starts und Wartevorgänge durch `try/finally` absichern. Im Fehlerfall
  zuerst die Sperre freigeben, dann Threads und Executor beenden, damit der Test nicht hängt.
- Mit einer kontrolliert eingefügten Sperrabhängigkeit nachweisen, dass der Test fehlschlägt;
  diese negative Kontrolle darf nicht in den produktiven Code gelangen.

Die eigentliche Zeitmessung in eine eigene Datei, beispielsweise
`tests/services/test_load_admission.py`, verlagern und über `LATENCY_TESTS` isoliert starten.
Vorbereitung und Bereitschaft der Threads vor der Messung synchronisieren; die vollständige
HTTP-Anfrage einschließlich ihrer Verarbeitung bleibt Bestandteil der Messung.

Lokal bleibt das Maximum von 300 ms bestehen. Zuerst prüfen, ob es isoliert auch auf
GitHub zuverlässig eingehalten wird. Falls nicht, anhand der Messwerte und der vorhandenen
Lasttest-Spezifikation entscheiden, ob für diesen Test dieselbe bereits dokumentierte
GitHub-Runner-Regel gilt. Keine willkürliche Grenzerhöhung allein für einen grünen Lauf.
Eine abweichende Runner-Grenze muss ausdrücklich dokumentiert und deutlich kleiner als
die kontrollierte Sperrdauer sein. Der funktionale Test muss eine Sperrabhängigkeit
unabhängig von dieser Grenze weiterhin erkennen.

## 3. Teststeuerung mit Regressionstest korrigieren

`tests/release/test_quality_commands.py` vor der Änderung von `devtools/check.py` erweitern:

- Die Admission-Zeitmessung fehlt im parallelen Coverage-Lauf und läuft genau einmal im
  anschließenden seriellen Schritt ohne `-n` und mit `--no-cov`.
- Der funktionale Admission-Test bleibt im Coverage-Lauf enthalten.
- Die 100-%-Prüfung und Branch-Messung bleiben aktiv; Fehler aus beiden Testphasen
  führen weiterhin zu einem fehlgeschlagenen Gesamtbefehl.

Den zunächst fehlschlagenden Regressionstest protokollieren, danach `LATENCY_TESTS`
erweitern und den bestandenen Test dokumentieren. Keine global verringerte Worker-Zahl,
neuen Skips, `xfail`, automatischen Wiederholungen oder Coverage-Ausschlüsse einführen.
Falls durch die Trennung Abdeckung fehlt, sinnvolle funktionale Tests ergänzen.

## 4. Anwendung nur bei nachgewiesener Blockade ändern

Zeigt Schritt 1 eine echte Sperrabhängigkeit, den Pfad von `POST /aktion` zur dauerhaften
Annahme der Aktion untersuchen und den konkreten Fehler zuerst durch einen Regressionstest
festhalten. Die Annahme muss unabhängig von der lang gehaltenen Anwendungssperre erfolgen.

Sitzungsprüfung, CSRF, Versionsprüfung, Idempotenz und erneute Autorisierung bei Ausführung
dürfen dabei nicht entfallen. Betroffene Erfolgs- und Fehlerpfade sowie Wiederholung und
Neustart mit simulierten Diensten prüfen. Ohne solchen Befund keine vorsorgliche Änderung
der Anwendungsarchitektur vornehmen.

## 5. Prüfung und Nachweise

Die aktive Projektumgebung verwenden. Zuerst die betroffenen Tests gezielt prüfen:

```powershell
python -m pytest tests/release/test_quality_commands.py tests/services/test_admission.py --no-cov -q
python -m pytest tests/services/test_load_admission.py --no-cov -q -s
```

Der zweite Befehl setzt die in Schritt 2 vorgeschlagene neue Datei voraus. Danach die
Projektprüfungen vollständig und nacheinander ausführen:

```powershell
python -m devtools.check full --workers 12
python -m pytest ui_tests -n 6 --dist worksteal --no-cov
```

Statische Prüfungen entsprechend dem bestehenden CI-Workflow ergänzen. Nach einem
autorisierten Push müssen die Windows- und Linux-Jobs sowie die übrigen erforderlichen
GitHub-Prüfungen bestehen. Die isolierte Zeitmessung darf dabei nicht versehentlich fehlen.
Commit, Runner, Testzahlen, Zeitmesswerte und Coverage-Ergebnis im Release-Nachweis festhalten.

## 6. Dokumentation und Abschluss

- Prüfanleitung und bei geänderten Messregeln `Entkopplung-Web-und-Abruf.md` nachführen.
- Bei der Umsetzung README und CHANGELOG aktualisieren; beim Commit auf `main` oder `beta`
  die Patch-Version in `pyproject.toml` und `src/mailhelp/__init__.py` synchron erhöhen.
- Vorhandene fremde beziehungsweise unabhängige Änderungen getrennt erhalten.
- Erst abschließen, wenn der Regressionstest den Fehler erkennt, die vollständige
  Abdeckung unverändert 100 % beträgt und alle erforderlichen CI-Jobs erfolgreich sind.

Dieser Plan umfasst keinen Servereingriff und kein Deployment. Der ursprüngliche GitHub-Lauf
bleibt als Fehlernachweis erhalten; lokale Nachweise stehen im Umsetzungsabschnitt oben.
