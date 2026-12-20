# Mailhelp 9.12 – Kalender und Aufgaben

Lokale Umsetzung der [Planung 9.12](Planung-9.12.md) ab 19. Dezember 2026 auf Basis von 9.11.8
(`292b90be`, deployt ist 9.11.7). Jedes Arbeitspaket erhält einen eigenen Commit. Alle Prüfungen laufen lokal
unter Windows 11 (12 Threads, Python 3.12.10). Push und Deployment der Reihe 9.12 hat der Betreiber am 20.12.2026 freigegeben; seit 20.12.2026, etwa
09:36 UTC, laufen Produktion, Demo und `kunde` auf 9.12.4 (Betriebsnachweis in [Betrieb](Betrieb.md),
dokumentiert mit 9.13.5).
Der Commit-Hash eines Pakets wird mit dem folgenden Paket nachgetragen.

Prüfbefehle je Paket: `python -m devtools.check full --workers 12` (Paketbau, alle Python-Tests mit
100 % Zeilen- und Branch-Abdeckung, Lasttests), danach getrennt
`python -m pytest ui_tests -n 6 --dist worksteal --no-cov`; die Browserprüfung gilt nur mit Exit-Code 0
(auch die JavaScript-Abdeckung), danach `python -m ruff check` und `python -m mypy`.

## AP 36 – Kalendertag vor der Übernahme anzeigen (9.12.0)

**Ausgangslage.** Vor der Bestätigung eines Termins zeigte Mailhelp nur mögliche Dubletten
(`proposals/precheck.py`, seit 9.9.1 auch die Prüfung des Zielkalenders). Was sonst an diesem Tag im Kalender
stand, sah man erst nach dem Eintragen. Wer Datum oder Ziel im Bearbeitungsbereich aus 9.10.9 änderte, konnte
den neuen Tag nicht vorab ansehen. Die Kalenderabfragen der Anbieter lieferten keine Sichtbarkeit; ein privater
Termin einer anderen Person wäre mit Titel erschienen.

**Umsetzung.** `review/calendar_day.py` liest den Tag mit `fetch_events_in_window(..., strict=True)` des
gebundenen Kalenders. Der Tag reicht von lokaler Mitternacht bis zur nächsten in der konfigurierten Zeitzone,
an Umstellungstagen also 23 oder 25 Stunden; beide Versätze werden genannt. Eine Uhrzeit, die wegen der
Umstellung nicht existiert, wird genannt und nicht verschoben. Ganztägige Einträge stehen vorn, gelten für die
Tage bis zu ihrem exklusiven Ende und überschneiden sich nie. Zeitgebundene Einträge überschneiden sich nur
bei echter Überlappung, angrenzende nicht; Termine über Mitternacht tragen „ab Vortag“ oder „bis Folgetag“.
`CalendarOverlapEvent` trägt `visibility` (Google `visibility`, Outlook `sensitivity`, iCalendar `CLASS`) und
`own` (Google `organizer.self`, Outlook `isOrganizer`), beide vom Dublettenabgleich ausgeschlossen. Ein
privater oder vertraulicher Eintrag, der nicht nachweislich eigener ist, erscheint nur als „Belegt“ ohne Titel,
Ort und Link. Lesefehler und fehlender Kalender werden als eigene Meldung gezeigt, nie als leerer Tag.

`web/calendar_day_site.py` stellt `/vorschlag/<mail>/<vorschlag>/kalendertag` bereit (angemeldet, nur GET).
Datum, Uhrzeit und Ziel kommen aus der Adresse; „Vorschau aktualisieren“, „Vortag“ und „Folgetag“ erzeugen
nur neue Ansichten. Die Vorschau behält die Dauer des Vorschlags. Darunter steht der Bearbeitungsbereich mit
den gezeigten Werten; „Änderung speichern“ legt wie bisher eine neue Version an (Sitzung, CSRF, Version,
Einmalschlüssel), die eine eigene Bestätigung braucht. Der Bearbeitungsbereich jedes Terminvorschlags mit
Datum verlinkt die Seite („Kalendertag ansehen“).

