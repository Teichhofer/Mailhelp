# Übergabe Planung 8.0 (Stand 20.11.2026, Sitzung Claude)

Nicht committen (lokale Arbeitsnotiz; enthält keine Geheimnisse). `UEBERGABE.md` gehört einer anderen
Sitzung und bleibt unberührt. Serverzugang: `SERVERZUGANG.local.md` (nie stagen).

## Stand 20.11.2026 abends

7.9.10 ist committet, gepusht (`fd4d1e7`) und auf Produktion und Demo eingespielt (Sicherung
`upgrade-7.9.10-20261120T165909Z`); damit ist auch 7.9.9 auf dem Server. Der Betriebsnachweis steht
uncommittet in `docs/Betrieb.md` und `ops/server/*` (Arbeitskopien enthalten auch Abschnitte der anderen
Sitzung) und ist in `/opt/mailhelp/server-docs` übernommen. Offen: Pilotanmeldung durch den Nutzer,
danach Serverhandbuch-Abgleich mit der anderen Sitzung, K6-Dokumentprüfung und 8.0.1.

## Nachtrag 20.11.2026: 7.9.10

7.9.10 (Bugfix angenommenes Terminende, `proposals/calendar_target.py::keep_calendar_end`, Vorprüfung und
Zielzuordnung; dazu byte-genauer Landingpage-Nachbau mit `landing/public/** -text` und CRLF in
`build_site.py`; README ohne toten Link auf Planung 8.1) wird in einem isolierten Worktree aus `e40563d`
gebaut und geprüft, dann über den Index des Hauptverzeichnisses committet. Freigegeben: sofort auf
Produktion und Demo einspielen (Deploy-Skript `deploy_mailhelp_7910.py`, alt `7.9.8-51adae6`).
Die andere Sitzung arbeitet an 8.1.1/8.2.1 im Hauptverzeichnis; ihr CHANGELOG muss den Eintrag 7.9.10
übernehmen.

## Nachtrag zum Abbruch

7.9.9 ist **committet und gepusht** (`e40563d`). Browsersuite: 976 bestanden, einziger Fehlschlag der
bekannte Live-Such-Zeitausreißer, einzeln bestanden. **Offen ist nur noch das freigegebene
Produktionsupdate auf 7.9.9** (Schritte unten, `<sha>` = `e40563d`) und danach die Pilotanmeldung.

Achtung: Eine andere Sitzung arbeitet parallel im selben Checkout (uncommittet: `src/inboxstride_auth/*`
inkl. neuem `microsoft.py`, Provider-Vorlagen, `docs/Serverhandbuch.md`, `docs/Planung-8.1.md`/`8.2.md`,
`devtools/recover_revision.py` u. a.). Diese Dateien nicht stagen oder ändern, ohne mit dem Nutzer zu
klären, wem sie gehören; das Archiv für das Update immer aus dem Commit (`git archive e40563d`) bauen.

## Ursprünglicher Stand: 7.9.9 (inzwischen committet)

Bugfix „Verbindung übernehmen“ scheiterte mit 409 („Die Verbindung wurde inzwischen geändert …“):
- `src/mailhelp/config/configuration.py`: `SETUP_FIELDS.add("targets.google_connection")`
  (vorher `ValueError: Nicht angebotene Einstellung` in `apply_settings`).
- `src/mailhelp/web/hosted_google_site.py` `adopt()`: erst `self.save(...)` mit `pending["connection"]`,
  dann `/intern/activate` (Aktivierung ersetzt die alte Verbindung unwiderruflich).
- Tests: `tests/profiles/test_hosted_wiring.py` (echter Speicherweg, Profil 1 und 2),
  `tests/web/test_hosted_google_web.py` (abgelehntes Speichern, Ausfall bei Aktivierung, abweichende Antwort).
- Version 7.9.9 in `pyproject.toml`/`src/mailhelp/__init__.py`, CHANGELOG, README, Spezifikation,
  `docs/Release-8.0.md`, Hilfeindex und Inventar neu erzeugt.
- Ebenfalls uncommittet und mitzunehmen: Betriebsnachweis des 7.9.8-Updates in `docs/Betrieb.md`,
  `ops/server/README.md`, `ops/server/production.compose.example.yaml`, `ops/server/demo.compose.example.yaml`,
  `docs/Pruefung-Dokumentation-7.0.md` (Inventar).
- NICHT mitnehmen (andere Sitzung): `docs/Planung-8.1.md`, Änderung in `docs/README.md`, `UEBERGABE.md`.

Prüfstand: `python -m devtools.check full --workers 12` grün (6 251 bestanden, 100 %).
Browsersuite `python -m pytest ui_tests -n 6 --dist worksteal --no-cov` lief beim Abbruch noch
(Ausgabe: scratchpad `ui799.txt`); erneut laufen lassen. Bekannte Zeitausreißer, die einzeln bestehen:
`test_ui_charts.py::...pointer_keyboard_and_touch[desktop]`, `test_ui_settings_live_search.py::...300_ms...[desktop]`,
gelegentlich `test_ui_swipe_decide.py` (ERR_NO_BUFFER_SPACE).

