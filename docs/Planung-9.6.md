# Mailhelp 9.6 – Kundenzugang ohne Serverkonsole und PDF-Berichte

**Stand:** 10. Dezember 2026. **Status:** Umgesetzt, vollständig geprüft und als 9.6.1 deployt.
**Zielversion:** 9.6.

Die folgenden Abschnitte dokumentieren den Funktionsumfang. Umsetzung und
Betriebsgrenzen beschreibt [Version 9.6](Version-9.6.md): IMAP-Suchumfang,
PDF-/Einzelbild-/Textdarstellung und eingebettete Originale; bei abgebrochener
Einlösung wird ein neuer Einladungslink benötigt. Produktion, Demo und `kunde`
laufen auf 9.6.1; Einzelheiten und Rückkehr: [Betrieb](Betrieb.md).

Erneute Abnahme 9.6.1 einschließlich Regression der Einladungen in der Ersteinrichtung:
7255 Python-Tests und fünf getrennte Lasttests bestanden, 100 % Zeilen- und Branch-
Abdeckung. Anschließend 1045 Browserfälle bestanden, 234 übersprungen; vollständige
JavaScript-Abdeckung. Docker-Smoke ohne Netzwerk mit synthetischen Einladungen,
PDF-Erstellung, bytegenau eingebettetem Anhang und Sitzungsentzug erfolgreich.

## Prüfstand der lokalen Umsetzung 9.6.0

- Projektinterpreter Python 3.12.10 unter Windows; `python -m devtools.check full --workers 12`
  erfolgreich: 7254 Tests bestanden, ein Test übersprungen; anschließend fünf
  getrennte Lasttests bestanden. 47023 Anweisungen und 13140 Branches ohne Lücke,
  jeweils 100 % Abdeckung. Paketbau von Wheel und Quelldistribution erfolgreich.
- `python -m pytest ui_tests -n 6 --dist worksteal --no-cov` erfolgreich:
  1045 Fälle bestanden, 234 vorgesehene Kombinationen übersprungen. 100 % der
  JavaScript-Blöcke in allen elf überwachten Skripten einschließlich `invitation.js`.
  Python- und Browserabnahme wurden nacheinander ausgeführt.
- Ruff und mypy fehlerfrei. Synthetische Berichts-PDFs gerendert und visuell geprüft;
  Tests vergleichen eingebettete Originalanhänge bytegenau. Regressionen prüfen
  unter anderem HTML-Endstücke, namenlose Anhänge, leere Ordner bei Zeitablauf und
  ältere importierte Mails mit hohen UIDs beim vollständigen Stichtagsabgleich.
- Für den Browserlauf wurde WebKit v2336 mit dem Projektinterpreter installiert:
  `python -m playwright install webkit`. In der Sandbox wurde der zugängliche Cache
  `.test-tmp/playwright-96-browsers` über `PLAYWRIGHT_BROWSERS_PATH` verwendet.
  Der globale Windows-Browsercache war im Sandbox-Zugriff gesperrt.
- Vorhandene CSS-Änderungen wurden erhalten; die eingefrorenen HTML-Referenzen
  wurden ausschließlich auf deren aktuellen CSS-Dateihash abgeglichen. Der
  Lokalisierungsbestand und die rollengetrennte Hilfe sind nachgeführt.
- Dies war die lokale Abnahme vor dem angeforderten Push und Deployment. Der
  aktuelle 9.6.1-Stand mit erneuter Prüfung und Serverübernahme ist oben dokumentiert.

## Anlass und Ziel

Auf `kunde.inboxstride.de/anmelden` zeigt eine noch nicht gekoppelte Kundensitzung
„Code in der Konsole anzeigen“. Ist Telegram nicht eingerichtet, führt dieser Knopf
lediglich zu einer Anleitung für `mailhelp --pair` auf dem Host. Ein Kunde ohne
Serverkonsole kann sein Gerät so nicht selbst koppeln. Das vorhandene Web-Passwort
hilft nur, wenn der Kunde es bereits kennt. Die Anmeldung soll für eingeladene
Kunden vollständig im Browser möglich sein, ohne Hostzugriff und ohne allgemeine
Selbstregistrierung.

## Vorgeschlagener Ablauf

1. Ein angemeldeter Betreiber erstellt in der Kundeninstanz eine **Kundeneinladung**.
   Die Oberfläche zeigt einen einmaligen Einladungslink und dessen Ablaufzeit. Der
   Betreiber übermittelt den Link über einen bereits vereinbarten Kanal an den
   Kunden. Mailhelp verschickt ihn nicht ungefragt. Die bestehende Host- und
   Telegram-Kopplung bleibt als Betreiber- und Wiederherstellungsweg erhalten.
