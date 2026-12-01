# Release 9.3 – Ersteinrichtung von Kundeninstanzen ohne Betreiberschritte

**Stand:** 30. November 2026 · **Version:** `9.3.1` · **Plan:** [Planung 9.3](Planung-9.3.md)

Version 9.3.1 setzt AP1 bis AP5 und AP7 des Plans im Repository um. AP6 (Umstellung der Bestandsinstanz `kunde` auf
dem Server) ist ein gesondert freizugebender Schritt und **nicht** erfolgt. Auf dem Server laufen weiterhin
`9.2.3-8c7222e`; `kunde` hat noch kein `operator.env`, kein Instanzzertifikat und keine Registrierung im Anmeldedienst.

## Umsetzung je Arbeitspaket

| AP | Umsetzung | Belege |
| --- | --- | --- |
| AP1 – Instanzmodus in der Ersteinrichtung | `create_initial` lädt `operator.yaml` (ungültig: Start verweigert) und bindet im Kundenmodus die Sitzungen an Rolle und Instanz (`enter_customer_mode`) | `app/bootstrap.py`; Tests A1, A5, A7 in `tests/notifications/test_initial_customer_mode.py` |
| AP2 – Sperre der KI-Felder | `InitialSetup.refuse_llm` (403, ganzes Formular) in Speichern und Prüfen; Schritt 3 nur für Betreibersitzungen und nur zum Prüfen; Entwurf fest auf `openrouter`; Navigation „von 4“ | `runtime/initial_setup.py`, `runtime/initial_checks.py`, `web/initial_site.py`, `web/initial_pages.py`; Tests A2, A3, Betreiberprüfung |
| AP3 – KI-Zugang beim Abschluss | `InitialSetup.operator_llm` übersetzt jede Störung in `operator.llm_missing` bzw. `operator.llm_failed`; Protokoll `initial_setup_operator_llm` nur mit Code | `runtime/setup_messages.py`; Test A4 (fehlend, abgelehnt, nicht erreichbar, Absturz; danach Abschluss mit derselben Version) |
| AP4 – Betreiberprüfung | `--check-instance` mit KI-Zugang und zentraler Anmeldung (Exitcode 1 bei Lücken), `--online` mit OpenRouter und mTLS-Aufruf `/intern/providers` | `app/instance_check.py`, `runtime/setup_checks.SetupChecks.openrouter`; Test A8 in `tests/usage/test_instance_check.py` |
| AP5 – Bereitstellung durch den Betreiber | `mailhelp-trial create --openrouter-key-file` (Datei oder Standardeingabe) schreibt `operator.env` (0600), stellt das Instanzzertifikat in einem Container ohne Netz aus und registriert Instanz und Host bei angehaltenem Anmeldedienst (Zustandssicherung `<name>-auth-state-*`); `remove` sperrt die Instanz (`disable` trennt jetzt auch ihre Verbindungen) und nennt den Schlüsselwiderruf als Betreiberschritt | `devtools/trial_instance.py`, `src/inboxstride_auth/__main__.py`, `ops/server/kunde.operator.env.example`; Test A9 in `tests/release/test_trial_instance.py`, `tests/auth/test_auth_http.py` |
| AP6 – `kunde` umstellen | Am 01.12.2026 mit Freigabe ausgeführt: `operator.env`, Instanzzertifikat, Registrierung, Netz `inboxstride-auth`; `--check-instance --online` mit allen Betreiberzeilen `OK`. Bugfix 9.3.4: Der bestehende Entwurf bot danach weiter eigene `GOOGLE_OAUTH_*`-Felder an, weil `hosted_auth` nur in neue Entwürfe kam | Regressionstest `test_regression_a_draft_started_before_the_central_sign_in_offers_google_through_it`; [Betrieb](Betrieb.md) |
| AP7 – Dokumentation | Spezifikation (Ergänzung 9.3), Ersteinrichtung (de/en), Betrieb (de/en), Serverhandbuch, Vorlagen, CHANGELOG, README | – |
| A10 – Browser | Ersteinrichtung im Kundenmodus bis zur Google-Verbindung über den simulierten Anmeldedienst, 1366 und 390 px | `ui_tests/test_ui_customer_setup.py` |

## Abweichungen und Präzisierungen

- **Meldungscodes.** Statt der im Plan offen gelassenen Namen heißen die Betreiber-Meldungen `operator.llm_missing`,
  `operator.llm_failed` und `operator.ok`.
- **Übersicht beim Abschluss.** Kunden sehen den KI-Zugang dort als eigene Zeile „KI-Zugang des Betreibers“ ohne Link,
  Guthaben oder Modellliste; die übrigen Schritte tragen die sichtbare Nummer (Kalender und Aufgaben = Schritt 3).
- **Compose-Vorlage `kunde`.** Sie beschreibt laut `ops/server/README.md` den geprüften Serverstand. Die 9.3-Ergänzungen
  stehen deshalb bis AP6 nur als kommentierter Zielstand darin; die Testaccount-Vorlage im Werkzeug enthält sie aktiv.
- **Anmeldedienst kurz angehalten.** `register` und `disable` dürfen laut Serverhandbuch nur bei angehaltenem Dienst
  laufen. Das Werkzeug hält ihn deshalb für wenige Sekunden an und startet ihn in jedem Fall wieder.
- **Schlüsselmodell.** Entschieden am 01.12.2026: ein gemeinsamer Schlüssel des Betreibers für `kunde` und künftige
  Testaccounts; der Code unterscheidet beide Modelle nicht.

## Regressionsnachweis

A1 (`test_regression_customer_instance_goes_from_mailbox_to_targets_without_an_ai_step`) gegen den Stand vor dem Fix
(Quellen per `git stash` entfernt): fehlgeschlagen, weil nach dem Postfach „KI-Anbieter“ statt „Kalender und Aufgaben,
Schritt 3 von 4“ erschien. Nach dem Fix bestanden.

## Prüfungen

30.11.2026, Windows 11, Python 3.12.10:

- `python -m devtools.check full --workers 12`: 7.083 bestanden, 1 übersprungen, 100 % Zeilen und Branches
  (46.243 Anweisungen, 12.906 Branches), 10:56 Minuten. Zwei Tests der Dokumentationsinventur scheiterten, weil die
  Inventur die neue Option `--online` noch nicht kannte; nach `python -m devtools.inventory` bestehen beide.
- Browsersuite (`ui_tests -n 6 --dist worksteal --no-cov`): 1.034 bestanden, 234 übersprungen, 2 fehlgeschlagen
  (`test_ui_comfort::test_split_view_follows_the_keyboard_and_shows_help[desktop]`,
  `test_ui_help_window_scroll::test_window55_reading_position_survives_a_page_change_and_reload[mobile]`,
  jeweils Zeitüberschreitung beim Warten auf ein Element). Beide berühren 9.3 nicht und bestehen einzeln in allen
  Varianten (6 von 6); sie gelten als lastabhängig instabil. Der neue Test A10 bestand in beiden Breiten.
- `ruff check src tests ui_tests devtools` und `mypy` ohne Befund.