**Tests.**

- `tests/review/test_calendar_day_preview_912.py` (14 Tests), darunter:
  - `test_acceptance_summer_time_starts_a_23_hour_day_and_a_skipped_time_is_not_moved_silently`
  - `test_acceptance_winter_time_gives_a_25_hour_day_with_both_two_oclocks`
  - `test_acceptance_all_day_entries_cover_their_days_come_first_and_never_clash`
  - `test_acceptance_overlaps_adjacent_entries_and_entries_over_midnight`
  - `test_acceptance_private_entries_of_others_appear_only_as_busy`
  - `test_acceptance_a_read_error_is_named_and_never_looks_like_a_free_day`
- `tests/web/test_calendar_day_912.py` (13 Tests), darunter:
  - `test_acceptance_the_day_is_shown_read_only_without_any_entry_or_command`: Seite öffnen erzeugt weder einen
    Eintrag noch einen Befehl.
  - `test_acceptance_a_changed_date_and_time_are_previewed_and_saved_only_as_a_new_version`
  - `test_acceptance_a_read_error_is_shown_explicitly`
  - `test_a_changed_target_reads_the_calendar_of_that_profile`
- `ui_tests/test_ui_calendar_day.py` auf Desktop und Telefonen: Kalendertag öffnen, Barrierefreiheitsprüfung,
  anderen Tag vorab ansehen, als neue Version speichern, ohne dass der simulierte Kalender beschrieben wird.

**Nebenbefund.** Der neue Abschnitt der Bedienungsanleitung verdrängte bei der Hilfefrage „Was bedeutet
Eintragung noch nicht bestätigt?“ den passenden Abschnitt „Nach dem Anlegen“ (`test_help_chat_corpus`); der Text
nennt deshalb „Freigabe“ statt „Bestätigung“.

**Ergebnis.**
- `devtools.check full`: 7.939 Tests bestanden, 1 übersprungen; 100 % Zeilen- und Branch-Abdeckung; Lasttests
  bestanden.
- Browsersuite: 1.144 bestanden, 234 übersprungen, Exit-Code 0.
- `ruff` und `mypy` ohne Befund.

**Commit.** `4afcb882` – Mailhelp 9.12.0 – AP 36 – Kalendertag vor der Übernahme anzeigen.

## AP 44 – Duplikate trotz anderer Formulierungen erkennen (9.12.1)

**Ausgangslage.** Die Dublettenprüfung vor der Entscheidungsvorlage (`proposals/precheck.py`) kannte drei
eindeutige Wege: den Ledger der über Mailhelp angelegten Einträge, die UID einer Einladung und den
Kalender-Matcher, ohne Matcher den gleichen Titel. Ein Termin, der im Kalender anders hieß („Elternabend 5b“
statt „Infoabend für Eltern der 5b“), blieb ohne Matcher unerkannt. Mit Matcher entschied allein die KI, ohne
dass die Karte einen Grund nannte. Ein Treffer schloss den Vorschlag sofort als „bereits vorhanden“.

**Umsetzung.** Die eindeutigen Wege bleiben unverändert vorn. Nur wenn keiner trifft, vergleicht
`proposals/similar_events.py` die Einträge desselben lokalen Tages aus dem schon gelesenen Fenster: Titel
(gleich 3 Punkte, ähnlich 2 über `titles_related` mit Wortteilen), gleiche Klasse oder Gruppe 1, Uhrzeit (gleich
2, höchstens zwei Stunden entfernt 1; beide ganztägig 1), Ort 1, Absender der Mail unter Organisator und
Teilnehmern 1, Eintrag aus einer früheren Mail desselben Verlaufs 3. Ab 4 Punkten mit Titel- oder Verlaufsgrund
gilt der beste Eintrag als möglicher Treffer. Ein anderer Tag oder eine andere Klassenangabe schließt ihn aus.
Der Treffer steht als `duplicate_match` mit `similarity_score` und einer Zeile je Grund am offenen Vorschlag;
Web-Karte und Telegram-Karte nennen Termin und Gründe. Die Teilnehmer liefern Google (`attendees`,
`organizer`), Outlook (`attendees`, `organizer`, im `$select` ergänzt) und CalDAV (`ORGANIZER`, `ATTENDEE`); der
Matcher erhält sie nie. Den Verlauf bestimmt `review/threads.created_in_thread` über gemeinsame Message-IDs von
Quellmail und analysierter Mail; die Anwendung reicht ihn nur für die Einträge des Tages ein.

