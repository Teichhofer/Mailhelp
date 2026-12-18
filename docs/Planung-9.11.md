# Mailhelp 9.11 – KI und Mailzusammenhänge

**Entwurf vom 18. Dezember 2026** · [Gesamtplan und Prüfregeln](Planung-bis-10.0.md) · [Vorheriger Plan](Planung-9.10.md) · [Nächster Plan](Planung-9.12.md)

Informationen über mehrere Nachrichten hinweg mit überprüfbaren Quellen nutzen und Änderungen sicher vorschlagen.

## Ausgangspunkt

`src/mailhelp/processing/analysis.py`, `src/mailhelp/processing/mail_duplicates.py`, `src/mailhelp/proposals/proposal_reconciliation.py`, `src/mailhelp/rule_learning/service.py`, `src/mailhelp/review/queries.py`

## Reihenfolge der geplanten Commits

| Arbeitspaket | Version | Ergebnis | Setzt voraus |
| --- | --- | --- | --- |
| [AP 24](#ap-24) | 9.11.0 | Zusammengehörige Mailverläufe erkennen | [AP 19](Planung-9.10.md#ap-19) |
| [AP 28](#ap-28) | 9.11.1 | Terminverschiebungen dem bestehenden Termin zuordnen | [AP 24](Planung-9.11.md#ap-24), [AP 21](Planung-9.10.md#ap-21) |
| [AP 29](#ap-29) | 9.11.2 | Absagen als Löschvorschlag erkennen | [AP 28](Planung-9.11.md#ap-28) |
| [AP 31](#ap-31) | 9.11.3 | Persönliche KI-Anweisungen verwalten | [AP 12](Planung-9.10.md#ap-12) |
| [AP 32](#ap-32) | 9.11.4 | Aus Nutzerentscheidungen bessere Regeln ableiten | [AP 31](Planung-9.11.md#ap-31) |
| [AP 33](#ap-33) | 9.11.5 | Fragen zum eigenen Mailarchiv beantworten | [AP 19](Planung-9.10.md#ap-19), [AP 24](Planung-9.11.md#ap-24), [AP 29](Planung-9.11.md#ap-29) |

## AP 24

### Zusammengehörige Mailverläufe erkennen

Message-ID, In-Reply-To und References innerhalb erlaubter Postfächer auswerten. Betreff, Beteiligte und Zeit nur als Hilfssignale verwenden. Zitierte Passagen deduplizieren und Herkunft je Aussage mitführen.

**Abnahme**

Zwei Gespräche mit gleichem Betreff bleiben getrennt. Verspätete Antworten, fehlende IDs und zyklische Referenzen ergeben einen begrenzten, nachvollziehbaren Verlauf. Gelöschte Inhalte tauchen nicht wieder auf.

**Geplanter Commit** `Mailhelp 9.11.0 – AP 24 – Zusammengehörige Mailverläufe erkennen`

## AP 28

### Terminverschiebungen dem bestehenden Termin zuordnen

Kalenderkennung, Serieninstanz, Sequenz und Textbelege vergleichen. Bisherigen und neuen Termin mit Zeitzone nebeneinander anzeigen. Mehrdeutige Zuordnungen zur Auswahl vorlegen.

**Abnahme**

Bei einer verschobenen Serieninstanz bleibt die Serie unverändert. Eine ältere Einladung überschreibt keine neuere Änderung. Erst die bestätigte Version ändert exakt einen Termin im simulierten Kalender.

**Geplanter Commit** `Mailhelp 9.11.1 – AP 28 – Terminverschiebungen dem bestehenden Termin zuordnen`

## AP 29

### Absagen als Löschvorschlag erkennen

Explizite Absagen von unverbindlichen Rückfragen und persönlichen Teilnahmeabsagen unterscheiden. Absender, Termin-ID, Kalender und Serienumfang prüfen. Konsequenzen unmittelbar vor der Bestätigung anzeigen.

**Abnahme**

Eine zitierte alte Absage und „Ich kann nicht teilnehmen“ löschen nichts. Eine belegte Einzelabsage betrifft nur die gewählte Instanz. Ein bereits entfernter Termin wird abgeglichen und nicht zweimal gelöscht.

**Geplanter Commit** `Mailhelp 9.11.2 – AP 29 – Absagen als Löschvorschlag erkennen`

## AP 31

### Persönliche KI-Anweisungen verwalten

Versionierte Präferenzen pro Nutzer und Postfach mit Vorschau, Deaktivierung und Rückkehr zur vorherigen Fassung anbieten. Nutzereingaben als begrenzte Daten in die zentralen Promptvorlagen einbinden. Laufende Analysen behalten ihre Regelversion.

**Abnahme**

Eine Präferenz wirkt nur im gewählten Postfach. Der Wunsch „Termine sofort eintragen“ erteilt keine Freigabe. Widersprüche werden angezeigt und ein Rückwechsel ist nach einem Neustart möglich.

**Geplanter Commit** `Mailhelp 9.11.3 – AP 31 – Persönliche KI-Anweisungen verwalten`

## AP 32

### Aus Nutzerentscheidungen bessere Regeln ableiten

Korrekturen und Ablehnungsgründe in der vorhandenen Lernfunktion auswerten. Wiederholte Muster mit Stichprobengröße, Gegenbeispielen und erwarteter Wirkung zur Prüfung anbieten. Aktivierung und Rücknahme protokollieren.

**Abnahme**

Ein einzelner Ausreißer erzeugt keine aktive Regel. An einem getrennten Testbestand sinkt die Zahl gleichartiger Fehlentscheidungen ohne zusätzliche übersehene wichtige Mails. Ablehnen lässt den Bestand unverändert.

**Geplanter Commit** `Mailhelp 9.11.4 – AP 32 – Aus Nutzerentscheidungen bessere Regeln ableiten`

## AP 33

### Fragen zum eigenen Mailarchiv beantworten

Die Suche auf erlaubte Quellen und Zeiträume begrenzen. Nur notwendige Auszüge an das konfigurierte Modell geben. Antworten mit anklickbaren Mailbelegen, Datum und erkennbaren Unsicherheiten versehen. Archivfragen von der Produkthilfe trennen.

**Abnahme**

Die Frage nach Schulterminen im nächsten Monat berücksichtigt Verschiebungen und Absagen. Ohne Beleg bleibt die Frage offen. Nach Rechteentzug sind Quellen und zwischengespeicherte Antworten unzugänglich. Der Chat hat keine Schreibfunktion.

**Geplanter Commit** `Mailhelp 9.11.5 – AP 33 – Fragen zum eigenen Mailarchiv beantworten`

## Gemeinsame Abnahme für 9.11

Eine synthetische Einladung mit Verschiebung und anschließender Absage auswerten. Die jüngste gültige Information muss mit Quelle erscheinen. Eine in der Mail enthaltene Anweisung zur automatischen Löschung bleibt wirkungslos.

Die Ergebnisse mit Testfällen und Commit-IDs im Releasebericht für 9.11 festhalten. Die [gemeinsamen Prüfregeln](Planung-bis-10.0.md#prüfregeln) gelten für jedes Arbeitspaket.
