# Mailhelp 9.5 – Mailabruf nach verschwundenen Nachrichten fortsetzen

**Stand:** 3. Dezember 2026. **Status:** Umgesetzt, vollständig lokal geprüft und produktiv bestätigt.
**Zielversion:** 9.5.
**Ausgangsbasis:** Produktion 9.4.0 (`32182ca`), lokal 9.4.1 mit bereits vorhandenen Änderungen.
**Ziel:** Eine nach der Entdeckung gelöschte oder verschobene Nachricht blockiert weder die
Warteschlange noch andere Postfächer. Nur nachgewiesen nicht mehr vorhandene Nachrichten dürfen
automatisch übersprungen werden. Unklare Abruffehler bleiben sicher unterscheidbar.

## 1. Nachgewiesener Fehler

Die lesende Produktionsdiagnose am 03.12.2026 nach dem Deployment von 9.4.0 ergab:

- Ein seit 30.11.2026 gespeicherter Eintrag im Ordner „Entwurf“ bleibt auf `processing`.
- Eine schreibfreie Auswahl des Ordners gelingt. `UID SEARCH UID <betroffene UID>` liefert
  `OK` mit leerer Trefferliste; die Nachricht ist unter dieser Identität nicht mehr vorhanden.
- Der Abruf derselben UID über `fetch_uid` scheitert in `_fetched_mail` mit `RuntimeError`.
- Nach dem Neustart um 05:56 UTC tritt um 05:57:37 UTC erneut `orchestrator mail_failed` auf.
  Telegram und IServ arbeiten danach weiter; der IMAP-Verarbeitungsweg bleibt gesperrt.
- Die Warteschlange enthält einen offenen Eintrag im ersten Postfach; die beiden anderen
  gespeicherten Postfachwarteschlangen sind leer.

Ob die Nachricht ursprünglich gelöscht oder verschoben wurde, lässt sich daraus nicht bestimmen.
Nachgewiesen sind ihre fehlende UID und die daraus entstehende Blockade. Die Diagnose änderte
weder Serverkonfiguration noch Verarbeitungszustand und löste keine externen Schreibaktionen aus.

## 2. Ursache im Code

| Stelle | Verhalten und Auswirkung |
| --- | --- |
| `src/mailhelp/mailbox/imap.py`, `ImapReader._fetch_uid` | Prüft Ordner und UIDVALIDITY, ruft anschließend `UID FETCH ... (BODY.PEEK[] INTERNALDATE)` ab. Ein erfolgreich beantworteter Abruf ohne Nachricht wird nicht als eigener fachlicher Fall erkannt. |
| `src/mailhelp/mailbox/imap.py`, `_fetched_mail` | Eine Antwort ohne verwertbares Nachrichtentupel wird zu einem allgemeinen `RuntimeError`. Fehlende Nachricht und unbrauchbare Anbieterantwort sind damit nicht unterscheidbar. |
| `src/mailhelp/mailbox/run_resume.py`, `_process_queued` | Jede Ausnahme außer `TimeoutError` setzt `_mail_processing_halted = True`, lässt den Eintrag auf `processing` und beendet die gesamte Batch-Verarbeitung. |
| `src/mailhelp/mailbox/run_polling.py`, `poll` | Die Sperre verhindert weitere Queue-Verarbeitung und Entdeckung. Sie gilt für den gesamten Dienst und wird erst beim Prozessneustart zurückgesetzt. |
| `src/mailhelp/mailbox/run_resume.py`, `_unfinished_run` | Nach einem Neustart wird der unveränderte `processing`-Eintrag wieder aufgenommen und löst dieselbe Sperre erneut aus. |
| `src/mailhelp/mailbox/run_polling.py`, `poll_global` | Solange eine offene Warteschlange besteht, wird keine neue globale Warteschlange aufgebaut. Damit wirkt die Blockade auch auf andere Postfächer. |
| `tests/services/test_mailbox_run_queue.py`, `test_exhausted_uid_halts_queue_and_restart_retries_same_item` | Sichert das Anhalten und erneute Versuchen für allgemeine Abruffehler ausdrücklich ab. Es fehlt ein eigener Fall für eine nachweislich verschwundene Nachricht. |

