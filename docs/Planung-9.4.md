# Mailhelp 9.4 – Verständliche Fehlermeldungen an allen Fehlerstellen

**Stand:** 2. Dezember 2026. **Status:** B1–B8 in 9.4.0 umgesetzt und lokal geprüft (Abschnitt 7); offen sind die
vollständige Inventur (AP0, B9) und der Rest von AP6.
**Zielversion:** 9.4.
**Ausgangsbasis:** Repository 9.3.10; auf dem Server laufen Produktion, Demo, `kunde` und Anmeldedienst mit `9.3.8-42162fe`.
**Ziel:** Überall, wo Nutzer oder Betreiber einen Fehler sehen, steht eine konkrete Ursache und ein nächster Schritt.
Pauschalmeldungen ohne Ursache bleiben nur dort, wo Mailhelp die Ursache wirklich nicht kennt. Auch dann nennt
die Meldung, wo der Betreiber nachsehen kann. Geheimnisse, Mailinhalte und Rohtexte von Anbietern zeigt Mailhelp
weiterhin nie an.

## 1. Auslöser

Am 02.12.2026 wurde auf `kunde.inboxstride.de` das Video für die Google-Verifizierung aufgenommen:
Google Tasks gewählt, gespeichert, Google erneut verbunden und alle Scopes einschließlich Tasks erteilt.

Danach zeigte die Instanz nur `Activation failed` und `Activation incomplete. Sign in again or check the saved
state.` Im Anwendungslog stand nur `activation_transition` mit `error_code: activation_failed`, ohne weitere Angaben.

Die Ursache ließ sich erst mit einer eigenen Lesediagnose im Container finden:
- Das Token trug den Tasks-Scope, und der Anmeldedienst gab es für den Zweck `google_tasks` heraus.
- Der Abruf der Aufgabenlisten (`tasks.googleapis.com/tasks/v1/users/@me/lists`) scheiterte mit
  `403 accessNotConfigured`: Die Google Tasks API war im Cloud-Projekt nicht aktiviert.

Diese Ursache war präzise bekannt und hätte direkt angezeigt werden können. Für den Betreiber zum Beispiel so:
`Google Tasks API ist im Google-Cloud-Projekt nicht aktiviert – in der Cloud Console aktivieren und erneut verbinden.`
Für den Kunden sinngemäß: `Google Tasks ist beim Betreiber noch nicht freigeschaltet.`

## 2. Befunde aus der ersten Durchsicht (02.12.2026)

