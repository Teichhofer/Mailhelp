# Mailhelp 10.0 – Gesamtabnahme

## R1 – Upgrade und Rückkehr

`python -m tests.scenarios.upgrade_10` erzeugt synthetische Bestände mit den historischen Quellen
9.8.13 (`5b7d3a4b`) und 9.14.1 (`2492cbe1`). Die direkte und die schrittweise Probe verwenden
getrennte Kopien. Zwischenstände sind 9.9.9, 9.10.10, 9.11.8, 9.12.4 und 9.13.5. Jeder Stand liest
die Daten nach einem Prozessneustart. Ein offener Bestätigungsauftrag, Vorschlag und Version,
Entwurf, Fristen und die Rollen Kunde und Betreiber bleiben erhalten. Alle vier Wiederherstellungen
bestanden mit dem ursprünglichen Programm und der Prüfsumme des JSON-Bestands.

Die Migrationen laufen im Speicher und ersetzen genau eine Datei atomar. `tests/upgrade/test_upgrade_10.py`
unterbricht vor und nach dem Ersetzen für jede ältere Mail-, Rückfrage- und Vorschlagsversion.
Eine absichtlich inkompatible Kopie wird isoliert. Die Wiederherstellung aus einer getrennten,
geprüften Sicherung gleicht eine verlorene Anbieterantwort ab. Der simulierte Anbieter bleibt über
die Rückkehr hinweg bestehen und sieht genau eine Anlage.

## R2 – Durchgängige Abläufe und Störungen

R1 wurde als `b207694a` gespeichert. Unter Ubuntu in Docker 29.1.3 bestanden 46 Tests
mit gesperrtem Netzwerk und schreibgeschütztem Quellstand. Die Auswahl umfasst
`test_acceptance_99`, `test_inline_edit_910`, `test_joint_acceptance_911`,
`test_joint_acceptance_912`, `test_month_913`, `test_privacy_914`,
`test_upgrade_10` und `test_acceptance_10` aus den Testverzeichnissen.

Der neue End-to-End-Test kombiniert beide Rollen mit Deutsch und Englisch. Ein eingebettetes
Skript bleibt Text. Nach der Webbearbeitung auf Version 2 bleibt der Telegram-Klick für Version 1
wirkungslos. Auch der nach Auftragserteilung widerrufenen Sitzung gelingt kein Schreibzugriff.
Erst die frische explizite Bestätigung von Version 2 in Telegram erzeugt einen Eintrag,
auch wenn derselbe Knopf erneut betätigt wird. Alle Anbieter sind simuliert.

Die lokale Windows-Gesamtprüfung auf 9.14.3 bestand mit `python -m devtools.check full --workers 12`
(8.054 bestanden, 1 übersprungen, 22 Warnungen, danach 5 Lasttests, 100 % Zeilen und Zweige).
Der erste Lauf beanstandete eine fehlende e2e-Markierung. Nach Ergänzung bestand der gesamte Lauf.
Danach bestanden mit `python -m pytest ui_tests -n 6 --dist worksteal --no-cov` 1.147 Browsertests
einschließlich Desktop und mobiler Ansichten. 234 übersprungen, JavaScript-Blockabdeckung 100 %.

## R3 – Freigabe vom 21. Dezember 2026

R2 ist `b5692872`. 10.0 bündelt die sechs geprüften Reihen und führt gegenüber 9.14.3
keine zusätzliche Datenmigration und keine neuen Schreibrechte ein. Die nachstehende Liste
ordnet jede Nummer aus dem Gesamtplan dem ersten Funktionscommit zu. Der Versionslink führt
zum jeweiligen Abnahmebericht. Die Testdatei ist jeweils ein Beispiel aus dem Commit.

