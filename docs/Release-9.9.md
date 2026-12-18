# Mailhelp 9.9 – Stabilität und Zuverlässigkeit

Lokale Umsetzung der [Planung 9.9](Planung-9.9.md) ab 18. Dezember 2026 auf Basis von 9.8.13
(`5b7d3a4b`). Jedes Arbeitspaket erhält einen eigenen Commit. Alle Prüfungen laufen lokal unter
Windows 11 (12 Threads, Python 3.12.10). Es gibt keinen Push und kein Deployment; Windows- und
Linux-CI liefen deshalb nicht. Der Commit-Hash eines Pakets wird mit dem folgenden Paket nachgetragen.

Prüfbefehle je Paket: `python -m devtools.check full --workers 12` (Paketbau, alle Python-Tests mit
100 % Zeilen- und Branch-Abdeckung, Lasttests), danach getrennt
`python -m pytest ui_tests -n 6 --dist worksteal --no-cov`. Das Test-Temp-Verzeichnis lag über
`MAILHELP_TEST_TEMP` in einem Sitzungsordner, weil das Standardverzeichnis für diese Sitzung gesperrt war.

## AP 01 – Abgelaufene Google-Anmeldungen erkennen (9.9.0)

**Ausgangslage.** Bis 9.8.13 galt jede Nicht-200-Antwort des Google-Tokenendpunkts (auch 500, 503,
429) und jede unlesbare Antwort als abgelehnte Anmeldung. Beim zentralen Anmeldedienst galten auch
`temporarily_unavailable` und `missing_scopes` als Ablehnung. Folge: Hinweis „Anmeldung
fehlgeschlagen“ mit Aufforderung zur Neuanmeldung bei bloßer Störung; in der Telegram-Verarbeitung
beendete ein solcher `OAuthTokenError` den Dienst (`fatal_google_oauth_error`). Ein abgelehnter
Google-Zugang eines Profils ergab zusätzlich je Kalender und Aufgabenliste einen eigenen Hinweis. Eine
von Google genannte Ablaufzeit wurde verworfen. Reproduziert vor dem Fix mit einem simulierten 503 und
den beiden Dienstcodes: alle drei endeten in `token_refresh_denied` und `OAuthTokenError`.

**Umsetzung.** Direkter und gehosteter Tokenabruf unterscheiden `token_refresh_denied` (Ablehnung),
`token_scope_missing` (fehlende Berechtigung, Ursache `scope_missing`) und `token_refresh_failed`
(Störung, `ExternalUnavailable`). Der Anmeldedienst gibt `refresh_token_expires_in` als
`refresh_expires_in` weiter, nur solange Google es nennt. Die Instanz speichert das Ende in
`connection-expiry.json` und kündigt es drei Tage vorher an. Ein abgelehnter Google-Zugang ergibt
einen Hinweis mit „Google erneut verbinden“ für dasselbe Profil.

**Tests.** `tests/unit/test_google_sign_in_99.py` (32 Tests), darunter
`test_regression_a_provider_outage_is_no_refused_renewal`,
`test_regression_the_central_service_being_busy_is_no_refused_renewal`,
`test_regression_a_missing_right_is_named_as_such`,
`test_regression_a_refused_google_sign_in_is_one_notice_leading_to_the_same_profile`,
`test_a_timeout_or_network_error_never_demands_a_sign_in`,
`test_the_expiry_warning_appears_only_close_to_a_known_date`,
`test_the_auth_service_passes_on_only_the_end_google_named`. Angepasst:
`tests/external/test_google_oauth.py::test_authorization_failures_are_classified_and_logs_are_redacted`
und `tests/services/test_access_check.py` (unlesbare Antwort ist Störung). Nebenbefund: der
Archivtest erfasste `Planung-10.0.md` als Plan 1.x; Muster auf `Planung-[1-6].*.md` korrigiert.

**Ergebnis.** Python: 7.441 bestanden, 1 übersprungen, 100 % Zeilen- und Branch-Abdeckung, fünf
Lasttests bestanden. Browser: 1.062 bestanden, 234 übersprungen.

**Grenzen.** Google nennt eine Ablaufzeit nur bei zeitlich begrenzter Freigabe; sonst erscheint keine
Vorwarnung. Der Anmeldedienst hält die Restzeit nur im Arbeitsspeicher; nach seinem Neustart ist sie
bis zur nächsten Erneuerung unbekannt. Der Anmeldedienst muss für die Vorwarnung im gehosteten Betrieb
mit aktualisiert werden; ältere Dienste liefern einfach kein Ende.

**Rückkehr.** Auf 9.8.13 zurück: `connection-expiry.json` wird ignoriert und kann bleiben. Der
Verbindungsstatus `connection-health.json` behält sein Schema.

**Commit.** `a2ba8196`.

## AP 09 – Kalender und Aufgabenlisten prüfen (9.9.1)

