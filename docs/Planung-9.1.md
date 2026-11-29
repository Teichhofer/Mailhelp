# Mailhelp 9.1 – Code-Hygiene, Entflechtung und Test-Härtung

**Stand:** 29. November 2026. **Status:** Abgeschlossen mit `9.1.32` (alle 32 Einzelpatches `9.1.1` bis `9.1.32` umgesetzt und geprüft; siehe [Release 9.1](Release-9.1.md)).

**Zielversion:** 9.1, schrittweise Umsetzung in einzelnen Patches `9.1.1` bis `9.1.32` gemäß [Entwicklungsregeln](../AGENTS.md). Die Anwendungsversion wird durch diesen Plan noch nicht erhöht.

**Grundlagen:** [Entwicklungsregeln](../AGENTS.md),
[Spezifikation](../Mailhelp-Projektspezifikation.md),
[Architektur](Architektur.md),
[Planung 8.8](Planung-8.8.md),
[Planung 9.0](Planung-9.0.md).

Dieser Plan ändert keine fachlichen Produktfunktionen und keine Schreibautorisierung für Kalender oder Aufgabenlisten. Jeder Schreibzugriff erfordert weiterhin eine gültige, erneut geprüfte Sitzung, CSRF-Schutz, Versionsprüfung und einen Idempotenzschlüssel.

---

## 1. Anlass und Ausgangslage

Eine vollständige Prüfung der Codebasis am 29.11.2026 (`src/mailhelp/`: 388 Dateien / 82.744 Zeilen; `src/inboxstride_auth/`: 11 Dateien / 1.697 Zeilen; `devtools/`: 14 Dateien / 1.920 Zeilen) ergab ein insgesamt diszipliniertes Bild (**0 Verstöße** gegen das Funktionslängen-Limit von 80 Zeilen), aber vier klare strukturelle Schwachstellen:

1. **Zwei konkrete, ungetestete Fehlerpfade:**
   - In `src/mailhelp/external/hosted_oauth.py` sind das modulglobale `_disconnected`, der Token-Cache (`access_token()`) und der Client-Wechsel (`cached_client()`) nicht gegen Nebenläufigkeit gesperrt; zudem enthalten die Zeilen 110 und 123 fest verdrahtete `"Google-..."`-Fehlermeldungen, die auch bei `microsoft` und `notion` ausgelöst werden.
   - In `src/mailhelp/usage/ledger.py:119` liegt `data.decode("utf-8")` außerhalb des `try/except`-Blocks, sodass eine nach Absturz mitten in einer Mehrbyte-UTF-8-Sequenz abgebrochene Zeile `UnicodeDecodeError` statt `UsageCorrupt` wirft.
2. **Ausgelastete Architektur- und Größen-Gates:**
   - `tests/unit/test_layers.py`: `LATE_IMPORT_LIMIT = 25` ist mit **25 / 25 vollständig ausgeschöpft** (kein Spielraum mehr); dazu bestehen **26 Schicht-Ausnahmen** (allein 13 in `config/*`) und 8 `MODULE_LEVELS`-Overrides.
   - `tests/unit/test_limits.py`: **19 Ausnahmen** für `MAX_PARAMETERS = 10` (Spitzenreiter: `logging.py:__init__` mit 32 Parametern, `learning.py:__init__` mit 20, `orchestrator.py:__init__` mit 19, `dialog.py:__init__` mit 18). Zudem werden `src/inboxstride_auth/` und `devtools/` noch nicht geprüft.
3. **Übergroße bzw. mehrfach verantwortliche Module:**
   - `src/mailhelp/i18n/en.py` umfasst **10.356 Zeilen** (12,5 % von `src/mailhelp/`).
   - 13 weitere Logik-Dateien liegen zwischen 543 und 793 Zeilen und vermischen mehrere Verantwortlichkeiten (z. B. `settings_pages.py` / `setting_help.py` mit dreifach gepflegten Einstellungs-Metadaten, `configuration.py`, `analysis.py`, `views.py`, `cli.py`, `microsoft.py`, `inboxstride_auth/service.py`).
   - In der neuen OAuth-Aktivierungs-Schicht (9.0) dupliziert `oauth_mailbox_activation_site.py` Abläufe aus `oauth_activation_site.py` und greift direkt auf private Runtime-Interna (`_client()`, `_adopt_reply()`) zu.
4. **Sinnvolle Testlücken trotz 100 % Zeilen- und Branch-Abdeckung:**
   - Echte Browsertests (`ui_tests/`) fehlen für mehrere Features aus 8.4–9.0 (Kalender-Erinnerungen, Kunden-`/einstellungen/allgemein`, `/verbrauch`, Neustart-Banner, `/einstellungen/verbindungen/pruefen`, Demo-Parität zum Kundenmodus, Rand- und Fehlerfälle der 9.0-OAuth-Aktivierung).
   - Nebenläufigkeits-, Absturz-/Neustart- und Property-Tests (Hypothesis) fehlen für zentrale Zustands- und Parser-Module.

