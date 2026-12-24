# Mailhelp 10.5 – KI-Qualität und persönliche Intelligenz

Stand 24. Dezember 2026 · [Versionsplan](Planung-10.5.md) · [Bedienung](Bedienung.md) · [Gesamtplan](Planung-bis-11.0.md)

Die Reihe baut auf 10.4.2 auf. Die Abnahme verwendet synthetische Mails und simulierte Dienste für Kalender und Aufgaben. Die Ergebnisse gelten für den lokalen Quellstand. Ein Produktivbetrieb ist damit nicht belegt. Bis zu diesem Bericht ist nichts gepusht oder ausgeliefert. Der Bericht wird mit jedem Paket fortgeschrieben und mit der gemeinsamen Abnahme abgeschlossen.

## Ausgangslage

Vor 10.5 zeigte eine Vorschlagskarte die erkannten Angaben und einen Beleg als Ganzes. Ob ein Datum wörtlich in der Mail stand, erschlossen war oder einer zweiten Angabe widersprach, musste man selbst im Text suchen.

## Entscheidungen

- **AP 26:** Teilschritte entstehen regelbasiert aus Beschreibung und Beleg der Aufgabe. `prompts.yaml` bleibt unverändert; eine Erweiterung des Analyseschritts braucht eine eigene Modellbewertung und Freigabe (Entscheidung vom 24. Dezember 2026).
- **AP 25:** Die Suche nach Bedeutung arbeitet mit einem lokalen Wortfeld (Grundformen, Wortbestandteile, gepflegtes deutsch-englisches Synonymverzeichnis), ohne Embeddings und ohne neue Abhängigkeit (Entscheidung vom 24. Dezember 2026).

## Arbeitspakete

