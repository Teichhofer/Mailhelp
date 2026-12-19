# Mailhelp 9.10 – Bedienung und Navigation

Lokale Umsetzung der [Planung 9.10](Planung-9.10.md) ab 18. Dezember 2026 auf Basis von 9.9.10
(`dcb52851`, deployt ist 9.9.9). Jedes Arbeitspaket erhält einen eigenen Commit. Alle Prüfungen laufen lokal
unter Windows 11 (12 Threads, Python 3.12.10). Push und Deployment der Reihe 9.10 sind noch nicht
freigegeben. Der Commit-Hash eines Pakets wird mit dem folgenden Paket nachgetragen.

Prüfbefehle je Paket: `python -m devtools.check full --workers 12` (Paketbau, alle Python-Tests mit
100 % Zeilen- und Branch-Abdeckung, Lasttests), danach getrennt
`python -m pytest ui_tests -n 6 --dist worksteal --no-cov`; die Browserprüfung gilt nur mit Exit-Code 0
(auch die JavaScript-Abdeckung).

## AP 14 – Verbindungsstatus einheitlich darstellen (9.10.0)

**Ausgangslage.** Drei Seiten nannten den Zustand einer Verbindung je mit eigenen Wörtern und aus eigener
Quelle: die Statusseite aus den Kontakten seit Dienststart („zuletzt erfolgreich …“, „Fehler beim letzten
Verbindungsversuch“, „noch nicht geprüft (seit Dienststart kein belegter Kontakt)“), **Eigene Verbindungen**
aus der letzten lesenden Prüfung („erreichbar“, „Anmeldung erneuern“, „vorübergehend nicht erreichbar“) und
`/diagnose` mit den Rohzuständen der Prüfung („bereit“, „fehlgeschlagen“). Ein nach dem Start abgelehnter
Google-Zugang stand oben als „Anmeldung fehlgeschlagen.“, auf der Statusseite nach einem Neustart als
„noch nicht geprüft“ und unter **Eigene Verbindungen** nach einer älteren Prüfung als „erreichbar“.
Keine Anzeige hatte Farbe oder Symbol; ein Zustand ließ sich nur über den Wortlaut erkennen. Die beiden
Prüfungen `calendar` und `calendar:1` desselben Kalenders konnten nebeneinander Verschiedenes zeigen.

**Umsetzung.** `web/connection_state.py` leitet je Verbindung einen von vier Zuständen ab: Funktionsfähig
(grün, ✓), Eingeschränkt (gelb, !), Handlung nötig (rot, ✕), Ungeprüft (neutral, ?). Vorrang haben ein
offenes Anmeldeproblem (`connection-health.json`, auch das der OAuth-Anmeldung des Dienstes; eine
Postfach-Anmeldung gilt nur für ihr Postfach) und ein vom Nutzer zu behebender Befund der Zugangsprüfung,
also genau das, was auch der Hinweis oben nennt. Danach ein aktueller Ordnerfehler, sonst das Neuere aus
beobachtetem Kontakt und letzter Prüfung; eine Prüfung einer älteren Konfiguration zählt als ungeprüft.
Netz-, Zeit- und Dienstfehler sind eingeschränkt und verlangen keine Anmeldung. `Site.connection_states()`
sammelt die Belege ohne Anbieteraufruf; Statusseite, **Eigene Verbindungen** und `/diagnose` nutzen sie.
Die Anzeige ist ein Badge mit Farbe, Rand, Zeichen (`aria-hidden`) und Wort; die Statusseite ergänzt
„Stand: …“. `runtime.diagnostics.STATES` und `own_checks.status` entfallen. Neue Klasse `.badge.neutral`.

**Tests.** `tests/web/test_connection_state_910.py` (22 Tests), darunter
`test_acceptance_the_same_connection_shows_the_same_state_on_every_page` (abgelehnte Google-Anmeldung,
Todoist mit Zeitüberschreitung und zwei Postfächer auf Statusseite, **Eigene Verbindungen** und `/diagnose`),
`test_every_state_is_readable_in_the_light_and_the_dark_view` (Kontrast ≥ 4,5:1 aus `app.css` in beiden
Ansichten), `test_every_state_has_its_own_colour_symbol_and_text`,
`test_an_open_sign_in_problem_outranks_an_older_and_a_newer_success`,
`test_a_problem_names_only_its_own_profile_and_mailbox` und
`test_a_check_result_maps_to_one_state_and_a_timeout_demands_no_sign_in`. Browser:
`ui_tests/test_ui_connection_state.py` (vier Zustände in heller und dunkler Ansicht, gemessene Farben,
Barrierefreiheitsprüfung, Zeichen für Bildschirmleser verborgen). Angepasst: `tests/web/test_own_checks.py`
(beide Kalenderzeilen zeigen denselben Zustand), `tests/web/test_status_accounts.py`,
`tests/unit/test_target_check_99.py`, `ui_tests/test_ui_setup.py`, Lokalisierungsbestand.

**Ergebnis.** Python: 7.600 bestanden, 1 übersprungen, 100 % Zeilen- und Branch-Abdeckung, fünf
Lasttests bestanden. Der erste Gesamtlauf fand 45 Abweichungen aus einer Ursache: Das Bearbeitungsskript
hatte `app.css` mit CRLF geschrieben (Zeilenende-Prüfung der Assets) und damit die Versionsprüfsumme in
44 eingefrorenen Seiten geändert; nach LF wurden nur diese Prüfsummen neu erzeugt. Die erste Browserprüfung
fand auf breiten Bildschirmen ein „umbrochenes“ Badge: Das Zeichen war ein `inline-block` mit eigener
Zeilenhöhe; es ist jetzt ein normales Inline-Element. Danach Browser: 1.068 bestanden, 234 übersprungen,
Exit 0.

**Grenzen.** Die Kontakte seit Dienststart liegen nur im Arbeitsspeicher; nach einem Neustart ist eine
Verbindung ohne offenes Problem bis zum nächsten Kontakt oder zur nächsten Prüfung ungeprüft. Die
Prüfknöpfe eines nicht übernommenen Entwurfs zeigen nur dessen eigene Prüfung, weil Kontakte und Probleme
die laufende Konfiguration betreffen. Telegram und IServ haben keine eigene Prüfung auf `/diagnose`.