| Nr. | Stelle | Befund |
| --- | --- | --- |
| B1 | `runtime/oauth_activation.py`, `advance` | Jede Ausnahme in `prepare`, `persist`, `install` oder `finalize` wird zu `activation_failed`. Absichtlich gelangt kein Anbietertext in Journal und Log, dabei geht aber auch der Typ verloren: HTTP-Status, Google-Fehlergrund (`accessNotConfigured`, `insufficientPermissions`), Verweigerung durch den Anmeldedienst (`missing_scopes`, `reconnect_required`) und geänderte Konfiguration sehen gleich aus. |
| B2 | `web/oauth_activation_common.py`, `activation_title`, und die Seiten in `i18n/en_catalog/oauth.py` | Die Seite kennt nur „fehlgeschlagen“ und hat keinen Platz für Ursache und nächsten Schritt. |
| B3 | `external/hosted_oauth.py` (`Refused.code`) | Die Codes des Anmeldedienstes (`missing_scopes`, `reconnect_required`, `client_refused`, `temporarily_unavailable`, `unsupported_scope`, `wrong_purpose`, `unknown_connection`, `connection_changed`) werden in der Instanz nirgends in Texte übersetzt. Ausnahme ist `disconnected` (9.3.7). |
| B4 | `web/initial_pages.py`, `check_box` (Zeile 151) | `message.cause` und `message.steps` aus `runtime/setup_messages.py` werden ohne Übersetzung ausgegeben. In der englischen Ersteinrichtung erschien deshalb `Für ein Ziel fehlen Zugangsdaten. (IMAP_PASSWORD)` auf Deutsch. Das ist ein Fehler und braucht einen Regressionstest. |
| B5 | Ersteinrichtung, Schritt 3 (Prüfen) | Die Prüfung der Ziele meldet ein fehlendes `IMAP_PASSWORD`, also ein Geheimnis aus Schritt 2, als `Für ein Ziel fehlen Zugangsdaten.` Meldung und Schritt passen nicht zusammen; der Nutzer sucht das Feld auf der falschen Seite. |
| B6 | `runtime/setup_messages.py`, `classify` | HTTP 403 wird pauschal zu `target.permission`. `accessNotConfigured` (API nicht aktiviert), `insufficientPermissions` (Scope fehlt) und `rateLimitExceeded` lassen sich so nicht unterscheiden. |
| B7 | `app/access_checks.py`, `support/connection_health.py` | `access_check_failed` wird nur für Anmeldefehler und IServ genauer eingeordnet. In der Produktion steht deshalb ein dauerhaftes `unavailable`/`access_check_failed` ohne verständliche Ursache auf der Statusseite. |
| B8 | `mailbox/run_polling.py`, `mailbox/run_resume.py` | `mail_failed` protokolliert `error=str(exc)`. Prüfen, ob dabei Anbieter- oder Mailtext ins Log gelangen kann. Die Anzeige auf der Statusseite ist bisher nicht nach Ursache getrennt (Beispiel: eine Mail im Ordner `Entwurf` in der Produktion). |
| B9 | Allgemein | In `src/mailhelp` gibt es 130 `except Exception`, davon 30 in `web/`. Einige sind beabsichtigte Grenzen ohne Inhalte, andere verdecken typisierbare Ursachen. Eine vollständige Liste fehlt. |

## 3. Grundsätze

1. **Codes statt Texte.** An der Fehlerstelle wird ein typisierter, inhaltsfreier Code bestimmt (z. B.
   `google.api_disabled`, `auth.missing_scope`). Nur der Code und erlaubte strukturierte Angaben (HTTP-Status,
   Fehlergrund des Anbieters aus einer festen Liste, betroffener Dienst oder Schritt) kommen in Journal und Log.
   Anbietertexte, Tokens und Mailinhalte nie.
2. **Ursache und nächster Schritt.** Zu jedem Code gibt es einen Katalogeintrag mit Ursache, Handlung und
   Zielgruppe, auf Deutsch und Englisch. Die Struktur folgt `runtime/setup_messages.py` (`Message(cause, steps)`).
3. **Kunde oder Betreiber.** Im Kundenmodus sieht der Kunde, dass etwas beim Betreiber fehlt und ob er selbst
   etwas tun kann. Die Betreiberansicht und `mailhelp --check-instance` nennen die technische Ursache und den Ort
   der Behebung (Cloud Console, `operator.env`, Anmeldedienst).
4. **Unbekannte Ursache.** Bleibt die Ursache unbekannt, nennt die Meldung den Zeitpunkt und den Ort der
   Protokollzeile, ohne Inhalte. Eine Sackgasse ohne Hinweis gibt es nicht mehr.
5. **Keine Schwächung der Sicherheit.** Bestehende Grenzen bleiben: keine Exception-Texte im Browser, keine
   Geheimnisse und keine Rohantworten in Logs.

## 4. Arbeitspakete