| AP | Funktion | Nachweis | Commit | Test |
| --- | --- | --- | --- | --- |
| 01 | Abgelaufene Google-Anmeldungen erkennen | [9.9.0](Release-9.9.md) | `a2ba8196` | `test_google_sign_in_99.py` |
| 09 | Kalender und Aufgabenlisten prüfen | [9.9.1](Release-9.9.md) | `b4bb7cd1` | `test_target_check_99.py` |
| 04 | Fehler mit konkretem nächsten Schritt erklären | [9.9.2](Release-9.9.md) | `60e47517` | `test_diagnosis_99.py` |
| 07 | Fehler nach Ursache gruppieren | [9.9.3](Release-9.9.md) | `7215f772` | `test_failure_groups_99.py` |
| 08 | Wiederholbarkeit innerhalb der Löschfristen sichern | [9.9.4](Release-9.9.md) | `bd19800c` | `test_retry_after_retention_99.py` |
| 02 | Betroffene Mails nach Wiederherstellung erneut prüfen | [9.9.5](Release-9.9.md) | `b58e97fa` | `test_recovery_99.py` |
| 03 | Statusbanner sofort aktualisieren | [9.9.6](Release-9.9.md) | `ee81800d` | `test_status_refresh_99.py` |
| 10 | Hintergrundprozesse überwachen | [9.9.7](Release-9.9.md) | `92196135` | `test_worker_watch_99.py` |
| 05 | Selbsttest nach Updates ausführen | [9.9.8](Release-9.9.md) | `fe10b715` | `test_update_check_99.py` |
| 14 | Verbindungsstatus einheitlich darstellen | [9.10.0](Release-9.10.md) | `ac8f27e6` | `test_connection_state_910.py` |
| 13 | Verbindungen zentral verwalten | [9.10.1](Release-9.10.md) | `33877d18` | `test_connections_910.py` |
| 15 | Aus jedem Banner zur passenden Lösung führen | [9.10.2](Release-9.10.md) | `7e0cb8d8` | `test_banner_targets_910.py` |
| 12 | Häufige Einstellungen zuerst zeigen | [9.10.3](Release-9.10.md) | `2cf4d295` | `test_settings_common_910.py` |
| 20 | Ersteinrichtung mit Fortschritt führen | [9.10.4](Release-9.10.md) | `d8d80db0` | `test_setup_progress_910.py` |
| 16 | Ergebnisse ohne Neuladen aktualisieren | [9.10.5](Release-9.10.md) | `233fd323` | `test_live_results_910.py` |
| 11 | Persönliche Tagesübersicht auf der Startseite anzeigen | [9.10.6](Release-9.10.md) | `44e4b3cd` | `test_day_overview_910.py` |
| 17 | Mails gezielt per Checkbox auswählen | [9.10.7](Release-9.10.md) | `690021b1` | `test_failure_selection_910.py` |
| 19 | Globale Suche über vier Bereiche anbieten | [9.10.8](Release-9.10.md) | `83823c13` | `test_global_search_910.py` |
| 21 | Vorschläge direkt in der Liste bearbeiten | [9.10.9](Release-9.10.md) | `e5db1c19` | `test_inline_edit_910.py` |
| 24 | Zusammengehörige Mailverläufe erkennen | [9.11.0](Release-9.11.md) | `f3e539e8` | `test_threads_911.py` |
| 28 | Terminverschiebungen dem bestehenden Termin zuordnen | [9.11.1](Release-9.11.md) | `babd3be2` | `test_invitation_match_911.py` |
| 29 | Absagen als Löschvorschlag erkennen | [9.11.2](Release-9.11.md) | `63594e09` | `test_cancellations_911.py` |
| 31 | Persönliche KI-Anweisungen verwalten | [9.11.3](Release-9.11.md) | `fbf6a5d4` | `test_instructions_911.py` |
| 32 | Aus Nutzerentscheidungen bessere Regeln ableiten | [9.11.4](Release-9.11.md) | `ea41c350` | `test_learned_rules_911.py` |
| 33 | Fragen zum eigenen Mailarchiv beantworten | [9.11.5](Release-9.11.md) | `fd3d8f54` | `test_archive_questions_911.py` |
| 36 | Kalendertag vor der Übernahme anzeigen | [9.12.0](Release-9.12.md) | `4afcb882` | `test_calendar_day_preview_912.py` |
| 44 | Duplikate trotz anderer Formulierungen erkennen | [9.12.1](Release-9.12.md) | `2ccaece4` | `test_possible_duplicates_912.py` |
| 39 | Erinnerungen nach Terminart vorschlagen | [9.12.2](Release-9.12.md) | `e683563b` | `test_reminder_plan_912.py` |
| 42 | Komplexe Aufgaben in Unteraufgaben gliedern | [9.12.3](Release-9.12.md) | `a59be3ef` | `test_step_writing_912.py` |
| 47 | Irrelevante Mails vor dem KI-Aufruf erkennen | [9.13.0](Release-9.13.md) | `780a3d43` | `test_prefilter_pipeline.py` |
| 48 | Gültige Analyseergebnisse wiederverwenden | [9.13.1](Release-9.13.md) | `dda50378` | `test_reuse_913.py` |
| 50 | Monatsverbrauch und Kosten prognostizieren | [9.13.2](Release-9.13.md) | `a6720fb9` | `test_usage_page.py` |
| 53 | Fortschritt beim Mailabruf anzeigen | [9.13.3](Release-9.13.md) | `6b98e1a0` | `test_progress_913.py` |
| 60 | Datenschutz-Dashboard mit Löschfristen bereitstellen | [9.14.0](Release-9.14.md) | `e260d1d5` | `test_privacy_914.py` |

