# Mailhelp 9.14 – Datenschutz und Aufbewahrung

**Lokale Umsetzung vom 20. Dezember 2026** · [Releasebericht](Release-9.14.md) · [Gesamtplan und Prüfregeln](Planung-bis-10.0.md) · [Vorheriger Plan](Planung-9.13.md) · [Nächster Plan](Planung-10.0.md)

Nutzern und Betreibern zeigen, welche Daten vorliegen, woher sie stammen und wann sie gelöscht werden.

## Ausgangspunkt

`src/mailhelp/runtime/retention.py`, `src/mailhelp/persistence/archive.py`, `src/mailhelp/usage/ledger.py`, `src/mailhelp/web/permissions.py`

## Reihenfolge der geplanten Commits

| Arbeitspaket | Version | Ergebnis | Setzt voraus |
| --- | --- | --- | --- |
| [AP 60](#ap-60) | 9.14.0 | Datenschutz-Dashboard mit Löschfristen bereitstellen | [AP 08](Planung-9.9.md#ap-08), [AP 33](Planung-9.11.md#ap-33), [AP 48](Planung-9.13.md#ap-48) |

## AP 60

### Datenschutz-Dashboard mit Löschfristen bereitstellen

Eine Datenübersicht pro berechtigter Rolle und Postfach erstellen. Für Mailtexte, Anhänge, Analysen, Verlauf, Lernregeln, Chat, Protokolle und Sicherungen Zweck, Umfang, Speicherort als Kategorie, Frist, Ausnahmen und letzten Löschlauf ausweisen. Unbekannte Werte offen lassen. Die erste Fassung ist lesend.

**Abnahme**

Jede Kategorie ist mit der wirksamen Aufbewahrungseinstellung und dem tatsächlichen Bestand abgleichbar. Abgelaufene, noch ausstehende Löschungen sind sichtbar. Backupfristen werden separat ausgewiesen. Kunden erhalten weder fremde Zähler noch interne Pfade oder Inhalte.

**Geplanter Commit** `Mailhelp 9.14.0 – AP 60 – Datenschutz-Dashboard mit Löschfristen bereitstellen`

## Gemeinsame Abnahme für 9.14

Der Prüfbericht zu AP 60 belegt 9.14.1. R1 und R2 folgen als 9.14.2 und 9.14.3 im Plan für 10.0.

Einen künstlichen Datenbestand über die Löschgrenze führen. Eine spätere Prüfung darf gelöschte Informationen weder in Suche und Chat noch über wiederverwendete Analyseergebnisse finden.

Die Ergebnisse mit Testfällen und Commit-IDs im Releasebericht für 9.14 festhalten. Die [gemeinsamen Prüfregeln](Planung-bis-10.0.md#prüfregeln) gelten für jedes Arbeitspaket.
