# Mailhelp 9.7 – Refactoring der Anwendung

**13. Dezember 2026 · Basis 9.6.1 (`6d3f70a0`) · [9.7.0 lokal geprüft](Release-9.7.md) · [9.7.1 bereitgestellt](Betrieb.md)**

Das erste Arbeitspaket behebt einen reproduzierbaren Fehler der Strukturprüfung
in der Ersteinrichtung. Danach soll der Mailabruf ohne direkten Import der
Verarbeitung auskommen. Die Verarbeitung und der Prüfdienst sollen ihrerseits
ohne Importe aus Weboberfläche, Telegram und Hilfe funktionieren. Damit lässt
sich etwa ein neuer Bedienweg ergänzen, ohne den Bestätigungsweg neu zu bauen.

Die 13 Schritte in A bis D bilden den Umfang von 9.7. Die Reihenfolge
trennt Änderungen an der Befehlsannahme von Änderungen an der Ausführung.
Die Anwendung behält ihre Funktionen, gespeicherten Formate und externen
Schnittstellen. Die Serverübernahme erfolgte am 13. Dezember 2026 mit 9.7.1.

| Priorität | Reihenfolge | Wann ist der Abschnitt fertig? |
| --- | --- | --- |
| Zuerst | A1–A2 | Alle Strukturtests bestehen und die Browserprüfung erfasst jedes ausgelieferte Anwendungsskript. |
| Kernumbau | B1–B4 | Nur zwei Schichtausnahmen bleiben, beide im Prüfdienst. |
| Höchstes Risiko | C1–C3 | Keine Schichtausnahmen bleiben. Die Fallmatrix für Bestätigung und Neustart besteht. |
| Abschluss | D1–D4 | Die sechs Parameterausnahmen entfallen. CalDAV und Outlook nutzen denselben geprüften Leseablauf. |

## 1. Was am Ausgangsstand geprüft wurde

Die Bestandsaufnahme erfasst alle 1.155 von Git geführten Python-Dateien per
Syntaxbaum. Sie berücksichtigt außerdem die ausgelieferten Webskripte, Konfiguration,
Paketbau, CI, Docker, Servervorlagen und beide Websites. Ausgewählte Aufrufketten
wurden im Quelltext verfolgt. Die Zeilenzahlen enthalten Kommentare und Leerzeilen.

| Bereich | Python-Dateien | Zeilen | Konsequenz für die Planung |
| --- | ---: | ---: | --- |
| `src/mailhelp/` | 435 | 83.547 | Davon allein 106 Dateien mit 22.268 Zeilen unter `web/`. Zuerst die Schnittstellen zum Fachcode klären. |
| `src/inboxstride_auth/` | 13 | 1.826 | Eigenständiger Dienst. Aktivierung und Wiederaufnahme über den bestehenden Vertrag testen. |
| `devtools/` | 16 | 2.623 | Vorhandene Strukturmessung, Zustandsprüfung und Teststeuerung verwenden. |
| `landing/` | 2 | 981 | Seitengenerator und Formulardienst separat behandeln. |
| `tests/` | 587 | 91.130 | Vorhandene Simulationen und Neustarttests um Grenzfälle erweitern. |
| `ui_tests/` | 101 | 10.974 | Die Liste der gemessenen Skripte mit den tatsächlich ausgelieferten Dateien abgleichen. |
| `.github/scripts/` | 1 | 46 | Ausgabe der Release-Notizen beim Pakettest erhalten. |

**Reproduzierbarer Befund.** Unter Python 3.12.10 auf Windows bestanden vier
der fünf Tests aus [test_limits.py](../tests/unit/test_limits.py) und
[test_layers.py](../tests/unit/test_layers.py). `test_no_function_is_longer_than_80_lines`
meldet für [create_initial](../src/mailhelp/app/bootstrap.py) 81 Zeilen.
Ruff für die aufgeführten Quellbereiche und mypy mit Projektkonfiguration
(475 Quelldateien) bestanden. Die Tabelle stellt den Ausgangswerten die Ziele
für die Abnahme gegenüber. Der [Releasebericht](Release-9.7.md) dokumentiert die Ergebnisse.