## Upgrade und Konfiguration

1. Bisherige Version, Image-ID, Compose-Dateien, aktive Konfiguration, Daten und laufende Aufträge erfassen.
   Alle beteiligten Dienste für die konsistente Sicherung anhalten. Geheimnisse getrennt schützen.
   Archiv und Prüfsummen prüfen und eine isolierte Kopie für die Leseprobe verwenden.
2. Paket und Image aus dem freigegebenen Git-Commit bauen. Für Windows Python 3.12 verwenden.
   [Beispielkonfiguration](../config.example.yaml), [Prompts](../prompts.yaml) und
   [Entscheidungsvorlagen](../decisions_prompts.yaml) mit der aktiven Konfiguration vergleichen.
   Lokale Anpassungen erhalten. Neue Modellfunktionen benötigen die dafür vorgesehenen Vorlagen.
3. `mailhelp --config-directory <Verzeichnis> --check` ausführen. Beide Hilfesprachen,
   den lesenden Zustandscheck und die neue Version prüfen. Erst dann gemäß
   [Serverhandbuch](Serverhandbuch.md) wechseln. Danach Selbsttest, HTTPS, Anmeldung, Rollen,
   Warteschlangen, Fehler und aktive Images prüfen. Der [Betriebsnachweis](Betrieb.md)
   hält nach erfolgreicher Auslieferung Commit, Prüfsummen und Rückkehrpunkt fest.

## Grenzen und Rückkehr

- Die Abnahme verwendet simulierte externe Dienste. Es wurden keine echten Termine oder Aufgaben
  zu Testzwecken geschrieben. Die Docker-Probe deckt die ausgewählten Abläufe ab. Die vollständige
  Browserprüfung lief unter Windows.
- Der Analyseindex ist flüchtig. Prognosen beruhen auf bisherigen Tageswerten. Die Datenschutzansicht
  kennt keine Frist externer Backups. Einzelheiten stehen in den verlinkten Berichten.
- Bei Fehlern die Verarbeitung anhalten, den neuen Zustand separat sichern und zwischenzeitlich
  erfolgte externe Aktionen und Journalbuchungen abgleichen. Alte Programme können neuere Felder
  ablehnen, insbesondere die Newsletterregel ab 9.13. Die passenden alten Compose-Dateien und
  geprüften Sicherungen in einer getrennten Umgebung mit dem vorherigen Image testen. Neuere
  Schreibresultate und Berechtigungsänderungen übernehmen, bevor die Verarbeitung wieder startet.
  Bei ungeklärtem Ergebnis keine Wiederholung auslösen.

## Ausgelieferter Stand

R3 ist `7d5c3b849cb6936626a05f79a05284e31df70d72`. Der vollständige Lauf für 10.0.0
bestätigte die obigen Windows-Ergebnisse mit 100 % Zeilen-, Zweig- und JavaScript-Abdeckung.
Alle 46 ausgewählten Linux-Docker-Tests bestanden erneut. Die Pakete entstanden mit
`python -m hatchling build` im sauberen Arbeitsverzeichnis. SHA-256 der Artefakte:

| Artefakt | SHA-256 |
| --- | --- |
| Wheel | `1a20042bf0a4e6e4b665969c9860aeeaadd31f0f9c4685ee714e52572f9cea89` |
| sdist | `da3d9598be6a3e9d306fd325b313e14dd53f60c45aadc85ab2d526aeb68cd748` |
| Server-Quellarchiv | `eb1191905a6eab3e586a33ae1ba762973004e3c42efc3116fe86c58992f975a5` |
| Docker-Image-ID | `ab8d77be2d1ed042bba44b2e1fea810bda29be5845076d6e6c483ac59edb4ce5` |