Danach: Dateien einzeln stagen, Commit „Mailhelp 7.9.9: Bugfix – „Verbindung übernehmen“ scheiterte“,
Push auf `origin main`. **Produktionsupdate auf 7.9.9 ist vom Nutzer freigegeben** (20.11.2026):
1. `git archive --format=tar.gz -o mailhelp-7.9.9-<sha>.tar.gz <sha> Dockerfile README.md pyproject.toml requirements.lock src ops`
2. hochladen nach `/opt/mailhelp/uploads/`, entpacken nach `/opt/mailhelp/releases/7.9.9-<sha>` (mkdir 0700),
   `docker build -t mailhelp-production:7.9.9-<sha> .`
3. Offline-Prüfung: `docker run --rm --network none --read-only --tmpfs /tmp:size=16777216,mode=1777
   --mount type=bind,src=/opt/mailhelp/runtime,dst=/config,readonly <image> --check --config-directory /config --log-directory /tmp/check-logs`
4. Deploy-Skript wie `deploy_mailhelp_798.py` (liegt in `/opt/mailhelp/uploads/`): `old_release = '7.9.8-51adae6'`,
   Backup-Präfix `upgrade-7.9.9-`, Versionsprüfung `7.9.9`; ausführen mit `python3 ... 7.9.9-<sha>`.
   Tauscht nur Image/Buildkontext in `/opt/mailhelp/compose.setup.yaml` und `/opt/mailhelp-demo/compose.yaml`;
   Netz `inboxstride-auth` und `hosted_auth` bleiben.
5. Nachweis in `docs/Betrieb.md` (Abschnitt „Update auf 7.9.5 und zentraler Anmeldedienst“), Vorlagen
   `ops/server/*compose.example.yaml` auf das neue Image, Dokumentkopie `/opt/mailhelp/server-docs`
   + `manifest.json` (SHA-256 je Datei) nachführen (AGENTS-Regel).

Dann den Nutzer die Pilotanmeldung wiederholen lassen: angemeldet
`https://stefan.inboxstride.de/google/verbinden?profile=1` → „Weiter zu Google“ → Kalender wählen →
„Verbindung übernehmen“ → in der Einrichtung Schritt „Prüfen und übernehmen“ (Name bleibt so,
Nutzerentscheidung) → Häkchen → „Einstellungen übernehmen“. Prüfen: `/opt/inboxstride-auth/logs/events.jsonl`
(`internal_completed` für redeem/token/activate), App-Log ohne 409, danach `google_calendar` mit `mode=hosted`.
Hinweis: Beim zweiten Pilotversuch wurde zentral Verbindung `ce3bfe…` aktiviert, aber nie gespeichert;
die nächste erfolgreiche Übernahme für `profile:1` ersetzt sie automatisch.

## Serverstand (verifiziert)

Produktion und Demo: 7.9.8 (`mailhelp-production:7.9.8-51adae6`). Anmeldedienst
`inboxstride-auth:7.9.5-2073ef0` unter `/opt/inboxstride-auth` (Compose-Projekt `inboxstride-auth`),
nginx-Site `auth.inboxstride.de`, Instanz `stefan` registriert, Produktion im Netz `inboxstride-auth`
mit `hosted_auth` in `config.yaml`. Eigener Google-Zugang der Produktion noch aktiv. Einzelheiten:
`docs/Betrieb.md`, `docs/Release-8.0.md`, Memory `server-deployment.md`.

## Danach offen für 8.0

1. `docs/Serverhandbuch.md` nach Planung 8.0 Abschnitt 7 (Inventur-Fakten stehen in `docs/Betrieb.md`,
   Abschnitt „Speicherbereinigung und IP-Zertifikat“ und folgende; Landingpage unter `landing/`,
   Installation `devtools/landing_install.py`). Wiederherstellungsprobe entfällt (Nutzerentscheidung).
2. Prüfung aller lebenden Dokumente auf „Geprüft für Mailhelp 8.x“ (Regel K6,
   `test_every_living_document_names_the_current_major_version`), dann Release 8.0.1 mit vollständigem
   `docs/Release-8.0.md`.
3. Hinweis an Nutzer offen: Google-Zustimmungsbildschirm „Testing“ → 7-Tage-Ablauf; Dropbox-Backup
   enthält Fernet-Schlüssel und CA-Schlüssel unverschlüsselt.

## Arbeitsregeln (Kurzfassung)

AGENTS.md beachten: 100 % Zeilen/Branch, Regressionstest rot vor Fix, Patch-Version pro Commit,
CHANGELOG/README, Hilfeindex `python -m devtools.help_index`, Inventar `python -m devtools.inventory`,
englische Abschnitte mit `<!-- mailhelp-id:... -->`, fett in Anleitungen = UI-Element, keine Dateien
während einer Prüfung ändern, Python- und Browserprüfung nie gleichzeitig, Ruff/mypy separat prüfen
(`python -m ruff check`, `python -m mypy`), jedes Produktionsupdate braucht eine eigene Freigabe.