| Kennzahl | Ausgangswert | Abnahme 9.7 | Paket |
| --- | ---: | ---: | --- |
| Funktionen über 80 Zeilen | 1 | 0 | A1 |
| Erlaubte Importbeziehungen gegen die Schichtrichtung | 13 | 0 | B1–B4, C2 |
| Importe in Funktionen in `mailhelp` | 13 bei Grenze 14 | höchstens 5 | B1, B3, B4, C1, C2 |
| Ausnahmen für mehr als zehn Parameter | 6 | 0 | D1–D3 |
| In der Browsermessung erfasste Anwendungsskripte | 11 von 13 | alle, derzeit 13 von 13 | A2 |
| Implementierungen derselben Fensterabfrage in CalDAV und Outlook | 2 | 1 | D4 |

Die Zählung der Schichtausnahmen bezieht sich auf `EXCEPTIONS`, die der
verzögerten Importe auf einzelne Importstellen. Die acht modulspezifischen
Schichtzuordnungen in `MODULE_LEVELS` bleiben bestehen. Die 4.037 Funktionen
im Hauptpaket enthalten 53 mit mehr als 60 Zeilen. Länge allein rechtfertigt
keinen Umbau. Auch die 8.481 Zeilen in `i18n/` enthalten große Textkataloge.

## 2. Leitplanken für jedes Paket

- **Schreibfreigabe.** Für alle Kalender- und Aufgabenziele bleibt die ausdrückliche
  Bestätigung genau einer Vorschlagsversion per Telegram oder angemeldeter Weboberfläche
  zwingend. Bearbeiten und Speichern erteilen keine Freigabe. Webaktionen prüfen
  Sitzung, Rolle, CSRF, Version und Idempotenzschlüssel. Die Sitzung wird bei der
  Ausführung erneut geprüft. Bei Entzug während der Wartezeit erfolgen null Schreibaufrufe.
- **Wiederaufnahme.** Vor dem externen Schreiben bleibt `WRITING` dauerhaft
  gespeichert. Bei unklarem Resultat zuerst über den bestehenden Schlüssel abgleichen.
  Nur sicher festgestellte Abwesenheit erlaubt einen neuen Versuch. Quittungen,
  Nachlesen und die Unterscheidung zwischen `VERIFYING` und `CREATED` erhalten.
  Im Testmodus bleiben echte Anbieter unberührt.
- **Daten und Konfiguration.** Bestehende JSON-Zustände, Schlüssel, Fingerabdrücke,
  Zeitangaben, atomare Ablage und getrennte JSONL-Protokolle erhalten. Instanzmodus,
  Einstellungen, Themen und KI-Parameter bleiben in ihren bisherigen YAML-Dateien.
  Mailinhalte und Modellausgaben weiterhin strikt validieren. Keine Geheimnisse
  protokollieren. Vollständige LLM-Inhalte bleiben ausdrücklich zuschaltbar.
- **Änderungsumfang.** Pro Schritt zuerst das beobachtbare Verhalten in Tests
  festhalten, dann Implementierung und Aufrufer gemeinsam umstellen. Jeden entdeckten
  Bug separat mit einem vorher fehlschlagenden Regressionstest beheben. Tests nutzen
  synthetische Daten und simulierte Dienste. Keine schwächeren Grenzwerte,
  neuen Coverage-Ausnahmen oder pauschalen Aktualisierungen von Referenzdateien.

Maßgeblich sind [Entwicklungsregeln](../AGENTS.md), [Spezifikation](../Mailhelp-Projektspezifikation.md),
[Architektur](Architektur.md), [Zustandsregeln](Zustandsregeln-3.6.md) und
[Entkopplung von Bedienung und Abruf](Entkopplung-Web-und-Abruf.md).
Die Aufteilung aus [9.1](Release-9.1.md) bleibt Grundlage.

## 3. Arbeitspakete in Umsetzungsreihenfolge

Alle Pfade zum Anwendungscode sind relativ zu `src/mailhelp/`. Die genannten
Tests sind Einstiegspunkte für die gezielte Prüfung. Die Gesamtprüfung folgt in Abschnitt 5.

### A – Ausgangsstand und Testabdeckung sichern