Die manuelle Entscheidung nutzt den vorhandenen, geprüften Weg der Doppelanlage: Die Bestätigung eines
möglichen Treffers fragt nach („Möglicherweise schon im Kalender“), im Web mit **Trotzdem anlegen** und **Schon
im Kalender**, in Telegram mit denselben Knöpfen. „Trotzdem anlegen“ setzt
`explicit_duplicate_create_confirmed_version` auf genau diese Version, „Schon im Kalender“ schließt als
erledigt ohne Schreibzugriff. Beide laufen wie jede Webaktion mit Sitzung, CSRF, Version und Einmalschlüssel.
Findet die Prüfung bei der Bestätigung erstmals einen möglichen Treffer, entsteht eine neue Version. Ein mit
Absender oder Verlauf gefundener Treffer bleibt, auch wenn die Prüfung ohne Mail ihn nicht sieht. „Dublettenprüfung
wiederholen“ prüft mit der gespeicherten Mail.

**Vergleichsbestand.** `tests/fixtures/duplicates_912/pairs.json` enthält 20 synthetische Fälle: 11 Doppelungen,
9 ähnliche, aber verschiedene Termine. Er läuft durch den echten `DuplicatePreCheckService` mit simuliertem
Google-Kalender ohne Matcher. „9.8.13“ zählt nur eindeutige Treffer (gleicher Titel im Fenster), „9.12.1“
zusätzlich mögliche Treffer. Die KI-Entscheidung des Matchers ist nicht Teil des Vergleichs.

| Regel | Erkannte Doppelungen (von 11) | Fehlalarme (von 9) |
| --- | --- | --- |
| 9.8.13 (gleicher Titel) | 2 | 1 („Teamsitzung“ vormittags und nachmittags) |
| 9.12.1 (zusätzlich mögliche Treffer) | 10 | 2 (zusätzlich „Projekt Apollo“ und „Apollo“-Sendung zur selben Zeit) |

Nicht erkannt wird „Kinderarzt U9“ gegenüber „Vorsorgeuntersuchung Paul“: Die Titel teilen kein Wort. Der neue
Fehlalarm schließt nichts ab, sondern führt zur Rückfrage.

**Tests.**

- `tests/services/test_similar_events_912.py` (18 Tests), darunter:
  - `test_acceptance_the_comparison_set_names_hits_and_false_alarms_against_9_8_13`
  - `test_acceptance_a_reworded_parents_evening_is_a_possible_match_with_its_reasons`
  - `test_acceptance_equally_named_events_of_different_weeks_stay_apart`
  - `test_an_identity_found_by_the_matcher_comes_first_and_a_no_still_allows_a_possible_match`
- `tests/web/test_possible_duplicates_912.py` (11 Tests), darunter:
  - `test_acceptance_confirming_asks_and_create_anyway_writes_exactly_this_version`
  - `test_acceptance_already_in_the_calendar_writes_nothing`
  - `test_a_possible_match_found_only_at_confirmation_makes_a_new_version`
- `tests/review/test_thread_entries_912.py` (3 Tests): Teilnehmer von Outlook und CalDAV, Verlauf über
  Message-IDs, Anbindung in der Anwendung.
- Angepasst: drei Tests, deren Ersatz für `check_proposal` den neuen Parameter `mail_context` nicht annahm.

**Nebenbefund.** Auch dieser Abschnitt der Bedienungsanleitung verdrängte zunächst „Nach dem Anlegen“ bei der
Hilfefrage nach einer nicht bestätigten Eintragung; er spricht deshalb von „anlegen“ statt „eintragen“.

**Ergebnis.**
- `devtools.check full`: 7.971 Tests bestanden, 1 übersprungen; 100 % Zeilen- und Branch-Abdeckung; Lasttests
  bestanden.