**Rückkehr.** Auf 9.9.10 zurück ohne Datenänderung; es wird kein Zustand geschrieben.

**Commit.** `ac8f27e6`.

## AP 13 – Verbindungen zentral verwalten (9.10.1)

**Ausgangslage.** Zustand, Ziel und Reparatur einer Verbindung lagen auf vier Seiten: die Statusseite
(nur Betreiber) zeigte den Zustand, **Postfächer** und **Zielprofile** die Einstellungen, `/diagnose` (nur
Betreiber) die Einzelprüfungen. Kunden konnten nur alle eigenen Verbindungen zugleich prüfen; zwei
Google-Profile ließen sich nicht getrennt prüfen, und der Weg zum erneuten Verbinden eines Profils stand nur in
einem Hinweis, solange ein Problem bestand.

**Umsetzung.** `web/connections_site.py` mit `GET /einstellungen/verbindungen` (Kundenroute). Je Konto aus
der Kontenliste der Statusseite eine Karte mit Zustand (AP 14), letzter Prüfung, Umfang, Ziel und den
vorhandenen Abläufen: Postfach-OAuth erneut verbinden, Postfach bearbeiten, bei zentraler Anmeldung
Google/Microsoft/Notion erneut verbinden für genau dieses Profil, Google-Kalender auswählen, sonst
Zielprofil bearbeiten; IServ und Telegram verweisen auf ihre Betreiberseiten. **Jetzt prüfen** nutzt den
vorhandenen Einzelprüfungsweg der Postfachseite mit der Prüfung dieser Verbindung und kehrt über
`zurueck=/einstellungen/verbindungen` zurück (nur dieser Rückweg ist erlaubt). Für Kunden entfallen die
Telegram-Zeile und jeder Link außerhalb der Kundenrouten. Ziele mit Adresse zeigen nur den Servernamen.
Unten steht die Gesamtprüfung **Eigene Verbindungen**. Einstieg aus beiden Einstellungsübersichten.
`MailhelpSite.status_accounts()` ist jetzt öffentlich (vorher `_status_accounts`).

**Tests.** `tests/web/test_connections_910.py` (5 Tests):
`test_acceptance_two_google_profiles_are_checked_and_repaired_separately` (zwei Google-Profile mit zentraler
Anmeldung: getrennte Links, nur Profil 2 zeigt die abgelehnte Anmeldung, **Jetzt prüfen** ruft genau
`profile_check(2, "calendar")` bzw. `(1, "tasks")`), `test_customers_see_their_own_connections_and_operator_pages_stay_closed`
(keine Telegram-Zeile, keine Betreiberlinks; `/diagnose`, `/einstellungen/iserv`, `/einstellungen/zugangsdaten`,
`/status` und `POST /diagnose/pruefen` bleiben 403),
`test_the_operator_sees_every_connection_with_target_scope_and_its_own_pages` (CalDAV-Pfad nicht sichtbar,
deaktiviertes Postfach ohne Prüfknopf), `test_without_configuration_or_setup_runtime_the_page_still_answers`,
`test_a_check_returns_only_to_the_connections_page`. Browser: `ui_tests/test_ui_connections.py` (Einstieg,
Barrierefreiheitsprüfung hell und dunkel, Einzelprüfung, ohne JavaScript).

**Ergebnis.** Python: 7.605 bestanden, 1 übersprungen, 100 % Zeilen- und Branch-Abdeckung, fünf
Lasttests bestanden. Der erste Gesamtlauf fand fünf Nachzüge der neuen Seite: Kachelanzahl der
Einstellungsübersicht (jetzt 18), Seiteninventar `docs/Pruefung-Dokumentation-7.0.md`, die eingefrorene
Einstellungsseite (nur die neue Kachel) und den fehlenden Indexeintrag von `Release-9.10.md` in
`docs/README.md` (seit 9.10.0, dort noch nicht erkannt, weil die Datei erst mit dem Commit erfasst wird).
Browser: 1.072 bestanden, 234 übersprungen, Exit 0.

**Grenzen.** Die Seite nutzt nur bestehende Abläufe; Microsoft- und Notion-Ziele werden weiter auf der
Zielprofilseite gewählt. Eine Prüfung aller Postfächer bleibt eine Prüfung (`imap`), nicht je Postfach.
IServ hat keine eigene lesende Prüfung.

**Rückkehr.** Auf 9.10.0 zurück ohne Datenänderung.

**Commit.** `33877d18`.

## AP 15 – Aus jedem Banner zur passenden Lösung führen (9.10.2)

**Ausgangslage.** Die Hinweise oben auf jeder Seite verlinkten allgemeine Einrichtungsseiten: eine
abgelehnte Anmeldung von Zielprofil 2, ein fehlendes CalDAV-Ziel und ein Todoist-Fehler führten alle zu
**Zielprofile**, ein IServ-Fehler zur IServ-Seite, nicht lesbare Ordner zu **Postfächer**. In einer
Kundeninstanz führten KI-Zugang und Telegram zu `/einstellungen/zugangsdaten` und endeten mit 403;
**Fehler ansehen** öffnete immer die ganze Fehlerliste, auch wenn alle Mails dieselbe Ursache hatten.