---

## 2. Verbindliche Grundsätze für Version 9.1

1. **Ein Patch pro refaktorierter Datei:** Jede zu refaktorierende Quelldatei erhält einen eigenen, in sich abgeschlossenen Patch (`9.1.x`) mit eigenem Commit in `main`, eigenem Versionssprung (`pyproject.toml`, `src/mailhelp/__init__.py`), `CHANGELOG.md`-Eintrag und aktuellem `README.md`.
2. **Kein Big-Bang-Umbau:** Jeder Patch muss für sich genommen rückwärtskompatibel (ggf. über temporäre Re-Exports oder Adapter) und vollständig grün prüfbar sein, damit jeder Schritt bei Bedarf isoliert zurückgenommen werden kann.
3. **100 % Zeilen- und 100 % Branch-Abdeckung in jedem Patch:** Keine Coverage-Ausnahmen, keine wirkungslosen Tests.
4. **Regressionstest vor dem Fix:** Bei den Bugfix-Patches (`9.1.1`, `9.1.2`) wird der reproduzierende Test zuerst geschrieben, sein Fehlschlag verifiziert und erst danach der Fix umgesetzt.
5. **Saubere Abgrenzung:** Bestehende Funktionalität, öffentliche Routen, JSON-Zustandsformate und YAML-Konfigurationsdateien bleiben kompatibel. Neue externe Abhängigkeiten werden nicht eingeführt.

---

## 3. Patch-Übersicht (1 Datei = 1 Patch)

| Patch | Phase | Ziel-Datei / Fokus | Kernziel |
| --- | --- | --- | --- |
| `9.1.1` | A | `src/mailhelp/external/hosted_oauth.py` | Bugfix: Thread-Safety + zweckspezifische Fehlermeldungen (`microsoft`/`notion`) |
| `9.1.2` | A | `src/mailhelp/usage/ledger.py` | Bugfix: UTF-8-Abbruchbehandlung (`UsageCorrupt`) + Nebenläufigkeits-/Neustarttest |
| `9.1.3` | A | `tests/unit/test_limits.py` | Qualitäts-Gate auf `src/inboxstride_auth/` und `devtools/` ausdehnen |
| `9.1.4` | B | `src/mailhelp/web/oauth_activation_site.py` | Gemeinsamer OAuth-Aktivierungs-Helfer + privates `_client()` ablösen |
| `9.1.5` | B | `src/mailhelp/web/oauth_mailbox_activation_site.py` | Duplikate auf Helfer aus `9.1.4` umstellen + private Runtime-Zugriffe entfernen |
| `9.1.6` | B | `src/inboxstride_auth/service.py` | `AuthService` (29 Methoden) in Kollaboratoren aufteilen + Split-Brain-Tests |
| `9.1.7` | C | `src/mailhelp/config/models.py` | 2 Late-Imports & Aufwärts-Abhängigkeiten abbauen |
| `9.1.8` | C | `src/mailhelp/config/runtime_settings.py` | 1 Late-Import & Aufwärts-Abhängigkeit abbauen |
| `9.1.9` | C | `src/mailhelp/config/loader.py` | 6 Late-Imports über Validierungsverträge / Injektion auflösen |
| `9.1.10` | C | `src/mailhelp/config/configuration.py` | `ConfigurationService` entflechten, 2 Late-Imports & 6 Schicht-Ausnahmen entfernen |
| `9.1.11` | D | `src/mailhelp/web/setting_help.py` | `SETTING_HELP`/`EXTRA_HELP` in gemeinsames `SettingSpec`-Registry überführen |
| `9.1.12` | D | `src/mailhelp/web/settings_pages.py` | Labels/Gruppen an `SettingSpec` anbinden & HTML-Rendering aufteilen |
| `9.1.13` | D | `src/mailhelp/i18n/en.py` | 10.356-Zeilen-Katalog nach Fachbereichen in Teilmodule splitten |
| `9.1.14` | E | `src/mailhelp/support/logging.py` | `LoggingConfig` einführen (32 → ≤ 5 Parameter) |
| `9.1.15` | E | `src/mailhelp/llm/openrouter.py` | `OpenRouterConfig` & `CompletionRequest` einführen (16/17 → ≤ 6 Parameter) |
| `9.1.16` | E | `src/mailhelp/processing/analysis.py` | `Analyzer` (728 Z., 23 Methoden) aufteilen & `CompletionRequest` nutzen |
| `9.1.17` | E | `src/mailhelp/llm/learning.py` | Parameterbündel für `LearningService.__init__` (20 → ≤ 6 Parameter) |
| `9.1.18` | E | `src/mailhelp/processing/orchestrator.py` | `OrchestratorDeps`/`Config` einführen (19 → ≤ 6 Parameter) |
| `9.1.19` | E | `src/mailhelp/telegram/dialog.py` | Abhängigkeitsbündel für `TelegramDialog.__init__` (18 → ≤ 6 Parameter) |
| `9.1.20` | E | `src/mailhelp/llm/decision_test.py` | Parameterbündel für `__init__` (16), `run_decision_test` (14), `_initial_report` (12) |
| `9.1.21` | E | `src/mailhelp/app/composition.py` | `build_application` (631 Z., 13 Parameter) nach Subsystem-Fabriken gliedern |
| `9.1.22` | E | `src/mailhelp/web/site.py` | `MailhelpSite` (572 Z., 15 Parameter) auf Sub-Site-Registry umstellen |
| `9.1.23` | E | `src/mailhelp/review/views.py` | 764 Z. trennen in DTOs, Formatierung und Store-Abfragen |
| `9.1.24` | E | `src/mailhelp/cli.py` | 755 Z. trennen in CLI-Parsing, Lifecycle/Signale und Subcommands (`_run` ≤ 10) |
| `9.1.25` | E | `src/mailhelp/proposals/action_normalization.py` | 698 Z. trennen in Datums-/Zeitbereichs-Parsing und Normalisierung |
| `9.1.26` | E | `src/mailhelp/domain/proposal.py` | 658 Z. trennen in Datenmodelle und Revisions-Zustandsautomat |
| `9.1.27` | E | `src/mailhelp/external/microsoft.py` | 572 Z. analog zu Google in Token, Graph, Outlook und To Do aufteilen |
| `9.1.28` | E | `src/mailhelp/external/calendar.py` | `CalendarOperations` (543 Z., 24 Methoden) in Matching, Merge und Schreibvorbereitung teilen |
| `9.1.29` | F | `ui_tests/` (Kundenmodus, Demo, 8.4, 8.8) | Echte Browsertests für Erinnerungen, `/einstellungen/allgemein`, `/verbrauch`, Banner, Demo-Parität |
| `9.1.30` | F | `ui_tests/` (9.0 Staged OAuth) | Echte Browsertests für Microsoft/Notion, Kalenderwechsel, Trennen und Fehler-/Resume-Pfade |
| `9.1.31` | F | `tests/` (Neustart- & Property-Tests) | 8.4-Neustarttest + Hypothesis-Tests für Ledger, Reminders, Config, Normalization, Web-Escaping |
| `9.1.32` | F | Gesamtprüfung, Gates & Release 9.1 | `LATE_IMPORT_LIMIT` verschärfen, Volllauf Python + UI, Doku & `Release-9.1.md` |

