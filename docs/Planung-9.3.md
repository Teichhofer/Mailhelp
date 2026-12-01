# Mailhelp 9.3 – Ersteinrichtung von Kundeninstanzen ohne Betreiberschritte

**Stand:** 30. November 2026. **Status:** AP1–AP5 und AP7 in 9.3.1 umgesetzt und lokal geprüft
([Release 9.3](Release-9.3.md)); AP6 am 01.12.2026 mit Freigabe ausgeführt (Bugfix 9.3.4 für bestehende Entwürfe).
Schlüsselmodell: ein gemeinsamer OpenRouter-Schlüssel des Betreibers für `kunde` und künftige Testaccounts.
**Zielversion:** 9.3.
**Ausgangsbasis:** Repository 9.2.4; auf dem Server laufen `kunde`, Produktion, Demo und Anmeldedienst mit `9.2.3-8c7222e`.
**Ziel:** Ein Kunde oder Tester richtet seine Instanz selbst ein, ohne einen KI-Schlüssel, einen KI-Anbieter oder
eigene OAuth-Zugangsdaten zu sehen. Was der Kunde nicht verwalten darf, stellt der Betreiber vorher bereit. Danach
kann der Kunde Google über die zentrale Anmeldung verbinden.

## 1. Fehlerbild

Am 30.11.2026 wurde die Ersteinrichtung auf `https://kunde.inboxstride.de/` durchlaufen, um das Demovideo für die
Google-Verifizierung aufzunehmen:

1. Gerät mit einem am Host erzeugten Einmalcode gekoppelt, Web-Passwort und Zeitzone gespeichert (Schritt 1).
2. Gmail-Postfach per IMAP mit App-Passwort eingerichtet und erfolgreich geprüft (Schritt 2).
3. Danach zeigte die Instanz Schritt 3 von 5, KI-Anbieter: Auswahl `openrouter`/`ollama`, Ollama-Adresse und ein
   Eingabefeld für `OPENROUTER_API_KEY`. Es wurde nichts eingetragen.

Erwartet war laut [Planung 8.7](Planung-8.7.md), Abschnitte 3 und 4: Die Einrichtung verlangt keinen
OpenRouter-Schlüssel vom Kunden. Schlüssel, KI-Endpunkte sowie Modell- und Promptkonfiguration sind für Kunden weder
lesbar noch änderbar.

Auswirkungen:
- Die Einrichtung von `kunde` und jedes künftigen Testaccounts hängt an einem Schritt, den der Kunde nicht ausführen
  soll und ohne eigenen Schlüssel nicht ausführen kann. Damit ist der kostenlose Test, wie ihn die Landingpage
  anbietet, so nicht durchführbar.
- Der Kunde kann über die Ollama-Adresse einen fremden KI-Endpunkt eintragen. Das widerspricht
  Planung 8.7, Abschnitt 4.3, ausdrücklich.
- Das Demovideo für die Google-Verifizierung lässt sich auf `kunde` nicht aufnehmen.

## 2. Ursachen (im Code und auf dem Server geprüft)

| Nr. | Befund | Beleg |
| --- | --- | --- |
| U1 | Die Ersteinrichtung kennt den Instanzmodus nicht. `operator.yaml` wird erst nach der Einrichtung geladen. Bis dahin gelten fünf feste Schritte mit KI-Anbieter und `OPENROUTER_API_KEY` als Kundenfelder. | `src/mailhelp/runtime/initial_setup.py` (`FIELDS[3]`, `SECRET_FIELDS[3]`); `src/mailhelp/app/bootstrap.py` (`create_initial` ohne `load_instance_mode`); `src/mailhelp/app/composition_web.py` (`_apply_instance_mode` nur im Normalbetrieb) |
| U2 | Für Kundeninstanzen gibt es keinen Weg, den KI-Zugang vorab bereitzustellen. Auf `kunde` stehen in `runtime/.env` nur das Websecret und die Postfachdaten. Weder Compose noch das Testaccount-Werkzeug setzen einen Schlüssel. | Serverprüfung 30.11.2026 (nur Namen gelesen); `devtools/trial_instance.py` (`COMPOSE`) |
| U3 | Kundeninstanzen sind nicht beim zentralen Anmeldedienst registriert. Auf `kunde` fehlen `MAILHELP_HOSTED_AUTH_*`. Der Entwurf hat kein `hosted_auth`, der Anmeldedienst kennt nur die Instanz `stefan`. Schritt 4 würde deshalb eigene Google- oder Microsoft-Zugangsdaten vom Kunden verlangen. | Serverprüfung 30.11.2026; `hosted_auth_from_env` in `initial_setup.py` |
| U4 | Sitzungen aus der Ersteinrichtung haben keine Rolle. Sobald die fertige Instanz im Kundenmodus startet, widerruft `enter_customer_mode` alle rollenlosen Sitzungen. Der Kunde müsste sich also direkt nach der Einrichtung erneut koppeln. | `src/mailhelp/web/auth.py` (`enter_customer_mode`, `_role`) |
| U5 | `mailhelp --check-instance` meldet nur die offene Ersteinrichtung. Fehlender KI-Zugang und fehlende zentrale Anmeldung fallen deshalb erst beim Kunden auf. | `src/mailhelp/app/instance_check.py` |

