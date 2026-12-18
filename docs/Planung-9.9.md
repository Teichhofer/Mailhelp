# Mailhelp 9.9 – Stabilität und Zuverlässigkeit

**Entwurf vom 18. Dezember 2026** · [Gesamtplan und Prüfregeln](Planung-bis-10.0.md) · Basis 9.8.13 · [Nächster Plan](Planung-9.10.md)

Störungen richtig zuordnen und nach einer Reparatur nur die betroffenen Vorgänge fortsetzen.

## Ausgangspunkt

`src/mailhelp/app/access_checks.py`, `src/mailhelp/support/access_problems.py`, `src/mailhelp/web/problem_banners.py`, `src/mailhelp/mailbox/run_resume.py`, `src/mailhelp/runtime/retention.py`

## Reihenfolge der geplanten Commits

| Arbeitspaket | Version | Ergebnis | Setzt voraus |
| --- | --- | --- | --- |
| [AP 01](#ap-01) | 9.9.0 | Abgelaufene Google-Anmeldungen erkennen | 9.8.13 |
| [AP 09](#ap-09) | 9.9.1 | Kalender und Aufgabenlisten prüfen | [AP 01](Planung-9.9.md#ap-01) |
| [AP 04](#ap-04) | 9.9.2 | Fehler mit konkretem nächsten Schritt erklären | [AP 01](Planung-9.9.md#ap-01), [AP 09](Planung-9.9.md#ap-09) |
| [AP 07](#ap-07) | 9.9.3 | Fehler nach Ursache gruppieren | [AP 04](Planung-9.9.md#ap-04) |
| [AP 08](#ap-08) | 9.9.4 | Wiederholbarkeit innerhalb der Löschfristen sichern | [AP 07](Planung-9.9.md#ap-07) |
| [AP 02](#ap-02) | 9.9.5 | Betroffene Mails nach Wiederherstellung erneut prüfen | [AP 07](Planung-9.9.md#ap-07), [AP 08](Planung-9.9.md#ap-08) |
| [AP 03](#ap-03) | 9.9.6 | Statusbanner sofort aktualisieren | [AP 01](Planung-9.9.md#ap-01), [AP 09](Planung-9.9.md#ap-09) |
| [AP 10](#ap-10) | 9.9.7 | Hintergrundprozesse überwachen | [AP 02](Planung-9.9.md#ap-02) |
| [AP 05](#ap-05) | 9.9.8 | Selbsttest nach Updates ausführen | [AP 10](Planung-9.9.md#ap-10) |

## AP 01

### Abgelaufene Google-Anmeldungen erkennen

Die Anmeldung pro Konto und Zielprofil beim regulären Zugriff prüfen. Eine bekannte Ablaufzeit für eine Vorwarnung nutzen. Ablehnung der Erneuerung, fehlende Berechtigung und Netzfehler getrennt behandeln.

**Abnahme**

Ein abgelehnter Zugriff führt direkt zur erneuten Anmeldung für dasselbe Profil. Ein Timeout löst keinen Anmeldezwang aus. Bei unbekannter Gültigkeit erscheint kein erfundenes Ablaufdatum.

**Geplanter Commit** `Mailhelp 9.9.0 – AP 01 – Abgelaufene Google-Anmeldungen erkennen`

## AP 09

### Kalender und Aufgabenlisten prüfen

Gespeicherte Ziel-ID und Schreibberechtigung über lesende Anbieterabfragen prüfen. Den Zustand der Anmeldung getrennt vom Ziel halten. Unbekannte Rechte als ungeprüft anzeigen.

**Abnahme**

Gelöschter Kalender, schreibgeschützte Aufgabenliste und fehlendes Ziel führen zum jeweils passenden Dialog. Ein umbenanntes Ziel mit gleicher ID bleibt gültig. Keine Testeinträge entstehen.

**Geplanter Commit** `Mailhelp 9.9.1 – AP 09 – Kalender und Aufgabenlisten prüfen`

## AP 04

### Fehler mit konkretem nächsten Schritt erklären

Fehlercode, betroffene Funktion, Auswirkung und mögliche Abhilfe in einer gemeinsamen deutschen und englischen Meldung abbilden. Für unbekannte Ursachen eine neutrale Diagnose anbieten.

**Abnahme**

Abgelaufene Freigabe, fehlendes Ziel und ungültige KI-Anfrage ergeben drei verschiedene Hinweise. Kundensicht und kopierter Bericht enthalten keine technischen Geheimnisse.

**Geplanter Commit** `Mailhelp 9.9.2 – AP 04 – Fehler mit konkretem nächsten Schritt erklären`

## AP 07

### Fehler nach Ursache gruppieren

Nach Instanz, Dienst, Profil, Verarbeitungsschritt und stabiler Ursache gruppieren. Anzahl, letzten Zeitpunkt und gefilterte Einzelliste anzeigen. Bei unbekannter Ursache keine falsche Zuordnung herstellen.

**Abnahme**

25 gleichartige Fehler der Terminerkennung ergeben eine Gruppe mit 25 Einträgen. MIME-Grenze und Kalenderfehler bleiben getrennt. Nach einer Reparatur stimmen Einzel- und Gruppenzahlen überein.

**Geplanter Commit** `Mailhelp 9.9.3 – AP 07 – Fehler nach Ursache gruppieren`

## AP 08

### Wiederholbarkeit innerhalb der Löschfristen sichern

Vor der Bereinigung feststellen, welche Schritte fortsetzbar sind. Nur zulässige Zwischenergebnisse halten. Nach Fristablauf den sicheren Neuabruf aus 9.8.13 anhand von Postfach, Ordner, UIDVALIDITY und UID nutzen.

**Abnahme**

Tests vor, auf und nach der Frist belegen die Löschung. Eine wiederverwendete UID, eine fehlende Originalmail und ein früherer Schreibversuch verhindern einen unzulässigen Neustart.

**Geplanter Commit** `Mailhelp 9.9.4 – AP 08 – Wiederholbarkeit innerhalb der Löschfristen sichern`

## AP 02

### Betroffene Mails nach Wiederherstellung erneut prüfen

Beim Wechsel von gestört zu geprüft die Fehlerursache mit der reparierten Verbindung abgleichen. Nur sichere, fällige Schritte einmal einreihen. Aufgegebene, kostenpflichtige Neuanalysen und unklare Schreibvorgänge zur Prüfung vorlegen.

**Abnahme**

Zwei Erfolgsmeldungen und ein Neustart erzeugen je passender Mail höchstens einen Auftrag. Ein behobener Kalenderzugang startet keine OpenRouter-Analyse. Manuelle und automatische Anforderung kollidieren ohne Doppelarbeit.

**Geplanter Commit** `Mailhelp 9.9.5 – AP 02 – Betroffene Mails nach Wiederherstellung erneut prüfen`

## AP 03

### Statusbanner sofort aktualisieren

Beim Wechsel des Prüfzustands die vorhandene Statusrevision erhöhen und offene Seiten aktualisieren. Späte Ergebnisse älterer Verbindungsversionen verwerfen.

**Abnahme**

Nach erfolgreicher Zielwahl verschwindet der Hinweis in zwei offenen Fenstern spätestens mit dem nächsten Statusabruf. Ein verspäteter Fehler der alten Verbindung bringt ihn nicht zurück.

**Geplanter Commit** `Mailhelp 9.9.6 – AP 03 – Statusbanner sofort aktualisieren`

## AP 10

### Hintergrundprozesse überwachen

Für Abruf, Analyse und Befehlsverarbeitung letzten Fortschritt und erlaubte Wartezeiten erfassen. Bei Stillstand eine begrenzte Wiederaufnahme ab sicherem Zustand ermöglichen und wiederholte Ausfälle melden.

**Abnahme**

Ein absichtlich blockierter Worker wird erkannt. Geplante Pause, langsamer Anbieter und Ratenlimit lösen keinen zweiten Worker aus. Ein unklarer Schreibvorgang bleibt bis zum Abgleich gesperrt.

**Geplanter Commit** `Mailhelp 9.9.7 – AP 10 – Hintergrundprozesse überwachen`

## AP 05

### Selbsttest nach Updates ausführen

Beim ersten Start einer neuen Version Konfigurationsschema, Lesbarkeit bestehender Zustände, Hilfeindex, Statusseite und Worker prüfen. Ergebnis je Version lokal speichern. Bei kritischen Fehlern betroffene Verarbeitung anhalten und Rückkehrweg nennen.

**Abnahme**

Ein beschädigter Testbestand scheitert mit benannter Ursache, ein intakter Bestand startet. Wiederholter Start verliert keine Aufträge. Der Selbsttest erzeugt keine produktiven KI-Aufrufe, Nachrichten oder externen Einträge.

**Geplanter Commit** `Mailhelp 9.9.8 – AP 05 – Selbsttest nach Updates ausführen`

## Gemeinsame Abnahme für 9.9

Einen simulierten Google-Ausfall parallel zu 25 OpenRouter-Fehlern und einem Größenfehler erzeugen. Nach der Anmeldung verschwinden nur die Google-Hinweise. Kein anderer Auftrag wird erneut gestartet.

Die Ergebnisse mit Testfällen und Commit-IDs im Releasebericht für 9.9 festhalten. Die [gemeinsamen Prüfregeln](Planung-bis-10.0.md#prüfregeln) gelten für jedes Arbeitspaket.
