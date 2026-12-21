# Mailhelp von 9.8.13 bis 10.0

**Planungsstand 18. Dezember 2026** · [Entwicklungsregeln](../AGENTS.md) · [Projektspezifikation](../Mailhelp-Projektspezifikation.md)

Die Auswahl umfasst **34 Funktionen in 34 eigenen Arbeitspaketen**. Drei weitere Pakete bereiten die Freigabe von 10.0 vor. Damit sind **37 getrennte Commits** vorgesehen. Der Umsetzungsstand je Paket steht in der Tabelle unten.

Die AP-Nummer entspricht der ursprünglichen Funktionsnummer. Die unnummerierte Zeile „Persönliche KI-Anweisungen“ ist AP 31. Lücken entsprechen bewusst ausgelassenen Vorschlägen. Die Reihenfolge innerhalb einer Version berücksichtigt fachliche Abhängigkeiten.

## Versionsfolge

| Plan | Schwerpunkt | Funktionspakete | Geplante Commits |
| --- | --- | --- | ---: |
| [9.9](Planung-9.9.md) | Stabilität und Zuverlässigkeit | 01, 09, 04, 07, 08, 02, 03, 10, 05 | 9 |
| [9.10](Planung-9.10.md) | Bedienung und Navigation | 14, 13, 15, 12, 20, 16, 11, 17, 19, 21 | 10 |
| [9.11](Planung-9.11.md) | KI und Mailzusammenhänge | 24, 28, 29, 31, 32, 33 | 6 |
| [9.12](Planung-9.12.md) | Kalender und Aufgaben | 36, 44, 39, 42 | 4 |
| [9.13](Planung-9.13.md) | Kosten und Geschwindigkeit | 47, 48, 50, 53 | 4 |
| [9.14](Planung-9.14.md) | Datenschutz und Aufbewahrung | 60 | 1 |
| [10.0](Planung-10.0.md) | Gesamtabnahme und Freigabe | Freigabe R1–R3 | 3 |

**Warum diese Reihenfolge?** Die Diagnose in 9.9 liefert der Oberfläche ab 9.10 verlässliche Zustände. Mailverläufe aus 9.11 helfen in 9.12 bei der Zuordnung ähnlicher Termine. Die Wiederverwendung von Ergebnissen in 9.13 muss Änderungen an Regeln, Quellen und Rechten berücksichtigen. 9.14 zeigt anschließend die Aufbewahrung aller Datenarten. Löschfristen gelten bereits bei Einführung jeder Funktion.

## Commit-Regeln

- Jedes Arbeitspaket erhält einen eigenen Commit mit seiner AP-Nummer. Keine Zusammenfassung mehrerer Funktionen in einem Commit, auch nicht beim Zusammenführen von Branches.
- Größere Pakete dürfen in zusätzliche einzeln prüfbare Teilpakete zerlegt werden. Jedes erhält einen eindeutig zugeordneten Commit. Bei weiteren Commits nachfolgende Patchstände anpassen und die AP-Nummer beibehalten.
- Die Versionen sind Zielstände nach dem bisherigen Muster ab X.Y.0. Beim Start einer Versionsreihe den Versionswechsel ausdrücklich einplanen. Innerhalb der Reihe erhält jeder weitere Commit auf main und beta die nächste freie Patchnummer. In jedem Commit pyproject.toml und src/mailhelp/__init__.py synchronisieren, CHANGELOG.md und README.md pflegen und die Hilfe neu erzeugen.
- Für 10.0 liegen die beiden Vorbereitungscommits R1 und R2 noch auf 9.14.x. R3 markiert erst nach bestandener Abnahme den Wechsel auf 10.0.0. Die Versionsfolge ist ein Vorschlag. Die Übersicht unten ordnet jeden Commit genau einem Paket zu.
- Die Umsetzung eines Pakets umfasst Code, Tests, erforderliche Migration, deutsche und englische Texte, Spezifikation und betroffene Konfigurationsbeispiele. Änderungen an der Servereinrichtung gemäß Serverhandbuch separat prüfen und dokumentieren.