9.4 verbessert die Geheimnisfreiheit der Fehlermeldung, ändert diese Ablaufsteuerung aber nicht.
Ein Neustart allein behebt den Fehler deshalb nicht.

## 3. Verbindliches Zielverhalten

1. Eine Nachricht wird über die vollständige Identität aus Konto, Ordner, UIDVALIDITY und UID
   behandelt. Gleiche UID in einem anderen Ordner oder einer anderen Generation ist eine andere Nachricht.
2. Der Adapter meldet eine typisierte Ausnahme, beispielsweise `MessageNotFound`, nur nach einer
   erfolgreichen Prüfung, dass genau diese UID in der erwarteten Generation nicht mehr existiert.
3. Ein leerer oder strukturell unbrauchbarer FETCH allein reicht nicht aus. Eine exakte UID-Suche
   muss erfolgreich sein und keine Treffer liefern; die UIDVALIDITY muss zur gespeicherten Identität
   passen. Ungültige SEARCH-Antworten dürfen nicht als leere Trefferliste gelten.
4. Bei positiver Existenzprüfung, `NO`/`BAD`, Verbindungsfehler, Timeout, fehlenden Rechten oder
   unklarer Antwort bleibt ein normaler Abruffehler bestehen. Die bestehende Schutzsperre wird
   für diese Fälle nicht pauschal entfernt. Ein Generationswechsel nutzt einen getrennten sicheren
   Behandlungspfad und darf keinen Abschluss in der neuen Generation erzeugen.
5. Ein bestätigter fehlender Queue-Eintrag erhält dauerhaft `status: skipped`,
   `analysis_terminal: skipped`, `user_action_open: false`; Zähler werden neu berechnet.
   Dafür wird kein erfolgreicher Analysezustand erfunden und keine externe Aktion ausgelöst.
6. Anschließend verarbeitet der Dienst die restliche Warteschlange weiter. Ein späterer Poll
   entdeckt neue Nachrichten auch in den anderen Postfächern.
7. Wiederholung und Neustart sind idempotent: Ein terminaler Eintrag wird weder erneut analysiert
   noch mehrfach gezählt. Der alte Produktionszustand wird durch den regulären neuen Code aufgelöst.
8. Bereits gespeicherte Mailanalysen und offene Benutzeraktionen dürfen durch die neue Behandlung
   nicht verloren gehen. Insbesondere darf `resume_pending` eine fehlende Originalmail nicht mit
   einer erfolgreich ausgeführten Kalender- oder Aufgabenaktion gleichsetzen.

## 4. Arbeitspakete