**Ausgangslage.** Die Zugriffsprüfung las nur das Ziel (`GET /calendars/{id}`, Liste, PROPFIND), nie das
Schreibrecht; ein schreibgeschütztes Ziel fiel erst beim Schreiben auf. Ein gelöschter Google-Kalender
(404) erzeugte `target_access_failed`, das der Verbindungsstatus als `permission_denied` speicherte.
Dieser Hinweis „Zugriff verweigert“ verdrängte „Ziel nicht gefunden → Ziel auswählen“. Microsoft Graph
und CalDAV meldeten 403 und 404 gleich als `target_missing`.

**Umsetzung.** `check_target()` je Anbieter (nur GET/PROPFIND), Ursache `read_only`, getrennte Haltung
von Anmelde- und Zielbefund in `AccessProblems`, Schreibrecht auf der Statusseite. 404 und deaktivierte
Schnittstelle zählen nicht mehr als Anmeldeproblem. Nebenbei zwei mypy-Fehler behoben
(`access_checks.py`, `processing_actions.py`), ohne Verhaltensänderung.

**Tests.** `tests/unit/test_target_check_99.py`, darunter
`test_regression_a_deleted_calendar_is_no_refused_access_in_the_sign_in_status`,
`test_a_read_only_google_calendar_is_refused_with_its_own_reason`,
`test_a_read_only_caldav_task_list_is_refused_and_a_missing_one_named`,
`test_a_renamed_calendar_with_the_same_id_stays_valid`,
`test_the_access_check_reports_rights_and_the_matching_dialog_for_each_case` (gelöschter Kalender,
schreibgeschützte Liste, fehlendes Ziel; nur lesende Anfragen) und
`test_a_refused_sign_in_hides_but_keeps_the_target_finding`.

**Ergebnis.** Python: 7.475 bestanden, 1 übersprungen, 100 % Zeilen- und Branch-Abdeckung. Im
Gesamtlauf überschritt `test_an_action_shows_its_result_within_half_a_second_with_two_thousand_mails`
die Grenze knapp (508,9 ms statt 500 ms); drei Einzelwiederholungen bestanden. Der Test misst den
Aktionspfad, den AP 09 nicht berührt; die Grenze ist unter Windows bekannt knapp. Die übrigen vier
Lasttests bestanden. Browser: 1.062 bestanden, 234 übersprungen.

**Grenzen.** Todoist und Notion nennen kein Schreibrecht; es bleibt „ungeprüft“. Ohne das
Kalenderlistenrecht bleibt ein Google-Kalender ebenfalls ungeprüft. Eine im Verbindungsstatus
gespeicherte alte Meldung zu einem gelöschten Kalender verschwindet mit der nächsten erfolgreichen
Zielwahl.

**Rückkehr.** Auf 9.9.0 zurück ohne Datenänderung; `rights` in Ereignissen wird ignoriert.

**Commit.** `b4bb7cd1`.

## AP 04 – Fehler mit konkretem nächsten Schritt erklären (9.9.2)

**Ausgangslage.** Empfehlungen hingen nur am Fehlercode. Jede dauerhaft abgelehnte Anfrage war
`permanent_adapter_error` mit „Zugangsdaten und Kontostand beim Anbieter prüfen“, auch eine vom
KI-Anbieter als ungültig abgelehnte Anfrage (HTTP 400, Anlass 9.8.7). Hinweise oben auf der Seite
nannten Wirkung und Link, aber keinen nächsten Schritt. Kunden und Betreiber sahen dieselbe Empfehlung.

**Umsetzung.** `support/diagnosis.py` mit Funktion, Auswirkung, nächstem Schritt und Betreiberteil je Code;
neutrale Diagnose `unknown`. KI-Ursache aus dem HTTP-Status als `ValidationIssue` (kein neues Schema).
Fehlerkarte, kopierter Bericht (`Diagnose:`) und Problemhinweise nutzen den Katalog.

**Tests.** `tests/unit/test_diagnosis_99.py`, darunter
`test_regression_an_invalid_ai_request_is_explained_as_such_in_the_pipeline`,
`test_an_expired_grant_a_missing_target_and_an_invalid_ai_request_are_three_different_hints`,
`test_customer_and_operator_get_the_same_cause_but_only_the_operator_the_repair_place` (kein Schlüssel,
keine Anbieterantwort, kein Mailtext im Bericht), `test_every_diagnosis_is_complete_in_german_and_english`,
`test_an_unknown_cause_gets_a_neutral_diagnosis`.

**Ergebnis.** Python: 7.488 bestanden, 1 übersprungen, 100 % Zeilen- und Branch-Abdeckung, fünf
Lasttests bestanden. Browser: 1.061 bestanden, 234 übersprungen, 1 fehlgeschlagen:
`test_overview_refreshes_itself_but_never_discards_typed_text[mobile]` wartete 5 s vergeblich auf den
Hinweis „Neue Daten“. Auf einem Export genau dieses Stands bestand der Test dreimal in allen drei
Gerätevarianten; der Pfad (Übersichtsstand) ist von AP 04 nicht berührt. Gewertet als Zeitausreißer
unter Parallellast.

