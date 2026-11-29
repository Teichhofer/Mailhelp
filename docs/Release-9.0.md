# Release 9.0 – Zugänge nach erfolgreicher Anmeldung direkt aktivieren

> **Umgesetzt mit 9.0.1, am 29.11.2026 ausgeliefert** (Anmeldedienst, Produktion, Demo, `kunde`). Grundlage: [Planung 9.0](Planung-9.0.md),
> [OAuth-Inventur](OAuth-Inventur-9.0.md), [Aktivierungsprotokoll](OAuth-Aktivierungsprotokoll-9.0.md),
> [Spezifikation, Ergänzung 9.0](../Mailhelp-Projektspezifikation.md). Nachweis, Sicherungen und Rückkehr:
> [Betrieb](Betrieb.md).

## Arbeitspakete

| Paket | Stand 9.0.1 |
| --- | --- |
| AP1 Inventur | Anbietermatrix in der [Inventur](OAuth-Inventur-9.0.md); Ausgangsfehler „zentral aktiv, lokal nur Entwurf“ als Regression `tests/web/test_oauth_activation_90.py::test_regression_centrally_active_access_is_installed_without_adopting_a_draft_or_restarting`. |
| AP2 Vertrag, Journal, Protokoll | Journal `state/oauth-activations.json` (`runtime/oauth_activation.py`), zentrales Protokoll 2 mit Prepare/Commit/Finalize/Abort, Status und Wiederaufnahme; Schema 3 von `auth-state.json`; alte Aufträge werden nicht umgedeutet. |
| AP3 Gehostete Zielzugänge | Google, Microsoft und Notion über `web/oauth_activation_site.py` und `app/oauth_profile_runtime.py`: gleiche Kontokennung erhält Ziele, sonst „Angemeldet – Ziel auswählen“; Kalender und Aufgabenliste getrennt geprüft. |
| AP4 Postfach, direkt, CLI | Postfach-OAuth (`app/oauth_mailbox_runtime.py`) ohne Erweiterung von Ordnern oder Abrufbeginn; direkte Browser-Anmeldung mit Code-Hinterlegung und POST-Abschluss, Microsoft-Device-Code, signierte CLI-Aufträge (`runtime/oauth_cli.py`). |
| AP5 Laufzeit, Entwürfe, Status | Übernahme an der nächsten sicheren Zyklusgrenze (`ProfileOAuthRuntime.wait/advance`), gezielter Abgleich offener Entwürfe, verbindungsgenaue Warnungen und Statusseiten in Deutsch und Englisch. |
| AP6 Abnahme | Vollständige Python- und Browserprüfung, Dokumentation (siehe unten). |

## Ergänzungen während der Abnahme

- **Bugfix:** Die Anmeldung eines deaktivierten Postfachs in der laufenden Anwendung blieb in `installing`
  hängen, weil die Zugangsdaten nur für aktive Postfächer erzeugt werden; Regressionstest
  `tests/web/test_mailbox_activation_running_90.py::test_regression_a_disabled_mailbox_gets_the_access_but_stays_disabled_and_its_reader_is_closed`.
- Statusseiten zeigen „Aktivierung fehlgeschlagen“ bzw. „Anmeldung abgebrochen“ statt weiterhin
  „Zugang wird aktiviert“ (Planung, Abschnitt 5).
- Die neue Anmeldeseite bietet bei bestehender Verbindung wieder **Anderen Kalender wählen** (Google) und
  **Verbindung trennen** an; beides war mit der Umstellung nicht mehr erreichbar.
- **Bugfix:** Die Statusseite einer laufenden Google-Anmeldung zeigte den Microsoft-Codedialog;
  Regressionstest `test_regression_a_running_google_sign_in_shows_no_microsoft_code_dialog`.
- **Bugfix:** Bei offener Google-Tasks-Liste verlinkte die Statusseite die Kalenderauswahl; Regressionstest
  `test_regression_an_open_google_task_list_choice_links_the_task_list_page`.
- Die Microsoft-Codeanzeige mit **Code kopieren** und die Beschriftung **Weiter zu Google** sind auf den
  neuen Seiten wie bisher vorhanden; die Kalenderauswahl heißt nur dann **Ziel auswählen**, wenn sie
  sofort wirkt, sonst weiterhin **Als Entwurf speichern**.
- Datenschutzhinweise (Repository und Landingpage) nennen den zusätzlichen Bereich `openid` bzw. `User.Read`
  zur Kontokennung; auf der Landingpage veröffentlicht am 29.11.2026 (9.0.4).
- Ein nicht erreichbarer Zweig im direkten Abschluss entfiel: Der hinterlegte Code wird nach dem einen
  Austausch immer verworfen; der POST-Abschluss verlangt stets den hinterlegten Beleg.
- Umlaute in `config.example.yaml` und `docs/Web-Einstellungen.md` korrigiert.

## Prüfung

Am 28.11.2026 auf dem Entwicklungsrechner, nacheinander:

- `python -m devtools.check full --workers 12`: 6.975 Tests bestanden, 1 übersprungen, **100 % Zeilen- und
  100 % Branch-Abdeckung**, Paketbau und Lasttests bestanden.
- `python -m pytest ui_tests -n 6 --dist worksteal --no-cov`: 1.013 bestanden, 234 übersprungen; die
  Browsertests für gehostetes Google, Postfach-OAuth, Notion und Ersteinrichtung prüfen jetzt die
  unmittelbar wirksame Anmeldung (automatische Same-Origin-Fortsetzung, „Verbunden“, Ablösung des alten
  Zugangs beim zentralen Dienst).
- `ruff check` und `mypy src/mailhelp` ohne Befund.

Alle Tests verwenden simulierte Anbieter und synthetische Daten; keine Anmeldung schreibt in Kalender
oder Aufgabenlisten (in den Simulationen durch Zusicherungen auf ausschließlich lesende Aufrufe geprüft).

## Auslieferung (29.11.2026)

Ausgeliefert auf Anweisung des Betreibers in dieser Reihenfolge, Nachweis in [Betrieb](Betrieb.md). Die
Datenschutzseiten der Landingpage sind seit dem 29.11.2026 veröffentlicht (9.0.4).

Reihenfolge laut [Aktivierungsprotokoll](OAuth-Aktivierungsprotokoll-9.0.md): zuerst den zentralen Dienst
`inboxstride-auth` mit Protokoll 2 bereitstellen (er bedient Protokoll 1 weiter), danach Produktion, Demo
und `kunde` auf 9.0.1. Eine 9.0-Instanz lehnt einen alten Dienst ab, statt auf Protokoll 1 zurückzufallen.
Vorher Zustandsdatei und verschlüsselten Geheimnisspeicher des Dienstes getrennt vom Schlüssel sowie
Konfiguration, `state/` und `.env` der Instanzen konsistent sichern. Zusätzlich gelten Host-Paketupdates,
nginx-Binary-Prüfung und Kontrolle von `/var/run/reboot-required` aus den Entwicklungsregeln.

Rückkehr auf 8.x nur mit kompatiblem Dienststand: Ein alter Dienst kann Schema 3 nicht lesen; dafür den
gesicherten Stand zurückspielen und mit der lokalen aktiven Konfiguration abgleichen. Widerrufene
Provider-Tokens werden durch eine Wiederherstellung nicht wieder gültig. Für die Produktion ist danach die
abgelaufene Google-Kalenderverbindung (seit 25.11.2026) mit dem neuen Ablauf erneut zu verbinden.
