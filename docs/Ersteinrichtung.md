# Ersteinrichtung

Ab 8.1 vereinfacht die Anbieterauswahl den Postfachschritt: E-Mail-Adresse eingeben,
Mailanbieter auswählen oder erkennen lassen und **Anbietereinstellungen laden**
wählen. Dies lädt nur lokale Vorlagen und verbindet noch kein Postfach. Server,
Port und TLS bleiben anschließend manuell bearbeitbar. Hinweise des Anbieters zu
IMAP-Freischaltung und App-Passwörtern beachten.

Gmail und Microsoft benötigen eine eigene Postfachfreigabe. Die Links
**Google-Postfach verbinden** und **Microsoft-Postfach verbinden** führen zur Anmeldung,
danach zu lesender Ordnerprüfung und ausdrücklicher Übernahme. Der Betreiber muss
zuvor die jeweilige App registrieren und freischalten. Kalenderfreigaben ersetzen
diesen Zugang nicht. Ohne Registrierung ist der Ablauf kontrolliert gesperrt.

Geprüft für Mailhelp 11.0. Diese Anleitung führt von einem leeren Verzeichnis bis zum ersten
geprüften Vorschlag. Sie gilt für Windows 11 und Linux; Abweichungen für Docker sind markiert.

**Ziel:** Mailhelp läuft, ist im Browser erreichbar, liest ein Postfach, hat eine KI-Anbindung
und kennt Kalender und Aufgabenliste. Eine externe Eintragung geschieht erst nach deiner
ausdrücklichen Bestätigung.

## Voraussetzungen

- Python 3.12 (Windows: `py -3.12`, Linux: `python3.12`) oder Docker mit Compose.
- Zugangsdaten eines IMAP-Postfachs (Server, Port, Benutzername, Passwort oder App-Passwort).
- Ein Schlüssel für OpenRouter **oder** ein lokal laufender Ollama-Server.
- Optional: Zugänge zu Google Kalender/Todoist, Outlook/Microsoft To Do oder einem
  CalDAV-Server; optional ein Telegram-Bot mit deiner Benutzer- und Chat-ID.

## 1. Installieren

**Windows 11** (PowerShell im Mailhelp-Verzeichnis):

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.lock
.venv\Scripts\python -m pip install --no-deps -e .
```

**Linux:**

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
.venv/bin/python -m pip install --no-deps -e .
```

**Docker:** keine Installation nötig; weiter mit Schritt 2.

## 2. Starten und den Terminal-Code ablesen

Ohne `config.yaml` startet Mailhelp den geschützten Einrichtungsassistenten.

- Windows: `.venv\Scripts\mailhelp --config-directory .`
- Linux: `.venv/bin/mailhelp --config-directory .`
- Docker: `docker compose -f compose.setup.yaml up --build`

**Ergebnis:** Das Terminal zeigt einen Einmalcode und die Adresse `http://localhost:8765`.
Fehlt der Code, mit `mailhelp --pair --config-directory .` einen neuen anfordern (Docker:
`docker compose exec mailhelp mailhelp --pair --config-directory /config`).

## 3. Im Browser koppeln

1. `http://localhost:8765/einrichtung/start` öffnen.
2. Den Code in **Code aus der Mailhelp-Konsole** eingeben und **Gerät koppeln** wählen.

**Ergebnis:** Die Seite „Mailhelp einrichten: Web-Zugang und Zeitzone“ erscheint (Schritt 1 von 5).

## 4. Assistent durchlaufen

Jeder Schritt hat **Prüfen** und **Speichern und weiter**; über die Schrittliste kommst du jederzeit
zurück. **Prüfen** testet die eingegebenen Werte und speichert nichts. Das Ergebnis steht über dem
Formular: bei einem Problem Ursache, betroffenes Feld (mit Link dorthin) und konkrete Schritte zur
Lösung. Die eingegebenen Werte bleiben stehen, Passwörter werden nie wieder angezeigt. Passwortfelder
bleiben leer angezeigt: **Leer: gespeicherten Wert behalten**. Höchstens zehn Prüfungen pro Minute
sind möglich, um Kontosperren beim Mailanbieter zu vermeiden.