**Grenzen.** Die KI-Ursache wird nur für dauerhaft abgelehnte Aufrufe in KI-Schritten bestimmt; andere
dauerhafte Ablehnungen behalten die allgemeine Empfehlung. Ältere Fehler ohne Ursache zeigen die
bisherige Empfehlung.

**Rückkehr.** Auf 9.9.1 zurück ohne Migration: Die zusätzliche Ursache ist ein gewöhnlicher Eintrag in
`validation_errors` und wird von älteren Versionen als Validierungshinweis ohne Feldpfad gelesen.

**Commit.** `60e47517`.

## AP 07 – Fehler nach Ursache gruppieren (9.9.3)

**Ausgangslage.** Die Fehlerliste zeigte jede fehlgeschlagene Mail einzeln. 25 gleichartige Fehler der
Terminerkennung waren 25 Zeilen ohne Hinweis, dass sie eine gemeinsame Ursache haben; Sammelaktionen
galten immer für alle Fehler.

**Umsetzung.** `review/failure_groups.py` gruppiert nach Postfach (mit ihm das Zielprofil), Stufe, dem
Dienst der Stufe und der stabilen Ursache `error_reporting.failure_cause` (Diagnosecode aus AP 04). Der
Archivindex trägt Ursache, Zeitpunkt und Gruppenkennung; Gruppen und gefilterte Liste
(`/mails?state=failed&gruppe=<id>`) stammen aus demselben Index. Die Kennung ist ein Hash aus Stufe,
Ursache und Konto ohne Inhalt. Mit gewählter Gruppe gelten die Sammelaktionen nur für diese Gruppe.
Jede Instanz hat eigenen Zustand; Gruppen mischen keine Instanzen.

**Regression.** Die KI-Ursache einer früheren Ablehnung (etwa HTTP 400) blieb stehen und erklärte eine
spätere Ablehnung ohne HTTP-Status derselben Stufe; die Mail wäre der falschen Gruppe zugeordnet worden.
Jetzt wird die Ursache bei jeder dauerhaften Ablehnung ersetzt. Nebenbefund: Der AP-04-Test zur
wiederholten Ablehnung löste keinen echten zweiten Aufruf aus, weil die nachgestellte Wiederholung den
Versuchszähler nicht löschte; der Test zählt jetzt die Aufrufe.

**Tests.** `tests/web/test_failure_groups_99.py`, darunter
`test_twenty_five_equal_event_detection_errors_form_one_group_of_twenty_five`,
`test_the_mime_limit_and_a_calendar_error_stay_separate`,
`test_after_a_repair_single_and_group_counts_agree`,
`test_an_unfound_cause_is_never_attached_to_a_known_one`,
`test_regression_an_earlier_ai_cause_does_not_explain_a_later_refusal_without_status` (vor dem Fix rot),
`test_the_batch_action_of_a_group_applies_to_that_group_only`, `test_a_forged_group_filter_is_refused`,
`test_the_groups_are_shown_in_english`; angepasst
`tests/unit/test_diagnosis_99.py::test_regression_an_invalid_ai_request_is_explained_as_such_in_the_pipeline`.

**Ergebnis.** Python: 7.502 bestanden, 1 übersprungen, 100 % Zeilen- und Branch-Abdeckung, fünf
Lasttests bestanden. Der erste Gesamtlauf fand drei Punkte: eine unerreichbare Abfrage in
`failure_cause`, den nicht nachgeführten Lokalisierungsbestand (`docs/Localization-7.8.json`) und einen
Testhelfer, der aus einem anderen Testmodul statt aus `tests/fakes` kam (jetzt `tests/fakes/llm_refusals.py`).
Browser: 1.062 bestanden, 234 übersprungen.

**Grenzen.** Kalenderfehler beim Schreiben bestätigter Vorschläge sind keine Verarbeitungsfehler einer
Mail und erscheinen weiter im Verbindungs- und Vorschlagsstatus, nicht in den Gruppen. Fehler älterer
Versionen ohne gespeicherte KI-Ursache gruppieren unter ihrem Fehlercode.

**Rückkehr.** Auf 9.9.2 zurück ohne Datenänderung: Gruppen werden nur aus dem Index berechnet und nicht
gespeichert; der Parameter `gruppe` wird von 9.9.2 als ungültiger Filter abgelehnt.

**Commit.** `7215f772`.

## AP 08 – Wiederholbarkeit innerhalb der Löschfristen sichern (9.9.4)

