# Mailhelp 10.10 – Kosten- und Leistungsoptimierung

**Umgesetzt · 26. Dezember 2026** · [Prüfbericht 10.10](Release-10.10.md) · [Gesamtplan](Planung-bis-11.0.md) · [Prüfregeln](Planung-bis-11.0.md#prüfregeln) · [Zurück zu 10.9](Planung-10.9.md) · [Weiter zu 10.11](Planung-10.11.md)

Den Nutzen des Vorfilters messen, ungewöhnliche Kosten und Wartezeiten erkennen und die Modellwahl an die Aufgabe anpassen.

## Ausgangspunkt

Vorfilter, Wiederverwendung, Verbrauchsbuchungen und Monatsprognose existieren. Mailhelp erfasst bereits Laufzeiten je Verarbeitungsschritt. Die neuen Auswertungen müssen mit dem bisherigen Verbrauch und den Rollenrechten übereinstimmen.

[`web/prefilter_stats.py`](../src/mailhelp/web/prefilter_stats.py) · [`processing/analysis_reuse.py`](../src/mailhelp/processing/analysis_reuse.py) · [`usage/ledger.py`](../src/mailhelp/usage/ledger.py) · [`usage/budget.py`](../src/mailhelp/usage/budget.py) · [`processing/stage_timing.py`](../src/mailhelp/processing/stage_timing.py) · [`support/stage_metrics.py`](../src/mailhelp/support/stage_metrics.py) · [`llm/fingerprints.py`](../src/mailhelp/llm/fingerprints.py) · [`web/usage_site.py`](../src/mailhelp/web/usage_site.py)

## Reihenfolge der geplanten Commits

| Arbeitspaket | Zielstand | Ergebnis | Setzt voraus |
| --- | --- | --- | --- |
| [AP 80](#ap-80) | 10.10.0 | Einsparungen durch Vorfilter und Wiederverwendung ausweisen | [AP 06](Planung-10.1.md#ap-06), [AP 70](Planung-10.9.md#ap-70) |
| [AP 82](#ap-82) | 10.10.1 | Ungewöhnlich hohen Verbrauch frühzeitig melden | [AP 04](Planung-10.1.md#ap-04), [AP 80](#ap-80) |
| [AP 84](#ap-84) | 10.10.2 | Ungewöhnlich langsame Verarbeitung erkennen | [AP 01](Planung-10.1.md#ap-01), [AP 06](Planung-10.1.md#ap-06) |
| [AP 78](#ap-78) | 10.10.3 | Modelle abhängig von der Schwierigkeit auswählen | [AP 29](Planung-10.5.md#ap-29), [AP 32](Planung-10.5.md#ap-32), [AP 70](Planung-10.9.md#ap-70), [AP 80](#ap-80), [AP 82](#ap-82), [AP 84](#ap-84) |

## AP 80

### Einsparungen durch Vorfilter und Wiederverwendung ausweisen

Je Zeitraum und Postfach belegte übersprungene Aufrufe von geschätzten Token-, Punkte- und Kostenersparnissen trennen. Die jeweilige Vergleichsbasis, Preislage und Datenlücken nennen. Vorfilter und Wiederverwendung überschneidungsfrei zählen. Für die Schätzung keine zusätzlichen Modellaufrufe starten.

**Abnahme**

Bei 100 Testfällen mit je einem möglichen Aufruf, 20 vorgefilterten Mails und 10 wiederverwendeten Ergebnissen verbleiben 70 Aufrufe. Die Abrechnung enthält nur reale Buchungen. Bei fehlendem Vergleichspreis bleibt die Geldschätzung offen. Die Kundenansicht zeigt nur zulässige Werte.

**Geplanter Commit** `Mailhelp 10.10.0 – AP 80 – Einsparungen durch Vorfilter und Wiederverwendung ausweisen`

## AP 82

### Ungewöhnlich hohen Verbrauch frühzeitig melden

Den tatsächlichen Verbrauch mit einem konfigurierbaren Grenzwert und vergleichbaren früheren Zeiträumen abgleichen. Warnungen je Zeitraum und Ursache zusammenfassen. Wert, Bezugszeitraum und betroffene Verarbeitung nennen. Bestehende Budgetgrenzen bleiben unabhängig wirksam.

**Abnahme**

Eine künstliche Verbrauchsspitze erzeugt eine Warnung. Ein Neustart und eine zweite Ansicht verdoppeln sie nicht. Ohne belastbare Historie greift nur ein festgelegter Grenzwert. Eine geänderte Punktebewertung wird getrennt von einer gestiegenen Aufrufzahl angezeigt.

**Geplanter Commit** `Mailhelp 10.10.1 – AP 82 – Ungewöhnlich hohen Verbrauch frühzeitig melden`

## AP 84

### Ungewöhnlich langsame Verarbeitung erkennen

Dauer von Warteschlange, Mailabruf, Anhangsextraktion, KI und Anbieterabgleich getrennt messen. Vergleichbare Fälle nach Schritt und Umfang gruppieren. Erst bei ausreichender Stichprobe und anhaltender Abweichung eine Diagnose mit Zeitraum und betroffenen Fällen anzeigen. Warten auf den Nutzer ausnehmen.

**Abnahme**

Bei simuliert gleich schnellen Abrufen und mehrfach verlangsamter KI nennt die Problemübersicht nur die KI-Stufe. Ein einzelner großer Anhang, ein offener Freigabedialog oder eine kleine Stichprobe lösen keinen Stillstandsalarm aus. Nach Normalisierung schließt sich der Hinweis.

**Geplanter Commit** `Mailhelp 10.10.2 – AP 84 – Ungewöhnlich langsame Verarbeitung erkennen`

## AP 78

### Modelle abhängig von der Schwierigkeit auswählen

Je Schritt aus freigegebenen Modellen auswählen. Merkmale wie Umfang, Anhänge, widersprüchliche Angaben und bisherige Unsicherheit heranziehen. Eine begrenzte Eskalation vorab auf Budget und Datenfreigabe prüfen. Modellauswahl und Begründung protokollieren, die tatsächliche Route in die Wiederverwendung einbeziehen und eine feste Wahl als Rückfall erhalten.

**Abnahme**

Ein einfacher Hinweis und ein widersprüchlicher Vertrag nutzen die vorgesehenen unterschiedlichen Testmodelle. Bei erschöpftem Budget, ausschließlich lokaler Freigabe oder fehlendem Modell gibt es keinen unerlaubten Ersatzaufruf. Jeder tatsächliche Aufruf ist einzeln sichtbar und einmal abgerechnet. Bei deaktivierter Auswahl gilt die bisherige feste Route.

**Geplanter Commit** `Mailhelp 10.10.3 – AP 78 – Modelle abhängig von der Schwierigkeit auswählen`

## Gemeinsame Abnahme für 10.10

Für denselben synthetischen Monatsbestand mit fester und dynamischer Auswahl Aufrufe, Verbrauch, Korrekturen und Laufzeiten vergleichen. Die Bewertung muss auch abgebrochene und wiederholte Schritte enthalten. Als Standard erst empfehlen, wenn die vorher festgelegten Qualitätsziele erreicht sind und die Messung einen Vorteil belegt.

Im Releasebericht für 10.10 je Paket Testfälle, Ergebnis, tatsächlichen Commit, bekannte Grenzen und Rückkehrweg festhalten.