**Fortschritt (ab 9.10.4):** Über dem Formular stehen der erledigte Anteil in Prozent und alle Schritte mit
ihrem Stand: **erledigt**, **gespeichert, noch nicht geprüft** oder **offen**; der aktuelle Schritt ist
markiert. Ein Schritt mit Verbindung (Postfach, KI-Anbieter, Kalender und Aufgaben) gilt erst als erledigt,
wenn seine gespeicherten Werte geprüft wurden. Ändert sich danach ein Wert, zählt die Prüfung nicht mehr.
100 % erscheinen deshalb erst nach allen erforderlichen Prüfungen, etwa über **Alles prüfen**. Brichst du
ab – auch eine Google- oder Microsoft-Anmeldung –, bleiben gespeicherte Schritte erhalten; nach einem
Neustart geht es beim nächsten offenen Schritt weiter.

1. **Web-Zugang und Zeitzone:** **Zeitzone** prüfen (z. B. `Europe/Berlin`) und ein
   **Web-Passwort (mindestens 12 Zeichen)** vergeben.
2. **Postfach:** **IMAP-Server**, **Port**, **Verschlüsselung** (`ssl` meist Port 993,
   `starttls` meist 143), Benutzername (`IMAP_USERNAME`) und Passwort (`IMAP_PASSWORD`)
   eintragen und **Prüfen** wählen. Danach **Posteingang** und **Entwurfsordner** aus der
   gefundenen Ordnerliste wählen.
3. **KI-Anbieter:** `openrouter` mit `OPENROUTER_API_KEY` oder `ollama` mit
   **Ollama-Adresse (HOST:PORT)**; **Prüfen** wählen.