| AP | Inhalt |
| --- | --- |
| AP0 | **Vollständige Inventur.** Alle Fehlerstellen mit Anzeige erfassen: Weboberfläche inklusive JS-Meldungen (`push.js`, `dialogs.js` u. a.), Telegram, Statusseite und Verbindungsgesundheit, Ersteinrichtung, OAuth-Aktivierung (Instanz und Anmeldedienst), Schreiber für Kalender und Aufgaben, Mailverarbeitung, Hilfechat, Lernmodus, CLI (`--check`, `--check-instance`, `--pair`), Landing- und Deploywerkzeuge. Je Stelle festhalten: Code vorhanden ja/nein, Text DE/EN, Zielgruppe, nächster Schritt. Alle `except Exception` (B9) einordnen. Ergebnis als Tabelle in diesem Dokument. |
| AP1 | **OAuth-Aktivierung (B1, B2).** `ActivationOperation.error` um typisierte Codes erweitern, zum Beispiel `google.api_disabled`, `google.scope_missing`, `target.permission`, `target.not_found`, `auth.reconnect_required`, `auth.missing_scopes`, `auth.unavailable`, `config.changed`, `network`, `timeout`. Die Einordnung übernimmt eine reine Funktion über Ausnahmetyp, HTTP-Status und den Google-Fehlergrund aus einer festen Erlaubnisliste. Die Aktivierungsseite zeigt Ursache, Handlung und `Erneut versuchen`, sofern ein erneuter Versuch sinnvoll ist. Das Journal bleibt abwärtskompatibel; alte Einträge mit `activation_failed` werden weiter angezeigt. |
| AP2 | **Codes des Anmeldedienstes (B3).** Für jede `Refused`-Begründung einen Katalogeintrag. Bei `missing_scopes` den fehlenden Zweck nennen (z. B. Google Tasks). Dazu einen Test, der jeden Code aus `inboxstride_auth` gegen den Katalog der Instanz prüft. |
| AP3 | **Ersteinrichtung (B4, B5, B6).** Ursachen und Schritte über `tr()` ausgeben; Regressionstest für die englische Oberfläche. Die Prüfung von Schritt 3 meldet Geheimnisse aus anderen Schritten als `Schritt 2 (Postfach) unvollständig` mit Link statt als fehlende Zugangsdaten eines Ziels. `classify` wertet den Google-Fehlergrund aus. |
| AP4 | **Statusseite und `--check-instance` (B7).** `access_check_failed` nach Ursache einordnen (Anmeldung, Berechtigung, API nicht aktiviert, Netzwerk, Ziel nicht gefunden, fehlende Verbindung) und je Ursache eine Handlung zeigen. Betreiberansicht mit Ort der Behebung. |
| AP5 | **Mailverarbeitung (B8).** Prüfen, ob `mail_failed` Inhalte protokollieren kann, und falls ja auf Code und Typ umstellen. Die Statusseite gruppiert fehlgeschlagene Mails nach Code und verweist auf den vorhandenen Fehlerbericht aus 7.3 (`review/error_reporting.py`). |
| AP6 | **Schreiber, Telegram, übrige Oberfläche.** Fehlgeschlagene Anlagen in Kalender und Aufgabendiensten, Telegram-Antworten und JS-Meldungen nach der Inventur aus AP0 nachziehen. Jeder Text, den Nutzer sehen, geht über den Katalog und ist übersetzt. |
| AP7 | **Absicherung.** Ein Inventurtest prüft, dass jeder Fehlercode einen DE- und einen EN-Eintrag mit Ursache und Handlung hat. Ein weiterer Test stellt sicher, dass die Seiten keine Exception- oder Anbietertexte ausgeben. Spezifikation, `docs/Fehlerbehebung.md` (DE/EN), Hilfeindex, README und CHANGELOG aktualisieren. |

## 5. Abnahme

- Der Fall aus Abschnitt 1, mit einer simulierten 403-Antwort `accessNotConfigured` von Google Tasks, zeigt in der
  Instanz eine Meldung, die die nicht aktivierte Google Tasks API nennt. Die Konfiguration bleibt unverändert.
  Die Betreiberansicht nennt die Cloud Console.
- Die englische Ersteinrichtung enthält keinen deutschen Fehlertext mehr (Regressionstest zu B4).
- Jeder Code aus AP1 und AP2 ist mit Erfolgs-, Fehler-, Wiederholungs- und Neustartfall getestet. Abdeckung weiter
  100 % Zeilen und Branches.