## Prüfregeln

1. **Ausgangslage belegen.** Bestehenden Ablauf und Lücke vor dem Umbau festhalten. Für Bugfixes zuerst einen reproduzierbaren, vor der Änderung scheiternden Regressionstest ergänzen. Für Verbesserungen messbare Ausgangswerte und den Vergleich nach der Änderung festhalten.
2. **Grenzen einhalten.** Python unter Windows 11 und Docker auf Linux. Modelle, Prompts und Parameter in `prompts.yaml` und `decisions_prompts.yaml`, Themen in `topics.yaml` und `irrelevant_topics.yaml`, Einstellungen in `config.yaml`, Betriebsart in `operator.yaml`. Geheimnisse separat halten. Lesbare JSON-Zustände und getrennte JSONL-Protokolle verwenden.
3. **Daten und Freigaben schützen.** Mailtexte und Modellausgaben sind unvertrauenswürdig. Keine Zugangsdaten protokollieren. Vollständige KI-Inhalte nur nach ausdrücklichem Einschalten. Jede Änderung an Kalendern oder Aufgaben braucht vor dem Schreiben eine ausdrückliche, versionsbezogene Bestätigung über Telegram oder die authentifizierte Weboberfläche. Bearbeiten, Speichern, automatische Wiederholung und KI-Anweisungen erteilen keine Freigabe.
4. **Wiederholung absichern.** Webaktionen erfordern CSRF-Schutz, Versionsprüfung, Idempotenzschlüssel und eine bei Ausführung erneut geprüfte Sitzung. Bei unklarem Schreibergebnis erst mit dem Anbieter abgleichen. Pro Paket Erfolg, Fehler, Wiederholung, Neustart und Autorisierung mit synthetischen Daten und simulierten Diensten prüfen.
5. **Automatisiert prüfen.** Zuerst `python -m devtools.check full --workers 12`, nach Abschluss `python -m pytest ui_tests -n 6 --dist worksteal --no-cov`. Beide Läufe zeitlich trennen. 100 % Zeilen- und 100 % Branch-Abdeckung sind verbindlich. Keine Ausnahmen zur Umgehung der Prüfung.
6. **Ergebnisse festhalten.** Im jeweiligen Releasebericht pro AP Testnamen, Ergebnis, tatsächlichen Commit-Hash, bekannte Grenzen und Rückkehrweg ergänzen. Ein Paket erst nach erfolgreicher Prüfung als abgeschlossen markieren. Deployment und Git-Sicherung getrennt nachweisen.

## Zuordnung der Arbeitspakete

