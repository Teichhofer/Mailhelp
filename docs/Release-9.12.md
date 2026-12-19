# Mailhelp 9.12 – Kalender und Aufgaben

Lokale Umsetzung der [Planung 9.12](Planung-9.12.md) ab 19. Dezember 2026 auf Basis von 9.11.8
(`292b90be`, deployt ist 9.11.7). Jedes Arbeitspaket erhält einen eigenen Commit. Alle Prüfungen laufen lokal
unter Windows 11 (12 Threads, Python 3.12.10). Push und Deployment der Reihe 9.12 sind noch nicht freigegeben.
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