- Browsersuite: 1.144 bestanden, 234 übersprungen, Exit-Code 0.
- `ruff` und `mypy` ohne Befund.

**Commit.** `2ccaece4` – Mailhelp 9.12.1 – AP 44 – Duplikate trotz anderer Formulierungen erkennen.

## AP 39 – Erinnerungen nach Terminart vorschlagen (9.12.2)

**Ausgangslage.** Seit 8.4 erhielt jeder neue Termin denselben Vorlauf aus der Einstellung des Zielprofils
(Standard 5 Minuten). Ganztägige Termine bekamen keine Erinnerung. Eine Änderung schrieb die Erinnerung neu.
Eine eigene Wahl je Vorschlag gab es nicht.

**Umsetzung.** `external/reminders.plan` bestimmt die Erinnerung eines neuen Termins:

- Die eigene Wahl des Vorschlags (`Proposal.reminder`) geht vor.
- Ist die Erinnerung für das Ziel ausgeschaltet, bleibt sie aus.
- Ganztägige Termine erinnern am Vortag um 18:00 Uhr Ortszeit (360 Minuten vor Mitternacht; die Zeitumstellung
  liegt nie in diesen sechs Stunden).
- Sonst zählt die Terminart nach Wortanfang in Titel oder Ort: Reise 180, Arzt 60, Amt und Prüfung 60, Schule 30,
  Videotermin 10 Minuten. Als wichtig genannte Termine erhalten den doppelten Vorlauf, mindestens 60 Minuten.
- Der eingestellte Vorlauf bleibt das Minimum.

Die Karte nennt Zeitpunkt und Grund, etwa „Erinnerung: 30 Minuten vor Beginn (Vorlauf für Schultermine)“. Der
Bearbeitungsbereich bietet das Feld „Erinnerung“ mit „Vorschlag von Mailhelp“, „Keine Erinnerung“ und festen
Vorläufen (ganztägig: Vortag 18:00 Uhr, Vortag 9:00 Uhr, zwei Tage vorher 18:00 Uhr, zum Beginn des Tages). Jede
andere Wahl erzeugt eine neue Version; die frühere Bestätigung wird abgelehnt.

**Kanäle.** Google (`reminders.overrides`, Methode `popup`, höchstens vier Wochen), Outlook (`isReminderOn`,
`reminderMinutesBeforeStart`, auch ganztägig) und CalDAV (genau ein `VALARM` mit `ACTION:DISPLAY`) unterstützen
eine Erinnerung auf dem Gerät, auch bei ganztägigen Terminen. Die Nachleseprüfung liest sie jetzt auch dort.

**Vorhandene Erinnerungen.** Eine Änderung oder Absage eines vorhandenen Eintrags sendet keine Erinnerung mehr;
der Eintrag behält seine. Ein Ersatz für ein vorhandenes `VALARM` schreibt genau eines. Damit erscheint keine
Erinnerung doppelt.

**Geänderte Tests (beabsichtigte Verhaltensänderung).**

- `tests/external/test_calendar_reminders_84.py`: ganztägig jetzt 360 Minuten statt keiner Erinnerung (Google,
  Outlook, Karte); der PATCH einer Änderung enthält keine `reminders`; ein Termin ohne Terminart heißt
  „Vereinstreffen“ statt „Elternabend“, weil Schultermine jetzt 30 Minuten Vorlauf haben.
- `tests/telegram/test_telegram_cards.py`, `tests/services/test_service_integrations.py`: ganztägige Karten und
  Anlagen mit Erinnerung.
- `tests/external/test_entry_readers.py`: die Erinnerung ist keine Abweichung mehr, die zur Ablehnung führt.

**Nebenbefund (behoben).** Das Entfernen eines angelegten Termins verglich die aus heutigen Regeln berechnete
Erinnerung mit der des Eintrags. Ein mit 5 Minuten angelegter Zahnarzttermin wäre danach als „geändert“
abgelehnt worden. Die Prüfung vor dem Entfernen vergleicht die Erinnerung nicht mehr;
`tests/external/test_external_remove.py` deckte den Fehler auf und dient als Regressionstest.

