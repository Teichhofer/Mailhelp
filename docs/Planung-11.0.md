# Mailhelp 11.0 – Gesamtabnahme und persönlicher Organisationsassistent

**Umgesetzt · 26. Dezember 2026** · [Releasebericht 11.0](Release-11.0.md) · [Gesamtplan](Planung-bis-11.0.md) · [Prüfregeln](Planung-bis-11.0.md#prüfregeln) · [Zurück zu 10.11](Planung-10.11.md)

Nachweisen, dass die 38 Funktionen gemeinsam funktionieren und ein bestehender Nutzer mit seinen gespeicherten Daten sicher umsteigen kann.

## Ausgangspunkt

Die Wiederherstellungsproben und die gemeinsame Web- und Telegram-Abnahme von 10.0 dienen als Vorlage. R1 und R2 laufen auf der letzten 10.11-Reihe. Erst R3 trägt die Versionsnummer 11.0.0.

[`tests/scenarios/upgrade_10.py`](../tests/scenarios/upgrade_10.py) · [`tests/upgrade/test_upgrade_10.py`](../tests/upgrade/test_upgrade_10.py) · [`tests/e2e/test_acceptance_10.py`](../tests/e2e/test_acceptance_10.py) · [`ui_tests`](../ui_tests) · [`devtools/check.py`](../devtools/check.py) · [`docs/Release-10.0.md`](../docs/Release-10.0.md) · [`docs/Serverhandbuch.md`](../docs/Serverhandbuch.md)

## Reihenfolge der geplanten Commits

| Arbeitspaket | Zielstand | Ergebnis | Setzt voraus |
| --- | --- | --- | --- |
| [AP R1](#ap-r1) | 10.11.2 | Direktes Upgrade, Zwischenstände und Rückkehr erproben | [AP B2](Planung-10.11.md#ap-b2) |
| [AP R2](#ap-r2) | 10.11.3 | Alle ausgewählten Funktionen im Zusammenspiel abnehmen | [AP R1](#ap-r1) |
| [AP R3](#ap-r3) | 11.0.0 | Mailhelp 11.0.0 dokumentieren und freigeben | [AP R2](#ap-r2) |

## AP R1

### Direktes Upgrade, Zwischenstände und Rückkehr erproben

Synthetische Altbestände für die ausgelieferte 10.0.0, den Planungsstand 10.0.2 und den letzten 10.11-Stand erzeugen. Direkte und schrittweise Wege mit den tatsächlichen Zwischenständen durchspielen. Vor und nach jedem dauerhaften Migrationsschritt unterbrechen. Offene Vorgänge, Löschfristen, Rechte und Nachweise gegen Doppelverarbeitung vergleichen.

**Abnahme**

Jeder unterstützte Weg landet nach Neustart beim gleichen fachlichen Ergebnis. Bei inkompatiblem Zustand stoppt die Verarbeitung kontrolliert. Eine geprüfte Sicherung lässt sich mit dem alten Programm isoliert öffnen. Spätere externe Schreibresultate und Rechteänderungen werden vor Wiederanlauf abgeglichen.

**Geplanter Commit** `Mailhelp 10.11.2 – AP R1 – Direktes Upgrade, Zwischenstände und Rückkehr erproben`

## AP R2

### Alle ausgewählten Funktionen im Zusammenspiel abnehmen

Für alle 38 Nummern den konkreten Testnachweis prüfen. Die drei Abläufe unten mit synthetischen Daten, simulierten Diensten und echten Oberflächen durchspielen. Windows 11 und Linux-Docker, Deutsch und Englisch, Desktop und Telefon sowie Betreiber- und Kundenrolle abdecken. Wechsel zwischen Web und Telegram einschließen.

**Abnahme**

Jede Nummer verweist auf mindestens einen eigenen Funktionscommit und bestandene Testfälle. Kein fremder Datenzugriff, kein Schreiben ohne gültige Bestätigung und keine doppelte Ausführung. Die vollständigen Python- und Browserläufe sowie verbleibende Grenzen sind dokumentiert.

**Geplanter Commit** `Mailhelp 10.11.3 – AP R2 – Alle ausgewählten Funktionen im Zusammenspiel abnehmen`

## AP R3

### Mailhelp 11.0.0 dokumentieren und freigeben

Hilfe, Spezifikation, Beispiele, Versionshistorie, Paket und Image mit dem geprüften Quellstand abgleichen. Vor der Freigabe alle Änderungen seit R2 erneut prüfen. Einen Releasebericht mit tatsächlichen Commit-IDs, Prüfresultaten, Migration, bekannten Grenzen und Rückkehranleitung veröffentlichungsfertig vorbereiten.

**Abnahme**

Für alle 38 Funktionspakete, B1, B2 und die Freigabeschritte liegen Nachweise vor. Paket und Image lassen sich ihrem Quellstand zuordnen. Offene Risiken für Datenverlust, unbefugte Zugriffe oder doppelte Ausführung blockieren die Freigabe. Ein späteres Deployment wird getrennt beauftragt und nachgewiesen.

**Geplanter Commit** `Mailhelp 11.0.0 – AP R3 – Mailhelp 11.0.0 dokumentieren und freigeben`

## Gemeinsame Abnahme für 11.0

1. **Schulausflug.** Eine Einladung, die eigene Antwort, eine neue Abfahrtszeit und zwei Formularfassungen einem Vorgang zuordnen. Belege, Teilschritte, Rückmeldung und Wochenansicht prüfen. Nur die bestätigte Fassung darf den Kalender erreichen.
2. **Verbindungsstörung.** Ein Postfach fällt aus, ein anderes läuft weiter. Bei 27 betroffenen Mails Warnung, Gruppierung und Einzelverläufe prüfen. Ein veralteter Telegram-Klick, ein nachträglicher Sitzungsentzug und ein unklarer Anbieterstand dürfen keine weitere Anlage auslösen.
3. **Vertragsänderung.** Einen Nachtrag mit auffälligem Absender prüfen, die gültige Fassung wählen und eine Frist vormerken. KI-Übertragungen, Modellwahl und Kosten nachvollziehen. Nach Rechteentzug dürfen weder gespeicherte Suche noch Export oder Terminvorbereitung vertrauliche Inhalte liefern.

Im Releasebericht für 11.0 je Paket Testfälle, Ergebnis, tatsächlichen Commit, bekannte Grenzen und Rückkehrweg festhalten.