**Umsetzung.** `web/problem_banners.py`: `connection_link(service, key, number)` nennt die Karte der
Verbindung auf `/einstellungen/verbindungen` (`#imap-<n>`, `#iserv-<n>`, `#profil-<n>` für eine
Profilanmeldung, `#<dienst>-<n>` für Kalender und Aufgaben; eine Postfachanmeldung führt zu `#imap-<n>`).
Sie ist das Ziel jeder abgelehnten Anmeldung, jedes Ablaufhinweises und jedes Zugriffsfehlers von IServ
und Schreibdiensten, solange es keinen direkteren Weg gibt: Postfach-OAuth erneut verbinden, bei zentraler
Anmeldung `/<anbieter>/verbinden?profile=<n>`. Fehlt ein Ziel, öffnet **Ziel auswählen** beim
Google-Kalender die Auswahl des Profils, bei zentral angemeldetem Microsoft oder Notion die Anmeldung mit
Zielauswahl, sonst die Zielprofilseite. Teilen alle Mails mit Fehler eine Fehlergruppe
(`MailhelpSite._failure_group`, nur wenn es Fehler gibt), lautet der Link
`/mails?state=failed&gruppe=<id>`. `_for_role` hängt an Links zur Verbindungsseite die Seite des Hinweises
als `zurueck` an (nicht auf der Verbindungsseite selbst) und ersetzt für Kunden einen nicht erlaubten Link
(`customer_may_link`) durch den Satz „Das kann nur der Betreiber beheben; bitte ihn informieren.“; ein
nicht erlaubter Zweitlink entfällt. Die Verbindungsseite gibt Abschnitten Anker (`postfaecher`, `iserv`,
`profil-<n>`, `betrieb`) und zeigt **Zurück**, wenn `zurueck` ein lokaler Pfad ist (kein `//`, kein
Schema, nicht die Seite selbst). Der Seitenrahmen übergibt `request.path`.

**Tests.** `tests/web/test_banner_targets_910.py`: Matrix aller 26 Hinweisarten (Anmeldung für Postfach,
Postfach-OAuth, IServ, Profil mit und ohne zentrale Anmeldung, Schreibdienst; Ablauf mit und ohne zentrale
Anmeldung; Zugriffsfehler für KI, Telegram, IServ, Schreibdienst; fehlender Google-Kalender, fehlendes
CalDAV-Ziel, fehlendes Microsoft-Ziel zentral; Ordner; Mails mit Fehler mit und ohne Gruppe; beschädigte
Datensätze; Quarantäne; Stillstand offen und fortgesetzt; Web-Push; Selbsttest; Neustart) × Betreiber und
Kunde: Ziel je Art, für Kunden nur erlaubte Links oder der Alternativsatz. Dazu: Kunde folgt jedem Link ohne
403; Google-Anmeldung abgelehnt → `/google/verbinden?profile=1` antwortet, gelöschter Kalender →
Kalenderauswahl mit Auswahlfeld; eine Fehlergruppe öffnet genau ihre zwei Mails, eine zweite Ursache wieder
die ganze Liste; Rückweg nur für lokale Pfade (acht Fälle, darunter `//evil.example`, `https://…`,
`javascript:`); Karten und Abschnitte, die die Hinweise nennen, existieren. Angepasst:
`test_problem_banners.py`, `test_connection_warnings_web.py`. Browser:
`ui_tests/test_ui_problem_banners.py::test_a_notice_leads_to_the_card_of_its_connection_and_back`
(Hinweis auf `/verlauf` → Karte im sichtbaren Bereich mit „Handlung nötig“ → **Zurück**).

**Ergebnis.** Python: 7.682 bestanden, 1 übersprungen, 100 % Zeilen- und Branch-Abdeckung, fünf
Lasttests bestanden. Der erste Gesamtlauf fand vier Nachzüge: zwei ältere Tests erwarteten noch den Link zur
Zielprofilseite, „Zurück“ stand doppelt im englischen Katalog, und die Bedienungsanleitung zitierte
Beispielnamen, die so nicht in der Oberfläche stehen. Browser: 1.075 bestanden, 234 übersprungen, Exit 0.

**Grenzen.** Ohne zentrale Anmeldung gibt es für Google, Microsoft und Notion keinen Anmeldeweg in der
Weboberfläche; der Hinweis führt dann zur Karte mit Prüfung und Zielprofil. Bei mehreren Fehlergruppen
öffnet der Hinweis die ganze Liste mit der Gruppenübersicht.

**Rückkehr.** Auf 9.10.1 zurück ohne Datenänderung.

**Commit.** `7e0cb8d8`.

## AP 12 – Häufige Einstellungen zuerst zeigen (9.10.3)

**Ausgangslage.** Die Einstellungsübersicht des Betreibers begann mit „Konten und Verbindungen“ (sechs
Kacheln, darunter Zugangsdaten und die lesende Prüfung), dann folgten sechs gleichrangige „Bereiche“ und
„Inhalte“ mit Themen und Absender-Regeln. Benachrichtigungen und Themen lagen damit in der Mitte bzw. am
Ende. Die Kundenübersicht zeigte elf Karten ohne Gliederung.

**Umsetzung.** `web/settings_pages.py`: Abschnitt **Häufig genutzt** (`id="haeufig"`, `COMMON_PATHS`) mit
Postfächern (mit Anzahl), Verbindungen, dem Bereich Benachrichtigungen (mit ausstehenden Änderungen) und
Themen direkt nach „Handlungsbedarf“. Danach nach Aufgabe: **Konten und Zugänge**, **Auswertung und
Antworten** (KI, Antworten und Termine, Absender-Regeln), **Betrieb und Daten** (Allgemein, Daten und
Datenschutz, Erweitert) und **System**. Es bleiben dieselben 18 Kacheln mit denselben Adressen, keine
doppelt. `web/customer_settings.py`: `COMMON` (dieselben vier Bereiche, Benachrichtigungen unter
`/benachrichtigungen`) und `GROUPS` („Kalender, Antworten und Regeln“, „Konto und Verbrauch“); Karten
tragen jetzt `h3` unter der Gruppenüberschrift. `AREAS` bleibt die vollständige Liste. Adressen,
`bereich`-Werte, Weiterleitungen alter Bereiche, Suche und Links auf einzelne Einstellungen sind unverändert;
die Warnung vor ungespeicherten Änderungen (seit 8.5) greift auch beim Wechsel aus einem Bereich.

