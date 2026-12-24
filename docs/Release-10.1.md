# Mailhelp 10.1 – Stabilität, Fehlerbehandlung und Überwachung

Stand 24. Dezember 2026 · [Versionsplan](Planung-10.1.md) · [Bedienung](Bedienung.md) · [Gesamtplan](Planung-bis-11.0.md)

Die Reihe baut auf 10.0.2 auf. Die Abnahme verwendet synthetische Nachrichten, lokale Browser und simulierte Anbieter. Die Ergebnisse beziehen sich auf den lokalen Quellstand. Ein Produktivbetrieb ist damit nicht belegt.

## Arbeitspakete

| Paket | Stand und Commit | Abnahme und Grenze |
| --- | --- | --- |
| [03](Planung-10.1.md#ap-03) | 10.1.0 · `8334499d` | [Postfachprüfung](../tests/web/test_mailbox_101.py) prüft Anmeldung, Ordnerzugriff, Zeitlimit, letzten Erfolg und einen Wechsel der Konfigurationsversion. Der Nachweis gilt für die geprüfte Fassung. |
| [06](Planung-10.1.md#ap-06) | 10.1.1 · `e265fdf6` | [Versuchsverlauf](../tests/services/test_attempts_101.py) unterscheidet nach Neustart KI-Aufruf und Wiederverwendung. Bis zu 50 Versuche innerhalb der Aufbewahrungsfrist. Alte Bestände enthalten keine nachträglich erzeugten Zeiten. |
| [05](Planung-10.1.md#ap-05) | 10.1.2 · `138d3a98` | [Ordnerprüfung](../tests/web/test_inventory_101.py) ordnet 30 sichtbare Nachrichten 27 Nachweisen, einem Ausschluss, einem Wartefall und einer Lücke zu. Maßgeblich ist die letzte erfolgreiche IMAP-Suche im Abrufbereich. Fehler beim Zugriff ergeben eine unvollständige Prüfung. |
| [01](Planung-10.1.md#ap-01) | 10.1.3 · `4324be82` | [Problemgruppen](../tests/web/test_failure_groups_99.py) und [Browserablauf](../ui_tests/test_ui_problem_banners.py) prüfen den Filter aus dem Banner, den Weg zur Lösung und die Rückkehr zur Übersicht. Einzelne Schreibprüfungen bleiben unabhängig vom Postfach sichtbar. |
| [04](Planung-10.1.md#ap-04) | 10.1.4 · `8abaabeb` | [Warnungen](../tests/notifications/test_runtime.py) prüfen 29 und 30 Minuten, Wiederanlauf, Erholung und erneuten Ausfall. Die Zustellung hängt von den aktivierten Kanälen für Betriebsprobleme ab. Die Prüfung verwendet keine echten Empfänger. |
| [09](Planung-10.1.md#ap-09) | 10.1.5 · `464e026b` | [Korrektur](../tests/web/test_correction_101.py) prüft 9 → 11 → 9 Uhr, Fremdänderung, abgelaufene Frist, entzogene Berechtigung und verlorene Antwort. Die Gegenänderung gilt für verifizierte Google-Termine mit eindeutiger Versionskennung. Löschungen und nicht belegte Änderungen erfordern die Prüfung beim Anbieter. |

## Zusammenspiel und Regressionen

`test_two_mailboxes_and_calendar_recover_independently` simuliert einen erfolgreichen Abruf für A, eine abgelehnte Anmeldung für B und einen gesonderten Kalenderfehler. Nach 31 Minuten liegen zwei Warnungen vor. Die 27 fehlgeschlagenen Nachrichten bilden eine Gruppe. Nach Reparatur von B und Klärung der 27 Fälle bleibt die Kalenderwarnung. Nach erneuter Kalenderanmeldung bleibt nur die Einzelprüfung der unklaren Eintragung. Der simulierte Kalender zählt keine neue Anlage.

Zwei zusätzliche Regressionstests scheiterten zunächst. Eine erhaltene Kennzeichnung am Termin genügte trotz später geänderter Felder als Nachweis der Rücknahme. Bei fehlender Zielkennung konnte eine belegte Änderung außerdem als Neuanlage erscheinen. Jetzt prüft Mailhelp die zurückgelesenen Felder und die gespeicherte Vorgangsart. Beide Tests bestanden danach.

In der ersten Gesamtprüfung scheiterte auch das Speichern von Benachrichtigungseinstellungen. 10.1.6 nimmt `notifications.delivery.outage_minutes` in die zulässigen Formularfelder auf. Ein weiterer Regressionstest belegt, dass ein Ausfall von Zielprofil 2 an das zugehörige Postfach geht. Zwei Beobachtungen derselben Störung teilen sich eine Warnung. Die Referenzen für Status, Mailansicht und JSON-Schemata sowie beide Sprachfassungen der Hilfe wurden aktualisiert.

Die Gesamtprüfung deckte einen zeitabhängigen Unterschied im Landingpage-Paket auf. Der gzip-Kopf enthielt die Bauzeit. [Der neue Test](../tests/landing/test_landing_release.py) scheiterte vor der Änderung und bestätigt jetzt den festen Zeitstempel. Die sechs Pakettests bestanden. Die Landingpage selbst blieb unverändert.

## Prüfungen für 10.1.6

Alle sechs Arbeitspakete haben die gemeinsame lokale Prüfung bestanden. Protokoll für Windows mit Python 3.12.10 am 24. Dezember 2026.

| Prüfung | Ergebnis |
| --- | --- |
| `python -m devtools.check full --workers 12` | Paketbau erfolgreich, 8.077 Tests bestanden, ein POSIX-Test unter Windows übersprungen. 52.605 Anweisungen und 14.562 Zweige, jeweils 100 % abgedeckt. Anschließend fünf Lasttests bestanden. |
| `python -m pytest ui_tests -n 6 --dist worksteal --no-cov` | Separater Gesamtlauf mit 1.153 bestandenen und 234 übersprungenen Fällen. 100 % JavaScript-Blockabdeckung. |
| `python -m ruff check` und `python -m mypy src/mailhelp devtools/landing_release.py` | Ohne Fehler. |

Die Browserprüfung deckt den deutschen Weg vom Banner über den gefilterten Fall zur Gesamtübersicht und die englische Kundenansicht ohne Betreiberlink ab. Geprüft wurden Desktop sowie 390 und 320 Pixel breite Telefonansichten. Im ersten Lauf konnte das neue Testskript das Seitenobjekt bei der URL-Prüfung nicht auswerten. Nach der Umstellung auf die vorhandene Navigationsmethode bestanden alle zwölf Bannerfälle und die vollständige Suite. Ein separater Docker-Lauf und eine Prüfung mit echten Anbieterkonten gehörten nicht zu dieser lokalen Abnahme.

## Daten und Rückkehr

Alte Diagnoseergebnisse dürfen ohne letzten Erfolg und alte Verläufe ohne Versuche vorliegen. Neue Rücknahmebefehle ergänzen die gespeicherten Befehlsarten. Die Korrekturdaten enthalten nur die betroffenen Felder und die Versionskennung. Eine bestätigte Rücknahme entfernt sie. Die Bereinigung verwirft verwaiste oder über einen Tag alte Korrekturdaten. Die Frist für das Bestätigen ist separat begrenzt.

Vor einem späteren Umstieg den bisherigen Programmstand, die Konfiguration, den Zustand und die getrennt aufbewahrten Geheimnisse sichern. Bei Rückkehr die Verarbeitung anhalten, den aktuellen Bestand getrennt sichern und offene oder unklare Schreibaufträge mit dem Anbieter abgleichen. Dann 10.0.2 mit der passenden Sicherung zunächst ohne externe Schreibzugriffe prüfen. Keine neueren Aufträge ungeprüft auf dem älteren Stand ausführen. Seit der Sicherung eingegangene Mails und bereits ausgeführte Aktionen abgleichen, bevor der Abruf fortgesetzt wird. Die Rückkehr der Software setzt keine externen Kalenderänderungen zurück.