- [x] **A1 · Ersteinrichtung wieder prüfbar machen.** In `app/bootstrap.py`
  die Einrichtung von Notion mit `save_notion`, `notion_token` und der
  Registrierung von `NotionSite` in eine eigene Funktion auslagern. Den Zugriff
  auf `activation._client()` hinter einer zweckgebundenen Methode von
  `ProfileOAuthRuntime` kapseln. Profil, Version und Verbindung weiterhin zum
  Aufrufzeitpunkt lesen. Rückgabetupel und Reihenfolge der Registrierung erhalten.
  Den roten Längentest unverändert wiederholen. In `tests/web/test_initial_web.py`,
  `tests/web/test_customer_invitations_96.py` und `tests/profiles/test_oauth_wiring_90.py`
  die Einrichtung mit und ohne Kundenmodus, fehlende Anmeldung, geänderten Entwurf
  und Einlösung einer Einladung vor Abschluss der Einrichtung absichern.
- [x] **A2 · Alle ausgelieferten Anwendungsskripte messen.** `web/app.py`
  führt `oauth.js` und `demo-analytics.js`, die in `COVERED_SCRIPTS` in
  `ui_tests/conftest.py` fehlen. Die Dateien werden bereits in Tests angesprochen.
  Unbekannt ist die erreichte Blockabdeckung. Einen zunächst fehlschlagenden
  Mengenvergleich zwischen `STATIC_FILES`, `ROOT_FILES` (jeweils nur JavaScript),
  Paketdateien und Messung ergänzen. Fehlende Dateien dürfen durch den bisherigen
  Existenzfilter nicht still verschwinden. OAuth-Rückkehr und Fortsetzung sowie
  Zustimmung, Ablehnung, Widerruf und Mehrfachaufruf in den Browserszenarien prüfen.
  Externe Statistikaufrufe abfangen. Der vollständige Lauf muss auch bei einem
  nie geladenen Skript fehlschlagen.

### B – Mailabruf und Verarbeitung entkoppeln

Jede entfernte Beziehung im selben Schritt aus `test_layers.py` streichen.
Der Test prüft auch überflüssige Ausnahmen.

- [x] **B1 · Postfachaktivierung von Laufzeit und Prüfdienst lösen (13 → 11).**
  `mailbox/connection_activation.py` bezieht `ResultStatus` direkt aus
  `domain/review_types.py`. `review/results.py` exportiert ihn bereits von dort.
  Den IMAP-Kontextmanager `runtime/experience._reader` ins Postfachpaket ziehen
  und in `mailbox/mailbox_activation.py` und der Laufzeit gemeinsam nutzen.
  Mit `tests/web/test_mailbox_activation.py` und `tests/services/test_imap_oauth.py`
  prüfen, dass die Sitzung bei fehlendem Ordner, Fehler und Erfolg geschlossen wird.
- [x] **B2 · Gemeinsame Ergebnisse für IMAP und IServ (11 → 7).**
  `ProcessingOutcome` und `ProcessingResult` aus `processing/mail_pipeline.py`
  in ein unabhängiges Fachmodul ziehen. Bestehende Importpfade in der Verarbeitung
  bei Bedarf als Re-Export erhalten. `mailbox_run.py` erhält ein typisiertes
  Protokoll für die genutzten Funktionen, etwa `fingerprint_for` und
  `accepts_configuration`. `iserv.py`, `run_polling.py` und `run_resume.py`
  nutzen dieselben Ergebnistypen. Alle vier Importe von `processing.orchestrator`
  entfallen. Ergebnisidentität, `user_action_open`, `abandoned` und Kontozuordnung
  mit `tests/services/test_mailbox_run_queue.py` und `test_iserv_integration.py` prüfen.
- [x] **B3 · Wiederholungen und Fehlermeldungen entkoppeln (7 → 3).**
  Zuerst die gemeinsamen Wiederholungsregeln aus `processing/retry.py` in ein
  Fachmodul neben `domain/retry.py` verschieben. `run_resume.py` und Verarbeitung
  verwenden dieselbe Logik. Danach `mail_line` zu den bereits genutzten
  Kartenhelfern in `review/cards.py` legen. Beide Orchestrator-Module und Telegram
  beziehen die Funktion von dort. Den Link in `orchestrator_failures.py` über
  eine beim Zusammenbau übergebene Funktion erzeugen. Die Hostauswahl bleibt in
  `web/factory.py`. Versuche, Wartezeiten, Konfigurationswechsel und genau eine
  Abschlussmeldung mit und ohne Webzugang prüfen.
