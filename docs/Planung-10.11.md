# Mailhelp 10.11 – Kundenverwaltung und Betrieb

**Umgesetzt · 26. Dezember 2026** · [Prüfbericht 10.11](Release-10.11.md) · [Gesamtplan](Planung-bis-11.0.md) · [Prüfregeln](Planung-bis-11.0.md#prüfregeln) · [Zurück zu 10.10](Planung-10.10.md) · [Weiter zu 11.0](Planung-11.0.md)

Die neuen Funktionen mit bestehenden Kundenkonten und im laufenden Betrieb absichern. Für diese Version enthält die Auswahl keine eigenen neuen Produktfunktionen.

## Ausgangspunkt

Die vorhandenen Kundenrollen, Einladungen und Betriebsverfahren bilden die Grundlage. B1 und B2 sind Prüfpakete mit eigenen Test- und Dokumentationscommits. Sie führen weder neue Tarife noch eine neue Kundenverwaltung ein.

[`web/permissions.py`](../src/mailhelp/web/permissions.py) · [`web/invitation_site.py`](../src/mailhelp/web/invitation_site.py) · [`web/customer_settings.py`](../src/mailhelp/web/customer_settings.py) · [`runtime/update_check.py`](../src/mailhelp/runtime/update_check.py) · [`tests/web/test_customer_acceptance.py`](../tests/web/test_customer_acceptance.py) · [`tests/release/test_server_backup.py`](../tests/release/test_server_backup.py) · [`docs/Serverhandbuch.md`](../docs/Serverhandbuch.md) · [`ops/server`](../ops/server)

## Reihenfolge der geplanten Commits

| Arbeitspaket | Zielstand | Ergebnis | Setzt voraus |
| --- | --- | --- | --- |
| [AP B1](#ap-b1) | 10.11.0 | Kundenrechte und Kontowechsel durchgängig prüfen | [AP 58](Planung-10.7.md#ap-58), [AP 69](Planung-10.9.md#ap-69), [AP 70](Planung-10.9.md#ap-70), [AP 73](Planung-10.9.md#ap-73), [AP 78](Planung-10.10.md#ap-78) |
| [AP B2](#ap-b2) | 10.11.1 | Betriebsabläufe und Wiederanlauf der Kundeninstanzen prüfen | [AP B1](#ap-b1), [AP 04](Planung-10.1.md#ap-04), [AP 05](Planung-10.1.md#ap-05), [AP 09](Planung-10.1.md#ap-09), [AP 22](Planung-10.2.md#ap-22), [AP 84](Planung-10.10.md#ap-84) |

## AP B1

### Kundenrechte und Kontowechsel durchgängig prüfen

Eine Prüftabelle für Betreiber, Kunden und Demo mit erlaubten und gesperrten Aktionen aufstellen. Einladung, Anmeldung, Rollenwechsel, Postfachentzug und Sitzungsende mit den neuen Ansichten und Hintergrundaufträgen kombinieren. Berechtigung am direkten Aufruf und bei Ausführung kontrollieren. Erwartete Sichtbarkeit je Rolle im Handbuch festhalten.

**Abnahme**

Ein eingeladener Kunde speichert eine Suche und fordert einen Export an. Nach Entzug kann weder eine alte Sitzung noch ein alter Link Daten laden. Der zweite Kunde sieht keine fremden Treffer, Dokumente, Erinnerungen, Beträge oder Vorschläge. Eine abgelaufene Einladung bleibt auch nach Neustart ungültig.

**Geplanter Commit** `Mailhelp 10.11.0 – AP B1 – Kundenrechte und Kontowechsel durchgängig prüfen`

## AP B2

### Betriebsabläufe und Wiederanlauf der Kundeninstanzen prüfen

Eine isolierte Betriebsprobe mit künstlichen Instanzen durchführen. Inventar neuer JSON-Zustände, aufbewahrter Nachweise, kurzlebiger Dateien und wiederaufbaubarer Indizes erstellen. Sicherung, Wiederherstellung, Diagnose, Deaktivierung und Rückkehr für jede Art festhalten. Den Betriebsablauf mit dem Serverhandbuch und den geheimnisfreien Vorlagen abgleichen.

**Abnahme**

Nach einem simulierten Ausfall werden zwei Instanzen getrennt wiederhergestellt. Erinnerungen, Warteschlangen, Freigaben und Verbrauch stimmen mit dem erwarteten Stand überein. Abgelaufene Exportdateien bleiben gesperrt. Kein unklarer Schreibauftrag läuft blind erneut. Die Probe ändert keinen Produktionsdienst.

**Geplanter Commit** `Mailhelp 10.11.1 – AP B2 – Betriebsabläufe und Wiederanlauf der Kundeninstanzen prüfen`

## Gemeinsame Abnahme für 10.11

Den Weg von einer Einladung bis zur gesperrten Sitzung und zur unabhängigen Wiederherstellung einer zweiten Kundeninstanz wiederholen. Rollenmatrix und Wiederanlaufprotokoll müssen mit synthetischen Daten reproduzierbar sein. Mängel mit eigener Reproduktion und Regressionstest vor der Freigabe beseitigen.

Im Releasebericht für 10.11 je Paket Testfälle, Ergebnis, tatsächlichen Commit, bekannte Grenzen und Rückkehrweg festhalten.
