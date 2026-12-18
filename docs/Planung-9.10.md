# Mailhelp 9.10 – Bedienung und Navigation

**Entwurf vom 18. Dezember 2026** · [Gesamtplan und Prüfregeln](Planung-bis-10.0.md) · [Vorheriger Plan](Planung-9.9.md) · [Nächster Plan](Planung-9.11.md)

Von der Tagesübersicht mit wenigen Schritten zur richtigen Verbindung, Mail oder Entscheidung gelangen.

## Ausgangspunkt

`src/mailhelp/notifications/briefing_aggregate.py`, `src/mailhelp/web/settings_search.py`, `src/mailhelp/web/setup_site.py`, `src/mailhelp/web/failure_batch.py`, `src/mailhelp/web/command_site.py`

## Reihenfolge der geplanten Commits

| Arbeitspaket | Version | Ergebnis | Setzt voraus |
| --- | --- | --- | --- |
| [AP 14](#ap-14) | 9.10.0 | Verbindungsstatus einheitlich darstellen | [AP 01](Planung-9.9.md#ap-01), [AP 09](Planung-9.9.md#ap-09) |
| [AP 13](#ap-13) | 9.10.1 | Verbindungen zentral verwalten | [AP 14](Planung-9.10.md#ap-14) |
| [AP 15](#ap-15) | 9.10.2 | Aus jedem Banner zur passenden Lösung führen | [AP 04](Planung-9.9.md#ap-04), [AP 13](Planung-9.10.md#ap-13) |
| [AP 12](#ap-12) | 9.10.3 | Häufige Einstellungen zuerst zeigen | [AP 13](Planung-9.10.md#ap-13) |
| [AP 20](#ap-20) | 9.10.4 | Ersteinrichtung mit Fortschritt führen | [AP 12](Planung-9.10.md#ap-12), [AP 14](Planung-9.10.md#ap-14) |
| [AP 16](#ap-16) | 9.10.5 | Ergebnisse ohne Neuladen aktualisieren | [AP 03](Planung-9.9.md#ap-03) |
| [AP 11](#ap-11) | 9.10.6 | Persönliche Tagesübersicht auf der Startseite anzeigen | [AP 16](Planung-9.10.md#ap-16) |
| [AP 17](#ap-17) | 9.10.7 | Mails gezielt per Checkbox auswählen | [AP 02](Planung-9.9.md#ap-02), [AP 16](Planung-9.10.md#ap-16) |
| [AP 19](#ap-19) | 9.10.8 | Globale Suche über vier Bereiche anbieten | [AP 12](Planung-9.10.md#ap-12) |
| [AP 21](#ap-21) | 9.10.9 | Vorschläge direkt in der Liste bearbeiten | [AP 16](Planung-9.10.md#ap-16) |

## AP 14

### Verbindungsstatus einheitlich darstellen

Die Zustände aus 9.9 als Grün für funktionsfähig, Gelb für eingeschränkt und Rot für Handlungsbedarf darstellen. Für ungeprüfte Zugänge einen eigenen neutralen Zustand verwenden. Text und Symbol ergänzen jede Farbe.

**Abnahme**

Alle vier Zustände sind in heller und dunkler Ansicht, ohne Farbwahrnehmung und mit Bildschirmleser unterscheidbar. Derselbe Zugang zeigt auf allen Seiten denselben Status.

**Geplanter Commit** `Mailhelp 9.10.0 – AP 14 – Verbindungsstatus einheitlich darstellen`

## AP 13

### Verbindungen zentral verwalten

Google, Outlook, Todoist, IMAP und IServ je Konto und Profil auf einer Seite zusammenführen. Letzte Prüfung, Ziel, Umfang und erlaubte Aktionen mit den bestehenden Verbindungsabläufen verknüpfen.

**Abnahme**

Zwei Google-Profile lassen sich getrennt prüfen und reparieren. Kunden sehen ihre eigenen Verbindungen. Betreiberfunktionen bleiben auch bei direktem URL-Aufruf geschützt.

**Geplanter Commit** `Mailhelp 9.10.1 – AP 13 – Verbindungen zentral verwalten`

## AP 15

### Aus jedem Banner zur passenden Lösung führen

Für jeden Hinweis eine konkrete Zielseite mit geprüftem Profil, Filter oder Auftrag hinterlegen. Bei fehlender Berechtigung eine verständliche Alternative anzeigen und den Rückweg erhalten.

**Abnahme**

Eine Testmatrix umfasst alle Bannerarten und Rollen. Ein fehlender Kalender öffnet die Auswahl, ein abgelaufener Zugang die Anmeldung und eine Fehlergruppe die betroffenen Mails. Kein Link führt im Kreis.

**Geplanter Commit** `Mailhelp 9.10.2 – AP 15 – Aus jedem Banner zur passenden Lösung führen`

## AP 12

### Häufige Einstellungen zuerst zeigen

Postfächer, Verbindungen, Benachrichtigungen und Themen direkt zugänglich machen. Weitere Optionen nach Aufgabe ordnen. Bestehende URLs, Suche, Entwürfe und Rollengrenzen erhalten.

**Abnahme**

Die vier häufigen Bereiche sind von der Einstellungsseite jeweils mit einem Klick erreichbar. Ein gespeicherter Direktlink funktioniert nach dem Umbau. Ungespeicherte Änderungen gehen beim Wechsel nicht still verloren.

**Geplanter Commit** `Mailhelp 9.10.3 – AP 12 – Häufige Einstellungen zuerst zeigen`

## AP 20

### Ersteinrichtung mit Fortschritt führen

Die vorhandenen Einrichtungsschritte nach Rolle und gewählten Diensten filtern. Erledigte, offene und übersprungene Schritte anzeigen. Nach OAuth-Rückkehr und Neustart am richtigen Schritt fortsetzen.

**Abnahme**

Ein Nutzer ohne Aufgabendienst kann abschließen. Ein abgebrochener Login lässt sich fortsetzen. Die Anzeige erreicht 100 % erst nach allen erforderlichen Prüfungen.

**Geplanter Commit** `Mailhelp 9.10.4 – AP 20 – Ersteinrichtung mit Fortschritt führen`

## AP 16

### Ergebnisse ohne Neuladen aktualisieren

Die Statusaktualisierung aus 9.9 auf offene Entscheidungen, Mails und Verbindungen erweitern. Änderungen nach Revision laden, veraltete Antworten verwerfen und bei Verbindungsverlust einen manuellen Abruf anbieten.

**Abnahme**

Zwei Fenster zeigen dieselbe erledigte Entscheidung. Fokus, Scrollposition, Auswahl und lokaler Entwurf bleiben erhalten. Nach Sitzungsablauf werden keine weiteren Daten angezeigt oder geladen.

**Geplanter Commit** `Mailhelp 9.10.5 – AP 16 – Ergebnisse ohne Neuladen aktualisieren`

## AP 11

### Persönliche Tagesübersicht auf der Startseite anzeigen

Die vorhandene Briefing-Auswertung für fällige Aufgaben, heutige Termine und wichtige Nachrichten nutzen. Offene Entscheidungen getrennt darstellen und jede Zeile zur Quelle verlinken.

**Abnahme**

Ein Termin über Mitternacht, ein ganztägiger Termin und eine überfällige Aufgabe werden in der Nutzerzeitzone korrekt einsortiert. Fehlende Zugänge erscheinen als Datenlücke. Kein zusätzlicher KI-Aufruf beim Öffnen.

**Geplanter Commit** `Mailhelp 9.10.6 – AP 11 – Persönliche Tagesübersicht auf der Startseite anzeigen`

## AP 17

### Mails gezielt per Checkbox auswählen

Einzelauswahl und Auswahl der sichtbaren Seite anbieten. Anzahl und Geltungsbereich vor Neuanalyse oder Ignorieren bestätigen. Auswahl an IDs und Analyserunden binden. Nicht ausführbare Fälle mit Grund ausweisen.

**Abnahme**

Von 27 Fehlern werden drei markiert. Ändert sich einer vor Ausführung, werden genau zwei verarbeitet und einer als übersprungen gemeldet. Doppelklick, Seitenwechsel und voller Eingang erzeugen keine unbemerkten Verluste.

**Geplanter Commit** `Mailhelp 9.10.7 – AP 17 – Mails gezielt per Checkbox auswählen`

## AP 19

### Globale Suche über vier Bereiche anbieten

Mails, Aufgaben, Termine und Einstellungen über einen gemeinsamen Einstieg durchsuchen. Vorhandene lokale Suchfunktionen kombinieren, Treffer gruppieren und vor Anzeige nach Rolle und Postfach filtern.

**Abnahme**

Ein Suchwort liefert Treffer aus allen vier Bereichen samt Direktlinks. Entzogene Rechte und gelöschte Mails entfernen auch Vorschautexte und Trefferzahlen. Die Suche funktioniert ohne KI-Dienst.

**Geplanter Commit** `Mailhelp 9.10.8 – AP 19 – Globale Suche über vier Bereiche anbieten`

## AP 21

### Vorschläge direkt in der Liste bearbeiten

Titel, Datum, Uhrzeit und Ziel in der Vorschlagskarte editierbar machen. Validierungsfehler am Feld anzeigen. Änderungen als neue Vorschlagsversion speichern und separat zur Bestätigung vorlegen.

**Abnahme**

Speichern löst keinen Anbieterzugriff zum Schreiben aus. Eine ältere Bestätigung ist nach einer Änderung ungültig. Eine parallele Telegram-Änderung wird vor dem Speichern als Konflikt gezeigt.

**Geplanter Commit** `Mailhelp 9.10.9 – AP 21 – Vorschläge direkt in der Liste bearbeiten`

## Gemeinsame Abnahme für 9.10

Auf Desktop und Mobilgerät vom ersten Login über die Verbindung bis zur Änderung eines Vorschlags gehen. Mit zwei Sitzungen prüfen, dass Aktualisierungen keine Eingaben überschreiben und die Kundenrolle nur eigene Daten sieht.

Die Ergebnisse mit Testfällen und Commit-IDs im Releasebericht für 9.10 festhalten. Die [gemeinsamen Prüfregeln](Planung-bis-10.0.md#prüfregeln) gelten für jedes Arbeitspaket.