---

## 4. Detaillierte Patch-Spezifikation

### Phase A – Konkrete Bugfixes und Architektur-Gate-Erweiterung

#### Patch `9.1.1` – `src/mailhelp/external/hosted_oauth.py`
- **Befund:** Ungeschütztes modulglobales `_disconnected: set[str]` (L22–27); ungeschützter Token-Cache in `HostedTokenProvider.access_token()` (L106–129); ungeschützter Client-Tausch in `cached_client()` (L74–90), der einen von einem anderen Thread aktiv genutzten `httpx.Client` schließen kann; fest verdrahtete `"Google-Verbindung..."` / `"Google-Zugang..."`-Texte in L110 und L123 auch für `microsoft` und `notion`.
- **Umbau:**
  - `threading.RLock` für `_disconnected`, Token-Refresh und Client-Wechsel einführen; laufende Clients über Referenzzählung oder geordnetes Lebensdauer-Ende vor vorzeitigem `close()` schützen.
  - Fehlermeldungen über eine zentrale Zuordnung je `purpose` (`google`, `microsoft`, `notion`, Postfach) in Deutsch und Englisch auflösen.
- **Tests:** Regressionstests in `tests/external/test_hosted_oauth.py` für (1) `microsoft`- und `notion`-Fehlermeldungen ohne `"Google"`-Text, (2) parallele `access_token()`-Refreshes, (3) paralleles `cached_client()`-Reloading ohne `RuntimeError` auf geschlossenem Client, (4) nebenläufiges Markieren/Prüfen in `_disconnected`.

#### Patch `9.1.2` – `src/mailhelp/usage/ledger.py`
- **Befund:** In `src/mailhelp/usage/ledger.py:119` steht `data.decode("utf-8")` außerhalb von `try/except`. Ein Absturz mitten in einer Mehrbyte-UTF-8-Sequenz erzeugt daher einen unbehandelten `UnicodeDecodeError` statt eines kontrollierten `UsageCorrupt` bzw. einer sicher verworfenen abgebrochenen Schlusszeile.
- **Umbau:**
  - Dekodierung zeilenweise und geschützt innerhalb der Fehlerbehandlung ausführen: eine abgebrochene Schlusszeile ohne abschließendes `\n` mit ungültigen UTF-8-Bytes wird konsistent wie eine abgebrochene JSON-Zeile behandelt; ungültiges UTF-8 vor einem abgeschlossenen `\n` wirft definiert `UsageCorrupt`.