4. **Kalender und Aufgaben:** **Kalenderdienst** und **Aufgabendienst** wählen und die passende
   Kennung eintragen (**Google-Kalender-ID**, **Todoist-Projekt-ID**, **CalDAV-Kalenderadresse**,
   **CalDAV-Aufgabenadresse**, **Outlook-Kalender-ID**, **Microsoft-To-Do-Liste**). Für Google und
   Microsoft stehen **Google verbinden** bzw. **Microsoft verbinden** bereit. Ohne Aufgabenliste wählst du
   **Kein Aufgabendienst** (ab 9.10.4): Dann werden nur Termine vorgeschlagen, die Prüfung testet nur den
   Kalender, und die Schrittliste zeigt „Aufgaben übersprungen: kein Aufgabendienst“. Einzelheiten:
   [Einstellungen, Abschnitt Ziele](Web-Einstellungen.md#ziele).
5. **Abschluss:** **Alles prüfen** zeigt jeden Schritt mit ✓ oder ✗ und einem Link dorthin.
   **Konfiguration speichern und Normalbetrieb starten** ankreuzen und **Speichern und starten**
   wählen. Schlägt dabei eine Prüfung fehl, erscheint dieselbe Übersicht und nichts wird aktiviert.

**Ergebnis:** „Einrichtung abgeschlossen“. `config.yaml` und `.env` sind gespeichert; die
Zugangsdaten stehen nur in `.env`.

**Kundeninstanz (ab 9.3):** Betreibt Inboxstride die Instanz für dich (Kundeninstanz oder kostenloser
Testaccount), hat der Assistent nur vier Schritte: Web-Zugang und Zeitzone, Postfach, Kalender und Aufgaben,
Abschluss. Einen KI-Schlüssel oder KI-Anbieter gibst du nicht ein; den KI-Zugang stellt der Betreiber bereit.
Google, Microsoft und Notion verbindest du über **Mit Google verbinden** usw., ohne eigene Client-Daten. Meldet
der Abschluss „Der Betreiber muss den KI-Zugang dieser Instanz noch einrichten“, bleiben deine Angaben gespeichert;
nach der Rückmeldung des Betreibers schließt du die Einrichtung einfach erneut ab.

## 5. Anmelden und Verbindungen prüfen

1. `http://localhost:8765/anmelden` öffnen und mit dem Web-Passwort anmelden. Weitere Geräte
   koppelst du mit **Code per Telegram senden** (bei aktivem Telegram) oder einem neuen
   Terminal-Code.
2. **Einstellungen → Verbindungen prüfen** öffnen: Die Prüfungen lesen nur und ändern nichts.
3. Unter **Status** siehst du den letzten Kontakt je Dienst; das Postfach erscheint nach dem
   ersten Mailabruf.

## 6. Gespeicherten und aktiven Stand erkennen

In **Einstellungen** steht bei jeder Einstellung „aktiv“ oder „gespeichert – wirkt erst nach
einem Neustart“ bzw. „… an der nächsten sicheren Stelle“. Neustart: **Einstellungen →
Mailhelp neu starten**.

## 7. Erster Testfall

1. Eine Mail mit einer klaren Bitte an dich selbst senden, z. B. „Bitte bis Freitag das
   Formular zurückschicken.“
2. Nach dem nächsten Abruf erscheint unter **Offen** ein Vorschlag mit Beleg.
3. **Als Aufgabe anlegen** (bei Terminen **Im Kalender anlegen**) wählen. Mailhelp meldet erst „Gespeichert – der Eintrag wird beim Anbieter
   geprüft“ und nach dem Kontrollabruf „Angelegt und geprüft“.

Für einen Durchlauf ohne echte Eintragung `test_mode: true` setzen: Bestätigungen werden dann
nur simuliert.

## Wenn etwas nicht klappt

| Meldung oder Lage | Nächster Schritt |
| --- | --- |
| „Mailhelp läuft bereits …“ | Laufende Instanz über **Einstellungen → Mailhelp beenden** oder Strg+C beenden |
| Code abgelaufen oder vergessen | `mailhelp --pair --config-directory .` |
| Postfachprüfung scheitert | Die Meldung über dem Formular nennt Ursache und Feld; siehe die Tabelle unten |
| Web-Passwort vergessen | Am Rechner `mailhelp --reset-web-password --config-directory .` |
| Docker: Dateirechte unter Linux | `mkdir -p data logs` und `sudo chown 65532:65532 data logs` |

### Häufige Meldungen beim Prüfen (ab 6.1)

**Prüfen** nennt bei einem Problem die Ursache, das betroffene Feld und konkrete Schritte. Die
häufigsten Fälle:

| Meldung | Was meist hilft |
| --- | --- |
| Der IMAP-Server ist unter diesem Namen nicht bekannt. | Schreibweise prüfen, nur den Servernamen ohne `https://` eintragen |
| Der IMAP-Server antwortet auf diesem Port nicht. | Port 993 mit `ssl` oder 143 mit `starttls`; Firewall prüfen |
| Port und Verschlüsselung passen nicht zusammen. | 993 gehört zu `ssl`, 143 zu `starttls` |
| Der Server hat die Anmeldung abgelehnt. | Vollständige E-Mail-Adresse als Benutzername; bei Zwei-Faktor-Anmeldung ein App-Passwort; IMAP im Webmail freischalten |
| Der angegebene Posteingang wurde nicht gefunden. | Einen der genannten Ordner wählen, meist `INBOX` |
| OpenRouter hat den Schlüssel nicht angenommen. | Schlüssel vollständig kopieren (beginnt mit `sk-or-`) |
| Für diesen Schlüssel ist kein Guthaben oder Limit mehr übrig. | Guthaben aufladen oder Limit erhöhen |
| Ollama antwortet unter dieser Adresse nicht. | `ollama serve` starten; aus Docker `http://host.docker.internal:11434` |
| Die Google-Freigabe ist abgelaufen oder wurde widerrufen. | **Google verbinden** erneut ausführen (im Testmodus der Google-App nach 7 Tagen nötig) |
| Die Google Calendar API ist für das Google-Projekt deaktiviert. | In der Google Cloud Console die Calendar API aktivieren |
| Kalender, Liste oder Projekt wurde nicht gefunden. | Kalender auswählen bzw. Todoist-Projekt-ID prüfen |
| Zu viele Prüfungen in kurzer Zeit. | Eine Minute warten (Schutz vor Kontosperren beim Mailanbieter) |

Weiter: [Konten verwalten](Konten-verwalten.md), [Einstellungen](Web-Einstellungen.md).