**Nebenbefund (behoben, Regressionstest).** Die erste Fassung behandelte jede Änderung als vorhandenen Eintrag.
Wird die Änderung eines nicht mehr auffindbaren Termins ausdrücklich neu angelegt
(`explicit_create_fallback_confirmed`), erhielt der neue Eintrag keine Erinnerung und Google setzte seine
Voreinstellung. Der Text eines neuen Eintrags plant die Erinnerung jetzt immer wie für einen neuen Termin
(`reminders.for_new_entry`); `test_regression_a_change_created_anew_because_its_entry_is_gone_gets_the_reminder_of_a_new_entry`
schlug vorher fehl (keine statt 180 Minuten).

**Gespeichertes Format.** `Proposal.reminder` ist optional und fehlt in der gespeicherten Form, solange keine
eigene Wahl besteht; ältere Dateien bleiben gültig und behalten ihren Versionshash. Die Schema-Schnappschüsse
von `Proposal` und den sechs Modellen, die ihn enthalten, sind neu geschrieben.

**Offener Punkt.** „Persönliche Vorgaben“ sind die Einstellungen des Zielprofils und die eigene Wahl je
Vorschlag. Freitext-KI-Anweisungen („mich immer einen Tag vorher erinnern“) wertet Mailhelp für die Erinnerung
nicht aus; das bräuchte eine Prompt-Änderung mit Modelllauf und Freigabe.

**Tests.**

- `tests/external/test_reminder_plan_912.py` (20 Tests), darunter:
  - `test_acceptance_the_lead_follows_the_kind_and_the_importance`
  - `test_acceptance_an_all_day_event_is_reminded_at_18_local_time_also_on_clock_changes`
  - `test_acceptance_an_existing_reminder_appears_only_once`
  - Terminarten, Wichtigkeit, Minimum aus der Einstellung, ausgeschaltete Erinnerung, Texte Deutsch und Englisch.
- `tests/web/test_reminders_912.py` (5 Tests), darunter:
  - `test_acceptance_changing_or_removing_the_reminder_makes_a_new_version_to_confirm`
  - `test_an_all_day_event_offers_evening_times_and_a_change_offers_none`
  - `test_the_confirmed_choice_is_what_the_calendar_receives`

**Ergebnis.**
- `devtools.check full`: 7.996 Tests bestanden, 1 übersprungen; 100 % Zeilen- und Branch-Abdeckung; Lasttests
  bestanden.
- Browsersuite: 1.144 bestanden, 234 übersprungen, Exit-Code 0.
- `ruff` und `mypy` ohne Befund.

**Commit.** `e683563b` – Mailhelp 9.12.2 – AP 39 – Erinnerungen nach Terminart vorschlagen.

## AP 42 – Komplexe Aufgaben in Unteraufgaben gliedern (9.12.3)

**Ausgangslage.** Eine Aufgabe war ein einzelner Eintrag. Mehrere Schritte („Formular ausfüllen,
unterschreiben lassen, abgeben“) standen höchstens in der Beschreibung. Keine Schreiboperation kannte Teilergebnisse.

**Umsetzung.**

- *Modell.* `Proposal.subtasks` enthält bis zu 20 Teilschritte mit stabilem Schlüssel (`s1`, `s2`, …), Text und
  Quelle. Sie gehören zur bestätigten Version. `Proposal.subtask_results` hält je Schlüssel das Ergebnis. Beide
  fehlen in der gespeicherten Form, solange sie leer sind; ältere Dateien und Versionshashes bleiben unverändert
  (Schema-Schnappschüsse neu geschrieben).
