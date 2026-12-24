# Mailhelp 10.5 – KI-Qualität und persönliche Intelligenz

**Umgesetzt · 24. Dezember 2026** · [Abnahme 10.5.5](Release-10.5.md) · [Gesamtplan](Planung-bis-11.0.md) · [Prüfregeln](Planung-bis-11.0.md#prüfregeln) · [Zurück zu 10.4](Planung-10.4.md) · [Weiter zu 10.6](Planung-10.6.md)

Erkannte Angaben überprüfbar machen, komplexe Aufgaben zerlegen und passende Informationen auch bei anderer Wortwahl finden.

## Ausgangspunkt

Mailhelp hat eine Annahmequote, eine wortbasierte Archivsuche und einen Editor für Unteraufgaben. Dieser übernimmt bereits Listen aus der Beschreibung. Die neuen Funktionen ergänzen diese Wege um Quellen je Feld, messbare Korrekturen und aus Fließtext abgeleitete Schritte.

[`processing/analysis_validation.py`](../src/mailhelp/processing/analysis_validation.py) · [`llm/quality_metrics.py`](../src/mailhelp/llm/quality_metrics.py) · [`review/proposal_evaluation.py`](../src/mailhelp/review/proposal_evaluation.py) · [`review/archive_answers.py`](../src/mailhelp/review/archive_answers.py) · [`external/subtasks.py`](../src/mailhelp/external/subtasks.py) · [`prompts.yaml`](../prompts.yaml) · [`decisions_prompts.yaml`](../decisions_prompts.yaml)

## Reihenfolge der geplanten Commits

| Arbeitspaket | Zielstand | Ergebnis | Setzt voraus |
| --- | --- | --- | --- |
| [AP 29](#ap-29) | 10.5.0 | Die Beleglage je erkanntem Feld anzeigen | [AP 27](Planung-10.3.md#ap-27) |
| [AP 26](#ap-26) | 10.5.1 | Unteraufgaben aus Fließtext vorschlagen | [AP 29](#ap-29) |
| [AP 30](#ap-30) | 10.5.2 | Persönliches Kontextwissen verwalten | [AP 19](Planung-10.4.md#ap-19), [AP 31](Planung-10.4.md#ap-31), [AP 29](#ap-29) |
| [AP 25](#ap-25) | 10.5.3 | Das Mailarchiv nach Bedeutung durchsuchen | [AP 23](Planung-10.3.md#ap-23), [AP 30](#ap-30) |
| [AP 32](#ap-32) | 10.5.4 | Korrekturen der KI-Vorschläge je Feld auswerten | [AP 26](#ap-26), [AP 29](#ap-29), [AP 30](#ap-30) |

## AP 29

### Die Beleglage je erkanntem Feld anzeigen

Für Datum, Uhrzeit, Ort und Frist direkt im Vorschlag zwischen ausdrücklich genannt, abgeleitet, widersprüchlich und fehlend unterscheiden. Den zugehörigen Textausschnitt auf Abruf zeigen. Korrekturen als Nutzereingabe kennzeichnen. Symbole um lesbaren Text ergänzen. Ungeprüfte Prozentwerte vermeiden.

**Abnahme**

Ein Brief nennt das Datum, zwei verschiedene Uhrzeiten und keinen Ort. Die drei Felder erhalten unterschiedliche Hinweise mit den richtigen Belegen. Eine Korrektur aktualisiert nur betroffene Angaben. Bei entzogener Quelle bleibt kein Ausschnitt sichtbar.

**Geplanter Commit** `Mailhelp 10.5.0 – AP 29 – Die Beleglage je erkanntem Feld anzeigen`

## AP 26

### Unteraufgaben aus Fließtext vorschlagen

Den Analyseschritt um geordnete, belegte Teilschritte erweitern. Mit vorhandenen Aufzählungen abgleichen, Wiederholungen entfernen und die Grenze von 20 Schritten sichtbar behandeln. Anwender können die Vorschläge ändern oder verwerfen. Vor der Bestätigung die Darstellung beim Zieldienst zeigen.

**Abnahme**

Aus „Formular ausfüllen, unterschreiben lassen und bis Freitag abgeben“ entstehen drei prüfbare Schritte. Eine einfache Aufgabe bleibt ungeteilt. Im simulierten Todoist entstehen nach Bestätigung drei Unteraufgaben, in einer flachen Liste eine Beschreibung. Ein Abbruch nach Schritt zwei verdoppelt beim Fortsetzen keinen Schritt.

**Geplanter Commit** `Mailhelp 10.5.1 – AP 26 – Unteraufgaben aus Fließtext vorschlagen`

## AP 30

### Persönliches Kontextwissen verwalten

Für Personen, Einrichtungen und Projekte bestätigte Bezeichnungen, Aliase und Beziehungen verwalten. Geltungsbereich und Herkunft anzeigen. Nutzer legen fest, welches Wissen in die Analyse einfließen darf. Kontext ergänzt eine Quelle, überschreibt jedoch keine ausdrückliche Angabe. Änderungen entwerten davon abhängige Analyseergebnisse.

**Abnahme**

Zwei Einrichtungen mit derselben Abkürzung werden über den freigegebenen Projektkontext unterschieden. Ohne eindeutige Zuordnung erscheint eine Rückfrage. Ein gelöschter Alias wirkt weder in einer neuen Anfrage noch über einen gespeicherten Treffer weiter.

**Geplanter Commit** `Mailhelp 10.5.2 – AP 30 – Persönliches Kontextwissen verwalten`

## AP 25

### Das Mailarchiv nach Bedeutung durchsuchen

Die vorhandene Wortsuche um eine lokale Suche nach sinngleichen Aussagen ergänzen. Postfach, Zeitraum und Berechtigung vor der Trefferauswahl beschränken. Die jeweilige Aussage mit Quelle anzeigen. Abgeleitete Suchdaten an die Lebensdauer der Quelle binden. Bei Ausfall der Erweiterung bleibt die Wortsuche nutzbar.

**Abnahme**

Vorab 30 deutsch- und englischsprachige Fragen mit Sollquellen festlegen. Bei mindestens 24 steht ein passender Beleg unter den ersten fünf Treffern, darunter „Ausflug“ für „Exkursion“. Mit der bisherigen Wortsuche vergleichen. Kein Treffer darf aus einem gesperrten Postfach oder einer gelöschten Quelle stammen.

**Geplanter Commit** `Mailhelp 10.5.3 – AP 25 – Das Mailarchiv nach Bedeutung durchsuchen`

## AP 32

### Korrekturen der KI-Vorschläge je Feld auswerten

Erstfassung und entschiedene Fassung je Vorschlag vergleichen. Korrekturquote pro Feld, Vorschlagstyp, Zeitraum und Modellstand mit Fallzahl und Nenner ausweisen. Reine Formatänderungen, neue Sachlage, Ablehnung und fehlende Vergleichsdaten getrennt ausweisen. Die bereits vorhandene Annahmequote bleibt nachvollziehbar.

**Abnahme**

Bei 20 vergleichbaren Datumsangaben und vier korrigierten Vorschlägen zeigt die Auswertung 4 von 20 und 20 %. Dreimaliges Ändern desselben Felds zählt einmal. Ein nachträglich verlegter Termin erhöht die Fehlerzahl nicht. Ohne vergleichbare Fälle erscheint keine Quote.

**Geplanter Commit** `Mailhelp 10.5.4 – AP 32 – Korrekturen der KI-Vorschläge je Feld auswerten`

## Gemeinsame Abnahme für 10.5

Einen gemischten deutschen und englischen Beispielbestand zuerst mit dem bisherigen Stand und danach mit den neuen Regeln auswerten. Treffer, falsche Zuordnungen, nicht belegte Teilschritte und Korrekturen je Feld dokumentieren. Eine mögliche Qualitätsverbesserung mit einem echten Modell gesondert nachweisen.

Im Releasebericht für 10.5 je Paket Testfälle, Ergebnis, tatsächlichen Commit, bekannte Grenzen und Rückkehrweg festhalten.