2. Der Kunde öffnet den Link auf seinem Gerät. Die Seite erklärt, für welche
   Instanz und welche Rolle die Einladung gilt. Nach ausdrücklicher Bestätigung
   wird genau eine Kundensitzung angelegt und die Einladung verbraucht. Weitere
   Geräte erhalten je einen neuen Link oder werden mit dem vorhandenen Web-Passwort
   angemeldet.
3. Die Anmeldeseite bietet „Mit Einladung anmelden“ und „Mit Web-Passwort
   anmelden“ an. Der Hinweis auf die Serverkonsole steht nur in der
   Betreiber-/Selbsthosting-Hilfe, nicht als primäre Kundenaktion. Ein abgelaufener
   oder bereits verwendeter Link führt zu einer verständlichen Aufforderung, beim
   Betreiber einen neuen anzufordern.

Ein per E-Mail zugestelltes Einmalpasswort wäre erst sinnvoll, wenn ein sicherer,
zuverlässiger Zustellkanal für die Kundenadresse eingerichtet und verifiziert ist.
Für 9.6 ist der einmalige Einladungslink der kleinere, unabhängig vom Mailabruf
funktionierende Schritt. Der Betreiber kann später einen Versandkanal ergänzen.

## Sicherheits- und Zustandsregeln

- Einladungen dürfen nur in einer gültigen Betreibersitzung mit CSRF-Schutz,
  Versionsprüfung und Idempotenzschlüssel erstellt und widerrufen werden. Eine
  Kundensitzung darf weder Einladungen noch Betreiberrechte erzeugen.
- Das Token wird zufällig und ausreichend lang erzeugt; im lesbaren JSON-Zustand
  liegt nur ein Prüfabdruck. Rohlinks und Token stehen weder in JSONL-Logs noch in
  Diagnosen, URLs anderer Seiten, Referrer-Headern oder Browser-Telemetrie.
  Die Einlöseseite setzt `Referrer-Policy: no-referrer` und `Cache-Control: no-store`.
- Ein Link gilt höchstens 10 Minuten, ist an Instanz und Kundenrolle gebunden und
  wird atomar genau einmal eingelöst. Parallele Einlösung, Wiederholung, Neustart,
  Ablauf und Widerruf werden eindeutig entschieden. Rate-Limits verhindern
  unbeschränkte Versuche; Fehlermeldungen verraten keine gültigen Token.
- Die neu angelegte Sitzung verwendet dieselben Schutzregeln wie bestehende
  Kundensitzungen (sichere Cookies, Ablauf, Geräteübersicht, Einzel- und
  Gesamtabmeldung). Einladung oder Anmeldung autorisieren keine externen
  Kalender- oder Aufgabenanlagen; dafür bleibt die versionsbezogene Bestätigung
  jedes Vorschlags zwingend.
- Das Web-Passwort wird weder angezeigt noch vom Server zurückgewonnen. Vergessene
  Passwörter werden über einen getrennt autorisierten Rücksetzweg behandelt.

## Berichtsfunktion: E-Mails eines Absenders als PDF

In der authentifizierten Weboberfläche kann ein Nutzer eine Absenderadresse und
einen Stichtag eingeben. Mailhelp sammelt alle E-Mails dieses Absenders ab
diesem Tag einschließlich aller Anhänge in einem einzigen PDF zum Herunterladen.

### Ablauf und Inhalt

1. Der Nutzer gibt die vollständige Absenderadresse und den Stichtag ein. Der
   Abgleich erfolgt gegen die Absenderadresse, nicht nur den Anzeigenamen. Der
   Stichtag gilt einschließlich ab 00:00 Uhr in der konfigurierten Zeitzone;
   maßgeblich ist der Empfangszeitpunkt der E-Mail.
2. Mailhelp durchsucht die für die Instanz eingebundenen Postfächer und Ordner,
   einschließlich bereits verarbeiteter E-Mails. Vor der Erstellung zeigt die
   Oberfläche den Suchumfang sowie die Anzahl gefundener E-Mails und Anhänge an.
   Nicht erreichbare Quellen werden ausdrücklich als Lücke ausgewiesen.
3. „PDF-Bericht erstellen“ erzeugt ein Dokument mit Inhaltsverzeichnis und
   chronologisch sortierten E-Mails. Jede E-Mail enthält Absender, Empfänger,
   Empfangszeitpunkt, Betreff und vollständigen Nachrichtentext. Anhänge werden
   eindeutig ihrer E-Mail zugeordnet. PDFs, Bilder und weitere unterstützte
   Dokumentformate werden als lesbare Seiten aufgenommen. Zusätzlich werden alle
   Originalanhänge als Dateien in das PDF eingebettet, damit auch nicht als Seiten
   darstellbare Formate vollständig enthalten bleiben. Ein Anhangsverzeichnis
   benennt Dateinamen und Darstellungsprobleme.
