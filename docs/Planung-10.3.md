# Mailhelp 10.3 – Mailverläufe und eigene Zusagen

**Umgesetzt · 24. Dezember 2026** · [Abnahme 10.3.3](Release-10.3.md) · [Gesamtplan](Planung-bis-11.0.md) · [Prüfregeln](Planung-bis-11.0.md#prüfregeln) · [Zurück zu 10.2](Planung-10.2.md) · [Weiter zu 10.4](Planung-10.4.md)

Bei einer neuen Nachricht erkennen, welche Vereinbarung noch gilt und was der Nutzer selbst schon zugesagt hat.

## Ausgangspunkt

Die Verlaufsansicht ordnet gespeicherte Mails einander zu. Der Tätigkeitsbericht kann gesendete Nachrichten lesen. Die Freigabe für einen Bericht erteilt keine Erlaubnis zur laufenden Analyse des Gesendet-Ordners.

[`review/threads.py`](../src/mailhelp/review/threads.py) · [`activity/scan.py`](../src/mailhelp/activity/scan.py) · [`web/mail_threads.py`](../src/mailhelp/web/mail_threads.py) · [`processing/analysis.py`](../src/mailhelp/processing/analysis.py) · [`processing/analysis_reuse.py`](../src/mailhelp/processing/analysis_reuse.py) · [`proposals/invitation_match.py`](../src/mailhelp/proposals/invitation_match.py)

## Reihenfolge der geplanten Commits

| Arbeitspaket | Zielstand | Ergebnis | Setzt voraus |
| --- | --- | --- | --- |
| [AP 24](#ap-24) | 10.3.0 | Gesendete Nachrichten in den Verlauf einbeziehen | [AP 03](Planung-10.1.md#ap-03), [AP 06](Planung-10.1.md#ap-06) |
| [AP 23](#ap-23) | 10.3.1 | Den verfügbaren Mailverlauf in die Analyse einbeziehen | [AP 24](#ap-24) |
| [AP 27](#ap-27) | 10.3.2 | Widersprüche zwischen Nachrichten auflösen oder vorlegen | [AP 23](#ap-23) |

## AP 24

### Gesendete Nachrichten in den Verlauf einbeziehen

Je Postfach das Einlesen des ausgewählten Gesendet-Ordners und dessen Verwendung für die Analyse transparent freischalten. Absenderidentitäten und Alias-Adressen berücksichtigen. Eigene Antworten als solche anzeigen, doppelte Kopien anhand belastbarer Kennungen zusammenführen und Entwürfe ausschließen.

**Abnahme**

Bei Eingang, eigener Antwort und weiterer Antwort zeigt der Verlauf drei Nachrichten in Reihenfolge. Eine Kopie in einem zweiten Ordner erzeugt keinen zweiten Beitrag. Ohne Freigabe bleiben gesendete Mails außen vor. Nach Widerruf sind sie auch für neue Analysen und wiederverwendete Ergebnisse gesperrt.

**Geplanter Commit** `Mailhelp 10.3.0 – AP 24 – Gesendete Nachrichten in den Verlauf einbeziehen`

## AP 23

### Den verfügbaren Mailverlauf in die Analyse einbeziehen

Alle zulässigen Beiträge in Reihenfolge auswerten, wiederholte Zitate entfernen und Aussagen der richtigen Person zuordnen. Lange Gespräche in belegbare Abschnitte gliedern. Grenzen bei gespeicherten Nachrichten oder verfügbarem Modellkontext offen ausweisen. Die Identität und Version aller verwendeten Quellen in die Wiederverwendung einbeziehen.

**Abnahme**

Bei „Ich liefere Freitag“ aus dem eigenen Gesendet-Ordner und „Danke“ im Eingang bleibt die eigene Zusage mit Quellenlink erhalten. Dasselbe Zitat einer anderen Person erzeugt keine eigene Zusage. Eine geänderte Quelle entwertet das frühere Ergebnis. Ein langer Verlauf und eine Lücke sind als solche erkennbar.

**Geplanter Commit** `Mailhelp 10.3.1 – AP 23 – Den verfügbaren Mailverlauf in die Analyse einbeziehen`

## AP 27

### Widersprüche zwischen Nachrichten auflösen oder vorlegen

Für Datum, Uhrzeit, Ort und Frist die Aussagen und zugehörigen Quellen gegenüberstellen. Eine ausdrückliche Korrektur einer eindeutig zugeordneten Vereinbarung als Änderung vorschlagen. Unklare Bezüge, verschiedene Absender und widersprüchliche Angaben zur Entscheidung vorlegen. Bereits angelegte Termine über den bestehenden Abgleich suchen.

**Abnahme**

Auf „Montag 10 Uhr“ folgt „Korrektur, Dienstag 11 Uhr“. Der Vorschlag nennt beide Quellen und zeigt die Änderung. Ein späteres Zitat des alten Textes macht sie nicht rückgängig. Zwei gleichnamige Termine bleiben getrennt. Ohne neue Freigabe ändert sich kein Kalendereintrag.

**Geplanter Commit** `Mailhelp 10.3.2 – AP 27 – Widersprüche zwischen Nachrichten auflösen oder vorlegen`

## Gemeinsame Abnahme für 10.3

Ein Gespräch mit zwei Eingangsmails, einer gesendeten Zusage und einer widersprechenden Frist durchspielen. Danach die Freigabe für gesendete Nachrichten entziehen. Erneute Anzeige und Analyse dürfen gesperrte Passagen weder direkt noch aus einem Zwischenergebnis übernehmen.

Im Releasebericht für 10.3 je Paket Testfälle, Ergebnis, tatsächlichen Commit, bekannte Grenzen und Rückkehrweg festhalten.