- [x] **B4 · Hilfeantworten unabhängig von der Oberfläche prüfen (3 → 2).**
  `HelpAnswer`, `answer_validator` und die dafür nötige Wiederholungsprüfung aus
  `helpdocs/__init__.py` in ein unabhängiges Modul verschieben. `processing/analysis.py`
  lädt dadurch für eine Antwortprüfung keine Websuche mehr. Quellen außerhalb
  des übergebenen Bestands, unbekannte Einstellungen und Wiederholungen bleiben
  unzulässig. Mit `tests/unit/test_settings_help_llm.py`, `test_helpdocs.py`
  und `test_help_roles.py` prüfen.

**Abnahme B.** `tests/services/test_missing_mail_95.py`, `test_retry.py` und
`test_orchestrator_flow.py` um einen Neustart zwischen Fehler und nächstem
Abruf ergänzen, soweit der Fall fehlt. Nur eine exakt nachgewiesene fehlende
UID in derselben Ordnergeneration darf übersprungen werden. Bei unklarem
Ergebnis bleibt der Prüfpunkt stehen. Fertige Verarbeitungsschritte und
bereits gezählte KI-Aufrufe werden nach Neustart nicht wiederholt.

### C – Befehlsannahme, Ausführung und Darstellung trennen

Dieser Abschnitt hat das höchste fachliche Risiko. Nach jedem Schritt die
untenstehende Fallmatrix ausführen. Erst danach den nächsten Schritt beginnen.

- [x] **C1 · Gemeinsame Befehlsdaten aus der Warteschlange lösen.**
  `review/incoming.py` importiert sieben Namen aus `review/inbox.py`. Die Inbox
  importiert im Gegenzug `IncomingCommands` und `requires_ack` innerhalb von
  Funktionen. Status, Eintragsmodell, Konfliktfehler und Serialisierung in ein
  gemeinsames Modul unter `review/` ziehen. Der Dateieingang behält Quittungen,
  Kapazitätsplätze und atomare Veröffentlichung. Die Inbox behält Reihenfolge,
  Ausführung und Aufbewahrung. Ausgelassene Formularfelder und explizit geleerte
  Felder müssen unterscheidbar bleiben. Beide verzögerten Importe entfallen.
- [x] **C2 · Telegram aus dem Prüfdienst herauslösen.** `ReviewService._decide`,
  `_relevance` und `_cancel` erzeugen heute Telegram-Objekte. Eine schmale
  Schnittstelle für diese drei Operationen in `review/` definieren. Ein Adapter
  in `telegram/` bildet die typisierten Befehle auf die bisherigen Entscheidungen
  und `TelegramCommands.cancel()` ab. Beim Zusammenbau in `app/` übergeben.
  Akteur, Offset, Dialogzeiger, Versionsprüfung und die späte Autorisierungsfunktion
  unverändert weiterreichen. Die Telegram-Kodierung bleibt beim Adapter.
  Ergebnis sind drei weniger verzögerte Importe und null Schichtausnahmen.
- [x] **C3 · Webaktionen aus der zentralen Seite lösen.** `MailhelpSite`
  umfasst 452 Zeilen und 24 Methoden. Formularübersetzung, `act`, `_stale`
  und Antworten zur Befehlsverfolgung in einen eigenen Handler unter `web/`
  verschieben. `site_registry.py` bleibt für Routen zuständig. `signed_in`
  schützt weiterhin jede betroffene Route vor der Formularverarbeitung.
  Statusseite und Anmeldeverfahren in diesem Schritt unverändert lassen.
  JSON- und HTML-Antworten, Weiterleitungen, Anker und Fehlermeldungen vergleichen.

