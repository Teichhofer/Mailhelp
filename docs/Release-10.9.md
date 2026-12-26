# Mailhelp 10.9 – Datenschutz und Sicherheit

Lokaler Stand 10.9.2 vom 26. Dezember 2026 · [Plan](Planung-10.9.md) · [Bedienung](Bedienung.md#datenschutz-und-export)

Die Reihe baut auf dem lokalen Arbeitsstand 10.8.4 auf. Alle drei Pakete liegen im Arbeitsverzeichnis.
Für keines liegt ein Commit vor. Kein Push oder Deployment.

## Arbeitspakete

| Paket | Ziel | Nachweis | Grenze |
| --- | --- | --- | --- |
| 73 | 10.9.0 | `test_check_before_cancellation`, `test_known_alias_similar_name_and_unknown_sender` | Vergleich freigegebener instanzweiter Aliase, keine Absenderauthentifizierung. |
| 70 | 10.9.1 | `test_data_types_and_receipts`, `test_old_metrics_keep_missing_evidence_visible` | Keine Rekonstruktion fehlender Metadaten. Laufende Versuche sind im Speicher sichtbar. |
| 69 | 10.9.2 | `test_zip_and_checksums`, `test_revocation_during_build`, `test_cancel_expiry_and_failure` | ZIP-Erstellung im Arbeitsspeicher. Rohprotokolle, Zugangsdaten und interne Autorisierungsdaten bleiben ausgeschlossen. |

[Python-Szenarien](../tests/web/test_privacy_109.py) · [Browserprüfung](../ui_tests/test_ui_privacy_109.py)

## Lokale Prüfung unter Windows

Am 26. Dezember 2026 erzeugte `python -m devtools.check full --workers 12` das Quellpaket und Wheel
für 10.9.2. 8.573 Tests bestanden, einer wurde übersprungen. 58.172 Anweisungen und 16.014 Zweige
waren vollständig abgedeckt. Alle fünf getrennten Lasttests bestanden. Nach zwei Überschreitungen
des 500-ms-Budgets prüft die Übersicht identische Absender je Darstellungsart einmal pro Aufbau.
Der Regressionstest `test_repeated_sender_checked_once_per_overview` prüft auch den Wechsel der
freigegebenen Zuordnung. Mit 2.000 Mails lagen Median und Maximum zuletzt bei 481 und 747 ms.
Der Abstand zur Median-Grenze ist gering. Eine zuvor verdrängte Hilfeantwort und ein vom Wochentag
abhängiger Archivtest wurden korrigiert.

Die gemeinsame Abnahme verwendet zwei getrennte Instanzen mit gleichem Anzeigenamen. Die Tests
prüfen abweichende Absender, KI-Nachweise und getrennte ZIP-Inhalte sowie den Entzug von Sitzung
und Postfach während der Erstellung. Der synthetische Export belegt alle 20 Kategorien, vergleicht
die Anzahl der Datensätze, prüft Verweise und SHA-256-Prüfsummen und weist ein fehlendes Original aus.
Die ZIP-Datei ist unverschlüsselt und muss nach dem Download geschützt aufbewahrt werden.
Keine Linux-Docker-Prüfung und kein Zugriff auf produktive Dienste.

Die getrennte Browserprüfung mit `python -m pytest ui_tests -n 6 --dist worksteal --no-cov`
ergab 1.291 bestandene und 234 übersprungene Tests bei 100 % JavaScript-Blockabdeckung.
Die sechs neuen Fälle prüfen Absenderhinweise, Bedienbarkeit und ZIP-Download per Tastatur
auf drei Bildschirmgrößen mit deutscher und englischer Oberfläche im hellen bzw. dunklen Modus.

## Rückkehr

Vor dem Wechsel Daten, Konfiguration und Messjournal geschützt sichern. Für AP 73 bleiben
bestehende Kontexteinträge unverändert. AP 70 ergänzt die optionalen Felder `data_types`
und `transfer` je Messzeile. Alte Zeilen bleiben lesbar. Für die Rückkehr auf 10.8.4
Mailhelp anhalten, das neue Journal separat sichern und die gesicherte alte Fassung
wiederherstellen. Der alte Leser weist unbekannte Felder zurück. AP 69 benötigt keine
neue Zustandsdatei. Beim Neustart verfallen ausstehende Exportanforderungen.
Nach Rückkehr Mailansicht und Messdaten prüfen. Eine praktische Rückkehr wurde nicht durchgeführt.
