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

**Commit.** Wird mit 9.10.1 nachgetragen.
