# Mailhelp 10.9 – Datenschutz und Sicherheit

**Lokal umgesetzt · 26. Dezember 2026** · [Prüfbericht 10.9.2](Release-10.9.md) · [Gesamtplan](Planung-bis-11.0.md) · [Prüfregeln](Planung-bis-11.0.md#prüfregeln) · [Zurück zu 10.8](Planung-10.8.md) · [Weiter zu 10.10](Planung-10.10.md)

Erkennbar machen, von wem eine Nachricht stammen könnte, welche Daten an KI-Dienste gingen und welche persönlichen Informationen in Mailhelp gespeichert sind.

## Ausgangspunkt

Das Datenschutz-Dashboard zählt gespeicherte Daten und Fristen. Die Verlaufsanalyse nutzt Absenderangaben aus Nachrichten. Die Erweiterungen brauchen klare Grenzen zwischen einer beobachteten Abweichung, einem belegten Übertragungsvorgang und einem persönlichen Export.

[`runtime/privacy.py`](../src/mailhelp/runtime/privacy.py) · [`web/privacy_site.py`](../src/mailhelp/web/privacy_site.py) · [`mailbox/mime.py`](../src/mailhelp/mailbox/mime.py) · [`proposals/cancellation_screen.py`](../src/mailhelp/proposals/cancellation_screen.py) · [`llm/adapter.py`](../src/mailhelp/llm/adapter.py) · [`runtime/retention.py`](../src/mailhelp/runtime/retention.py)

## Reihenfolge der geplanten Commits

| Arbeitspaket | Zielstand | Ergebnis | Setzt voraus |
| --- | --- | --- | --- |
| [AP 73](#ap-73) | 10.9.0 | Absendernamen und tatsächliche Absenderadresse abgleichen | [AP 24](Planung-10.3.md#ap-24), [AP 30](Planung-10.5.md#ap-30) |
| [AP 70](#ap-70) | 10.9.1 | Übertragene Datenarten je KI-Aufruf offenlegen | [AP 06](Planung-10.1.md#ap-06), [AP 23](Planung-10.3.md#ap-23), [AP 25](Planung-10.5.md#ap-25), [AP 30](Planung-10.5.md#ap-30), [AP 59](Planung-10.8.md#ap-59) |
| [AP 69](#ap-69) | 10.9.2 | Persönliche Daten vollständig exportieren | [AP 19](Planung-10.4.md#ap-19), [AP 22](Planung-10.2.md#ap-22), [AP 30](Planung-10.5.md#ap-30), [AP 46](Planung-10.7.md#ap-46), [AP 50](Planung-10.7.md#ap-50), [AP 59](Planung-10.8.md#ap-59), [AP 70](#ap-70) |

## AP 73

### Absendernamen und tatsächliche Absenderadresse abgleichen

Anzeigenamen und Adresse aus der Absenderzeile separat und vollständig zeigen. Eine im Namen enthaltene andere Adresse, eine Abweichung von einer bestätigten Zuordnung und auffällige Schreibvarianten erklären. Bekannte Aliase und legitime Vertretungen berücksichtigen. Neue Mails dürfen bestätigte Zuordnungen nicht selbst ändern. Der Vergleich bleibt ein Warnhinweis und ist kein Identitätsnachweis.

**Abnahme**

Bei „Schulbüro <sekretariat@fremd.example>“ weicht die Adresse von der bestätigten Schuladresse ab. Vor einer vorgeschlagenen Terminabsage erscheinen Name, Adresse und Grund in Web und Telegram. Ein bekannter Alias erzeugt keine falsche Warnung. Namensgleichheit allein erteilt keine Freigabe. Unbekannte Absender gelten nicht pauschal als manipuliert.

**Geplanter Commit** `Mailhelp 10.9.0 – AP 73 – Absendernamen und tatsächliche Absenderadresse abgleichen`

## AP 70

### Übertragene Datenarten je KI-Aufruf offenlegen

Im Datenschutzbereich pro Anfrage Zeitpunkt, Zweck, Dienst, Modell, Quellbezug, Datenarten und bekannten Übertragungsstand anzeigen. Zwischen lokal verarbeitet, extern angefragt, bestätigt, unklar und aus vorhandenem Ergebnis übernommen unterscheiden. Auch Anhänge, Kontext, Lernen und Archivfragen einbeziehen. Die Übersicht aus Metadaten aufbauen. Kein zusätzliches Archiv für vollständige Anfragen anlegen.

**Abnahme**

Die Testfolge enthält einen lokalen Lauf, einen externen Aufruf mit Anhang, eine Wiederverwendung und einen Verbindungsabbruch. Alle vier Fälle sind unterscheidbar. Ohne Nachweis bleibt der Empfang unbekannt. Bei älteren Beständen ist die fehlende Erfassung markiert. Berechtigungen und Fristen gelten auch für Verweise.

**Geplanter Commit** `Mailhelp 10.9.1 – AP 70 – Übertragene Datenarten je KI-Aufruf offenlegen`

## AP 69

### Persönliche Daten vollständig exportieren

Den aktuellen persönlichen Bestand nach Kategorie und Postfach inventarisieren. Ein Paket mit lesbarer Übersicht, strukturierten JSON-Dateien, Originalanhängen soweit vorhanden, Querverweisen, Prüfsummen und einem Verzeichnis der enthaltenen und fehlenden Kategorien erzeugen. Eigene Regeln, Entscheidungen, Vorgänge, Dokumentbezüge, Einstellungen und KI-Nachweise berücksichtigen. Fremde Inhalte außerhalb der Berechtigung, Zugangsdaten und interne Betriebsgeheimnisse ausschließen.

**Abnahme**

Ein synthetischer Bestand mit je einem Beispiel aller Kategorien wird mit Inventar und Prüfsummen verglichen. Jeder erwartete Datensatz ist enthalten oder mit nachvollziehbarem Grund ausgewiesen. Fehlgeschlagene Teile dürfen keinen vollständigen Export vortäuschen. Sitzung und Rechte bei Erstellung und Download prüfen. Abbruch, Entzug und Fristablauf sperren den Download und führen zur Bereinigung temporärer Dateien.

**Geplanter Commit** `Mailhelp 10.9.2 – AP 69 – Persönliche Daten vollständig exportieren`

## Gemeinsame Abnahme für 10.9

Mit zwei strikt getrennten Kundenbeständen denselben Anzeigenamen verwenden. Einen verdächtigen Absender prüfen, einen Modellaufruf nachvollziehen und einen Export anfordern. Während der Erstellung ein Postfach entziehen. Der Export darf weder fremde noch inzwischen entzogene Daten ausliefern.

Im Releasebericht für 10.9 je Paket Testfälle, Ergebnis, tatsächlichen Commit, bekannte Grenzen und Rückkehrweg festhalten.
