# Release 9.1 – Code-Hygiene, Entflechtung und Test-Härtung

**Stand:** 29. November 2026 · **Version:** `9.1.32` · **Plan:** [Planung 9.1](Planung-9.1.md)

Version 9.1 setzt alle 32 geplanten Einzelpatches (`9.1.1` bis `9.1.32`) um, ohne fachliche
Produktfunktionen oder die Schreibautorisierung für externe Kalender- und Aufgabendienste
zu verändern.

## Zusammenfassung der Phasen

### Phase A – Bugfixes & Gate-Erweiterung (`9.1.1`–`9.1.3`)
- **9.1.1** `external/hosted_oauth.py`: Thread-Sicherheit (`RLock`) für `_disconnected`,
  Token-Cache und verzögertes Client-Schließen bei laufenden Anfragen; anbieterspezifische
  Fehlermeldungen für Google, Microsoft und Notion (5 Regressionstests).
- **9.1.2** `usage/ledger.py`: Byte-genaues `\n`-Splitting und `decode("utf-8")` innerhalb von
  `try/except` → `UsageCorrupt` statt `UnicodeDecodeError` bei abgebrochenen UTF-8-Zeilen
  (3 Regressionstests).
- **9.1.3** `tests/unit/test_limits.py`: Funktionslängen- (80 Zeilen) und Parameter-Grenze
  (10 Parameter) auf `src/inboxstride_auth/` und `devtools/` ausgeweitet.

### Phase B – OAuth- & Auth-Schicht (`9.1.4`–`9.1.6`)
- **9.1.4–9.1.5** `web/oauth_activation_site.py` & `web/oauth_mailbox_activation_site.py`:
  Gemeinsame Hilfen nach `web/oauth_activation_common.py` ausgelagert; private Runtime-Zugriffe
  durch öffentliche Methoden (`disconnect_connection`, `complete_mailbox`) ersetzt.
- **9.1.6** `inboxstride_auth/service.py`: In `activation.py` (`ActivationCoordinator`),
  `tokens.py` (`TokenIssuer`) und schlanke Fassade `service.py` aufgeteilt; Split-Brain-Recovery-Test ergänzt.

### Phase C – Entflechtung `config/*` (`9.1.7`–`9.1.10`)
- **9.1.7–9.1.10** `config/models.py`, `runtime_settings.py`, `loader.py`, `configuration.py`:
  Alle 13 `config/*`-Schichtausnahmen und 10 verzögerten Importe abgebaut (`config/policies.py`,
  `config/fingerprints.py`, `config/profile_usage.py`, `domain/review_types.py`,
  `persistence/sender_filter.py`).

### Phase D – Einstellungs-Metadaten & `i18n/en.py` (`9.1.11`–`9.1.13`)
- **9.1.11–9.1.12** `web/setting_help.py` & `web/settings_pages.py`: In
  `web/setting_help_catalog/{general,targets,operations}.py`, `web/setting_registry.py`,
  `web/setting_metadata.py` und `web/settings_fields.py` aufgeteilt.
- **9.1.13** `i18n/en.py` (10.356 Zeilen): Verlustfrei in 7 Themen-Shards unter
  `i18n/en_catalog/` aufgeteilt; Duplikat-Schlüssel-Prüfung ergänzt.

### Phase E – Parameter-Bündel & Großmodule (`9.1.14`–`9.1.28`)
- 14 Parameter-Ausnahmen in `tests/unit/test_limits.py` über dedizierte Optionen-Dataclasses
  beseitigt (`LoggingConfig`, `OpenRouterOptions`, `CompletionRequest`, `LearningOptions`,
  `OrchestratorOptions`, `TelegramDialogOptions`, `DecisionTestOptions`, `DecisionRunOptions`,
  `ApplicationBuildOptions`, `WebSiteOptions`).
- Große Fachmodule entflochten: `processing/analysis_validation.py`, `app/composition_web.py`,
  `web/site_registry.py`, `review/view_models.py`, `app/cli_parser.py`,
  `proposals/date_normalization.py`, `domain/proposal_models.py`,
  `external/microsoft_{auth,graph,calendar,todo}.py`, `external/calendar_matching.py`.

### Phase F – Test-Härtung, Gates & Abnahme (`9.1.29`–`9.1.32`)
- **9.1.29**: Echte Browser-Tests für Kundenmodus (`/einstellungen/allgemein`, 8.4-Erinnerungen,
  Neustart-Banner, `/verbrauch`, Navigationsisolation) und Demo-Parität (`ui_tests/test_ui_customer_mode.py`,
  `ui_tests/test_ui_demo.py`); dabei zwei echte UI-Bugs behoben (`max_num_fields=120` für
  `POST /einstellungen/allgemein` in `web/site.py` und `class="button"` für „Zeitraum anzeigen“ in `web/usage_site.py`).
- **9.1.30**: Echte Browser-Tests für 9.0-Staged-OAuth-Rand- und Fehlerfälle (`ui_tests/test_ui_oauth_edge_cases.py`).
- **9.1.31**: 8.4-Neustart-Persistenztest (`tests/external/test_calendar_reminders_84.py`) und
  Hypothesis-Property-Tests (`tests/unit/test_properties_state.py`).
- **9.1.32**: `LATE_IMPORT_LIMIT` in `tests/unit/test_layers.py` von 25 auf 14 verschärft,
  `docs/Architektur.md`, `docs/Planung-9.1.md` und `docs/README.md` aktualisiert und volle
  Python- und Browser-Gesamtprüfung nacheinander abgeschlossen.

## Prüfnachweise

- `python -m devtools.check full --workers 12` (inkl. Paketbau `mailhelp-9.1.32`, 109 Dokumentationsprüfungen und 4 Latenz-/Lasttests): **100,00 % Zeilen- und 100,00 % Branch-Abdeckung** über alle **451 Dateien** (`45.595` Statements, `12.746` Branches, `0` fehlend), Ruff (`All checks passed!`), Mypy (`0 errors` in `449` Dateien).
- `python -m pytest ui_tests -n 6 --dist worksteal --no-cov`: **1.022 bestanden, 234 übersprungen, 0 fehlgeschlagen** (`635,17 s`), **100 % JavaScript-Block-Abdeckung** in allen 10 JS-Dateien (`app.js`, `open-list.js`, `dialogs.js`, `push.js`, `settings.js`, `help.js`, `sw.js`, `setup.js`, `topics.js`, `learning.js`).