**Ausgangslage.** Die Bereinigung schützte jede Mail ohne Abschluss vollständig. Eine früh
fehlgeschlagene Mail (etwa bei der Relevanzprüfung) behielt Mailtext und KI-Daten deshalb unbegrenzt.
Der sichere Neuabruf aus 9.8.13 galt nur für abgeschlossene Mails mit fehlgeschlagener
Aktionserkennung. Er prüfte nicht, ob unter der gespeicherten UID noch dieselbe Nachricht lag.

**Umsetzung.** `MailState.safe_to_refetch` und `RetentionService.refetchable` legen vor der Bereinigung
fest, welche fehlgeschlagenen Mails später aus einem frischen Abruf neu starten dürfen. Bedingungen:
automatische Versuche beendet, kein Vorschlag, keine Vorschlagsnachricht, kein Entwurf, kein
Schreibversuch, keine offene Rückfrage, keine Zusammenfassung im Zustand `sending`. Nur diese Mails folgen
jetzt den Fristen. Daraus abgeleitete Zwischenergebnisse fallen mit dem Mailtext. Kennung, Schritte und
Fehler bleiben. Eine solche Mail wird nicht automatisch fortgesetzt. „Erneut versuchen“ baut den Zustand
neu auf und behält dabei, ob die Zusammenfassung schon gesendet wurde. Der Abruf läuft über Postfach,
Ordner, UIDVALIDITY und UID. `DuplicateMailCheck.verify_source` vergleicht vor der Übernahme die
Message-IDs, ohne solche den Inhaltsdigest, mit dem Duplikatindex. Eine neue UIDVALIDITY im Wiederaufnahmelauf
endet jetzt wie eine fehlende Mail als `message_not_found` (bisher interner Fehler mit erneutem Versuch).

**Tests.** `tests/services/test_retry_after_retention_99.py`, darunter
`test_before_on_and_after_the_deadline` (29, 30 und 31 Tage bei Frist 30),
`test_a_failed_mail_that_may_not_restart_keeps_what_it_needs` (laufende Versuche, Schreibversuch, unklar
gesendete Zusammenfassung, Entwurf, offene Rückfrage), `test_an_earlier_write_attempt_prevents_a_restart`,
`test_after_the_deadline_the_same_mail_is_fetched_again_and_processed_once`,
`test_a_reused_uid_does_not_restart_the_mail`, `test_without_message_ids_the_content_decides`,
`test_a_new_mailbox_generation_or_a_missing_mail_ends_the_retry_without_restart`,
`test_a_cleaned_failed_mail_waits_for_a_manual_retry` und die Regression
`test_regression_the_refetch_of_9_8_13_checks_that_the_uid_still_holds_the_same_mail` (vor dem Fix rot:
die fremde Nachricht wurde analysiert). Zehn der neuen Tests scheitern gegen den Stand 9.9.3.

**Ergebnis.** Python: 7.522 bestanden, 1 übersprungen, 100 % Zeilen- und Branch-Abdeckung, fünf
Lasttests bestanden. Browser: 1.062 bestanden, 234 übersprungen.

**Grenzen.** Ohne Eintrag im Duplikatindex, etwa nach einer manuellen Bereinigung, belegt nur die
UIDVALIDITY die Identität. Ohne Message-ID entscheidet der Inhaltsdigest; eine künftig geänderte
Textaufbereitung würde eine solche Mail vorsichtshalber als andere Nachricht werten. Mails mit
Vorschlägen oder Schreibversuchen bleiben wie bisher bis zur Erledigung geschützt.

**Rückkehr.** Auf 9.9.3 zurück ohne Migration. Bereits bereinigte fehlgeschlagene Mails behalten dort
ihren Fehler. Ein Neustart ist dort nicht möglich (fehlende Analysedaten), sie lassen sich aber
ignorieren. Entfernte Inhalte kommen nicht zurück.

**Commit.** `bd19800c`.

## AP 02 – Betroffene Mails nach Wiederherstellung erneut prüfen (9.9.5)

**Ausgangslage.** Eine behobene Störung entfernte nur den Hinweis. Fehlgeschlagene Mails warteten weiter
auf ihre gestaffelte automatische Wiederholung oder blieben aufgegeben, ohne dass Mailhelp sie mit der
reparierten Verbindung in Beziehung setzte.

**Umsetzung.** `ConnectionHealthRecorder` hält das Ende eines Problems als Wiederherstellung in
`connection-recoveries.json` fest. `processing/recovery.py` gleicht in jedem Durchlauf der Hauptschleife
Stufe, Zielprofil, Anbieter und Konto der fehlgeschlagenen Mails mit der Verbindung ab. Nur ein laufender
automatischer Versuch wird sofort fällig gemacht. Eine erneute Anforderung erkennt Mailhelp an der
Runde. Alles andere wird aufgeführt (`recovery-outcomes.json`) und über der Fehlerliste angezeigt.
`processing_actions` meldet eine schon angeforderte Wiederholung jetzt eindeutig als solche.

