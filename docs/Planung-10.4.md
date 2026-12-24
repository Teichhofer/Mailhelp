# Mailhelp 10.4 – Vorgangsverwaltung und Fristen

**Umgesetzt · 24. Dezember 2026** · [Abnahme 10.4.2](Release-10.4.md) · [Gesamtplan](Planung-bis-11.0.md) · [Prüfregeln](Planung-bis-11.0.md#prüfregeln) · [Zurück zu 10.3](Planung-10.3.md) · [Weiter zu 10.5](Planung-10.5.md)

Zusammengehörige Nachrichten und Entscheidungen als Vorgang bearbeiten und mehrere Vorgänge unter einem Projekt bündeln.

## Ausgangspunkt

Ein Mailverlauf beschreibt ein Gespräch. Ein Vorgang kann mehrere Gespräche, Termine und Aufgaben zu einem konkreten Anlass zusammenführen. Ein Projekt fasst längerfristig mehrere solcher Vorgänge zusammen.

[`review/threads.py`](../src/mailhelp/review/threads.py) · [`web/archive_pages.py`](../src/mailhelp/web/archive_pages.py) · [`web/day_overview.py`](../src/mailhelp/web/day_overview.py) · [`domain/proposal.py`](../src/mailhelp/domain/proposal.py) · [`runtime/retention.py`](../src/mailhelp/runtime/retention.py)

## Reihenfolge der geplanten Commits

| Arbeitspaket | Zielstand | Ergebnis | Setzt voraus |
| --- | --- | --- | --- |
| [AP 19](#ap-19) | 10.4.0 | Offene Vorgänge mit Quellen und Fristen zusammenführen | [AP 16](Planung-10.2.md#ap-16), [AP 27](Planung-10.3.md#ap-27) |
| [AP 31](#ap-31) | 10.4.1 | Projekte aus wiederkehrenden Zusammenhängen erkennen | [AP 19](#ap-19) |

## AP 19

### Offene Vorgänge mit Quellen und Fristen zusammenführen

Mails, Aufgaben, Termine und Vorschläge einem Vorgang zuordnen. Titel, offene Punkte, nächste Frist und Zuständigkeit sichtbar machen. Vorschläge zum Zusammenführen ermöglichen, Zuordnungen einzeln lösen und irrtümlich verbundene Vorgänge wieder trennen. Die Einzelobjekte behalten ihre eigenen Zustände und Rechte.

**Abnahme**

Ein Elternbrief, ein Formularhinweis und ein Ausflugstermin ergeben einen Vorgang mit einer Rückmeldefrist. Nach Erledigung der Rückmeldung bleibt der Ausflug sichtbar. Die Frist erscheint nur einmal in der Woche. Trennen löscht keinen Termin und verschickt keine neue Erinnerung.

**Geplanter Commit** `Mailhelp 10.4.0 – AP 19 – Offene Vorgänge mit Quellen und Fristen zusammenführen`

## AP 31

### Projekte aus wiederkehrenden Zusammenhängen erkennen

Wiederkehrende Referenzen, Beteiligte und Themen mehrerer Vorgänge als Projektvorschlag mit Quellen anzeigen. Nutzer können benennen, bestätigen, ablehnen oder Zuordnungen korrigieren. Abgelehnte Zuordnungen bei unveränderter Beleglage respektieren. Ein Projekt erweitert niemals die Rechte seiner Mitglieder auf weitere Postfächer.

**Abnahme**

Zwei Vorgänge mit derselben eindeutigen Projektnummer werden gemeinsam vorgeschlagen. Ein dritter mit gleichem Absender und anderer Nummer bleibt getrennt. Nach Ablehnung und Neustart erscheint derselbe Vorschlag nicht erneut. Entzogene Quellen verschwinden auch aus Zusammenfassungen.

**Geplanter Commit** `Mailhelp 10.4.1 – AP 31 – Projekte aus wiederkehrenden Zusammenhängen erkennen`

## Gemeinsame Abnahme für 10.4

Zwei gleichnamige Projekte mit verschiedenen Referenzen durchspielen. Ein Element verschieben, eine Aufgabe abschließen und eine Quelle entfernen. Projekt, Vorgang, Wochenübersicht und Erinnerung zeigen konsistente Fristen und keine Informationen aus dem anderen Projekt.

Im Releasebericht für 10.4 je Paket Testfälle, Ergebnis, tatsächlichen Commit, bekannte Grenzen und Rückkehrweg festhalten.
