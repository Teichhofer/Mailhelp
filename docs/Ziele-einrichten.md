# Kalender und Aufgaben verbinden

Geprüft für Mailhelp 10.0; Anbieterunterlagen am 11. und 16. November 2026 abgeglichen. Ein **Zielprofil** legt fest, in welchen Kalender und welche Aufgabenliste
bestätigte Vorschläge eines Postfachs eingetragen werden. Profil 1 ist der Abschnitt `targets`
aus der Ersteinrichtung; weitere Profile verwaltet **Einstellungen → Zielprofile**. Ein
**Konto** ist der Zugang beim Anbieter (Zugangsdaten in `.env`), die Kalender- bzw.
Listen-ID das konkrete Ziel innerhalb dieses Kontos.

Mailhelp schreibt nur nach deiner ausdrücklichen Bestätigung genau der angezeigten
Vorschlagsversion und prüft jede Eintragung anschließend mit einem frischen Abruf.
Angelegte Einträge können innerhalb der Frist (standardmäßig 10 Minuten, `targets.removal_window_minutes`)
über Web oder Telegram wieder entfernt werden, sofern das Ziel ein sicheres Entfernen erlaubt:
Google Kalender, Outlook, Todoist und CalDAV-Kalender. Für Microsoft To Do, CalDAV-Aufgaben,
Apple Erinnerungen und Google Tasks bietet Mailhelp kein Entfernen an; auch ein direkter Befehl wird
abgelehnt. Solche Einträge bitte beim Anbieter bearbeiten.

## Anbieter und ihre Fähigkeiten

| Anbieter | Rolle | Zugang (`.env`) | Kennung | Geprüft wird | Grenzen |
| --- | --- | --- | --- | --- | --- |
| Google Kalender | Kalender | `GOOGLE_OAUTH_CLIENT_ID`, `GOOGLE_OAUTH_CLIENT_SECRET`, `GOOGLE_OAUTH_REFRESH_TOKEN` | Kalender-ID oder `primary` | Titel, Zeiten, Ganztägigkeit, Ort, Beschreibung | Rücksprungadresse muss in der Google-Konsole eingetragen sein |
| Todoist | Aufgaben | `TODOIST_TOKEN` | Projekt-ID | Titel, Beschreibung, Fälligkeit, Projekt | Änderungen und Absagen nur für Termine |
| Outlook | Kalender | `MICROSOFT_CLIENT_ID`, optional `MICROSOFT_CLIENT_SECRET`, Anmeldung per Gerätecode | Kalender oder `default` | wie Google | Absagen löschen den Termin |
| Microsoft To Do | Aufgaben | wie Outlook | Liste oder `default` („Aufgaben“) | Titel, Beschreibung, Fälligkeitstag | nur tagesgenau, keine Uhrzeit |
| Notion (7.2) | Aufgaben | `NOTION_TOKEN` (interne Verbindung) | Datenquellen-ID und Eigenschafts-IDs | Titel, Beschreibung, Frist | ohne Statusfeld keine Erkennung erledigter Seiten; kein Entfernen |
| Google Tasks (7.2) | Aufgaben | wie Google Kalender; Anmeldung mit Google-Tasks-Recht | Listen-ID oder `@default` (erste Liste) | Titel, Notizen, Fälligkeitstag | nur tagesgenau; eine genaue Frist steht im Text; kein Entfernen |
| CalDAV | Kalender und Aufgaben | `CALDAV_USERNAME`, `CALDAV_PASSWORD` (App-Passwort) | Adresse der Sammlung | Ressource mit UID, Feldern, Status | Serientermine werden nie verändert |
| Apple Erinnerungen | Aufgaben (über CalDAV) | wie CalDAV (iCloud-App-Passwort) | Adresse der Liste | wie CalDAV | auf neue iCloud-Erinnerungen umgestellte Listen sind über CalDAV nicht erreichbar |
| Kalenderdatei | Kalender (über Telegram) | – | – | nicht prüfbar | ob die Datei importiert wurde, kann Mailhelp nicht wissen |
| Kein Aufgabendienst (9.10.4, `none`) | Aufgaben | – | – | nichts; die Prüfung testet nur den Kalender | die Analyse schlägt keine Aufgaben vor; eine trotzdem freigegebene Aufgabe (etwa aus einer manuellen Anhangprüfung) wird abgelehnt, ohne einen Dienst aufzurufen |

## Google Kalender

Bei gehostetem Inboxstride **Mit Google verbinden** im Assistenten oder Zielprofil
wählen. Nach der Rückkehr mit **Sicher fortsetzen** abschließen: Seit 9.0 wird der geprüfte
Zugang sofort für das Zielprofil verwendet, ohne Übernahmeschritt oder Neustart. Nur bei mehreren
Kalendern oder einem anderen Konto folgt **Ziel auswählen**. Clientdaten und Tokens verwaltet der Betreiber.
**Anderen Kalender wählen** verwendet den bestehenden Zugang. **Verbindung trennen**
beendet dessen Tokenausgabe; Termine bleiben erhalten. Postfachzugriff ist eine eigene
Freigabe. In einer Kundeninstanz (seit 8.8.1) führen diese Schritte auch für Kunden zurück zu
**Zielprofile**; eine Entwurfsübernahme ist für die Anmeldung nicht mehr nötig. Für direkten Selbstbetrieb mit eigenen Clientdaten gilt:

