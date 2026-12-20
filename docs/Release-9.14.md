# Mailhelp 9.14 – Datenschutz und Aufbewahrung

[Planung 9.14](Planung-9.14.md) · Ausgangsstand 9.13.5 (`5a6e9948`) · Lokale Prüfung unter Windows 11

## AP 60 – Datenschutz-Dashboard mit Löschfristen

Die bisherigen Einstellungen nannten Fristen. Die neue Ansicht `/datenschutz` stellt sie den
gespeicherten Mengen gegenüber. Betreiber öffnen **Einstellungen → Daten und Datenschutz**,
Kunden **Einstellungen → Konto und Verbrauch**. Dort **Gespeicherte Daten und Löschfristen** wählen.
Die Seite ist nur nach Anmeldung lesbar. Sie bietet keine Löschaktion und schreibt keine Inventardatei.

### Zählweise und Grenzen

- **Postfach** umfasst den vorhandenen Mailbestand, die erfassten Anhänge und separat die gespeicherten
  Original- und Vorschaudateien. Für die Maildaten gilt die aktive Postfachfrist mit Rückgriff auf
  die Instanzfrist. Die Zuordnung folgt der beim Vorgang hinterlegten Postfachnummer, sofern vorhanden.
- **Analysen und Verlauf** zählen erhaltene Analyseberichte und einzelne Ereignisse. Eine fehlende
  Analysefrist übernimmt die Diagnosefrist. Diagnoseeinträge zählen pro Mail. Das Alter richtet sich
  nach der letzten Zustandsänderung. Offene Vorgänge bleiben auch über die Frist hinaus geschützt.
  Kopfzeilen, Identitäten, bestätigte Aktionen und Nachweise gegen Doppelverarbeitung können fortbestehen.
- **Lernen** zählt lesbare Entscheidungsdatensätze ab dem Entscheidungszeitpunkt. Übergreifende
  Absenderregeln erscheinen in jedem betroffenen Postfach. Die Frist der Beispiele löscht keine Regeln.
- **Chats** zeigen gespeicherte Archivantworten und Hilfedialoge der eigenen Sitzung. Der Hilfschat
  berücksichtigt beide Sprachen. Beim erneuten Anzeigen prüft der Archivchat die weiterhin zugelassenen
  Quellen und deren Suchinhalte. Geänderte oder entzogene Belege machen frühere Antworten ungültig.
- **Protokolle** zählen beim Betreiber die zum jeweiligen Logger gehörenden Dateien einschließlich
  rotierter Dateien. Maßgeblich ist die letzte Dateiänderung. Kunden sehen keine internen Dateizähler,
  fremden Postfächer oder Wartungsaufrufe. Das Nutzungsjournal zählt Aufrufversuche.
- **Sicherungen** werden außerhalb des Mail-Löschlaufs verwaltet. Die Anwendung kennt deren
  tatsächlichen Bestand und Fristen nicht. Sie zeigt diese Angaben deshalb separat als unbekannt.
  Der letzte erfolgreiche Mail-Löschlauf ist ab Dienststart bekannt, bis dahin bleibt er unbekannt.
  Protokolle, Chats und Sicherungen haben eigene Bereinigungen.

### Abnahme mit synthetischen Daten

| Test | Prüfung |
| --- | --- |
| `test_dashboard_role_scope_periods_and_read_only` | Getrennte Rollen, Postfachfrist, geschützte und fällige Fälle, Sitzungen, Zähler und englische Ansicht |
| `test_unknown_damaged_and_concurrent_removal` | Fehlende Konfiguration, parallele Entfernung und beschädigte Daten ohne Quarantäne durch die Anzeige |
| `test_expiry_blocks_search_cached_chat_and_reuse` | Zwei Treffer vor Fristablauf, danach null Suchtreffer, keine alte Chatantwort und ein neuer Modellaufruf |
| `test_removed_archive_analysis_is_not_replayed_from_longer_debug_storage` | Abgelaufene Analyse bei weiterhin gespeicherten Mail- und Diagnosedaten |
| `test_read_only_privacy_from_settings` | Bedienweg und Layout auf Desktop und kleinen Bildschirmen |

Vor der Korrektur zeigten zwei Regressionstests, dass die Mailkennung allein alte Chatantworten
sichtbar hielt und dass verbliebene Diagnosedaten zur Wiederverwendung einer entfernten Analyse
ausreichten. Die Prüfung umfasst beide Fehler getrennt.

### Prüfergebnisse zu AP 60

Der Funktionscommit `e260d1d5` (9.14.0) enthält Dashboard, beide Korrekturen und die Regressionstests.
9.14.1 ergänzt diesen Nachweis und den nach der Git-Aufnahme geprüften Link im Dokumentationsindex. Die Vorbereitungen R1 und R2 für 10.0 sind offen.

| Prüfung auf dem Funktionsstand | Ergebnis |
| --- | --- |
| `python -m devtools.check full --workers 12` | Paketbau, 8.035 Tests bestanden, 1 übersprungen, 22 Warnungen. Alle 52.203 Anweisungen und 14.434 Zweige abgedeckt. Anschließend 5 Lasttests bestanden. |
| `python -m pytest ui_tests -n 6 --dist worksteal --no-cov` | Nach Abschluss der Python-Prüfung 1.147 bestanden, 234 übersprungen, JavaScript-Blockabdeckung 100 %. |
| `python -m ruff check` und `python -m mypy` | Beide ohne Befund. |

Der erste Gesamtlauf zeigte eine fehlende Seitenreferenz, den damals noch ausstehenden Bericht und
eine veraltete Zahl der Einstellungsbereiche. Nach Ergänzung bestanden die Prüfungen.
Eine Abweichung bei einer lokalen Testgrafik der Landingpage trat weder bei der isolierten Wiederholung
noch im zweiten Gesamtlauf wieder auf. Die Landingpage blieb unverändert. Kein Push oder Deployment.

### Rückkehr

Der Stand führt kein neues persistentes Datenformat ein. Für die Rückkehr den Dienst beenden,
den aktuellen Bestand sichern, die Version 9.13.5 mit der bestehenden Konfiguration in einer Kopie
prüfen und den Dienst wieder starten. Der Neustart leert beide flüchtigen Zwischenspeicher.
Bereits entfernte Inhalte bleiben entfernt. Die frühere Version enthält die beiden Fehler.