**Tests.** `tests/services/test_recovery_99.py`, darunter
`test_two_successes_and_a_restart_record_one_recovery`,
`test_only_safe_due_mails_of_the_repaired_connection_are_queued_and_the_rest_is_listed`,
`test_a_repeated_recovery_after_a_restart_queues_no_mail_twice`,
`test_manual_and_automatic_requests_collide_without_double_work`,
`test_a_repaired_target_resumes_the_duplicate_check_without_a_new_ai_analysis` (Orchestrator mit
gezählten KI-Aufrufen: die Duplikatprüfung läuft erneut, die KI nicht),
`test_a_mailbox_recovery_queues_preparation_failures_of_that_account_only`,
`test_a_sign_in_recovery_covers_the_calendars_and_task_lists_it_serves`,
`test_the_failure_list_tells_what_was_queued_and_what_waits_for_review`,
`test_the_main_loop_never_stops_on_a_failed_recovery`.

**Ergebnis.** Python: 7.534 bestanden, 1 übersprungen, 100 % Zeilen- und Branch-Abdeckung, die fünf
Lasttests bestanden. Browser: 1.062 bestanden, 234 übersprungen.

**Grenzen.** Zielprobleme ohne Anmeldebezug (gelöschter oder schreibgeschützter Kalender aus 9.9.1) liegen
nur im Arbeitsspeicher und lösen keine Wiederherstellung aus. Die Anmeldung eines Postfachs und IServ
passen zu keiner Mail. Der Abgleich nach Stufe ist bewusst eng gefasst: Ein Fehler anderer Ursache
derselben Stufe und desselben Ziels wird ebenfalls einmal fällig gemacht, verursacht dabei aber keine
Kosten und keine Schreibvorgänge.

**Rückkehr.** Auf 9.9.4 zurück ohne Migration: `connection-recoveries.json` und `recovery-outcomes.json`
werden ignoriert und können bleiben.

**Commit.** `b58e97fa`.

## AP 03 – Statusbanner sofort aktualisieren (9.9.6)

**Ausgangslage.** Nur Offen und Mails fragten mit dem Hinweis-Digest nach. Die Statusseite fragte einen
eigenen Fingerabdruck ohne Hinweise ab, alle übrigen Seiten gar nichts. Nach der Zielwahl blieb der
Hinweis dort stehen, bis man von Hand neu lud. Die Zugangsprobleme im Arbeitsspeicher kannten keine
Verbindungsversion: Eine Prüfung des alten Kalenders, die erst nach der Zielwahl endete, legte „Ziel
nicht gefunden“ wieder an.

**Umsetzung.** Der Seitenrahmen trägt den Hinweis-Digest (`data-notices`). Jede Statusantwort nennt
`notices`, und `/api/stand?seite=hinweise` dient Seiten ohne eigenen Statusabruf. `app.js` lädt bei
geändertem Digest neu. Auf Seiten ohne eigenen Fingerabdruck verhindern auch geänderte Schalter und
Auswahlen das Neuladen. `AccessProblems` merkt sich die Verbindungsversion je Dienst und Profil aus
`binding_selected`/`binding_activated` und verwirft Ergebnisse einer anderen Version. `confirm_access`
meldet Ergebnisse von Schreibdiensten über deren `ConnectionLogger` mit der eigenen Version. Die
vorhandene Statusrevision (`store.touch`) steigt wie bisher bei jeder Änderung der Zugangsprobleme.
Der Hinweis-Digest steht jetzt in jeder Statusantwort.

**Tests.** `tests/web/test_status_refresh_99.py`, darunter
`test_regression_a_late_failure_of_the_replaced_connection_does_not_bring_the_notice_back` und
`test_regression_the_status_page_reloads_when_a_notice_disappears` (beide scheitern auf 9.9.5),
`test_the_access_check_tags_a_writer_result_with_its_connection_version` (die Prüfung des alten Kalenders
endet nach der Aktivierung der neuen Version) und
`test_two_open_windows_lose_the_notice_with_their_next_state_request` (zwei Sitzungen, Status, Einstellungen,
Mails und Offen: Der Hinweis verschwindet mit dem nächsten Statusabruf, ein verspäteter Fehler der alten
Version bringt ihn nicht zurück). Browser: `ui_tests/test_ui_status_refresh.py` (Neuladen ohne eigenen
Fingerabdruck; geänderter Schalter und geänderte Auswahl halten die Seite). Die eingefrorenen
Seitenausgaben unterscheiden sich nur um `data-notices`, die Hinweis-Adresse und die Skriptversionen.