- **Tests:** Regressionstest in `tests/usage/test_usage_ledger.py` für abgeschnittene Mehrbyte-UTF-8-Zeilen (sowohl als abgebrochene letzte Zeile als auch inmitten abgeschlossener Zeilen) sowie ein Multi-Thread-`begin`/`settle`-Test mit anschließendem Neustart-Reload.

#### Patch `9.1.3` – `tests/unit/test_limits.py`
- **Befund:** `test_limits.py` prüft Funktionslängen (`MAX_LINES = 80`) und Parameteranzahlen (`MAX_PARAMETERS = 10`) bisher ausschließlich unter `src/mailhelp/`. Sowohl `src/inboxstride_auth/` als auch `devtools/` haben aktuell 0 Verstöße.
- **Umbau:** Scan-Pfade in `tests/unit/test_limits.py` auf `src/inboxstride_auth/` und `devtools/` ausweiten, damit dort künftig keine unkontrollierten Monsterfunktionen entstehen.
- **Abnahme:** `pytest tests/unit/test_limits.py` besteht ohne neue Ausnahmen.

---

### Phase B – OAuth-Aktivierungs- und Auth-Schicht bereinigen

#### Patch `9.1.4` – `src/mailhelp/web/oauth_activation_site.py`
- **Befund:** Greift in L185 direkt auf privates `self.runtime._client()` zu; enthält Callback-, Fortschritts-, Start- und Session-Hash-Logik, die in `oauth_mailbox_activation_site.py` kopiert wurde.
- **Umbau:**
  - Gemeinsame Hilfsfunktionen/Basis in ein neues Modul `src/mailhelp/web/oauth_activation_common.py` auslagern (Session-ID-Hashing, `returned`/`progress`/`failed`-Antwortbildung, Receipt-/CSRF-Prüfung).
  - Öffentliche Runtime-Methode statt `_client()` bereitstellen und verwenden.
- **Tests:** Bestehende OAuth-Webtests + neue Unit-Tests für `oauth_activation_common.py` (100 % Coverage).

#### Patch `9.1.5` – `src/mailhelp/web/oauth_mailbox_activation_site.py`
- **Befund:** Dupliziert `returned`, `progress`, `start`, `failed` und SHA-256-Session-Hashing aus `oauth_activation_site.py` und ruft direkt die privaten Runtime-Methoden `self.runtime._client()` und `self.runtime._adopt_reply(...)` (L97–101) auf.
- **Umbau:** Auf `oauth_activation_common.py` aus `9.1.4` umstellen und ausschließlich öffentliche Methoden der OAuth-Runtime nutzen.
- **Tests:** Alle Postfach-OAuth-Tests bleiben grün; expliziter Check, dass keine `_`-Privatmethoden der Runtime mehr aufgerufen werden.

#### Patch `9.1.6` – `src/inboxstride_auth/service.py`
- **Befund:** `AuthService` (544 Zeilen, **29 Methoden**) bündelt Job-/Sitzungsverwaltung, Token-/Refresh-Ausgabe und Staged-Activation-Übergänge in einer einzigen Klasse.
- **Umbau:**
  - Aufteilen in fokussierte Kollaboratoren innerhalb von `src/inboxstride_auth/` (z. B. `jobs.py` für Anmeldeaufträge/State/PKCE, `tokens.py` für Tokenaustausch/Refresh, `activation.py` für Prepare-/Commit-/Retire-Übergänge).
  - `AuthService` in `service.py` bleibt als schlanke öffentliche Fassade erhalten, damit bestehende Aufrufer und HTTP-Routen unverändert funktionieren.
- **Tests:** Alle Tests in `tests/auth/` bleiben grün; zusätzlich Fault-Injection-Tests für Split-Brain-Persistenz (Schreiben in `secret_store` gelingt, Schreiben in `state_file` schlägt fehl – und umgekehrt) über die HTTP-API.

---

### Phase C – `config/`-Schichtverletzungen und Late-Imports abbauen

*Ausgangswert:* 13 von 26 Richtungs-Ausnahmen und 10 von 25 Late-Imports in `tests/unit/test_layers.py` stammen aus `src/mailhelp/config/`.

#### Patch `9.1.7` – `src/mailhelp/config/models.py`
- **Befund:** 2 Late-Imports und Aufwärts-Imports in höhere Schichten.
- **Umbau:** Gemeinsame Werte-/Vertragstypen in ein tiefer liegendes Modul (z. B. `src/mailhelp/domain/` oder `src/mailhelp/config/contracts.py`) verschieben, sodass `models.py` strikt abwärts importiert.
- **Abnahme:** Zugehörige Ausnahmen in `tests/unit/test_layers.py` entfernen; 2 Late-Import-Slots frei.

