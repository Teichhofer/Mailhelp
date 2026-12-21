# Mailhelp 10.0 – Gesamtabnahme und Freigabe

**Abnahme vom 21. Dezember 2026** · [Releasebericht](Release-10.0.md) · [Gesamtplan und Prüfregeln](Planung-bis-10.0.md) · [Vorheriger Plan](Planung-9.14.md)

Die sechs vorherigen Versionen als zusammenhängende Anwendung prüfen und eine nachvollziehbare Rückkehr ermöglichen.

## Ausgangspunkt

`devtools/check.py`, `tests`, `ui_tests`, `docs/Serverhandbuch.md`, `ops/server`

## Reihenfolge der geplanten Commits

| Arbeitspaket | Version | Ergebnis | Setzt voraus |
| --- | --- | --- | --- |
| [AP R1](#ap-r1) | 9.14.2 | Upgrade und Rückkehr proben | [AP 60](Planung-9.14.md#ap-60) |
| [AP R2](#ap-r2) | 9.14.3 | Durchgängige Bedienwege und Störungen abnehmen | [AP R1](Planung-10.0.md#ap-r1) |
| [AP R3](#ap-r3) | 10.0.0 | Release dokumentieren und freigeben | [AP R2](Planung-10.0.md#ap-r2) |

## AP R1

### Upgrade und Rückkehr proben

Mit Kopien synthetischer Zustände von 9.8.13 und 9.14 den direkten sowie den schrittweisen Wechsel testen. Offene Aufträge, Entwürfe, Löschfristen und Zugriffsrechte vor und nach dem Wechsel vergleichen.

**Abnahme**

Unterbrechung an jedem Migrationsschritt ist wiederanlaufbar. Bei inkompatiblem Format gelingt die Rückkehr aus einer geprüften Sicherung. Externe Ergebnisse werden vor Wiederholung abgeglichen.

**Geplanter Commit** `Mailhelp 9.14.2 – AP R1 – Upgrade und Rückkehr proben`

## AP R2

### Durchgängige Bedienwege und Störungen abnehmen

Windows 11 und Linux-Docker, deutsche und englische Oberfläche, Desktop und Mobilgeräte sowie Betreiber- und Kundenrolle prüfen. Web und Telegram mit denselben Vorschlagsversionen testen.

**Abnahme**

Die Szenarien aller sechs Versionspläne bestehen. Zusätzlich scheitern ein veralteter Telegram-Klick, ein Webauftrag nach Sitzungsentzug und ein manipulierter Mailinhalt ohne externen Schreibzugriff.

**Geplanter Commit** `Mailhelp 9.14.3 – AP R2 – Durchgängige Bedienwege und Störungen abnehmen`

## AP R3

### Release dokumentieren und freigeben

Testergebnisse, bekannte Grenzen, Upgradehilfe, Konfigurationsbeispiele, Versionshistorie und Rückkehranleitung im Releasebericht bündeln. Die Zuordnung von jedem Feature zum tatsächlichen Commit kontrollieren.

**Abnahme**

Für alle 34 Nummern liegen Commit und Abnahmenachweis vor. Paket und Image stammen aus dem dokumentierten Quellstand. Ein separat beauftragtes Deployment folgt dem Serverhandbuch und wird erst nach Prüfung als produktiv dokumentiert.

**Geplanter Commit** `Mailhelp 10.0.0 – AP R3 – Release dokumentieren und freigeben`

## Gemeinsame Abnahme für 10.0

Freigabe erst nach dokumentierter Abnahme aller 34 Funktionen und erfolgreicher Wiederherstellungsprobe. Offene Fehler mit möglichem Datenverlust, unberechtigtem Zugriff oder doppelter Ausführung blockieren die Freigabe.

Die Ergebnisse mit Testfällen und Commit-IDs im Releasebericht für 10.0 festhalten. Die [gemeinsamen Prüfregeln](Planung-bis-10.0.md#prüfregeln) gelten für jedes Arbeitspaket.
