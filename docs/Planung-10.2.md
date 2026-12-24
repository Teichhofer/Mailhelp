# Mailhelp 10.2 – Wiedervorlage und Nachverfolgung

**Umgesetzt · 24. Dezember 2026** · [Abnahme 10.2.2](Release-10.2.md) · [Gesamtplan](Planung-bis-11.0.md) · [Prüfregeln](Planung-bis-11.0.md#prüfregeln) · [Zurück zu 10.1](Planung-10.1.md) · [Weiter zu 10.3](Planung-10.3.md)

Für die kommenden sieben Tage sehen, was ansteht, und bei wichtigen offenen Punkten rechtzeitig wieder erinnert werden.

## Ausgangspunkt

Die Tageskarte kennt heutige und überfällige Aufgaben. Terminvorschläge können bereits eine Erinnerung enthalten. Die neue Wiedervorlage soll innerhalb von Mailhelp funktionieren, auch wenn kein externer Kalender eingerichtet ist.

[`web/day_overview.py`](../src/mailhelp/web/day_overview.py) · [`external/reminders.py`](../src/mailhelp/external/reminders.py) · [`notifications/briefing_scheduler.py`](../src/mailhelp/notifications/briefing_scheduler.py) · [`notifications/webpush.py`](../src/mailhelp/notifications/webpush.py)

## Reihenfolge der geplanten Commits

| Arbeitspaket | Zielstand | Ergebnis | Setzt voraus |
| --- | --- | --- | --- |
| [AP 22](#ap-22) | 10.2.0 | Persönliche Vorlaufzeiten und Eskalationen festlegen | [AP 04](Planung-10.1.md#ap-04) |
| [AP 16](#ap-16) | 10.2.1 | Eine rollierende Siebentageübersicht anbieten | [AP 22](#ap-22) |

## AP 22

### Persönliche Vorlaufzeiten und Eskalationen festlegen

Für offene Mails, Aufgaben und Termine Regeln nach Art und Wichtigkeit anbieten. Nutzer wählen Vorlauf, Kanal, Ruhezeiten und weitere Erinnerungen bei ausbleibender Erledigung. Eine einzelne Wiedervorlage kann die Standardregel ersetzen. Eine Vorschau nennt die nächsten Auslöser. Lokale Erinnerungen getrennt von Änderungen beim Kalenderanbieter behandeln.

**Abnahme**

Eine Frist am Freitag mit zwei Stufen erinnert am Mittwoch und am Freitag. Wer den Vorgang am Donnerstag abschließt, erhält keine zweite Meldung. Terminverschiebung, Sommerzeit, Ruhezeit und Neustart führen zu korrekten lokalen Zeiten ohne doppelte Zustellung. Das Speichern der Regel erzeugt keinen externen Eintrag.

**Geplanter Commit** `Mailhelp 10.2.0 – AP 22 – Persönliche Vorlaufzeiten und Eskalationen festlegen`

## AP 16

### Eine rollierende Siebentageübersicht anbieten

Von der Tagesübersicht zu heute und den sechs folgenden lokalen Kalendertagen wechseln. Termine, Aufgaben, Rückmeldefristen und Wiedervorlagen je Tag zusammenführen. Überfälliges separat zeigen. Verknüpfte Vorschläge und bereits übernommene Einträge eindeutig kennzeichnen. Von jeder Zeile zur Quelle führen.

**Abnahme**

Bei einem Start am Freitag reicht die Ansicht bis einschließlich Donnerstag, auch über Monatswechsel und Zeitumstellung. Ein mehrtägiger Termin bleibt an jedem betroffenen Tag erkennbar und zählt in der Gesamtsumme einmal. Ein nicht erreichbarer Kalender wird als Datenlücke ausgewiesen.

**Geplanter Commit** `Mailhelp 10.2.1 – AP 16 – Eine rollierende Siebentageübersicht anbieten`

## Gemeinsame Abnahme für 10.2

Eine Rückmeldung für Freitag in der Wochenansicht öffnen, die zweite Erinnerung verschieben und den Fall auf einem anderen Gerät abschließen. Nach einem Neustart stimmen Wochenansicht, offene Entscheidungen und fällige Meldungen überein.

Im Releasebericht für 10.2 je Paket Testfälle, Ergebnis, tatsächlichen Commit, bekannte Grenzen und Rückkehrweg festhalten.