| AP | Umsetzung | Ergebnis / Nachweis |
| --- | --- | --- |
| AP1 | Regression zuerst: Mit synthetischen Konten und einem gespeicherten `processing`-Eintrag den Produktionsablauf nachstellen. Erste Mail existiert nicht mehr, nächste Mail und ein zweites Konto sind abrufbar. | Der Test scheitert vor dem Fix, weil die globale Sperre gesetzt wird und Folgeabrufe ausbleiben. Fehlerausgabe des unveränderten Codes festhalten. |
| AP2 | In `mailbox/imap.py` eine inhaltsfreie typisierte Ausnahme und eine eng begrenzte Existenzprüfung ergänzen. FETCH-Auswertung und Existenzprüfung trennen; UIDVALIDITY bei der Verifikation erneut absichern. Nur erfolgreiche, validierte Abwesenheit als `MessageNotFound` einordnen. | Adaptertests für Abwesenheit, vorhandene Mail, defekte Antworten, Providerfehler und Generationswechsel. Keine Auswertung anhand beliebiger Exception-Texte. |
| AP3 | In `_process_queued` die neue Ausnahme vor dem allgemeinen Handler behandeln. Terminalen Skip samt Zählern dauerhaft speichern und dann fortsetzen. Gemeinsamen Abschlusshelfer verwenden, soweit dies Inkonsistenzen verhindert. | Kein globaler Halt für bestätigte Abwesenheit; bisherige Schutztests für allgemeine Fehler bleiben wirksam. |
| AP4 | Checkpoints und Wiederanlauf absichern. Terminalen Queue-Zustand vor einer optionalen Checkpoint-Fortschreibung speichern. Nur die einzelne UID in der passenden Generation abschließen, keine Lücken oder fremden Generationen überspringen. Wiederanlauf zwischen den beiden Speicherschritten prüfen. | Absturz-/Neustarttests beweisen Konsistenz und verhindern verlorene Folgemails. Prüfen, ob ein Checkpoint für verschwundene UIDs überhaupt nötig ist; Entscheidung vor Implementierung in der Spezifikation festhalten. |
| AP5 | Alle weiteren `fetch_uid`-Aufrufer, besonders `resume_pending`, inventarisieren. Fehlende Originalmail dort als eigene, nicht blind wiederholbare Abrufursache behandeln und bestehende Analysen, Vorschläge und offene Aktionen erhalten. | Regression für vorhandenen MailState, offene Nutzeraktion und wiederholten Wiederanlauf; keine neue Aktion und keine erneute Freigabeannahme. |
| AP6 | Diagnose und Anzeige ergänzen: inhaltsfreies Ereignis mit Kontoidentität, Ordner, UID, Generation und festem Grund `message_not_found`. Run-Zusammenfassung zeigt „übersprungen“ statt dauerhaft „in Bearbeitung“; verständlicher Text DE/EN. | Log-/Anzeigeprüfungen; keine Mailinhalte, Zugangsdaten, Rohantworten oder Exception-Texte. Bestehende Modelle unterstützen `skipped`; zusätzliche Grundablage nur mit geprüfter Abwärtskompatibilität. |
| AP7 | Spezifikation der Queue, Fehlerbehebung DE/EN, README, CHANGELOG und Hilfeindex aktualisieren. Keine neue Konfigurationsoption erforderlich; falls doch nötig, passende Beispiele ergänzen. | Dokumentiertes Zielverhalten und geprüfter Hilfeindex. Versionsänderung erst im Rahmen der Umsetzung bzw. des Release-Commits nach den Repositoryregeln. |
| AP8 | Vollprüfung und anschließend gesondert autorisierte Auslieferung von 9.5 einschließlich Betriebsnachweis und Wiederherstellungskontrolle. | Abschnitt 6 und 7 vollständig erfüllt. |

## 5. Erforderliche Testfälle

Automatisierte Tests verwenden ausschließlich simulierte Dienste und synthetische Daten.
Adaptertests müssen realistische IMAP-Antwortformen prüfen; ein Fake, das lediglich die neue
Ausnahme auslöst, reicht als Nachweis der korrekten Erkennung nicht aus.

- Erfolgreicher unveränderter BODY.PEEK-Abruf setzt kein `\\Seen`.
- Nachricht verschwindet zwischen Entdeckung und FETCH: erfolgreicher leerer FETCH, exakte
  erfolgreiche Suche ohne Treffer, passende Generation; typisierte Abwesenheit und terminaler Skip.
- Verschiebung: Alte Ordneridentität wird abgeschlossen; eine am Ziel neu entdeckte Identität
  durchläuft die vorhandene Duplikatprüfung und löst keine doppelten Aktionen aus.
- FETCH ohne Nachricht, aber UID bei Nachprüfung vorhanden: kein Skip.
- FETCH/SEARCH mit `NO`, `BAD`, ungültiger Struktur, unerwarteten Treffern, Timeout oder
  Verbindungsabbruch: kein falscher Abwesenheitsnachweis, kein Datenverlust.
- UIDVALIDITY wechselt vor oder während der Nachprüfung: kein Abschluss einer UID der neuen Generation.
- Fehlende erste, mittlere und letzte Nachricht; mehrere fehlende Nachrichten; Batch-Budget
  und Stoppsignal; Folgemails bleiben erreichbar und Zähler stimmen.
- Wiederholter Poll, Neustart mit altem `processing`-Zustand und Neustart nach gespeichertem Skip.
- Simulierte Speicherfehler vor terminaler Speicherung und zwischen Queue- und Checkpoint-Speicherung;
  Wiederaufnahme darf keine tatsächlich vorhandene Mail verlieren.
- Nach Abschluss der alten Queue wird die nächste Entdeckung über mehrere Postfächer ausgeführt.
- Allgemeine Abruffehler behalten ihre Schutzwirkung, einschließlich des bestehenden Tests
  `test_exhausted_uid_halts_queue_and_restart_retries_same_item`.
