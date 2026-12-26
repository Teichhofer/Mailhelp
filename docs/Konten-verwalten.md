# Konten verwalten

Ab 8.1 bietet das Hinzufügen eines Postfachs dieselbe lokale Anbieterauswahl wie die
Ersteinrichtung. Eigene Domains können ausdrücklich einem Hoster zugeordnet werden;
unbekannte Domains bleiben manuell einrichtbar. Die Auswahl ändert keine bestehenden
Konten. Gmail-/Microsoft-Postfach-OAuth benötigt eine getrennte Freigabe und vorherige
Einrichtung durch den Betreiber. Ein geprüfter neuer Zugang ersetzt den bisherigen
Reader zwischen zwei Mailzyklen. Schlägt der Verbindungsaufbau fehl, bleibt der
bisherige Reader erhalten; andere Postfächer werden nicht neu gestartet.

Geprüft für Mailhelp 11.0. Weitere Postfächer, IServ-Konten und weitere Kalender-/Aufgabenziele in
einer bereits eingerichteten Installation hinzufügen, ändern und entfernen.

**Grundsatz:** Zugangsdaten stehen nur in `.env` und werden unter **Einstellungen →
Zugangsdaten** gepflegt; angezeigt wird nur „hinterlegt“ oder „fehlt“. Änderungen an Postfächern
und Zielen sind Entwürfe und werden erst nach einer erneuten ausdrücklichen Bestätigung
übernommen. Keine dieser Seiten legt Aufgaben oder Termine an.

## Ein weiteres Postfach hinzufügen

**Voraussetzung:** Server, Port, Verbindungsart und Zugangsdaten des Postfachs.

1. **Einstellungen → Postfächer** öffnen und **Postfach hinzufügen** wählen.
2. Ausfüllen:
   - **Anzeigename**, z. B. „Schule“.
   - **IMAP-Server** und **Port**.
   - **Verbindungsart**: **SSL/TLS (meist Port 993)**, **STARTTLS (meist Port 143)** oder
     **Unverschlüsselt (nur im eigenen Netz)**.
   - **Benutzername (meist die vollständige E-Mail-Adresse)** und **Passwort oder App-Passwort**.
   - **Ordner (kommagetrennt, der erste ist der Posteingang)** und **Ordner für
     Antwortentwürfe**.
   - **Ältere Mails nicht verarbeiten vor (leer: alle vorhandenen Mails)**, vorbelegt mit heute.
3. **Verbindung prüfen und Postfach aktivieren** wählen.

**Ergebnis:** Nach erfolgreicher Prüfung von Anmeldung, Ordnerliste und Lesezugriff werden
`config.yaml` und `.env` gespeichert (`IMAP_<n>_USERNAME`/`IMAP_<n>_PASSWORD`). Das neue
Postfach wird zwischen zwei Mailzyklen ergänzt, ohne Neustart. Schlägt die Prüfung fehl, bleiben
alle Eingaben außer dem Passwort erhalten; die Meldung nennt die Ursache ohne Serverantwort.
Doppelte Konten werden abgewiesen. Wer nicht sofort aktivieren will, wählt **Stattdessen nur
als Entwurf hinzufügen**.

## Ein Postfach einem anderen Kalender oder einer anderen Aufgabenliste zuordnen

1. Unter **Einstellungen → Zielprofile** mit **Zielprofil hinzufügen** ein Profil anlegen
   (Bezeichnung, Kalenderdienst, Aufgabendienst und die jeweiligen Kennungen) – siehe
   „Weitere Ziele“ unten.
2. **Einstellungen → Postfächer**, das Postfach öffnen, Reiter **Ziele**, **Zielprofil** auf das
   neue Profil setzen.
3. **Entwurf prüfen** und anschließend **Entwurf übernehmen** bestätigen.

**Ergebnis:** Neue Vorschläge dieses Postfachs gehen an das neue Ziel. Bereits vorhandene
Vorschläge bleiben an ihr bisheriges Ziel gebunden; für das neue Ziel ist eine neue Bestätigung
nötig.

## Regeln je Postfach

