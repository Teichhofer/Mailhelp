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