1. Unter **Einstellungen → Zugangsdaten** Client-ID und Client-Geheimnis des
   Webanwendungs-Clients hinterlegen; die **Google-Rückleitungsadresse (Webanwendungs-Client)**
   muss in der Google-Cloud-Konsole eingetragen sein.
2. **Google verbinden** wählen, im Google-Fenster zustimmen und mit **Sicher fortsetzen** zurückkehren.
   Der Zugang wird geprüft und sofort verwendet; er liegt privat unter `.oauth-grants/`, nicht in `.env`.
3. Nur wenn die Statusseite „Angemeldet – Ziel auswählen“ zeigt: **Ziel auswählen** und den Kalender wählen.

Alternativ ohne Webanwendungs-Client: [Google: OAuth-Playground-Anleitung](Google-OAuth-Playground.md).

Bei einem externen Google-Projekt im Veröffentlichungsstatus „Testing“ kann der Refresh-Token
nach sieben Tagen ablaufen. Dann die Anmeldung erneuern und den Projektstatus prüfen.

## Google Tasks

1. Im Google-Projekt die **Google Tasks API** aktivieren. Ist sie aus, meldet **Zugriffe prüfen**
   genau das.
2. Als Aufgabendienst `google_tasks` wählen und die **Google-Tasks-Liste** eintragen (`@default`
   für die erste Liste des Kontos oder die ID einer Liste).
3. **Google verbinden** erneut ausführen: Die Anmeldung fragt jetzt zusätzlich das Recht für
   Google Tasks ab (`https://www.googleapis.com/auth/tasks`). Bereits erteilte Kalenderrechte bleiben
   erhalten. Am Rechner geht das auch mit `mailhelp --google-auth --config-directory .`; die
   Anmeldung fragt genau die Rechte ab, die das Profil nutzt.
4. **Google-Tasks-Liste auswählen** in der Einrichtung oder beim Zielprofil öffnen, die gewünschte
   bestehende Liste wählen und **Als Entwurf speichern**. Mailhelp liest alle verfügbaren Seiten.
   Bei einem Lesefehler wird die Auswahl abgebrochen.
5. Den Einrichtungsentwurf prüfen, **Zugriffe prüfen** und die Einstellungen übernehmen.

Die Listenauswahl legt einen versionierten Entwurf an. Die erste Aufgabe benötigt anschließend
die ausdrückliche Bestätigung ihrer Vorschlagsversion. Vorschau und Telegram zeigen dabei
„Google Tasks übernimmt das Datum; die genaue Frist steht im Text.“.

Google Tasks speichert zu einer Aufgabe nur einen Tag, keine Uhrzeit. Mailhelp trägt den
bestätigten Tag in der konfigurierten Zeitzone ein und schreibt eine genaue Frist zusätzlich in den
Text, zum Beispiel `Frist: 12.05.2026, 18:00 Uhr (Europe/Berlin)`. Eine zeitgenaue Erinnerung von
Google gibt es dafür nicht. Ohne Frist bleibt das Datum leer.

## Notion

Mailhelp legt je bestätigter Aufgabe eine Seite in einer Notion-Datenquelle an. Die Tabelle
richtest du selbst ein; Mailhelp legt weder Datenquellen noch Eigenschaften an.

1. In Notion eine Datenbank mit diesen Eigenschaften anlegen: Titel, Beschreibung (Text), Frist
   (Datum), Quelle (URL), Vorgang (Text) und optional Status (Status, Auswahl oder Kontrollkästchen).
2. In Notion eine interne Verbindung anlegen, mit den Fähigkeiten Inhalte lesen und Inhalte
   einfügen, und die Datenbank für diese Verbindung freigeben.
3. Den Token als `NOTION_TOKEN` hinterlegen (weitere Profile: `NOTION_2_TOKEN` usw.).
   Alternativ eine öffentliche Verbindung: `NOTION_CLIENT_ID` und `NOTION_CLIENT_SECRET` hinterlegen,
   die Rücksprungadresse `web.notion_redirect_uri` bei Notion eintragen und unter **Einstellungen →
   Zielprofile** **Notion verbinden** wählen. Mailhelp speichert die rotierenden Tokens seit 9.0 privat
   unter `.oauth-grants/` (zuvor `notion-token.json`) und bleibt an den gewählten Arbeitsbereich gebunden.
4. Unter **Einstellungen → Zielprofile** **Notion-Datenquelle auswählen**; angezeigt werden die
   für die Verbindung freigegebenen Datenquellen. Danach **Notion-Eigenschaften zuordnen**: je Feld
   eine Eigenschaft des passenden Typs und optional das Statusfeld mit der Option für neue Seiten
   und den Optionen, die als erledigt gelten. Beides wird als Entwurf gespeichert und wie jede
   Einstellungsänderung übernommen. Dann den Aufgabendienst auf Notion stellen. Alternativ lassen
   sich die IDs direkt in `config.yaml` eintragen (siehe `config.example.yaml`).