- Kein Log, Journal oder Browser enthält Tokens, Anbietertexte oder Mailinhalte (bestehende Tests plus neue Fälle).

## 6. Offene Entscheidungen

- Wie viel technische Ursache sieht ein Kunde im Kundenmodus? Vorschlag: Ursache in Alltagssprache und der Hinweis
  `Der Betreiber muss das beheben`, die technische Bezeichnung nur in der Betreiberansicht.
- Soll eine Aktivierung bei vorübergehenden Ursachen (`network`, `timeout`, `auth.unavailable`) selbstständig neu
  versucht werden, oder nur nach Klick?

Festlegung zu Abschnitt 6 (02.12.2026, Vorschlag übernommen): Kunden sehen Ursache und Schritte in Alltagssprache
und den Hinweis, den Betreiber zu informieren; Betreiberhinweise und Code nur in der Betreiberansicht und auf selbst
betriebenen Instanzen. Eine fehlgeschlagene Aktivierung wird nicht selbstständig neu versucht; `Sicher fortsetzen`
bleibt der ausdrückliche Weg.

## 7. Umsetzungsstand 9.4.0

| Befund | Umsetzung | Tests |
| --- | --- | --- |
| B1, B2 | `runtime/failure_reasons.py`: `activation_reason` ordnet jede Ausnahme einer Ursache zu (Google-Fehlergrund aus fester Liste, Host der Anfrage, HTTP-Status, Typen des Anmeldedienstes); Katalog `REASONS` mit Ursache, Schritten und Betreiberhinweis, DE/EN. Ablage in `oauth-activation-reasons` neben dem unveränderten Journal (Rückkehr auf 9.3 bleibt möglich); `activation_transition` protokolliert `reason`. Die drei Anmeldeseiten zeigen `failure_notice`. | `tests/web/test_activation_failure_reasons_94.py` (Regression kunde: 403 `accessNotConfigured` → `api_disabled.google_tasks`, Konfiguration unverändert, keine Anbietertexte), `tests/unit/test_failure_reasons_94.py` |
| B3 | Codes des Anmeldedienstes (`missing_scopes`, `reconnect_required`, `disconnected`, `temporarily_unavailable`, `client_refused`, `unsupported_scope`, übrige) sind Ursachen zugeordnet. | wie oben |
| B4 | Ersteinrichtung: 93 Meldungstexte übersetzt, `check_box` übersetzt Ursache, Schritte und Feldnamen. Fehlgeschlagene Mails: Fehlerbezeichnungen, Stufen, Empfehlungen, Wiederholungstexte und die Zeile der Mailliste übersetzt (Mailseite, Statusseite, Aufrufseite, Diagramm). | `tests/unit/test_error_texts_english_94.py` (Regression) |
| B5 | Fehlendes Postfach-Passwort meldet `imap.secret_missing` (Schritt Postfach) statt fehlender Zugangsdaten eines Ziels. | `tests/notifications/test_setup_checks.py` (Regression) |
| B6 | `classify` und die Zielprüfung unterscheiden `target.tasks_api_disabled` von `target.api_disabled` (Calendar). | `tests/unit/test_failure_reasons_94.py`, Einrichtungsprüfung |
| B7 | Zugangsprüfung beim Start protokolliert `cause`; die Statusseite nennt sie beim Konto. Ein angemeldeter Zugang ohne gewähltes Ziel (`TargetPending`) meldet sich unter seinem Dienst statt als `unavailable` – das war die dauerhafte Meldung der Produktion. | `tests/services/test_access_confirmation.py` (Regression), `tests/web/test_status_accounts.py` |
| B8 | `mail_failed` protokolliert nur den Fehlertyp. | `tests/services/test_mailbox_checkpoints.py` (Regression) |
| B9, AP0, AP6 (Rest) | Offen: vollständige Inventur der 130 `except Exception`, Telegram-Antworten, JS-Meldungen und Schreiberfehler je Anbieter. | – |