**Tests.** `tests/web/test_settings_common_910.py` (23 Tests): die vier häufigen Bereiche stehen zuerst
und antworten mit 200; alle 18 früheren Kacheln genau einmal, übrige nach Aufgabe; 18 gespeicherte Adressen
(jeder Bereich, Postfächer, Zielprofile, IServ, Absender, Themen, Diagnose, Verbindungen,
Benachrichtigungsprofil, Suche) öffnen ihre Seite; die drei alten Bereichsadressen leiten weiter; Anker und
Suche finden `timezone`; Kunden sehen dieselben vier Bereiche zuerst, alle erlaubt, insgesamt elf Karten.
Angepasst: `tests/web/test_settings_areas.py`, `ui_tests/test_ui_settings.py`; die eingefrorene
Einstellungsseite (de/en) zeigt die neue Ordnung. Browser: `ui_tests/test_ui_settings_common.py`
(jede der vier Kacheln mit einem Klick, Barrierefreiheitsprüfung hell und dunkel; geänderter Wert, Klick
auf „Alle Einstellungen“ → Rückfrage `beforeunload`, Abbrechen behält den Wert).

**Ergebnis.** Python: 7.705 bestanden, 1 übersprungen, 100 % Zeilen- und Branch-Abdeckung, fünf
Lasttests bestanden. Browser: Der erste Lauf hatte einen Ausfall außerhalb dieses Pakets
(`test_ui_toolbar.py::test_toolbar625_mails_and_evaluation_have_one_primary_action[mobile]`,
`ERR_NO_BUFFER_SPACE` beim Laden einer Ressource unter Windows); einzeln dreimal bestanden, der vollständige
Wiederholungslauf ergab 1.081 bestanden, 234 übersprungen, Exit 0.

**Grenzen.** Die Bereichsnavigation innerhalb eines Bereichs bleibt unverändert. Die Ordnung ist fest und
lernt nicht aus der Nutzung.

**Rückkehr.** Auf 9.10.2 zurück ohne Datenänderung.

**Commit.** `2cf4d295` – Mailhelp 9.10.3 – AP 12 – Häufige Einstellungen zuerst zeigen.

## AP 20 – Ersteinrichtung mit Fortschritt führen (9.10.4)

**Ausgangslage.** Der Einrichtungsassistent zeigte die Schritte nur als Links. Ob ein Schritt bloß
gespeichert oder auch geprüft war, war nicht zu sehen. Ohne Aufgabendienst ließ sich die Einrichtung nicht
abschließen, weil jeder Aufgabendienst Zugangsdaten verlangte und geprüft wurde.

**Umsetzung.** `web/initial_pages.py`: Fortschrittsnavigation mit Prozentanteil, `<progress>` und
Schrittliste (`erledigt`, `gespeichert, noch nicht geprüft`, `offen`, aktueller Schritt mit
`aria-current`); nach Rolle gefilterte Schritte erscheinen nicht. `runtime/initial_setup.py`:
`record_check`/`passed` mit einem signierten Fingerabdruck je geprüftem Schritt in `initial-checks.json`
(keine Klartextwerte); `runtime/initial_checks.py` trägt bestandene Einzelprüfungen und **Alles prüfen** ein.
Neuer Aufgabendienst `none` („Kein Aufgabendienst“): `config/target_settings.py` (`has_tasks`),
`external/no_tasks.py` (`NoTasks` lehnt jede Aufgabe vor einem Dienstaufruf ab), `external/providers.py`,
`processing/pipeline_proposals.py` (keine Aufgabenextraktion), `web/status_accounts.py`,
`app/setup_runtime.py`, Auswahllisten in Einrichtung und Einstellungen; Prüfmeldung `calendar.ok`.
Ein kleiner CSS-Block für `.setup-progress`.

**Tests.** `tests/web/test_setup_progress_910.py` (12 Tests): Abschluss ohne Aufgabendienst bis
`config.yaml`; Anteil 0 → 57 → 71 → 85 → 100 % nur mit Prüfungen der gespeicherten Werte, Rückfall nach
Änderung; fehlgeschlagene Prüfung zählt nicht; **Alles prüfen** trägt 2–4 ein; ein abweichend eingegebenes
Passwort zählt nicht und steht nicht in der Datei; Neustart setzt bei Schritt 4 mit gleichem Anteil fort;
abgebrochene Google-Anmeldung (`access_denied`) bleibt bei Schritt 4 und lässt sich erneut abschließen;
Kunden mit vier Schritten; `NoTasks` und `build_writers`. `tests/profiles/test_profiles_without_tasks_910.py`
(3 Tests): keine `tasks:<n>`-Prüfung, keine Aufgabenzeile, keine Aufgabenextraktion je Zielprofil oder
Richtlinie. Browser: `ui_tests/test_ui_initial_setup.py::test_setup_without_a_task_service_reaches_100_percent_only_after_its_checks`
(drei Geräte, Barrierefreiheitsprüfung); angepasst: `ui_tests/test_ui_customer_setup.py`,
`ui_tests/test_ui_search_documents.py`.

**Ergebnis.** Python: 7.720 bestanden, 1 übersprungen, 100 % Zeilen- und Branch-Abdeckung, fünf
Lasttests bestanden; `_build_writers` blieb durch die ausgelagerte Hilfsfunktion `_notion_writer` unter
80 Zeilen, die eingefrorenen Seiten tragen den neuen Stylesheet-Stand. Browser: Der erste Lauf zeigte zwei
erwartete Abweichungen älterer Tests (neue Auswahl „Kein Aufgabendienst“ in den Einstellungen, neue
Schrittliste der Kundeneinrichtung); angepasst ergab der vollständige Lauf 1.084 bestanden, 234 übersprungen,
Exit 0.

**Grenzen.** Eine Aufgabe, die bei einem Profil ohne Aufgabendienst dennoch entsteht (etwa aus der manuellen
Prüfung eines zu großen Anhangs) oder über Telegram bestätigt wird, wird beim Schreiben abgelehnt und nicht
angelegt. Eine Prüfung vor dem Speichern zählt nur, wenn die gespeicherten Werte genau den geprüften
entsprechen.

**Rückkehr.** Auf 9.10.3 zurück: `task_provider: none` vorher auf einen Aufgabendienst umstellen, sonst
lehnt 9.10.3 die Konfiguration ab; `initial-checks.json` wird ignoriert.

**Commit.** `d8d80db0` – Mailhelp 9.10.4 – AP 20 – Ersteinrichtung mit Fortschritt führen.

## AP 16 – Ergebnisse ohne Neuladen aktualisieren (9.10.5)