Laut Projektspezifikation müssen Schlüssel ohnehin über die Umgebung ankommen: Laufzeit und Ersteinrichtung lesen
`.env` und die Prozessumgebung, wobei die Prozessumgebung Vorrang hat (`loader.load_all`,
`InitialSetup.environment`). Für das Lesen eines vom Betreiber bereitgestellten Schlüssels ist daher kein neuer
Mechanismus nötig, nur die Bereitstellung und die Sperren.

## 3. Entscheidungen

| Frage | Festlegung |
| --- | --- |
| Wo liegt der KI-Schlüssel einer Kundeninstanz? | In einer Betreiberdatei `operator.env` neben `operator.yaml` auf dem Host (root, `0600`). Compose liest sie als `env_file`. Sie wird nie in den Container eingebunden, die Instanz kann sie weder lesen noch schreiben. `operator.yaml` bleibt geheimnisfrei. |
| Ein gemeinsamer Schlüssel oder einer je Instanz? | Empfehlung: ein eigener OpenRouter-Schlüssel je Instanz mit Ausgabengrenze im OpenRouter-Konto. Das passt zur Verbrauchsgrenze der Testvereinbarung, und beim Abbau wird der Schlüssel einzeln widerrufen. Der Code unterscheidet die beiden Varianten nicht; der Betreiber entscheidet vor AP5. |
| KI-Anbieter im Kundenmodus | Fest `openrouter`, Modelle und Prompts aus den Vorgaben des Images. Ollama ist im Kundenmodus nicht wählbar. |
| Schrittfolge für Kunden | Vier sichtbare Schritte: Zugang, Postfach, Ziele, Abschluss. Intern bleibt die Nummerierung 1–5, damit Entwürfe, Versionsprüfung und Tests unverändert gelten. Die Anzeige zählt nur sichtbare Schritte. |
| Fehlt oder scheitert der Betreiberzugang | Der Kunde sieht eine geheimnisfreie Meldung, dass der Betreiber den KI-Zugang noch einrichten muss. Der Abschluss wird blockiert, die bisherigen Schritte bleiben gespeichert. Es erscheint kein Eingabefeld. |
| Sitzungsrolle in der Ersteinrichtung | Im Kundenmodus erhält jede Kopplung während der Einrichtung die Rolle `customer` dieser Instanz. Eine Betreiberkopplung (`--pair --operator`) erhält `operator` und darf die KI-Prüfung sehen, aber keinen Schlüssel eingeben. Der Schlüssel wird immer nur am Host gesetzt. |
| Selbstbetrieb | Ohne `operator.yaml` oder mit `customer_mode: false` bleibt die Einrichtung exakt wie bisher, mit fünf Schritten. |

## 4. Arbeitspakete

### AP1 – Instanzmodus schon in der Ersteinrichtung (U1, U4)

- `create_initial` lädt `load_instance_mode(directory)` und gibt den Modus an `InitialSetup`, `InitialSite` und
  `WebAuth` weiter. Ist `operator.yaml` ungültig, startet die Ersteinrichtung nicht. Das Verhalten entspricht dem
  Normalbetrieb (`InstanceModeError`).
- `WebAuth` arbeitet im Kundenmodus schon in der Einrichtung mit Rollen: Kopplungscodes aus der Konsole sind
  Kundencodes, Sitzungen tragen Rolle und Instanz. Beim Wechsel in den Normalbetrieb bleiben diese Sitzungen gültig.
- Regressionstest (muss vor dem Fix scheitern): Eine Kundeninstanz im Einrichtungsmodus speichert Schritt 2 und
  landet bei Schritt 4. Weder die Seite noch ihre Daten enthalten `OPENROUTER_API_KEY`, `ollama` oder ein Feld
  `llm.*`.
- Test: Nach dem Abschluss ist dieselbe Kundensitzung im Normalbetrieb weiter angemeldet und hat die Rolle `customer`.

### AP2 – Sperre der KI-Felder auf allen Wegen (U1)