| Fall im Test | Erwartetes Ergebnis | Einstieg in bestehende Tests |
| --- | --- | --- |
| Bearbeiten, speichern, alte Version bestätigen | Keine Anlage. Neue Aktion gegen veraltete Version erhält HTTP 409. | `tests/web/test_web_actions.py`, `tests/services/test_review_write_safety.py` |
| Fehlendes CSRF-Token, falsche Rolle, fremder Telegram-Akteur oder abgelaufene Sitzung nach Annahme | Jeder Fall endet ohne externen Schreibaufruf. Auch Sitzung zwischen Vorprüfung und Schreiben entziehen. | `tests/web/test_customer_mode.py`, `tests/telegram/test_telegram_confirmation.py`, `tests/services/test_access_confirmation.py` |
| Doppelklick vor und nach Ausführung, derselbe Schlüssel mit anderem Inhalt | Gleiche Anfrage behält dieselbe Befehls-ID und höchstens eine Wirkung. Inhaltlicher Konflikt bei `/aktion` ergibt HTTP 422. | `tests/services/test_incoming.py`, `tests/services/test_command_inbox.py` |
| Absturz nach Quittung, vor Veröffentlichung oder bei laufendem Befehl | Eingang rekonstruieren, bereits eingetretene Wirkung abgleichen, keine verlorene oder doppelte Aktion. | `tests/services/test_admission.py`, `tests/services/test_recovery_edges.py` |
| Anbieter nimmt die Anlage an, Antwort geht verloren, Neustart folgt | Vorhandenen Eintrag wiederfinden. Bei unklarer Suche kein neuer Schreibversuch. Nachlesen aus dauerhafter Quittung fortsetzen. | `tests/external/test_provider_safety_matrix.py`, `tests/external/test_verification_matrix.py`, `tests/services/test_write_verification_flow.py` |
| Abruf oder Speicher blockiert, während eine Webaktion eintrifft | Die Annahme bleibt unabhängig von der Verarbeitung. Bestehende Kapazitäts- und Zeitgrenzen einhalten. | `tests/services/test_load_admission.py` und die weiteren isolierten Lasttests in `devtools/check.py` |

### D – Kleine Schnittstellen und gemeinsame Kalenderabfrage

Für D1 bis D3 je Signatur die betroffenen Aufrufer, Testdoppel und
Unterbrechungstests zusammen umstellen. Den zugehörigen Eintrag aus
`PARAMETER_EXCEPTIONS` jeweils im selben Schritt entfernen. Keine untypisierten
Sammelobjekte oder variadischen Argumente zum Umgehen der Parametergrenze.

- [x] **D1 · Webübersicht und Hilfe.** In `web/review_pages.overview_page`
  die zusammengehörigen Anzeigeoptionen für Trefferzahl, Gruppen und Leerzustände
  bündeln. Bei `helpdocs/chat.HelpChat` die Sitzungs- und Rollenabfragen in einem
  typisierten Vertrag zusammenfassen. Die Rolle beim Ausführen eines Auftrags neu
  abfragen. Mit `tests/golden/test_frozen_output.py`, `tests/unit/test_help_chat.py`
  und `tests/web/test_customer_help.py` prüfen. Vier Ausnahmen verbleiben.
- [x] **D2 · Wiederholungen und IMAP-Verbindung.** Bei
  `telegram/revisions.ProposalRevisionProcessor` Versuche und Wartezeiten
  für Interpretation und Revision als zwei getrennte Richtlinien übergeben.
  Bei `mailbox/imap.ImapReader` technische Verbindungsoptionen bündeln.
  Zugangsdaten bleiben außerhalb druckbarer Optionsobjekte. TLS, OAuth,
  Abbruch und Freigabe des Token-Anbieters mit `tests/services/test_imap_oauth.py`,
  `tests/services/test_imap_status_errors.py` und `tests/telegram/test_revision_time_enrichment.py`
  prüfen. Zwei Ausnahmen verbleiben.
- [x] **D3 · Antwortentwürfe.** Im Konstruktor von `notifications/drafts.DraftService`
  den vorhandenen `DraftTarget` auch für das Standardziel nutzen. Für `_append`
  Mail-ID, Schlüssel und Prüfsumme gemeinsam übergeben. Die erneute Berechtigungs-
  oder Automatikprüfung sowie den Speicherzeitpunkt vor dem IMAP-Schreiben erhalten.
  Falsches Postfach, Sitzungsentzug, verlorene Antwort und Wiederaufnahme mit
  `tests/services/test_draft_recovery.py`, `test_auto_draft.py` und
  `tests/e2e/test_reply_drafts_end_to_end.py` prüfen. Keine Ausnahmen verbleiben.