**Ausgangslage.** Seit 9.9.6 fragten alle Seiten ihren Stand ab, luden aber bei einer Änderung vollständig
neu (Ausnahme: die Teilansicht von Offen auf dem Desktop). Die Mailliste folgte nur ihren Hinweisen, nicht
ihren Mails; die Verbindungsseite hatte keinen eigenen Stand. Antworten trugen keine Revision, eine
abgelaufene Sitzung ließ die Daten stehen, und bei Verbindungsverlust gab es keinen manuellen Abruf.

**Umsetzung.** Server: `MailhelpSite.revision`, `mails_fingerprint`, `connections_fingerprint`,
`/api/stand` mit `revision` sowie `?seite=mails` und `?seite=zugaenge`; `pages.PAGE_REVISION` und
`LIVE_STATES` setzen `data-revision` und `data-live`. Browser: `app.js` ersetzt den Inhalt live markierter
Seiten an Ort und Stelle, übernimmt geänderte Felder, Fokus und Scrollposition, öffnet zugeklappte Bereiche
mit übernommenen Eingaben, verwirft ältere und überholte Antworten, bietet **Erneut abrufen** an und beendet
nach Sitzungsablauf Anzeige und Abfrage. `open-list.js` nutzt denselben Austausch statt eines eigenen und
setzt Teilansicht, Listenposition und Werkzeugleiste wieder ein.

**Tests.** `tests/web/test_live_results_910.py` (8 Tests: wachsende Revision, getrennte Prozesse,
Live-Seiten und neu ladende Seiten, Mailliste folgt nur Mails und Hinweisen, Verbindungsseite folgt
Zugriffsproblemen und beendeten Prüfungen, Kunden, Sitzungspflicht). Browser:
`ui_tests/test_ui_live_results.py` (zwei Fenster zeigen dieselbe erledigte Entscheidung mit erhaltenem
Fokus, Scroll, Auswahl und Entwurf; ältere Antworten und Seiten verworfen; Verbindungsverlust,
Serverfehler und Wiederaufnahme; Sitzungsablauf über Stand und über Seitenabruf; Verbindungsseite).
Angepasst: `ui_tests/test_ui_review.py`, `ui_tests/test_ui_demo.py`, `ui_tests/test_ui_status_refresh.py`,
`tests/web/test_connection_warnings_web.py`, `tests/web/test_status_refresh_99.py`,
`tests/web/test_web_pages.py`; die eingefrorenen Seiten normalisieren `data-revision`.

**Ergebnis.** Python: 7.728 bestanden, 1 übersprungen, 100 % Zeilen- und Branch-Abdeckung, fünf
Lasttests bestanden. Im ersten Gesamtlauf scheiterte der Hilfeindex: Der längere Abschnitt „Hinweise auf
Probleme“ wurde nur im Deutschen geteilt; der neue Text steht jetzt in beiden Sprachen unter „Ergebnisse ohne
Neuladen“. Browser: Die ersten Läufe zeigten zwei ältere Teilansicht-Tests mit dem bisherigen Verhalten
(Laden trotz ungespeicherter Detailansicht, Neuladen nach Ladefehler; angepasst in
`ui_tests/test_ui_card_polling_paths.py` und `ui_tests/test_ui_comfort.py`), einmal `ERR_NO_BUFFER_SPACE`
unter Windows und drei nicht abgedeckte Stellen in `app.js` (Entwurf und Neuladen auf nicht live
aktualisierten Seiten, `<noscript>`), jetzt durch eigene Fälle geprüft. Der vollständige Lauf ergab 1.099
bestanden, 234 übersprungen, Exit 0.

**Grenzen.** Auf dem Desktop wartet Offen, solange die Detailansicht ungespeicherte Eingaben hat. Ein
angefangener Text ohne eindeutigen Platz im neuen Stand verhindert den Austausch, bis neu geladen wird.
Andere Seiten laden wie bisher neu. Eine Textmarkierung innerhalb ersetzter Inhalte bleibt nicht erhalten.

**Rückkehr.** Auf 9.10.4 zurück ohne Datenänderung; geöffnete Seiten laden danach wieder vollständig neu.

**Commit.** `233fd323` – Mailhelp 9.10.5 – AP 16 – Ergebnisse ohne Neuladen aktualisieren.

## AP 11 – Persönliche Tagesübersicht auf der Startseite anzeigen (9.10.6)

**Ausgangslage.** Die Startseite zeigte nur die offenen Entscheidungen. Termine, fällige Aufgaben und die
Zusammenfassungen des Tages gab es nur im geplanten Briefing, das beim Versand Kalender und Aufgaben abfragt.

**Umsetzung.** `ReviewViews.overview()` sammelt jeden Vorschlag mit Beginn oder Fälligkeit als `AgendaEntry`.
`web/day_overview.py` ordnet sie in den Tag der eingestellten Zeitzone ein (Termine, die den Tag schneiden;
ganztägige Termine bis vor ihr exklusives Enddatum; Aufgaben mit Fälligkeit heute oder früher, früher als
„überfällig“) und zählt offene Vorschläge getrennt als „Heute zu entscheiden“. Wichtige Nachrichten sind die
Zusammenfassungen des Tages (`briefing_aggregate.mail_entry`, mit dem Briefing gemeinsam); `DaySource` liest
eine Mail nur nach einer Änderung ihrer Datei neu. Datenlücken: Kalender- und Aufgabenverbindungen mit
Handlungsbedarf und „Kein Kalender verbunden“. Die Karte ist aufklappbar, nennt den Tag zugeklappt in einer
Zeile, steht über der Liste (unter 720 px direkt nach ihr) und entfällt bei Suche oder Filter. Ihr Digest ist
Teil des Fingerabdrucks von Offen und der Standantwort; `app.js` erhält beim Austausch den Zustand von
`details[id]`.