Auf der Postfachseite gibt es die Reiter **Ziele**, **Filter**, **Themen**, **Antworten** und
**Benachrichtigungen**. Nicht belegte Felder erben die globale Einstellung; Zurücksetzen
entfernt die lokale Regel. Beispiele: eigene Standarddauern für Termine, eigene Signatur für
Antwortentwürfe, kürzere Aufbewahrung, eigene Ruhezeiten, lokale Absendersperren oder
Ausnahmen von globalen Sperren. Alle Felder: [Einstellungen](Web-Einstellungen.md#postfächer-imapmailboxes).

## IServ-Konto ergänzen

1. **Einstellungen → IServ-Konten** öffnen.
2. Unter **Direkt aktivieren** Anzeigename, Adresse der Schule (ein kopierter IServ-Link wird auf
   die Schuladresse gekürzt), das Postfach, dessen Zielprofil und Standards gelten, optional eine
   Startgrenze sowie Benutzername und Passwort eintragen. Leere Zugangsfelder verwenden bereits
   hinterlegte Werte (`ISERV_<n>_USERNAME`/`ISERV_<n>_PASSWORD`).
3. **Verbindung prüfen und Konto aktivieren** wählen.

**Ergebnis:** Erst nach erfolgreicher Anmeldung werden Konto und Zugangsdaten gespeichert. Der
Abruf startet ohne Neustart im nächsten sicheren Mailzyklus; offene Rückfragen gegebenenfalls
zuerst beantworten. Elternbriefe gelten immer als relevant. Wer nicht sofort aktivieren will,
wählt **IServ-Konto als Entwurf hinzufügen**.

## Weitere Ziele (Kalender und Aufgabenlisten)

Profil 1 ist das Ziel aus der Ersteinrichtung (**Standardprofil 1 bearbeiten**). Weitere Profile
(Nummer 2–99) unter **Einstellungen → Zielprofile**:

1. **Zielprofil hinzufügen**, Bezeichnung, Kalenderdienst (Google, CalDAV, Outlook) und
   Aufgabendienst (Todoist, Microsoft To Do, CalDAV, Apple Erinnerungen) wählen.
2. Die Kennungen eintragen; bei Google bzw. Microsoft über **Google verbinden** bzw.
   **Microsoft verbinden** anmelden. Seit 9.0 wird der Zugang nach erfolgreicher Anmeldung geprüft und
   sofort für dieses Zielprofil verwendet; nur bei mehreren möglichen Zielen folgt **Ziel auswählen**.
3. Andere Kennungen (etwa CalDAV oder Todoist) mit **Zugriffe prüfen** testen: Die Diagnose liest nur und
   legt nichts an. In einer Kundeninstanz stattdessen **Eigene Verbindungen prüfen** auf der
   Zielprofilseite wählen (seit 8.8.4).
4. Solche Änderungen ohne Anmeldung als Entwurf prüfen und übernehmen.

## Alle Verbindungen auf einer Seite

Seit 9.10.1 zeigt **Einstellungen → Verbindungen** jedes Postfach, jedes IServ-Konto sowie Kalender und
Aufgabenliste jedes Zielprofils mit Zustand, letzter Prüfung, Ziel und Umfang (etwa „Termine nach
Bestätigung eintragen“). Je Verbindung stehen die passenden Schritte bereit: **Jetzt prüfen** prüft lesend
genau diese Verbindung, **Google erneut verbinden** oder **Microsoft erneut verbinden** gilt nur für das
genannte Zielprofil, dazu **Ziel auswählen**, **Postfach bearbeiten** und **Zielprofil bearbeiten**. Zwei
Google-Profile lassen sich so getrennt prüfen und reparieren. In einer Kundeninstanz erscheinen nur die
eigenen Verbindungen; Betreiberseiten wie IServ-Einrichtung, Zugangsdaten und **Verbindungen prüfen**
bleiben auch bei direktem Aufruf gesperrt. Ziele mit Adresse zeigen nur den Servernamen.

## Ändern, deaktivieren und entfernen

| Vorhaben | Weg | Wirkung |
| --- | --- | --- |
| Postfacheinstellung ändern | Postfachseite, Reiter wählen, **Entwurf prüfen**, **Entwurf übernehmen** | zwischen Mailzyklen bzw. nach Neustart |
| Postfach entfernen | Postfachseite, **Postfach entfernen**, bestätigen | wird aus der Konfiguration entfernt; nach dem Neustart nicht mehr abgerufen |
| Postfach vorübergehend abschalten | in `config.yaml` `enabled: false` beim Postfach | nach Neustart |
| Zielprofil entfernen | Zielprofilseite, **Profil entfernen** | erst möglich, wenn kein Postfach es mehr verwendet („Verwendet von: …“) |
| IServ-Konto ändern, deaktivieren oder entfernen | IServ-Seite; die Änderung wird als Entwurf gespeichert | nach ausdrücklicher Übernahme des Entwurfs und Neustart |
| Zugangsdaten erneuern | **Einstellungen → Zugangsdaten** | Diagnose sofort, Mailabruf nach Neustart |

## Wenn etwas nicht klappt

Bei einem abgelehnten OAuth-Postfachzugang führt „Postfach erneut verbinden“ aus der
Warnung direkt zur Anmeldung des betroffenen Google- oder Microsoft-Postfachs.
Nach einer zwischenzeitlichen Änderung an Konfiguration oder Zugangsdaten den
Vorgang neu beginnen. Bei iCloud zunächst den vorgeschlagenen Namen vor `@` nutzen;
falls die Anmeldung scheitert, die vollständige iCloud-Adresse gemäß Anbieteranleitung testen.

**Eigene Verbindungen prüfen** (seit 8.8.4, auf **Postfächer** und **Zielprofile**) prüft lesend alle
eigenen Postfächer, Kalender und Aufgabenlisten. Je Verbindung steht danach seit 9.10.0 einer der vier
Zustände **Funktionsfähig**, **Eingeschränkt**, **Handlung nötig** oder **Ungeprüft** mit dem Grund, gleich
wie auf der Statusseite (siehe Alltagsbedienung, Verbindungsstatus). Es wird nichts angelegt oder gesendet. Nach einer Prüfung ist eine neue erst nach einigen Sekunden möglich.

| Lage | Nächster Schritt |
| --- | --- |
| „Es sind bereits … Postfächer eingerichtet.“ | Ein vorhandenes Postfach entfernen oder ändern |
| Prüfung meldet falsche Anmeldedaten | Benutzername meist die vollständige Adresse; bei Zwei-Faktor-Schutz ein App-Passwort verwenden |
| Ordner fehlt | Ordnernamen genau so eintragen, wie der Server sie meldet; die Prüfung zeigt die gefundene Liste |
| Ziel nicht erreichbar | **Zugriffe prüfen** (in einer Kundeninstanz **Eigene Verbindungen prüfen**); bei Google oder Microsoft die Anmeldung erneuern |
| Zielprofil lässt sich nicht entfernen | Unter „Verwendet von“ genannte Postfächer erst einem anderen Profil zuordnen |