#### Patch `9.1.8` – `src/mailhelp/config/runtime_settings.py`
- **Befund:** 1 Late-Import und Aufwärts-Import aus der Konfigurationsschicht.
- **Umbau:** Abhängigkeit über Vertrag/Callback statt Aufwärts-Import auflösen.
- **Abnahme:** Ausnahme in `tests/unit/test_layers.py` entfernen; 1 Late-Import-Slot frei.

#### Patch `9.1.9` – `src/mailhelp/config/loader.py`
- **Befund:** **6 Late-Imports** (größter einzelner Verbraucher des `LATE_IMPORT_LIMIT = 25`).
- **Umbau:** Validierungsregeln und Default-Resolver aus höheren Schichten als injizierbare Validatoren über `app/composition.py` oder reine Schema-Verträge bereitstellen.
- **Abnahme:** Alle 6 Late-Imports und zugehörigen Ausnahmen in `tests/unit/test_layers.py` entfernen.

#### Patch `9.1.10` – `src/mailhelp/config/configuration.py`
- **Befund:** 732 Zeilen, 6 Klassen (`ConfigurationService` mit 17 Methoden), 2 Late-Imports und 6 Schicht-Ausnahmen wegen direkter `ReviewResult`-Formatierung und Aufwärts-Imports.
- **Umbau:**
  - Reine YAML-/Patch- und Schema-Kommandos in `configuration.py` halten; Aufwärts-Formatierung in die Review-/Web-Schicht verlagern.
  - `SETTINGS_FIELDS` strukturell so typisieren (`SettingSpec`), dass Patches `9.1.11` und `9.1.12` direkt darauf aufsetzen können.
- **Abnahme:** Alle verbleibenden `config/*`-Schicht-Ausnahmen in `tests/unit/test_layers.py` abgebaut.

---

### Phase D – Einstellungs-Metadaten vereinheitlichen & Übersetzungskatalog teilen

#### Patch `9.1.11` – `src/mailhelp/web/setting_help.py`
- **Befund:** 786 Zeilen mit großen parallelen `SETTING_HELP`- und `EXTRA_HELP`-Dicts, deren Schlüssel manuell synchron zu `configuration.py` und `settings_pages.py` gehalten werden müssen.
- **Umbau:**
  - Ein deklaratives Metadaten-Registry (`src/mailhelp/web/setting_registry.py`) mit `SettingSpec` (Schlüssel, Gruppe, Label, Hilfetext, Kundenfreigabe, Neustartbedarf) anlegen und die Hilfetexte nach Einstellungsbereichen modularisieren.
  - `setting_help.py` als schlanke Abfrage-Fassade auf dem Registry halten.
- **Tests:** Konsistenztest, der prüft, dass jeder Schlüssel aus `SETTINGS_FIELDS` genau einmal vollständig (Label + Hilfe + Gruppe) im Registry existiert und keine verwaisten Schlüssel übrig bleiben.

#### Patch `9.1.12` – `src/mailhelp/web/settings_pages.py`
- **Befund:** 793 Zeilen, 27 Funktionen; mischt riesige `SETTING_LABELS`-, `EXTRA_LABELS`- und `SETTING_GROUPS`-Dicts mit HTML-Formular-Rendering.
- **Umbau:**
  - Label- und Gruppen-Dicts durch das gemeinsame Registry aus `9.1.11` ersetzen.
  - HTML-Rendering nach Teilbereichen (Feld-Renderer, Abschnitts-Renderer, Seiten-Layout) in schlanke Hilfsmodule trennen; `settings_pages.py` deutlich unter 400 Zeilen bringen.
- **Tests:** Bestehende Einstellungs- und Kunden-Webtests vollständig grün.

#### Patch `9.1.13` – `src/mailhelp/i18n/en.py`
- **Befund:** **10.356 Zeilen** in einer einzigen Datei (12,5 % von `src/mailhelp/`).
- **Umbau:**
  - Übersetzungen nach Fachbereichen in eigene Module unter `src/mailhelp/i18n/en_catalog/` aufteilen (`common.py`, `settings.py`, `review.py`, `setup.py`, `oauth.py`, `help.py`, `usage.py`, `telegram.py`).
  - `src/mailhelp/i18n/en.py` führt die Teil-Dicts zur unveränderten öffentlichen `EN`-Zuordnung zusammen und prüft beim Zusammenbau (oder per Unit-Test) auf doppelte Schlüssel.
- **Tests:** Vollständigkeits-, Duplikat- und Platzhalter-Prüfung über alle Teilkataloge; 100 % unveränderte Übersetzungen gegenüber dem Vorzustand.

---

### Phase E – Parameterbündel & große Einzelmodule (1 Datei = 1 Patch)

#### Patch `9.1.14` – `src/mailhelp/support/logging.py`
- **Befund:** `__init__` hat **32 Parameter** (höchster Wert der gesamten Codebasis).
- **Umbau:** Unveränderliche `LoggingConfig`-Dataclass einführen; `__init__` auf ≤ 5 Parameter reduzieren.
- **Abnahme:** Ausnahme für `logging.py:__init__` aus `tests/unit/test_limits.py` entfernen.