**Ergebnis.** Python: 7.546 bestanden, 1 übersprungen, 100 % Zeilen- und Branch-Abdeckung, die fünf
Lasttests bestanden. Im ersten Gesamtlauf fielen zwei Punkte auf und wurden behoben: Die Spezifikation
nannte die Funktion in einer Schreibweise, die die Dokumentationsprüfung als Konfigurationsschlüssel
liest, und der Rückfall `_none` in `web/banners.py` war ohne Test. Außerdem brach dort
`tests/landing/test_landing_leads.py::HttpTests::test_wrong_origin_type_and_routes` unter Volllast mit
WinError 10053 (Verbindung vom Hostcomputer abgebrochen) ab. Der Test bestand dreimal einzeln; AP 03
berührt die Landingpage nicht. Browser: 1.065 bestanden, 234 übersprungen.

**Grenzen.** Die Seiten fragen weiter alle 15 Sekunden; es gibt keine Push-Verbindung. Ergebnisse ohne
Verbindungsversion (CalDAV, Todoist, IServ, KI, Telegram) zählen wie bisher, weil es für sie keine
ersetzte Version gibt.

**Rückkehr.** Auf 9.9.5 zurück ohne Migration: Es werden keine gespeicherten Formate geändert;
`data-notices` und `notices` werden von älteren Seiten ignoriert.

**Commit.** `ee81800d`.

## AP 10 – Hintergrundprozesse überwachen (9.9.7)

**Ausgangslage.** Mail-Loop und Befehls-Thread liefen ohne Aufsicht. Hing ein Aufruf trotz Zeitlimit,
etwa in einer Bibliothek ohne eigenes Zeitlimit, blieb die Verarbeitung still stehen, bis jemand
Mailhelp von Hand neu startete. Nichts zeigte, welche Tätigkeit stand oder wie oft das vorkam.

**Umsetzung.** `support/worker_watch.py` führt je Arbeitsthread Tätigkeit (`fetch`, `analysis`,
`commands`), Beginn und letzten Fortschritt. Jedes Protokollereignis des eigenen Threads zählt als
Fortschritt (`MetricsRecorder.observe`). Die erlaubte Stille folgt aus `timeouts` (Zeitlimit je Versuch,
Wiederholungen, längste Wartezeit, für die KI zusätzlich 60 Sekunden Aufrufbudget, mindestens 600
Sekunden). Pausen zwischen den Runden, das Warten auf eine Relevanzentscheidung und das Warten des
Befehls-Threads auf Eingaben sind Pausen. Die Überwachung wird bei einem Neuladen der Einstellungen
weitergereicht. `runtime/watchdog.py` prüft alle 15 Sekunden, schreibt jeden Vorfall zuerst nach
`worker-health.json` und meldet `worker_stalled`. Er startet Mailhelp nur dann neu, wenn ein Supervisor
den Prozess wieder startet (Linux `execv`, Windows nur als Kind des Neustart-Supervisors mit Code 75),
höchstens einmal je Stunde und dreimal je Tag und erst bei freier Zustandssperre
(`JsonStore.locked_within`). Ein neuer Prozess schließt offene Vorfälle. Ein zweiter Worker entsteht nie;
unklare Schreibvorgänge bleiben über den bestehenden Abgleich (`writing` → `uncertain`) gesperrt. Ein
neuer Hinweis nennt die stehende Tätigkeit, das Ergebnis und bei Wiederholung die Zahl der Vorfälle.

**Tests.** `tests/services/test_worker_watch_99.py`:
`test_a_deliberately_blocked_worker_is_found_after_its_allowed_silence` (ein echter Thread blockiert; genau
an der Grenze kein Befund, eine Sekunde später Stillstand),
`test_events_of_the_worker_thread_are_its_progress_and_other_threads_are_ignored`,
`test_planned_pauses_a_slow_provider_and_a_rate_limit_are_no_stall` (20 Antworten im Abstand von 640
Sekunden, Ratenlimit-Pause, siebentägige Entscheidungswartezeit),
`test_a_stall_is_resumed_once_and_kept_for_the_next_process`,
`test_resumptions_are_limited_per_hour_and_per_day`,
`test_without_a_supervisor_or_with_a_locked_store_the_stall_is_only_reported`,
`test_the_restart_waits_for_the_store_lock`,
`test_an_unclear_write_stays_locked_until_it_is_reconciled` (ein hängender Schreibaufruf: nach dem Neustart
ohne Fund `uncertain` und kein zweiter Aufruf, mit Fund `created` und genau ein Aufruf), Tätigkeitsmeldungen
von Mail-Loop und Befehls-Thread, Neustartweg der Kommandozeile sowie Hinweise und Seitenausgabe.
`test_regression_a_damaged_health_file_does_not_break_every_page` fand während der Umsetzung, dass
`watchdog.load` eine nicht lesbare `worker-health.json` (`CorruptState`) nicht abfing; jede Seite mit
Hinweisen wäre daran gescheitert. Der Test scheitert ohne die Korrektur und besteht mit ihr.

