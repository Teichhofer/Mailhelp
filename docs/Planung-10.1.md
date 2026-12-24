# Mailhelp 10.1 – Stabilität, Fehlerbehandlung und Überwachung

**Umgesetzt · 24. Dezember 2026** · [Abnahme 10.1.6](Release-10.1.md) · [Gesamtplan](Planung-bis-11.0.md) · [Prüfregeln](Planung-bis-11.0.md#prüfregeln) · [Ausgangsstand 10.0](Release-10.0.md) · [Weiter zu 10.2](Planung-10.2.md)

Bei einer Störung soll sofort erkennbar sein, welches Konto betroffen ist, was liegen bleibt und welche Aktion sicher ist.

## Ausgangspunkt

Die Fehlerliste gruppiert Mails bereits nach Ursache. Die Statusseite zählt je Postfach, die Verbindungsprüfung fasst IMAP dagegen zusammen. Die Mailansicht zeigt Verarbeitungsschritte. Frisch angelegte Einträge können Nutzer innerhalb der eingestellten Frist wieder entfernen.

[`support/connection_health.py`](../src/mailhelp/support/connection_health.py) · [`web/connections_site.py`](../src/mailhelp/web/connections_site.py) · [`review/failure_groups.py`](../src/mailhelp/review/failure_groups.py) · [`processing/mail_pipeline.py`](../src/mailhelp/processing/mail_pipeline.py) · [`web/history_site.py`](../src/mailhelp/web/history_site.py) · [`proposals/proposal_reconciliation.py`](../src/mailhelp/proposals/proposal_reconciliation.py) · [`notifications/push_events.py`](../src/mailhelp/notifications/push_events.py) · [`review/removal.py`](../src/mailhelp/review/removal.py)

## Reihenfolge der geplanten Commits

| Arbeitspaket | Zielstand | Ergebnis | Setzt voraus |
| --- | --- | --- | --- |
| [AP 03](#ap-03) | 10.1.0 | Verbindungen für jedes Postfach getrennt prüfen | 10.0.2 |
| [AP 06](#ap-06) | 10.1.1 | Verarbeitungshistorie einer Mail über alle Versuche zeigen | 10.0.2 |
| [AP 05](#ap-05) | 10.1.2 | Lücken in der Mailverarbeitung erkennen | [AP 03](#ap-03), [AP 06](#ap-06) |
| [AP 01](#ap-01) | 10.1.3 | Alle aktiven Probleme mit Auswirkung und Lösung bündeln | [AP 03](#ap-03), [AP 05](#ap-05), [AP 06](#ap-06) |
| [AP 04](#ap-04) | 10.1.4 | Bei längerem Verbindungsausfall gezielt warnen | [AP 01](#ap-01), [AP 03](#ap-03) |
| [AP 09](#ap-09) | 10.1.5 | Bestätigte Änderungen kontrolliert zurücknehmen | [AP 06](#ap-06) |

## AP 03

### Verbindungen für jedes Postfach getrennt prüfen

In der Verbindungsverwaltung jedes aktive Konto einzeln oder alle nacheinander lesend prüfen. Anmeldung, Ordnerzugriff, letzte erfolgreiche Prüfung und aktuellen Fehler je Konto trennen. Ergebnisse an die jeweilige Konfigurationsversion binden. Zeitüberschreitung und abgelehnte Anmeldung unterschiedlich erklären.

**Abnahme**

Bei drei Konten funktioniert A, B lehnt die Anmeldung ab und C erreicht das Zeitlimit. Alle drei Ergebnisse erscheinen getrennt. Nach Austausch von B kann eine verspätete Antwort des alten Kontos den neuen Status nicht überschreiben.

**Geplanter Commit** `Mailhelp 10.1.0 – AP 03 – Verbindungen für jedes Postfach getrennt prüfen`

## AP 06

### Verarbeitungshistorie einer Mail über alle Versuche zeigen

Die bisherige Schrittansicht zu einer Zeitleiste über Abruf, Vorfilter, KI, Abgleich, Entscheidung und externe Ergebnisse erweitern. Je Versuch Beginn, Dauer, Ergebnis und Anlass für eine Wiederholung speichern. Vorhandene Belege verknüpfen. Bei KI-Aufrufen Dienst und Datenarten für AP 70 erfassen, ohne Inhalte zu kopieren.

**Abnahme**

Bei Fehler, manuellem Wiederholen und Neustart bleiben zwei Versuche in zeitlicher Folge erkennbar. Ein wiederverwendetes Ergebnis ist von einem neuen KI-Aufruf unterscheidbar. Abgelaufene Details und fehlende Altinformationen erhalten einen Hinweis.

**Geplanter Commit** `Mailhelp 10.1.1 – AP 06 – Verarbeitungshistorie einer Mail über alle Versuche zeigen`

## AP 05

### Lücken in der Mailverarbeitung erkennen

Je Postfach und Ordner die im gewählten Zeitraum tatsächlich sichtbaren Nachrichtenkennungen mit Abruf, Warteschlange und Verarbeitungsnachweisen abgleichen. Die Ordnergeneration berücksichtigen. Bewusst ausgeschlossene, bereits erledigte und noch wartende Mails getrennt zählen. Eine belegte Lücke mit einem Weg zur Einzelprüfung anzeigen.

**Abnahme**

Von 30 vorhandenen Nachrichten sind 27 verarbeitet, eine ausgeschlossen und eine eingereiht. Nur die verbleibende erscheint als Lücke. Sprünge in der UID-Folge, ein Ordnerwechsel oder unvollständiger Zugriff lösen keine automatische Neuanalyse aus. Bei fehlender Vergleichsbasis steht die Prüfung als unvollständig da.

**Geplanter Commit** `Mailhelp 10.1.2 – AP 05 – Lücken in der Mailverarbeitung erkennen`

## AP 01

### Alle aktiven Probleme mit Auswirkung und Lösung bündeln

Eine gemeinsame Ansicht unter Status anlegen. Verbindungsprobleme, Fehlergruppen, Abruflücken, gestoppte Hintergrundprozesse, fehlgeschlagene Selbsttests und unklare Schreibvorgänge nach Ursache und betroffenem Ziel zusammenführen. Banner und Statusseite öffnen dieselbe gefilterte Ansicht. Pro Rolle den kürzesten erlaubten Lösungsweg zeigen.

**Abnahme**

Bei 27 Mails mit derselben Ursache erscheint eine Gruppe mit 27 eindeutigen Mails. Ein unabhängiger Kalenderfehler bleibt separat. Nach Reparatur verschwinden behobene Ursachen, offene Einzelprüfungen bleiben sichtbar. Ein Kunde erhält keine Betreiberlinks.

**Geplanter Commit** `Mailhelp 10.1.3 – AP 01 – Alle aktiven Probleme mit Auswirkung und Lösung bündeln`

## AP 04

### Bei längerem Verbindungsausfall gezielt warnen

Je Verbindung Beginn und Ende einer Störung festhalten. Nach konfigurierbarer Dauer über freigegebenes Telegram oder Web-Push warnen. Vor dem Versand den Zustand erneut lesen. Warnungen je Ausfall und Kanal zusammenfassen, Zustellfehler im Status zeigen und rekursive Warnungen ausschließen.

**Abnahme**

Bei einer Testschwelle von 30 Minuten bleibt eine 29-minütige Unterbrechung still. Ein längerer Ausfall löst auch bei Neustart nur eine Warnung je gewähltem Kanal aus. Nach bestätigter Erholung kann ein neuer Ausfall wieder warnen. Die Nachricht enthält keine Mailinhalte.

**Geplanter Commit** `Mailhelp 10.1.4 – AP 04 – Bei längerem Verbindungsausfall gezielt warnen`

## AP 09

### Bestätigte Änderungen kontrolliert zurücknehmen

Das bestehende Entfernen einer Neuanlage erhalten. Bei Änderungen den belegten Vorzustand der betroffenen Felder befristet sichern. Vorher, aktuell und vorgeschlagene Korrektur nebeneinander zeigen. Nur bei eindeutig zuordenbarem, unverändertem Anbieterstand eine neue Gegenänderung anbieten. Bei Löschungen die Wiederherstellbarkeit je Dienst ausweisen und bei fehlendem Nachweis zur manuellen Prüfung führen.

**Abnahme**

Eine Verschiebung von 9 auf 11 Uhr lässt sich erst nach neuer Bestätigung der Korrektur auf 9 Uhr zurücksetzen. Eine spätere Änderung beim Anbieter, abgelaufene Frist oder entzogene Sitzung blockiert den Vorgang. Ein verlorenes Ergebnis wird vor jedem neuen Versuch abgeglichen. Der ursprüngliche Verlauf bleibt erhalten.

**Geplanter Commit** `Mailhelp 10.1.5 – AP 09 – Bestätigte Änderungen kontrolliert zurücknehmen`

## Gemeinsame Abnahme für 10.1

Zwei Postfächer und einen getrennten Kalenderausfall simulieren. Während Konto A weiterarbeitet, fällt B aus. Prüfen, ob Warnung, Gruppengröße, Mailverlauf und verbleibende Prüffälle nach Reparatur übereinstimmen. Eine unklare Kalenderänderung darf durch die Kontoreparatur keinen zweiten Schreibzugriff auslösen.

Im Releasebericht für 10.1 je Paket Testfälle, Ergebnis, tatsächlichen Commit, bekannte Grenzen und Rückkehrweg festhalten.
