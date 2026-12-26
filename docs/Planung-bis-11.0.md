# Mailhelp von 10.0.2 bis 11.0

**Planungsstand 26. Dezember 2026** · [Ausgangsstand 10.0](Release-10.0.md) · [Entwicklungsregeln](../AGENTS.md) · [Projektspezifikation](../Mailhelp-Projektspezifikation.md)

**38 ausgewählte Funktionen, 2 Betriebsprüfungen und 3 Freigabeschritte ergeben mit der Aufteilung von 10.6 mindestens 48 geplante Commits.** Die Arbeitspakete (AP) für [10.1](Release-10.1.md), [10.2](Release-10.2.md), [10.3](Release-10.3.md), [10.4](Release-10.4.md), [10.5](Release-10.5.md), [10.6](Release-10.6.md), [10.7](Release-10.7.md), [10.8](Release-10.8.md), [10.9](Release-10.9.md), [10.10](Release-10.10.md) und [10.11](Release-10.11.md) sind umgesetzt. [10.6](Planung-10.6.md#commitfolge) teilt AP 42 und AP 45 in sechs Teilpakete und eine gemeinsame Abnahme. Die Nummern entsprechen der Auswahl für 11.0. Lücken sind beabsichtigt. Bei Verweisen auf ältere Pläne gehört die Versionsreihe zur Identifikation eines Pakets.

## Ziel für 11.0

Wer eine geänderte Einladung erhält, soll die eigene Zusage, die aktuelle Uhrzeit, die richtige Formularfassung und die nächste Frist an einem Ort finden. Bei einer Störung soll er erkennen, welche Daten fehlen und welche Aktion sicher ist. Jede externe Änderung bleibt an die ausdrückliche Bestätigung der angezeigten Version gebunden.

## Versionsfolge

| Plan | Schwerpunkt | AP in Umsetzungsreihenfolge | Commits |
| --- | --- | --- | ---: |
| [10.1](Planung-10.1.md) | Stabilität, Fehlerbehandlung und Überwachung | 03, 06, 05, 01, 04, 09 | 6 |
| [10.2](Planung-10.2.md) | Wiedervorlage und Nachverfolgung | 22, 16 | 2 |
| [10.3](Planung-10.3.md) | Mailverläufe und eigene Zusagen | 24, 23, 27 | 3 |
| [10.4](Planung-10.4.md) | Vorgangsverwaltung und Fristen | 19, 31 | 2 |
| [10.5](Planung-10.5.md) | KI-Qualität und persönliche Intelligenz | 29, 26, 30, 25, 32 | 5 |
| [10.6](Planung-10.6.md) | Kalender und intelligente Zeitplanung | 42a–42d, 45a–45b, Abnahme | 7 |
| [10.7](Planung-10.7.md) | Dashboard und Bedienkomfort | 47, 48, 46, 51, 50, 58 | 6 |
| [10.8](Planung-10.8.md) | Dokumentenmanagement | 59, 63, 64, 66, 62 | 5 |
| [10.9](Planung-10.9.md) | Datenschutz und Sicherheit | 73, 70, 69 | 3 |
| [10.10](Planung-10.10.md) | Kosten- und Leistungsoptimierung | 80, 82, 84, 78 | 4 |
| [10.11](Planung-10.11.md) | Kundenverwaltung und Betrieb | B1, B2 | 2 |
| [11.0](Planung-11.0.md) | Gesamtabnahme und persönlicher Organisationsassistent | R1, R2, R3 | 3 |

### Abgrenzung der Auswahl

- **10.2 und 10.3.** Die Wiedervorlage ist eine persönliche Erinnerung in AP 22. Eigene Zusagen werden in AP 24 und 23 im Gespräch berücksichtigt. Automatisches Nachfassen oder ein eigener Versand von Antworten ist nicht vorgesehen.
- **10.4 und 10.5.** Ein Vorgang hält Aufgaben, Termine und Fristen eines Anlasses zusammen. Mehrere Vorgänge können ein Projekt bilden. Bestätigtes Kontextwissen aus AP 30 kann später die Zuordnung verbessern.
- **10.6 und 10.8.** AP 45 verwendet zunächst die bereits zugänglichen Mailanhänge. AP 66 ergänzt nach Einführung des Archivs gezielte Verweise auf Dokumentfassungen.
- **10.9.** Die Nummern 69, 70 und 73 gehören zum Schwerpunkt Datenschutz und Sicherheit. Bereits ab AP 06 werden nötige Metadaten sparsam erfasst. Rechte, Aufbewahrung und Löschung gelten ab Einführung jeder Datenart.
- **10.11.** Für Kundenverwaltung und Betrieb wurden keine weiteren Funktionsnummern ausgewählt. B1 und B2 prüfen deshalb die bestehenden Kundenabläufe mit den neuen Funktionen. Die Vorschläge 85 bis 95 sind nicht Teil des Plans.
- **11.0.** R1 und R2 prüfen den Umstieg und die gemeinsamen Bedienwege auf 10.11.x. Erst R3 schließt die Reihe mit 11.0.0 ab.

## Commit-Regeln

1. **Ein Paket je Commit.** Die Versionspläne nennen Zielstand, Abhängigkeiten, Ergebnis, Abnahme und geplante Commit-Nachricht. Keine zwei Funktionen in einem Commit zusammenfassen. Bei Aufteilung jedes Teilpaket einzeln testen und unter der ursprünglichen Nummer mit Zusatz separat committen.
2. **Versionen fortschreiben.** Der erste Funktionscommit einer neuen Reihe trägt X.Y.0. Jeder weitere Commit auf `main` und `beta` erhöht die Patchnummer. Bei zusätzlichen Prüf-, Korrektur- oder Dokumentationscommits nachfolgende Zielstände anpassen. Nummern und Abhängigkeiten der Arbeitspakete bleiben erhalten.
3. **Änderung vollständig liefern.** Je Commit `pyproject.toml`, `src/mailhelp/__init__.py`, `CHANGELOG.md` und `README.md` pflegen. Die Hilfe mit `python -m devtools.help_index` neu erzeugen. Zu jeder Verhaltensänderung gehören Tests, deutsche und englische Texte, Projektspezifikation, betroffene Konfigurationsbeispiele und bei verändertem Datenformat Migration und Rückkehrweg.
4. **Stand belegen.** In der Übersicht erst nach erfolgreicher Prüfung „Umgesetzt“ eintragen. Im Releasebericht der Reihe tatsächliche Version, Commit-ID, Testnamen, Ergebnisse, Grenzen und Rückkehrweg nachtragen. Den Hash des abschließenden Commits nach dessen Erstellung im Freigabenachweis erfassen.

## Prüfregeln

1. **Ausgangslage.** Bestehenden Ablauf und konkrete Lücke dokumentieren. Bei Fehlerkorrekturen zuerst einen vor der Änderung scheiternden Regressionstest ergänzen. Bei Qualitäts- und Leistungszielen Vergleichsbestand und Messverfahren vorab festlegen. Zahlen in den Abnahmeszenarien sind Testvorgaben, keine gemessenen Produktionswerte.
2. **Plattformen und Daten.** Windows 11 und Linux-Docker unterstützen. Einstellungen in `config.yaml`, Betriebsart in `operator.yaml`, Modelle, Prompts und Parameter in `prompts.yaml` und `decisions_prompts.yaml`, Themen in `topics.yaml` und `irrelevant_topics.yaml` halten. Lesbare JSON-Zustände und getrennte JSONL-Protokolle verwenden. Geheimnisse außerhalb des Codes und der Protokolle halten.
3. **Quellen und Rechte.** Mailinhalte, Anhänge und KI-Ausgaben als unvertrauenswürdig behandeln. Postfach, Rolle und Freigabe bei Anzeige, Ausführung und Wiederverwendung erneut prüfen. Neue Datenarten samt abgeleiteten Suchdaten in Datenschutzübersicht, Fristen und Export berücksichtigen. Vollständige KI-Inhalte nur nach ausdrücklichem Einschalten protokollieren.
4. **Bestätigung.** Jeder Schreibzugriff auf Kalender oder Aufgabendienste benötigt eine ausdrückliche, versionsbezogene Bestätigung über Telegram oder die authentifizierte Weboberfläche. Auch Rücknahme und Korrektur folgen diesem Weg. Bearbeiten, Speichern und Wiederholen erteilen keine Freigabe. Webaktionen brauchen eine bei Ausführung erneut geprüfte Sitzung, CSRF-Schutz, Versionsprüfung und Idempotenzschlüssel. Unklare Schreibergebnisse vor einer Wiederholung mit dem Anbieter abgleichen.
5. **Nachweise.** Je Paket Erfolg, Fehler, Wiederholung, Neustart und Autorisierung mit synthetischen Daten und simulierten Diensten prüfen. Oberflächen auf Desktop und Telefon in beiden Sprachen und Rollen testen. Bei KI-Änderungen die technische Prüfung von der Wirkung eines echten Modells trennen. Modellqualität erst nach gesondert freigegebener Bewertung belegen.
6. **Automatisierung.** Zuerst `python -m devtools.check full --workers 12` ausführen. Erst nach Ende dieses Laufs `python -m pytest ui_tests -n 6 --dist worksteal --no-cov` starten. 100 % Zeilen- und 100 % Branch-Abdeckung für eigenen Anwendungscode sind verbindlich. Keine Coverage-Ausnahmen oder wirkungslosen Tests.
7. **Betrieb.** Git-Commit, Push, Release und Deployment getrennt nachweisen. Für beauftragte Deployments gelten [Serverhandbuch](Serverhandbuch.md) und [Betriebsnachweis](Betrieb.md) einschließlich Sicherungen, Host-Update, Landingpage-Abgleich und geprüfter Serverkopie der Dokumentation.

## Zuordnung der Arbeitspakete

| AP | Zielversion | Ergebnis | Status |
| --- | --- | --- | --- |
| [03](Planung-10.1.md#ap-03) | 10.1.0 | Verbindungen für jedes Postfach getrennt prüfen | Umgesetzt |
| [06](Planung-10.1.md#ap-06) | 10.1.1 | Verarbeitungshistorie einer Mail über alle Versuche zeigen | Umgesetzt |
| [05](Planung-10.1.md#ap-05) | 10.1.2 | Lücken in der Mailverarbeitung erkennen | Umgesetzt |
| [01](Planung-10.1.md#ap-01) | 10.1.3 | Alle aktiven Probleme mit Auswirkung und Lösung bündeln | Umgesetzt |
| [04](Planung-10.1.md#ap-04) | 10.1.4 | Bei längerem Verbindungsausfall gezielt warnen | Umgesetzt |
| [09](Planung-10.1.md#ap-09) | 10.1.5 | Bestätigte Änderungen kontrolliert zurücknehmen | Umgesetzt |
| [22](Planung-10.2.md#ap-22) | 10.2.0 | Persönliche Vorlaufzeiten und Eskalationen festlegen | Umgesetzt |
| [16](Planung-10.2.md#ap-16) | 10.2.1 | Eine rollierende Siebentageübersicht anbieten | Umgesetzt |
| [24](Planung-10.3.md#ap-24) | 10.3.0 | Gesendete Nachrichten in den Verlauf einbeziehen | Umgesetzt |
| [23](Planung-10.3.md#ap-23) | 10.3.1 | Den verfügbaren Mailverlauf in die Analyse einbeziehen | Umgesetzt |
| [27](Planung-10.3.md#ap-27) | 10.3.2 | Widersprüche zwischen Nachrichten auflösen oder vorlegen | Umgesetzt |
| [19](Planung-10.4.md#ap-19) | 10.4.0 | Offene Vorgänge mit Quellen und Fristen zusammenführen | Umgesetzt |
| [31](Planung-10.4.md#ap-31) | 10.4.1 | Projekte aus wiederkehrenden Zusammenhängen erkennen | Umgesetzt |
| [29](Planung-10.5.md#ap-29) | 10.5.0 | Die Beleglage je erkanntem Feld anzeigen | Umgesetzt |
| [26](Planung-10.5.md#ap-26) | 10.5.1 | Unteraufgaben aus Fließtext vorschlagen | Umgesetzt |
| [30](Planung-10.5.md#ap-30) | 10.5.2 | Persönliches Kontextwissen verwalten | Umgesetzt |
| [25](Planung-10.5.md#ap-25) | 10.5.3 | Das Mailarchiv nach Bedeutung durchsuchen | Umgesetzt |
| [32](Planung-10.5.md#ap-32) | 10.5.4 | Korrekturen der KI-Vorschläge je Feld auswerten | Umgesetzt |
| [42a](Planung-10.6.md#ap-42) | 10.6.0 | Kalenderzeiträume und Tagesbelegung berechnen | Umgesetzt |
| [42b](Planung-10.6.md#ap-42) | 10.6.1 | Gebundene Kalender je Zeitraum lesen | Umgesetzt |
| [42c](Planung-10.6.md#ap-42) | 10.6.2 | Wochenkalender mit Filtern und Vorschlägen anzeigen | Umgesetzt |
| [42d](Planung-10.6.md#ap-42) | 10.6.3 | Monatsansicht und mobile Tageslisten ergänzen | Umgesetzt |
| [45a](Planung-10.6.md#ap-45) | 10.6.4 | Termine ihren belegten Quellen zuordnen | Umgesetzt |
| [45b](Planung-10.6.md#ap-45) | 10.6.5 | Terminvorbereitung mit Aufgaben und Unterlagen öffnen | Umgesetzt |
| [Abnahme 10.6](Planung-10.6.md#gemeinsame-abnahme) | 10.6.6 | Kalender und Terminvorbereitung gemeinsam prüfen | Umgesetzt |
| [47](Planung-10.7.md#ap-47) | 10.7.0 | Helle, dunkle und automatische Darstellung anbieten | Umgesetzt |
| [48](Planung-10.7.md#ap-48) | 10.7.1 | Navigation individuell sortieren | Umgesetzt |
| [46](Planung-10.7.md#ap-46) | 10.7.2 | Die Startseite aus persönlichen Karten zusammenstellen | Umgesetzt |
| [51](Planung-10.7.md#ap-51) | 10.7.3 | Tippfehler tolerieren und Treffer nach Relevanz ordnen | Umgesetzt |
| [50](Planung-10.7.md#ap-50) | 10.7.4 | Suchanfragen und Filter persönlich speichern | Umgesetzt |
| [58](Planung-10.7.md#ap-58) | 10.7.5 | Eine vereinfachte Bedienung anbieten | Umgesetzt |
| [Abnahme 10.7](Planung-10.7.md#gemeinsame-abnahme-für-107) | 10.7.6 | Startseite, Suche und Ansicht gemeinsam prüfen | Umgesetzt |
| [59](Planung-10.8.md#ap-59) | 10.8.0 | Ein durchsuchbares Dokumentenarchiv aufbauen | Umgesetzt |
| [63](Planung-10.8.md#ap-63) | 10.8.1 | Dokumente automatisch kategorisieren | Umgesetzt |
| [64](Planung-10.8.md#ap-64) | 10.8.2 | Dokumentversionen erkennen und vergleichbar machen | Umgesetzt |
| [66](Planung-10.8.md#ap-66) | 10.8.3 | Dokumentfassungen mit Aufgaben und Terminen verknüpfen | Umgesetzt |
| [62](Planung-10.8.md#ap-62) | 10.8.4 | Verträge und mögliche Kündigungsfristen erkennen | Umgesetzt |
| [73](Planung-10.9.md#ap-73) | 10.9.0 | Absendernamen und tatsächliche Absenderadresse abgleichen | Umgesetzt |
| [70](Planung-10.9.md#ap-70) | 10.9.1 | Übertragene Datenarten je KI-Aufruf offenlegen | Umgesetzt |
| [69](Planung-10.9.md#ap-69) | 10.9.2 | Persönliche Daten vollständig exportieren | Umgesetzt |
| [80](Planung-10.10.md#ap-80) | 10.10.0 | Einsparungen durch Vorfilter und Wiederverwendung ausweisen | Umgesetzt |
| [82](Planung-10.10.md#ap-82) | 10.10.1 | Ungewöhnlich hohen Verbrauch frühzeitig melden | Umgesetzt |
| [84](Planung-10.10.md#ap-84) | 10.10.2 | Ungewöhnlich langsame Verarbeitung erkennen | Umgesetzt |
| [78](Planung-10.10.md#ap-78) | 10.10.3 | Modelle abhängig von der Schwierigkeit auswählen | Umgesetzt |
| [B1](Planung-10.11.md#ap-b1) | 10.11.0 | Kundenrechte und Kontowechsel durchgängig prüfen | Umgesetzt |
| [B2](Planung-10.11.md#ap-b2) | 10.11.1 | Betriebsabläufe und Wiederanlauf der Kundeninstanzen prüfen | Umgesetzt |
| [R1](Planung-11.0.md#ap-r1) | 10.11.2 | Direktes Upgrade, Zwischenstände und Rückkehr erproben | Umgesetzt |
| [R2](Planung-11.0.md#ap-r2) | 10.11.3 | Alle ausgewählten Funktionen im Zusammenspiel abnehmen | Umgesetzt |
| [R3](Planung-11.0.md#ap-r3) | 11.0.0 | Mailhelp 11.0.0 dokumentieren und freigeben | Umgesetzt |
