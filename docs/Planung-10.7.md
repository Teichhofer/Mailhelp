# Mailhelp 10.7 – Dashboard und Bedienkomfort

**Umgesetzt · 25. Dezember 2026** · [Abnahme 10.7.6](Release-10.7.md) · [Gesamtplan](Planung-bis-11.0.md) · [Prüfregeln](Planung-bis-11.0.md#prüfregeln) · [Zurück zu 10.6](Planung-10.6.md) · [Weiter zu 10.8](Planung-10.8.md)

Die Startseite an die eigene Arbeitsweise anpassen und häufig genutzte Inhalte auch bei ungenauer Eingabe schnell wiederfinden.

## Ausgangspunkt

Die bestehende Oberfläche bietet eine Tageskarte, eine feste Navigation und eine globale Suche über Mails, Aufgaben, Termine und Einstellungen. Die Rollenprüfung bleibt für alle Varianten verbindlich.

[`web/pages.py`](../src/mailhelp/web/pages.py) · [`web/static/app.css`](../src/mailhelp/web/static/app.css) · [`web/permissions.py`](../src/mailhelp/web/permissions.py) · [`web/global_search.py`](../src/mailhelp/web/global_search.py) · [`web/settings_search.py`](../src/mailhelp/web/settings_search.py) · [`web/day_overview.py`](../src/mailhelp/web/day_overview.py)

## Reihenfolge der geplanten Commits

| Arbeitspaket | Zielstand | Ergebnis | Setzt voraus |
| --- | --- | --- | --- |
| [AP 47](#ap-47) | 10.7.0 | Helle, dunkle und automatische Darstellung anbieten | 10.0.2 |
| [AP 48](#ap-48) | 10.7.1 | Navigation individuell sortieren | 10.0.2 |
| [AP 46](#ap-46) | 10.7.2 | Die Startseite aus persönlichen Karten zusammenstellen | [AP 01](Planung-10.1.md#ap-01), [AP 16](Planung-10.2.md#ap-16), [AP 19](Planung-10.4.md#ap-19), [AP 42](Planung-10.6.md#ap-42), [AP 48](#ap-48) |
| [AP 51](#ap-51) | 10.7.3 | Tippfehler tolerieren und Treffer nach Relevanz ordnen | [AP 25](Planung-10.5.md#ap-25) |
| [AP 50](#ap-50) | 10.7.4 | Suchanfragen und Filter persönlich speichern | [AP 51](#ap-51) |
| [AP 58](#ap-58) | 10.7.5 | Eine vereinfachte Bedienung anbieten | [AP 46](#ap-46), [AP 47](#ap-47), [AP 48](#ap-48), [AP 50](#ap-50) |

## AP 47

### Helle, dunkle und automatische Darstellung anbieten

Einheitliche Farben für Seiten, Dialoge, Formulare, Diagramme, Fokus und Statusmeldungen festlegen. Die Systemvorgabe berücksichtigen und eine persönliche Auswahl speichern. Inhalte aus E-Mails dürfen die Darstellung der Anwendung nicht verändern.

**Abnahme**

Bei laufendem Wechsel der Systemdarstellung folgt nur der automatische Modus. Nach Neuladen bleibt die Auswahl erhalten. Text, Fokus, Fehlermeldungen und Kalenderbelegung sind in allen Varianten auch ohne Farberkennung verständlich.

**Geplanter Commit** `Mailhelp 10.7.0 – AP 47 – Helle, dunkle und automatische Darstellung anbieten`

## AP 48

### Navigation individuell sortieren

Erlaubte Menüpunkte auf Desktop und Telefon in eigener Reihenfolge anzeigen. Verschieben mit Tastatur, Schaltflächen und Zeiger ermöglichen. Neue Einträge ergänzen und die Standardreihenfolge wiederherstellen können. Vor jeder Anzeige die Rolle prüfen.

**Abnahme**

Ein Nutzer verschiebt den Kalender an die erste Stelle. Nach Neustart bleibt die Reihenfolge erhalten. Eine andere Person behält ihre eigene Ansicht. Ein Rollenwechsel entfernt unzulässige Einträge, auch aus gespeicherten Einstellungen und direkten Aufrufen.

**Geplanter Commit** `Mailhelp 10.7.1 – AP 48 – Navigation individuell sortieren`

## AP 46

### Die Startseite aus persönlichen Karten zusammenstellen

Tages- und Wochenübersicht, offene Vorgänge, Kalender und Probleme einzeln einblenden und anordnen. Eine Vorschau und einen Weg zurück zur Standardansicht anbieten. Kritische Hinweise und ausstehende Bestätigungen bleiben über feste Zugänge erreichbar. Für ausgeblendete Karten keine zusätzlichen Anbieterabfragen auslösen.

**Abnahme**

Zwei Profile erhalten unterschiedliche Startseiten. Nach Neuanmeldung und Wechsel der Bildschirmbreite bleiben Reihenfolge und Auswahl intakt. Auch bei ausgeblendeter Problemkarte ist eine abgelaufene Anmeldung sichtbar. Zurücksetzen verändert keine persönlichen Daten.

**Geplanter Commit** `Mailhelp 10.7.2 – AP 46 – Die Startseite aus persönlichen Karten zusammenstellen`

## AP 51

### Tippfehler tolerieren und Treffer nach Relevanz ordnen

Die globale Suche mit abgestufter Sortierung ausbauen. Exakte Kennungen und Titel vor ähnlichen Schreibweisen, sinngleiche Archivtreffer als eigene Trefferart zeigen. Kurze Nummern und Adressen exakt behandeln. Nur zulässige Quellen auswerten und bei gleichem Rang eine stabile Reihenfolge sichern.

**Abnahme**

„Elternabned“ findet „Elternabend“ unter den ersten drei Treffern. Bei exakter Eingabe steht der gleichnamige Eintrag vor Varianten. Zwei ähnliche Vertragsnummern bleiben unterscheidbar. Seitenwechsel erzeugen keine doppelten Treffer. Entzogene Rechte wirken sofort.

**Geplanter Commit** `Mailhelp 10.7.3 – AP 51 – Tippfehler tolerieren und Treffer nach Relevanz ordnen`

## AP 50

### Suchanfragen und Filter persönlich speichern

Suchtext, Bereich, Postfach, Sortierung und Zeitraum unter eigenem Namen sichern. Feste Daten und relative Zeiträume wie „nächste sieben Tage“ unterscheiden. Aufrufen, Umbenennen und Löschen erlauben. Nur die Abfrage speichern. Fehlende Berechtigungen dürfen den Suchbereich niemals erweitern.

**Abnahme**

Eine am Freitag gespeicherte relative Suche liefert am Montag den neuen Zeitraum. Ein fester Zeitraum bleibt unverändert. Bei entzogenem Postfach zeigt Mailhelp den fehlenden Zugriff, ohne auf alle Postfächer auszuweichen. Löschen der Suche lässt Mails unberührt.

**Geplanter Commit** `Mailhelp 10.7.4 – AP 50 – Suchanfragen und Filter persönlich speichern`

## AP 58

### Eine vereinfachte Bedienung anbieten

Optional eine reduzierte Ansicht für Prüfen, Entscheiden, Kalender und Problemlösung anbieten. Fachdetails aufklappbar halten und den Wechsel zur vollständigen Ansicht jederzeit ermöglichen. Die eigene ausführliche Navigation bleibt erhalten. Auswirkungen, Ziel, Version und Sicherheitswarnungen bleiben vor jeder Bestätigung sichtbar.

**Abnahme**

Ein neuer Nutzer behebt in der einfachen Ansicht die fehlende Kalenderwahl, prüft einen Vorschlag und findet einen Fehler. Nach Wechsel in die vollständige Ansicht ist die frühere Anordnung wieder da. Eine entzogene Sitzung verhindert in beiden Modi dieselbe Aktion.

**Geplanter Commit** `Mailhelp 10.7.5 – AP 58 – Eine vereinfachte Bedienung anbieten`

## Gemeinsame Abnahme für 10.7

Die gleiche Aufgabe per Tastatur, mit schmalem Telefon und auf dem Desktop in Deutsch und Englisch ausführen. Dunkle Darstellung, gespeicherte Suche, aktive Texteingabe und Rollenwechsel kombinieren. Die Anzeige darf weder Eingaben verlieren noch zusätzliche Rechte gewähren.

Im Releasebericht für 10.7 je Paket Testfälle, Ergebnis, tatsächlichen Commit, bekannte Grenzen und Rückkehrweg festhalten.