#### Patch `9.1.15` – `src/mailhelp/llm/openrouter.py`
- **Befund:** `__init__` (16 Parameter) und `complete` (17 Parameter).
- **Umbau:** `OpenRouterConfig` und `CompletionRequest` (Dataclasses) einführen; beide Signaturen auf ≤ 6 Parameter reduzieren.
- **Abnahme:** Beide Ausnahmen für `openrouter.py` aus `tests/unit/test_limits.py` entfernen.

#### Patch `9.1.16` – `src/mailhelp/processing/analysis.py`
- **Befund:** 728 Zeilen, 8 Klassen (`Analyzer` mit 23 Methoden), `complete` mit 16 Parametern, 1 Late-Import; mischt Provider-Fehlerbehandlung, Schema-, Zeit- und Revisionsvalidierung.
- **Umbau:**
  - `CompletionRequest` aus `9.1.15` nutzen (`complete` ≤ 6 Parameter).
  - Zeit- und Revisionsvalidierung sowie Provider-Fehlerabbildung in eigene fokussierte Module unter `src/mailhelp/processing/` auslagern (`analysis.py` < 400 Zeilen).
- **Abnahme:** Parameter-Ausnahme in `test_limits.py` und Late-Import entfernen.

#### Patch `9.1.17` – `src/mailhelp/llm/learning.py`
- **Befund:** `__init__` hat **20 Parameter**.
- **Umbau:** `LearningDeps`-/`LearningConfig`-Dataclass einführen (`__init__` ≤ 6 Parameter).
- **Abnahme:** Ausnahme aus `tests/unit/test_limits.py` entfernen.

#### Patch `9.1.18` – `src/mailhelp/processing/orchestrator.py`
- **Befund:** `__init__` hat **19 Parameter**.
- **Umbau:** `OrchestratorDeps` (Adapter/Stores) und `OrchestratorOptions` (Laufzeitparameter) einführen (`__init__` ≤ 6 Parameter).
- **Abnahme:** Ausnahme aus `tests/unit/test_limits.py` entfernen.

#### Patch `9.1.19` – `src/mailhelp/telegram/dialog.py`
- **Befund:** `__init__` hat **18 Parameter**.
- **Umbau:** `TelegramDialogDeps` einführen (`__init__` ≤ 6 Parameter).
- **Abnahme:** Ausnahme aus `tests/unit/test_limits.py` entfernen.

#### Patch `9.1.20` – `src/mailhelp/llm/decision_test.py`
- **Befund:** Drei Ausnahmen in `test_limits.py`: `__init__` (16), `run_decision_test` (14), `_initial_report` (12).
- **Umbau:** `DecisionTestConfig` und `DecisionRunContext` einführen; alle drei Signaturen auf ≤ 6 Parameter bringen.
- **Abnahme:** Alle 3 Ausnahmen für `decision_test.py` aus `tests/unit/test_limits.py` entfernen.

#### Patch `9.1.21` – `src/mailhelp/app/composition.py`
- **Befund:** 631 Zeilen, 22 Verdrahtungsfunktionen, `build_application` mit 13 Parametern.
- **Umbau:**
  - Subsystem-Fabriken (`composition_storage.py`, `composition_external.py`, `composition_web.py`) abtrennen.
  - `ApplicationBuildOptions`-Dataclass einführen (`build_application` ≤ 6 Parameter).
- **Abnahme:** Ausnahme aus `tests/unit/test_limits.py` entfernen; `composition.py` < 350 Zeilen.

#### Patch `9.1.22` – `src/mailhelp/web/site.py`
- **Befund:** 572 Zeilen; `MailhelpSite` (24 Methoden, 15 Konstruktor-Parameter) instanziiert 18 Sub-Sites direkt in `__init__` (L113–160).
- **Umbau:** `WebSiteDeps`-Dataclass und deklarative Sub-Site-Registrierung (`src/mailhelp/web/site_registry.py`) einführen.
- **Abnahme:** Ausnahme für `web/site.py:__init__` aus `tests/unit/test_limits.py` entfernen; `site.py` < 350 Zeilen.

#### Patch `9.1.23` – `src/mailhelp/review/views.py`
- **Befund:** 764 Zeilen, 12 Klassen (`ReviewViews` mit 14 Methoden) + 12 Helfer; mischt Read-Model-DTOs, Formatierung, Konfliktauswahl und Store-Zugriffe.
- **Umbau:** Trennen in `src/mailhelp/review/view_models.py` (DTOs), `src/mailhelp/review/view_formatting.py` (Darstellungs- und Konflikthelfer) und schlankes `views.py` (Store-Abfragen & Zusammenbau).
- **Abnahme:** `views.py` < 350 Zeilen; alle Review-Tests unverändert grün.