4. Der fertige Bericht lässt sich als eine PDF-Datei herunterladen. Bei fehlenden,
   beschädigten oder verschlüsselten Anhängen sowie Abruf- oder Konvertierungsfehlern
   wird die Unvollständigkeit sichtbar angezeigt und im Bericht dokumentiert;
   Inhalte dürfen nicht stillschweigend entfallen. Ohne Treffer erscheint eine
   verständliche Rückmeldung.

### Umsetzung und Abnahme der Berichtsfunktion

- Zugriff auf Suche, Erstellung und Download bleibt an die berechtigte Instanz
  und eine gültige Sitzung gebunden; die Sitzung wird beim Download erneut geprüft.
  Berichtserstellung erhält CSRF-Schutz. Temporäre Dateien werden nach einer
  festzulegenden Frist gelöscht; Mailinhalte und Anhänge gelangen nicht in Logs.
- Mailtexte und Anhänge bleiben nicht vertrauenswürdige Eingaben. Die Darstellung
  lädt keine externen Inhalte, führt keine Skripte oder Makros aus und konvertiert
  Anhänge isoliert mit begrenzten Ressourcen. Größen- und Zeitgrenzen sowie die
  Aufbewahrungsfrist werden in `config.yaml` konfiguriert und dokumentiert.
- Tests mit synthetischen E-Mails und simulierten Diensten prüfen Absenderabgleich,
  Stichtagsgrenze und Zeitzonen, mehrere Postfächer, bereits verarbeitete E-Mails,
  Reihenfolge, vollständige Texte, lesbare Anhangsseiten und eingebettete Originale.
  Hinzu kommen keine Treffer, fehlende oder defekte Anhänge, Abruffehler,
  Größenlimits, Wiederholung, Neustart, Bereinigung, abgelaufene Sitzungen und
  instanzfremde Downloadversuche. Für eigenen Anwendungscode gelten 100 % Zeilen-
  und Branch-Abdeckung.
- **Abnahme:** Für einen gewählten Absender und Stichtag enthält ein herunterladbares
  PDF alle passenden E-Mails einschließlich sämtlicher verfügbarer Originalanhänge.
  Darstellbare Anhänge sind zusätzlich als Seiten lesbar. Fehlende Inhalte und
  unvollständig durchsuchte Quellen sind eindeutig erkennbar. Spezifikation,
  Anleitung, Konfigurationsbeispiele, README und CHANGELOG werden zur Umsetzung
  aktualisiert. Die Funktion ist lokal in 9.6.0 umgesetzt; ein produktiver Rollout
  ist nicht Bestandteil dieses Prüfnachweises.

## Umsetzung und Abnahme des Kundenzugangs

1. Bestehende Pairing-, Passwort-, Rollen- und Sitzungsmodelle prüfen; Einladungs-
   zustand und atomaren Einlösevorgang spezifizieren. Rückkehr zu 9.5 muss
   Einladungszustand ignorieren können, ohne bestehende Sitzungen zu beschädigen.
2. Betreiberansicht zum Erstellen und Widerrufen, Kundenseite zum Einlösen sowie
   klare deutsche und englische Texte implementieren. Anleitung, Spezifikation,
   Konfigurationsbeispiele, README und CHANGELOG aktualisieren.
3. Tests mit synthetischen Token und simulierten Diensten: Erfolg, fehlende
   Berechtigung, CSRF, Versionskonflikt, Wiederholung, gleichzeitige Einlösung,
   Ablauf, Neustart, Widerruf und Rollenabgrenzung. Nachweisen, dass Token und
   Zugangsdaten nicht protokolliert werden und die bestehende Bestätigungspflicht
   für externe Schreibaktionen unverändert greift. 100 % Zeilen- und
   Branch-Abdeckung für eigenen Anwendungscode einhalten.
4. Vor einer Serverübernahme die vollständige lokale Python- und Browsersuite
   nacheinander ausführen. Deployment und erfolgreiche Serverprüfung mit
   Host-Updates, Handbuch, Vorlagen, Betriebsnachweis und Serverkopie der
   Dokumentation gemäß `AGENTS.md` durchführen.

**Abnahme:** Ein Kunde ohne Konsole und ohne Telegram kann nach einer Einladung
vom Betreiber ein neues Gerät im Browser anmelden. Eine fremde oder verbrauchte
Einladung erteilt keinen Zugriff. Die bisherige Betreiberanmeldung funktioniert
weiterhin. Keine Planungsaussage beschreibt die Funktion als bereits ausgeliefert.