- *Bearbeiten.* `/vorschlag/<mail>/<vorschlag>/teilschritte` (Link „Teilschritte bearbeiten“ im
  Bearbeitungsbereich jeder offenen Aufgabe) ändert Hauptaufgabe, Teilschritte und Quellen einzeln. Ein leerer Text
  entfernt einen Schritt; ein neuer erhält den nächsten freien Schlüssel, die anderen behalten ihren. Ohne
  Teilschritte bietet die Seite die Listenpunkte der Beschreibung an (deterministisch, ohne KI-Aufruf). Speichern
  geht über den versionsgebundenen EDIT-Befehl mit Sitzung, CSRF, Version in der Adresse und Einmalschlüssel. Es
  entsteht eine neue Version; eine Freigabe der älteren Version wird abgelehnt.
- *Dienste mit Hierarchie.* Google Tasks (`parent`, Reihenfolge über `previous`) und Todoist (`parent_id`).
- *Dienste ohne Hierarchie.* Microsoft To Do, CalDAV-Listen und Notion erhalten die Teilschritte mit der Aufgabe
  als Liste im Text (`subtasks.flat_text`), in einer einzigen Operation; die Nachleseprüfung erwartet denselben
  Text. Die Seite zeigt diese flache Darstellung als „Vorschau beim Anbieter“.
- *Schreiben.* Erst nach der Anlage (und Prüfung) der Hauptaufgabe schreibt `external/subtasks.complete` die
  Teilschritte, jeder mit dem Schlüssel `mailhelp:<mail>:<vorschlag>:v<version>:<schritt>`. Für einen Schritt
  ohne Ergebnis folgen nacheinander:
  1. erneute Prüfung der Freigabe (Websitzung und unveränderte Version; sonst `blocked` für alle offenen),
  2. Abgleich über den Schlüssel,
  3. Vermerk `writing`,
  4. Anfrage,
  5. Vermerk `created` mit externer ID.

  Ein Schritt mit `writing` oder `uncertain` wird nur abgeglichen und nie erneut gesendet.
  `ConfirmedWriteExecutor.resume` nimmt angelegte Aufgaben mit offenen Teilschritten bei jedem Durchlauf wieder
  auf. Telegram meldet jede Änderung der Zählung, etwa „Teilschritte zu „…“: 3 von 3 angelegt.“

**Offener Punkt.** Die KI schlägt keine Teilschritte vor; das bräuchte eine Prompt-Änderung mit Modelllauf und
Freigabe. Vorgeschlagen werden nur Aufzählungen der Beschreibung.

**Tests.**

- `tests/web/test_task_steps_912.py` (14 Tests), darunter:
  - `test_acceptance_editing_steps_makes_a_new_version_and_the_older_confirmation_is_refused`
  - `test_acceptance_after_an_abort_after_two_of_three_steps_only_the_missing_step_follows`: Abbruch während der
    Antwort auf Schritt 2; beim Neustart wird Schritt 2 über seinen Schlüssel gefunden, nur Schritt 3 gesendet, drei
    Unteraufgaben insgesamt.
  - `test_acceptance_a_step_is_written_only_while_the_confirmation_still_holds`
  - `test_a_step_whose_request_may_have_arrived_is_not_sent_again`
- `tests/external/test_step_writing_912.py` (14 Tests) gegen simulierte Google-Tasks- und Todoist-APIs:
  Reihenfolge und Elternaufgabe, Abgleich nach Abbruch, verlorene Antwort, abgelehnter Schritt, flache
  Darstellung, Kartentexte.

**Nebenbefund (behoben).** Formulare sind auf 20 Felder begrenzt; die Teilschritt-Seite braucht bei 20 Schritten
45. Für `/teilschritte` gelten 60 Felder; `test_wrong_input_is_shown_again_and_saves_nothing` prüft 20 Schritte
plus einen neuen.

**Ergebnis.**
- `devtools.check full`: 8.024 Tests bestanden, 1 übersprungen; 100 % Zeilen- und Branch-Abdeckung.
- Lasttests: 4 bestanden. `test_load_result_latency.py` überschritt die Grenze einmal (Median 531 ms bei 500 ms).
  Die Grenze bleibt unverändert. Ein A/B-Vergleich mit 9.12.2 (`e683563b`), abwechselnd je 10 Einzelläufe:
  - 9.12.3: 10 von 10 bestanden, Mediane 441–498 ms.
  - 9.12.2: 9 von 10 bestanden, Mediane 417–511 ms.

  Das ist kein Rückschritt, sondern der bekannte knappe Abstand unter Windows (siehe Release 9.8).
