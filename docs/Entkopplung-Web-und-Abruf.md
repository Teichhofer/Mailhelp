# Entkopplung von Bedienung und Mailabruf – Analyse

**Stand:** 3. November 2026 (Version 3.6.3); Geprüft für Mailhelp 10.0 (Stand 28. November 2026)
**Zweck:** Grundlage für [Planung 3.6](archiv/Planung-3.6.md), Schritte 0.5 (Arbeitsthread) und 0.6 (Nachweis)  
**Status:** Umgesetzt in 3.6.4 (Abschnitt 7); Tests in 3.6.5 (Abschnitt 8); protokollierter synthetischer Betriebsnachweis in 3.6.17

---

## 1. Ist-Zustand

| Thread | Aufgaben |
| :--- | :--- |
| Hauptthread (`Application.run`) | Je Zyklus: ausstehende Postfach-/IServ-Aktivierungen (`apply_pending`), Aufbewahrung (`_maintain`), IMAP- und IServ-Stapel mit allen LLM-Aufrufen, danach `dialog.poll_once` und Leerlauf (`_idle`). |
| `dialog.poll_once` (im Hauptthread) | Schreibaufträge und Revisionen fortsetzen, unterbrochene Web-Befehle abgleichen, Telegram-Updates verarbeiten, **Web-Befehle ausführen** (`ReviewCommand` und `AdminCommand`), Outbox leeren. |
| Webserver-Threads | Seiten aus dem Store lesen; Aktionen nur in die persistente `CommandInbox` einreihen, nie ausführen. |
| Telegram-Empfänger | Füllt die `TelegramInbox`; weckt den Leerlauf. |
| Benachrichtigungsdienst | Eigener Ablauf mit `_runner`-Sperre. |

Folge: Ein Web-Befehl wartet, bis der laufende IMAP-/IServ-Stapel (bis `batch_size` = 25 Mails
mit allen LLM-Aufrufen) vollständig abgearbeitet ist. Gemessen am 2. November 2026: 0,6–3 s im
Leerlauf, 8,5–10,7 s während eines Zyklus, 36 s hinter einer einzelnen LLM-Analyse; bei einem
vollen Stapel entsprechend länger. Die Aufbewahrung blockiert seit 3.5.5 nur noch stündlich.

## 2. Ziel von Schritt 0.5

Ein eigener **Bedien-Thread** führt `dialog.poll_once` in einer Schleife aus: Telegram-Updates,
Web-Befehle, Fortsetzung von Schreibaufträgen und Revisionen, Outbox. Der Hauptthread verarbeitet
nur noch Mails. Der Telegram-Dialog wird damit von genau einem Thread bedient; die übrigen
Threads übergeben ihm Arbeit, statt ihn direkt aufzurufen.

## 3. Gemeinsam genutzte Ressourcen

| Ressource | Zugriffe heute | Schutz heute | Erforderlich nach 0.5 |
| :--- | :--- | :--- | :--- |
| `JsonStore` (Einzelzugriff) | alle Threads | `RLock` je `load`/`save`, atomares Ersetzen | ausreichend |
| `JsonStore` (Lesen–Ändern–Schreiben) | Abgleich, Review, Benachrichtigungen, Entwürfe, Einrichtung | `store.locked()` an 37 Stellen | Jede Änderung einer Datei, die beide Threads schreiben, muss in `store.locked()` geschehen (Prüfliste in 0.5). |
| Vorschläge | Hauptthread: Vorschlagsbau und Abgleich (`ProposalReconciliationService`, Zusammenführen offener Vorschläge); Bedien-Thread: Bestätigen, Bearbeiten, Zusammenführen, Neuprüfung | Abgleichsdienst nutzt `store.locked()`; Review prüft Version vor dem Speichern | Muster „außerhalb der Sperre berechnen, in der Sperre Version prüfen und speichern“ für alle Schreibpfade beider Threads; Vorschlagsbau des Orchestrators daraufhin prüfen. |
| Mailzustände | Hauptthread: Verarbeitung; Bedien-Thread: Relevanzentscheidung, Neuprüfung (`recheck_mail`) | Relevanzentscheidung nur für wartende, Neuprüfung nur für abgeschlossene Mails; atomares Speichern | Beide Bedienpfade in `store.locked()` mit erneutem Laden; der Hauptthread verarbeitet keine abgeschlossene oder wartende Mail. |
| Telegram-Dialog (Zeiger, Outbox, Offset, Inbox) | Hauptthread über den Notifier des Orchestrators (`send_proposal`, `send_relevance`) und `poll_once` | keiner (ein Thread) | Notifier-Aufrufe des Hauptthreads in eine threadsichere Warteschlange stellen, die der Bedien-Thread abarbeitet; der Dialog bleibt einthreadig. |
| Live-Einstellungen (`Application.apply_settings`) | `AdminCommand` aus `poll_once` | keiner (läuft heute im Hauptthread zwischen Zyklen) | Als ausstehende Aktivierung vormerken und im Hauptthread am Zyklusbeginn anwenden (Muster `PendingConnections`). |
| Themen (`Orchestrator.change_topics`) | `AdminCommand` aus `poll_once` | keiner | Wie Live-Einstellungen; der Fingerprint darf sich nie während einer Mailverarbeitung ändern. |
| Postfach-/IServ-Aktivierung | Web/Bedienung fordert an, Hauptthread installiert | `PendingConnections.lock` | unverändert |
| Relevanzfrage | Hauptthread wartet in `_wait_for_telegram_decision` und pollt dafür selbst Telegram | ein Thread | Hauptthread wartet auf ein Ereignis, das der Bedien-Thread nach einer Entscheidung setzt; er pollt Telegram nicht mehr selbst. |
| LLM-Clients | Hauptthread (Analyse), Bedien-Thread (Revisionen, Antworten aus der Mail) | `OpenRouterClient._state_lock` (auch für `OllamaClient`) | ausreichend; Budget- und Ratenbegrenzung gelten gemeinsam. |
| Schreibausführung, Ledger | Bedien-Thread (`write_executor.resume`, Bestätigung) | `store.locked()` in `telegram/writes.py` | unverändert; der Hauptthread schreibt nicht extern. |
| Logger, Metriken | alle | `RLock` | ausreichend |
| Lebenszyklus | Web (Beenden/Neustart), beide Threads prüfen `stop_event` | `Event` | Bedien-Thread endet bei `stop_event` und wird vor dem Schließen der Adapter beendet. |

