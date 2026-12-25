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
| [29](Planung-10.5.md#ap-29) | 10.5.0 · `37ab9450` | [Beleglage](../tests/web/test_field_evidence_105.py): Ein Brief nennt den 6.11.2026, „17 Uhr“ und „17:30 Uhr“ und keinen Ort. Das Datum ist „ausdrücklich genannt“ mit der Stelle, die Uhrzeit „widersprüchlich“ mit beiden Stellen (auch als Hinweis auf der geschlossenen Karte), der Ort „nicht genannt“. Nach einer Korrektur der Uhrzeit ist nur die Uhrzeit „von dir eingetragen“; Datum und Ort bleiben unverändert. Ist der Mailtext entfernt oder die Freigabe der gesendeten Nachricht widerrufen, bleiben die Hinweise ohne jede Textstelle. Geprüft sind außerdem Datums- und Uhrzeitformen in Deutsch und Englisch, Zeitspannen, Endzeiten und Uhrzeiten anderer Vorschläge derselben Mail (kein Widerspruch), Widersprüche zusammengeführter Quellen, bekannte Teilangaben, ganztägige Termine, Aufgaben, Orte in Teilen, Obergrenzen, die Übersicht, Englisch und dass die Karte keinen Prozentwert zeigt. [Browser](../ui_tests/test_ui_field_evidence.py): Desktop, 390 und 320 Pixel, Deutsch und die englische Kundenansicht. |
| [26](Planung-10.5.md#ap-26) | 10.5.1 · `f1fda78a` | [Teilschritte](../tests/web/test_task_steps_105.py): „Formular ausfüllen, unterschreiben lassen und bis Freitag abgeben“ ergibt drei Schritte mit dem Satz als Quelle; „Bitte das Formular bis Freitag abgeben“ und „Brot und Butter kaufen“ bleiben ungeteilt. Die Analyse übernimmt die Schritte in den Vorschlag, die Karte nennt vor der Freigabe „Wird als Aufgabe mit 3 Unteraufgaben angelegt.“ (Web, Telegram, Englisch). Im simulierten Todoist entstehen nach der Bestätigung drei Unteraufgaben unter der Aufgabe; in einer flachen Liste stehen sie im Text. Geht die Antwort auf Schritt 2 verloren und bricht Mailhelp danach ab, findet der nächste Durchlauf Schritt 2 wieder und sendet nur Schritt 3. Geprüft sind außerdem englische Sätze, Schritte im Beleg, Aufzählung und Satz ohne Doppelte, eigene Kopfzeilen, 25 Punkte (20 übernommen, „Weitere 5“ bzw. 3 genannt, nicht bei eigenen Schritten), Vorschlag im Editor und „Alle Teilschritte verwerfen“. [Browser](../ui_tests/test_ui_task_steps.py): Desktop, 390 und 320 Pixel, Verwerfen auf Deutsch und flaches Ziel in der englischen Kundenansicht. |
| [30](Planung-10.5.md#ap-30) | 10.5.2 · `bc51a7e5` | [Kontextwissen](../tests/web/test_context_105.py): Zwei freigegebene Einrichtungen mit der Abkürzung „KGS“ gelten je für ein Projekt. Eine Mail im Projekt „Umbau Nord“ zeigt „„KGS“: Kooperative Gesamtschule Nord – aus deinem Kontextwissen“, im anderen Projekt die andere Einrichtung. Ohne Projekt fragt die Karte, welche gemeint ist, und zeigt „„KGS“ nicht eindeutig“. Eine Archivfrage nach dem Elternabend der KGS findet die Mail zur Kooperativen Gesamtschule Nord. Nach „Alias entfernen“ ist die gespeicherte Antwort verschwunden, die Karte nennt die Schule nicht mehr, und dieselbe Frage bleibt offen. Geprüft sind außerdem Vorrang der ausdrücklichen Angabe, Groß- und Kleinschreibung von Abkürzungen, nicht freigegebene Einträge, aufgelöste Projekte, Ändern, Freigabe zurücknehmen, veralteter Stand (409), wiederholte Formulare, fehlerhafte Eingaben, Obergrenzen, Datenschutzübersicht und Englisch. [Browser](../ui_tests/test_ui_context.py): Anlegen, Freigeben und Alias entfernen auf Desktop, 390 und 320 Pixel; englische Kundenansicht. |
| [25](Planung-10.5.md#ap-25) | 10.5.3 · `23879eb0` | [Messung](../tests/evaluation/test_meaning_corpus_105.py): 30 vorab festgelegte Fragen (Deutsch und Englisch) mit je einer Sollmail in einem synthetischen Archiv mit zehn weiteren Mails. Mit Bedeutungssuche steht die Sollmail bei 29 unter den ersten fünf Belegen, mit der Wortsuche allein bei 0, darunter „Ausflug“ für „Exkursion“. Verfehlt: „Library deadline?“ – die Mail sagt nur „bis Freitag zurück“. [Archivseite](../tests/web/test_meaning_search_105.py): Die Frage nach der Exkursion zeigt die Wortsuche-Mail und die Mail zum Ausflug mit ihrem Satz und „nach Bedeutung gefunden“. Kein Treffer aus einem nicht erlaubten Postfach oder einer gelöschten Mail; deren abgeleitete Suchdaten verfallen. Fällt die Bedeutungssuche aus, antwortet die Wortsuche mit Hinweis. Geprüft sind außerdem Zeitraum, Mails ohne Datum, Fragen nach Terminen, Grundformen, Wortbestandteile, Wendungen, die Schwelle und die Reihenfolge. Die Sommerfest-Frage aus 9.11.5 bleibt offen: Das Sommerfest eines Vereins ist nicht das des Kindergartens. [Browser](../ui_tests/test_ui_meaning_search.py): Desktop, 390 und 320 Pixel. |
| [32](Planung-10.5.md#ap-32) | 10.5.4 · `4efd7fe7` | [Korrekturen](../tests/web/test_field_corrections_105.py): 20 angenommene Termine, bei 4 korrigiert der Nutzer das Datum – „4 von 20 · 20 %“ insgesamt und für Termine. Dreimaliges Ändern desselben Datums zählt einmal. Ein durch eine spätere Mail verlegter Termin zählt als neue Sachlage, nicht als Fehler, und ergibt ohne weitere Fälle „keine vergleichbaren Fälle“. Ohne Vorschläge erscheint keine Quote. Geprüft sind außerdem Formatänderungen, Ablehnungen, fehlende Erstwerte, Vorschläge ohne Erstfassung, Aufgaben mit Frist, ganztägige Termine, Monat und Konfigurationsstand, gelöschte Mails, der Zeitraum, Rundung und die Seite. [Browser](../ui_tests/test_ui_field_corrections.py): Desktop, 390 und 320 Pixel. Dabei gefunden und behoben: Sortier- und Themenlinks der Auswertungstabellen waren auf Telefonen nur 21 Pixel hoch (die Seite hatte bisher keinen Browsertest); der Test schlug vor der Korrektur in `app.css` fehl. |
| Gemeinsam | 10.5.5 · `98a8dae4` | [Gemeinsame Abnahme](../tests/evaluation/test_acceptance_105.py), siehe unten. |
| Modelllauf | 10.5.6 | [Modellausgaben](../tests/evaluation/test_model_run_105.py), [Beleglage](../tests/web/test_field_evidence_105.py), [Teilschritte](../tests/web/test_task_steps_105.py), siehe unten. |

## Gemeinsame Abnahme (10.5.5)

[`test_joint_acceptance_the_sample_before_and_after_the_new_rules`](../tests/evaluation/test_acceptance_105.py) wertet einen gemischten deutschen und englischen Beispielbestand zweimal aus: mit den Regeln von 10.4 (Teilschritte nur aus Aufzählungen ab zwei Punkten, kein Kontextwissen, Archivfragen nur über die Wortsuche) und mit denen von 10.5. Der Bestand ist synthetisch und vorab festgelegt:

- **Sechs Aufgabenbeschreibungen**, vier deutsche und zwei englische. Darunter ein Satz mit drei Tätigkeiten in der Schule „KGS“ (Projekt „Nord“), derselbe Ablauf auf Englisch, eine Aufzählung, eine einfache Abgabe, ein Elternabend der KGS ohne Projekt und eine Anmeldung im Projekt „Süd“.
- **Zwei freigegebene Einrichtungen** mit der Abkürzung „KGS“: die Kooperative Gesamtschule Nord für Projekt „Nord“ und die Kreisgeschäftsstelle Süd für Projekt „Süd“.
- **Fünf Archivmails und sechs Fragen** mit je einer Sollmail, etwa „Wann ist die Exkursion?“ zum Ausflug in den Tierpark und „Was the concert cancelled?“ zu „Das Konzert am Sonntag fällt aus“.

| Messgröße | Stand 10.4 | Stand 10.5 |
| --- | --- | --- |
| Aufgaben mit Teilschritten | 1 von 6 (nur die Aufzählung, 2 Schritte) | 3 von 6 (8 Schritte: je 3 aus dem deutschen und englischen Satz, 2 aus der Aufzählung) |
| Teilschritte ohne Beleg in ihrer Quelle | 0 | 0 |
| Fälschlich geteilt | 0 | 0 (einfache Abgabe, Elternabend und Anmeldung bleiben ungeteilt) |
| Zuordnungen durch Kontextwissen | 0 | 1 richtig („KGS“ im Projekt „Nord“), 0 falsch, 1 Rückfrage (Elternabend ohne Projekt: zwei Einrichtungen möglich) |
| Archivfragen mit Sollmail unter den Belegen | 1 von 6 | 6 von 6 |
| Weitere Belege neben der Sollmail | 1 | 2 |

Die weiteren Belege: Für „Wann ist der Elternabend?“ nennen beide Stände auch den Elternabend der Gesamtschule. Mit 10.5 nennt die Frage nach dem Elternabend der KGS auch den englischen „Parents' evening“ als zweiten Beleg. Diese Mail erwähnt die KGS nicht, die Bedeutungssuche vergleicht nur die Wortfeld-Begriffe der Frage. Der Beleg ist als „nach Bedeutung gefunden“ gekennzeichnet, ist aber eine ungenaue Zusatzangabe und bleibt eine Grenze.

[`test_joint_acceptance_corrections_per_field_on_the_sample`](../tests/evaluation/test_acceptance_105.py) zählt die Korrekturen je Feld an vier Terminpaaren aus erster und entschiedener Fassung:

- unverändert;
- Datum vom Nutzer um einen Tag verlegt;
- durch eine spätere Mail um eine Woche verlegt;
- Ort von „aula“ zu „Aula“ geändert.

| Feld | Korrigiert | Neue Sachlage | Nur Format |
| --- | --- | --- | --- |
| Datum | 1 von 3 · 33 % | 1 | 0 |
| Uhrzeit | 0 von 4 · 0 % | 0 | 0 |
| Ort | 0 von 4 · 0 % | 0 | 1 |
| Titel | 0 von 4 · 0 % | 0 | 0 |

Vor 10.5 gab es keine Korrekturen je Feld, nur die Annahmequote. Die Abnahme fand keinen Fehler.

**Nicht nachgewiesen (Stand 10.5.5):** Eine Qualitätsverbesserung mit einem echten Modell; der danach freigegebene Lauf steht im folgenden Abschnitt. Alle neuen Regeln von 10.5 arbeiten ohne Modellaufruf, `prompts.yaml` blieb unverändert. Ein Nachweis braucht einen eigens freigegebenen Modelllauf mit Kostenrahmen, und den gab es für 10.5 nicht. Die Prüfregel „Desktop und Telefon, beide Sprachen“ deckt für 10.5.5 die Browsersuite mit den Abläufen aus 10.5.0 bis 10.5.4 ab, denn 10.5.5 ändert keine Seite.

## Modelllauf mit echtem Modell (10.5.6)

**Freigabe und Lauf.** Der Betreiber hat am 25. Dezember 2026 einen Modelllauf beauftragt („führe einen Modelllauf durch, um zu prüfen, ob bessere Ergebnisse geliefert werden“). Lauf: Bewertungskorpus v5 (68 synthetische Fälle, Vertrag 5), OpenRouter mit den Routen aus `prompts.yaml`, Stand 10.5.5, `mailhelp-evaluate --max-calls 300`. 264 Aufrufe, 995.711 Tokens, gemeldete Kosten 0,095 USD, kein technischer Ausfall. Bericht: [`quality-reports/v5-10.5.5-2026-12-25.json`](../quality-reports/v5-10.5.5-2026-12-25.json).

**Erkennung durch das Modell.** Unverändert, wie erwartet: Die Prompts sind seit 9.11.7 gleich, und keine Regel aus 10.5 ändert die Modellausgaben. Das Qualitätsgate (`mailhelp-quality-report --source model --baseline quality-reports/baseline-8.9.json`) besteht.

| Stufe (Fälle bestanden von 68) | 19.12.2026, freigegebener Lauf `v5-after-recipients-final` | 25.12.2026, Stand 10.5.5 |
| --- | --- | --- |
| Relevanz | 63 | 63 |
| Zusammenfassung | 66 | 65 |
| Aktionsart | 67 | 66 |
| Aufgaben | 68 | 67 |
| Termine | 67 | 67 |

Die abweichenden Fälle sind dieselben wie im Vorher-Lauf vom 19.12. (zehn, darunter `22_jimdo_newsletter` und `K06_roster_own_and_other`); das liegt in der Schwankung zwischen Läufen.

**Regeln aus 10.5 auf den echten Ausgaben.** Die Proposals jedes Falls werden wie in der Verarbeitung gebaut und die Regeln darauf angewendet. Der [Test](../tests/evaluation/test_model_run_105.py) rechnet das aus dem gespeicherten Bericht ohne Modellaufruf nach.

| Messgröße | Regeln 10.4 | Regeln 10.5.5 | Regeln 10.5.6 |
| --- | --- | --- | --- |
| Aufgaben mit Teilschritten (von 20) | 0 | 2 (4 Schritte, alle aus der Beschreibung des Modells, keiner wörtlich aus der Mail; brauchbar 2) | 0 |
| Uhrzeiten „widersprüchlich“ (von 49 Terminen) | – (keine Beleglage) | 7, alle Fehlalarme | 3, die dokumentierte Grenze |
| Uhrzeiten „ausdrücklich genannt“ | – | 24 | 28 |
| Termindaten / Fristen „ausdrücklich genannt“ | – | 46 von 53 / 17 von 20 | unverändert |

Die sieben Widersprüche aus 10.5.5 und ihre Ursachen. In jedem Fall hatte das Modell die Uhrzeit laut Korpus richtig:

- `11_recurring`, `K15_recurring_weekday`: „jeden Montag von 13:00 bis 14:00 Uhr“. Ein wiederkehrender Termin hat noch kein Datum und damit kein Ende, deshalb galt die Endzeit als zweite Uhrzeit. **Behoben:** Das Ende einer Zeitspanne im Text gehört zum Termin, der an ihrem Anfang beginnt.
- `33_forwarded_invitation_please_add`: „Datum: Mon, 2 Nov 2026 08:00:00 +0100“ im Kopf der weitergeleiteten Mail. **Behoben:** Eine Uhrzeit mit Sekunden ist ein Zeitstempel.
- `36_change_later_start`: „beginnt erst um 10:30 Uhr statt um 09:30 Uhr“. **Behoben:** Eine Uhrzeit nach „statt“, „anstatt“, „nicht mehr“, „instead of“, „rather than“ oder „no longer“ ist ersetzt.
- `K06_roster_own_and_other` (Zeit einer anderen Person im Dienstplan), `K09_arrival_before_start` (Einlass 08:30 neben Beginn 09:00) und `K10_optional_pre_program` (freiwillige Führung ab 17:15): **unverändert**, die schon dokumentierte Grenze. Der Hinweis fordert zum Prüfen auf.

Die Teilschritte aus 10.5.5: „Anfrage … prüfen“ und „Beantworten“ für die Aufgabe „Jimdo-Anfrage zur Hofführung beantworten“ sowie „Den Vertrag unterzeichnen“ und „Fristgerecht erledigen“ für „Mietvertrag für Lagerraum unterschreiben“. Die Rücksendung des Vertrags ist ohnehin eine eigene Aufgabe. **Behoben:** Ein Teil, der nur Wörter des Aufgabentitels enthält oder nur sagt, sie zu erledigen, ist kein Schritt; bleibt danach weniger als zwei, gibt es keine. Aufzählungen bleiben unverändert.

**Ergebnis.**
- Eine bessere Erkennung durch das Modell ist nicht nachgewiesen und war ohne Promptänderung auch nicht zu erwarten.
- Die Beleglage belegt bei echten Ausgaben Datum, Frist und, nach 10.5.6, Uhrzeit überwiegend als „ausdrücklich genannt“; die verbliebenen Widersprüche sind die bekannte Grenze.
- Teilschritte aus Fließtext entstehen im Korpus nicht: Das Modell teilt mehrere Tätigkeiten schon in eigene Aufgaben. Ob sie in echten Postfächern helfen, belegt dieser Lauf nicht.
- Kontextwissen, Bedeutungssuche und Korrekturen je Feld berührt der Lauf nicht (keine Abkürzungen, keine Archivfragen im Korpus).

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
| 10.5.4 | `python -m devtools.check full --workers 12`, `ruff check .`, `mypy` | Bestanden: ruff und mypy ohne Befund, 8.298 Tests bestanden, 1 übersprungen, 55.469 Anweisungen und 15.316 Verzweigungen zu 100 % abgedeckt, 5 Lasttests bestanden. |
| 10.5.4 | Browsersuite | Bestanden: 1.204 bestanden, 234 übersprungen, JavaScript-Abdeckung 100 %, Exit-Code 0. |
| 10.5.5 | `python -m devtools.check full --workers 12`, `ruff check .`, `mypy` | Bestanden: ruff und mypy ohne Befund, 8.300 Tests bestanden, 1 übersprungen, 55.469 Anweisungen und 15.316 Verzweigungen zu 100 % abgedeckt, 5 Lasttests bestanden. |
| 10.5.5 | Browsersuite | Bestanden: 1.204 bestanden, 234 übersprungen, JavaScript-Abdeckung 100 %, Exit-Code 0. |
| 10.5.6 | Modelllauf, `mailhelp-quality-report --source model --baseline quality-reports/baseline-8.9.json` | Gate bestanden; 264 Aufrufe, 0,095 USD, kein technischer Ausfall (siehe oben). |
| 10.5.6 | `python -m devtools.check full --workers 12`, `ruff check .`, `mypy` | Bestanden: ruff und mypy ohne Befund, 8.311 Tests bestanden, 1 übersprungen, 55.485 Anweisungen und 15.322 Verzweigungen zu 100 % abgedeckt, 5 Lasttests bestanden. Die neuen Regressionstests schlugen vor der Korrektur fehl (9 Regeltests, dazu 7 statt 3 Widersprüche im Modelllauf). |
| 10.5.6 | Browsersuite | 1.202 bestanden, 234 übersprungen, 2 Fehler: `test_a_corrected_date_appears_with_its_denominator[mobile]` und `test_the_common_areas_are_one_click_away[narrow]` scheiterten an der bekannten Windows-Netzwerkmeldung `net::ERR_NO_BUFFER_SPACE`. 10.5.6 ändert keine Seite; beide einzeln dreimal wiederholt, 18 von 18 bestanden. |

## Bekannte Grenzen

- Die Beleglage prüft den gespeicherten Text der Quellmail mit festen Mustern. Angaben, die nur in einem Anhang oder einer früheren Mail des Verlaufs stehen, gelten als „abgeleitet“.
- Eine zweite Uhrzeit in der Mail gilt als Widerspruch, auch wenn sie etwas anderes meint (etwa Treffpunkt und Beginn oder die Zeit einer anderen Person im Dienstplan). Ausgenommen sind Endzeit, das Ende einer Zeitspanne, ersetzte Uhrzeiten, Zeitstempel mit Sekunden und Uhrzeiten anderer Vorschläge derselben Mail (seit 10.5.6). Der Hinweis fordert zum Prüfen auf und verhindert nichts.
- Teilschritte erkennt Mailhelp nur, wenn jeder Teil eines Satzes auf ein Verb endet (Deutsch) oder mit einem bekannten Verb beginnt (Englisch). Aufzählungen über mehrere Sätze und Schritte ohne Verb bleiben ungeteilt; Teile behalten den Wortlaut der Mail („Das Formular ausfüllen“). Schon analysierte Mails erhalten Teilschritte erst mit einer neuen Analyse.
- Kontextwissen erkennt Aliase nur wörtlich als ganzes Wort; Abkürzungen in Großbuchstaben nur in Großbuchstaben. Es wirkt auf Vorschlagskarten im Web und auf Archivfragen, nicht auf die Telegram-Karte und nicht auf die Analyse durch das Modell. Ein Vorschlag nennt höchstens fünf Hinweise.
- Die Bedeutungssuche kennt nur die Bedeutungen ihres gepflegten Wortfelds (rund 55 Gruppen in `review/meaning.py`); andere Wörter vergleicht sie nur über ihre Grundform. Fragensatz und Wortfeld stammen aus derselben Hand; die Messung belegt die Abnahmegrenze, nicht die Güte bei beliebigen Fragen. Jedes Wortfeld-Wort der Frage muss in der Mail stehen, deshalb verfehlt „Library deadline?“ seine Mail. Eine Verbesserung mit Embeddings oder einem Modell ist ausdrücklich nicht Teil von 10.5.3.
- Die Korrekturquote vergleicht nur erste und entschiedene Fassung. Nach der Aufbewahrungsfrist gelöschte Fassungen zählen als „ohne gespeicherte Erstfassung“. Die Auflösung eines Widerspruchs durch Wahl einer Quelle zählt als eigene Korrektur. Der Konfigurationsstand ist der Fingerabdruck der Konfiguration der Mail (erste acht Zeichen), kein Modellname.
- Ändert der Nutzer den Beginn, gilt der ganze Beginn als eigene Eingabe. Solange der Mailtext vorliegt, bleibt ein dort belegtes Datum „ausdrücklich genannt“.
- Der Beispielbestand der gemeinsamen Abnahme ist klein und stammt aus derselben Hand wie Regeln und Wortfeld. Er belegt den Vergleich der beiden Stände, nicht die Güte bei echten Postfächern.

## Daten und Rückkehr

- **Vor jeder Rückkehr:** Verarbeitung anhalten und Programmstand, `config.yaml`, `state/` und die getrennt aufbewahrten Geheimnisse sichern.
- **10.5.0:** Kein neuer Bestand. Die Beleglage wird bei jeder Anzeige aus Vorschlag und Mailtext abgeleitet und nur im Arbeitsspeicher zwischengespeichert. Eine Rückkehr auf 10.4.2 entfernt nur die Anzeige.
- **10.5.1:** Kein neuer Bestand; abgeleitete Teilschritte stehen im vorhandenen Feld `subtasks` des Vorschlags. Eine Rückkehr auf 10.5.0 lässt gespeicherte Teilschritte unverändert und bearbeitbar; neue Analysen leiten dann keine mehr aus Fließtext ab.
- **10.5.2:** Neuer Bestand `state/context.json` (`ContextState`, Schema 1). Eine Rückkehr auf 10.5.1 lässt die Datei unbeachtet liegen; Hinweise und Archivvarianten entfallen. Wer sie nicht behalten will, löscht die Einträge vorher auf der Seite oder die Datei bei angehaltenem Dienst.
- **10.5.3:** Kein neuer Bestand. Die Suchdaten liegen nur im Arbeitsspeicher und entstehen aus den gespeicherten Mails neu. Eine Rückkehr auf 10.5.2 entfernt nur die Bedeutungssuche.
- **10.5.4:** Kein neuer Bestand; die Auswertung liest die vorhandenen Fassungen. Eine Rückkehr auf 10.5.3 entfernt nur die Tabelle.
- **10.5.5:** Nur Test und Bericht; eine Rückkehr auf 10.5.4 ändert kein Verhalten.
- **10.5.6:** Kein neuer Bestand. Eine Rückkehr auf 10.5.5 zeigt die vier behobenen Fehlalarme wieder; schon gespeicherte Teilschritte bleiben in beiden Richtungen unverändert.