- `InitialSetup.save` lehnt im Kundenmodus für Kundensitzungen Schritt 3 ab, ebenso jedes Formularfeld aus
  `FIELDS[3]` oder `SECRET_FIELDS[3]` in einem anderen Schritt. Gemischte Formulare werden ganz abgelehnt, es gibt
  keine Teilübernahme. Ergebnis: HTTP 403 ohne Änderung an Entwurf oder `.env`.
- Gleiche Sperre für Prüfroute, Abschlussroute, direkte GET-Aufrufe von Schritt 3, den Einrichtungsentwurf als JSON
  und alle generischen Wege zum Schreiben in `.env` im Einrichtungsmodus.
- Im Kundenmodus setzt der Entwurf `llm.provider: openrouter` fest. Den Wert `ollama_address` übernimmt die
  Einrichtung aus keinem Formular.
- Die Navigation zeigt Schritt 3 nicht an. Die Fortschrittsanzeige lautet dann von 4 statt von 5.
- Tests: jeder Weg einzeln mit Kundensitzung (abgelehnt, nichts geändert), mit Betreibersitzung (Prüfung erlaubt,
  Schlüsseleingabe weiterhin nicht möglich) und im Selbstbetrieb (unverändert).

### AP3 – KI-Zugang beim Abschluss prüfen (U2)

- Beim Abschluss prüft `InitialSetup.finish` im Kundenmodus den KI-Zugang aus der Umgebung mit der bestehenden
  `SetupChecks.llm`. Fehlt der Schlüssel oder wird er abgelehnt, zeigt die Seite eine Betreiber-Meldung
  (neue Meldungsschlüssel in `setup_messages.py`, ohne Feldbezug) und blockiert den Abschluss.
- Die Meldung nennt weder Wert noch Länge oder Präfix des Schlüssels. Das Protokoll erhält nur einen Fehlercode.
- Tests: Schlüssel fehlt, wird abgelehnt oder Dienst nicht erreichbar, jeweils ohne Schlüssel in HTML, JSON oder
  Protokoll. Danach stellt der Betreiber den Schlüssel bereit, und ein erneuter Abschluss gelingt mit derselben
  Entwurfsversion.

### AP4 – Betreiberprüfung vor der Freigabe (U5)

- `mailhelp --check-instance` ergänzt zwei Zeilen: KI-Zugang vorhanden (nur ob die Variable gesetzt ist, ohne
  Netzaufruf) und zentrale Anmeldung konfiguriert (`MAILHELP_HOSTED_AUTH_URL`, Zertifikatsdateien lesbar). Fehlt
  etwas, endet der Befehl mit Exitcode 1.
- Neue Option `--check-instance --online`: führt die KI-Prüfung und einen mTLS-Aufruf von `/intern/providers` aus.
  Die Ausgabe ist geheimnisfrei.
- Tests für jede Zeile in beiden Zuständen und ohne Geheimnis in der Ausgabe.

### AP5 – Bereitstellung durch den Betreiber (U2, U3)

- Neue Vorlage `ops/server/kunde.operator.env.example`. Sie nennt nur die Namen `OPENROUTER_API_KEY` und
  `MAILHELP_HOSTED_AUTH_*`, ohne Werte. `ops/server/kunde.compose.example.yaml` erhält `env_file`, die schreibgeschützte
  Einbindung der Instanzzertifikate und das Netz `inboxstride-auth`.
- `devtools/trial_instance.py create`:
  - schreibt `operator.env` mit `0600`, und zwar mit dem Schlüssel aus einer Betreiberquelle (Datei oder
    Standardeingabe, nie Kommandozeile);
  - stellt im Anmeldedienst das Instanzzertifikat aus (`issue`) und registriert Instanz und Host (`register`);
  - bindet Zertifikat und Netz ein.
- `devtools/trial_instance.py remove`: sperrt die Instanz im Anmeldedienst (`disable`), trennt ihre Verbindungen und
  löscht `operator.env` und die Zertifikate. Den Widerruf eines Schlüssels je Instanz bei OpenRouter weist das
  Werkzeug als Betreiberschritt aus; er geschieht nicht stillschweigend.
- Die Werkzeugläufe bleiben idempotent. Scheitert ein Teil, wird wie bisher alles bis dahin Angelegte wieder entfernt.
- Tests mit simuliertem System (bestehende Dataclass-Injektion): Anlage, Wiederholung, Abbruch in jedem Teilschritt,
  Abbau. Kein Schlüssel in Ausgabe, Protokoll oder Datensatz des Testaccounts.

### AP6 – Bestandsinstanz `kunde` umstellen

- Mit ausdrücklicher Freigabe des Betreibers: Instanz `kunde` im Anmeldedienst registrieren, `operator.env`
  anlegen und mit 9.3 neu starten. `--check-instance --online` muss vollständig grün sein.