| Paket | Stand und Commit | Abnahme und Grenze |
| --- | --- | --- |
| [29](Planung-10.5.md#ap-29) | 10.5.0 | [Beleglage](../tests/web/test_field_evidence_105.py): Ein Brief nennt den 6.11.2026, „17 Uhr“ und „17:30 Uhr“ und keinen Ort. Das Datum ist „ausdrücklich genannt“ mit der Stelle, die Uhrzeit „widersprüchlich“ mit beiden Stellen (auch als Hinweis auf der geschlossenen Karte), der Ort „nicht genannt“. Nach einer Korrektur der Uhrzeit ist nur die Uhrzeit „von dir eingetragen“; Datum und Ort bleiben unverändert. Ist der Mailtext entfernt oder die Freigabe der gesendeten Nachricht widerrufen, bleiben die Hinweise ohne jede Textstelle. Geprüft sind außerdem Datums- und Uhrzeitformen in Deutsch und Englisch, Zeitspannen, Endzeiten und Uhrzeiten anderer Vorschläge derselben Mail (kein Widerspruch), Widersprüche zusammengeführter Quellen, bekannte Teilangaben, ganztägige Termine, Aufgaben, Orte in Teilen, Obergrenzen, die Übersicht, Englisch und dass die Karte keinen Prozentwert zeigt. [Browser](../ui_tests/test_ui_field_evidence.py): Desktop, 390 und 320 Pixel, Deutsch und die englische Kundenansicht. |
| [26](Planung-10.5.md#ap-26) | 10.5.1 | [Teilschritte](../tests/web/test_task_steps_105.py): „Formular ausfüllen, unterschreiben lassen und bis Freitag abgeben“ ergibt drei Schritte mit dem Satz als Quelle; „Bitte das Formular bis Freitag abgeben“ und „Brot und Butter kaufen“ bleiben ungeteilt. Die Analyse übernimmt die Schritte in den Vorschlag, die Karte nennt vor der Freigabe „Wird als Aufgabe mit 3 Unteraufgaben angelegt.“ (Web, Telegram, Englisch). Im simulierten Todoist entstehen nach der Bestätigung drei Unteraufgaben unter der Aufgabe; in einer flachen Liste stehen sie im Text. Geht die Antwort auf Schritt 2 verloren und bricht Mailhelp danach ab, findet der nächste Durchlauf Schritt 2 wieder und sendet nur Schritt 3. Geprüft sind außerdem englische Sätze, Schritte im Beleg, Aufzählung und Satz ohne Doppelte, eigene Kopfzeilen, 25 Punkte (20 übernommen, „Weitere 5“ bzw. 3 genannt, nicht bei eigenen Schritten), Vorschlag im Editor und „Alle Teilschritte verwerfen“. [Browser](../ui_tests/test_ui_task_steps.py): Desktop, 390 und 320 Pixel, Verwerfen auf Deutsch und flaches Ziel in der englischen Kundenansicht. |
| [30](Planung-10.5.md#ap-30) | 10.5.2 | [Kontextwissen](../tests/web/test_context_105.py): Zwei freigegebene Einrichtungen mit der Abkürzung „KGS“ gelten je für ein Projekt. Eine Mail im Projekt „Umbau Nord“ zeigt „„KGS“: Kooperative Gesamtschule Nord – aus deinem Kontextwissen“, im anderen Projekt die andere Einrichtung. Ohne Projekt fragt die Karte, welche gemeint ist, und zeigt „„KGS“ nicht eindeutig“. Eine Archivfrage nach dem Elternabend der KGS findet die Mail zur Kooperativen Gesamtschule Nord. Nach „Alias entfernen“ ist die gespeicherte Antwort verschwunden, die Karte nennt die Schule nicht mehr, und dieselbe Frage bleibt offen. Geprüft sind außerdem Vorrang der ausdrücklichen Angabe, Groß- und Kleinschreibung von Abkürzungen, nicht freigegebene Einträge, aufgelöste Projekte, Ändern, Freigabe zurücknehmen, veralteter Stand (409), wiederholte Formulare, fehlerhafte Eingaben, Obergrenzen, Datenschutzübersicht und Englisch. [Browser](../ui_tests/test_ui_context.py): Anlegen, Freigeben und Alias entfernen auf Desktop, 390 und 320 Pixel; englische Kundenansicht. |
| [25](Planung-10.5.md#ap-25) | 10.5.3 | [Messung](../tests/evaluation/test_meaning_corpus_105.py): 30 vorab festgelegte Fragen (Deutsch und Englisch) mit je einer Sollmail in einem synthetischen Archiv mit zehn weiteren Mails. Mit Bedeutungssuche steht die Sollmail bei 29 unter den ersten fünf Belegen, mit der Wortsuche allein bei 0, darunter „Ausflug“ für „Exkursion“. Verfehlt: „Library deadline?“ – die Mail sagt nur „bis Freitag zurück“. [Archivseite](../tests/web/test_meaning_search_105.py): Die Frage nach der Exkursion zeigt die Wortsuche-Mail und die Mail zum Ausflug mit ihrem Satz und „nach Bedeutung gefunden“. Kein Treffer aus einem nicht erlaubten Postfach oder einer gelöschten Mail; deren abgeleitete Suchdaten verfallen. Fällt die Bedeutungssuche aus, antwortet die Wortsuche mit Hinweis. Geprüft sind außerdem Zeitraum, Mails ohne Datum, Fragen nach Terminen, Grundformen, Wortbestandteile, Wendungen, die Schwelle und die Reihenfolge. Die Sommerfest-Frage aus 9.11.5 bleibt offen: Das Sommerfest eines Vereins ist nicht das des Kindergartens. [Browser](../ui_tests/test_ui_meaning_search.py): Desktop, 390 und 320 Pixel. |

## Prüfungen

Protokoll für Windows mit Python 3.12.10 am 24. Dezember 2026.

| Stand | Prüfung | Ergebnis |
| --- | --- | --- |
| 10.5.0 | `python -m devtools.check full --workers 12` | Bestanden: ruff und mypy ohne Befund, 8.234 Tests bestanden, 1 übersprungen, 54.846 Anweisungen und 15.140 Verzweigungen zu 100 % abgedeckt, 5 Lasttests bestanden. |
| 10.5.0 | Browsersuite | Bestanden: 1.186 bestanden, 234 übersprungen, JavaScript-Abdeckung 100 %, Exit-Code 0. |
| 10.5.1 | `python -m devtools.check full --workers 12`, `ruff check .`, `mypy` | Bestanden: ruff und mypy ohne Befund, 8.250 Tests bestanden, 1 übersprungen, 54.930 Anweisungen und 15.170 Verzweigungen zu 100 % abgedeckt, 5 Lasttests bestanden. |
| 10.5.1 | Browsersuite | Bestanden: 1.192 bestanden, 234 übersprungen, JavaScript-Abdeckung 100 %, Exit-Code 0. |
| 10.5.2 | `python -m devtools.check full --workers 12`, `ruff check .`, `mypy` | Erster Lauf: 8.276 bestanden, 1 fehlgeschlagen, 55.234 Anweisungen und 15.248 Verzweigungen zu 100 % abgedeckt. Der Hilfe-Korpustest „Was bedeutet Eintragung noch nicht bestätigt?“ erhielt den neuen Abschnitt „Kontextwissen“ statt der passenden Abschnitte (häufiges „Eintrag“). Abschnitt umformuliert, Hilfeindex neu erzeugt; danach `tests/evaluation` und `tests/unit` bestanden (1.686). ruff und mypy ohne Befund; Lasttests einzeln bestanden, nachdem die Hinweise Kontext, Vorgänge und Projekte nur noch einmal je Seite lesen (vorher Median 517 ms bei 500 ms Grenze). |
| 10.5.2 | Browsersuite | Bestanden: 1.198 bestanden, 234 übersprungen, JavaScript-Abdeckung 100 %, Exit-Code 0. |
| 10.5.3 | `python -m devtools.check full --workers 12`, `ruff check .`, `mypy` | Bestanden: ruff und mypy ohne Befund, 8.286 Tests bestanden, 1 übersprungen, 55.336 Anweisungen und 15.278 Verzweigungen zu 100 % abgedeckt, 5 Lasttests bestanden. |
| 10.5.3 | Browsersuite | Bestanden: 1.201 bestanden, 234 übersprungen, JavaScript-Abdeckung 100 %, Exit-Code 0. |

## Bekannte Grenzen

- Die Beleglage prüft den gespeicherten Text der Quellmail mit festen Mustern. Angaben, die nur in einem Anhang oder einer früheren Mail des Verlaufs stehen, gelten als „abgeleitet“.
- Eine zweite Uhrzeit in der Mail gilt als Widerspruch, auch wenn sie etwas anderes meint (etwa Treffpunkt und Beginn). Die Endzeit und Uhrzeiten anderer Vorschläge derselben Mail sind ausgenommen. Der Hinweis fordert zum Prüfen auf und verhindert nichts.
- Teilschritte erkennt Mailhelp nur, wenn jeder Teil eines Satzes auf ein Verb endet (Deutsch) oder mit einem bekannten Verb beginnt (Englisch). Aufzählungen über mehrere Sätze und Schritte ohne Verb bleiben ungeteilt; Teile behalten den Wortlaut der Mail („Das Formular ausfüllen“). Schon analysierte Mails erhalten Teilschritte erst mit einer neuen Analyse.
- Kontextwissen erkennt Aliase nur wörtlich als ganzes Wort; Abkürzungen in Großbuchstaben nur in Großbuchstaben. Es wirkt auf Vorschlagskarten im Web und auf Archivfragen, nicht auf die Telegram-Karte und nicht auf die Analyse durch das Modell. Ein Vorschlag nennt höchstens fünf Hinweise.
- Die Bedeutungssuche kennt nur die Bedeutungen ihres gepflegten Wortfelds (rund 55 Gruppen in `review/meaning.py`); andere Wörter vergleicht sie nur über ihre Grundform. Fragensatz und Wortfeld stammen aus derselben Hand; die Messung belegt die Abnahmegrenze, nicht die Güte bei beliebigen Fragen. Jedes Wortfeld-Wort der Frage muss in der Mail stehen, deshalb verfehlt „Library deadline?“ seine Mail. Eine Verbesserung mit Embeddings oder einem Modell ist ausdrücklich nicht Teil von 10.5.3.
- Ändert der Nutzer den Beginn, gilt der ganze Beginn als eigene Eingabe. Solange der Mailtext vorliegt, bleibt ein dort belegtes Datum „ausdrücklich genannt“.

## Daten und Rückkehr

- **Vor jeder Rückkehr:** Verarbeitung anhalten und Programmstand, `config.yaml`, `state/` und die getrennt aufbewahrten Geheimnisse sichern.
- **10.5.0:** Kein neuer Bestand. Die Beleglage wird bei jeder Anzeige aus Vorschlag und Mailtext abgeleitet und nur im Arbeitsspeicher zwischengespeichert. Eine Rückkehr auf 10.4.2 entfernt nur die Anzeige.
- **10.5.1:** Kein neuer Bestand; abgeleitete Teilschritte stehen im vorhandenen Feld `subtasks` des Vorschlags. Eine Rückkehr auf 10.5.0 lässt gespeicherte Teilschritte unverändert und bearbeitbar; neue Analysen leiten dann keine mehr aus Fließtext ab.
- **10.5.2:** Neuer Bestand `state/context.json` (`ContextState`, Schema 1). Eine Rückkehr auf 10.5.1 lässt die Datei unbeachtet liegen; Hinweise und Archivvarianten entfallen. Wer sie nicht behalten will, löscht die Einträge vorher auf der Seite oder die Datei bei angehaltenem Dienst.
- **10.5.3:** Kein neuer Bestand. Die Suchdaten liegen nur im Arbeitsspeicher und entstehen aus den gespeicherten Mails neu. Eine Rückkehr auf 10.5.2 entfernt nur die Bedeutungssuche.
