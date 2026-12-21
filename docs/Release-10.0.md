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