#### Patch `9.1.24` – `src/mailhelp/cli.py`
- **Befund:** 755 Zeilen, 31 Funktionen; mischt CLI-Parsing, Signal-/Neustart-Lifecycle, Cleanup und Subcommand-Dispatch (`_run` mit 11 Parametern).
- **Umbau:** Trennen in `cli_parser.py` (Argument-Definitionen), `cli_lifecycle.py` (Signale, Neustart, Cleanup) und schlankes `cli.py` (Einstieg & Dispatch); `_run` über Options-Objekt auf ≤ 6 Parameter reduzieren.
- **Abnahme:** Ausnahme für `cli.py:_run` aus `tests/unit/test_limits.py` entfernen; `cli.py` < 350 Zeilen.

#### Patch `9.1.25` – `src/mailhelp/proposals/action_normalization.py`
- **Befund:** 698 Zeilen, 5 Klassen + 30 Funktionen für Datums-/Zeitbereichs-Parsing und Vorschlags-Normalisierung.
- **Umbau:** Datums-/Zeitbereichs-Parser in `src/mailhelp/proposals/date_normalization.py` auslagern; `action_normalization.py` auf Vorschlags- und Aktionsnormalisierung fokussieren.
- **Abnahme:** Beide Dateien < 400 Zeilen; volle Abdeckung aller Datums- und Normalisierungstests.

#### Patch `9.1.26` – `src/mailhelp/domain/proposal.py`
- **Befund:** 658 Zeilen, 18 Klassen (`Proposal` mit 10 Methoden) + Revisions-Zustandsautomat.
- **Umbau:** Werttypen/Datenstrukturen (`proposal_models.py`) von der Revisions- und Zustandslogik (`proposal.py`) trennen; öffentliche Re-Exports in `proposal.py` erhalten.
- **Abnahme:** Beide Dateien < 400 Zeilen; keine neuen Schicht-Ausnahmen.

#### Patch `9.1.27` – `src/mailhelp/external/microsoft.py`
- **Befund:** 572 Zeilen mit 10 Klassen (`MicrosoftTokenProvider`, `GraphResource`, `OutlookCalendar`, `MicrosoftTodo`) in einer Datei – im Gegensatz zu Google (`oauth.py`, `calendar.py`, `google_tasks.py`).
- **Umbau:** Aufteilen in `microsoft_auth.py` (Token-Provider & TokenFile), `microsoft_graph.py` (`GraphResource`), `microsoft_calendar.py` (`OutlookCalendar`) und `microsoft_todo.py` (`MicrosoftTodo`), mit Re-Exports in `microsoft.py` für volle Rückwärtskompatibilität.
- **Abnahme:** Jede Teil-Datei < 250 Zeilen; alle Microsoft-/Graph-Tests grün.

#### Patch `9.1.28` – `src/mailhelp/external/calendar.py`
- **Befund:** 543 Zeilen; `CalendarOperations` (24 Methoden) mischt Lookup, Duplikat-Matching, Merge-Payloads und Schreib-/Löschvorbereitung.
- **Umbau:** Duplikat-Matching und Merge-Payload-Logik in `src/mailhelp/external/calendar_matching.py` auslagern; `calendar.py` auf Operations-Orchestrierung und Schreibvorbereitung begrenzen.
- **Abnahme:** Beide Dateien < 350 Zeilen; alle Kalender- und Duplikat-Tests grün.

---

### Phase F – Test-Härtung und Abschluss 9.1

#### Patch `9.1.29` – Echte Browsertests (`ui_tests/`) für Kundenmodus, Demo-Parität, 8.4 & 8.8
- **Neue bzw. erweiterte Playwright-Tests:**
  - `ui_tests/test_ui_calendar_reminders.py`: Konfiguration von `calendar_reminder_enabled` / `calendar_reminder_minutes` und Anzeige der Erinnerung in Vorschlagsansichten.
  - `ui_tests/test_ui_customer_mode.py`: Kunden-`/einstellungen/allgemein` (Speichern inkl. CSRF/Version), seitenübergreifendes Neustart-Banner (`system-banner`) auf Desktop & Mobil samt Klick auf `/einstellungen/neustarten`, `/einstellungen/verbindungen/pruefen`, `/verbrauch` (Diagramm, Zeitraumwechsel, Hinweis bei unklaren Kosten) sowie Kunden-Navigation & 403-Isolation.
  - Erweiterung von `ui_tests/test_ui_demo.py`: Prüfung der Demo-Parität zum Kundenmodus (identische Hauptnavigation, keine 403-Links, erreichbare Demo-`/verbrauch`- und `/einstellungen`-Ansicht).

#### Patch `9.1.30` – Echte Browsertests (`ui_tests/`) für 9.0 Staged OAuth Rand- & Fehlerfälle
- **Neue bzw. erweiterte Playwright-Tests:**
  - Erweiterung von `ui_tests/test_ui_hosted_google.py` und `ui_tests/test_ui_mailbox_oauth.py` sowie neuer Test `ui_tests/test_ui_oauth_edge_cases.py`:
    - Microsoft- und Notion-Staged-Activation im Browser,
    - `/google/kalender/wechseln` und `/trennen`,
    - UI-Zustände `failed`, `superseded` und Cross-Session-`resume` nach erneuter Anmeldung.