- [x] **D4 · Kalenderabfrage vereinheitlichen.** `fetch_events_in_window` hat
  in `external/caldav.py` und `external/microsoft_calendar.py` denselben
  20-zeiligen Funktionskörper. Zeitumwandlung, Cachezugriff und Fehlerbehandlung
  an einer Stelle in `external/` bündeln. Abfrage der Kandidaten bleibt je Anbieter
  getrennt. Google hat eine eigene Rollenprüfung und Abfrage. Mit
  `tests/external/test_calendar_search.py` und `tests/services/test_calendar_duplicates.py`
  beide Anbieter parametrisiert vergleichen. Datum, Zeitzone, leeres Ergebnis,
  Cachetreffer und Fehler abdecken. `strict=True` muss frisch lesen und Lesefehler
  weitergeben, damit die Dublettenprüfung keine falsche Entwarnung gibt.

## 4. Weitere Befunde und bewusste Grenzen

Die folgenden Bereiche werden in der Abnahme mitgeprüft. Größere Umbauten
bleiben Folgearbeiten, damit sich eine Regression einem einzelnen Paket zuordnen lässt.

| Bereich | Befund und nächster sinnvoller Schritt |
| --- | --- |
| OAuth und zentraler Dienst | `app/oauth_profile_runtime.py` vereint 36 Methoden in `ProfileOAuthRuntime`. `MailboxOAuthRuntime` erbt davon. Vor einem Umbau die gemeinsamen Schritte für Start, Einlösung und Wiederaufnahme mit `tests/auth/test_staged_activation.py` und `tests/profiles/test_oauth_activation.py` absichern. Erst dann Profil- und Postfachinstallation trennen. Journal, Protokoll und Dienst `src/inboxstride_auth/` bleiben in 9.7 kompatibel. |
| Konfiguration, CLI und Start | `config/configuration.py` (734 Zeilen) enthält Feldrechte, Änderungen und Speicherung. Als nächsten Schritt die reinen Feldvergleiche und Kundenrechte mit Tests aus `tests/web/test_settings_merge.py` isolieren. In `cli.py` (593 Zeilen) wären die OAuth-Anmeldungen separat verschiebbar. Einstieg `mailhelp.cli:main`, Rückgabewerte und Neustart erhalten. |
| Fachmodelle, Vorschläge und Speicherung | `domain/proposal.py` und `persistence/storage.py` werden von 100 bzw. 97 anderen Modulen des Hauptpakets direkt importiert, einschließlich Typimporten. Änderungen hätten große Reichweite. Prüfen über `tests/unit/test_properties_state.py`, `tests/upgrade/` und die Schreibmatrix. Keine Schematrennung für 9.7. |
| KI, Lernen, Verbrauch und Protokolle | `llm/openrouter.py` verbindet Transport und Verbrauchsbuchung. Vor einer Trennung Aufrufzahl, Reservierung, Abrechnung und Reduktion der Logdaten bei Fehlern vergleichen. Bewertung, Promptregeln, Themen, Regellernen und Verbrauchsledger bleiben fachlich unverändert. `tests/evaluation/test_prompt_gate.py` und `tests/usage/` als Vergleich verwenden. |
| Berichte und Auswertungen | `activity/budget.py` begrenzt KI-Aufrufe auch nach Neustart. `reports/service.py` erzeugt PDFs ohne KI und prüft nach Konvertierung die Sitzung erneut. Getrennt erhalten. Später `ReportAuthorization._mac` durch eine öffentliche Funktion für Berichts-IDs ersetzen und gespeicherte IDs vergleichen. In `review/proposal_evaluation.py` lassen sich Absenderhinweise von der Statistik trennen. |
| Browser, Texte und Bedienung | `web/static/open-list.js` (606 Zeilen) verbindet Auswahl, Statusabfragen und Wischgesten. Erst nach A2 und C3 getrennt bearbeiten. Vorher mit `ui_tests/test_ui_swipe_tracking.py` verspätete Antworten und doppelte Gesten absichern. Deutsche und englische Ausgabe, Tastaturbedienung und Mobilansicht erhalten. |
| Werkzeuge, Betrieb und Websites | `devtools/trial_instance.py` (611 Zeilen) enthält Vorlagen und Lebenszyklus einer Testinstanz. Vorlagen bei einer späteren Trennung gegen `ops/server/` prüfen. `landing/build_site.py` und `landing/lead_service.py` separat testen. Die statische Projektseite `website/` hat einen eigenen Veröffentlichungsweg. Keine erzeugten Assets, Deployments, Hostpakete, Workflows oder Servervorlagen im Zuge dieses Plans ändern. |