**Ergebnis.** Python: 7.566 Tests, davon 7.563 im Gesamtlauf bestanden, 1 übersprungen, 100 % Zeilen- und
Branch-Abdeckung. Drei Dokumentationstests scheiterten: Das Handbuch zitierte den Hinweistext
„Die Mailanalyse kam nicht weiter.“ wörtlich, obwohl die Oberfläche ihn zusammensetzt, und nannte im
Kundenabschnitt das Betreiberwort „Terminal“. Nach der Umformulierung bestanden Dokumentations- und
Hilfetests (126) erneut. Die fünf Lasttests bestanden einzeln. Browser: 1.065 bestanden, 234 übersprungen, vollständige Skriptabdeckung (Exit-Code 0).

**Korrektur zu AP 03.** Der Browserlauf von AP 03 meldete trotz 1.065 bestandener Tests eine Lücke in der
Skriptabdeckung (`app.js` Zeilen 56–65 und 79, `hasChangedChoice`); der Exit-Code wurde dort übersehen.
`ui_tests/test_ui_status_refresh.py` prüfte das Verhalten zwar, die Abdeckung des Dokuments ging aber
verloren, weil die Seite sich danach selbst neu lud. Der Test sammelt die Abdeckung jetzt nach jeder
Prüfung ein, bei der die Seite stehen bleibt.

**Grenzen.** Ein hängender Thread lässt sich in Python nicht beenden; die Wiederaufnahme ist deshalb ein
Neustart des ganzen Prozesses. Unter Windows ohne Neustart-Supervisor (Start direkt im Terminal) meldet
Mailhelp den Stillstand nur. Die Grenzen pro Stunde und Tag gelten über Neustarts hinweg, weil sie in
`worker-health.json` stehen. Der Webserver selbst wird nicht überwacht.

**Rückkehr.** Auf 9.9.6 zurück ohne Migration: `worker-health.json` wird von 9.9.6 nicht gelesen und kann
liegen bleiben oder gelöscht werden.

**Commit.** `92196135`.

## AP 05 – Selbsttest nach Updates ausführen (9.9.8)

**Ausgangslage.** Eine neue Version startete ohne Prüfung, ob sie den vorhandenen Bestand lesen kann.
Ein Zustand, den das neue Modell ablehnte, fiel erst bei der Verarbeitung auf und wurde dann isoliert.
Fehlte der Hilfeindex oder scheiterte die Statusseite, merkte das erst ein Nutzer.

**Umsetzung.** `runtime/update_check.py` liest beim ersten Start einer Version jede Zustandsdatei, bekannte
Arten mit ihrem Modell (Migrationen nur im Speicher), und verschiebt nichts. `app/self_test.py` prüft
zusätzlich den Hilfeindex beider Sprachen und stellt die Statusseite im Prozess für eine synthetische
Betreibersitzung dar. Das geschieht in `run_loop.run`, bevor Mailhelp die erste Nachricht sendet oder
einen Worker startet, und nur auf Anforderung der Kommandozeile. Nach dem Start bestätigt
`WorkerProbe`, dass Mail-Loop und Befehls-Thread tätig sind. Das Ergebnis steht je Version in
`update-check.json`. Ein nicht lesbarer Zustand beendet den Start mit Dateinamen, Ursache und Rückkehrweg
(„FATALER FEHLER: Selbsttest nach dem Update auf … fehlgeschlagen.“), alles andere schränkt die Version
nur ein und erscheint Betreibern als Hinweis. Eine fehlgeschlagene oder unvollständige Prüfung läuft beim
nächsten Start erneut, eine bestandene nicht.

**Tests.** `tests/services/test_update_check_99.py`:
`test_a_damaged_store_stops_the_start_with_its_cause_and_the_way_back` (beschädigtes JSON und
schemawidriger Zustand: benannte Ursache, Rückkehr auf 9.9.7, alle Dateien bytegleich; die geprüfte
Anwendung bietet weder Telegram noch Worker oder Anbieter, jeder Zugriff darauf würde scheitern),
`test_an_intact_store_starts_and_its_workers_are_confirmed` (Prüfung vor der Begrüßung, Statusseite und
Hilfeindex bestanden, Worker danach bestätigt, keine zweite Prüfung),
`test_a_repeated_start_loses_no_jobs` (zwei fehlgeschlagene Starts, dann Reparatur: Mail und Vorschlag
unverändert), eingeschränkter Hilfeindex, fehlerhafte Statusseite, Worker ohne Aktivität, Aufbewahrung
je Version, Hinweis nur für Betreiber und Anforderung durch die Kommandozeile.

**Ergebnis.** Python: 7.577 bestanden, 1 übersprungen, 100 % Zeilen- und Branch-Abdeckung, die fünf
Lasttests bestanden. Im ersten Gesamtlauf scheiterte
`tests/services/test_browser_operations.py::test_application_loop_runs_and_finishes_the_selected_generation`:
Sein `Mock` meldete den Selbsttest als angefordert. Der Testaufbau setzt ihn jetzt ausdrücklich auf aus.
Browser: 1.065 bestanden, 234 übersprungen, vollständige Skriptabdeckung.