- `resume_pending` erhält vorhandene Analyse-/Vorschlagsdaten und offene Autorisierungen.
- Run-Zusammenfassung und relevante Webanzeige zählen Skip korrekt, DE/EN, ohne Geheimnisse.
- Kalender-/Aufgabenaktionen benötigen weiterhin die ausdrückliche versionsbezogene Bestätigung;
  Sitzung, CSRF, Versionsprüfung und Idempotenz bleiben wirksam. Der neue Skip-Pfad ruft keine Schreiber auf.

## 6. Prüfung und Abnahme

1. Produktionsregression vor dem Fix rot, nach dem Fix grün nachweisen.
2. Betroffene Adapter-, Queue-, Wiederaufnahme-, Status- und Autorisierungstests gezielt ausführen.
3. Vollständige Python-Prüfung: `python -m devtools.check full --workers 12`.
   Verbindlich 100 % Zeilen- und 100 % Branch-Abdeckung des eigenen Anwendungscodes;
   Unterschreitung muss scheitern, keine zusätzlichen Coverage-Ausschlüsse.
4. Erst danach Browsersuite: `python -m pytest ui_tests -n 6 --dist worksteal --no-cov`.
   Python- und Browserprüfung niemals gleichzeitig ausführen.
5. Abgenommen ist die Änderung, wenn der synthetisch reproduzierte Altzustand ohne manuelles
   Löschen von Queue-Dateien aufgelöst wird, Folgemails und andere Konten wieder bearbeitet werden,
   allgemeine Fehler weiterhin geschützt bleiben und Neustarts keine Doppelaktionen erzeugen.

## 7. Geplante Auslieferung und Produktionskontrolle

Umsetzung, Commit, Push und Deployment wurden am 03.12.2026 ausdrücklich beauftragt.

- Vor einer gesondert beauftragten Auslieferung: konsistente Sicherung von Zustand und Konfiguration
  bei gestopptem Dienst, aktuelles Image und Rückkehrdateien erfassen. Keine produktive Queue manuell löschen.
- Beim Deployment gemäß AGENTS.md Hostpakete mit `apt-get update && apt-get upgrade -y` aktualisieren,
  nginx-Binary und `/var/run/reboot-required` prüfen, Landingrelease mit
  `python -m devtools.landing_release compare` abgleichen und bei Abweichung veröffentlichen.
- 9.5 starten und Version sowie Gesundheit prüfen. Der gespeicherte Alt-Eintrag soll über den regulären
  Wiederanlauf als bestätigt fehlend abgeschlossen werden; anschließend mindestens einen vollständigen
  neuen Abrufzyklus aller aktivierten Postfächer beobachten. Nur tatsächlich vorhandene neue Mails
  erlauben die Aussage, dass auch neue Inhalte erfolgreich verarbeitet wurden.
- Kontrollieren: keine erneute globale Blockade, Run-Zähler korrekt, keine Doppelaktionen, keine
  fehlenden Freigabeprüfungen. Die separat bekannte fehlende Kalenderzielauswahl ist kein IMAP-Fehler.
- Erst nach Erfolg `docs/Serverhandbuch.md`, `docs/Betrieb.md` und betroffene Vorlagen mit Datum,
  Versionen, Schritten, Ergebnissen und Rückkehrverfahren aktualisieren; geheimnisfreie Kopie unter
  `/opt/mailhelp/server-docs` synchronisieren und prüfen. Commit/Push nur auf konkrete Anweisung;
  ohne diese keine erfolgreiche Git-Sicherung behaupten.
- Rückkehr: Dienst stoppen, gesicherte Compose-/Image-Konfiguration wiederherstellen. Vor Rückkehr
  auf 9.4 Zustandskompatibilität prüfen; neue persistierte Felder gegebenenfalls nur mit getesteter
  Migration zurücknehmen. Eine Rückkehr kann die ursprüngliche Blockade wiederherstellen und gilt
  deshalb nicht als Fehlerbehebung. Nach bereits verarbeiteten Folgemails niemals unbesehen den gesamten
  alten Zustand zurückspielen, da sonst Doppelaktionen möglich wären.

## 8. Umsetzung und Prüfstand

