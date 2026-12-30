# Mailhelp

<p align="center">
  <img src="src/mailhelp/assets/logo.png" alt="Mailhelp" width="280">
</p>

Mailhelp analysiert E-Mails und erstellt überprüfbare Vorschläge für Aufgaben und
Termine. Die Freigabe erfolgt über Telegram oder die authentifizierte Weboberfläche.
Erst eine ausdrückliche Bestätigung der jeweiligen Vorschlagsversion erlaubt das
Schreiben in den Kalender oder die Aufgabenliste.

Die Anwendung läuft lokal unter Windows 11 oder als Docker-Dienst unter Linux.
Für die KI-Auswertung verwendet sie OpenRouter; ein experimenteller Betrieb mit
einem lokalen Ollama-Server ist ebenfalls verfügbar.

**Version:** 11.0.8 · **Python:** 3.12.x · **Lizenz:** MIT

**[Version 11.0](docs/Release-11.0.md)** · Gesamtabnahme von 38 Funktionen seit 10.0, mit Upgradeprobe, Grenzen und Rückkehrverfahren. 11.0.1 führt offene Mails nach dem Update von 10.0 bis 10.1 ohne Unterbrechung weiter. 11.0.3 wechselt auf DeepSeek V4.1 Flash 1214 und Jev 1.16 und wiederholt am Ausgabelimit abgebrochene Zusammenfassungen mit größerem Budget. 11.0.5 zeigt im Status nur noch Ordner mit Verarbeitungslücken oder unvollständiger Prüfung, die übrigen zum Aufklappen. 11.0.7 beurteilt die Relevanz auch nach dem Text der Anhänge und zeigt vergangene Daten nicht mehr als Frist; diese Version läuft seit dem 30.12.2026 auf dem Server ([Betriebsnachweis](docs/Betrieb.md)).

**[Version 10.11](docs/Release-10.11.md)** · Kundenrechte, getrennte Wiederherstellung zweier Instanzen und Upgrade geprüft. Mails, Dokumente und Suchtreffer erscheinen nur, solange ihr Postfach oder IServ-Konto eingerichtet ist.