**Grenzen.** Die Konfiguration wird wie bisher beim Laden gegen das Schema geprüft; ein Fehler dort beendet
den Start vor dem Selbsttest und wird nicht in `update-check.json` festgehalten. Der Selbsttest prüft keine
Verbindungen zu Diensten (dafür gibt es den lesenden Selbsttest unter Diagnose). Ein eingeschränktes
Ergebnis bleibt sichtbar, bis eine neue Version startet.

**Rückkehr.** Auf 9.9.7 zurück ohne Migration: `update-check.json` wird von 9.9.7 nicht gelesen.

**Commit.** `fe10b715`.

## Gemeinsame Abnahme für 9.9 (9.9.9)

**Ablauf.** `tests/e2e/test_acceptance_99.py::test_after_signing_in_again_only_the_google_notices_disappear_and_no_other_job_restarts`
verbindet die Pakete in einem Durchlauf mit simulierten Diensten. Während ein zweiter Thread 25-mal die
Erneuerung der Google-Anmeldung ablehnen lässt (`token_refresh_denied`, AP 01), verarbeitet der
Orchestrator 26 synthetische Mails: 25 scheitern an einer unbrauchbaren OpenRouter-Antwort
(`provider_response_invalid` in der Relevanzstufe, AP 04/07), eine überschreitet das Größenlimit
(`mime_limit_exceeded` bei der Aufbereitung, ohne KI-Aufruf). Danach wird die neue Anmeldung aktiviert
(`binding_activated`). Die Wiederherstellung aus AP 02 prüft die betroffenen Mails, und die Hinweise
werden wie in AP 03 über den Statusabruf neu gelesen.

**Ergebnis.** Vor der Anmeldung zeigt jede Seite den Google-Hinweis und „26 Mails mit Fehler.“. Danach
fehlt genau der Google-Hinweis; alle übrigen Hinweise bleiben unverändert. Der Hinweis-Digest ändert sich,
damit offene Seiten neu laden. Die Wiederherstellung reiht keine Mail ein und legt keine zur Prüfung vor,
weil keiner der 26 Fehler von Google abhing. Alle Mail- und Laufzustände bleiben bytegleich, keine Mail
erhält eine Wiederholungsanforderung, es gibt keinen weiteren KI-Aufruf (25 insgesamt) und keine weitere
Nachricht. Der Test bestand; die Gesamtprüfung dieses Stands steht unten.

**Prüfung des Abnahmestands.** Python: 7.578 bestanden, 1 übersprungen, 100 % Zeilen- und Branch-Abdeckung,
die fünf Lasttests bestanden. Im ersten Gesamtlauf fehlte dem neuen Modul die Markierung `e2e`, die
`tests/unit/test_test_markers.py` für `tests/e2e` verlangt; sie wurde ergänzt. Browser: Im ersten Lauf schlug
`ui_tests/test_ui_pwa.py::test78_real_worker_switches_the_offline_language_with_the_browser_choice` fehl
(Offline-Seite nach fünf Sekunden nicht sichtbar). Der Test bestand danach dreimal einzeln, und die
Wiederholung der ganzen Suite bestand: 1.065 bestanden, 234 übersprungen, vollständige Skriptabdeckung.
9.9.9 ändert keinen Anwendungscode.

## Commits der Reihe 9.9

| Version | Paket | Commit |
| --- | --- | --- |
| 9.8.13 | Ausgangsstand (Basiscommit) | `5b7d3a4b` |
| 9.9.0 | AP 01 – Abgelaufene Google-Anmeldungen erkennen | `a2ba8196` |
| 9.9.1 | AP 09 – Kalender und Aufgabenlisten prüfen | `b4bb7cd1` |
| 9.9.2 | AP 04 – Fehler mit konkretem nächsten Schritt erklären | `60e47517` |
| 9.9.3 | AP 07 – Fehler nach Ursache gruppieren | `7215f772` |
| 9.9.4 | AP 08 – Wiederholbarkeit innerhalb der Löschfristen sichern | `bd19800c` |
| 9.9.5 | AP 02 – Betroffene Mails nach Wiederherstellung erneut prüfen | `b58e97fa` |
| 9.9.6 | AP 03 – Statusbanner sofort aktualisieren | `ee81800d` |
| 9.9.7 | AP 10 – Hintergrundprozesse überwachen | `92196135` |
| 9.9.8 | AP 05 – Selbsttest nach Updates ausführen | `fe10b715` |
| 9.9.9 | Gemeinsame Abnahme | dieser Commit (Hash in `git log`) |

Alle Commits liegen lokal auf `main`. Es gab keinen Push und kein Deployment; eine Git-Sicherung auf dem
Server und die Veröffentlichung sind damit noch offen.