#### Patch `9.1.31` – Neustart-/Persistenz- & Property-Tests (Hypothesis)
- **Neustart-Test:** End-to-End-Persistenztest für 8.4 Kalender-Erinnerungen (`tests/external/test_calendar_reminders_84.py`): Speichern, Prozess-Neustart simulieren, Reload, Prüfung von `policy_hash` und anschließendem Kalender-Schreibabgleich.
- **Property-Tests (Hypothesis):** Neue modulare Property-Testdatei `tests/unit/test_properties_state.py` für:
  - `usage/ledger.py` (beliebige Append-/Duplikat-/Torn-Tail-/Replay-Folgen & Summen-Invariante in `summarize()`),
  - `external/reminders.py` (`trigger_for_minutes` ↔ `minutes_from_trigger` ISO-8601-Roundtrips),
  - `config/configuration.py` (`set_dotted` / YAML-Patch-Roundtrips & Hash-Konflikte),
  - `proposals/action_normalization.py` (Datumsbereiche & jahreslose Datumsangaben),
  - `web/banners.py` & `web/http.py` (HTML-Escaping, Header-Parsing, CSP-Invariante auf beliebigen Eingaben).

#### Patch `9.1.32` – Gate-Verschärfung, Gesamtprüfung & Release 9.1
- **Gate-Verschärfung:** `LATE_IMPORT_LIMIT` in `tests/unit/test_layers.py` auf den nach Phase C/E erreichten niedrigen Istwert absenken (Ziel: ≤ 12 statt 25), damit abgebaute Altlasten nicht wieder einschleichen.
- **Dokumentation:** `docs/Architektur.md` (neue Modulstruktur in `config/`, `i18n/en_catalog/`, `external/microsoft_*`, `inboxstride_auth/`), `README.md`, `CHANGELOG.md` und `docs/Release-9.1.md` aktualisieren.
- **Abschlussprüfung:** Vollständiger Python-Lauf (`python -m devtools.check full --workers 12`) und anschließend zeitlich getrennt die vollständige Browsersuite (`python -m pytest ui_tests -n 6 --dist worksteal --no-cov`).

---

## 5. Bewusste Abgrenzung (nicht Teil von 9.1)

- **5 kleine Parameter-Ausnahmen (11–12 Parameter)** in `helpdocs/chat.py`, `mailbox/imap.py`, `telegram/revisions.py`, `notifications/drafts.py` und `web/review_pages.py` werden in 9.1 nicht angefasst, da ihr Nutzen-Aufwand-Verhältnis deutlich unter den 14–32-Parameter-Hotspots liegt.
- **Große Testdateien (> 800 Zeilen)** wie `tests/services/test_experience.py` oder `tests/unit/test_core.py` werden in 9.1 nicht umstrukturiert, um die Testbasis während der Produktivcode-Refactorings als stabiles Sicherheitsnetz unverändert zu halten.
- **Keine Server-Änderung durch diesen Plan:** Ein Deployment auf den Produktivserver erfolgt erst nach ausdrücklicher Freigabe gemäß [Entwicklungsregeln](../AGENTS.md) und [Serverhandbuch](Serverhandbuch.md) (inkl. Host-Paketupdates und Synchronisation von `/opt/mailhelp/server-docs`).

---

## 6. Abnahmekriterien für Version 9.1

- Beide Fehlerpfade (`hosted_oauth.py` und `usage/ledger.py`) sind durch reproduzierende Regressionstests abgesichert und behoben.
- Keine Produktivdatei in `src/mailhelp/` (außer generierten/zusammengesetzten Datenkatalogen) überschreitet mehr 500 Zeilen mit gemischten Verantwortlichkeiten; `i18n/en.py` ist sauber in Fachkataloge geteilt.
- Alle 13 `config/*`-Schicht-Ausnahmen in `tests/unit/test_layers.py` sind entfernt; `LATE_IMPORT_LIMIT` ist auf ≤ 12 abgesenkt.
- Die 14 größten Parameter-Ausnahmen (12–32 Parameter) sind aus `tests/unit/test_limits.py` entfernt; `test_limits.py` prüft zusätzlich `src/inboxstride_auth/` und `devtools/`.
- Alle Lücken in `ui_tests/` (8.4, 8.7, 8.8, Demo-Parität, 9.0-Randfälle), der 8.4-Neustarttest und die neuen Hypothesis-Property-Tests sind grün.
- `python -m devtools.check full --workers 12` (100 % Zeilen- und 100 % Branch-Abdeckung) und anschließend getrennt `python -m pytest ui_tests -n 6 --dist worksteal --no-cov` bestehen ohne Fehler.
