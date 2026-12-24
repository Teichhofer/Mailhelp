# Mailhelp 10.6 – Kalender und intelligente Zeitplanung

**Geplant · 23. Dezember 2026** · [Gesamtplan](Planung-bis-11.0.md) · [Prüfregeln](Planung-bis-11.0.md#prüfregeln) · [Zurück zu 10.5](Planung-10.5.md) · [Weiter zu 10.7](Planung-10.7.md)

Von der Wochen- oder Monatsansicht zu einem konkreten Termin wechseln und die dazugehörigen Informationen vor dem Termin lesen.

## Ausgangspunkt

Die bisherige Tagesvorschau zeigt die Belegung vor der Übernahme eines Vorschlags. Die Siebentageübersicht in 10.2 beantwortet, was demnächst ansteht. Hier geht es um frei wählbare Kalenderwochen und Monate einschließlich bereits vorhandener Termine.

[`web/calendar_day_site.py`](../src/mailhelp/web/calendar_day_site.py) · [`web/day_overview.py`](../src/mailhelp/web/day_overview.py) · [`proposals/calendar_target.py`](../src/mailhelp/proposals/calendar_target.py) · [`proposals/invitation_match.py`](../src/mailhelp/proposals/invitation_match.py) · [`notifications/briefing_aggregate.py`](../src/mailhelp/notifications/briefing_aggregate.py)

## Reihenfolge der geplanten Commits

| Arbeitspaket | Zielstand | Ergebnis | Setzt voraus |
| --- | --- | --- | --- |
| [AP 42](#ap-42) | 10.6.0 | Wochen- und Monatskalender in Mailhelp anzeigen | [AP 03](Planung-10.1.md#ap-03), [AP 16](Planung-10.2.md#ap-16) |
| [AP 45](#ap-45) | 10.6.1 | Relevante Nachrichten und Unterlagen je Termin zusammenfassen | [AP 19](Planung-10.4.md#ap-19), [AP 27](Planung-10.3.md#ap-27), [AP 42](#ap-42) |

## AP 42

### Wochen- und Monatskalender in Mailhelp anzeigen

Ansichten für Kalenderwoche und Monat mit Heute, Vor, Zurück, Datumsauswahl und Kalenderfilter anbieten. Verbundene Kalender für den sichtbaren Zeitraum lesend abfragen. Offene Vorschläge von vorhandenen Terminen unterscheiden. Bei fehlenden Details nur die erlaubte Belegung zeigen. Mobil eine gleichwertige Liste anbieten.

**Abnahme**

Eine Woche über den Jahreswechsel, ein ganztägiger Termin, eine verschobene Serieninstanz und eine Zeitumstellung werden korrekt dargestellt. Ein privater Fremdtermin erscheint nur als belegt. Ein ausgefallener Kalender lässt die übrigen Kalender sichtbar und wird nicht als freie Zeit ausgelegt.

**Geplanter Commit** `Mailhelp 10.6.0 – AP 42 – Wochen- und Monatskalender in Mailhelp anzeigen`

## AP 45

### Relevante Nachrichten und Unterlagen je Termin zusammenfassen

Termin, letzte bestätigte Änderungen, offene Aufgaben und zugehörige Mails samt zugänglichen Anhängen als Vorbereitung anzeigen. Verknüpfungen über Terminidentität und Vorgang bevorzugen. Bei unsicherer Zuordnung die Auswahl dem Nutzer überlassen. Nach Einführung von AP 66 auch die direkt verknüpften Dokumentversionen aufnehmen.

**Abnahme**

Zwei Termine mit gleichem Titel erhalten getrennte Unterlagen. Bei einer Verschiebung steht der aktuelle Zeitpunkt oben, die frühere Angabe bleibt als solche erkennbar. Ein gesperrter Anhang verschwindet aus der Vorbereitung. Die Ansicht funktioniert schon vor dem Dokumentenarchiv.

**Geplanter Commit** `Mailhelp 10.6.1 – AP 45 – Relevante Nachrichten und Unterlagen je Termin zusammenfassen`

## Gemeinsame Abnahme für 10.6

Auf dem Telefon vom Monat zur Woche und zu einer verschobenen Sitzung navigieren. Aus der Vorbereitung die letzte Nachricht öffnen und zur selben Ansicht zurückkehren. Die reine Navigation löst keine externe Änderung aus.

Im Releasebericht für 10.6 je Paket Testfälle, Ergebnis, tatsächlichen Commit, bekannte Grenzen und Rückkehrweg festhalten.