- Browsersuite: 1.144 bestanden, 234 übersprungen, Exit-Code 0.
- `ruff` und `mypy` ohne Befund.

**Commit.** `a59be3ef` – Mailhelp 9.12.3 – AP 42 – Komplexe Aufgaben in Unteraufgaben gliedern.

## Gemeinsame Abnahme 9.12 (9.12.4)

**Szenario.** `tests/services/test_joint_acceptance_912.py` spielt die vier Pakete gemeinsam durch, mit echten
Schreibadaptern (`HttpWriter` für Google Kalender, `GoogleTasks`) gegen simulierte APIs:

1. Eine Schulmail verschiebt den Elternabend der 4b auf den 21.01. und bittet um eine Rückmeldung in drei Punkten.
2. Im Kalender stehen der alte Termin am 14.01. und am neuen Abend ein eigener Eintrag „Infoabend für Eltern der
   4b“. Die Dublettenprüfung erkennt ihn als möglichen Treffer und nennt die Gründe (AP 44).
3. Die Karte schlägt 30 Minuten Vorlauf für Schultermine vor; im Bearbeitungsbereich wird eine Stunde gewählt
   (AP 39, Version 2).
4. Die Teilschritte der Aufgabe werden aus der Beschreibung übernommen (AP 42, Version 2).
5. Bis zur Bestätigung erhalten Kalender und Aufgabenliste nur lesende Anfragen.
6. Die Bestätigung des Termins fragt nach dem möglichen Treffer, „Trotzdem anlegen“ schreibt. Die Antwort geht
   verloren, nachdem der Kalender den Termin gespeichert hat. Der nächste Durchlauf findet ihn über seinen
   Schlüssel: genau ein neuer Termin mit einer Erinnerung von 60 Minuten; die eigenen Einträge bleiben unverändert.
7. Die Aufgabe wird angelegt, danach ihre Teilschritte. Die Antwort auf den zweiten Schritt geht verloren; er wird
   über seinen Schlüssel gefunden, nicht erneut gesendet. Am Ende stehen genau eine Hauptaufgabe und drei
   Unteraufgaben in der Liste.

**Ergebnis.** Vor der Bestätigung keine Änderung an einem simulierten Dienst; nach den Verbindungsabbrüchen keine
doppelten Einträge.

**Prüfungen 9.12.4.**
- `devtools.check full`: 8.025 Tests bestanden, 1 übersprungen; 100 % Zeilen- und Branch-Abdeckung.
- Lasttests: 4 bestanden, `test_load_result_latency.py` erneut knapp darüber (Median 544 ms). 9.12.4 ändert am
  Anwendungscode nur die Versionsnummer. Danach einzeln drei Läufe mit 425–458 ms, alle bestanden; siehe den
  A/B-Vergleich unter AP 42.
- Browsersuite: 1.144 bestanden, 234 übersprungen, Exit-Code 0.
- `ruff` und `mypy` ohne Befund.

**Commits der Reihe 9.12.**

| Version | Paket | Commit |
| --- | --- | --- |
| 9.12.0 | AP 36 – Kalendertag vor der Übernahme anzeigen | `4afcb882` |
| 9.12.1 | AP 44 – Duplikate trotz anderer Formulierungen erkennen | `2ccaece4` |
| 9.12.2 | AP 39 – Erinnerungen nach Terminart vorschlagen | `e683563b` |
| 9.12.3 | AP 42 – Komplexe Aufgaben in Unteraufgaben gliedern | `a59be3ef` |
| 9.12.4 | Gemeinsame Abnahme 9.12 | `da6ad3cf` |

**Offene Punkte.**

- KI-Anweisungen für Erinnerungen (AP 39) und KI-Vorschläge für Teilschritte (AP 42) brauchen eine Prompt-Änderung
  mit Modelllauf und Freigabe; beide sind nicht umgesetzt.
- Push und Deployment der Reihe 9.12 sind am 20.12.2026 erfolgt (siehe oben).