**Tests.** `tests/web/test_day_overview_910.py` (10 Tests: Abnahme mit Termin über Mitternacht, ganztägigem
Termin, überfälligen Aufgaben und UTC-Zeitpunkten in Europe/Berlin; Tag mit Zeitumstellung; Nachrichten mit
Grenze; Karte mit Links, Datenlücken und leeren Gruppen; Englisch; Startseite ohne Modell-, Briefing- und
Schreibaufruf und ohne Karte bei Filter; Seite und Standantwort stimmen überein und folgen dem Datum;
Datenlücken aus Zugriffsproblemen und ohne Kalender; Nachrichten werden nur nach Dateiänderung neu gelesen).
Browser: `ui_tests/test_ui_day_overview.py` (zugeklappt mit Zusammenfassung, aufgeklappt mit Gruppen, neue
überfällige Aufgabe ohne Neuladen bei offen bleibender Karte, Link zur Quelle; Desktop, iPhone, schmal).
Angepasst: `tests/web/test_web_pages.py` (Standantwort mit Digest).

**Ergebnis.** Python: 7.738 bestanden, 1 übersprungen, 100 % Zeilen- und Branch-Abdeckung, fünf Lasttests
bestanden. Der erste Gesamtlauf scheiterte am Lasttest mit 2.000 Mails (Median 1,19 s statt unter 0,5 s), weil
die Nachrichten bei jeder Änderung alle Mailzustände neu lasen; mit dem dateiweisen Zwischenspeicher lag der
Median im A/B-Vergleich bei 357–421 ms gegenüber 395–400 ms auf 9.10.5. Browser: Der erste Lauf ergab 34
Fehler, weil die Überschrift „Offene Entscheidungen für heute“ mit der Seitenüberschrift kollidierte, Titel
doppelt erschienen und die Karte auf dem schmalen Telefon die erste Entscheidung aus dem ersten Bild schob;
daraus entstanden die aufklappbare Karte, die gezählten Entscheidungen und die Anordnung unter 720 px. Der
vollständige Lauf ergab 1.102 bestanden, 234 übersprungen, Exit 0.

**Grenzen.** Die Übersicht zeigt, was Mailhelp angelegt hat oder anlegen will; Einträge, die direkt im
Kalender oder in der Aufgabenliste entstanden oder dort erledigt wurden, kennt sie nicht (eine dort erledigte
Aufgabe bleibt „überfällig“). Wichtige Nachrichten sind alle Zusammenfassungen des Tages, höchstens fünf
mit Link auf die übrigen.

**Rückkehr.** Auf 9.10.5 zurück ohne Datenänderung; die Karte entfällt.

**Commit.** `44e4b3cd` – Mailhelp 9.10.6 – AP 11 – Persönliche Tagesübersicht auf der Startseite anzeigen.

## AP 17 – Mails gezielt per Checkbox auswählen (9.10.7)

**Ausgangslage.** Die Fehlerliste bot je Mail **Erneut versuchen** und **Ignorieren** sowie Sammelaktionen für
alle Fehler oder eine Gruppe. Eine Teilmenge ließ sich nicht wählen; nach einer Sammelaktion nannte die Liste
nur, wie viele Mails übersprungen wurden, nicht welche und warum, und ein Abbruch bei voller Warteschlange
blieb unbenannt.

**Umsetzung.** `web/failure_selection.py`: Kästchen je fehlgeschlagener Zeile (`<id>:<Analyserunde>`, über das
`form`-Attribut am GET-Formular `fehlerauswahl`), **Alle auf dieser Seite markieren**, Seitenknöpfe, die die
Markierungen mitsenden, und der Hinweis auf Markierungen anderer Seiten; `ArchiveSite.selection_parameters`
liest bis zu 200 Markierungen. `failure_batch`: Bestätigung „die n markierten Mails“ mit „Nicht ausführbar“ und
Grund je Mail (`blocked_reason`), Rückweg mit Markierungen; die Ausführung meldet veraltete Mails
(`geaendert`) und bei voller Warteschlange nicht eingereihte (`voll`) mit Kennung, die Liste nennt sie mit
Betreff und bereits eingereihte als Anzahl.

**Tests.** `tests/web/test_failure_selection_910.py` (13 Tests: Abnahme mit 27 Fehlern, drei Markierungen über
zwei Seiten, einer Änderung vor der Ausführung und doppeltem Absenden; ganze Seite markieren mit erhaltenen
Markierungen und Seite; nicht ausführbare Mails mit Grund und leere Auswahl; Kästchen nur in der Fehlerliste;
gefälschte und zu große Auswahlen; Schlüsselkonflikt; ungültige Ergebnisangaben). Browser:
`ui_tests/test_ui_failure_selection.py` (Markieren über zwei Seiten und zurück, Änderung vor der Bestätigung,
Doppelklick reiht genau zwei ein; Seite markieren, nicht ausführbare Mail, Rückweg mit Markierung). Angepasst:
`tests/web/test_failure_list.py` (übersprungene und nicht eingereihte Mails werden jetzt benannt).

**Ergebnis.** Python: 7.751 bestanden, 1 übersprungen, 100 % Zeilen- und Branch-Abdeckung, fünf Lasttests
bestanden. Der erste Gesamtlauf scheiterte an der Dokumentationsprüfung, weil die Anleitung „Auf anderen
Seiten markiert: 2“ mit Zahl zitierte; die Stelle ist umformuliert. Browser: 1.108 bestanden, 234
übersprungen, Exit 0.

**Grenzen.** Höchstens 200 Markierungen auf einmal; mehr lehnt die Bestätigung ab. Ändert sich der Filter
(Suche, Gruppe), beginnt die Auswahl neu. Markierungen leben nur in der Adresse der Seite, nicht über die
Sitzung hinaus.

**Rückkehr.** Auf 9.10.6 zurück ohne Datenänderung; die Sammelaktionen für alle oder eine Gruppe bleiben.

**Commit.** `690021b1` – Mailhelp 9.10.7 – AP 17 – Mails gezielt per Checkbox auswählen.

## AP 19 – Globale Suche über vier Bereiche anbieten (9.10.8)

**Ausgangslage.** Mails, Einstellungen und Vorschläge hatten je eine eigene Suche; wer nicht wusste, wo
etwas steht, musste mehrere Seiten durchsuchen. Aufgaben und Termine ließen sich gar nicht nach Text finden.