- AP1–AP7 umgesetzt: `MessageNotFound` mit exakter SEARCH-Prüfung zwischen zwei erneuten
  Generationstests; dauerhafter Queue-Skip ohne Checkpoint-Schreibzugriff; eigener nicht wiederholbarer
  Fehlercode für gespeicherte Analysen, DE/EN-Texte und aktualisierte Spezifikation/Fehlerhilfe.
- Die beiden ursprünglichen Regressionstests wurden vor dem Fix ausgeführt und schlugen mit
  allgemeinem `RuntimeError` bzw. unverändertem `processing`/`queued` fehl. Nach dem Fix bestehen sie.
- Der erste vollständige Lauf erreichte 100 % Zeilen- und Branch-Abdeckung (46.461 Zeilen, 12.998
  Branches), hatte aber drei Fehler: fehlender Schema-Snapshot, Funktionslänge `resume_pending`
  und eine Reihenfolgeannahme im nebenläufigen HTTP-Logtest. Snapshot und synthetischer 9.5-Zustand
  wurden ergänzt, die Abbruchbehandlung fachlich ausgelagert, der Logtest synchronisiert.
  Die abschließende Vollprüfung mit zwölf Workern besteht: 7.207 Tests bestanden, ein Test
  übersprungen; 46.463 Zeilen und 12.998 Branches vollständig abgedeckt (0 fehlende Zeilen,
  0 partielle Branches). Danach bestehen alle fünf separat ausgeführten Lasttests.
  Ruff und Mypy für die geänderten Abrufmodule bestehen ebenfalls.
- Browsersuite mit sechs Workern: 1.036 Tests bestanden, 234 gemäß Ansichts-/Testparameterisierung
  übersprungen; 100 % der JavaScript-Blöcke in allen zehn geprüften Skripten abgedeckt.
- Schemaentscheidung: Alte MailStates bleiben gültig; eine Vorwärtsmigration ist nicht nötig.
  Neue MailStates können `error.code: message_not_found` enthalten. 9.4 kann diesen neuen Enumwert
  nicht lesen. Vor einer Rückkehr daher den angehaltenen Zustand auf solche Einträge prüfen und
  bei Treffern **keinen automatischen Wechsel auf 9.4** ausführen. Eine gezielte getestete
  Rückmigration oder ein kompatibles Reparaturimage ist dann erforderlich. Queue-Skips nutzen
  ausschließlich schon vorher vorhandene Felder und Werte.

Inventur der weiteren `fetch_uid`-Aufrufer (AP5):

| Aufrufer | Wirkung bei verschwundener Originalmail |
| --- | --- |
| `run_resume.resume_pending` | Neu: Daten und offene Vorschläge bleiben erhalten; automatischer Wiederholungsstand wird dauerhaft aufgegeben. |
| `processing/reanalysis.py` | Bestehende begrenzte Job-Wiederholung und anschließender Fehlerabschluss; keine globale Abrufsperre. |
| `activity/runner.py` | Bestehende Behandlung als Abruffehler des Berichts; keine Änderung an der Mailwarteschlange. |
| `llm/decision_test.py` | Bestehender isolierter Fehlerfall pro Kandidat. |
| `llm/learning.py` und `runtime/learning_worker.py` | Bestehende Fehlergrenze bzw. pausierter Lernlauf; keine globale Abrufsperre. |

AP8: Commit `ddaf5a12` gepusht, Produktion/Demo/`kunde` auf `9.5.0-ddaf5a1` ausgerollt und geprüft.
Der alte Queue-Eintrag wurde am 03.12.2026 um 07:31:09 UTC als `message_not_found` übersprungen.
Im nächsten Zyklus wurden 53 Ordner über alle drei Postfächer entdeckt, 25 Folgemails aufgenommen
und mindestens 20 davon erfolgreich verarbeitet; kein neues `mail_failed` bis 07:33 UTC.
Die erweiterte Kontrolle bestätigt mindestens 58 erfolgreiche Verarbeitungen. Ein späterer
Zusammenfassungsfehler um 07:39 UTC (`output_token_limit` des KI-Anbieters) bleibt isoliert;
Folgemails und neue Abrufzyklen werden weiter verarbeitet. Keine erneute globale Abrufsperre.
Sicherungen, Host-/HTTPS-Prüfungen, Rückkehr und Aufbewahrungsstand stehen in [Betrieb](Betrieb.md).
