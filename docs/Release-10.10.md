# Mailhelp 10.10 – Kosten- und Leistungsoptimierung

Stand 26. Dezember 2026 · [Versionsplan](Planung-10.10.md) · [Bedienung](Bedienung.md#verbrauch-einsparungen-und-langsame-schritte) · [Gesamtplan](Planung-bis-11.0.md)

Die vier Pakete wurden einzeln committet. Die vollständige Prüfung folgte erst gemeinsam mit 10.11.3; davor war der
Hilfeindex nicht auf die Versionen abgestimmt, die Zwischenstände sind deshalb nicht einzeln zur Auslieferung geeignet.

| Paket | Commit | Testfälle | Grenze |
| --- | --- | --- | --- |
| [80](Planung-10.10.md#ap-80) | 10.10.0 · `e5892f33` | `test_savings`: 100 Mails, 20 vorgefiltert, 10 wiederverwendet, 70 Aufrufe gebucht | Geschätzt wird mit dem Median desselben Postfachs und Schritts. Ohne Vergleichswert bleibt der Wert offen. |
| [82](Planung-10.10.md#ap-82) | 10.10.1 · `757c5d6f` | `test_spike`: eine Meldung, auch nach Neustart; geänderte Bewertung getrennt | Der Vergleich benötigt Buchungen an allen sieben Vortagen. Der Hinweis erscheint auf der Verbrauchsseite, es gibt keine Benachrichtigung. |
| [84](Planung-10.10.md#ap-84) | 10.10.2 · `bb248d05` | `test_slow_steps`, `test_operations_stay_out_of_the_step_evaluation` | Mindestens elf Messungen je Schritt. Der Umfang wird nur bei Abruf in unter und ab 1 MB getrennt. |
| [78](Planung-10.10.md#ap-78) | 10.10.3 · `6fea0e9c` | `test_adaptive_routing_and_guard`: fünf Merkmale, kein Ersatzaufruf bei Ablehnung | Standard bleibt die feste Auswahl. Ein Qualitäts- oder Kostenvorteil mit echten Modellen ist nicht gemessen, eine Empfehlung daher nicht begründet. |

[Python-Tests](../tests/web/test_efficiency.py) · [Browserprüfung](../ui_tests/test_ui_efficiency_11.py)

## Nachbesserungen in 10.11.3

Große Punktzahlen erschienen in Exponentialschreibweise und Schritte mit ihrem internen Namen. Abruf-, Warteschlangen- und
Abgleichzeiten zählten zur Durchlaufzeit einer Mail. Die Verbrauchsseite las für jeden Zeitraum alle gespeicherten Mails.
Jeder Fehler hat einen Regressionstest in `test_efficiency.py`.

## Rückkehr

Mailhelp anhalten und Daten, Konfiguration und Messjournal sichern. 10.9.2 lehnt das neue Feld `route_reason` im
Messjournal ab und überspringt diese Zeilen; für vollständige Auswertungen das gesicherte Journal zurückspielen. Vorher
`metrics.warning_points_per_day` aus `config.yaml` und `adaptive` aus `prompts.yaml` entfernen, weil ältere Versionen
unbekannte Schlüssel ablehnen. Mails, Vorschläge und Buchungsjournal bleiben unverändert.