## 5. Nachweise, Abnahme und Rückkehr

**Vor dem ersten Umbau** den Git-Stand und die Ausgabe von
`python -m devtools.code_metrics` festhalten. Das Werkzeug misst nur
`src/mailhelp/`. Die Strukturtests erfassen bei den Größenlimits zusätzlich
den Auth-Dienst und `devtools/`. Mit `python -m devtools.state_roundtrip <Testverzeichnis>`
einen festen synthetischen Bestand durchlaufen. Dateizahlen und Prüfsummen
vorher und nachher vergleichen. Für vom Werkzeug nicht erfasste Zustände
eigene Lade- und Neustarttests verwenden, insbesondere für Einladung,
PDF-Snapshot, OAuth-Aktivierung und Befehlsquittung.

**Je Arbeitspaket** die gezielten Fälle und Strukturtests ausführen.
Der erste Befehl reproduziert auf der Ausgangsbasis den Befund aus A1.
Für die vollständige lokale Abnahme mit Python 3.12 die folgenden Befehle
nacheinander ausführen. Python- und Browserprüfung dürfen sich zeitlich nicht überschneiden.

```text
python -m pytest tests/unit/test_limits.py tests/unit/test_layers.py -q --no-cov
python -m ruff check --statistics
python -m mypy
python -m devtools.check full --workers 12
python -m pytest ui_tests -n 6 --dist worksteal --no-cov
```

- [x] Nach B und C die verbliebenen verzögerten Importe nachzählen und
  `LATE_IMPORT_LIMIT` auf höchstens fünf senken. Erwartet bleiben die beiden
  Plattformsperren in `persistence/storage.py` sowie je eine Stelle in
  `app/composition_web.py`, `web/charts.py` und `web/settings_search.py`.
  Leere Ausnahmelisten dürfen keine neuen Verstöße zulassen.
- [x] Wheel und Quelldistribution bauen. 100 % Zeilen- und 100 % Branch-Abdeckung
  für den eigenen Python-Code durchsetzen, einschließlich `devtools`,
  `inboxstride_auth` und `landing`. Alle isolierten Lasttests bestehen.
  Vollständige JavaScript-Blockabdeckung für alle ausgelieferten Anwendungsskripte
  nachweisen. Jede fehlende Zeile, jeder fehlende Zweig und jeder fehlende
  JavaScript-Block muss die jeweilige Prüfung fehlschlagen lassen.
- [x] Unter Windows 11 und im Linux-Docker-Test die Start-, Abbruch- und
  Neustartfälle mit simulierten Diensten prüfen. In beiden Sprachen Einrichtung,
  Normalbetrieb, Kunden- und Betreiberrolle, Demo, Einladung und PDF-Download
  abnehmen. Für PDFs die Originalanhänge bytegenau vergleichen. Keine echten
  E-Mails, Kundeninstanzen oder Anbieterzugänge verwenden.
- [x] Messwerte, Testresultate, übersprungene Fälle und verbleibende Risiken im
  [Releasebericht](Release-9.7.md) dokumentieren. Architektur und Zustandsregeln mit
  ihren Testverweisen nachführen. Bei Verhaltensänderungen Spezifikation und
  Konfigurationsbeispiele aktualisieren. Bei jedem Commit in `main` oder `beta`
  die Patchversion in `pyproject.toml` und `src/mailhelp/__init__.py` erhöhen,
  `CHANGELOG.md` und `README.md` nachführen.

**Abbruch und Rückkehr.** Bei unerklärter Zustandsabweichung, verlorener
Quittung, zusätzlichem Schreibaufruf oder geänderter Berechtigung das betroffene
Paket anhalten und den Fall als Regression sichern. Auf den letzten geprüften
Code vor diesem Paket zurückgehen und denselben synthetischen Bestand erneut
prüfen. Neue Quittungen und laufende Vorgänge erhalten. Ein altes Datenverzeichnis
kann bereits ausgeführte Aktionen verschleiern. Vor einem weiteren Versuch
offene Schreibvorgänge über ihre vorhandenen Schlüssel abgleichen. Eine spätere
Serverübernahme folgt gesondert dem [Serverhandbuch](Serverhandbuch.md) und
dem [Betriebsnachweis](Betrieb.md).