- Den angefangenen Einrichtungsentwurf (Schritt 2 abgeschlossen) übernimmt die neue Version. Er wird nicht
  zurückgesetzt. Test: Ein Entwurf aus 9.2 mit `completed_step: 2` führt im Kundenmodus direkt zu Schritt 4.
- Serverhandbuch, Betriebsnachweis, Konfigurationsvorlagen und Serverkopie werden nachgeführt.

### AP7 – Dokumentation

- Spezifikation: Ergänzung 9.3 zur Ersteinrichtung im Kundenmodus.
- Hilfe zur Ersteinrichtung: Kundenablauf mit vier Schritten.
- Serverhandbuch: Bereitstellung von `operator.env` und der zentralen Anmeldung für Kundeninstanzen, Abschnitt zu
  den Testaccounts. Dazu die Betreiberentscheidung zum Schlüsselmodell.
- CHANGELOG, README und Release-9.3-Dokument.

## 5. Abnahme

Automatisiert (Teil von `python -m devtools.check full --workers 12`, 100 % Zeilen- und Branch-Abdeckung):

| Nr. | Prüfung | Erwartung |
| --- | --- | --- |
| A1 | Regressionstest aus AP1 | vor dem Fix rot, danach grün |
| A2 | Kundensitzung ruft Schritt 3 per GET, POST, Prüfroute, Abschluss, JSON auf | 403 oder Weiterleitung zu einem erlaubten Schritt, keine Änderung, kein Schlüsselname im Inhalt |
| A3 | Schritt 2 oder 4 mit eingeschmuggeltem `OPENROUTER_API_KEY`, `llm.provider` oder `llm.ollama_address` | ganzes Formular abgelehnt |
| A4 | Abschluss ohne, mit abgelehntem und mit gültigem Betreiberschlüssel | blockiert mit Betreiber-Meldung, blockiert, erfolgreich |
| A5 | Abschluss, Neustart in den Normalbetrieb | Kundensitzung bleibt gültig, Rolle `customer`, `config.yaml` mit `openrouter` |
| A6 | Selbstbetrieb ohne `operator.yaml` | fünf Schritte, unverändertes Verhalten (bestehende Tests grün) |
| A7 | Ungültige `operator.yaml` im Einrichtungsmodus | Start verweigert, wie im Normalbetrieb |
| A8 | `--check-instance` mit und ohne Schlüssel und zentrale Anmeldung | richtige Zeilen und Exitcodes, keine Geheimnisse |
| A9 | Testaccount anlegen, wiederholen, abbrechen, abbauen (simuliert) | idempotent, vollständige Rücknahme, Anmeldedienst-Instanz gesperrt |
| A10 | Browsersuite: Ersteinrichtung im Kundenmodus bis zur Google-Verbindung (simulierter Anmeldedienst) | vier Schritte, kein KI-Schritt sichtbar, auch mobil |

Auf dem Server (nach Freigabe):
- `kunde`: `--check-instance --online` grün. Die Einrichtung zeigt nach dem Postfach direkt die Ziele.
  „Mit Google verbinden“ läuft über `auth.inboxstride.de`.
- Ein Testaccount mit synthetischer Adresse wird angelegt, durchläuft dieselbe Einrichtung und wird abgebaut.
  Danach ist die Instanz im Anmeldedienst gesperrt, und auf dem Host bleiben keine Dateien zurück.

## 6. Offene Betreiberpunkte

- Entscheidung zum Schlüsselmodell (gemeinsam oder je Instanz, siehe Abschnitt 3), vor AP5. **Entschieden
  01.12.2026:** ein gemeinsamer Schlüssel für Kundeninstanzen und Testaccounts (Ausgabengrenze im OpenRouter-Konto).
- Google-App: Solange sie im Status Testing ist, kann sich nur ein Google-Konto anmelden, das als Testnutzer
  eingetragen ist, und Zugänge verfallen nach sieben Tagen. Für Tester ist die Verifizierung nötig. Das Demovideo
  dafür kann nach AP6 auf `kunde` aufgenommen werden.
- DNS-Platzhalter `*.inboxstride.de` für Testaccounts (unverändert offen).

## 7. Rückkehr

- Anwendung: Images bis 9.2.3 bleiben erhalten. Rückkehr über die Compose-Sicherung der jeweiligen Instanz.
  Entwürfe aus 9.3 bleiben für 9.2 lesbar, weil sich das Entwurfsschema nicht ändert.
- `kunde`: `operator.env` entfernen, Instanz im Anmeldedienst sperren, Compose-Datei von vor dem Update
  zurückkopieren.
- Anmeldedienst: Er ändert sich nur durch zusätzliche Registrierungen. Diese hebt `disable` auf.
