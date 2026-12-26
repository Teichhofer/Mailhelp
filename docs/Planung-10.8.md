# Mailhelp 10.8 – Dokumentenmanagement

**Lokal umgesetzt · 25. Dezember 2026** · [Prüfbericht 10.8.4](Release-10.8.md) · [Gesamtplan](Planung-bis-11.0.md) · [Prüfregeln](Planung-bis-11.0.md#prüfregeln) · [Zurück zu 10.7](Planung-10.7.md) · [Weiter zu 10.9](Planung-10.9.md)

Anhänge wiederfinden, Fassungen unterscheiden und aus belegten Vertragsangaben prüfbare Fristvorschläge gewinnen.

## Ausgangspunkt

Mailhelp verarbeitet bereits Anhänge und kennt Aufbewahrungsfristen für Originale und Vorschauen. Das Archiv soll vorhandene Quellen erschließen. Es darf die Speicherfrist einer Mail nicht durch eine zweite dauerhafte Kopie umgehen.

[`processing/attachments.py`](../src/mailhelp/processing/attachments.py) · [`text/attachment_extractor.py`](../src/mailhelp/text/attachment_extractor.py) · [`persistence/archive.py`](../src/mailhelp/persistence/archive.py) · [`runtime/retention.py`](../src/mailhelp/runtime/retention.py) · [`web/global_search.py`](../src/mailhelp/web/global_search.py) · [`web/calendar_day_site.py`](../src/mailhelp/web/calendar_day_site.py)

## Reihenfolge der geplanten Commits

| Arbeitspaket | Zielstand | Ergebnis | Setzt voraus |
| --- | --- | --- | --- |
| [AP 59](#ap-59) | 10.8.0 | Ein durchsuchbares Dokumentenarchiv aufbauen | [AP 25](Planung-10.5.md#ap-25), [AP 51](Planung-10.7.md#ap-51) |
| [AP 63](#ap-63) | 10.8.1 | Dokumente automatisch kategorisieren | [AP 59](#ap-59) |
| [AP 64](#ap-64) | 10.8.2 | Dokumentversionen erkennen und vergleichbar machen | [AP 59](#ap-59) |
| [AP 66](#ap-66) | 10.8.3 | Dokumentfassungen mit Aufgaben und Terminen verknüpfen | [AP 19](Planung-10.4.md#ap-19), [AP 45](Planung-10.6.md#ap-45), [AP 64](#ap-64) |
| [AP 62](#ap-62) | 10.8.4 | Verträge und mögliche Kündigungsfristen erkennen | [AP 22](Planung-10.2.md#ap-22), [AP 29](Planung-10.5.md#ap-29), [AP 63](#ap-63), [AP 64](#ap-64), [AP 66](#ap-66) |

## AP 59

### Ein durchsuchbares Dokumentenarchiv aufbauen

Dateiname, Dateityp, Mailbezug, Eingangsdatum und zulässigen extrahierten Text durchsuchbar machen. Dokumente aus der Suche sicher öffnen und zur Quellmail zurückkehren. Mehrere Quellen eines identischen Inhalts separat berechtigen. Größenlimits, nicht lesbare Dateien und fehlenden Text kenntlich machen.

**Abnahme**

Ein PDF ist über einen Begriff im Text auffindbar, ein bildbasierter Anhang ohne Text über seinen Dateinamen. Eine beschädigte Datei blockiert die übrigen nicht. Nach Ablauf der letzten Quelle liefern Suche, Vorschau und direkter Link keine Inhalte mehr.

**Geplanter Commit** `Mailhelp 10.8.0 – AP 59 – Ein durchsuchbares Dokumentenarchiv aufbauen`

## AP 63

### Dokumente automatisch kategorisieren

Kategorien aus den Themenvorgaben übernehmen, etwa Vertrag, Elternbrief und Formular. Die Zuordnung mit einem Beleg anzeigen. Unklare Fälle offenlassen. Bestätigte manuelle Korrekturen vor späterer Neuberechnung schützen und Filter für die Kategorien anbieten.

**Abnahme**

Ein Elternbrief und ein Vertragsdokument werden trotz identischer Dateinamen unterschiedlich eingeordnet. Ein mehrdeutiger Anhang bleibt unzugeordnet. Eine manuelle Korrektur bleibt bei erneuter Analyse derselben Fassung erhalten.

**Geplanter Commit** `Mailhelp 10.8.1 – AP 63 – Dokumente automatisch kategorisieren`

## AP 64

### Dokumentversionen erkennen und vergleichbar machen

Identische Kopien anhand des Inhalts erkennen. Bei geänderten Dokumenten Referenz, Quelle, Versionsangaben und Datum vergleichen. Vermutete Zusammengehörigkeit bestätigen oder trennen lassen. Gültige Fassung nachvollziehbar markieren und ältere Originale nur innerhalb ihrer Frist erhalten.

**Abnahme**

Ein zweimal zugestelltes Formular und eine neue Fassung ergeben zwei Fassungen mit drei Quellen. Eine verspätet eintreffende ältere Version verdrängt die bestätigte neuere nicht. Namensgleichheit allein verbindet keine fremden Verträge.

**Geplanter Commit** `Mailhelp 10.8.2 – AP 64 – Dokumentversionen erkennen und vergleichbar machen`

## AP 66

### Dokumentfassungen mit Aufgaben und Terminen verknüpfen

Aus Archiv, Aufgabe und Kalender eine konkrete Fassung verknüpfen und von beiden Seiten öffnen. In der Terminvorbereitung einen Hinweis auf neuere Fassungen anbieten. Verknüpfungen sind intern und übertragen weder Anhänge noch private Links an externe Dienste.

**Abnahme**

Ein Formular erscheint an der Rückgabeaufgabe und am Ausflugstermin. Eine neuere Fassung wird angeboten und erst nach Auswahl umgestellt. Das Entfernen eines Bezugs verändert die andere Verknüpfung nicht. Bei Rechteentzug werden auch Vorschau und Download gesperrt.

**Geplanter Commit** `Mailhelp 10.8.3 – AP 66 – Dokumentfassungen mit Aufgaben und Terminen verknüpfen`

## AP 62

### Verträge und mögliche Kündigungsfristen erkennen

Vertragsbeginn, Laufzeit, Verlängerung und Kündigungsregel mit Textstelle und Dokumentfassung gegenüberstellen. Nur bei eindeutigen Ausgangsdaten einen nachvollziehbaren Terminvorschlag berechnen. Bei widersprüchlichen Fassungen eine Entscheidung einholen. Die Funktion darf weder eine Kündigung versenden noch eigenständig einen Kalendereintrag auslösen.

**Abnahme**

Ein synthetischer Vertrag nennt einen festen Stichtag, ein zweiter eine relative Frist, ein dritter enthält widersprüchliche Nachträge. Die ersten beiden zeigen Beleg und Rechenweg, der dritte bleibt offen. Ein neuer Nachtrag macht alte Bestätigungen für geänderte Vorschläge unwirksam.

**Geplanter Commit** `Mailhelp 10.8.4 – AP 62 – Verträge und mögliche Kündigungsfristen erkennen`

## Gemeinsame Abnahme für 10.8

Zwei Fassungen eines Vertrags und eine identische Kopie importieren. Aus der gültigen Fassung eine Frist prüfen und die Quelle über die Aufgabe öffnen. Danach einen Quellzugriff entziehen und die Aufbewahrungsgrenze überschreiten. Archiv, Suche, Vorgang und Kalender dürfen keine veralteten Inhalte zeigen.

Im Releasebericht für 10.8 je Paket Testfälle, Ergebnis, tatsächlichen Commit, bekannte Grenzen und Rückkehrweg festhalten.