| AP | Zielversion | Funktion oder Freigabeschritt | Status |
| --- | --- | --- | --- |
| [01](Planung-9.9.md#ap-01) | 9.9.0 | Abgelaufene Google-Anmeldungen erkennen | Umgesetzt |
| [09](Planung-9.9.md#ap-09) | 9.9.1 | Kalender und Aufgabenlisten prüfen | Umgesetzt |
| [04](Planung-9.9.md#ap-04) | 9.9.2 | Fehler mit konkretem nächsten Schritt erklären | Umgesetzt |
| [07](Planung-9.9.md#ap-07) | 9.9.3 | Fehler nach Ursache gruppieren | Umgesetzt |
| [08](Planung-9.9.md#ap-08) | 9.9.4 | Wiederholbarkeit innerhalb der Löschfristen sichern | Umgesetzt |
| [02](Planung-9.9.md#ap-02) | 9.9.5 | Betroffene Mails nach Wiederherstellung erneut prüfen | Umgesetzt |
| [03](Planung-9.9.md#ap-03) | 9.9.6 | Statusbanner sofort aktualisieren | Umgesetzt |
| [10](Planung-9.9.md#ap-10) | 9.9.7 | Hintergrundprozesse überwachen | Umgesetzt |
| [05](Planung-9.9.md#ap-05) | 9.9.8 | Selbsttest nach Updates ausführen | Umgesetzt |
| [14](Planung-9.10.md#ap-14) | 9.10.0 | Verbindungsstatus einheitlich darstellen | Umgesetzt |
| [13](Planung-9.10.md#ap-13) | 9.10.1 | Verbindungen zentral verwalten | Umgesetzt |
| [15](Planung-9.10.md#ap-15) | 9.10.2 | Aus jedem Banner zur passenden Lösung führen | Umgesetzt |
| [12](Planung-9.10.md#ap-12) | 9.10.3 | Häufige Einstellungen zuerst zeigen | Umgesetzt |
| [20](Planung-9.10.md#ap-20) | 9.10.4 | Ersteinrichtung mit Fortschritt führen | Umgesetzt |
| [16](Planung-9.10.md#ap-16) | 9.10.5 | Ergebnisse ohne Neuladen aktualisieren | Umgesetzt |
| [11](Planung-9.10.md#ap-11) | 9.10.6 | Persönliche Tagesübersicht auf der Startseite anzeigen | Umgesetzt |
| [17](Planung-9.10.md#ap-17) | 9.10.7 | Mails gezielt per Checkbox auswählen | Umgesetzt |
| [19](Planung-9.10.md#ap-19) | 9.10.8 | Globale Suche über vier Bereiche anbieten | Umgesetzt |
| [21](Planung-9.10.md#ap-21) | 9.10.9 | Vorschläge direkt in der Liste bearbeiten | Umgesetzt |
| [24](Planung-9.11.md#ap-24) | 9.11.0 | Zusammengehörige Mailverläufe erkennen | Umgesetzt |
| [28](Planung-9.11.md#ap-28) | 9.11.1 | Terminverschiebungen dem bestehenden Termin zuordnen | Umgesetzt |
| [29](Planung-9.11.md#ap-29) | 9.11.2 | Absagen als Löschvorschlag erkennen | Umgesetzt |
| [31](Planung-9.11.md#ap-31) | 9.11.3 | Persönliche KI-Anweisungen verwalten | Umgesetzt |
| [32](Planung-9.11.md#ap-32) | 9.11.4 | Aus Nutzerentscheidungen bessere Regeln ableiten | Umgesetzt |
| [33](Planung-9.11.md#ap-33) | 9.11.5 | Fragen zum eigenen Mailarchiv beantworten | Umgesetzt |
| [36](Planung-9.12.md#ap-36) | 9.12.0 | Kalendertag vor der Übernahme anzeigen | Umgesetzt |
| [44](Planung-9.12.md#ap-44) | 9.12.1 | Duplikate trotz anderer Formulierungen erkennen | Umgesetzt |
| [39](Planung-9.12.md#ap-39) | 9.12.2 | Erinnerungen nach Terminart vorschlagen | Umgesetzt |
| [42](Planung-9.12.md#ap-42) | 9.12.3 | Komplexe Aufgaben in Unteraufgaben gliedern | Umgesetzt |
| [47](Planung-9.13.md#ap-47) | 9.13.0 | Irrelevante Mails vor dem KI-Aufruf erkennen | Umgesetzt |
| [48](Planung-9.13.md#ap-48) | 9.13.1 | Gültige Analyseergebnisse wiederverwenden | Umgesetzt |
| [50](Planung-9.13.md#ap-50) | 9.13.2 | Monatsverbrauch und Kosten prognostizieren | Umgesetzt |
| [53](Planung-9.13.md#ap-53) | 9.13.3 | Fortschritt beim Mailabruf anzeigen | Umgesetzt |
| [60](Planung-9.14.md#ap-60) | 9.14.0 | Datenschutz-Dashboard mit Löschfristen bereitstellen | Umgesetzt |
| [R1](Planung-10.0.md#ap-r1) | 9.14.2 | Upgrade und Rückkehr proben | Umgesetzt |
| [R2](Planung-10.0.md#ap-r2) | 9.14.3 | Durchgängige Bedienwege und Störungen abnehmen | Umgesetzt |
| [R3](Planung-10.0.md#ap-r3) | 10.0.0 | Release dokumentieren und freigeben | Umgesetzt |
