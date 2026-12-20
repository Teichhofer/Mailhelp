# Mailhelp 9.13 – Kosten und Geschwindigkeit

**Lokale Umsetzung vom 20. Dezember 2026** · [Releasebericht](Release-9.13.md) · [Gesamtplan und Prüfregeln](Planung-bis-10.0.md) · [Vorheriger Plan](Planung-9.12.md) · [Nächster Plan](Planung-9.14.md)

Unnötige Modellaufrufe vermeiden und den Fortschritt sowie den voraussichtlichen Monatsverbrauch erklären.

## Ausgangspunkt

`src/mailhelp/web/prefilter_stats.py`, `src/mailhelp/processing/mail_pipeline.py`, `src/mailhelp/processing/reanalysis.py`, `src/mailhelp/usage/ledger.py`, `src/mailhelp/mailbox/mailbox_run.py`

## Reihenfolge der geplanten Commits

| Arbeitspaket | Version | Ergebnis | Setzt voraus |
| --- | --- | --- | --- |
| [AP 47](#ap-47) | 9.13.0 | Irrelevante Mails vor dem KI-Aufruf erkennen | [AP 32](Planung-9.11.md#ap-32) |
| [AP 48](#ap-48) | 9.13.1 | Gültige Analyseergebnisse wiederverwenden | [AP 08](Planung-9.9.md#ap-08), [AP 24](Planung-9.11.md#ap-24), [AP 31](Planung-9.11.md#ap-31) |
| [AP 50](#ap-50) | 9.13.2 | Monatsverbrauch und Kosten prognostizieren | [AP 48](Planung-9.13.md#ap-48) |
| [AP 53](#ap-53) | 9.13.3 | Fortschritt beim Mailabruf anzeigen | [AP 10](Planung-9.9.md#ap-10), [AP 16](Planung-9.10.md#ap-16) |

## AP 47

### Irrelevante Mails vor dem KI-Aufruf erkennen

Bestehende Absender- und Headerregeln um überprüfbare Merkmale erweitern. Neue Regeln zunächst im Testmodus gegen bekannte Entscheidungen auswerten. VIP-Regeln, widersprüchliche Hinweise und manuelle Ausnahmen berücksichtigen.

**Abnahme**

Eindeutige Newsletter lösen nach Freigabe keinen Modellaufruf aus. Eine wichtige Nachricht mit ähnlichem Absender bleibt erhalten. Der Nutzer sieht die ausschlaggebende Regel und kann sie zurücknehmen.

**Geplanter Commit** `Mailhelp 9.13.0 – AP 47 – Irrelevante Mails vor dem KI-Aufruf erkennen`

## AP 48

### Gültige Analyseergebnisse wiederverwenden

Ergebnisse je Analyseschritt, Mandant und Berechtigungsbereich an Inhalts- und Anhangsprüfsummen, Verlauf, Modell, Parameter, Prompt-, Schema- und Regelversion binden. Nur validierte, noch zulässige Daten wiederverwenden. Löschung mit dem Ursprungsbestand koppeln.

**Abnahme**

Zwei identische Durchläufe sparen den zweiten Modellaufruf. Geänderte Anhänge, Regeln oder Rechte verhindern unzulässige Treffer. Eine bewusst neue Analyse umgeht die Wiederverwendung. Freigaben werden nie übernommen.

**Geplanter Commit** `Mailhelp 9.13.1 – AP 48 – Gültige Analyseergebnisse wiederverwenden`

## AP 50

### Monatsverbrauch und Kosten prognostizieren

Aus dem Nutzungsjournal bisherigen Verbrauch, verbleibende Tage und erwartete Spanne ableiten. Unvollständige Daten und Preisänderungen kennzeichnen. Kunden sehen Punkte, berechtigte Betreiber zusätzlich Kosten.

**Abnahme**

Für einen definierten Testmonat stimmen Istwert und Hochrechnung mit der Referenzrechnung überein. Monatsanfang ohne Daten liefert keine Scheingenauigkeit. Wiederverwendete Ergebnisse werden nicht doppelt berechnet.

**Geplanter Commit** `Mailhelp 9.13.2 – AP 50 – Monatsverbrauch und Kosten prognostizieren`

## AP 53

### Fortschritt beim Mailabruf anzeigen

Je Postfach und Lauf gefundene, verarbeitete, zurückgestellte und fehlgeschlagene Mails mit aktuellem Schritt anzeigen. Bei unbekannter Gesamtmenge absolute Zähler verwenden. Pausen und Wartezeiten erklären.

**Abnahme**

Bei zwei parallelen Postfächern und einem Neustart zählt jede Mail je Lauf nur einmal. Eine unbekannte Gesamtzahl erzeugt keine Prozentanzeige. Ein abgebrochener Lauf erscheint nicht als erfolgreich abgeschlossen.

**Geplanter Commit** `Mailhelp 9.13.3 – AP 53 – Fortschritt beim Mailabruf anzeigen`

## Gemeinsame Abnahme für 9.13

Denselben synthetischen Monatsbestand zweimal verarbeiten. Modellaufrufe, Punkte, Laufzeit, Fehlfilterungen und tatsächliche Treffer ausweisen. Ein Abbruch und Neustart verfälscht weder Verlauf noch Abrechnung.

Die Ergebnisse mit Testfällen und Commit-IDs im Releasebericht für 9.13 festhalten. Die [gemeinsamen Prüfregeln](Planung-bis-10.0.md#prüfregeln) gelten für jedes Arbeitspaket.