**Umsetzung.** `web/global_search.py`: `GET /suche` (Menüpunkt **Suche** im Arbeitsbereich) kombiniert
`ArchiveQueries.search` für Mails (Fundstelle über das bisherige `hit_excerpt`), eine Textsuche über Titel,
Beschreibung und Ort der gespeicherten Vorschläge (Cache je Datei über `store.scan`) und `settings_search`.
Je Bereich Anzahl, fünf Zeilen mit Direktlink und ein Link zu allen Treffern. Gefiltert wird vor dem
Rendern: Einträge nur zu Mails im Index, Postfach für Mails und Einträge, Kunden nur Bereiche und
Einstellungen, die sie öffnen dürfen (ohne `/einstellungen?bereich=…`). Kundenroute `/suche` freigegeben.

**Tests.** `tests/web/test_global_search_910.py` (6 Tests: Abnahme mit Treffern und Links in allen vier
Bereichen ohne KI-Aufruf, Ort als Suchfeld, „Keine Treffer.“ je Bereich; gelöschte Mail entfernt Zeilen,
Vorschautext und Zahlen; Kunde sieht nur erlaubte Einstellungen und keine Betreiberzahl; Postfachfilter;
viele Treffer verlinken auf die vollständigen Listen; leere Eingabe, beschädigte Vorschläge und
einmaliges Lesen je Datei). Browser:
`ui_tests/test_ui_global_search.py` (Suche über das Formular, vier Bereiche, Links zu Aufgabe und Mail,
„Keine Treffer.“; Prüfung von Überschrift und Tippflächen auf Desktop und iPhone).

**Ergebnis.** Python: 7.757 bestanden, 1 übersprungen, 100 % Zeilen- und Branch-Abdeckung, fünf Lasttests
bestanden. Browser: 1.111 bestanden, 234 übersprungen, Exit 0. Der erste Browserlauf scheiterte, weil `/suche`
als neuer Menüpunkt in der Seitenliste der Browserprüfungen fehlte (`ui_tests/checks.py`, jetzt mit Layout-
und Sprachprüfung); der zweite an einem Wettlauf im Browsertest von AP 17, der eine zweite `CommandInbox` auf
dem laufenden Speicher öffnete und dabei eine gerade geschriebene Zulassungsdatei löschen wollte. Der Test liest
jetzt die Warteschlange der laufenden Anwendung.

**Grenzen.** Die Suche findet Wörter vollständig enthalten (wie die Mailsuche), keine unscharfen Treffer.
Aufgaben und Termine werden nach Titel sortiert, nicht nach Relevanz. Kundinnen und Kunden erhalten keinen
Link „Alle Treffer in Einstellungen“, weil ihre Einstellungsseite keine Suche hat.

**Rückkehr.** Auf 9.10.7 zurück ohne Datenänderung; der Menüpunkt entfällt, alle anderen Suchen bleiben.

**Commit.** `83823c13` – Mailhelp 9.10.8 – AP 19 – Globale Suche über vier Bereiche anbieten.

## AP 21 – Vorschläge direkt in der Liste bearbeiten (9.10.9)

**Ausgangslage.** Ein Vorschlag ließ sich nur über **Felder bearbeiten** auf einer eigenen Seite mit
ISO-Zeitangaben ändern. Ein Zielprofil wurde getrennt umgestellt, jeweils mit eigener Version. Ein Konflikt
mit einer parallelen Telegram-Änderung zeigte nur „inzwischen geändert“, ohne die Werte.

**Umsetzung.** `web/inline_edit.py`: **Bearbeiten** auf jeder offenen Karte der Liste (aufklappbar in derselben
Zeile wie **Beschreibung und Beleg**, damit eine geschlossene Karte nicht höher wird) und der
Detailansicht (Desktop) mit Titel, Datum, Uhrzeit und gegebenenfalls Zielprofil. Prüfung je Feld mit
`aria-invalid` und Fehlertext. Termine behalten ihre Dauer, ganztägige verschieben sich um ganze Tage,
Uhrzeiten in der Zeitumstellung werden abgewiesen. Das Formular ist über die Adresse
(`?version=`) und die Feld-IDs an die Version gebunden. Abweichung oder Entscheidung: 409 mit jetzigem Stand
neben den Eingaben und Editor für die neue Version. `ReviewCommand(EDIT)` darf `target_profile` mit
`proposal_hash` tragen; `ReviewService` stellt Zielprofil und Felder in einer Version um. Gleicher
Idempotenzschlüssel leitet zum ersten Ergebnis.

**Tests.** `tests/web/test_inline_edit_910.py` (19 Tests: Abnahme mit neuer Version, erhaltener Dauer, keinem
Schreibzugriff und abgewiesener älterer Bestätigung aus Web und Telegram; Telegram-Änderung als Konflikt mit
anschließendem Speichern für Version 3; entschiedener Vorschlag; sieben Feldfehler; nichts geändert; Aufgabe
verschieben, mit Uhrzeit, ohne Datum, Zeitumstellung; ganztägiger Termin, Termine ohne Ende und Konflikt ohne
Uhrzeitzeile; doppeltes Absenden auch nach der Ausführung; abgewiesene Adresse, Schlüssel und Warteschlange;
keine Bearbeitung für fremde oder neuere Stände; Zielprofil und Titel in einer Version und zurück; Befehl nur
mit Profil und Hash, ohne Zielprofile abgewiesen). Browser: `ui_tests/test_ui_inline_edit.py` (Bearbeiten auf
Telefon in der Karte und auf dem Desktop in der Detailansicht, leerer Titel vom Browser gehalten, Telegram-
Änderung bei offenem Entwurf: Entwurf bleibt, Speichern zeigt den Konflikt, danach gespeichert).