5. **Zugriffe prüfen**: Mailhelp liest das Schema und meldet eine fehlende Eigenschaft oder einen
   falschen Typ. Eine Testseite legt Mailhelp nicht an.

Fehlt später eine Eigenschaft oder ändert sich ihr Typ, sperrt Mailhelp neue Anlagen, bis die
Zuordnung wieder stimmt; geprüft wird auch direkt vor jeder Anlage. Ohne Statusfeld kann Mailhelp
erledigte Notion-Aufgaben nicht erkennen.

## Todoist

1. Den API-Token aus den Todoist-Einstellungen unter **Einstellungen → Zugangsdaten** als
   `TODOIST_TOKEN` hinterlegen.
2. Die **Todoist-Projekt-ID** eintragen (aus der Projektadresse im Browser).
3. **Zugriffe prüfen**.

## Outlook und Microsoft To Do

1. `MICROSOFT_CLIENT_ID` hinterlegen (App-Registrierung mit „Öffentliche Clientflows zulassen“).
2. **Microsoft verbinden**, **Anmeldung starten**, den angezeigten Code mit **Code kopieren**
   übernehmen und bei Microsoft eingeben. Am Rechner geht das auch mit
   `mailhelp --microsoft-login --config-directory .`.
3. **Outlook-Kalender-ID** bzw. **Microsoft-To-Do-Liste** eintragen (`default` für den
   Standardkalender bzw. die Liste „Aufgaben“) und **Zugriffe prüfen**.

## CalDAV und Apple Erinnerungen

1. `CALDAV_USERNAME` und `CALDAV_PASSWORD` hinterlegen; bei iCloud ein App-Passwort verwenden.
2. **CalDAV-Kalenderadresse** bzw. **CalDAV-Aufgabenadresse** als vollständige Adresse der
   Sammlung eintragen.
3. **Zugriffe prüfen**: Mailhelp prüft lesend, ob die Adresse eine Kalendersammlung ist und den
   passenden Eintragstyp annimmt.

In einer Kundeninstanz hinterlegt der Betreiber die Zugangsdaten. Die Adressen trägst du im Zielprofil ein
und prüfst sie mit **Eigene Verbindungen prüfen** auf der Zielprofilseite.

## Ziel sicher wechseln

Ein geändertes Ziel gilt für neue Vorschläge. Bereits angezeigte Vorschläge bleiben an das Ziel
gebunden, für das sie erstellt wurden; nach einem Zielwechsel sperrt Mailhelp ihre Anlage und
verlangt eine neue Bestätigung. Ein Zielprofil lässt sich erst entfernen, wenn kein Postfach es
mehr verwendet. Anleitung zur Zuordnung: [Konten verwalten](Konten-verwalten.md).

## Geprüfte Anbieterquellen

Prüfdatum: 11. November 2026. Dies ist ein Abgleich der Einrichtungshinweise mit offiziellen
Unterlagen; es wurden keine echten Konten verbunden oder externen Einträge angelegt.

- Google: [Kalenderberechtigungen](https://developers.google.com/workspace/calendar/api/auth)
  und [OAuth einschließlich Refresh-Token-Ablauf](https://developers.google.com/identity/protocols/oauth2).
- Google Tasks (16. November 2026): [Aufgabenressource mit Datumsgrenze und Feldlängen](https://developers.google.com/workspace/tasks/reference/rest/v1/tasks)
  sowie [Auflisten mit Seiten und erledigten Aufgaben](https://developers.google.com/workspace/tasks/reference/rest/v1/tasks/list)
  und [bestehende Aufgabenlisten lesen](https://developers.google.com/workspace/tasks/reference/rest/v1/tasklists/list).
- Notion (16. November 2026): [API-Version 2026-03-11](https://developers.notion.com/reference/versioning),
  [Seite in einer Datenquelle anlegen](https://developers.notion.com/reference/post-page),
  [Datenquelle abfragen](https://developers.notion.com/reference/query-a-data-source) und
  [Fehlercodes](https://developers.notion.com/reference/status-codes).
- Todoist: [persönlicher API-Token und API](https://developer.todoist.com/).
- Microsoft: [Gerätecode-Anmeldung](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth2-device-code)
  und [Graph-Berechtigungen](https://learn.microsoft.com/en-us/graph/permissions-reference).
- CalDAV am Beispiel Nextcloud: [Sammlungsadresse und App-Passwort bei Zwei-Faktor-Schutz](https://docs.nextcloud.com/server/latest/user_manual/en/groupware/sync_windows10.html).
- Apple: [App-Passwörter](https://support.apple.com/en-gb/102654) und
  [Umstellung der iCloud-Erinnerungen](https://support.apple.com/en-us/102457).
  Mailhelp verwendet den vorhandenen CalDAV-/VTODO-Adapter; daraus folgt keine Unterstützung
  der neuen iCloud-Erinnerungslisten. Diese Grenze bleibt ausdrücklich bestehen.