**[Version 10.10](docs/Release-10.10.md)** · Vermiedene KI-Aufrufe, Hinweise auf hohen Verbrauch und langsame Schritte, Modellwahl nach Schwierigkeit. [Bedienung](docs/Bedienung.md#verbrauch-einsparungen-und-langsame-schritte)

**[Version 10.9](docs/Release-10.9.md)** · Absenderhinweise, KI-Nachweise und persönlicher ZIP-Export. [Bedienung](docs/Bedienung.md#datenschutz-und-export)

**10.8.0** [Prüfbericht und Rückkehr für 10.8](docs/Release-10.8.md). Über Suche → Dokumentenarchiv lassen sich Dateiname, Typ, Mail, Eingangsdatum und erfolgreich gelesener Text durchsuchen. Jede Quelle öffnet ihre eigene Mail, Vorschau und verfügbare Originaldatei. Nach Entfernung des Mailinhalts entfällt der Zugriff. Es entsteht keine zweite Kopie.

**10.8.1** Die Einträge unter document_categories in topics.yaml liefern Kategorien und Suchbegriffe. Genau eine passende Kategorie zeigt ihren Textbeleg. Bei mehreren Treffern bleibt die Auswahl offen. Bestätigte Korrekturen bleiben für die Fassung in web-documents.json erhalten.

**10.8.2** Gleiche SHA-256-Prüfsummen gespeicherter Originale zeigen weitere Quellen. Eine gemeinsame Referenz, Vertragsnummer, Formularnummer oder ein Aktenzeichen bietet den Vergleich mit Quelle und Datum an. Nur eine ausdrückliche Auswahl setzt die gültige Fassung.

**10.8.3** Aufgaben, Terminvorschläge und eindeutig zugeordnete Kalendereinträge öffnen die Dokumentauswahl. Interne Bezüge gelten je Fassung und Ziel. Eine höhere Versionsnummer bietet einen Wechsel an. Erst die bestätigte Auswahl ersetzt den Bezug. Kein Anhang oder Link gelangt zum Anbieter.

**10.8.4** Die Dokumentansicht zeigt Vertragsklauseln und berechnet bei eindeutigen Angaben einen lokalen Prüftermin. Feste Stichtage und relative Fristen vor Vertragsende werden mit Rechenweg angezeigt. Abweichende Fassungen erfordern eine neue Auswahl. Es erfolgt weder Versand noch Kalenderanlage.

Version 10.7.6 schließt 10.7 mit der gemeinsamen Abnahme von Startseite, Suche und Ansicht ab ([Bericht](docs/Release-10.7.md)).

Version 10.7.5 bietet eine vereinfachte Ansicht mit kurzem Menü und zugeklappten Fachdetails an.

Version 10.7.4 speichert Suchen unter eigenem Namen und grenzt sie auf feste oder mitlaufende Zeiträume ein.

Version 10.7.3 ordnet die Suche nach Relevanz, verzeiht Tippfehler und zeigt sinngleiche Mails als eigene Trefferart.

Version 10.7.2 stellt die Startseite aus persönlichen Karten zusammen, mit Vorschau und Weg zurück zur Standardansicht.

Version 10.7.1 lässt dich die Navigation auf Desktop und Telefon in eine eigene Reihenfolge bringen.

Version 10.7.0 bietet unter „Ansicht“ eine helle, dunkle oder automatische Darstellung, die je Anmeldung auf allen Geräten gilt.

Version 10.6.6 schließt 10.6 mit der gemeinsamen Abnahme von Kalender und Terminvorbereitung ab ([Bericht](docs/Release-10.6.md)).

Version 10.6.5 öffnet zu einem Kalendereintrag die Terminvorbereitung mit Änderungen, offenen Aufgaben, zugehörigen Mails und Unterlagen und führt zurück zum selben Tag.

Version 10.6.4 legt die Grundlage der Terminvorbereitung: Kalendereinträge werden über Konto, Kalender und Kennung den Mails zugeordnet, die sie belegen.

Version 10.6.3 ergänzt den Kalender um die Monatsansicht mit Tageslisten, Wechsel zwischen Woche und Monat und einer Darstellung für das Handy.

Version 10.6.2 bringt den Kalender (/kalender): jede Woche mit den Terminen deiner verbundenen Kalender und den Vorschlägen aus deinen Mails, mit Filter und klarer Kennzeichnung, was beim Anbieter steht und was erst vorgeschlagen ist.

Version 10.6.1 liest die verbundenen Kalender für einen ganzen Zeitraum und unterscheidet je Kalender vollständige, unvollständige und ausgefallene Antworten; fehlerhafte Google-Antworten gelten in Tagesvorschau und Briefing nicht mehr als freier Tag.

Version 10.6.0 legt die Grundlage für den Wochen- und Monatskalender der Reihe 10.6 (docs/Planung-10.6.md): Zeiträume, Tagesbelegung und Sichtbarkeit werden ohne Netzwerkzugriff berechnet; sichtbar wird der Kalender mit 10.6.2.

Version 10.5.6 prüft 10.5 mit einem echten Modelllauf (docs/Release-10.5.md): Das Qualitätsgate besteht unverändert; die Beleglage meldet keine Fehlalarme mehr bei Zeitspannen, ersetzten Uhrzeiten und weitergeleiteten Mailköpfen (7 → 3 Widersprüche, die verbliebenen sind die bekannte Grenze), und Teilschritte, die nur die Aufgabe wiederholen, entfallen.

Version 10.5.5 schließt die Reihe 10.5 mit einer gemeinsamen Abnahme ab (docs/Release-10.5.md): Ein gemischter deutsch-englischer Beispielbestand, ausgewertet mit dem Stand von 10.4 und mit den neuen Regeln, ergibt 6 statt 1 von 6 gefundenen Archivfragen, Teilschritte für 3 statt 1 Aufgabe ohne unbelegten Schritt und keine falsche Zuordnung durch das Kontextwissen. Eine Verbesserung mit einem echten Modell ist damit nicht nachgewiesen.

Version 10.5.4 wertet unter Lernen → Vorschläge aus, wie oft du Datum, Uhrzeit, Ort, Frist oder Titel der KI-Vorschläge korrigierst – mit Fallzahl und Nenner.

Version 10.5.3 durchsucht das Mailarchiv auch nach Bedeutung: Eine Frage nach der Exkursion findet die Mail über den Klassenausflug – lokal über ein deutsch-englisches Wortfeld, ohne KI.

Version 10.5.2 bringt das Kontextwissen (/kontext): Bestätigte Personen, Einrichtungen und Projekte mit ihren Abkürzungen ergänzen Vorschläge und Archivfragen um eine Quelle – nur, was du freigibst, und ohne eine Angabe der Mail zu ändern.

Version 10.5.1 schlägt Teilschritte auch aus Fließtext vor: Reiht ein Satz mehrere Tätigkeiten aneinander, zeigt die Karte sie als Teilschritte und nennt vor der Freigabe, wie der Zieldienst sie anlegt.

Version 10.5.0 zeigt auf jeder Vorschlagskarte die Beleglage je Angabe: Datum, Uhrzeit, Ort und Frist sind als ausdrücklich genannt, abgeleitet, widersprüchlich, nicht genannt oder von dir eingetragen gekennzeichnet, mit der belegenden Textstelle auf Abruf.

Version 10.4.2 schließt die Reihe 10.4 mit einer gemeinsamen Abnahme ab (docs/Release-10.4.md): Zwei gleichnamige Projekte bleiben durch Verschieben, Erledigen und Entfernen einer Quelle hindurch getrennt, und Projekt, Vorgang, Woche und Erinnerungen zeigen dieselben Fristen.

Version 10.4.1 erkennt Projekte: Vorgänge eines Postfachs mit derselben Projektnummer oder demselben Aktenzeichen werden mit ihren Quellen als Projekt vorgeschlagen (`/projekte`), lassen sich benennen, bestätigen, ablehnen und korrigieren und zeigen gemeinsame Fristen, ohne Rechte auf andere Postfächer zu erweitern.

Version 10.4.0 bündelt Mails, Aufgaben, Termine und Vorschläge eines Anlasses als Vorgang (`/vorgaenge`) mit offenen Punkten, nächster Frist, nächstem Termin und Zuständigkeit; Mails desselben Gesprächs werden zum Zusammenführen vorgeschlagen, Zuordnungen lassen sich lösen, trennen und zusammenführen, ohne einen Eintrag zu ändern.

Version 10.3.3 schließt die Reihe 10.3 mit einer gemeinsamen Abnahme ab (docs/Release-10.3.md): Nach dem Widerruf der Freigabe gesendeter Nachrichten zeigen Vorschlagskarte, Telegram, Vorschlagsabgleich und Archivantworten keine Stelle daraus mehr, und neue Analysen erhalten sie nicht.

Version 10.3.2 übernimmt eine eindeutig zugeordnete Korrektur desselben Absenders als neue Fassung mit bisherigem und neuem Wert samt Quellen, legt unklare oder fremde Korrekturen zur Entscheidung vor und lässt sich von einem späteren Zitat des alten Texts nicht zurücksetzen.

Version 10.3.1 gibt der Analyse den verfügbaren Mailverlauf mit Sprecher, Quelle und Version mit, sobald die Promptvorlagen ihn erklären; Vorschläge nennen den Beitrag, aus dem ihr Beleg stammt, die Mailseite Umfang und Lücken des Verlaufs.

Version 10.3.0 bezieht auf ausdrückliche Freigabe je Postfach eigene gesendete Nachrichten in den Mailverlauf ein: nur lesend, nur eigene Adressen, ohne Entwürfe und doppelte Kopien; ein Widerruf sperrt sie sofort.

Version 10.2.2 schließt die Reihe 10.2 mit einer gemeinsamen Abnahme ab (docs/Release-10.2.md).

Version 10.2.1 zeigt unter /woche heute und die sechs folgenden Tage mit Terminen, Aufgaben, Rückmeldefristen und Wiedervorlagen; Überfälliges und Datenlücken stehen gesondert.

Version 10.2.0 erinnert unter /wiedervorlage an offene Mails, Aufgaben und Termine nach eigenen Stufen je Art und Wichtigkeit, auch über Ruhezeiten und Neustarts hinweg ohne Doppelzustellung. Erinnerungen bleiben lokal.

Version 10.1.6 speichert die Warnfrist und bündelt Ausfallmeldungen je Zielprofil. Die Hilfe beschreibt die neuen Prüfungen in beiden Sprachen.

Version 10.1.5 bietet für belegte Google-Terminänderungen innerhalb des Entfernungsfensters eine separat zu bestätigende Korrektur an. Fehlende Belege oder ein abweichender Anbieterstand sperren die Rücknahme.

Version 10.1.4 warnt nach standardmäßig 30 Minuten über die aktivierten Kanäle für Betriebsprobleme. Die Zustellhistorie schützt vor Wiederholungen.

Version 10.1.3 bündelt aktuelle Störungen unter /probleme. Status und Banner führen zur Übersicht oder zum betroffenen Fall mit rollenabhängigen Lösungswegen.

Version 10.1.2 vergleicht beim IMAP-Abruf sichtbare UIDs ab der Startgrenze mit ausstehenden Nachrichten und lokalen Nachweisen. Der Status meldet Lücken ohne automatische Neuanalyse.

Version 10.1.1 zeigt pro Mail die letzten 50 Verarbeitungsversuche mit Zeiten, KI-Datenarten und Wiederverwendung innerhalb der Verlaufsfrist.

Version 10.1.0 prüft unter Verbindungen aktive Postfächer einzeln oder nacheinander und zeigt je Konto den letzten Erfolg, Anmelde- und Ordnerfehler sowie Zeitüberschreitungen.

Version 10.0.2 dokumentiert den geprüften Wechsel auf 10.0.0 für Produktion, Demo und Kundeninstanz sowie Sicherungen und Rückkehr auf 9.12.4.

Version 10.0.1 dokumentiert die Serverbereinigung vom 21.12.2026 (alte Images, Releases und Einzelsicherungen,
Systemprotokoll auf 200 MB begrenzt).

Version 10.0.0 bündelt 34 Funktionen für stabilere Verbindungen, einfachere Bedienung, KI-Analysen, Kalender und Aufgaben, Kostenkontrolle und Datenschutz. Der [Releasebericht](docs/Release-10.0.md) enthält Abnahme, Upgradehilfe und Rückkehrverfahren.

Version 9.14.3 prüft die gemeinsame Versionsbindung von Telegram und Web, Sitzungsentzug und manipulierte Eingaben für beide Rollen und Sprachen.

Version 9.14.2 prüft den direkten und schrittweisen Wechsel ab 9.8.13, den Neustart bei Migrationen und die Wiederherstellung mit externem Ergebnisabgleich.

Version 9.14.1 dokumentiert die Prüfung des Datenschutz-Dashboards und beider Löschgrenzen im [Releasebericht](docs/Release-9.14.md).

Version 9.14.0 zeigt unter Einstellungen → Daten und Datenschutz → Gespeicherte Daten und Löschfristen den Bestand je Postfach, fällige Löschungen und geschützte Vorgänge. Kunden öffnen die Ansicht unter Konto und Verbrauch. Die Seite /datenschutz ist nur lesend. Archivantworten und wiederverwendete Analysen werden gegen die erhaltenen Quellen geprüft.

Version 9.13.5 dokumentiert die Auslieferung von 9.12.4 auf Produktion, Demo und `kunde` am 20.12.2026 samt
aktueller Produktions-`prompts.yaml`.

Version 9.13.4 prüft Vorfilter, Wiederverwendung und Abrechnung mit einem synthetischen Monatsbestand. Die Messwerte, Grenzen und Rückkehrschritte stehen im [Releasebericht](docs/Release-9.13.md).

Version 9.13.3 zeigt unter Status den letzten gespeicherten Abruf je Postfach mit Laufkennung, Stand und absoluten Zählern. Offene Verarbeitung, Warten auf Entscheidungen und Fehler bleiben getrennt.

Version 9.13.2 zeigt unter Verbrauch den bisherigen Wert plus Tagesmittel, Minimum und Maximum für die verbleibenden Tage. Unvollständige Daten und Bewertungswechsel sind markiert. Nur Betreiber im Kundenmodus sehen die Anbieterkosten.

Version 9.13.1 verwendet bis zu 4096 Verweise je Worker auf unveränderte Analyseschritte im selben Postfach. Löschung, geänderte Eingaben und bewusste Neuanalysen verhindern Treffer. Ein Neustart leert den Index. Freigaben bleiben getrennt.

Version 9.13.0 prüft unter Kopfzeilen-Vorfilter die Kombination aus List-Id, List-Unsubscribe und Precedence bulk zuerst im Probelauf. Erst nach Aktivierung werden KI-Aufrufe eingespart. VIP und Ausnahmen bleiben vorrangig. Über aus lässt sich die Regel zurücknehmen.

Version 9.12.4 schließt die Reihe 9.12 mit einer gemeinsamen Abnahme ab (Kalendertag, ähnliche Termine,
Erinnerungen nach Terminart, Teilschritte).

Version 9.12.3 gliedert Aufgaben in Teilschritte: Google Tasks und Todoist erhalten Unteraufgaben, andere Dienste
eine Liste im Aufgabentext; nach einem Abbruch folgen nur die fehlenden Schritte.

Version 9.12.2 schlägt Erinnerungen nach Terminart vor – ganztägige Termine am Vortag um 18:00 Uhr – und lässt
sie im Bearbeitungsbereich ändern oder entfernen.

Version 9.12.1 erkennt Termine, die im Kalender anders heißen, als möglichen Treffer mit nachvollziehbaren
Gründen; du entscheidest mit **Trotzdem anlegen** oder **Schon im Kalender**.

Version 9.12.0 zeigt vor der Übernahme eines Termins den Kalendertag des Ziels: vorhandene Einträge,
Überschneidungen und Zeitumstellung, fremde private Termine nur als belegt. Datum, Uhrzeit und Ziel lassen sich
vorab ausprobieren, ohne dass etwas eingetragen wird.

Version 9.11.8 dokumentiert die Auslieferung von 9.11.7 auf Produktion, Demo und `kunde` am 19.12.2026.

Version 9.11.7 gibt nach geprüften Modellläufen die Promptvorlagen frei: Persönliche KI-Anweisungen wirken jetzt
auf die Analyse neuer Mails, und Fragen zum Mailarchiv erhalten zusätzlich eine zusammenfassende KI-Antwort mit
Quellen. Außerdem sieht die KI jetzt die An- und Cc-Zeile einer Mail und erkennt so den eigenen Einsatz in Dienst-
und Aufsichtsplänen zuverlässig.

Version 9.11.6 schließt die Reihe 9.11 mit der gemeinsamen Abnahme ab: Einladung, Verschiebung und Absage
derselben Veranstaltung ergeben den jüngsten gültigen Stand mit Quelle; eine Löschanweisung in einer Mail bleibt
wirkungslos.

Version 9.11.5 beantwortet Fragen zum eigenen Mailarchiv unter `/archivfragen` (Link aus der Suche): nur aus
erlaubten Postfächern und Zeiträumen, mit Mailbelegen, Datum, Verschiebungen und Absagen; ohne Beleg bleibt die
Frage offen. Seit 9.11.7 fasst die KI die Belege zusätzlich zu einer Antwort mit Quellen zusammen.

Version 9.11.4 schlägt unter **Lernen → Absender-Regeln** Regeln aus wiederholten
Korrekturen und Ablehnungsgründen vor – mit Stichprobe, Gegenbeispielen und der in einem getrennten
Prüfzeitraum gemessenen Wirkung. Aktiv wird nur, was du aktivierst; Aktivierung und Rücknahme stehen im Protokoll.

Version 9.11.3 bringt persönliche KI-Anweisungen je Postfach unter **Einstellungen → KI-Anweisungen**: mit
Fassungen, Vorschau, Ausschalten und Rückkehr; sie erteilen keine Freigabe, und Widersprüche werden angezeigt.
Seit 9.11.7 gehen sie an die KI.

Version 9.11.2 macht nur ausdrückliche Absagen zum Vorschlag, einen Termin abzusagen: Zitate und persönliche
Teilnahmeabsagen löschen nichts, die Absage einer Einladung betrifft genau den angelegten Eintrag (bei Serien nur
den Termin), ein schon entfernter Termin wird nicht zweimal gelöscht, und die Karte nennt die Folgen vor der
Bestätigung.

Version 9.11.1 ordnet eine geänderte Kalendereinladung dem bestehenden Termin zu (UID, Fassung, Serieninstanz),
lässt eine ältere Fassung nichts überschreiben und zeigt bisherigen und neuen Termin mit Zeitzone nebeneinander.

Version 9.11.0 erkennt zusammengehörige Mails über ihre Kopfzeilen und zeigt auf der Mailseite die Karte
**Mailverlauf**: jede Mail des Gesprächs mit Link, Grund der Zuordnung und ihrem eigenen Text, ohne Zitate
und ohne gelöschte Mails.

Version 9.10.11 dokumentiert die Inbetriebnahme von 9.10.10 auf Produktion, Demo, `kunde` und dem
Anmeldedienst am 19.12.2026 samt Host-Update; der Anwendungscode entspricht 9.10.9.

Version 9.10.10 schließt die Reihe 9.10 mit einer gemeinsamen Browserabnahme ab (erster Login bis
geänderter Vorschlag, zwei Sitzungen, Kundenrolle); der Anwendungscode entspricht 9.10.9.

Version 9.10.9 lässt Titel, Datum, Uhrzeit und Ziel eines Vorschlags direkt auf seiner Karte ändern
(**Bearbeiten**), mit Fehlern am Feld; Speichern legt eine neue, separat zu bestätigende Version an,
ohne Kalender oder Aufgabenliste zu berühren, und eine parallele Änderung über Telegram erscheint vor dem
Speichern als Konflikt.

Version 9.10.8 bietet unter **Suche** einen gemeinsamen Einstieg für Mails, Aufgaben, Termine und
Einstellungen: Treffer stehen nach Bereich gruppiert mit Direktlinks, werden vor der Anzeige nach Rolle und
Postfach gefiltert und kommen ohne KI-Dienst aus; gelöschte Mails nehmen ihre Vorschautexte mit.

Version 9.10.7 lässt in der Fehlerliste einzelne Mails oder die ganze Seite per Kästchen markieren und
gemeinsam erneut versuchen oder ignorieren; Markierungen bleiben beim Seitenwechsel erhalten, die
Bestätigung nennt Zahl, Umfang und nicht ausführbare Mails mit Grund, und übersprungene Mails werden danach
mit Namen gemeldet.

Version 9.10.6 zeigt auf der Startseite eine persönliche Tagesübersicht: Termine von heute, fällige und
überfällige Aufgaben und wichtige Nachrichten, jeweils mit Link zur Quelle, dazu die Zahl der heute fälligen
Entscheidungen – in der eingestellten Zeitzone und ohne zusätzlichen KI-Aufruf; fehlende Zugänge erscheinen
als Datenlücke.

Version 9.10.5 aktualisiert offene Entscheidungen, Mails und Verbindungen ohne Neuladen: Fokus,
Scrollposition, Auswahl und angefangene Texte bleiben erhalten, veraltete Antworten werden verworfen, bei
Verbindungsverlust gibt es **Erneut abrufen**, und nach Sitzungsablauf werden keine Daten mehr gezeigt.

Version 9.10.4 führt durch die Ersteinrichtung mit Fortschrittsanzeige: Jeder Schritt zeigt, ob er erledigt,
nur gespeichert oder offen ist, und 100 % erscheinen erst nach allen Prüfungen. Ohne Aufgabenliste lässt sich
die Einrichtung mit **Kein Aufgabendienst** abschließen; abgebrochene Anmeldungen und Neustarts setzen am
richtigen Schritt fort.

Version 9.10.3 zeigt in den Einstellungen zuerst die häufig genutzten Bereiche Postfächer, Verbindungen,
Benachrichtigungen und Themen und ordnet alle weiteren nach Aufgabe; alle bisherigen Adressen bleiben gültig.

Version 9.10.2 führt aus jedem Hinweis zur passenden Lösung: zur Karte der betroffenen Verbindung, zur
Kalenderauswahl oder zu genau den Mails einer Fehlergruppe; Kunden sehen statt gesperrter Links einen
verständlichen Hinweis.

Version 9.10.1 führt alle Verbindungen auf einer Seite zusammen: Zustand, Ziel, Umfang und die passenden
Schritte je Postfach, IServ-Konto und Zielprofil, auch in Kundeninstanzen.

Version 9.10.0 zeigt den Zustand jeder Verbindung auf allen Seiten gleich: Funktionsfähig, Eingeschränkt,
Handlung nötig oder Ungeprüft, jeweils mit Farbe, Zeichen und Wort (siehe
[Releasebericht 9.10](docs/Release-9.10.md)).

Version 9.9.10 dokumentiert das Deployment von 9.9.9 auf Produktion, Demo, `kunde` und den
Anmeldedienst (18.12.2026).

Version 9.9.9 schließt die Reihe 9.9 mit einer gemeinsamen Abnahme ab (siehe
[Releasebericht 9.9](docs/Release-9.9.md)).

Version 9.9.8 prüft beim ersten Start einer neuen Version Konfiguration, gespeicherte Zustände,
Hilfeindex, Statusseite und Hintergrundprozesse. Nicht lesbare Zustände halten den Start mit Ursache
und Rückkehrweg an; alles andere wird als Einschränkung gemeldet.

Version 9.9.7 überwacht Mailabruf, Mailanalyse und Befehlsverarbeitung. Bleibt einer länger als erlaubt
ohne Fortschritt, startet Mailhelp begrenzt ab dem gespeicherten Stand neu und meldet wiederholte Ausfälle.

Version 9.9.6 aktualisiert Problemhinweise auf jeder offenen Seite spätestens mit dem nächsten
Statusabruf und verwirft verspätete Ergebnisse einer ersetzten Verbindung.

Version 9.9.5 prüft nach einer behobenen Verbindungsstörung die betroffenen Mails erneut: sichere, fällige
Schritte werden genau einmal eingereiht, alles Kostenpflichtige oder Unklare wird zur Prüfung vorgelegt.

Version 9.9.4 wendet die Aufbewahrungsfristen auch auf fehlgeschlagene Mails an, die sicher neu starten
können. „Erneut versuchen“ ruft sie danach neu ab und startet nichts, wenn unter der UID eine andere
Nachricht liegt, der Ordner neu aufgebaut wurde oder die Mail fehlt.

Version 9.9.3 gruppiert fehlgeschlagene Mails nach Ursache, Verarbeitungsstufe, Dienst und Postfach mit
Anzahl, letztem Zeitpunkt und gefilterter Einzelliste; Sammelaktionen gelten dann nur für die Gruppe.

Version 9.9.2 erklärt jeden Fehler mit betroffener Funktion, Auswirkung und nächstem Schritt. Eine
ungültige KI-Anfrage, ein abgelehnter KI-Schlüssel und fehlendes Guthaben werden unterschieden.

Version 9.9.1 prüft gespeicherte Kalender und Aufgabenlisten samt Schreibrecht nur lesend. Gelöschte,
schreibgeschützte und fehlende Ziele führen jeweils zu „Ziel auswählen“; die Statusseite zeigt, ob das
Schreibrecht geprüft ist.

Version 9.9.0 unterscheidet bei Google-Anmeldungen zwischen Ablehnung, fehlender Berechtigung und
kurzer Störung. Nur die ersten beiden verlangen eine neue Anmeldung desselben Profils. Ein von Google
genanntes Ende der Freigabe wird drei Tage vorher angekündigt.

Version 9.8.13 bietet im Fehlerhinweis „Alle erneut versuchen“. Bei fehlenden Analysedaten kann Mailhelp geeignete Mails erneut aus dem Postfach abrufen.

Version 9.8.12 bietet bei abgelaufener Freigabe direkt „Weiter zu Google“ an.

Version 9.8.11 öffnet über „Ziel auswählen“ direkt die verfügbaren Google-Kalender
des betroffenen Profils. Im Dropdown den Kalender wählen und einmal „Kalender
übernehmen“ anklicken. Veraltete Entwürfe können in den Zielprofilen neu eingelesen
werden. Lokale Arbeitsdateien bleiben von der Git-Erfassung ausgeschlossen.

Version 9.8.10 dokumentiert den Betrieb von 9.8.9 auf Produktion, Demo und
`kunde`. Prüfungen und Rückkehr auf 9.8.7 stehen im [Betriebsnachweis](docs/Betrieb.md).

Version 9.8.9 zeigt jedes Problem, das du beheben musst, oben auf jeder Seite: abgelehnte
Anmeldungen, ein angemeldeter Zugang ohne gewähltes Ziel (etwa ein Google Kalender ohne
Kalenderauswahl), deaktivierte Schnittstellen, nicht lesbare Mailordner, Mails mit Fehler und
für Betreiber beschädigte Datensätze. Jeder Hinweis nennt die Auswirkung und verlinkt die
Seite, auf der sich das Problem beheben lässt ([Bedienung](docs/Bedienung.md#hinweise-auf-probleme)).

Version 9.8.7 behebt einen Fehler der Terminerkennung über OpenRouter.
Die Anbieter konnten das Antwortschema selbst für Mails ohne Videolink
ablehnen. Mailhelp prüft die Links weiterhin lokal. Bereits fehlgeschlagene
Analysen werden durch das Update nicht automatisch wiederholt.

Version 9.8.5 schließt die [Überarbeitung der Tests](docs/Release-9.8.md) ab. Die
vollständige lokale Abnahme ist 21,0 % kürzer; das Ziel von 50 % wurde verfehlt.
Befehlsquittungen überstehen unter Windows kurze Dateisperren durch den anderen Kanal.
Version 9.8.4 erweitert das Mutationsaudit auf die vorhandenen Tests der geprüften
Module und ergänzt gezielte Prüfungen; es erreicht 96,39 %. Version 9.8.3 ergänzt Prüfungen für Kalenderabgleich, PDF-Lebensdauer, den Umstieg
von 9.6.1 und die Wiederherstellung aus einer Sicherung. Version 9.8.2 verkürzt die Testläufe und ergänzt gezielte Testgruppen für die
Entwicklung; das Verhalten der Anwendung bleibt unverändert. Version 9.8.1 schützt vor doppelten IMAP-Entwürfen bei einer unklaren Suchantwort.
Nach dem Abmelden können verspätete Hilfschat-Antworten den lokalen Entwurf
nicht wiederherstellen. Verschwindet eine einzelne E-Mail während der PDF-Suche,
enthält der Bericht einen Hinweis und die weiteren verfügbaren Treffer.
Version 9.8.0 ergänzte ein Messwerkzeug für die [Überarbeitung der Tests](docs/Planung-9.8.md).

Version 9.7.1 veröffentlicht die Trennung von Mailabruf, Verarbeitung und Bedienoberflächen. Web und
Telegram nutzen weiterhin denselben Bestätigungsweg. Bestehende Konfigurationen,
Vorschlagsversionen und gespeicherte Befehle bleiben gültig. Für das Update
ist keine Datenmigration vorgesehen. Einzelheiten stehen in der
[Planung 9.7](docs/Planung-9.7.md) und im [Prüfbericht](docs/Release-9.7.md).
Produktion, Demo und die Kundeninstanz `kunde` laufen seit dem 13. Dezember 2026
auf 9.7.1. Die [Betriebsdokumentation](docs/Betrieb.md) nennt die Prüfungen
und die Rückkehrpunkte.

Version 9.6.1: Veröffentlichung des vollständig lokal geprüften 9.6-Funktionsstands
einschließlich der nachgeführten Betriebsanleitungen und Konfigurationsvorlagen.
Einladungen funktionieren auch während der Ersteinrichtung; die Verwaltung bleibt
Betreibern vorbehalten. Produktion, Demo und die Kundeninstanz `kunde` wurden am
10. Dezember 2026 auf 9.6.1 aktualisiert.
Der tatsächliche Serverstand und die Deployment-Prüfungen stehen im
[Betriebsnachweis](docs/Betrieb.md).

Version 9.6.0: Betreiber können im Kundenmodus unter Geräte → Kundeneinladungen
einmalige, zehn Minuten gültige Anmeldelinks erstellen und widerrufen. Kunden
melden ihr Gerät nach ausdrücklicher Bestätigung im Browser an, ohne Serverkonsole.
Unter Berichte → E-Mails eines Absenders als PDF lassen sich eine Absenderadresse
und ein Stichtag wählen, Treffer prüfen und alle gefundenen Mails mit Originalanhängen
als ein PDF herunterladen. Diese Berichte benötigen keine KI-Aufrufe.
Einrichtung, Grenzen und Rückkehr: [Anleitung zu 9.6](docs/Version-9.6.md).

Version 9.5.3: Tätigkeitsberichte erhalten höchstens 1,5 KI-Aufrufe je gezählter Mail innerhalb
der Mailgrenze (abgerundet), insgesamt maximal 7.500. Relevanzprüfung, Terminsuche und Reparaturen
teilen sich dieses Budget; Fortsetzen und Neustarts setzen den Aufrufzähler nicht zurück.

Version 9.5.2: Erweiterte Produktionskontrolle zu 9.5.0: mindestens 58 Mails erfolgreich verarbeitet.
Ein späterer KI-Fehler wegen des Ausgabetokenlimits bei einer Zusammenfassung bleibt isoliert; der Abruf läuft weiter.

Version 9.5.1: Betriebsnachweis für das geprüfte Deployment von 9.5.0 auf Produktion, Demo und `kunde`.
Der bisher blockierte Mailabruf arbeitet wieder; Serverhandbuch und Vorlagen beschreiben den verifizierten Stand.

Version 9.5.0: Eine nachweislich gelöschte oder verschobene Mail wird in der Abrufwarteschlange
übersprungen, damit Folgemails und andere Postfächer weiter verarbeitet werden. Mailhelp prüft die
exakte UID und die Ordnergeneration erneut; unklare Abruffehler werden weiterhin sicher angehalten.
Bei einer fehlenden Originalmail bleiben gespeicherte Analysen und Vorschläge erhalten.

Version 9.4.1: Betriebsnachweis: Produktion, Demo und `kunde` laufen auf 9.4.0.

Version 9.4.0: Verständliche Fehlermeldungen (Planung 9.4). Scheitert das Verbinden mit Google, Microsoft oder
Notion, nennt die Anmeldeseite die Ursache – etwa eine im Google-Projekt nicht aktivierte Google Tasks API – und den
nächsten Schritt; Betreiber sehen zusätzlich, wo sie die Ursache beheben. Die Statusseite nennt die Ursache eines
fehlgeschlagenen Kontos, Einrichtungs- und Mailfehler erscheinen in der englischen Oberfläche übersetzt.

Version 9.3.11: Planung 9.4 (verständliche Fehlermeldungen an allen Fehlerstellen); Betriebsnachweis: `kunde`
schreibt Aufgaben in Google Tasks, Video für die Google-Verifizierung mit Tasks-Scope aufgenommen.

Version 9.3.10: Betriebsnachweis: Produktion und Demo laufen auf 9.3.8, alle Instanzen und der Anmeldedienst
damit auf demselben Stand; alte Images entfernt.

Version 9.3.9: Betriebsnachweis: Anmeldedienst und `kunde` laufen auf 9.3.8, die Datenschutzerklärung mit dem
Tasks-Scope ist veröffentlicht; Aufbewahrungsregel für Update-Sicherungen erstmals angewendet.

Version 9.3.8: Google Tasks über die zentrale Anmeldung: Ein Zielprofil mit Google-Kalender schreibt Aufgaben
jetzt auch über Inboxstride in Google Tasks, mit einer einzigen Google-Anmeldung. Der Tasks-Zugriff wird nur für
solche Profile angefragt; bestehende Kalenderverbindungen bleiben unverändert. Datenschutzerklärung entsprechend
ergänzt. Voraussetzung: aktualisierter Anmeldedienst und der Tasks-Scope im Google-Cloud-Projekt.

Version 9.3.7: Bugfixes der Oberfläche: Die englische Oberfläche zeigt „Collapse navigation“ und weitere zwölf
Skripttexte nicht mehr auf Deutsch. Nach „Verbindung trennen“ meldet die Einrichtung die Google-, Microsoft- oder
Notion-Verbindung nicht mehr als verbunden. Zwei Regressionen aus 9.3.4/9.3.5 behoben: Das Ersetzen einer
Postfach-Anmeldung in der Ersteinrichtung gelingt wieder, und ein Einrichtungsentwurf behält seine zentrale Anmeldung.

Version 9.3.6: Betriebsnachweis: `kunde` läuft auf 9.3.5 und ist mit einem Google-Testkonto verbunden; Demovideo
für die Google-Verifizierung aufgenommen.

Version 9.3.5: Bugfix: Nach „Verbindung trennen“ gelingt „Mit Google verbinden“ wieder; vorher lehnte der
Anmeldedienst jede neue Anmeldung des Zielprofils ab („Aktivierung fehlgeschlagen“).

Version 9.3.4: Bugfix: Ein Einrichtungsentwurf, der vor der zentralen Anmeldung begonnen wurde, bietet jetzt
„Mit Google verbinden“ an. `kunde` ist vollständig umgestellt (Planung 9.3, AP6): KI-Zugang und zentrale Anmeldung
vom Betreiber, ein gemeinsamer OpenRouter-Schlüssel für Kundeninstanzen und Testaccounts.

Version 9.3.3: Serverhandbuch mit verbindlicher Aufbewahrung von höchstens drei Update-Sicherungen je
Deployment-Ziel; `kunde` hat den KI-Zugang des Betreibers (`operator.env`), die zentrale Anmeldung fehlt noch.

Version 9.3.2: Betriebsnachweis der Auslieferung von 9.3.1 an Anmeldedienst, Produktion, Demo und `kunde`
(30.11.2026); `kunde` noch ohne Betreiber-KI-Zugang (AP6 offen).

Version 9.3.1: Ersteinrichtung von Kundeninstanzen ohne KI-Schlüssel des Kunden (Planung 9.3). Kunden
richten ihre Instanz in vier Schritten selbst ein; den KI-Zugang (OpenRouter) und die zentrale Anmeldung stellt der
Betreiber über `operator.env` bereit. `mailhelp --check-instance` prüft beides, mit `--online` auch über das Netz.
`mailhelp-trial create` verlangt dafür `--openrouter-key-file` und registriert jeden Testaccount beim Anmeldedienst;
`remove` sperrt ihn dort wieder. Die Umstellung von `kunde` auf dem Server steht noch aus.

Version 9.2.5: Bugfix der Prüfung. Die 300-ms-Messung der Aktionsannahme scheiterte auf GitHub-Windows-Runnern,
weil sie parallel unter Coverage lief und den Thread-Start mitmaß. Sie läuft jetzt separat; die funktionale
Prüfung der Sperrunabhängigkeit bleibt unter vollständiger Coverage. Anwendungscode unverändert.

Version 9.2.4: Betriebsnachweis der Auslieferung von 9.2.3 an Anmeldedienst, Produktion, Demo und `kunde`
(30.11.2026).

Version 9.2.3: Bugfix der gehosteten Anmeldung. Kennt die Instanz für einen Platz keine Verbindung, während der
Anmeldedienst dort noch genau eine aktive führt, scheiterte jede neue Anmeldung mit `connection_changed`. Jetzt
wird diese verwaiste Verbindung von der neuen Anmeldung ersetzt (neue Abfrage `/intern/slot`).

Version 9.2.2: 9.2.1 ist ausgeliefert (Produktion, Demo, `kunde`, Landingpage). `mailhelp-trial` und der tägliche
Ablauf-Timer sind auf dem Server installiert; Bugfix: das Skript läuft jetzt direkt (Shebang, LF per `.gitattributes`).

Version 9.2.1 (Planung 9.2): Landingpage aus Kundensicht überarbeitet: konkrete Hauptaussage, ein durchgehendes
Beispiel, echte Demo-Screenshots, Verbindungstabelle und sechs Häufige Fragen. Die Demo erscheint als
„inboxstride Demo“. Neu ist eine optionale, einwilligungsabhängige Demo-Statistik (`demo_analytics`, Standard aus);
auf der Landingpage werden Demo-Klicks und Testanträge nur nach Zustimmung gemessen. Nicht veröffentlicht
(`docs/Release-9.2.md`).

Version 9.1.34: Kostenlose Testaccounts für Inboxstride vorbereitet. Die Landingpage wirbt mit „Kostenlos testen“
und sagt die Bereitstellung innerhalb von 24 Stunden zu. Neu sind die Testvereinbarung (`/testvereinbarung/`), eine
Datenschutzerklärung mit OpenRouter, Modellanbietern, Drittlandübermittlung per ausdrücklicher Einwilligung,
Dropbox-Sicherung und Löschablauf sowie `devtools/trial_instance.py` zum Anlegen und Abbauen der Testinstanzen.
Auf dem Server ist das noch nicht eingerichtet (`docs/Betrieb.md`, „Kostenlose Testaccounts“).

Version 9.1.32 (Planung 9.1): Code-Hygiene, Entflechtung und Test-Härtung abgeschlossen (Patches 9.1.1–9.1.32, Late-Import-Limit auf 14 gesenkt, neue Browser- und Property-Tests, siehe `docs/Release-9.1.md`).

Version 9.1.28 (Planung 9.1): `external/calendar.py` in `calendar_matching.py` und `CalendarOperations` aufgeteilt (Phase E abgeschlossen).

Version 9.1.27 (Planung 9.1): `external/microsoft.py` in `microsoft_auth.py`, `microsoft_graph.py`, `microsoft_calendar.py` und `microsoft_todo.py` aufgeteilt.

Version 9.1.26 (Planung 9.1): `domain/proposal.py` in `proposal_models.py` und Revisions-/Zustandslogik aufgeteilt.

Version 9.1.25 (Planung 9.1): `proposals/action_normalization.py` in `date_normalization.py` und Aktionsnormalisierung aufgeteilt.

Version 9.1.24 (Planung 9.1): `cli.py` in `app/cli_parser.py` getrennt und `_run`-Ausnahme abgebaut.

Version 9.1.23 (Planung 9.1): `review/views.py` in `view_models.py` und `ReviewViews` aufgeteilt.

Version 9.1.22 (Planung 9.1): `WebSiteOptions` und `site_registry.py` für `web/site.py` eingeführt (15-Parameter-Ausnahme abgebaut).

Version 9.1.21 (Planung 9.1): `app/composition.py` in `composition_web.py` getrennt und `ApplicationBuildOptions` eingeführt.

Version 9.1.20 (Planung 9.1): `DecisionTestOptions` & `DecisionRunOptions` in `llm/decision_test.py` eingeführt (alle 3 Parameter-Ausnahmen abgebaut).

Version 9.1.19 (Planung 9.1): `TelegramDialogOptions` in `telegram/dialog.py` eingeführt (18-Parameter-Ausnahme abgebaut).

Version 9.1.18 (Planung 9.1): `OrchestratorOptions` in `processing/orchestrator.py` eingeführt (19-Parameter-Ausnahme abgebaut).

Version 9.1.17 (Planung 9.1): `LearningOptions` in `llm/learning.py` eingeführt (20-Parameter-Ausnahme abgebaut).

Version 9.1.16 (Planung 9.1): `processing/analysis.py` in `analysis_validation.py` und `Analyzer` aufgeteilt (`Completer.complete`-Ausnahme abgebaut).

Version 9.1.15 (Planung 9.1): `OpenRouterOptions` und `CompletionRequest` in `llm/openrouter.py` eingeführt (beide Parameter-Ausnahmen abgebaut).

Version 9.1.14 (Planung 9.1): `LoggingConfig` in `mailhelp/logging.py` eingeführt (32-Parameter-Ausnahme abgebaut).

Version 9.1.13 (Planung 9.1): `i18n/en.py` (10.356 Zeilen) verlustfrei in 7 Fachkataloge unter `i18n/en_catalog/` aufgeteilt.

Version 9.1.12 (Planung 9.1): `web/settings_pages.py` in `setting_metadata.py`, `settings_fields.py` und `settings_pages.py` aufgeteilt.

Version 9.1.11 (Planung 9.1): `web/setting_help.py` in Fachkataloge aufgeteilt und deklaratives `SettingSpec`-Registry eingeführt.

Version 9.1.10 (Planung 9.1): Alle 13 `config/*`-Schichtausnahmen und 10 Late-Imports vollständig abgebaut (`config/configuration.py` bereinigt).

Version 9.1.9 (Planung 9.1): `config/loader.py` ohne Late-Imports oder Aufwärts-Ausnahmen (`config/fingerprints.py`, `account_id`, `load_profile_secrets` in der Konfigurationsschicht).

Version 9.1.8 (Planung 9.1): `config/runtime_settings.py` ohne Aufwärts- oder Late-Import (`parse_address` in die Konfigurationsschicht verlagert).

Version 9.1.7 (Planung 9.1): `config/models.py` ohne Aufwärts- oder Late-Imports (`config/policies.py` eingeführt).

Version 9.1.6 (Planung 9.1): `inboxstride_auth/service.py` in `activation.py`, `tokens.py` und `AuthService`-Fassade aufgeteilt (inkl. Split-Brain-Recovery-Test).

Version 9.1.5 (Planung 9.1): `oauth_mailbox_activation_site.py` nutzt gemeinsame Helfer aus `oauth_activation_common.py` und `MailboxOAuthRuntime.complete_mailbox()`.

Version 9.1.4 (Planung 9.1): `oauth_activation_site.py` nutzt gemeinsame Helfer aus `oauth_activation_common.py` und öffentliche Runtime-Methoden.

Version 9.1.3 (Planung 9.1): `test_limits.py` prüft nun auch `src/inboxstride_auth/` und `devtools/`.

Version 9.1.2 (Planung 9.1): `usage/ledger.py` behandelt beschädigte UTF-8-Zeilen jetzt definiert als `UsageCorrupt` (inkl. Multi-Thread-Neustarttest).

Version 9.1.1 (Planung 9.1): `hosted_oauth.py` threadsicher gemacht (Token-Cache, Client-Wechsel ohne Abbruch laufender Anfragen) und Fehlermeldungen für Microsoft/Notion korrigiert.

Version 9.0.4: Die Datenschutzseiten der Landingpage sind veröffentlicht; bei jedem Deployment werden geänderte Landingpages und Unterseiten jetzt mitveröffentlicht (`devtools/landing_release.py`).

Version 9.0.3: Ausführlicher Refactoring- und Test-Härtungsplan für Version 9.1 hinterlegt (siehe [Planung 9.1](docs/Planung-9.1.md); keine Änderung am Laufzeitcode).

Version 9.0.1: Eine erfolgreiche Anmeldung bei Google, Microsoft oder Notion – über Inboxstride, direkt
mit eigenen Clientdaten oder per Kommandozeile – wird sofort für das gewählte Zielprofil oder Postfach
wirksam. Mailhelp prüft Konto und Ziel lesend und übernimmt den Zugang ohne Entwurfsübernahme, ohne
„Verbindungen prüfen“ und ohne Neustart. Nur bei mehreren möglichen Kalendern, Listen oder Ordnern
folgt eine Auswahl. Termine und Aufgaben brauchen weiterhin deine Freigabe; siehe
[Planung 9.0](docs/Planung-9.0.md) und [Release 9.0](docs/Release-9.0.md).

Version 9.0.2: Produktion, Demo, die Testinstanz `kunde` und der zentrale Anmeldedienst laufen seit dem 29.11.2026
mit 9.0.1.

Version 8.9.7: Architekturdokumentation, Spezifikation, Zustandsregeln, Prüfhandbuch,
Entwicklungsregeln, Serverhandbuch und Backup-Anleitung vollständig auf Stand 8.9.6
abgeglichen (ohne Änderung am Laufzeitcode).

Version 8.9.6: Produktion, Demo und die Testinstanz `kunde` laufen mit 8.9.5. Die Produktion verwendet noch ihre eigenen Promptdateien; die neuen Regeln wirken dort erst nach deren Austausch.

Version 8.9.5: Planung 8.9 abgeschlossen. Neue Promptregeln für Termine und Aufgaben (Einlasszeiten, eigene Belegungen, keine zweite Aufgabe fürs Eintragen, Änderungen und Absagen eigener Termine sind relevant, Antwortbedarf nur bei belegtem Mailkanal) sind mit einem Vorher-/Nachher-Vergleich auf 68 synthetischen Fällen abgenommen: keine Fehlalarme bei Aufgaben, keine falschen Fakten, keine verlorenen Termine; siehe [Release 8.9](docs/Release-8.9.md).

Version 8.9.4: Der Latenztest der Sofortsuche zeigt, wo die Zeit bleibt; der Qualitätsbericht liest Evaluationsberichte direkt und vergleicht Orte ohne Füllwörter.

Version 8.9.3: Widerspricht ein in der Mail genannter Wochentag dem Datum, fragt Mailhelp zuerst nach dem richtigen Tag, auch wenn die KI den Wochentag weggelassen hat; Zitate älterer Mails zählen dabei nicht.

Version 8.9.2: Der Qualitätsbericht erkennt Aktionen an ihrer Identität statt an Titelwörtern, prüft alle Fakten erkannter Aktionen und den tatsächlichen Verarbeitungsweg; geänderte Prompts gelten erst mit einer modellgeprüften, ausdrücklich gewählten Baseline.

Version 8.9.1: Beginn von Planung 8.9 (Extraktionsqualität). Der [Bewertungsvertrag v5](docs/Bewertungsvertrag-v5.md) und der eingefrorene Korpus v5 mit 22 neuen Kontrollfällen legen fest, wann eine Modellantwort richtig ist; Prompts und Modelle sind unverändert.

Version 8.8.8: Produktion, Demo und die Testinstanz `kunde` laufen mit 8.8.7. Google lehnt seit dem 25.11.2026 die Erneuerung des produktiven Kalenderzugangs ab; der Betreiber muss Google neu verbinden.

Version 8.8.7: Plan 8.8 abgeschlossen (Kundenmodus-OAuth, eigene Werte, Neustart-Hinweis, eigene Verbindungsprüfung, Demo als Kundenoberfläche); die Kundenhilfe nennt den Kundenweg **Eigene Verbindungen prüfen**. Noch nicht ausgeliefert.

Version 8.8.6: Die Demo zeigt unter **Verbrauch** feste Beispielwerte in Punkten statt des Hinweises, die Erfassung sei nicht eingerichtet.

Version 8.8.5: Die Demo zeigt die Kundenoberfläche und lässt nur noch freigegebene Kundenrouten zu (Deny-by-Default); in der Demo nicht verfügbare Bereiche erscheinen als Infokarten, Betreiberansichten antworten mit 403.

Version 8.8.4: **Eigene Verbindungen prüfen** auf den Seiten Postfächer und Zielprofile prüft alle eigenen Postfächer, Kalender und Aufgabenlisten lesend und zeigt je Verbindung einen verständlichen Zustand, ohne technische Interna.

Version 8.8.3: Warten gespeicherte Änderungen auf einen Neustart, zeigt jede Seite einen Hinweis mit **Mailhelp neu starten**. Auch Kunden starten Mailhelp jetzt kontrolliert neu; Beenden bleibt dem Betreiber vorbehalten.

Version 8.8.2: Kunden ändern ihre persönlichen Werte (Sprache, Zeitzone, persönliche Angaben, Termindauern, Kalendererinnerung, Entwürfe, Briefings) selbst unter **Einstellungen → Allgemein**, geprüft und ausdrücklich bestätigt.

Version 8.8.1: Kunden verbinden eigene Ziele (Google Kalender, Microsoft, Notion) und Postfächer über Inboxstride selbst und kehren danach zu ihren Zielprofilen zurück, wo sie den Entwurf übernehmen. Eine Postfachaktivierung hält jetzt die Feldgrenzen für Kunden ein, bevor Zugangsdaten geschrieben werden.

Version 8.7.16: 8.7.15 läuft auf der Betreiber-Testinstanz `kunde` (weiter im Ersteinrichtungsmodus); Produktion und Demo bleiben bei 8.5.4.

Version 8.7.15: Kunden übernehmen eigene Postfach-, Benachrichtigungs- und Zielentwürfe selbst („Entwurf übernehmen“ auf der Postfachseite). Fehlt eine Prüfung einer Verbindung, startet die Vorschau sie direkt und nur lesend. Reine Postfachregeln wie Ruhezeiten oder Signatur brauchen keine Diagnose mehr. Damit ist der Plan 8.7 abgeschlossen; manuelle Schritte auf `kunde` entfallen, eine Kundenfreischaltung gibt es weiterhin nicht.

Version 8.7.14: Der Lasttest mit gehaltener Speichersperre hat auf GitHub-Runnern eine eigene Grenze (Median unter
1000 ms, höchstens 2000 ms). Lokal gilt weiter Median unter 100 ms und höchstens 300 ms.

Version 8.7.13: Die Linux-Browsersuite hängt nicht mehr – das Aufräumen nach einem Test wartet nie unbegrenzt
auf einen stummen Browser, asynchrone Wartebedingungen warten wirklich, und der CI-Schritt endet nach höchstens
45 Minuten. Keine Änderung an der Anwendung selbst.

Version 8.7.12: CI auf Linux – statische Web-Dateien haben auf jedem System dieselben Bytes und damit
dieselben Cache-Schlüssel; die Browsertests laufen unabhängig von der Systemsprache auf Deutsch, und die
Linux-Browsersuite rechnet mit Roboto wie Android-Geräte.

Version 8.7.11: Prüfstabilität – Zustandsdateien, Prüfberichte, Demo-Start und Demo-Export überstehen
unter Windows kurz gesperrte Dateien; die Live-Suche misst ihre Antwortzeit im Browser, und CI meldet
fehlgeschlagene Tests als öffentlich lesbare Annotationen. Der Rest von AP6 ist auf Wunsch des Betreibers zurückgestellt.

Version 8.7.10: Die Kundeninstanz `kunde` läuft mit 8.7.9; die Abnahmepunkte 15, 17, 19 und 20 sind
automatisiert bestanden. Die übrige Abnahme folgt nach der Ersteinrichtung durch den Betreiber.

Version 8.7.9: `mailhelp --check-instance` zeigt dem Betreiber am Host, welche Einrichtungsschritte einer
Kundeninstanz noch fehlen; zwei Instanzen bleiben nachweislich getrennt.

Version 8.7.8: In einer Kundeninstanz zeigen Hilfe und Hilfschat nur die für Kunden bestimmten
Abschnitte; Betriebs-, Server- und Kostenkapitel bleiben dem Betreiber vorbehalten.

Version 8.7.7: In einer Kundeninstanz stehen Tätigkeitsberichte zur Verfügung, ihre Schätzung und die
Nachanalyse sprechen nur von Punkten; Notion-Datenquelle und -Zuordnung sind für Kunden freigegeben.

Version 8.7.6: In einer Kundeninstanz zeigen Navigation und Seiten nur noch, was Kunden nutzen
dürfen; „Einstellungen“ führt Kunden zu einer Übersicht ihrer Bereiche. Die Eingabetaste im Lernformular
zeigt die Schätzung.

Version 8.7.5: Betrieb – die Kundeninstanz `kunde` läuft mit 8.7.4 und einer aus den
Produktionslogs hergeleiteten Preisannahme für Lernläufe (1,2 USD je Million Tokens); die nächsten
Arbeitspakete bis zur Abnahme stehen in [Lernen in Punkten](docs/Planung-8.7-Lernen.md) §8.

Version 8.7.4: Lernen in Punkten. In einer Kundeninstanz wählt man für „Aus dem Postfach lernen“
eine Punktegrenze statt eines USD-Budgets und sieht Schätzung, Reservierung und Verbrauch nur in
Punkten; die Preisannahme legt der Betreiber in `operator.yaml` fest (`learning_usd_per_million_tokens`).
Die Lernseiten sind damit für Kundensitzungen freigegeben. Selbst betriebene Instanzen bleiben unverändert.
Noch keine Kundenfreischaltung.

Version 8.7.3: Betrieb – eigene Kundeninstanz `kunde.inboxstride.de` für die Abnahme des
Kundenmodus eingerichtet (Testinstanz, keine Kundenfreischaltung).

Version 8.7.2: `mailhelp --set-valuation` funktioniert schon vor der Ersteinrichtung. Neuer Plan für
Lernen in Punkten und die Kundeninstanz `kunde` ([Planung](docs/Planung-8.7-Lernen.md)).

Version 8.7.1: Grundlagen für den Kundenmodus. Der KI-Verbrauch wird in Punkten erfasst und unter
„Verbrauch“ angezeigt (Bewertungsstand am Host mit `mailhelp --set-valuation`). Websitzungen können
Rollen tragen; Betreiberzugang gibt es nur über `mailhelp --pair --operator`. Noch keine Kundenfreischaltung.

Version 8.6.3: Die Vollprüfung besteht auch in GitHub Actions unter Linux und Windows wieder.

Version 8.6.2: Die Projektwebsite wird mit den aktuellen GitHub-Pages-Actions veröffentlicht.

Version 8.6.1: Die GitHub-Workflows laufen wieder auf Ubuntu 26.04 und folgen dem Python-3.12-Kanal;
die Container bauen auf Python 3.12.16.

Version 8.5.4: Nach einer Konfigurationsänderung wird eine aufgegebene Mail genau einmal neu versucht
statt bei jeder Wiederaufnahme erneut geholt.

Version 8.5.3: Eine aufgegebene Mail wird nicht mehr bei jedem Abruf erneut geholt und abgebrochen;
„Erneut versuchen“ in der Fehlerliste nimmt sie weiterhin auf.

Version 8.5.2 dokumentiert das Serverupdate auf 8.5.1.

Version 8.5.1: Die Einstellungen sind nach Aufgaben in sechs Bereiche gegliedert. Mehrere Werte eines
Abschnitts lassen sich gemeinsam prüfen und übernehmen; jedes Feld zeigt seine Wirkung und ob es vom
Standard abweicht. Selten benötigte Werte stehen unter „Erweitert“.

Version 8.4.3: Die Einrichtung nennt vor dem Übernehmen, wenn eine geänderte Verbindung noch geprüft
werden muss, und bietet „Verbindungen prüfen“ direkt an. Planung 8.5 beschreibt die Überarbeitung der
Einstellungen.

Version 8.4.2: Bugfix für die Bilderkennung – Smartphone-JPEGs im MPO-Format (z. B.
iPhone-/Android-HDR-Fotos mit Gain-Map) werden nicht mehr als unlesbar übersprungen,
sondern sauber dekodiert und per Vision-OCR ausgelesen.

Version 8.4.1: Automatische Erinnerungen für neue zeitgebundene Kalendereinträge je
Zielprofil (Standard: 5 Minuten vor Beginn, 0–1440 Minuten, optional deaktivierbar;
Google Kalender, Outlook/Microsoft 365 und CalDAV/iCloud), gemeinsame Vorschau in Web
und Telegram (DE/EN) sowie Nachleseprüfung beim Kalenderanbieter.

Version 8.3.3: Serverhandbuch, Betriebsnachweis und Entwicklungsregeln dokumentieren das
verbindliche Aktualisieren aller installierten Host-Programme und Systempakete bei jedem
Server-Deployment sowie den verifizierten Stand `8.3.2-86dcfc5` und das Host-Update auf
Kernel `7.0.0-44-generic`.

Version 8.3.2: In konfigurierten Instanzen hat die eingestellte Sprache (`language` in
`config.yaml`) Vorrang vor dem `Accept-Language`-Header des Browsers; beim Speichern von
`language` in den Web-Einstellungen wird das Browser-Cookie `mailhelp_lang` direkt mit
aktualisiert. In der öffentlichen Demo bleibt die automatische Browser-Spracherkennung aktiv.

Version 8.3.1: Vollständige Bereinigung der englischen und deutschen Sprachausgabe nach
Live-Prüfung auf Produktiv- und Demo-Server: Seitentitel, Web-Passwort, Einrichtung,
Zugangsdaten, Status-Dienstnamen, Konsistenzhinweise, Entscheidungsbegründungen,
Vorschlagsabgleich, Auswertungslabels, mobile Tabellen-Labels und englische Dokumentation
sind konsistent übersetzt; auf `/mail/<id>` erscheint statt `pending_confirmation` das
lesbare Statuslabel ([Planung 8.3](docs/Planung-8.3.md)).

Arbeitsstand 8.2.1: Geführtes 3-Schritte-Self-Service-Onboarding (`/onboarding`) mit
Anbietererkennung, Zielauswahl, kuratierten Starter-Themenprofilen und risikofreiem
Probelauf im Testmodus vor der ausdrücklichen Aktivierung. Gehostete Inboxstride-Instanzen
können neben Google Kalender (8.0) und Postfach-OAuth2 (8.1) auch Microsoft-Ziele
(Outlook-Kalender und Microsoft To Do) sowie Notion über den zentralen Anmeldedienst
verbinden (`targets.microsoft_connection`, `targets.notion_connection`).

Arbeitsstand 8.1.1: Anbietervorlagen vereinfachen die Postfacheinrichtung; Gmail- und
Microsoft-Postfachzugänge verwenden getrenntes OAuth2 mit lesender Ordnerprüfung.
Die Anbieterregistrierungen sind vor Produktivfreigabe noch einzurichten.
Terminantworten dürfen ein fehlendes Datum zu einer bekannten Uhrzeit ergänzen;
pausierte Rückfragen lassen sich gezielt vorprüfen und wieder aufnehmen.
Die Vorlagen berücksichtigen das iCloud-Benutzernamensformat. Postfachwarnungen
führen direkt zur passenden Wiederverbindung; wiederholte Übernahmen prüfen auch
nach lokalem Speichern den Konfigurationsstand. UTC-Zeitangaben werden beim
Schutz bekannter Termindaten in der eingestellten Zeitzone verglichen.
Der Stand aus 8.0 mit zentralem Google-Kalenderzugang ist enthalten. Prüfungen und
Freigabegrenzen: [8.0](docs/Release-8.0.md), [8.1](docs/Release-8.1.md), [8.2](docs/Release-8.2.md).

7.9.9 behebt, dass „Verbindung übernehmen“ nach der Google-Anmeldung scheiterte, und aktiviert eine neue Verbindung erst, wenn das Zielprofil gespeichert ist. 7.9.8 behebt, dass „Weiter zu Google“ beim Verbinden über Inboxstride ohne Wirkung blieb. 7.9.7 nimmt die Quellen der Landingpage `inboxstride.de` unter `landing/` ins Repository auf; ein Test baut die ausgelieferte Seite daraus Byte für Byte nach. 7.9.6 nimmt den zentralen Anmeldedienst unter `auth.inboxstride.de` in Betrieb und bindet die Produktion an; bis zur Pilotanmeldung nutzt sie weiter ihren eigenen Google-Zugang. Der Server wird täglich nach Dropbox gesichert. 7.9.5 ergänzt die Verwaltung gehosteter Google-Verbindungen: **Anderen Kalender wählen** wechselt den Kalender mit dem vorhandenen Zugang ohne neue Google-Anmeldung, und **Verbindung trennen** beendet die Tokenausgabe sofort, ohne Termine zu löschen oder die Google-Freigabe zu widerrufen. Der zentrale Anmeldedienst erhält ein eigenes schlankes Docker-Image. 7.9.4 führt die Vorbereitung von 8.0 fort: Gehostete Instanzen können den Google Kalender mit „Mit Google verbinden“ über den zentralen Inboxstride-Anmeldedienst verbinden, ohne Client-Daten oder Tokens einzutragen; der Dienst hat dafür einen öffentlichen Callback und eine interne mTLS-Schnittstelle mit eigener CA. Im eigenen Betrieb bleibt alles wie bisher. 7.9.3 bereitet Planung 8.0 vor: Die neue Komponente `inboxstride_auth` enthält Zustandsmodell, verschlüsselten Geheimnisspeicher und den geprüften Anmeldeablauf eines zentralen Google-Anmeldedienstes. Sie ist noch nicht in Betrieb; die Mailhelp-Anwendung verhält sich unverändert.

7.9 ist mit 7.9.2 abgeschlossen: Lehnt ein verbundener Dienst die Anmeldung ab, etwa bei einer abgelaufenen Google-Freigabe, steht über Offen und Mails ein dauerhafter Hinweis „Verbindungsprobleme“ mit Auswirkung und Link „Verbindung prüfen“, bis der Dienst wieder erreichbar ist. Mailhelp prüft die Verbindungen dazu alle 15 Minuten rein lesend. 7.9.1 ergänzt den Einwahllink eines bereits eingetragenen Online-Termins: Liefert eine spätere Mail den Konferenzlink, bietet Mailhelp „Bestehenden Termin aktualisieren: Videolink ergänzen“ an statt den Vorschlag als Duplikat abzuschließen. Erst die Bestätigung schreibt den Link genau einmal in den vorhandenen Termin; Titel, Zeiten und eigene Notizen bleiben erhalten. Ein anderer vorhandener Konferenzlink wird nur nach ausdrücklicher Auswahl ersetzt, und ältere Duplikate mit Link lassen sich mit **Mit Kalender erneut abgleichen** neu bewerten.

7.8 ist mit 7.8.2 abgeschlossen: Die öffentliche Demo nutzt die nativen Einstiege `/de/` und `/en/` und wurde auf Englisch vollständig über HTTPS geprüft. 7.8.1 ergänzt native deutsche und englische Einstiege (`/de/`, `/en/`), einen vollständig englisch vorverarbeiteten Demo-Bestand, eine generationsgebundene Demo-Zuordnung und sprachabhängige Hilfe, PWA- und CLI-Texte. Die Oberfläche lässt sich mit `--language en` auch beim frühen CLI-Aufruf auf Englisch wählen. Ein Sprachwechsel behält laufende Demo-Entscheidungen; ein bestätigter Neustart lädt den gewünschten Beispielsatz.

7.7 ist mit 7.7.6 abgeschlossen; die Bedienung beschreibt Absender-Regeln und Vorfilter im Abschnitt „Absender-Regeln und Vorfilter“. 7.7.1 legt die Grundlage für Vorfilter-Regeln und VIP-Absender (Planung 7.7): Regeln für Adressen, Domains, Muster wie `no-reply@*` und Betreffe sowie Verteiler-Kopfzeilen, ausgewertet ohne Sprachmodell. Seit 7.7.2 wirken sie in der Verarbeitung: VIP-Absender sparen den Relevanz-Aufruf, Sperrregeln sortieren ohne jeden KI-Aufruf aus; Seit 7.7.3 verwaltet die Seite „Absender-Regeln“ alle Regeln mit Trefferzahlen und Vorschau; an der Mailseite lassen sich Domains ignorieren und Absender als VIP einstufen, und in Telegram ignoriert „🚫 Absender immer ignorieren“ einen Absender direkt aus der Relevanzrückfrage – mit „Rückgängig“. Seit 7.7.4 lassen sich Newsletter und automatische Systemmails anhand ihrer Kopfzeilen vorfiltern; ein Probelauf zeigt vorher, was aussortiert würde, und Verteiler wie der Elternbrief der Schule lassen sich ausnehmen. Seit 7.7.5 schlägt Lernen → Vorschläge neue Regeln aus deinen Entscheidungen vor, und die Auswertung zeigt, wie viele Relevanzprüfungen der Vorfilter gespart hat.

7.6.1 macht die Demo klärungsfrei: Alle zehn Vorschläge der Beispielmails sind sofort bestätigbar, keine Karte stellt eine Rückfrage. So lässt sich der ganze Stapel in einem Zug entscheiden. Seit 7.6.2 bestätigt `1` und verwirft `2` den ausgewählten Vorgang, danach ist die nächste Karte ausgewählt; die Demo nennt die Tasten und bietet nach der letzten Karte einen Neustart an.

7.5.5 integriert den vollständigen Nachtrag zu 7.4. Datumsbereiche ohne Jahr folgen derselben Mailkontext-Regel wie Einzeltage, einschließlich Jahreswechsel. Bei fehlender Enduhrzeit bleibt der letzte Kalendertag auch über Klärung und Neustart erhalten. Widersprüchliche Angaben führen zu Rückfragen.

7.5.1 beginnt die englische Oberfläche: Navigation und Statusbezeichnungen lassen sich über einen Link in der Navigation oder die Einstellung `language` auf Englisch umstellen; weitere Bereiche folgen in den nächsten Patches. Seit 7.5.4 sind die offenen Entscheidungen mit allen Aktionen sowie die Telegram-Quittungen und -Meldungen zweisprachig.

7.4.1 erkennt mehrtägige Termine: Datumsbereiche wie „Donnerstag 07. bis Freitag 08. Januar 2027“ oder `07./08.01.2027` werden mit Beginn- und Endzeit über alle Tage eingetragen, ohne Rückfrage nach dem Datum.

7.3 macht fehlgeschlagene Mails direkt bedienbar: Die Fehlerliste nennt Ursache, Stufe und Versuche, „Erneut versuchen“ und „Ignorieren“ wirken ohne Umweg, und ein kopierbarer Fehlerbericht steht oben auf der Mailseite und als Dialog in der Liste; „Alle erneut versuchen“ und „Alle ignorieren“ wirken nach einer Bestätigung auf die ganze Liste.

7.2.3 bis 7.2.5 bringen Notion als Aufgabenziel, mit festem Token oder Anmeldung über „Notion verbinden“: Bestätigte Aufgaben werden als Seiten in einer Notion-Datenquelle angelegt (Datenquelle und Eigenschaften seit 7.2.4 unter Zielprofile auswählbar). 7.2.2 ergänzte die Auswahl der Google-Tasks-Liste in der Einrichtung und je Zielprofil. Vorschau und Telegram zeigen vor der Freigabe, dass Google Tasks das Datum übernimmt und die genaue Frist im Text steht.

Der Demo-Modus (`mailhelp --demo`) zeigt Mailhelp mit 30 vorbereiteten Beispielmails: „Demo starten“ öffnet für zwei Stunden eine eigene Kopie in der normalen Oberfläche. Bestätigungen werden nur in der Demo angelegt, alle Vorschläge sind ohne Rückfrage entscheidbar, und „Demo neu starten“ setzt die eigene Kopie zurück. Einrichtung, Konten und KI-Funktionen sind gesperrt.

Alle Änderungen früherer Versionen stehen im [CHANGELOG](CHANGELOG.md).

## Funktionen

- **Mehrere Postfächer:** IMAP-Abruf mit getrennten Kontoidentitäten und Wiederaufnahme
  gespeicherter Verarbeitungsschritte nach einem Neustart. Neue Postfächer werden mit Server,
  Ordnern und Zugangsdaten gemeinsam geprüft und ohne Dienstneustart aktiviert.
- **Gezielte Analyse:** Themen, ausgeschlossene Themen und Absenderfilter bestimmen, welche
  Nachrichten verarbeitet werden. Dokumente und Bildanhänge können einbezogen werden.
- **Aufgaben und Termine:** Vorschläge enthalten Belege und Rückfragen bei fehlenden oder
  widersprüchlichen Angaben. Der Abgleich berücksichtigt vorhandene Einträge und offene
  Entscheidungen, um doppelte Aktionen zu vermeiden. Angelegte Einträge werden durch einen
  frischen Abruf beim Anbieter nachgeprüft.
- **Einstellungen je Postfach:** Eigene Zielprofile, Themen, Signaturen, Ruhezeiten,
  Benachrichtigungen, Termindauern und Aufbewahrungsregeln mit globaler Vererbung.
- **Telegram und Web-App:** Vorschläge prüfen, klären, bearbeiten, bestätigen oder verwerfen,
  auf dem Telefon auch per Wischgeste. Die installierbare Web-App funktioniert auch ohne Telegram
  und bietet Verlauf, Auswertung, Lernen, Einstellungssuche und einen Hilfschat.
- **IServ-Elternbriefe:** Briefe aus dem IServ-Elternbriefmodul werden wie Mails verarbeitet,
  einschließlich Anhängen, und gelten immer als relevant.
- **Optional:** Antwortentwürfe im Ursprungspostfach, Postfach-Briefings, Web-Push und
  Tätigkeitsberichte mit XLSX-Export.

Antwortentwürfe werden nur im IMAP-Entwurfsordner abgelegt. Mailhelp versendet keine E-Mails.

### Unterstützte Dienste

| Bereich | Dienste |
| --- | --- |
| E-Mail | IMAP-Postfächer |
| Schule | IServ-Elternbriefe (Lesezugriff über die Weboberfläche, keine offizielle API) |
| Kalender | Google Kalender, Outlook / Microsoft 365, CalDAV |
| Aufgaben | Todoist, Microsoft To Do, Google Tasks, Notion, CalDAV-Aufgabenlisten, Apple Erinnerungen über iCloud-CalDAV |
| KI-Auswertung | OpenRouter; experimentell Ollama |
| Bedienung | Telegram, lokale Weboberfläche und PWA |

## Schnellstart

Voraussetzungen: Python **3.12.x** oder Docker mit Compose, ein IMAP-Postfach und Zugangsdaten
für die verwendeten Dienste.

### Windows 11

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.lock
.venv\Scripts\python -m pip install --no-deps -e .
.venv\Scripts\mailhelp
```

### Linux

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
.venv/bin/python -m pip install --no-deps -e .
.venv/bin/mailhelp
```

Ohne `config.yaml` startet ein geschützter Einrichtungsassistent. Das Terminal zeigt einen
Code; damit koppelt der Browser unter **http://127.0.0.1:8765** und führt durch Web-Zugang,
Postfach, KI-Anbieter, Kalender und Aufgaben. Schritt für Schritt beschreibt das die
[Ersteinrichtung](docs/Ersteinrichtung.md).

Für eine manuelle Konfiguration stattdessen `config.example.yaml` nach `config.yaml`,
`.env.example` nach `.env` und `irrelevant-senders.example.json` nach
`irrelevant-senders.json` kopieren und anpassen.

### Docker

```sh
docker compose -f compose.setup.yaml up --build
```

Den ausgegebenen Einmalcode unter `http://localhost:8765/anmelden` eingeben. Konfiguration,
Zugangsdaten, Zustände und Logs bleiben im benannten Volume `mailhelp-config`. Die
`compose.yaml` verwendet eine manuell angelegte Konfiguration; Einzelheiten stehen in
[Betrieb und Update](docs/Betrieb.md). Eine getrennte Demo-Instanz ohne Internetzugang startet
`compose.demo.yaml` (siehe dort, Abschnitt Demo-Instanz).

### Prüfen und starten

```sh
mailhelp --check --config-directory .
mailhelp --check-access --config-directory .
mailhelp --max-mails 10 --config-directory .
mailhelp --config-directory .
```

`--check` prüft die Konfiguration ohne Netzwerkzugriff, `--check-access` die Zugänge (ohne
Aufgaben oder Termine anzulegen). `--max-mails 10` begrenzt einen einzelnen Durchlauf; ohne
diese Optionen läuft Mailhelp als Dienst. Pro Datenverzeichnis läuft nur eine Instanz.

## Konfiguration

| Datei | Inhalt |
| --- | --- |
| `config.yaml` | Postfächer, Ziele, Betriebsart, Zeitzone, Limits, Benachrichtigungen und Aufbewahrung |
| `prompts.yaml` | Prompts, Modelle und LLM-Parameter für die Analyseschritte |
| `decisions_prompts.yaml` | Konfiguration der Standard-Relevanzprüfung |
| `topics.yaml` | Relevante Themen, optional auf einzelne Postfächer begrenzt |
| `irrelevant_topics.yaml` | Ausgeschlossene Themen |
| `irrelevant-senders.json` | Globale und postfachbezogene Absenderfilter |
| `.env` | Zugangsdaten, Tokens und Sitzungsschlüssel; alternativ Prozessumgebung |

[config.example.yaml](config.example.yaml) und [.env.example](.env.example) zeigen alle
Einstellungen und Geheimnisnamen. Prozessvariablen haben Vorrang vor `.env`. Fast alles lässt
sich auch in der Weboberfläche unter **Einstellungen** ändern; jede Einstellung erklärt die
[Einstellungsreferenz](docs/Web-Einstellungen.md). Mit `test_mode: true` werden Kalender- und
Aufgabenaktionen nur simuliert.

## Datenschutz und Sicherheit

Die Mailanalyse liest das Postfach, ohne Nachrichten oder Lesestatus zu ändern. Bei externen
KI-Diensten werden ausgewählte Mailinhalte an die konfigurierten Anbieter übertragen; lokale
Ausführung bedeutet daher nicht automatisch ausschließlich lokale Verarbeitung.

Zustände werden als lesbare JSON-Dateien, Ereignisse als getrennte JSONL-Logs gespeichert.
Mailzustände (Schema 9) und offene Entscheidungen bleiben über Neustarts erhalten.
Zugangsdaten werden nicht protokolliert. Die ausgelieferte `config.example.yaml` schaltet
vollständige KI-Anfrage- und Antwortlogs ausdrücklich ein; für einen Betrieb ohne diese
Inhalte `logging.llm.include_requests` und `logging.llm.include_responses` auf `false` setzen.

Externe Schreibaktionen sind an Vorschlagsversion, Ziel und ausdrückliche Freigabe gebunden;
unklare Schreibresultate werden vor einer Wiederholung abgeglichen. Webaktionen prüfen
Sitzung, CSRF-Schutz, Version und Idempotenz. Hinweise für betriebene Instanzen stehen in der
[Datenschutzerklärung](DATENSCHUTZ.md) und den [Nutzungsbedingungen](NUTZUNGSBEDINGUNGEN.md);
beide Vorlagen müssen an den jeweiligen Betrieb angepasst werden.

## Entwicklung

Automatisierte Tests verwenden synthetische Daten und simulierte externe Dienste. Die
vollständige Prüfung baut die Pakete und erzwingt **100 % Zeilen- und Branch-Abdeckung**
des eigenen Codes einschließlich der Entwicklungswerkzeuge:

```sh
python -m devtools.check full --workers 12
python -m pytest ui_tests -n 6 --dist worksteal --no-cov
```

`--workers` an die Zahl der Rechenkerne anpassen; ohne Angabe läuft die vollständige Prüfung
seriell. Python- und Browserprüfung nicht gleichzeitig starten, weil die Zeitmessungen sonst
unzuverlässig werden. `full` führt auch die 300-ms-Messung der Aktionsannahme separat ohne
parallele Worker und Coverage-Messung aus. Die funktionale Prüfung, dass eine gehaltene
Anwendungssperre die Annahme nicht blockiert, bleibt im vollständigen Coverage-Lauf.

Die Dauer der vollständigen Abnahme misst `python -m devtools.timing run <Bezeichnung>
--output <Datei>`: beide Befehle nacheinander, reale Zeit einschließlich Paketbau.
`summary` bildet den Median der vollständigen Läufe, `compare` die Einsparung in Prozent.

Für kurze Rückmeldungen während der Entwicklung stehen folgende Befehle bereit.
Die vollständige Abnahme läuft weiterhin mit den beiden Befehlen oben.

| Prüfziel | Befehl |
| --- | --- |
| Mailabruf und gespeicherter Fortschritt | `python -m devtools.check tdd mailbox` |
| Befehlsannahme und Webaktionen | `python -m devtools.check tdd commands` |
| Entwürfe und Neustart | `python -m devtools.check tdd drafts` |
| Einzelne Datei oder pytest-Testkennung | `python -m devtools.check tdd tests/services/test_draft_recovery.py` |
| Breite Auswahl ohne langsame, Prozess-, Last- und E2E-Fälle | `python -m devtools.check fast --workers 12` |
| Browser-Kurzprüfung | `python -m devtools.check ui` |
| Nur die mit `smoke` markierten Anmeldetests | `python -m devtools.check ui ui_tests/test_ui_login.py` |

`tdd` misst inklusive Startzeit und scheitert ab 15 Sekunden. Fehlende Pfade
und Auswahlen ohne Tests lassen pytest fehlschlagen. Das Mutationsaudit läuft
getrennt unter Linux wöchentlich oder manuell mit `python -m devtools.check mutation`.

Lint und Typprüfung:

```sh
python -m pip install -r requirements-lint.lock
python -m ruff check src tests ui_tests devtools
python -m mypy
```

mypy verlangt für jede Funktion vollständige Typangaben; Schichten, Funktionslänge und
Parameterzahl prüfen `tests/unit/test_layers.py` und `tests/unit/test_limits.py`. Die
Browsertests decken Desktop-, Mobil- und schmale Telefonansichten, große Bildschirme,
Barrierefreiheit und 100 % der JavaScript-Blöcke ab.

Entwicklungsregeln stehen in [AGENTS.md](AGENTS.md), der Aufbau in der
[Architektur](docs/Architektur.md), technische Verträge in der
[Projektspezifikation](Mailhelp-Projektspezifikation.md).

## Dokumentation

Das [Inhaltsverzeichnis](docs/README.md) führt alle aktuellen Anleitungen auf:
[Ersteinrichtung](docs/Ersteinrichtung.md) · [Konten verwalten](docs/Konten-verwalten.md) ·
[Kalender und Aufgaben verbinden](docs/Ziele-einrichten.md) · [Bedienung](docs/Bedienung.md) ·
[Fehler beheben](docs/Fehlerbehebung.md) · [Betrieb und Update](docs/Betrieb.md) ·
[Einstellungen](docs/Web-Einstellungen.md). Abgeschlossene Pläne und Release-Berichte liegen
im [Archiv](docs/archiv/). Die statische Projektwebsite liegt unter [website/](website/).

Serveränderungen müssen nach erfolgreicher Prüfung vor Abschluss der Arbeit in der
Betriebsdokumentation und den betroffenen Vorlagen nachgeführt werden; siehe
[Entwicklungsregeln](AGENTS.md). Das vollständige Serverhandbuch mit Neuaufbau,
Reparatur, Wiederherstellung und geheimnisfreien Konfigurationsvorlagen steht im
[Serverhandbuch](docs/Serverhandbuch.md) mit [Vorlagen](ops/server/README.md).

[Planung 8.1](docs/Planung-8.1.md) beschreibt die vereinfachte Postfacheinrichtung
mit Anbieterauswahl, automatischen IMAP-Einstellungen und OAuth2 für Gmail und
Microsoft-Postfächer. Zusätzlich enthält sie den Fix für blockierte Terminrückfragen
beim Ergänzen eines Datums zu einer bekannten Uhrzeit sowie die gezielte Wiederaufnahme
betroffener Vorgänge. Den aktuellen Umsetzungs- und Prüfstand dokumentiert
[Release 8.1](docs/Release-8.1.md).

## Lizenz

Mailhelp wird unter der [MIT-Lizenz](LICENSE) bereitgestellt.