**Ergebnis.** Python: 7.776 bestanden, 1 übersprungen, 100 % Zeilen- und Branch-Abdeckung, fünf Lasttests
bestanden. Browser: 1.120 bestanden, 234 übersprungen, Exit 0. Der erste Browserlauf zeigte 21 Fehler: Der
Hinweis des Editors enthielt „Angelegt“, worauf die Wischtests als Erfolg warten, und die zugeklappte Zeile machte
Karten auf 320 px breiten Telefonen höher als erlaubt (835 statt höchstens 793 px). Der Hinweis ist umformuliert,
und **Bearbeiten** (vorher „Schnell bearbeiten“) klappt in derselben Zeile wie **Beschreibung und Beleg** auf. Ein
früher Browsertest deckte außerdem auf, dass die Live-Aktualisierung einen Entwurf auf die neuere Version übertrug;
seitdem tragen die Feld-IDs die Version. Im zweiten Lauf fehlte die Skriptabdeckung von fünf Zeilen in
`settings.js`, weil `test_an_error_keeps_the_form_search_usable` die Seite per Formular verließ, bevor die
Abdeckung gesammelt war; der Test sammelt jetzt vorher.

**Grenzen.** Beschreibung, Ort und Videolink bleiben in **Felder bearbeiten**. Fehler des Servers (etwa die
Zeitumstellung) erscheinen auf einer eigenen Seite mit dem Editor, nicht in der Liste; einfache Fehler hält
bereits der Browser am Feld fest. Ein offener Entwurf hält die Live-Aktualisierung der Seite an, bis er
gespeichert oder verworfen ist.

**Rückkehr.** Auf 9.10.8 zurück ohne Datenänderung; die neuen Versionen sind gewöhnliche Vorschlagsversionen.
Ein noch eingereihter `EDIT`-Befehl mit Zielprofil würde von 9.10.8 abgewiesen und müsste neu gesendet werden.

**Commit.** `e5db1c19` – Mailhelp 9.10.9 – AP 21 – Vorschläge direkt in der Liste bearbeiten.

## Gemeinsame Abnahme für 9.10 (9.10.10)

**Ablauf.** `ui_tests/test_ui_acceptance_910.py` läuft auf Desktop, schmalem Telefon (320 px) und iPhone, mit
simulierten Diensten und synthetischen Daten:

- `test_acceptance_from_the_first_sign_in_through_the_connections_to_a_changed_proposal`: Erster Login mit dem
  per Telegram gesendeten Code, Startseite mit Tagesübersicht (AP 11), Einstellungen, **Verbindungen** mit
  Zustand je Zugang und **Jetzt prüfen** (AP 12, 13, 14), Suche nach „Elternabend“ (AP 19) und Sprung zum
  Vorschlag, dort **Bearbeiten** der Uhrzeit (AP 21). Ergebnis: Version 2, Beginn 18:30 Uhr, weiterhin zur
  Bestätigung offen, kein Schreibzugriff.
- `test_acceptance_two_sessions_keep_typed_input_and_show_a_parallel_change`: Zwei getrennt angemeldete
  Sitzungen. B tippt einen Titel, A legt einen anderen Vorschlag an. Auf dem Telefon übernimmt B den neuen
  Stand und behält den Entwurf (AP 16); auf dem Desktop wartet die Liste, solange die Detailansicht ungespeicherte
  Eingaben hat. Danach ändert A den Vorschlag, den B bearbeitet; B speichert und sieht **Vorschlag
  inzwischen geändert** mit dem Titel von A. Gespeichert bleibt der Stand von A, angelegt ist nur der
  ausdrücklich bestätigte Termin.
- `test_acceptance_a_customer_sees_only_its_own_pages_and_settings`: In der Kundenrolle fehlen Status,
  Auswertung und Abgleich in der Navigation, `/status` antwortet 403, und die Suche nach „Zeitzone“ nennt
  Einstellungen, aber keinen Betreiberbereich.

Jede Station prüft zusätzlich genau eine Überschrift, Tippflächen und Kontraste (`audit`). Die
Paket-Abnahmen der Arbeitspakete (siehe oben) bleiben Teil der Gesamtprüfung.

**Prüfung des Abnahmestands.** Python: 7.776 bestanden, 1 übersprungen, 100 % Zeilen- und Branch-Abdeckung,
die fünf Lasttests bestanden. Der erste Gesamtlauf scheiterte, weil der Hilfeindex nach dem Versionswechsel
nicht neu erzeugt war („Hilfebestand gehört zu einer anderen Version“); nach `python -m devtools.help_index`
bestand er. Browser: 1.129 bestanden (davon neun Abnahmefälle), 234 übersprungen, Exit 0 mit vollständiger
Skriptabdeckung. Beim Entwurf der Abnahme zeigte sich, dass die Desktop-Liste bei ungespeicherten Eingaben in
der Detailansicht nicht aktualisiert (Verhalten aus 9.10.5); der Abnahmefall prüft das ausdrücklich.
9.10.10 ändert keinen Anwendungscode.

## Commits der Reihe 9.10

| Version | Paket | Commit |
| --- | --- | --- |
| 9.9.10 | Ausgangsstand | `dcb52851` |
| 9.10.0 | AP 14 – Verbindungsstatus einheitlich darstellen | `ac8f27e6` |
| 9.10.1 | AP 13 – Verbindungen zentral verwalten | `33877d18` |
| 9.10.2 | AP 15 – Aus jedem Banner zur passenden Lösung führen | `7e0cb8d8` |
| 9.10.3 | AP 12 – Häufige Einstellungen zuerst zeigen | `2cf4d295` |
| 9.10.4 | AP 20 – Ersteinrichtung mit Fortschritt führen | `d8d80db0` |
| 9.10.5 | AP 16 – Ergebnisse ohne Neuladen aktualisieren | `233fd323` |
| 9.10.6 | AP 11 – Persönliche Tagesübersicht auf der Startseite anzeigen | `44e4b3cd` |
| 9.10.7 | AP 17 – Mails gezielt per Checkbox auswählen | `690021b1` |
| 9.10.8 | AP 19 – Globale Suche über vier Bereiche anbieten | `83823c13` |
| 9.10.9 | AP 21 – Vorschläge direkt in der Liste bearbeiten | `e5db1c19` |
| 9.10.10 | Gemeinsame Abnahme | dieser Commit (Hash in `git log`) |

Alle Commits liegen lokal auf `main`. Es gab keinen Push und kein Deployment; Git-Sicherung auf dem Server,
Veröffentlichung und Server-Update sind damit noch offen.
