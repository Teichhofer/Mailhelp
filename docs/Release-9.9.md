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