## 4. Sperren und Reihenfolge

1. Höchstens eine Sperre aus jeder Stufe, immer in dieser Reihenfolge:
   **Dialog-Warteschlange → `store.locked()` → Blattsperren** (Logger, Metriken,
   LLM-Zustand, `PendingConnections`, Empfänger-Inbox).
2. Unter `store.locked()` keine Netzwerkaufrufe (LLM, Kalender, Todoist, IMAP, Telegram).
   Bestehendes Muster (z. B. `recheck_proposal`): extern prüfen, danach in der Sperre den
   unveränderten Stand bestätigen und speichern, sonst `StaleCommand`.
3. Blattsperren rufen nichts auf, was eine andere Sperre nimmt.
4. Der Hauptthread hält keine Sperre über die Dauer einer Mailverarbeitung.

## 5. Umsetzung in Schritt 0.5

1. Bedien-Thread mit Schleife um `poll_once`, geweckt durch `TelegramInbox` und `CommandInbox`
   (neues Ereignis beim Einreihen), sonst mit kurzem Zeitlimit; Start nach Empfänger und Web,
   Ende vor `services.stop_web()` und dem Schließen der Adapter.
2. Notifier-Aufrufe des Orchestrators über eine Warteschlange an den Bedien-Thread.
3. `apply_settings` und `change_topics` als ausstehende Aktivierung im Hauptthread.
4. `_wait_for_telegram_decision` wartet auf ein Ereignis statt selbst zu pollen.
5. Prüfliste aller Schreibpfade auf Vorschläge und Mailzustände aus Abschnitt 3 abarbeiten.
6. Ohne Web und ohne Telegram (`telegram.enabled: false`, Einmalläufe mit `--max-mails`)
   bleibt der bisherige einthreadige Ablauf erhalten.

## 6. Nachweis in Schritt 0.6

- Tests mit Barrieren (kein `sleep()`): ein Web-Befehl wird ausgeführt, während eine
  Mailanalyse im Hauptthread an einer Barriere hängt.
- Gleichzeitiger Vorschlagsbau und Bestätigung desselben offenen Vorschlags: genau ein
  zulässiger Ausgang, keine verlorene Änderung (Vorgriff auf P5 in Stufe 6).
- Einstellungs- und Themenänderung während einer Mailverarbeitung wirkt erst beim
  nächsten Zyklus; die laufende Mail behält ihren Fingerprint.
- Messung im Log: Zeit vom Einreihen bis `command_finished` während eines Zyklus.

## 7. Umsetzung in 3.6.4

