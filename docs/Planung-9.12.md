# Mailhelp 9.12 – Kalender und Aufgaben

**Entwurf vom 18. Dezember 2026** · [Gesamtplan und Prüfregeln](Planung-bis-10.0.md) · [Vorheriger Plan](Planung-9.11.md) · [Nächster Plan](Planung-9.13.md)

Vor einer Bestätigung den Zielkalender, mögliche Doppelungen und alle betroffenen Einträge sichtbar machen.

## Ausgangspunkt

`src/mailhelp/review/calendar_display.py`, `src/mailhelp/proposals/precheck.py`, `src/mailhelp/proposals/proposal_reconciliation.py`, `src/mailhelp/review/service.py`

## Reihenfolge der geplanten Commits

| Arbeitspaket | Version | Ergebnis | Setzt voraus |
| --- | --- | --- | --- |
| [AP 36](#ap-36) | 9.12.0 | Kalendertag vor der Übernahme anzeigen | [AP 09](Planung-9.9.md#ap-09), [AP 21](Planung-9.10.md#ap-21) |
| [AP 44](#ap-44) | 9.12.1 | Duplikate trotz anderer Formulierungen erkennen | [AP 24](Planung-9.11.md#ap-24), [AP 28](Planung-9.11.md#ap-28) |
| [AP 39](#ap-39) | 9.12.2 | Erinnerungen nach Terminart vorschlagen | [AP 36](Planung-9.12.md#ap-36), [AP 31](Planung-9.11.md#ap-31) |
| [AP 42](#ap-42) | 9.12.3 | Komplexe Aufgaben in Unteraufgaben gliedern | [AP 21](Planung-9.10.md#ap-21), [AP 44](Planung-9.12.md#ap-44) |

## AP 36

### Kalendertag vor der Übernahme anzeigen

Den gewählten Tag lesend aus dem Zielkalender laden und den Vorschlag zeitlich einordnen. Fremde private Termine nur als belegt zeigen. Bei Ziel- oder Datumswechsel Vorschau aktualisieren.

**Abnahme**

Sommerzeitwechsel, ganztägige und überlappende Termine werden korrekt dargestellt. Ein Lesefehler wird ausdrücklich angezeigt. Kein Eintrag wird beim Öffnen erzeugt.

**Geplanter Commit** `Mailhelp 9.12.0 – AP 36 – Kalendertag vor der Übernahme anzeigen`

## AP 44

### Duplikate trotz anderer Formulierungen erkennen

Exakte IDs weiter bevorzugen. Für unscharfe Treffer normalisierte Titel, Zeitpunkt, Ort, Teilnehmer und Verlauf vergleichen. Die bereits vorhandene Dublettenprüfung um nachvollziehbare Gründe und eine manuelle Entscheidung erweitern.

**Abnahme**

Ein umformulierter Elternabend wird als möglicher Treffer erkannt. Gleichnamige Termine verschiedener Wochen bleiben getrennt. Auf einem festen Vergleichsbestand werden Treffer und Fehlalarme gegenüber 9.8.13 ausgewiesen.

**Geplanter Commit** `Mailhelp 9.12.1 – AP 44 – Duplikate trotz anderer Formulierungen erkennen`

## AP 39

### Erinnerungen nach Terminart vorschlagen

Aus Terminart, Wichtigkeit und persönlichen Vorgaben einen änderbaren Vorlauf vorschlagen. Unterstützte Kanäle je Anbieter prüfen. Vorhandene Erinnerungen und ausgeschaltete Hinweise respektieren.

**Abnahme**

Ein ganztägiger Termin erhält einen sinnvollen lokalen Zeitpunkt. Vorhandene Erinnerungen erscheinen nur einmal. Ändern oder Entfernen erzeugt eine neue bestätigungspflichtige Fassung.

**Geplanter Commit** `Mailhelp 9.12.2 – AP 39 – Erinnerungen nach Terminart vorschlagen`

## AP 42

### Komplexe Aufgaben in Unteraufgaben gliedern

Hauptaufgabe, Teilschritte und Quellen einzeln bearbeitbar machen. Bei Diensten ohne Hierarchie eine Vorschau der flachen Darstellung anbieten. Jede bestätigte Operation an Version und stabilen Schlüssel binden. Teilresultate speichern.

**Abnahme**

Bei Abbruch nach zwei von drei Teilschritten werden erst die vorhandenen Einträge abgeglichen. Nur der fehlende, weiterhin autorisierte Schritt darf folgen. Eine Änderung der Liste macht die frühere Freigabe ungültig.

**Geplanter Commit** `Mailhelp 9.12.3 – AP 42 – Komplexe Aufgaben in Unteraufgaben gliedern`

## Gemeinsame Abnahme für 9.12

Eine verschobene Veranstaltung mit ähnlich benanntem Termin, Erinnerung und zugehörigen Teilaufgaben durchspielen. Vor Bestätigung bleiben alle simulierten Dienste unverändert. Nach einem Verbindungsabbruch entstehen keine doppelten Einträge.

Die Ergebnisse mit Testfällen und Commit-IDs im Releasebericht für 9.12 festhalten. Die [gemeinsamen Prüfregeln](Planung-bis-10.0.md#prüfregeln) gelten für jedes Arbeitspaket.