- `OperatorThread` (`src/mailhelp/runtime/operator_thread.py`) bedient `poll_once`, sobald die
  `TelegramInbox` neue Eingaben meldet oder die `CommandInbox` einen Befehl einreiht, sonst
  nach kurzer Wartezeit (`min(idle_seconds, 0.1)`, also höchstens 100 ms); nach einem
  fehlgeschlagenen Telegram-Abruf wartet er höchstens 30 Sekunden.
  Er startet nach Empfänger und Weboberfläche, nur wenn ein Empfangs-Thread läuft, und wird
  vor der Weboberfläche und den Adaptern beendet; `Application.stop` weckt ihn.
- `TelegramDialogController.lock` (reentrant) umschließt `poll_once`, `send`, `send_relevance`,
  `send_proposal`, `flush_outbox` und `show_open_decisions`. Benachrichtigungen aus der
  Mailverarbeitung bleiben dadurch synchron und behalten ihre absturzsichere Buchführung;
  die Analyse sah dafür eine Warteschlange vor, die Sperre erhält aber die bestehende
  Reihenfolge und Fehlerbehandlung.
- `ConfigurationService` meldet Live-Einstellungen und Themen an `Application.request_settings`
  und `request_topics`; der Hauptthread (`src/mailhelp/app/run_loop.py`) übernimmt sie mit
  `_apply_requested_configuration` am Beginn jedes Zyklus und führt zusätzlich
  `app.reload.advance()` sowie `app.oauth_activation.advance()` aus. Ergänzend laufen
  asynchrone Hintergrund-Worker für Lernläufe (`src/mailhelp/runtime/learning_worker.py`)
  und Nachanalysen (`src/mailhelp/runtime/reanalysis_worker.py`).
- `_wait_for_telegram_decision` (in `src/mailhelp/app/run_loop.py`) wartet auf
  `OperatorThread.served` statt selbst zu pollen.

**Prüfliste der Schreibpfade (Abschnitt 3):**

| Pfad | Ergebnis |
| :--- | :--- |
| Dialog aus Mailverarbeitung | Notifier-Aufrufe der Pipeline liegen außerhalb von `store.locked()`; der Abgleich ruft den Dialog nicht auf. Reihenfolge Dialog → Store ist eingehalten. |
| Vorschläge zusammenführen/speichern | `ProposalReconciliationService.merge` und `save` prüfen Version und offenen Status in `store.locked()`; ein inzwischen bestätigter Vorschlag wird nicht überschrieben. |
| Relevanzentscheidung | betrifft nur eine wartende Mail; der Hauptthread verarbeitet sie währenddessen nicht. |
| Neuprüfung (`recheck_mail`) | betrifft nur abgeschlossene Mails; die Wiederaufnahme lädt den Zustand danach neu. |
| Live-Einstellungen, Themen | nur im Hauptthread zwischen zwei Zyklen. |

## 8. Nachweis in 3.6.5

- `tests/services/test_operator_decoupling.py`: Der Hauptthread hängt an einem Ereignis mitten
  in einer Mailanalyse; eine im Browser bestätigte Aktion wird währenddessen vom Bedien-Thread
  ausgeführt und genau einmal extern angelegt. Eine während der Analyse gespeicherte
  Themenänderung wirkt erst beim nächsten Zyklus. Synchronisation nur über Ereignisse mit
  festen Zeitgrenzen; 20 aufeinanderfolgende Läufe ohne Fehlschlag.
- 3.6.17: `command_finished` enthält `latency_ms` und `execution_ms`; der Test prüft die
  tatsächlichen JSONL-Ereignisse. Im synthetischen Windows-Betrieb vom 3. November 2026:
  125,102 ms bis Abschluss, 86,667 ms Ausführung, während die Mailanalyse angehalten war.
  Reproduzierbar mit `pytest -s`; keine Produktivkontenmessung.
  Details: [Zustandsregeln 3.6](Zustandsregeln-3.6.md).

## 9. Getrennte Admission-Prüfung (30.11.2026)

`tests/services/test_admission.py` prüft unter Coverage, dass die authentifizierte
Aktionsannahme mit HTTP 202 antwortet, während ein anderer Thread die Anwendungssperre
hält. Die Sperre wird bis zur ausdrücklichen Freigabe gehalten; zehn Sekunden dienen
ausschließlich als Watchdog gegen einen hängenden Test, nicht als Antwortzeit-Anforderung.

`tests/services/test_load_admission.py` misst die vollständige Anfrage ohne Thread-Startzeit.
Das Maximum bleibt auf allen Plattformen 300 ms. `python -m devtools.check full --workers 12`
führt diese Messung nach dem parallelen Coverage-Lauf seriell ohne Coverage aus.
Sperren und Executor werden auch bei einem fehlgeschlagenen Test freigegeben.
Die bestehenden abweichenden GitHub-Grenzen des Fünf-Browser-Lasttests bleiben unverändert.
