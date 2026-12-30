# Änderungen

## 11.0.8 – Deployment von 11.0.7 dokumentieren

- Betriebsnachweis, Serverhandbuch und Vorlagen beschreiben den Wechsel von Produktion, Demo und Kundeninstanz auf 11.0.7 mit sechs Host-Paketen, Sicherungen und Rückkehr auf 11.0.5.

## 11.0.7 – Relevanz mit Anhangstext, keine vergangenen Daten als Frist

- Die Relevanzprüfung mit Jev erhält jetzt auch den Text der Anhänge und den gelesenen Bildtext. Bisher sah sie bei weitergeleiteten Dokumenten nur Betreff und Mailtext und sortierte sie teils aus. Mailtext und Anhänge teilen sich `max_mail_characters`, bis zu ein Viertel bleibt für Anhänge reserviert.
- Geburtsdaten, Sendezeiten zitierter Nachrichten und andere vergangene Daten erscheinen nicht mehr als Frist: weder unter „Heute“, im Briefing und in der Telegram-Zusammenfassung noch auf der Mailseite und im Hinweis auf eine fehlende Aufgabe. Zeiträume bleiben bis zum letzten Tag sichtbar.
- Fragen, Themen, Prompts und Fingerabdruck der Auswertung bleiben gleich. Bereits verarbeitete Mails werden nicht neu bewertet.

## 11.0.6 – Deployment von 11.0.5 dokumentieren

- Betriebsnachweis, Serverhandbuch und Vorlagen beschreiben den Wechsel von Produktion, Demo und Kundeninstanz auf 11.0.5 mit Sicherungen und Rückkehr auf 11.0.3.

## 11.0.5 – Verarbeitungslücken im Status übersichtlich anzeigen

- Die Statusseite nennt unter „Verarbeitungslücken“ nur noch Ordner mit Lücken oder unvollständiger Prüfung. Ohne Auffälligkeiten steht dort ein Satz mit der Zahl der geprüften Ordner. Die vollständige Liste lässt sich aufklappen.
- Prüfzeiten erscheinen als Ortszeit statt als technischer Zeitstempel, auch in der Problemübersicht.
- Der Link „Postfächer“ darunter ist jetzt ein Button und auf dem Handy groß genug zum Tippen.

## 11.0.4 – Deployment von 11.0.3 dokumentieren

- Betriebsnachweis, Serverhandbuch und Vorlagen beschreiben den Wechsel von Produktion, Demo und Kundeninstanz auf 11.0.3 mit neuen Promptdateien, dem abgebrochenen ersten Versuch, Sicherungen und Rückkehr auf 11.0.1.

## 11.0.3 – Neue KI-Modelle und mehr Platz nach abgebrochenen Zusammenfassungen

- Standardmodell ist `deepseek/deepseek-v4.1-flash-1214` (Fassung vom 14.12.2026), für die Relevanz `typesafe/jev-1.16`. Grundlage ist ein Vergleich mit synthetischen Mails und den Verbrauchszahlen der Produktion ([Releasebericht](docs/Release-11.0.md#1103--modellwechsel)).
- Bricht eine Zusammenfassung am Ausgabelimit von 6.000 Tokens ab, folgt einmal dieselbe Anfrage mit 10.000 Tokens. Bisher wiederholte Mailhelp sie mit demselben Limit. Alle anderen Anfragen behalten ihr Limit.
- `output_token_retry` in `prompts.yaml` darf ohne `system_prompt` stehen, wenn es `max_tokens` nennt.
- Eine eigene `prompts.yaml` oder `decisions_prompts.yaml` übernimmt die neuen Modelle erst nach bewusstem Ersetzen. Mails, deren Verarbeitung beim Wechsel noch läuft, werden zurückgehalten; vor dem Umstellen die Warteschlange leerlaufen lassen.

## 11.0.2 – Deployment von 11.0.1 dokumentieren

- Betriebsnachweis, Serverhandbuch und Vorlagen beschreiben den Wechsel von Produktion, Demo und Kundeninstanz auf 11.0.1 mit Hostupdate, Kernelwechsel, Sicherungen und Rückkehr auf 10.0.0.

## 11.0.1 – Offene Mails nach dem Update weiterführen

- Die Vorlaufzeiten für Wiedervorlagen (seit 10.2) zählten irrtümlich zur Auswertungskonfiguration. Nach einem Update von 10.1 oder älter und nach jeder Änderung dieser Zeiten blieben nicht abgeschlossene Mails mit dem Hinweis auf eine geänderte Konfiguration liegen. Beides ist behoben; Mails aus 10.2 bis 11.0.0 laufen ebenfalls weiter.

## 11.0.0 – AP R3 – Mailhelp 11.0 freigeben

- Mailhelp 11.0 bündelt 38 Funktionen für Störungsanzeige, Wiedervorlage, Mailverläufe, Vorgänge, Kalender, Suche, Dokumente, Datenschutz und Kosten. Der [Releasebericht](docs/Release-11.0.md) enthält Abnahme, Upgrade, Grenzen und Rückkehrverfahren.
- Die Datenschutzerklärung nennt persönliche Ansicht, Dokumentenarchiv und Export mit ihrer Speicherdauer.

## 10.11.3 – AP R2 – Gemeinsame Abnahme und Postfachrechte

- Gespeicherte Suchen, Terminvorbereitungen und Direktlinks berücksichtigen den aktuellen Postfachzugriff auch nach Entzug.
- Elternbriefe aus IServ gelten als Teil ihres Postfachs. Seit 10.8.0 fehlten sie im Dokumentenarchiv und seit 10.9.2 im Export, weil nur IMAP-Postfächer als freigegeben galten.
- „Verbrauch“ zeigt große Punktzahlen ausgeschrieben und Schritte mit ihrem Namen. Mails ohne Änderung im Zeitraum werden dafür nicht mehr gelesen.
- Abruf-, Warteschlangen- und Abgleichzeiten zählen nicht mehr zur Durchlaufzeit einer Mail. Hinweise auf langsame Schritte nennen Zeitraum und Dauer in lesbarer Form.
- `metrics.warning_points_per_day` lässt sich in den Einstellungen ändern. Hilfe und Spezifikation beschreiben 10.10 und 10.11.

## 10.11.2 – AP R1 – Upgrade und Rückkehr erproben

- Die isolierte Upgradeprobe prüft 10.0.0, 10.0.2 und 10.11.1 auf direktem und schrittweisem Weg mit getrennten Sicherungen.

## 10.11.1 – AP B2 – Getrennte Wiederherstellung erproben

- Die Betriebsprobe vergleicht Warteschlangen, Wiedervorlagen, Rechte und Verbrauch nach einem simulierten Ausfall beider Instanzen.

## 10.11.0 – AP B1 – Kundenrechte und Kontowechsel prüfen

- Eine neue Abnahme verbindet Einladung, gespeicherte Suche, ZIP-Export und Sitzungsentzug mit einer zweiten Instanz.

## 10.10.3 – AP 78 – Modelle nach Schwierigkeit auswählen

- Optional wählt Mailhelp je Schritt vor dem ersten Aufruf genau eine von zwei eingerichteten Routen. Die feste Auswahl bleibt Standard.

## 10.10.2 – AP 84 – Langsame Verarbeitung erkennen

- Die Problemübersicht meldet wiederholt langsame technische Schritte getrennt und ohne Wartezeiten auf Freigaben.

## 10.10.1 – AP 82 – Verbrauchsspitzen melden

- Die Verbrauchsseite vergleicht Tagespunkte und Aufrufzahlen mit den sieben Vortagen und dem optionalen Tageswert.

## 10.10.0 – AP 80 – Einsparungen ausweisen

- Verbrauch trennt vermiedene Aufrufe je Postfach und Schritt von geschätzten Punkten, Tokens und Betreiberkosten.

## 10.9.2 – AP 69 – Persönliche Daten vollständig exportieren

- Unter Datenschutz entsteht ein privates ZIP mit Übersicht, JSON-Dateien, verfügbaren Originalen und Prüfsummen. Eine einmalige, fünf Minuten gültige Anforderung ist an die Sitzung und den freigegebenen Bestand gebunden.

## 10.9.1 – AP 70 – Übertragene Datenarten je KI-Aufruf offenlegen

- Die Datenschutzseite zeigt für KI-Aufrufe Zeitpunkt, Zweck, Dienst, Modell, Datenarten und bekannten Übertragungsstand. Wiederverwendung ist separat gekennzeichnet. Die Anzeige benötigt keine Speicherung vollständiger Anfragen.

## 10.9.0 – AP 73 – Absendernamen und tatsächliche Absenderadresse abgleichen

- Mailansicht und Absagevorschläge zeigen Anzeigename und Adresse getrennt. Hinweise vergleichen die Absenderzeile mit freigegebenen Namen und Aliasadressen im persönlichen Kontext. Sie erteilen keine Freigabe.

## 10.8.4 – AP 62 – Verträge und mögliche Kündigungsfristen erkennen

- Die Dokumentansicht zeigt Vertragsklauseln und berechnet bei eindeutigen Angaben einen lokalen Prüftermin. Feste Stichtage und relative Fristen vor Vertragsende werden mit Rechenweg angezeigt. Abweichende Fassungen erfordern eine neue Auswahl. Es erfolgt weder Versand noch Kalenderanlage.

## 10.8.3 – AP 66 – Dokumentfassungen mit Aufgaben und Terminen verknüpfen

- Aufgaben, Terminvorschläge und eindeutig zugeordnete Kalendereinträge öffnen die Dokumentauswahl. Interne Bezüge gelten je Fassung und Ziel. Eine höhere Versionsnummer bietet einen Wechsel an. Erst die bestätigte Auswahl ersetzt den Bezug. Kein Anhang oder Link gelangt zum Anbieter.

## 10.8.2 – AP 64 – Dokumentversionen erkennen und vergleichbar machen

- Gleiche SHA-256-Prüfsummen gespeicherter Originale zeigen weitere Quellen. Eine gemeinsame Referenz, Vertragsnummer, Formularnummer oder ein Aktenzeichen bietet den Vergleich mit Quelle und Datum an. Nur eine ausdrückliche Auswahl setzt die gültige Fassung.

## 10.8.1 – AP 63 – Dokumente automatisch kategorisieren

- Die Einträge unter document_categories in topics.yaml liefern Kategorien und Suchbegriffe. Genau eine passende Kategorie zeigt ihren Textbeleg. Bei mehreren Treffern bleibt die Auswahl offen. Bestätigte Korrekturen bleiben für die Fassung in web-documents.json erhalten.

## 10.8.0 – AP 59 – Ein durchsuchbares Dokumentenarchiv aufbauen

- Über Suche → Dokumentenarchiv lassen sich Dateiname, Typ, Mail, Eingangsdatum und erfolgreich gelesener Text durchsuchen. Jede Quelle öffnet ihre eigene Mail, Vorschau und verfügbare Originaldatei. Nach Entfernung des Mailinhalts entfällt der Zugriff. Es entsteht keine zweite Kopie.

## 10.7.6 – Abnahme – Startseite, Suche und Ansicht gemeinsam prüfen

- Dunkle Darstellung, gespeicherte Suche, vereinfachte Ansicht, getippter Text und Rollenwechsel in einem Weg geprüft: auf Desktop und Telefon, mit der Tastatur, auf Deutsch und Englisch.
- Rückkehr auf 10.6.6 geprüft. Ergebnisse, Grenzen und Rückkehrwege stehen in docs/Release-10.7.md.

## 10.7.5 – AP 58 – Eine vereinfachte Bedienung anbieten

- Unter „Ansicht“ gibt es eine vereinfachte Ansicht: Das Menü zeigt nur Offen, Kalender, Probleme und Suche, Filter und Belege sind zugeklappt.
- Titel, Zeit, Ziel, Version, Folgen und Warnungen bleiben vor jeder Bestätigung sichtbar. Rechte und Bestätigungen ändern sich nicht.
- Der Weg zurück steht auf jeder Seite. Die eigene Navigation und die Karten der Startseite bleiben gespeichert.

## 10.7.4 – AP 50 – Suchanfragen und Filter persönlich speichern

- Suchen lassen sich unter eigenem Namen speichern, öffnen, umbenennen und löschen. Gespeichert wird nur die Abfrage, kein Treffer.
- Die Suche kennt Zeiträume und eine Sortierung nach Datum. „Nächste sieben Tage“ beginnt bei jedem Öffnen mit dem heutigen Tag, ein festes Datum bleibt.
- Eine gespeicherte Suche merkt sich das Postfach selbst, nicht seine Nummer. Fehlt der Zugriff, steht das auf der Seite und es wird nichts durchsucht.

## 10.7.3 – AP 51 – Tippfehler tolerieren und Treffer nach Relevanz ordnen

- Die Suche verzeiht Tippfehler: „Elternabned“ findet „Elternabend“. Solche Treffer sind als „Ähnliche Schreibweise“ gekennzeichnet.
- Genaue Titel und Kennungen stehen zuerst, dann Treffer im Titel, im Text, in ähnlicher Schreibweise und zuletzt sinngleiche Mails als eigene Trefferart.
- Nummern und Adressen gelten nur als Ganzes: Zwei ähnliche Vertragsnummern werden nicht mehr verwechselt.
- Jeder Bereich lässt sich einzeln durchsuchen und durchblättern, auch wenn währenddessen neue Mails eintreffen.
- Ein nicht mehr verfügbares Postfach wird genannt; die Suche weicht nicht mehr auf alle Postfächer aus.

## 10.7.2 – AP 46 – Die Startseite aus persönlichen Karten zusammenstellen

- Unter „Ansicht“ stellst du die Startseite aus Karten zusammen: Heute, die nächsten sieben Tage, Vorgänge, Kalender heute und morgen, Probleme. Reihenfolge und Auswahl gelten auf allen Geräten.
- Eine Vorschau zeigt den Entwurf vor dem Speichern, und die Standardansicht lässt sich jederzeit wiederherstellen.
- Offene Entscheidungen und wichtige Hinweise stehen immer auf der Startseite. Ausgeblendete Karten lesen keinen Kalender.

## 10.7.1 – AP 48 – Navigation individuell sortieren

- Unter „Ansicht“ lassen sich die Menüpunkte in eine eigene Reihenfolge bringen: mit Schaltflächen, Tastatur oder durch Ziehen. Änderungen sind bis zum Speichern ein Entwurf.
- Auf dem Telefon bilden die ersten vier Einträge die Leiste; „Offen“ behält dort immer einen Platz.
- Auf dem Telefon steht „Mehr“ wieder auf einer Höhe mit den anderen Einträgen der Leiste.
- Neue Menüpunkte erscheinen am Ende, und die Standardreihenfolge lässt sich wiederherstellen. Welche Seiten jemand sieht, entscheidet weiter allein die Rolle.

## 10.7.0 – AP 47 – Helle, dunkle und automatische Darstellung anbieten

- Unter „Ansicht“ wählst du helle, dunkle oder automatische Darstellung. Die Wahl gilt für deine Anmeldung auf allen Geräten.
- Nur „Automatisch“ folgt dem Gerät, auch wenn sich dessen Einstellung bei offener Seite ändert. Gedruckt wird immer auf hellem Grund.
- Betreiber und Kunde einer Instanz haben getrennte Ansichten.

## 10.6.6 – Abnahme – Kalender und Terminvorbereitung gemeinsam prüfen

- Gemeinsame Abnahme von Kalender und Terminvorbereitung: durchgängiger Weg vom Monat bis zur Mail und zurück, Ausfall und Rückkehr eines Kalenders, entzogene Unterlagen und Neustart – ohne Schreib- oder Modellaufruf und ohne Änderung am Bestand.
- Leistung mit 42 Tagen, drei Kalendern, 1.000 Einträgen und 100 Vorschlägen sowie Upgrade und Rückkehr gegenüber 10.5.6 geprüft; Ergebnisse und Grenzen in docs/Release-10.6.md.

## 10.6.5 – AP 45b – Terminvorbereitung mit Aufgaben und Unterlagen öffnen

- „Vorbereitung öffnen“ führt vom Kalendereintrag zu einer Seite mit geprüftem Zeitpunkt, bestätigten und offenen Änderungen, offenen Aufgaben, zugehörigen Mails und Unterlagen.
- Unsichere Zuordnungen stehen getrennt. Eine Auswahl gilt nur für die aktuelle Ansicht und ändert nichts am Bestand.
- Von der Mail geht es zurück zum Termin und von dort zum selben Tag im Kalender. Die Links gelten zwei Stunden für die eigene Anmeldung und enthalten keine Termindaten.
- Ist der Kalender nicht erreichbar oder der Termin gelöscht, privat geworden oder der Kalender gewechselt, zeigt die Seite keine alten Angaben.

## 10.6.4 – AP 45a – Termine ihren belegten Quellen zuordnen

- Grundlage der Terminvorbereitung: Mailhelp ermittelt zu einem Kalendereintrag die Mails, die ihn belegt anlegen, ändern, absagen oder als Einladung beschreiben. Entscheidend sind Konto, Kalender und Kennung, nie ein ähnlicher Titel.
- Ein verlegter Termin einer Serie behält seine Mails, die Termine der Folgewochen bleiben getrennt. Unsichere Zuordnungen, etwa eine Einladung mit gleicher Kennung von einem anderen Absender, bleiben Kandidaten zur Auswahl.
- Unterlagen erscheinen nur, solange Mail und Datei noch gespeichert sind. Der Dienst liest nur gespeicherte Daten; eine sichtbare Seite folgt mit 10.6.5.

## 10.6.3 – AP 42d – Monatsansicht und mobile Tageslisten ergänzen

- Der Kalender hat jetzt eine Monatsansicht: ganze Wochen als Tabelle mit bis zu drei Einträgen je Tag und einem Link zur vollständigen Tagesliste auf derselben Seite. Randtage sind als Vormonat oder Folgemonat bezeichnet.
- Der Wechsel zwischen Woche und Monat behält Datum und gewählte Kalender. Vor und zurück bewegt den Monat um einen Kalendermonat; vom 31. Januar geht es zum letzten Tag im Februar.
- Auf dem Handy erscheinen dieselben Tage als Liste ohne Querscrollen. Heute und der gewählte Tag stehen in Worten da.
- Behoben: In der Kalenderauswahl waren die Kästchen zu groß und die Kalendernamen auf mehrere Zeilen gequetscht.

## 10.6.2 – AP 42c – Wochenkalender mit Filtern und Vorschlägen anzeigen

- Neue Seite „Kalender“ (/kalender) in der Navigation: jede Woche mit den Terminen der verbundenen Kalender und den Terminvorschlägen, mit Datumswahl und Filter je Kalender, auch für Kunden und ohne JavaScript.
- Jeder Eintrag sagt in Worten, ob er beim Anbieter steht, nur vorgeschlagen ist, eine offene Änderung oder Absage hat, noch geprüft wird oder vom Kalender abweicht. Eine offene Verlegung lässt den Termin an seinem Platz und zeigt den neuen Zeitpunkt zusätzlich.
- Private Termine anderer erscheinen nur als „Belegt“. Kalender, die nicht vollständig gelesen wurden, stehen mit Grund, Prüfzeit und nächstem Schritt über den Tagen.
- Die Seiten „Sieben Tage“ und „Kalendertag“ verlinken die passende Woche. Die Seite liest nur: kein Schreibzugriff, kein Modellaufruf.

## 10.6.1 – AP 42b – Gebundene Kalender je Zeitraum lesen

- Mailhelp kann die verbundenen Kalender (Google, Outlook, CalDAV) für einen ganzen Zeitraum lesen und je Kalender sagen, ob die Antwort vollständig, unvollständig oder ausgefallen ist oder kein lesbarer Kalender verbunden ist. Ein langsamer Kalender hält die anderen nicht auf; Profile mit demselben Kalender teilen sich einen Abruf.
- Fällt eine spätere Seite aus, bleiben die schon gelesenen Termine erhalten und die Lücke wird benannt. Ohne Berechtigung wird nichts gezeigt; eine verspätete Antwort nach einem Zielwechsel wird verworfen.
- CalDAV-Serien werden als einzelne Termine vom Server angefordert; löst er eine Serie nicht auf, gilt der Kalender als unvollständig gelesen.
- Behoben: Eine fehlerhafte Eintragsliste oder ein ungültiges oder wiederholtes Seitentoken von Google sah beim strikten Lesen (Tagesvorschau, Tagesbriefing, Dublettenprüfung) wie ein vollständig gelesener Kalender aus; jetzt ist es ein Lesefehler.
- Noch keine sichtbare Kalenderseite; sie folgt mit 10.6.2.

## 10.6.0 – AP 42a – Kalenderzeiträume und Tagesbelegung berechnen

- Grundlage für den Kalender: Wochen (Montag bis Sonntag, ISO-Woche mit ISO-Jahr) und Monate in vollständigen Wochenzeilen (28, 35 oder 42 Tage) werden als lokale Tage berechnet, mit exakten UTC-Grenzen auch an Tagen der Zeitumstellung.
- Ein Termin über mehrere Tage erscheint an jedem Tag und zählt einmal. Private und vertrauliche Termine anderer verlieren Titel, Ort, Link und Kennung schon in der Berechnung und bleiben nur „Belegt“.
- Noch keine sichtbare Änderung und kein Kalenderabruf; die Tagesvorschau bleibt unverändert.

## 10.5.6 – Modelllauf zu 10.5 und Fehlalarme der Beleglage

- Modelllauf auf Korpus v5 (OpenRouter, 264 Aufrufe, 0,095 USD, Bericht quality-reports/v5-10.5.5-2026-12-25.json): Qualitätsgate bestanden, Erkennung durch das Modell unverändert; eine bessere Modellqualität ist damit nicht nachgewiesen (keine Promptänderung).
- Behoben: Die Beleglage meldete bei echten Modellausgaben sieben widersprüchliche Uhrzeiten, alle falsch. Das Ende einer Zeitspanne („von 13:00 bis 14:00 Uhr“) gehört jetzt auch bei wiederkehrenden Terminen ohne Datum zum Termin, Zeitstempel mit Sekunden („08:00:00“ im Kopf einer Weiterleitung) und ersetzte Uhrzeiten („statt um 09:30 Uhr“, „instead of“) zählen nicht mehr als zweite Uhrzeit. Übrig bleiben drei Fälle der bekannten Grenze.
- Behoben: Teilschritte, die nur den Aufgabentitel wiederholen („Beantworten“ für „Anfrage beantworten“) oder nur sagen, die Aufgabe zu erledigen („fristgerecht erledigen“), entfallen; Aufzählungen bleiben unverändert.
- Regressionstests mit den Wortlauten aus dem Lauf und ein Test, der die gespeicherten Modellausgaben ohne Modellaufruf nachrechnet (tests/evaluation/test_model_run_105.py).

## 10.5.5 – Gemeinsame Abnahme von KI-Qualität und persönlicher Intelligenz

- Eine gemeinsame Abnahme (tests/evaluation/test_acceptance_105.py) wertet einen gemischten deutsch-englischen Beispielbestand zuerst mit den Regeln von 10.4 und dann mit denen von 10.5 aus: Archivfragen 1 → 6 von 6 gefunden, Teilschritte für 1 → 3 von 6 Aufgaben, kein Teilschritt ohne Beleg, eine richtige Zuordnung und eine Rückfrage durch das Kontextwissen, keine falsche; dazu Korrekturen je Feld.
- Eine Qualitätsverbesserung mit einem echten Modell ist nicht nachgewiesen: Dafür ist ein eigens freigegebener Modelllauf nötig. Keine Verhaltensänderung gegenüber 10.5.4.
- Abnahmebericht mit Commits, Prüfungen, Grenzen und Rückkehrverfahren: docs/Release-10.5.md; Planung 10.5 als umgesetzt markiert.

## 10.5.4 – AP 32 – Korrekturen der KI-Vorschläge je Feld auswerten

- Lernen → Vorschläge zeigt „Korrekturen je Feld“: Datum, Uhrzeit, Ort, Frist und Titel mit Fallzahl und Nenner („4 von 20 · 20 %“), insgesamt, je Vorschlagsart, Monat und Konfigurationsstand, im gewählten Zeitraum.
- Verglichen werden die erste Fassung der Analyse und die entschiedene Fassung; mehrmaliges Ändern zählt einmal. Formatänderungen, neue Sachlage (spätere Mail, verlegter Termin), fehlende Erstwerte, Ablehnungen und Vorschläge ohne Erstfassung stehen getrennt. Ohne vergleichbare Fälle keine Quote.
- Die Annahmequote bleibt unverändert; die Auswertung speichert nichts und wird bei jeder Anzeige aus den gespeicherten Fassungen abgeleitet.
- Behoben: Auf Telefonen waren die Sortierlinks und Themenlinks der Auswertungstabellen nur 21 Pixel hoch; Links in Tabellenköpfen und -zellen haben jetzt eine Tippfläche von 44 Pixeln. Die Seite hatte bisher keinen Browsertest; der neue prüft sie auf allen Geräten.

## 10.5.3 – AP 25 – Das Mailarchiv nach Bedeutung durchsuchen

- Archivfragen finden zusätzlich Mails, die dasselbe mit anderen Worten sagen („Exkursion“ – „Klassenausflug“, „parcel“ – „Sendung“): lokales deutsch-englisches Wortfeld mit Grundformen und Wortbestandteilen, ohne Modell, ohne Embeddings und ohne neue Abhängigkeit.
- Gesucht wird nur in erlaubten Postfächern und im Zeitraum; jeder solche Beleg zeigt den Satz der Mail und „nach Bedeutung gefunden“. Abgeleitete Suchdaten gelten nur, solange die Mail unverändert besteht.
- Fällt die Erweiterung aus, antwortet die Wortsuche wie bisher, und die Seite nennt den Ausfall.
- Messung: 30 vorab festgelegte deutsche und englische Fragen; mit Bedeutungssuche stehen bei 29 die Sollquellen unter den ersten fünf Belegen, mit der Wortsuche allein bei keiner.

## 10.5.2 – AP 30 – Persönliches Kontextwissen verwalten

- Neue Seite „Kontextwissen“ (/kontext, Karte unter Lernen): Personen, Einrichtungen und Projekte mit Aliasen und Abkürzungen, Beziehung, Geltungsbereich (überall oder ein Projekt) und Herkunft. Ein Eintrag wirkt erst, wenn du ihn für die Analyse freigibst.
- Verwendet ein Vorschlag einen Alias, nennt die Karte den Eintrag als zusätzliche Quelle; Einträge des Projekts der Mail gehen vor. Ohne eindeutige Zuordnung fragt die Karte nach. Kontext ändert keine Angabe, und nennt die Mail den Namen selbst, gilt die Mail.
- Archivfragen mit einem Alias werden zusätzlich mit dem vollen Namen gesucht. Jede Änderung wirkt sofort: Gespeicherte Archivantworten und Hinweise aus dem alten Stand verfallen.
- Lokal, ohne Modellaufruf und ohne Prompt-Änderung. Änderungen prüfen Sitzung, CSRF, Stand und Idempotenzschlüssel. Neuer Bestand state/context.json, in der Datenschutzübersicht genannt.

## 10.5.1 – AP 26 – Unteraufgaben aus Fließtext vorschlagen

- Reiht ein Satz der Aufgabe mehrere Tätigkeiten aneinander („Formular ausfüllen, unterschreiben lassen und bis Freitag abgeben“), schlägt die Analyse sie als Teilschritte vor, jeweils mit dem Satz als Quelle. Feste Regeln ohne zusätzlichen Modellaufruf und ohne Prompt-Änderung; eine einfache Aufgabe bleibt ungeteilt, Schritte aus einer vorhandenen Aufzählung kommen nur einmal vor.
- Die Karte nennt im Web und in Telegram vor der Freigabe, wie der Zieldienst die Schritte anlegt (Unteraufgaben bei Google Tasks und Todoist, sonst Liste im Text), und wie viele Schritte über der Grenze von 20 nicht übernommen wurden.
- Neu auf der Seite der Teilschritte: „Alle Teilschritte verwerfen“ entfernt die Liste als neue Fassung; die Aufgabe selbst bleibt.

## 10.5.0 – AP 29 – Die Beleglage je erkanntem Feld anzeigen

- Jede Vorschlagskarte zeigt unter „Beleglage“ für Datum, Uhrzeit und Ort eines Termins und die Frist einer Aufgabe, ob die Angabe ausdrücklich genannt, abgeleitet, widersprüchlich, nicht genannt oder von dir eingetragen ist; die belegende Textstelle klappt auf Abruf auf. Symbole stehen immer neben lesbarem Text, Prozentwerte gibt es nicht.
- Eine zweite Uhrzeit in der Mail oder widersprechende zusammengeführte Quellen erscheinen als „widersprüchlich“ mit beiden Stellen und als Hinweis auf der geschlossenen Karte; Endzeit und Uhrzeiten anderer Vorschläge derselben Mail zählen nicht.
- Eine Korrektur kennzeichnet nur die geänderte Angabe als Nutzereingabe. Ist der Mailtext entfernt oder die Freigabe gesendeter Nachrichten widerrufen, bleibt keine Textstelle sichtbar.

## 10.4.2 – Gemeinsame Abnahme von Vorgängen und Projekten

- Eine gemeinsame Abnahme spielt zwei gleichnamige Projekte mit verschiedenen Projektnummern durch: Eine Aufgabe wird in einen Vorgang des anderen Projekts verschoben, eine Aufgabe erledigt und eine Quelle aus ihrem Vorgang gelöst. Projekt, Vorgang, Wochenübersicht und Erinnerungen zeigen danach dieselben Fristen und nichts aus dem anderen Projekt.
- Abnahmebericht mit Prüfungen, Grenzen und Rückkehrverfahren: docs/Release-10.4.md; Planung 10.4 als umgesetzt markiert.

## 10.4.1 – AP 31 – Projekte aus wiederkehrenden Zusammenhängen erkennen

- Neue Seite „Projekte“ (/projekte, Link auf der Seite der Vorgänge): Vorgänge eines Postfachs, deren Mails dieselbe bezeichnete Nummer tragen (Projekt-Nr., Aktenzeichen, Auftragsnummer, Geschäftszeichen, Reference), werden mit den Fundstellen als Quellen zum Projekt vorgeschlagen; gleiche Absender und Themen sind nur zusätzliche Belege.
- Nutzer benennen und bestätigen Vorschläge, lehnen sie ab, nehmen Vorgänge heraus oder fügen weitere hinzu. Abgelehnte Vorschläge und herausgenommene Vorgänge erscheinen auch nach einem Neustart erst mit geänderter Beleglage wieder.
- Das Projekt zeigt nächste Frist und nächsten Termin über alle Vorgänge, offene Punkte und Quellen, jeweils aus dem aktuellen Stand: entzogene Mails und aufgelöste Vorgänge verschwinden sofort aus der Zusammenfassung. Ein Projekt enthält nie Vorgänge eines anderen Postfachs.
- Änderungen prüfen Sitzung, CSRF, Stand und Idempotenzschlüssel; Kunden haben dieselben Rechte. Neuer Bestand state/projects.json, in der Datenschutzübersicht genannt.

## 10.4.0 – AP 19 – Offene Vorgänge mit Quellen und Fristen zusammenführen

- Neue Seite „Vorgänge und Fristen“ (/vorgaenge, Link „Alle Vorgänge“ auf der Karte Heute): Ein Vorgang bündelt Mails, Aufgaben, Termine und Vorschläge eines Anlasses und zeigt nächste Frist, nächsten Termin, Zuständigkeit und offene Punkte; jedes Element behält seinen eigenen Stand und seine eigenen Aktionen.
- Mails desselben Gesprächs werden zum Zusammenführen vorgeschlagen; ein abgelehnter Vorschlag kehrt erst mit einer weiteren Mail wieder. Auf der Mailseite lässt sich ein Vorgang anlegen oder erweitern, nur innerhalb eines Postfachs.
- Zuordnung lösen, Trennen, Zusammenführen und Auflösen ändern keinen Vorschlag, löschen keinen Termin und verschicken keine Erinnerung. Änderungen prüfen Sitzung, CSRF, Stand und Idempotenzschlüssel.
- In der Siebentageübersicht nennt eine Frist ihren Vorgang, ohne doppelt zu erscheinen. Die Datenschutzübersicht nennt den neuen Bestand (state/cases.json).

## 10.3.3 – Gemeinsame Abnahme von Verlauf, eigenen Zusagen und Korrekturen

- Eine gemeinsame Abnahme spielt ein Gespräch mit zwei Eingangsmails, einer gesendeten Zusage und einer widersprechenden Frist durch: Die Frist wird mit beiden Quellen korrigiert, die Zusage bleibt der eigenen Nachricht zugeordnet, nichts wird ohne Bestätigung angelegt.
- Nach dem Widerruf der Freigabe gesendeter Nachrichten zeigen Vorschlagskarte, Telegram-Nachricht, Vorschlagsabgleich und Archivantworten statt einer Stelle daraus einen Hinweis; zwischengespeicherte Archivantworten verfallen mit der Änderung der Freigabe, neue Analysen erhalten die Nachricht nicht.
- Behoben: Eine übernommene Neuanalyse übernahm den neuen Beleg, behielt aber die Verlaufsquelle der alten Fassung.
- Abnahmebericht mit Prüfungen, Grenzen und Rückkehrverfahren: docs/Release-10.3.md.

## 10.3.2 – AP 27 – Widersprüche zwischen Nachrichten auflösen oder vorlegen

- Eine ausdrückliche Korrektur desselben Absenders im selben Verlauf ändert genau den passenden Vorschlag; die Karte zeigt unter „Korrigiert durch eine spätere Mail“ für Zeit, Frist, Ort und Videolink den bisherigen und den neuen Wert, jeweils mit seiner Quelle. Die Änderung ist eine neue Fassung und braucht eine neue Bestätigung.
- Korrekturen anderer Absender und Korrekturen, die zu mehreren Vorschlägen passen, werden zur Entscheidung vorgelegt. Ein späteres Zitat des alten Texts macht eine Korrektur nicht rückgängig; gleichnamige Termine an verschiedenen Tagen bleiben getrennt.
- Bereits angelegte Termine werden über den bestehenden Abgleich gefunden; ihr Kalendereintrag ändert sich erst nach einer neuen Freigabe.

## 10.3.1 – AP 23 – Den verfügbaren Mailverlauf in die Analyse einbeziehen

- Zusammenfassung, Handlungserkennung und Extraktion erhalten die früheren Beiträge des Gesprächs: in Reihenfolge, ohne wiederholte Zitate, je Beitrag mit Sprecher (eigene Nachricht oder andere Person), Quelle und Version, in Abschnitten und mit benannten Auslassungen und Lücken. Gesendete Nachrichten gehören nur mit Freigabe dazu.
- Der Verlauf erreicht ein Modell nur in Schritten, deren Promptvorlage ihn erklärt. Die Vorlagen des Repositorys tun das noch nicht; ihre Änderung braucht eine freigegebene Modellbewertung (docs/Release-10.3.md).
- Vorschläge nennen den früheren Beitrag, aus dem ihr Beleg stammt, und wer ihn schrieb; die Mailseite zeigt, wie viel des Verlaufs die Analyse erhielt, und Lücken im Verlauf. Eine geänderte oder gesperrte Quelle verhindert die Wiederverwendung früherer Ergebnisse.

## 10.3.0 – AP 24 – Gesendete Nachrichten in den Verlauf einbeziehen

- Je Postfach lassen sich unter Postfach → Verlauf ein Gesendet-Ordner wählen und ausdrücklich für Verlauf und Analyse freigeben (imap.mailboxes[].sent_folder, sent_enabled; Standard aus). Mailhelp liest ihn nur, beim Abruf, und übernimmt nur Nachrichten der eigenen Adressen und Aliase; Entwürfe bleiben draußen.
- Der Mailverlauf zeigt eigene Nachrichten als „Eigene Antwort“ an ihrer Stelle; Kopien mit gleicher Message-ID erscheinen einmal.
- Ein Widerruf sperrt die Nachrichten sofort und löscht die Kopien beim nächsten Abruf; die Datenschutzübersicht nennt Umfang und Grenzen.

## 10.2.2 – Gemeinsame Abnahme von Wiedervorlage und Siebentageübersicht

- Eine gemeinsame Abnahme belegt: Eine in der Wochenansicht geöffnete Freitagsfrist, eine verschobene zweite Erinnerung und ein auf einem anderen Gerät erledigter Vorgang führen auch nach einem Neustart zu übereinstimmender Woche, Wiedervorlage und Zustellung ohne Doppelnachricht.
- Abnahmebericht mit Prüfungen, Grenzen und Rückkehrverfahren: docs/Release-10.2.md.

## 10.2.1 – AP 16 – Eine rollierende Siebentageübersicht anbieten

- Mailhelp zeigt unter /woche heute und die sechs folgenden lokalen Tage mit Terminen, Aufgaben, Rückmeldefristen und Wiedervorlagen. Überfälliges steht gesondert, mehrtägige Termine zählen einmal, Datenlücken sind benannt.
- Jede Zeile ist als Vorschlag oder übernommen gekennzeichnet und führt zu ihrer Quelle; die Karte Heute verlinkt die Seite.

## 10.2.0 – AP 22 – Persönliche Vorlaufzeiten und Eskalationen festlegen

- Mailhelp erinnert unter /wiedervorlage an offene Mails, Aufgaben und Termine nach eigenen Stufen je Art und Wichtigkeit. Einzelne Vorgänge erhalten eigene Stufen; Erinnerungen bleiben lokal und legen keinen Eintrag beim Anbieter an.
- Neue Kategorie follow_ups für Kanäle und Ruhezeiten; Standard aus (follow_ups.enabled).
- Eine verschobene Fälligkeit plant neu; nach Neustart oder Erledigen wird nichts doppelt gesendet.

## 10.1.6 – Abnahme der sechs Arbeitspakete

- Mailhelp erlaubt das Speichern der Warnfrist und dokumentiert die neuen Prüfungen in beiden Sprachen.

- Ausfallmeldungen aus Anmeldung und Verbindungsprüfung werden je Profil zusammengeführt und dem zugehörigen Postfach zugeordnet.
- Der Paketbau setzt auch den gzip-Zeitstempel der Landingpage-Archive auf null.

## 10.1.5 – AP 09 – Bestätigte Änderungen kontrolliert zurücknehmen

- Mailhelp bietet für belegte Google-Terminänderungen innerhalb des Entfernungsfensters eine separat zu bestätigende Korrektur an. Fehlende Belege oder ein abweichender Anbieterstand sperren die Rücknahme.

## 10.1.4 – AP 04 – Bei längerem Verbindungsausfall gezielt warnen

- Mailhelp warnt nach standardmäßig 30 Minuten über die aktivierten Kanäle für Betriebsprobleme. Die Zustellhistorie schützt vor Wiederholungen.

## 10.1.3 – AP 01 – Alle aktiven Probleme mit Auswirkung und Lösung bündeln

- Mailhelp bündelt aktuelle Störungen unter /probleme. Status und Banner führen zur Übersicht oder zum betroffenen Fall mit rollenabhängigen Lösungswegen.

## 10.1.2 – AP 05 – Lücken in der Mailverarbeitung erkennen

- Mailhelp vergleicht beim IMAP-Abruf sichtbare UIDs ab der Startgrenze mit ausstehenden Nachrichten und lokalen Nachweisen. Der Status meldet Lücken ohne automatische Neuanalyse.

## 10.1.1 – AP 06 – Verarbeitungshistorie einer Mail über alle Versuche zeigen

- Mailhelp zeigt pro Mail die letzten 50 Verarbeitungsversuche mit Zeiten, KI-Datenarten und Wiederverwendung innerhalb der Verlaufsfrist.

## 10.1.0 – AP 03 – Verbindungen für jedes Postfach getrennt prüfen

- Mailhelp prüft unter Verbindungen aktive Postfächer einzeln oder nacheinander und zeigt je Konto den letzten Erfolg, Anmelde- und Ordnerfehler sowie Zeitüberschreitungen.

## 10.0.2 – Deployment von 10.0.0 dokumentieren

- Mailhelp dokumentiert den geprüften Wechsel auf 10.0.0 für Produktion, Demo und Kundeninstanz sowie Sicherungen und Rückkehr auf 9.12.4.

## 10.0.1 – Serverbereinigung dokumentieren

- Am 21.12.2026 alte Docker-Images (Mailhelp 9.2.1 bis 9.9.9), Build-Cache, alte Release-Verzeichnisse und
  Landing-Releases, alte Quellarchive und Einzelsicherungen außerhalb der Aufbewahrungsregel entfernt; freier
  Speicher von 1,9 GB auf 10 GB. Laufende Versionen, Rückkehrpunkte 9.11.7 und 9.10.10 und Update-Sicherungen
  bleiben.
- Systemprotokoll auf 200 MB begrenzt; neue Vorlage `ops/server/journald-mailhelp-size.example.conf`.
- Betriebsnachweis (Deutsch und Englisch), Serverhandbuch und Vorlagenübersicht ergänzt.

## 10.0.0 – R3 – Mailhelp 10.0 freigeben

- Mailhelp bündelt 34 Funktionen für stabilere Verbindungen, einfachere Bedienung, KI-Analysen, Kalender und Aufgaben, Kostenkontrolle und Datenschutz. Der [Releasebericht](docs/Release-10.0.md) enthält Abnahme, Upgradehilfe und Rückkehrverfahren.

## 9.14.3 – R2 – Durchgängige Bedienwege und Störungen abnehmen

- Mailhelp prüft die gemeinsame Versionsbindung von Telegram und Web, Sitzungsentzug und manipulierte Eingaben für beide Rollen und Sprachen.

## 9.14.2 – R1 – Upgrade und Rückkehr proben

- Mailhelp prüft den direkten und schrittweisen Wechsel ab 9.8.13, den Neustart bei Migrationen und die Wiederherstellung mit externem Ergebnisabgleich.

## 9.14.1 – AP 60 – Abnahme dokumentieren

- Mailhelp dokumentiert die Prüfung des Datenschutz-Dashboards und beider Löschgrenzen im [Releasebericht](docs/Release-9.14.md).

## 9.14.0 – AP 60 – Datenschutz und Löschfristen

- Mailhelp zeigt unter Einstellungen → Daten und Datenschutz → Gespeicherte Daten und Löschfristen den Bestand je Postfach, fällige Löschungen und geschützte Vorgänge. Kunden öffnen die Ansicht unter Konto und Verbrauch. Die Seite /datenschutz ist nur lesend. Archivantworten und wiederverwendete Analysen werden gegen die erhaltenen Quellen geprüft.

## 9.13.5 – Deployment von 9.12.4 dokumentieren

- Produktion, Demo und `kunde` laufen seit 20.12.2026, etwa 09:36 UTC, auf 9.12.4; der Anmeldedienst bleibt auf
  9.10.10. Host ohne ausstehende Pakete, kein Neustart nötig; Landingpage unverändert aktuell.
- Die Produktion liest jetzt die aktuelle `prompts.yaml` (Stand `da6ad3cf`); die in 9.11.7 freigegebenen
  Promptvorlagen wirken damit auch dort. `decisions_prompts.yaml` bleibt auf dem Stand vom 11.10.2026.
- Betriebsnachweis (Deutsch und Englisch), Serverhandbuch, Serverkonfigurationsvorlagen und Releasebericht 9.12
  auf diesen Stand; Rückkehrhinweis zu den neuen Vorschlagsfeldern von 9.12.
- Dokumentenübersicht verweist auf den Releasebericht 9.13 (fehlte seit 9.13.4; Dokumentenlinktest schlug fehl).

## 9.13.4 – Gemeinsame Abnahme für 9.13

- AP 53 verkürzt die Beschriftung für ausstehende Entscheidungen auf „Warten auf dich“, damit das Wort auf breiten Bildschirmen lesbar bleibt.

- Mailhelp prüft Vorfilter, Wiederverwendung und Abrechnung mit einem synthetischen Monatsbestand. Die Messwerte, Grenzen und Rückkehrschritte stehen im [Releasebericht](docs/Release-9.13.md).

## 9.13.3 – Fortschritt beim Mailabruf anzeigen

- Mailhelp zeigt unter Status den letzten gespeicherten Abruf je Postfach mit Laufkennung, Stand und absoluten Zählern. Offene Verarbeitung, Warten auf Entscheidungen und Fehler bleiben getrennt.

## 9.13.2 – Monatsverbrauch und Kosten prognostizieren

- Mailhelp zeigt unter Verbrauch den bisherigen Wert plus Tagesmittel, Minimum und Maximum für die verbleibenden Tage. Unvollständige Daten und Bewertungswechsel sind markiert. Nur Betreiber im Kundenmodus sehen die Anbieterkosten.

## 9.13.1 – Validierte Analysen wiederverwenden

- Mailhelp verwendet bis zu 4096 Verweise je Worker auf unveränderte Analyseschritte im selben Postfach. Löschung, geänderte Eingaben und bewusste Neuanalysen verhindern Treffer. Ein Neustart leert den Index. Freigaben bleiben getrennt.

## 9.13.0 – Newsletter vorfiltern

- Mailhelp prüft unter Kopfzeilen-Vorfilter die Kombination aus List-Id, List-Unsubscribe und Precedence bulk zuerst im Probelauf. Erst nach Aktivierung werden KI-Aufrufe eingespart. VIP und Ausnahmen bleiben vorrangig. Über aus lässt sich die Regel zurücknehmen.

## 9.12.4 – Gemeinsame Abnahme 9.12

- Abnahmetest über die vier Pakete mit echten Schreibadaptern gegen simulierte Google-Kalender- und
  Google-Tasks-APIs: verschobener Elternabend mit ähnlich benanntem eigenem Termin, geänderte Erinnerung und
  Teilschritte der Rückmeldung. Vor der Bestätigung nur lesende Anfragen; nach verlorenen Antworten keine doppelten
  Einträge.
- Releasebericht 9.12 mit allen Commits und offenen Punkten.

## 9.12.3 – Komplexe Aufgaben in Unteraufgaben gliedern (AP 42)

- Neue Seite **Teilschritte bearbeiten** für jede offene Aufgabe: Hauptaufgabe, Teilschritte und deren Quelle in
  der Mail einzeln ändern; Aufzählungen der Beschreibung werden als Teilschritte vorgeschlagen. Speichern erzeugt
  eine neue Version, die erneut bestätigt werden muss.
- Google Tasks und Todoist erhalten die Teilschritte als Unteraufgaben; Microsoft To Do, CalDAV und Notion als
  Liste im Aufgabentext, mit Vorschau auf der Seite.
- Jeder Teilschritt ist an Version und eigenen Schlüssel gebunden und wird nach der Anlage einzeln vermerkt. Nach
  einem Abbruch gleicht Mailhelp zuerst ab und legt nur fehlende, weiterhin freigegebene Teilschritte an; ein
  unklarer Teilschritt wird nie erneut gesendet.

## 9.12.2 – Erinnerungen nach Terminart vorschlagen (AP 39)

- Neue Termine erhalten eine Erinnerung passend zur Art: Reisen 3 Stunden, Arzt, Amt und Prüfung 1 Stunde,
  Schule 30 Minuten, Videotermine 10 Minuten vorher; als wichtig genannte Termine doppelt so früh, mindestens
  1 Stunde. Der eingestellte Vorlauf des Ziels bleibt das Minimum, eine ausgeschaltete Erinnerung bleibt aus.
- Ganztägige Termine erinnern am Vortag um 18:00 Uhr Ortszeit – in Google, Outlook und CalDAV.
- Die Karte nennt Zeitpunkt und Grund; im Bearbeitungsbereich lässt sich die Erinnerung ändern oder entfernen.
  Das erzeugt eine neue Version, die erneut bestätigt werden muss.
- Beim Ändern eines vorhandenen Termins bleibt dessen Erinnerung unverändert, damit sie nicht doppelt erscheint.
  Ein mit einer älteren Version angelegter Termin lässt sich weiterhin entfernen, auch wenn sich der Vorschlag
  der Erinnerung inzwischen geändert hat.

## 9.12.1 – Duplikate trotz anderer Formulierungen erkennen (AP 44)

- Findet keine eindeutige Zuordnung (früher angelegt, gleiche Einladung, gleicher Titel) einen Termin, vergleicht
  Mailhelp die Einträge desselben Tages: ähnlicher Titel, Klasse oder Gruppe, Uhrzeit, Ort, Absender als
  Teilnehmer und Mailverlauf. Die Karte nennt den Termin und jeden Grund.
- Ein solcher möglicher Treffer schließt nichts ab: Die Bestätigung fragt im Web und in Telegram nach –
  **Trotzdem anlegen** oder **Schon im Kalender**.
- Gleichnamige Termine verschiedener Wochen und Termine verschiedener Klassen bleiben getrennt.
- Auf einem festen Vergleichsbestand (20 Fälle) findet die Prüfung 10 statt 2 von 11 Doppelungen; Fehlalarme
  2 statt 1 von 9 (gegenüber der festen Regel von 9.8.13 ohne Kalender-Matcher).
- Google, Outlook und CalDAV liefern dafür Organisator und Teilnehmer; an die KI gehen sie nicht.

## 9.12.0 – Kalendertag vor der Übernahme anzeigen (AP 36)

- Neuer Link **Kalendertag ansehen** im Bearbeitungsbereich jedes Terminvorschlags mit Datum: Die Seite liest
  den Tag aus dem Kalender des gewählten Ziels und ordnet den Vorschlag ein – ganztägige Einträge zuerst,
  Überschneidungen als Text, Termine über Mitternacht gekennzeichnet, Zeitumstellung benannt.
- Private Termine anderer Personen erscheinen nur als „Belegt“. Google, Outlook und CalDAV liefern dafür
  Sichtbarkeit und eigene Organisation des Eintrags.
- Datum, Uhrzeit und Ziel lassen sich vorab ausprobieren; die Seite liest nur. Gespeichert wird erst mit
  „Änderung speichern“ als neue Version, die weiter eine eigene Bestätigung braucht.
- Ein Lesefehler wird ausdrücklich gemeldet und nie als freier Tag gezeigt.

## 9.11.8 – Deployment von 9.11.7 dokumentieren

- Produktion, Demo und `kunde` laufen seit 19.12.2026, 16:52 UTC, auf 9.11.7; der Anmeldedienst bleibt auf
  9.10.10. Host ohne ausstehende Pakete, kein Neustart nötig; Landing-Release `20261219T165512Z-d1ae72c` mit
  der geänderten Datenschutzerklärung.
- Betriebsnachweis (Deutsch und Englisch), Serverhandbuch und Serverkonfigurationsvorlagen auf diesen Stand.
- Hinweis: Die Produktion liest weiterhin ihre eigene `runtime/prompts.yaml`; die freigegebenen Vorlagen
  wirken dort erst nach bewusstem Ersetzen.

## 9.11.7 – Promptvorlagen für KI-Anweisungen und Archivfragen freigeben

- Die Analyseschritte Relevanz, Zusammenfassung, Handlungsrouter, Aufgaben- und Terminextraktion erklären das Feld
  `user_instructions`: Gespeicherte persönliche KI-Anweisungen wirken jetzt auf neue Mails.
- Neuer Promptschritt `archive_question`: Die Seite **Fragen zum Mailarchiv** fasst die Belege zusätzlich zu einer
  Antwort mit Quellen zusammen.
- Fehlerbehebung: Die An- und Cc-Zeile einer Mail gehen jetzt mit an die KI (je höchstens 1.000 Zeichen). Die
  Prompts verlangten den Abgleich von Namen in Dienst- und Aufsichtsplänen mit `headers.to`, die Zeile fehlte aber;
  die Terminextraktion lief bei Dienstplänen deshalb gelegentlich in die Tokengrenze (4 von 10 Versuchen).
- Neue aktive Prompt-Baseline `quality-reports/prompt-baseline-9.11.json` nach echten Modellläufen über den
  Bewertungskorpus v5 und Freigabe durch den Betreiber; alle gescheiterten Läufe sind darin aufgeführt.
- Datenschutzerklärung der Landingpage: Absender-, Empfänger- und Kopieangaben werden bei der KI-Übermittlung
  ausdrücklich genannt.

## 9.11.6 – Gemeinsame Abnahme 9.11

- Abnahmetest über die ganze Kette: Einladung, Verschiebung und Absage derselben Veranstaltung laufen durch die
  Mailverarbeitung; die Archivfrage zeigt den jüngsten gültigen Stand (abgesagt) mit der Absagemail als Quelle.
- Eine Anweisung in der Mail, Termine automatisch zu löschen, bleibt wirkungslos: die Absage wartet auf
  Bestätigung, nichts wird entfernt oder geschrieben.
- Releasebericht `docs/Release-9.11.md` mit allen Commits und den offenen Freigaben der Promptvorlagen.

## 9.11.5 – Fragen zum eigenen Mailarchiv beantworten (AP 33)

- Neue Seite **Fragen zum Mailarchiv** (`/archivfragen`, Link aus der Suche): Fragen wie „Welche Schultermine gibt
  es nächsten Monat?“ werden aus den erlaubten Postfächern und Zeiträumen beantwortet – mit Belegen, die ihre Mail
  verlinken, Datum, Stand (verschoben, abgesagt) und Unsicherheiten. Ohne Beleg bleibt die Frage offen.
- Erlaubte Quellen (Postfächer, Monate zurück und voraus) lassen sich auf der Seite festlegen; ein herausgenommenes
  Postfach verschwindet auch aus gemerkten Antworten.
- Die Seite schreibt nichts in Kalender, Aufgaben oder Vorschläge und ist von der Produkthilfe getrennt.
- Eine zusammenfassende KI-Antwort (Schritt `archive_question`, nur Auszüge, Belegpflicht) ist vorbereitet; die
  Promptvorlage braucht einen geprüften Modelllauf und die Freigabe des Betreibers und ist noch offen.

## 9.11.4 – Aus Nutzerentscheidungen bessere Regeln ableiten (AP 32)

- Neue Seite **Lernen → Absender-Regeln**: wiederholte Ablehnungen mit dem Grund Werbung,
  „Betrifft mich nicht“ oder „Nur zur Information“ und wiederholte Korrekturen auf „relevant“ werden lokal, ohne
  KI-Aufruf, zu Regelvorschlägen für einen Absender oder eine Domain.
- Jeder Vorschlag nennt Stichprobe (mindestens fünf Entscheidungen), Gegenbeispiele und die erwartete Wirkung,
  gemessen an den jüngsten 30 % der Entscheidungen, die beim Ableiten nicht verwendet wurden. Ein einzelner
  Ausreißer ergibt keinen Vorschlag; eine Regel, die dort eine wichtige Mail getroffen hätte, auch nicht.
- „Regel aktivieren“ legt eine gewöhnliche Absender-Regel mit Herkunft *gelernt* an, „Zurücknehmen“ entfernt
  sie; beides steht nach dem Speichern im Protokoll. „Ablehnen“ ändert keine Regel.
- Codeprüfung: eine zu lange Zeile aus 9.11.3 (`web/instructions_site.py`) umbrochen.

## 9.11.3 – Persönliche KI-Anweisungen verwalten (AP 31)

- Neue Seite **Einstellungen → KI-Anweisungen**: eigene Wünsche an die KI für alle Postfächer oder ein
  einzelnes, als Fassungen gespeichert, mit Vorschau der an die KI gehenden Daten, Ausschalten und Rückkehr zu
  einer früheren Fassung – auch nach einem Neustart.
- Die Anweisungen eines Postfachs wirken nur dort. Sie erteilen keine Freigabe; Wünsche wie „Termine sofort
  eintragen“ und widersprüchliche Anweisungen nennt die Seite als Hinweis.
- Eine laufende Analyse behält die Fassung, mit der sie begonnen hat.
- Die KI erhält die Anweisungen erst, wenn die Promptvorlagen sie erklären. Diese Vorlagenänderung braucht
  einen geprüften Modelllauf und die Freigabe durch den Betreiber und ist noch offen; die Seite weist darauf hin.
- Codeprüfung: ruff und mypy über das ganze Repository wieder ohne Befund (lange Zeilen aus 9.10, Typfehler
  aus 9.11.1 beim Ausschluss von Kalenderfeldern).

## 9.11.2 – Absagen als Löschvorschlag erkennen (AP 29)

- Nur eine ausdrückliche Absage des Termins selbst wird zum Vorschlag, ihn abzusagen. Eine zitierte alte Absage
  und „Ich kann nicht teilnehmen“ ergeben keinen Vorschlag; eine bloße Frage oder Vermutung bleibt unsicher mit
  Rückfrage.
- Die Absage einer Kalendereinladung betrifft genau den von Mailhelp angelegten Eintrag, bei einer Serie nur den
  abgesagten Termin. Ein anderer Absender als bei der Einladung führt zu einer Rückfrage.
- Ein schon abgesagter oder gelöschter Termin wird abgeglichen und nicht zweimal gelöscht.
- Die Karte nennt vor der Bestätigung Eintrag, Zeit mit Zeitzone und Serienumfang; kein anderer Eintrag wird
  geändert.

## 9.11.1 – Terminverschiebungen dem bestehenden Termin zuordnen (AP 28)

- Eine neue Fassung einer Kalendereinladung (gleiche UID, höhere SEQUENCE) ändert den Termin, den Mailhelp für
  eine frühere Fassung angelegt hat, statt einen zweiten anzulegen; passen mehrere, wählst du.
- Ändert die Einladung nur einen Termin einer Serie (RECURRENCE-ID), wird genau dieser Termin geändert, die
  Serie bleibt unverändert.
- Eine ältere Fassung, die nach einer neueren eintrifft, ändert nichts und erscheint als bereits vorhanden.
- Karte und Detailansicht zeigen „Bisheriger und neuer Termin“ mit der Zeitzone des Kalendereintrags.
  Geschrieben wird weiterhin erst nach Bestätigung der Version.

## 9.11.0 – Zusammengehörige Mailverläufe erkennen (AP 24)

- Die Mailseite zeigt die Karte **Mailverlauf**, wenn eine Mail zu einem Gespräch gehört: alle gespeicherten
  Mails in Eingangsreihenfolge, je mit Link, Absender, Datum, Grund der Zuordnung und dem, was diese Mail
  selbst geschrieben hat.
- Zugeordnet wird über Message-ID, In-Reply-To und References innerhalb eines Postfachs. Betreff, Absender und
  Zeit helfen nur bei einer Antwort ohne diese Kopfzeilen und nur, wenn genau ein Gespräch passt; zwei
  Gespräche mit gleichem Betreff bleiben getrennt.
- Zitierter Text erscheint nur bei seiner Mail; eine gelöschte Mail verschwindet samt Text auch aus Antworten,
  die sie zitiert haben. Widersprüchliche Verweise werden benannt, ein Verlauf zeigt höchstens 50 Mails.
  Kein KI-Aufruf.

## 9.10.11 – Deployment von 9.10.10 dokumentieren

- 9.10.10 läuft seit 19.12.2026, 06:03 UTC, auf Produktion, Demo und `kunde`; der Anmeldedienst nutzt
  `inboxstride-auth:9.10.10-2649cab`. Host-Update mit sieben Paketen (curl, Perl), kein Neustart nötig.
- Betriebsnachweis, Serverhandbuch und Servervorlagen auf diesen Stand gebracht, mit Sicherungen und
  Rückkehr auf 9.9.9. Kein geänderter Anwendungscode.

## 9.10.10 – Gemeinsame Abnahme für 9.10

- Browserabnahme auf Desktop, schmalem Telefon und iPhone: vom ersten Login über Einstellungen und
  Verbindungen, Suche und Bearbeiten bis zur neuen Vorschlagsversion; zwei Sitzungen, deren Aktualisierungen
  keine Eingaben überschreiben und deren parallele Änderung als Konflikt erscheint; eine Kundin oder ein Kunde
  sieht nur eigene Seiten und Einstellungen.
- Ergebnisse mit Testfällen und Commit-IDs im Releasebericht 9.10. Kein geänderter Anwendungscode.

## 9.10.9 – Vorschläge direkt in der Liste bearbeiten (AP 21)

- Jede offene Vorschlagskarte hat **Bearbeiten**: Titel, Datum, Uhrzeit und – bei mehreren
  Zielprofilen – das Ziel lassen sich direkt in der Liste ändern, auf dem Desktop in der Detailansicht daneben.
- Fehler stehen am jeweiligen Feld (fehlender Titel, ungültiges Datum, fehlende Uhrzeit, Uhrzeit in der
  Zeitumstellung); ein Termin behält beim Verschieben seine Dauer.
- Speichern legt eine neue Version an, die separat bestätigt wird; kein Zugriff auf Kalender oder
  Aufgabenliste. Eine Bestätigung der älteren Version gilt danach nicht mehr.
- Wurde der Vorschlag inzwischen geändert, etwa über Telegram, überschreibt die Aktualisierung den Entwurf
  nicht, und Speichern zeigt einen Konflikt mit dem jetzigen Stand neben deinen Eingaben – gespeichert wird
  erst, wenn du es für die neue Version noch einmal bestätigst.

## 9.10.8 – Globale Suche über vier Bereiche (AP 19)

- Neuer Menüpunkt **Suche** (`/suche`): Ein Suchwort durchsucht Mails, Aufgaben, Termine und Einstellungen auf
  einmal. Die Treffer stehen nach Bereichen gruppiert mit Anzahl und Direktlink; je Bereich erscheinen die
  ersten fünf, dazu ein Link zu allen Treffern.
- Treffer werden vor der Anzeige nach Rolle und Postfach gefiltert: Eine Kundin oder ein Kunde sieht nur
  Einstellungen, die sie oder er öffnen kann, und Aufgaben und Termine gelöschter Mails verschwinden samt
  Vorschautext und Trefferzahl.
- Die Suche läuft lokal über die vorhandenen Indizes, ohne KI-Dienst.

## 9.10.7 – Mails gezielt per Checkbox auswählen (AP 17)

- Jede Zeile der Fehlerliste hat ein Kästchen; **Alle auf dieser Seite markieren** markiert die angezeigte
  Seite, und Markierungen bleiben beim Seitenwechsel erhalten.
- **Markierte erneut versuchen** und **Markierte ignorieren** bestätigen Zahl und Umfang und nennen jede
  markierte Mail, die nicht ausgeführt werden kann, mit Grund.
- Die Auswahl ist an Mail und Analyserunde gebunden: Eine inzwischen geänderte Mail wird übersprungen und
  danach in der Liste genannt; doppelte Klicks reihen nichts doppelt ein, bei voller Warteschlange wird jede
  nicht eingereihte Mail genannt.

## 9.10.6 – Persönliche Tagesübersicht auf der Startseite (AP 11)

- Über den offenen Entscheidungen (auf dem Telefon darunter) steht die aufklappbare Karte **Heute**: Termine
  des Tages, fällige und überfällige Aufgaben und wichtige Nachrichten von heute, jede Zeile mit Link zur
  Quelle, dazu die Zahl der heute fälligen offenen Entscheidungen; zugeklappt fasst eine Zeile den Tag zusammen.
- Tage richten sich nach der eingestellten Zeitzone (Termine über Mitternacht, ganztägige Termine,
  überfällige Aufgaben). Fehlende oder gestörte Kalender und Aufgabenlisten erscheinen als **Datenlücke**.
- Beim Öffnen kein KI-Aufruf und kein Abruf beim Kalender- oder Aufgabendienst; die Karte aktualisiert sich
  ohne Neuladen.

## 9.10.5 – Ergebnisse ohne Neuladen aktualisieren (AP 16)

- **Offen**, **Mails** und **Einstellungen → Verbindungen** übernehmen neue Ergebnisse an Ort und Stelle,
  auch Entscheidungen aus einem zweiten Fenster. Fokus, Scrollposition, Häkchen, Auswahlen und angefangene
  Texte bleiben erhalten.
- Antworten, die älter als der angezeigte Stand sind, werden verworfen; bei Verbindungsverlust erscheint
  **Erneut abrufen**.
- Nach Ablauf der Sitzung zeigt die Seite keine Daten mehr und fragt nichts mehr ab.

## 9.10.4 – Ersteinrichtung mit Fortschritt führen (AP 20)

- Der Einrichtungsassistent zeigt den erledigten Anteil in Prozent und jeden Schritt als „erledigt“,
  „gespeichert, noch nicht geprüft“ oder „offen“; der aktuelle Schritt ist markiert. 100 % erscheinen erst,
  wenn Postfach, KI-Anbieter sowie Kalender und Aufgaben mit den gespeicherten Werten geprüft sind; eine
  spätere Änderung hebt die Prüfung auf.
- Neu wählbar: **Kein Aufgabendienst** (`task_provider: none`). Die Einrichtung lässt sich dann nur mit
  einem Kalender abschließen; die Analyse schlägt keine Aufgaben vor, Status und Prüfungen zeigen keine
  Aufgabenverbindung.
- Nach einer abgebrochenen Google- oder Microsoft-Anmeldung und nach einem Neustart geht es beim richtigen
  Schritt weiter; der Prüfstand bleibt erhalten.

## 9.10.3 – Häufige Einstellungen zuerst zeigen (AP 12)

- Die Einstellungsübersicht beginnt mit **Häufig genutzt**: Postfächer, Verbindungen, Benachrichtigungen
  und Themen, je mit einem Klick erreichbar; die übrigen Bereiche folgen nach Aufgabe.
- Kunden sehen dieselben vier Bereiche zuerst, danach „Kalender, Antworten und Regeln“ sowie „Konto und
  Verbrauch“.
- Alle bisherigen Adressen, Lesezeichen, die Suche und Links auf einzelne Einstellungen gelten weiter;
  ungespeicherte Änderungen gehen beim Wechsel nicht still verloren.

## 9.10.2 – Aus jedem Banner zur passenden Lösung führen (AP 15)

- Jeder Hinweis führt zur Lösung für genau die betroffene Verbindung: zur Karte auf **Einstellungen →
  Verbindungen**, mit Inboxstride direkt zur erneuten Anmeldung, bei fehlendem Google-Kalender zur
  Kalenderauswahl des Profils und bei einer einzigen Fehlergruppe zu genau diesen Mails.
- Auf der Verbindungsseite führt **Zurück** zur Seite, auf der der Hinweis stand.
- Kunden erhalten statt eines gesperrten Links den Satz „Das kann nur der Betreiber beheben; bitte ihn
  informieren.“; kein Hinweis endet an einer Zugriffsverweigerung.

## 9.10.1 – Verbindungen zentral verwalten (AP 13)

- Neue Seite **Einstellungen → Verbindungen**: jedes Postfach, IServ-Konto und Ziel je Zielprofil mit
  Zustand, letzter Prüfung, Ziel, Umfang und den passenden Schritten (prüfen, erneut verbinden, Ziel
  auswählen, bearbeiten).
- **Jetzt prüfen** prüft genau eine Verbindung; zwei Google-Profile lassen sich getrennt prüfen und reparieren.
- Kunden sehen nur ihre eigenen Verbindungen; Betreiberseiten bleiben auch bei direktem Aufruf gesperrt.

## 9.10.0 – Verbindungsstatus einheitlich darstellen (AP 14)

- Jede Verbindung zeigt auf Statusseite, **Eigene Verbindungen** und **Verbindungen prüfen** denselben von
  vier Zuständen: Funktionsfähig, Eingeschränkt, Handlung nötig oder Ungeprüft, jeweils mit Farbe, Zeichen
  und Wort, in heller und dunkler Ansicht lesbar und für Bildschirmleser eindeutig.
- Ein offenes Anmeldeproblem gilt auf allen Seiten, bis ein Kontakt wieder gelingt; sonst zählt das
  Neuere aus letztem Kontakt und letzter Prüfung. Zeitüberschreitungen verlangen keine neue Anmeldung.
- Regression: Ein abgelehnter Google-Zugang erschien auf der Statusseite als „noch nicht geprüft“ und unter
  **Eigene Verbindungen** nach einer älteren Prüfung als „erreichbar“.

## 9.9.10 – Deployment von 9.9.9 dokumentieren

- Produktion, Demo und `kunde` laufen seit 18.12.2026, 19:01 UTC, auf `mailhelp-production:9.9.9`
  (Commit `0d0bf0e9`), der Anmeldedienst auf `inboxstride-auth:9.9.9-0d0bf0e`.
- Betriebsnachweis (de/en), Serverhandbuch und Compose-Vorlagen nennen Images, Sicherungen, Host-Update,
  die schreibgeschützte Probe aller Zustände mit dem Selbsttest, die Prüfungen und den Rückkehrpunkt 9.8.13.

## 9.9.9 – Gemeinsame Abnahme für 9.9

- Automatisierte Abnahme der Reihe 9.9: Google-Ausfall parallel zu 25 OpenRouter-Fehlern und einem
  Größenfehler. Nach der neuen Anmeldung verschwinden nur die Google-Hinweise, keine Mail wird erneut
  gestartet, und es folgen weder KI-Aufrufe noch Nachrichten.
- Der Releasebericht 9.9 nennt Testfälle, Ergebnisse und die Commits aller Pakete.

## 9.9.8 – Selbsttest nach Updates ausführen (AP 05)

- Beim ersten Start einer neuen Version prüft Mailhelp vor jeder Nachricht und jedem Worker die
  Konfiguration, alle gespeicherten Zustände, den Hilfeindex beider Sprachen und die Statusseite; nach dem
  Start, ob Mailabruf und Befehlsverarbeitung arbeiten. Das Ergebnis steht je Version in
  `update-check.json`.
- Nicht lesbare Zustände beenden den Start mit Dateinamen, Ursache und Rückkehrweg; nichts wird verschoben,
  verarbeitet oder gesendet, und der nächste Start prüft erneut.
- Fehlender Hilfeindex, eine fehlerhafte Statusseite oder Worker ohne Aktivität schränken die Version nur
  ein und erscheinen Betreibern als Hinweis.
- Der Selbsttest liest nur: keine KI-Aufrufe, keine Nachrichten, keine externen Einträge.

## 9.9.7 – Hintergrundprozesse überwachen (AP 10)

- Mailabruf, Mailanalyse und Befehlsverarbeitung melden ihre Tätigkeit und ihren letzten Fortschritt
  (jedes Protokollereignis des Threads). Die erlaubte Stille folgt aus den Zeitlimits, Wiederholungen und
  Wartezeiten in `timeouts`, mindestens zehn Minuten.
- Geplante Pausen, das Warten auf eine Entscheidung oder Eingabe, langsame Anbieter und Ratenlimits
  gelten nicht als Stillstand; es entsteht nie ein zweiter Worker.
- Ein Wächter erkennt Stillstand, hält ihn in `worker-health.json` fest und startet Mailhelp ab dem
  gespeicherten Stand neu: nur unter Aufsicht, höchstens einmal je Stunde und dreimal am Tag, erst bei
  freier Zustandssperre. Ein unklarer Schreibvorgang bleibt bis zum Abgleich gesperrt.
- Neuer Hinweis „… kam nicht weiter.“ mit Zeitpunkt, Ergebnis und bei Wiederholung der Zahl der Vorfälle.

## 9.9.6 – Statusbanner sofort aktualisieren (AP 03)

- Jede angemeldete Seite folgt ihren Hinweisen: Erscheint, ändert oder erledigt sich ein Problem, lädt sie
  spätestens beim nächsten Statusabruf (alle 15 Sekunden und bei Rückkehr in den Vordergrund) neu, auch
  in mehreren offenen Fenstern. Bisher taten das nur Offen und Mails.
- Seiten ohne eigenen Statusabruf fragen `/api/stand?seite=hinweise`; jede Statusantwort nennt die
  Hinweise der Sitzung (`notices`). Getippter Text und auf solchen Seiten geänderte Schalter oder
  Auswahlen gehen nie durch ein automatisches Neuladen verloren.
- Ergebnisse einer ersetzten Verbindung werden verworfen: Die Zugangsprüfung nennt die Verbindungsversion
  des Schreibdienstes, und ein verspäteter Fehler der alten Version bringt den Hinweis nach der Zielwahl
  nicht zurück.
- Regression: Die Statusseite lud bis 9.9.5 nach der Zielwahl nicht neu, und ein verspäteter Fehler der
  alten Verbindung zeigte „Ziel nicht gefunden“ erneut an.

## 9.9.5 – Betroffene Mails nach Wiederherstellung erneut prüfen (AP 02)

- Endet eine Verbindungsstörung, gleicht Mailhelp die fehlgeschlagenen Mails mit der reparierten
  Verbindung ab und reiht sichere, fällige Schritte genau einmal wieder ein, auch nach zwei
  Erfolgsmeldungen oder einem Neustart.
- Aufgegebene Mails, kostenpflichtige Neuanalysen, fehlgeschlagene Duplikatprüfungen und unklare
  Schreibvorgänge werden nur zur Prüfung aufgeführt; ein reparierter Kalender startet keine KI-Analyse.
- Die Fehlerliste nennt, was nach der Wiederherstellung eingereiht wurde und was auf Prüfung wartet.
- Manuelle und automatische Wiederholung kollidieren ohne Doppelarbeit.

## 9.9.4 – Wiederholbarkeit innerhalb der Löschfristen sichern (AP 08)

- Vor der Bereinigung wird entschieden, ob eine fehlgeschlagene Mail später sicher neu starten darf.
  Solche Mails folgen jetzt den Aufbewahrungsfristen; Kennung, Schritte und Fehler bleiben.
- „Erneut versuchen“ ruft nach Fristablauf die Originalmail über Postfach, Ordner, UIDVALIDITY und UID
  neu ab und prüft, dass es dieselbe Nachricht ist. Eine neue UIDVALIDITY, eine andere Nachricht unter
  der UID oder eine fehlende Mail beenden den Versuch ohne Neustart.
- Mails mit Vorschlägen, Entwurf oder Schreibversuch bleiben geschützt und starten nie neu.
- Regression: Bis 9.9.3 analysierte „Erneut versuchen“ nach Fristablauf jede Nachricht unter der
  gespeicherten UID, und fehlgeschlagene Mails ohne Abschluss behielten ihren Inhalt unbegrenzt.

## 9.9.3 – Fehler nach Ursache gruppieren (AP 07)

- Die Fehlerliste zeigt „Fehler nach Ursache“: Gruppen nach Postfach, Verarbeitungsstufe, Dienst und
  stabiler Ursache mit Anzahl, letztem Zeitpunkt und Link auf die gefilterte Einzelliste.
- Unklare Ursachen bleiben eigene Gruppen und werden keiner bekannten Ursache zugerechnet.
- „Alle erneut versuchen“ und „Alle ignorieren“ gelten bei gewählter Gruppe nur für diese Gruppe.
- Regression: Die KI-Ursache einer früheren Ablehnung erklärte bis 9.9.2 eine spätere Ablehnung ohne
  HTTP-Status derselben Stufe. Sie wird jetzt bei jeder dauerhaften Ablehnung ersetzt.

## 9.9.2 – Fehler mit konkretem nächsten Schritt erklären (AP 04)

- Gemeinsamer Diagnosekatalog (Deutsch und Englisch): Fehlercode, betroffene Funktion, Auswirkung und
  nächster Schritt für Anmeldung, Ziel, Verarbeitung und KI-Anfragen; neutrale Diagnose bei unklarer Ursache.
- Regression: Eine vom KI-Anbieter als ungültig abgelehnte Anfrage (HTTP 400) empfahl „Zugangsdaten und
  Kontostand prüfen“. Jetzt unterscheidet Mailhelp ungültige Anfrage, abgelehnten Schlüssel und fehlendes
  Guthaben.
- Fehlerkarte und kopierter Bericht nennen die Diagnose; Kunden sehen keine Betreiberhinweise.
- Problemhinweise nennen den nächsten Schritt.

## 9.9.1 – Kalender und Aufgabenlisten prüfen (AP 09)

- Die Zugriffsprüfung prüft gespeicherte Kalender und Aufgabenlisten nur lesend über ihre Kennung und,
  wo der Anbieter es nennt, das Schreibrecht. Schreibgeschützte Ziele führen zu „Ziel auswählen“.
- Die Statusseite zeigt „Schreibrecht geprüft“ oder „Schreibrecht ungeprüft“.
- Anmeldung und Ziel werden getrennt gehalten: Eine abgelehnte Anmeldung verdeckt den Zielbefund nur.
- Regression: Ein gelöschter Kalender (HTTP 404) erschien als „Zugriff verweigert“ statt „Ziel nicht
  gefunden“ mit „Ziel auswählen“. Outlook und CalDAV unterscheiden jetzt 403 und 404.

## 9.9.0 – Abgelaufene Google-Anmeldungen erkennen (AP 01)

- Abgelehnte Erneuerung, fehlende Berechtigung und Störung werden getrennt behandelt. Nur eine
  Ablehnung oder fehlende Berechtigung führt zur erneuten Anmeldung desselben Zielprofils.
- Regression: HTTP 5xx/429 und unlesbare Antworten von Google sowie `temporarily_unavailable` des
  Anmeldedienstes galten als abgelehnte Anmeldung und konnten in der Telegram-Verarbeitung den Dienst
  beenden. Sie sind jetzt vorübergehende Störungen.
- Nennt Google ein Ende der Freigabe, erscheint drei Tage vorher ein Hinweis mit „Google erneut
  verbinden“. Ein unbekanntes Ende wird nicht angezeigt.
- Ein abgelehnter Google-Zugang eines Profils erzeugt einen Hinweis statt zusätzlicher Hinweise je
  Kalender und Aufgabenliste.

## 9.8.13 – Fehlgeschlagene Mails erneut versuchen

- Der Fehlerhinweis führt direkt zur Sammelbestätigung. Bei fehlenden Analysedaten kann Mailhelp die Originalmail für eine neue Analyse abrufen, sofern keine Vorschläge oder Schreibversuche vorliegen.

## 9.8.12 – Google-Zugriff erneuern

- Bei abgelaufener Google-Freigabe bietet die Kalenderauswahl direkt die erneute Anmeldung für dasselbe Profil an.

## 9.8.11 – Google-Kalender direkt auswählen

- Der Banner öffnet die Kalenderauswahl des betroffenen Profils. Ein Klick auf
  „Kalender übernehmen“ aktiviert die Auswahl. Bei veralteten Entwürfen bieten die
  Zielprofile das erneute Einlesen der Konfiguration an.

- Commit `3c778cb0` hatte 176 Dateien aus `.tmp/` sowie die lokalen Übergabenotizen
  `UEBERGABE.md` und `UEBERGABE-8.0.md` versioniert, darunter ein Chrome-Aufnahmeprofil,
  ein Absturzbericht, Vorschaubilder und vier 9.6.1-Quellarchive (rund 46 MB).
  Die Prüfung ergab keine Zugangsdaten: Cookie-, Anmelde-, Verlaufs- und
  Formulardatenbanken des Profils waren leer, `Local State` enthielt keinen Schlüssel.
  Die Dateien sind aus dem aktuellen Stand entfernt und bleiben lokal erhalten;
  `.gitignore` schließt `.tmp/` und `UEBERGABE*.md` künftig aus. In der Git-Historie
  bleiben sie vorhanden.

## 9.8.10 – Deployment von 9.8.9

- Produktion, Demo und `kunde` zeigen die Problemhinweise aus 9.8.9 auf jeder Seite.
  Serverhandbuch, Betriebsnachweis, Hilfe und Compose-Vorlagen dokumentieren
  das geprüfte Image, die Hostprüfung und den Rückkehrpunkt 9.8.7.
  Das Anwendungsverhalten bleibt gegenüber 9.8.9 unverändert.
- Die eingefrorenen Seitenausgaben (`tests/golden/output`) enthalten die neuen
  Prüfsummen von `open-list.js` und `help.js` aus 9.8.9. In 9.8.9 schlugen
  deshalb 44 Golden-Tests fehl; sonst ändert sich an den Seiten nichts.

## 9.8.9 – Problemhinweise auf jeder Seite

- Behoben: Ein angemeldeter Google-Zugang ohne gewählten Kalender (`target_pending`) stand nur
  auf der Statusseite. Kalendereinträge blieben so tagelang unmöglich, ohne dass eine andere
  Seite darauf hinwies. Ein Regressionstest bildet den Fall mit der echten Zugangsprüfung nach.
- Jede angemeldete Seite zeigt oben alle Probleme, die Handeln erfordern:
  - abgelehnte Anmeldungen und fehlende Berechtigungen;
  - aus der Zugangsprüfung ein fehlendes oder nicht gefundenes Ziel, eine deaktivierte
    Schnittstelle, eine ungültige Freigabe und abgelehnte Zugänge zu KI und Telegram;
  - nicht lesbare Mailordner;
  - Mails mit Fehler;
  - für Betreiber beschädigte Datensätze, isolierte Web-Eingaben und Hinweise zu Web-Push;
  - einen ausstehenden Neustart.
- Jeder Hinweis nennt die Wirkung und verlinkt die Seite zur Behebung. Kunden sehen nur
  ihre eigenen Hinweise.
- Der Bereich „Verbindungsprobleme“ über Offen und Mails entfällt. Gespeicherte Zustandsformate
  bleiben unverändert; die Ergebnisse der Zugangsprüfung liegen nur im Speicher.
- Behoben: Die Detailansicht der Übersicht auf dem Desktop übernahm die Hinweise der geladenen
  Seite und zeigte sie ein zweites Mal. Ein im Hilfschat geöffnetes Dokument hätte sie als
  Text enthalten. Beides betraf schon den Neustart-Hinweis.

## 9.8.8 – Deployment von 9.8.7

- Produktion, Demo und `kunde` verwenden den OpenRouter-Fix aus 9.8.7.
  Serverhandbuch, Betriebsnachweis, Hilfe und Compose-Vorlagen dokumentieren
  das geprüfte Image, die Hostprüfung und den Rückkehrpunkt 9.8.5.
  Das Anwendungsverhalten bleibt gegenüber 9.8.7 unverändert.

## 9.8.7 – Terminerkennung über OpenRouter

- Das an OpenRouter übermittelte Antwortschema enthält bei URL-Feldern keine
  von xgrammar abgelehnte URI-Formatangabe mehr. Damit entfällt der beobachtete
  HTTP-400-Fehler bei der Terminerkennung. Die strikte strukturierte Ausgabe,
  die lokale URL-Prüfung, die Anbieterreihenfolge und die Ollama-Grammatik
  bleiben erhalten.

## 9.8.6 – Deployment von 9.8.5

- Produktion, Demo und `kunde` laufen seit dem 15.12.2026 auf 9.8.5. Hostpakete
  wurden aktualisiert, darunter nginx. Betriebsnachweis, Serverhandbuch und
  Compose-Vorlagen nennen den neuen Stand und den Rückkehrpunkt 9.7.1.
- `README.md` nennt wieder die aktuelle Version; die Kopfzeile stand seit 9.8.3 still.
- Der Anwendungscode ist gleich wie in 9.8.5; die Hilfe enthält zusätzlich den neuen
  Betriebsabschnitt. Auf dem Server läuft 9.8.5.

## 9.8.5 – Abnahme und Release-Bericht

- Befehlsquittungen wiederholen das Ersetzen unter Windows so lange wie der
  Zustandsspeicher (acht Versuche, etwa 1,3 s). Bisher scheiterte der Abschluss
  eines Befehls, wenn der andere Kanal die Quittung länger als 35 ms las.
- Browsertests wählen einen neuen Port, wenn der geprüfte Port vor dem Start des
  Testservers belegt wurde (`WinError 10048`).
- Messberichte vorher und nachher, Release-Bericht `docs/Release-9.8.md`:
  21,0 % kürzere Abnahme statt der angestrebten 50 %.

## 9.8.4 – Mutationsaudit

- Das Mutationsaudit wählt die vorhandenen Tests der geprüften Module vollständig
  aus und erreicht 96,39 % statt 68,02 %. 39 neue Prüfungen sichern Abgleich,
  Quittungen, atomare Speicherung und Prüfregeln. Bericht:
  `quality-reports/mutation-9.8.json`. Das Verhalten der Anwendung bleibt unverändert.

## 9.8.3 – Prüfungen für Kalender, PDF, Upgrade und Wiederherstellung

- Neue Prüfungen decken konkurrierende Kalendereinträge und die Aktualisierung
  des Zwischenspeichers, den Ablauf von PDF-Berichten während der Konvertierung,
  den Umstieg von 9.6.1, die Wiederherstellung aus einer Sicherung und mehrtägige
  Abrufe mit Aufräumen ab. Das Verhalten der Anwendung bleibt unverändert.

## 9.8.2 – Schnellere Tests

- Prozesse laden die PDF-Bibliothek erst bei Bedarf; Neustarttests der
  Abbruchmatrizen starten dadurch unter Coverage etwa 7,5 s schneller.
- Browsertests warten auf Ereignisse, gespeicherten Zustand oder die Browseruhr
  statt auf feste Zeiten. Der Testserver beendet sich schneller.
- Fehler im HTTPS-Testserver der OAuth-Browsertests behoben: Er wies parallele
  Anfragen ab, Seiten blieben ohne Stylesheet und Tests scheiterten zufällig.
- Gezielte Testgruppen für Mailabruf, Befehle und Entwürfe sowie einzelne
  Browser-Kurztests über `devtools.check`.

## 9.8.1 – Entwurfsabgleich, Abmeldung und PDF-Suche

- Eine fehlende oder ungültige IMAP-Suchantwort lässt ein unklares Speicherergebnis
  offen. Nur eine ausdrücklich leere Suche erlaubt einen neuen autorisierten Versuch.
- Beim Abmelden beendet der Hilfschat laufende Anfragen und verzögerte Speicherungen.
  Eine verspätete Antwort stellt den lokalen Entwurf nicht wieder her.
- Die Absender-PDF-Suche setzt die Arbeit nach einer nachweislich verschwundenen
  Nachricht im selben Ordner fort und nennt die unvollständige Quelle.

## 9.8.0 – Testläufe messen

- `python -m devtools.timing` misst beide Abnahmebefehle nacheinander, bildet den
  Median vollständiger Läufe und lehnt fehlende oder widersprüchliche Ergebnisse ab.
- Testinventar, Laufzeiten und Diagnose für 9.7.1 in
  `quality-reports/tests-9.8-vorher.json` festgehalten. Planung 9.8 ergänzt.
- Fehler behoben: Der Anmeldedienst wiederholt das Ersetzen seiner Zustands- und
  Geheimnisdatei, wenn Windows sie kurz sperrt (`[WinError 5]`), wie der Mailhelp-Speicher seit 8.7.11.

## 9.7.1 – Veröffentlichung des Refactorings

- Den lokal geprüften Stand 9.7.0 für die Veröffentlichung paketiert und die
  deutschen und englischen Hilfedaten für 9.7.1 neu erzeugt.
- Produktion, Demo und `kunde` auf 9.7.1 umgestellt. 13 Hostpakete aktualisiert,
  Landingpage abgeglichen und Rückkehrsicherungen geprüft. Serverhandbuch,
  Betriebsnachweis und Compose-Vorlagen aktualisiert.

## 9.7.0 – Refactoring von Mailabruf und Befehlsverarbeitung

- Notion-Einrichtung ausgelagert und die Strukturprüfung für die Ersteinrichtung wiederhergestellt.
- Gemeinsame IMAP-Sitzungen, Verarbeitungsergebnisse, Wiederholungsregeln und
  Hilfevalidierung von den Bedienoberflächen getrennt.
- Befehlsdaten, Webaktionen und Telegram-Adapter getrennt. Sitzungsprüfung,
  Versionsbindung, Bestätigung und Abgleich nach Neustart bleiben erhalten.
- Optionen für Hilfe, Übersicht, IMAP, Revisionen und Antwortentwürfe gebündelt.
  CalDAV und Outlook teilen die Abfrage von Kalenderzeitfenstern.
- Schicht- und Parametergrenzen ohne Ausnahmen durchgesetzt. Browsermessung
  um OAuth und Demo-Statistik erweitert und mit dem Skriptbestand abgeglichen.

## 9.6.1 – Veröffentlichung von Kundeneinladungen und PDF-Berichten

- Vollständig geprüften 9.6-Funktionsstand für Commit, Push und Serverbereitstellung
  versioniert; bestehende Budget- und Betriebsänderungen des geprüften Arbeitsstands
  eingeschlossen.
- Regression behoben: Einladungsseiten und Betreiberverwaltung stehen auch während
  der Ersteinrichtung zur Verfügung. Kunden erhalten keine Verwaltungsrechte.
- Produktion, Demo und `kunde` auf 9.6.1 aktualisiert; Host-Pakete aktualisiert und
  den erforderlichen Neustart auf Kernel 7.0.0-48 durchgeführt. Landingpage abgeglichen,
  Rückkehrsicherungen geprüft und Serverdokumentation samt Vorlagen synchronisiert.

## 9.6.0 – Kundeneinladungen und PDF-Berichte

- Einmalige Kundeneinladungen im Kundenmodus: Betreiber erstellen und widerrufen
  Links mit Versionsprüfung, CSRF-Schutz und Idempotenzschlüssel. Zehn Minuten
  Gültigkeit, Bindung an Instanz und Kundenrolle, persistierte Prüfabdrücke,
  begrenzte Fehlversuche und ausdrückliche Bestätigung vor der Anmeldung.
- Einladungstoken bleiben im URL-Fragment und werden vor weiteren Navigationen
  aus der Adresszeile entfernt; HTTP-Anfrage-URLs enthalten sie nicht.
- PDF-Berichte für eine genaue Absenderadresse ab einem einschließlich geltenden
  Stichtag: sämtliche erreichbaren IMAP-Ordner, auch bereits verarbeitete E-Mails,
  Vorschau der Treffer und Abruflücken, vollständiger Text, PDF-/Bild-/Textanhänge
  als Seiten sowie sämtliche Originalanhänge und Original-E-Mails eingebettet.
- Konvertierung im separaten Prozess, konfigurierbare Daten-, Zeit- und Seitengrenzen,
  sitzungsgebundene Downloads und automatische Bereinigung temporärer JSON-Snapshots.
  Keine KI-Aufrufe und keine externen Kalender- oder Aufgabenänderungen.
- Deutsche und englische Oberfläche, synthetische Sicherheits- und Funktionstests,
  Browserabläufe sowie aktualisierte Spezifikation und Konfigurationsbeispiele.
  Umsetzung lokal; kein Deployment mit diesem Eintrag dokumentiert.

## 9.5.3 – KI-Budget der Tätigkeitsberichte nach Mailzahl

- Je Bericht höchstens 1,5 KI-Aufrufe pro gezählter Mail innerhalb der Mailgrenze,
  abgerundet, insgesamt maximal 7500; kleinere konfigurierte Aufrufgrenzen bleiben wirksam.
- Einheitliche Prüfung vor Verarbeitung und jedem Provideraufruf einschließlich Reparaturen
  und nachgeforderten Terminsuchen; Fortsetzen und Neustarts erhalten den verbrauchten Zähler.
- Standard der zusätzlichen Aufrufgrenze auf 7500 erhöht; ältere Konfigurationen bleiben lesbar.
  Leere und vollständig verarbeitete Berichte enden ohne weitere KI-Aufrufe.
- Regressionstests für Rundung, Mailgrenze, absolute Obergrenze, Neustart und Fortsetzen;
  Spezifikation, Konfigurationsbeispiele und Hinweise auf Deutsch/Englisch aktualisiert.
- Produktion auf den geprüften Arbeitsstand `9.5.3-worktree-1198d94d` umgestellt,
  Bericht fortgesetzt und wirksame Grenze 5472 für 3648 Mails bestätigt; Demo und `kunde`
  bleiben auf 9.5.0. Sicherung, Prüfungen und Rückkehr im Betriebsnachweis dokumentiert.

## 9.5.2 – Erweiterte Produktionsbeobachtung

- Betriebsnachweis präzisiert: Der fehlerfreie anfängliche Beobachtungszeitraum reicht bis 07:33 UTC.
  Später mindestens 58 erfolgreiche Mailverarbeitungen; ein isolierter `output_token_limit`-Fehler
  bei einer KI-Zusammenfassung um 07:39 UTC. Folgemails werden weiter verarbeitet, keine erneute Abrufsperre.
- Dokumentationsstand erweitert; laufende Anwendung unverändert 9.5.0.

## 9.5.1 – Deployment von 9.5.0 und Mailabruf bestätigt

- Betrieb: Commit `ddaf5a12` gepusht; Produktion, Demo und `kunde` auf `9.5.0-ddaf5a1` ausgeliefert.
  Alte verschwundene UID regulär übersprungen; anschließend 53 Ordner über drei Postfächer durchsucht
  und mindestens 20 Folgemails erfolgreich verarbeitet, kein neues `mail_failed` im Beobachtungszeitraum.
- Serverhandbuch, Betriebsnachweis DE/EN, Planung 9.5 und Kunden-Compose-Vorlage auf den geprüften Stand
  gebracht; Rückkehrgrenze für den neuen gespeicherten Fehlercode dokumentiert.

## 9.5.0 – Verschwundene Mails blockieren den Abruf nicht mehr

- Regression behoben: Ein alter `processing`-Eintrag für eine inzwischen entfernte IMAP-UID
  blockierte nach jedem Neustart erneut alle Postfächer. Erfolgreicher exakter Abwesenheitsnachweis
  mit erneuter UIDVALIDITY-Prüfung führt jetzt zu einem dauerhaften Skip und zur Fortsetzung.
- Leere oder defekte FETCH-Antworten allein autorisieren keinen Skip; allgemeine Abruffehler behalten
  ihre Schutzsperre. Für bestätigte Abwesenheit wird kein Checkpoint einer vorhandenen Mail verändert.
- Wiederaufnahme vorhandener Analysen: `message_not_found` pausiert automatische Wiederholungen,
  erhält Analysen und Vorschläge und erklärt Ursache und nächsten Schritt auf Deutsch und Englisch.
- Regressionstests für Adapter, alte Warteschlangen, mehrere Postfächer, Neustarts, Budgets,
  Speicherfehler, Generationen und unklare Anbieterantworten; Umsetzung gemäß Planung 9.5.

## 9.4.1 – Produktion, Demo und kunde auf 9.4.0

- Betrieb: 9.4.0 gepusht und an Produktion, Demo und `kunde` ausgeliefert (`9.4.0-32182ca`); Anmeldedienst bleibt
  auf 9.3.8. Host-Pakete aktualisiert, Landingpage unverändert aktuell. Die Produktion meldet die fehlende
  Kalenderverbindung jetzt mit Ursache `target_pending`.
- Serverhandbuch und `ops/server/kunde.compose.example.yaml` auf den neuen Image-Stand.

## 9.4.0 – Verständliche Fehlermeldungen (Planung 9.4)

- Google-, Microsoft- und Notion-Anmeldung: Eine fehlgeschlagene Aktivierung nennt Ursache und nächsten Schritt
  (z. B. Google Tasks API nicht aktiviert, Berechtigungen nicht erteilt, Anmeldedienst nicht erreichbar); Betreiber
  sehen zusätzlich Ort der Behebung und Code. Ablage in `oauth-activation-reasons`, Journal unverändert.
- Statusseite: Ursache bei Konten mit Fehler; ein angemeldeter Zugang ohne gewähltes Ziel meldet sich unter seinem
  Dienst statt als `unavailable`.
- Ersteinrichtung: alle Prüfmeldungen übersetzt (Regression: deutsche Texte in der englischen Oberfläche); fehlendes
  Postfach-Passwort als Postfachproblem gemeldet; nicht aktivierte Google Tasks API von der Calendar API getrennt.
- Fehlgeschlagene Mails: Fehlerbezeichnung, Stufe, Empfehlung und Wiederholungstexte übersetzt.
- Datenschutz: `mail_failed` protokolliert nur den Fehlertyp, nie den Fehlertext.

## 9.3.11 – Planung 9.4, kunde mit Google Tasks

- Planung: `docs/Planung-9.4.md` – typisierte Fehlercodes mit Ursache und nächstem Schritt auf Deutsch und Englisch
  für alle Fehlerstellen (Anlass: `activation_failed` ohne Ursache bei nicht aktivierter Google Tasks API).
- Betrieb: `kunde` auf Google Tasks umgestellt, Video für die Google-Verifizierung mit Tasks-Scope aufgenommen.
- Serverhandbuch: eingereichte Texte der Google-Verifizierung (Scope-Begründung DE/EN, Video, zusätzliche Informationen).

## 9.3.10 – Produktion und Demo auf 9.3.8

- Betrieb: 9.3.4–9.3.9 gepusht; Produktion und Demo auf `9.3.8-42162fe`; 24 alte Images (7.7.6–9.1.32) entfernt.
  Ältere Produktions-/Demo-Sicherungen nach Bestätigung des Betreibers bereinigt (drei behalten).

## 9.3.9 – Betriebsnachweis 9.3.8, Landingpage, Aufbewahrung

- Betrieb: Anmeldedienst und `kunde` auf `9.3.8-42162fe` (Produktion und Demo unverändert 9.3.1), Hostpakete
  aktualisiert, Landingpage-Release `20261202T082959Z-42162fe` mit der ergänzten Datenschutzerklärung.
- Aufbewahrung der Update-Sicherungen (drei je Ziel) erstmals angewendet für Anmeldedienst, `kunde` und Landingpage;
  Serverhandbuch, Bestand und `kunde.compose.example.yaml` nachgeführt.

## 9.3.8 – Google Tasks über die zentrale Anmeldung

- Anmeldedienst: `/intern/start` nimmt `extras: ["tasks"]` an (nur Kalender, Aktivierungsprotokoll 2) und fordert
  dann zusätzlich `https://www.googleapis.com/auth/tasks` an; `/intern/providers` meldet die Fähigkeit
  `google_tasks`; `/intern/token` mit Zweck `google_tasks` nur bei erteiltem Scope, sonst `missing_scopes`.
  Der Zustand des Dienstes ändert sich nicht; bestehende Kalenderverbindungen bleiben gültig.
- Instanz: `google_connection` ist zusammen mit `task_provider: google_tasks` erlaubt (Kalender weiter Google).
  Profile mit Google Tasks verlangen den Scope beim Start, prüfen ihn vor dem Speichern der Aktivierung und
  schreiben Aufgaben mit einem eigenen Tokenzweck.
- Datenschutzerklärung (Landingpage DE/EN, `DATENSCHUTZ.md`): Scope `tasks` und Google Tasks als Empfänger
  ergänzt, Stand 2. Dezember 2026. Serverhandbuch: Tasks API und Scope im Google-Cloud-Projekt.
- Tests: Der lokale Trennvermerk der Instanz wird vor jedem Test geleert (Tests teilen synthetische Kennungen).

## 9.3.7 – Texte der Oberfläche, getrennte Verbindungen

- Bugfix (Regression): Die englische Oberfläche zeigte „Navigation einklappen“/„Navigation ausklappen“ sowie Texte
  aus Push-Prüfstand, Einstellungssuche, Themenliste, Kopierdialogen und Offen-Liste auf Deutsch, weil die Skripte
  sie direkt setzten. Alle laufen jetzt über `mailhelpText`; ein Test findet künftig jeden unübersetzten Skripttext.
- Bugfix (Regression): Nach „Verbindung trennen“ meldete die Einrichtung weiter „Google ist über Inboxstride
  verbunden“ (ebenso Microsoft und Notion). Eine getrennte Verbindung bietet jetzt wieder „Mit … verbinden“ an, auch
  nach einem Neustart, sobald der Anmeldedienst einen Token mit `disconnected` verweigert.
- Bugfix (Regression aus 9.3.5, gefunden von der Browsersuite): Das Ersetzen einer Postfach-Anmeldung in der
  Ersteinrichtung fragte `/intern/slot` unter der Kennung des Einrichtungsentwurfs statt `mailbox:<n>` ab, fand die
  aktive Verbindung nicht und scheiterte mit „Aktivierung fehlgeschlagen“.
- Bugfix (Regression aus 9.3.4, gefunden von der Browsersuite): Ein Einrichtungsentwurf übernahm `hosted_auth` bei
  jedem Lesen neu aus der Umgebung; jetzt nur, solange er noch keine zentrale Anmeldung hat. Die Instanzkennung
  eines Entwurfs ändert sich damit nicht mehr unter einer laufenden Anmeldung.

## 9.3.6 – Betriebsnachweis `kunde` 9.3.4/9.3.5, Demovideo

- Betrieb: `kunde` auf `9.3.5-a2c2e27` (über 9.3.4), Sicherungen und Rückkehrverfahren im Betriebsnachweis;
  Produktion, Demo und Anmeldedienst unverändert auf 9.3.1. Demovideo für die Google-Verifizierung aufgenommen.

## 9.3.5 – Neu verbinden nach dem Trennen

- Bugfix (Regression): Nach „Verbindung trennen“ behält das Zielprofil seinen Verweis; die Instanz nannte diese
  getrennte Verbindung beim erneuten Verbinden als bisherige, und der Anmeldedienst lehnte die Aktivierung mit
  `connection_changed` ab. Jetzt zählt der Verweis nur, solange der Dienst ihn im Slot als aktiv führt.

## 9.3.4 – Zentrale Anmeldung für bestehende Einrichtungsentwürfe, AP6 auf `kunde`

- Bugfix (Regression): Stellte der Betreiber `MAILHELP_HOSTED_AUTH_*` erst nach Beginn der Ersteinrichtung bereit,
  verlangte Schritt „Kalender und Aufgaben“ weiter eigene `GOOGLE_OAUTH_*`-Zugangsdaten, weil `hosted_auth` nur in
  neu angelegte Entwürfe kam. Jetzt übernimmt jeder gelesene Entwurf die zentrale Anmeldung aus der Umgebung.
- Betrieb: `kunde` mit Instanzzertifikat, Registrierung im Anmeldedienst und Netz `inboxstride-auth`; Schlüsselmodell
  entschieden (gemeinsamer Schlüssel für Kundeninstanzen und Testaccounts). Vorlagen und Serverhandbuch nachgeführt.

## 9.3.3 – Aufbewahrung der Update-Sicherungen, KI-Zugang für `kunde`

- Serverhandbuch: Je Deployment-Ziel bleiben nur die drei neuesten vollständigen Update-Sicherungen; ältere werden
  nach erfolgreich geprüftem Deployment gelöscht (Ablauf, Pfadprüfung, Nachweis).
- Betrieb: `kunde` erhält den OpenRouter-Schlüssel des Betreibers über `operator.env` (`env_file`), online geprüft;
  Vorlage `kunde.compose.example.yaml` auf den Serverstand gebracht. Zentrale Anmeldung (AP6, Rest) bleibt offen.

## 9.3.2 – Auslieferung 9.3.1

- Betrieb: Anmeldedienst, Produktion, Demo und `kunde` laufen auf `9.3.1-bba6803`; `mailhelp-trial` neu installiert.
- Host-Pakete ohne offene Updates, Landingpage ohne Abweichung; Sicherungen, Prüfungen und Rückkehrverfahren im
  Betriebsnachweis und Serverhandbuch. AP6 (Umstellung von `kunde`) bleibt offen.

## 9.3.1 – Ersteinrichtung von Kundeninstanzen ohne Betreiberschritte (Planung 9.3)

- Bugfix (Regression A1): Eine Kundeninstanz verlangte in der Ersteinrichtung nach dem Postfach einen
  `OPENROUTER_API_KEY` und bot Ollama mit frei wählbarer Adresse an. Die Einrichtung liest `operator.yaml` jetzt
  schon beim ersten Start und zeigt Kunden vier Schritte ohne KI-Anbieter.
- Sicherheit: Im Kundenmodus lehnen Speichern, Prüfen und Seitenaufruf jedes KI-Feld (`llm.*`, `model`,
  `OPENROUTER_API_KEY`) als ganzes Formular mit 403 ab; nur eine Betreibersitzung darf den KI-Zugang prüfen.
- Abschluss: Ohne nutzbaren Betreiberschlüssel blockiert der Abschluss mit einer geheimnisfreien Betreiber-Meldung;
  danach gelingt er mit derselben Entwurfsversion. Sitzungen der Einrichtung behalten ihre Rolle im Normalbetrieb.
- Betrieb: `mailhelp --check-instance` prüft KI-Zugang und zentrale Anmeldung, `--online` zusätzlich OpenRouter und
  mTLS. `inboxstride_auth disable` trennt auch die Verbindungen der Instanz.
- Testaccounts: `mailhelp-trial create --openrouter-key-file` schreibt `operator.env`, stellt ein Instanzzertifikat aus
  und registriert die Instanz; `remove` sperrt sie im Anmeldedienst. Vorlage `ops/server/kunde.operator.env.example`.
- Dokumentation: Spezifikation (Ergänzung 9.3), Ersteinrichtung, Betrieb, Serverhandbuch, Release 9.3. Die
  Umstellung von `kunde` (AP6) ist nicht ausgeführt.

## 9.2.5 – CI-Admission

- Prüfung: Die 300-ms-Messung für `POST /aktion` läuft separat von parallelen Tests und
  Coverage. Thread-Startzeit gehört nicht mehr zur gemessenen Anfragezeit. Die Grenze bleibt unverändert.
- Regression: Die Sperrunabhängigkeit bleibt unter vollständiger Coverage geprüft; die Sperre
  wird erst nach der Antwort oder beim Aufräumen freigegeben. Ein Timeout blockiert die Thread-Bereinigung nicht.
- Teststeuerung: Ein Regressionstest verhindert, dass die Admission-Zeitmessung wieder in den
  parallelen Lauf gerät oder aus dem seriellen Lauf verschwindet.

## 9.2.4 – Auslieferung 9.2.3

- Betrieb: Anmeldedienst, Produktion, Demo und `kunde` laufen auf `9.2.3-8c7222e`; der Anmeldedienst bietet
  `/intern/slot` an. Landingpage unverändert (Abgleich ohne Abweichung). Serverhandbuch, Betriebsnachweis und
  Serverkopie nachgeführt.

## 9.2.3 – Verwaiste zentrale Verbindung blockiert keine Anmeldung mehr

- Bugfix: Hielt der Anmeldedienst für einen Platz (z. B. Kalender von Zielprofil 1) noch eine aktive Verbindung,
  die in der Konfiguration der Instanz nirgends steht, lehnte er jede neue Aktivierung mit `connection_changed` ab.
  Die Seite bat dann endlos um einen Neustart. Gefunden am 30.11.2026 auf dem Server: Die Verbindung aus dem
  Google-Piloten vom 20.11. war zentral aktiv, die Produktion kannte sie nicht.
- Anmeldedienst: neue interne Abfrage `/intern/slot` (aktive Verbindungen eines Platzes), angekündigt über
  `features: ["slot"]` in `/intern/providers`.
- Instanz (`ProfileOAuthRuntime.start`, gilt auch für Postfachzugänge): Kennt sie keine bisherige Verbindung, fragt
  sie den Platz ab. Genau eine aktive Verbindung, die in der lokalen Konfiguration nicht vorkommt, wird als
  bisherige übernommen und von der normalen Aktivierung ersetzt und getrennt. Das Ereignis
  `orphaned_connection_replaced` wird protokolliert. Bei mehreren Verbindungen, einer lokal erwähnten Verbindung oder
  einem älteren Anmeldedienst ohne `slot` bleibt es beim bisherigen Verhalten.
- Regressionstest `tests/web/test_oauth_orphan_92.py` (vor dem Fix rot) mit Abgrenzungsfällen; gemeinsame
  Aktivierungshilfen nach `tests/fakes/oauth_paths.py` verschoben.

## 9.2.2 – Auslieferung 9.2.1 und Bugfix für das Testaccount-Skript

- Bugfix: `devtools/trial_instance.py` hatte keine Shebang-Zeile, und `git archive` unter Windows (`core.autocrlf=true`)
  lieferte es mit CRLF aus; als `/usr/local/sbin/mailhelp-trial` aufgerufen, führte die Shell es aus (`$'\r': command not found`). Shebang ergänzt,
  `.gitattributes` legt das Skript und alle systemd-Vorlagen unter `ops/server/` auf LF fest; Regressionstest
  `test_the_script_runs_directly_on_the_server` (vor dem Fix rot).
- Betrieb und Serverhandbuch: Auslieferung von 9.2.1 an Produktion, Demo, `kunde` und Landingpage, Installation von
  `mailhelp-trial` und `mailhelp-trial-expire.timer`, freigegebene Löschung alter Update-Sicherungen bis 8.5.4.

## 9.2.1 – Landingpage aus Kundensicht und Demo-Analytics (Planung 9.2)

- Landingpage (DE/EN): Hauptaussage „Aus deinen E-Mails werden Aufgaben und Termine.“, Navigation „So hilft es dir ·
  So funktioniert es · Verbindungen · Fragen“, durchgehendes Workshop-Beispiel (Mail, Zusammenfassung, Aufgabe,
  Termin) mit Demo-Link, drei Nutzenblöcke, „Du behältst die Entscheidung“, Ablauf in vier Schritten,
  Verbindungstabelle, sechs Häufige Fragen; Texte in `landing/content/customer-copy.json`. Die Testaccount-Zusage
  aus 9.1.34 bleibt (Abweichung vom Plan, siehe `docs/Release-9.2.md`).
- Echte Demo-Screenshots mit synthetischen Daten als Hauptbild; feste Bildmaße je Sprache (Fehler im Zwischenstand:
  das englische Bild war mit den deutschen Maßen ausgezeichnet, jetzt durch einen Test abgesichert).
- Demo: Marke „inboxstride Demo“ in Titel, Kopf und App-Name, Rückweg zur Landingpage; optionale GA4-Messung nur bei
  `demo_analytics.enabled` mit gültiger `measurement_id` und Zustimmung des Besuchers (eigenes Consent-Cookie,
  CSP-Ausnahmen nur dann, feste Ereignisse nach bestätigten Ergebnissen, keine Kennungen oder Inhalte).
- Landingpage-Messung nach Zustimmung: `demo_cta_click` (Positionen header/hero/example/footer) und
  `lead_submit_success` (einmal, ohne Adresse).
- Datenschutzerklärung DE/EN um Landingpage-Ereignisse und „Statistik in der Demo“ ergänzt; Browserprüfungen der
  Landingpage um Messfälle erweitert; Leistungsmatrix und Nachweise in `docs/Release-9.2.md`.
- Testpflege: gemeinsame Demo-Hilfen nach `tests/fakes/demo_web.py` (Fixture `instance`) und `ui_tests/demo_server.py`
  verschoben (Regel „Hilfen nur über Fakes“); Dokumentationsinventur neu erzeugt; der Hypothesis-Test des
  Verbrauchsbuchs schreibt Dateien und läuft ohne Zeitgrenze (FlakyFailure bei 262 ms unter Volllast).

## 9.1.34 – Kostenlose Testaccounts: Landingpage, Testvereinbarung, Datenschutz und Instanzskript

- Landingpage auf „Kostenlos testen“ umgestellt (DE/EN): Hero, Hinweis, FAQ, Formular und Dankseite sagen zu, dass
  der kostenlose Testaccount innerhalb von 24 Stunden nach der Eintragung bereitgestellt wird (30 Tage, keine
  Zahlungsdaten, endet automatisch).
- Neue Unterseite Testvereinbarung `/testvereinbarung/` bzw. `/en/trial-agreement/` (`landing/content/trial-*.html`),
  verlinkt im Fußbereich jeder Seite, im Formular, im Impressum, in Nutzungsbedingungen, Datenschutz und Sitemap.
- Datenschutzerklärung ergänzt: OpenRouter, Inc. (USA), fest eingestellte Modellanbieter (CoreWeave, Parasail),
  Google für Bildanhänge, frei geroutete Schritte; Drittlandübermittlung nur mit ausdrücklicher Einwilligung nach
  Art. 49 Abs. 1 lit. a DSGVO samt Risiken und Widerruf; tägliche Sicherung bei Dropbox (Testaccounts ausgenommen);
  Abschnitt „Testanträge“ statt „Interessentenanfragen“; vollständiger Löschablauf am Tag nach Testende.
- Formulardienst `landing/lead_service.py` 1.1.0: zwei Pflichterklärungen (Testantrag mit Testvereinbarung,
  Drittlandeinwilligung), Zweck `inboxstride_free_trial`, Fassung `2026-11-29-trial-v1`; neue Befehle `pending`
  (offene Anträge mit 24-Stunden-Frist und `overdue`) und `provisioned`.
- `devtools/trial_instance.py` (`mailhelp-trial`): `create`, `list`, `remove`, `remove-expired`, `set-image` für eine
  Kundeninstanz je Tester mit zufälligem Namen, eigenem Port, nginx, Zertifikat, Bewertungsstand, Rückbau bei
  Fehlern und Löschnachweis ohne personenbezogene Daten; Vorlagen `ops/server/mailhelp-trial-expire.{service,timer}`.
- Betrieb und Serverhandbuch: Einrichtung, 24-Stunden-Ablauf, Löschablauf und Deployment der Testaccounts
  (geplant, auf dem Server noch nicht eingerichtet); englische Hilfe um den 9.1.32-Abschnitt und die Testaccounts
  ergänzt, Hilfeindex neu erzeugt.

## 9.1.33 – Serverhandbuch & Betriebsnachweis für Deployment 9.1.32 nachgeführt

- `docs/Serverhandbuch.md` und `docs/Betrieb.md` auf den verifizierten Produktiv-, Demo-, Kunden- (`kunde`), Auth- und Landingpage-Stand vom 29.11.2026 (`9.1.32-9ffee69` / `20261129T130410Z-9ffee69`) aktualisiert und geheimnisfreie Kopie unter `/opt/mailhelp/server-docs` synchronisiert.

## 9.1.32 – Gate-Verschärfung, Architekturdokumentation & Gesamtabnahme Mailhelp 9.1 (Planung 9.1)

- `LATE_IMPORT_LIMIT` in `tests/unit/test_layers.py` von 25 auf 14 gesenkt; alle 13 `config/*`-Schichtausnahmen und 14 Parameter-Ausnahmen aus `tests/unit/test_limits.py` dauerhaft abgebaut.
- Explizite Re-Exports in `web/oauth_activation_site.py` und `web/settings_pages.py` für strenges Mypy ergänzt.
- `docs/Architektur.md`, `docs/Planung-9.1.md`, `docs/README.md` aktualisiert und `docs/Release-9.1.md` erstellt.
- Gesamtabnahme: `python -m devtools.check full --workers 12` (100 % Zeilen- & Branch-Abdeckung) und `python -m pytest ui_tests -n 6 --dist worksteal --no-cov` nacheinander vollständig geprüft.

## 9.1.31 – 8.4-Neustart-Persistenztest & Hypothesis-Property-Tests (Planung 9.1)

- End-to-End-Neustart-/Reload-Test für 8.4-Kalendererinnerungen (Persistenz, Hash-Wechsel, Google-/ICS-Payloads) in `tests/external/test_calendar_reminders_84.py` ergänzt.
- Neue Hypothesis-Property-Suite `tests/unit/test_properties_state.py` für Erinnerungs-Roundtrips, Verbrauchs-Ledger-Persistenz, `set_dotted`-Invariante, Datums-Normalisierung, Banner-Escaping und Open-Redirect-Schutz.
- Prüfung: 14 Tests und Ruff grün.

## 9.1.30 – Echte Browser-Tests für OAuth-Edge- und Fehlerfälle (Planung 9.1)

- Neue Playwright-Suite `ui_tests/test_ui_oauth_edge_cases.py` für 9.0-Staged-OAuth: Kalenderwechsel (`/google/kalender/wechseln`), abgelehnter Consent (`error=access_denied`, aktive Verbindung bleibt unangetastet), explizites Trennen (`/google/trennen`) sowie Abweisung fremder/abgemeldeter Sitzungen beim Auftragsabruf (Desktop & Mobil).
- Prüfung: 3 Playwright-Browsertests und Ruff grün.

## 9.1.29 – Echte Browser-Tests für Kundenmodus, Demo-Abgleich, Neustart-Banner & 8.4-Erinnerungen (Planung 9.1)

- Echte Browser-Tests für Kundenmodus (`/einstellungen/allgemein`, 8.4-Kalendererinnerungen, seitenübergreifendes Neustart-Banner, `/verbrauch`, Navigationsisolation) in `ui_tests/test_ui_customer_mode.py` sowie Demo-Abgleich in `ui_tests/test_ui_demo.py` ergänzt.
- Zwei echte UI-Bugs aus dem Browser-Test behoben: `POST /einstellungen/allgemein` erlaubt nun wie `/einstellungen/speichern` bis zu 120 Formularfelder (statt 20 bei 22 Browser-Feldern; Regressionstest in `tests/web/test_customer_general.py`), und der Button „Zeitraum anzeigen“ auf `/verbrauch` nutzt `class="button"` für mobile Tippflächen.
- Prüfung: 5 Unit-Tests, 6 Playwright-Browsertests (desktop/mobile/narrow) und Ruff grün.

## 9.1.28 – `external/calendar.py` in `calendar_matching.py` und `CalendarOperations` aufgeteilt (Planung 9.1)

- Duplikat-Suche, Merge-Payloads und Intervall-Helfer (`CalendarMatchingMixin`, `CalendarEventRead`, `CalendarResource`) aus `src/mailhelp/external/calendar.py` (zuvor 543 Zeilen) nach `src/mailhelp/external/calendar_matching.py` ausgelagert (Re-Exports erhalten; `_input`-Re-Export in `web/settings_pages.py` ergänzt).
- Prüfung: 40 Kalender- und Architekturtests, Ruff & Mypy grün.

## 9.1.27 – `external/microsoft.py` analog zu Google in 4 Fachmodule aufgeteilt (Planung 9.1)

- `src/mailhelp/external/microsoft.py` (zuvor 572 Zeilen) in `microsoft_auth.py` (Token-Provider & TokenFile), `microsoft_graph.py` (`GraphResource` & Wire-Modelle), `microsoft_calendar.py` (`OutlookCalendar`) und `microsoft_todo.py` (`MicrosoftTodo`) aufgeteilt; `microsoft.py` bleibt als Re-Export-Fassade erhalten.
- Prüfung: 41 Microsoft- und Architekturtests, Ruff & Mypy grün.

## 9.1.26 – `domain/proposal.py` in Werttypen (`proposal_models.py`) und Zustandslogik aufgeteilt (Planung 9.1)

- Enums und Werttypen (`ProposalKind`, `ProposalStatus`, `DuplicateMatchInfo`, `CalendarCandidate`, `KnownTemporalFacts`, `FieldConflict`, `ActionLedger`) aus `src/mailhelp/domain/proposal.py` (zuvor 658 Zeilen) nach `src/mailhelp/domain/proposal_models.py` ausgelagert (Re-Exports erhalten).
- Prüfung: 149 Mutations-, Invarianten- und Architekturtests, Ruff & Mypy grün.

## 9.1.25 – `proposals/action_normalization.py` in Datums-Parsing und Aktionsnormalisierung aufgeteilt (Planung 9.1)

- Datums-, Bereichs- und Kontext-Parsing (`MailDateContext`, `NormalizationResult`, `evidence_date_matches`, `_date_ranges`, `resolve_day`, `_parse_date`, `_context_zone`) aus `src/mailhelp/proposals/action_normalization.py` (zuvor 698 Zeilen) nach `src/mailhelp/proposals/date_normalization.py` ausgelagert (Re-Exports erhalten).
- Prüfung: 184 Normalisierungs- und Architekturtests, Ruff & Mypy grün.

## 9.1.24 – `cli.py` aufgeteilt & `_run` entschlackt (11 → 6 Parameter, Planung 9.1)

- Argument-Parsing und Optionsprüfungen (`LanguageParser`, `_parser`, `_add_*_arguments`, `_check_*_options`) aus `src/mailhelp/cli.py` (zuvor 755 Zeilen) nach `src/mailhelp/app/cli_parser.py` ausgelagert.
- `_run()` übernimmt das geladene Konfigurationstupel direkt (11 → 6 Parameter) und entfernt Ausnahme `("cli.py", "_run")` aus `tests/unit/test_limits.py`; 102 CLI- und Architekturtests, Ruff & Mypy grün.

## 9.1.23 – `review/views.py` in `view_models.py` und `ReviewViews` aufgeteilt (Planung 9.1)

- Read-Model-DTOs (`ProposalView`, `RelevanceView`, `MailView`, `ErrorView`, `SystemStatus`, `RunStatus`, `Overview`, `ConflictChoice`) und Formatierungshelfer aus `src/mailhelp/review/views.py` (zuvor 764 Zeilen) nach `src/mailhelp/review/view_models.py` ausgelagert (Re-Exports in `views.py` erhalten).
- Prüfung: 113 Review- und Architekturtests, Ruff & Mypy grün.

## 9.1.22 – `WebSiteOptions` & `site_registry.py` für `web/site.py` (Planung 9.1)

- Kernrouten-Registrierung (`register_core_routes`) und `WebSiteOptions`-Dataclass nach `src/mailhelp/web/site_registry.py` ausgelagert (`MailhelpSite.__init__` 15 → 9 Parameter).
- Ausnahme `("web/site.py", "__init__")` aus `tests/unit/test_limits.py` entfernt; 100 % Coverage, Ruff & Mypy grün.

## 9.1.21 – `app/composition.py` aufgeteilt & `ApplicationBuildOptions` eingeführt (Planung 9.1)

- Web-, Worker- und Instanzmodus-Verdrahtung aus `src/mailhelp/app/composition.py` nach `src/mailhelp/app/composition_web.py` ausgelagert.
- `ApplicationBuildOptions`-Dataclass eingeführt (`build_application` 13 → 8 Parameter) und Ausnahme `("app/composition.py", "build_application")` aus `tests/unit/test_limits.py` entfernt; 34 Tests, Ruff & Mypy grün.

## 9.1.20 – `DecisionTestOptions` & `DecisionRunOptions` in `llm/decision_test.py` (Planung 9.1)

- `DecisionTestOptions` und `DecisionRunOptions` in `src/mailhelp/llm/decision_test.py` eingeführt (`__init__` 16 → 9, `run_decision_test` 14 → 9, `_initial_report` 12 → 9 Parameter).
- Alle 3 Parameter-Ausnahmen für `llm/decision_test.py` aus `tests/unit/test_limits.py` entfernt; 59 Tests, Ruff & Mypy grün.

## 9.1.19 – `TelegramDialogOptions` in `telegram/dialog.py` eingeführt (18 → 10 Parameter, Planung 9.1)

- `TelegramDialogOptions`-Dataclass in `src/mailhelp/telegram/dialog.py` eingeführt; `TelegramDialogController.__init__` bleibt voll abwärtskompatibel und fällt unter das 10-Parameter-Limit.
- Ausnahme `("telegram/dialog.py", "__init__")` aus `tests/unit/test_limits.py` entfernt; 34 Tests, Ruff & Mypy grün.

## 9.1.18 – `OrchestratorOptions` in `processing/orchestrator.py` eingeführt (19 → 10 Parameter, Planung 9.1)

- `OrchestratorOptions`-Dataclass in `src/mailhelp/processing/orchestrator.py` eingeführt; `Orchestrator.__init__` bleibt voll abwärtskompatibel und fällt unter das 10-Parameter-Limit.
- Ausnahme `("processing/orchestrator.py", "__init__")` aus `tests/unit/test_limits.py` entfernt; 56 Tests, Ruff & Mypy grün.

## 9.1.17 – `LearningOptions` in `llm/learning.py` eingeführt (20 → 10 Parameter, Planung 9.1)

- `LearningOptions`-Dataclass in `src/mailhelp/llm/learning.py` eingeführt; `LearningMode.__init__` bleibt für bestehende Aufrufer abwärtskompatibel und fällt unter das 10-Parameter-Limit.
- Ausnahme `("llm/learning.py", "__init__")` aus `tests/unit/test_limits.py` entfernt; 273 Tests, Ruff & Mypy grün.

## 9.1.16 – `processing/analysis.py` aufgeteilt & `Completer.complete` entschlackt (Planung 9.1)

- Fehlerklassen, `Completer`-Protokoll, Revisionsvalidierung und `_StepExecution` aus `src/mailhelp/processing/analysis.py` (zuvor 728 Zeilen) nach `src/mailhelp/processing/analysis_validation.py` ausgelagert (Re-Exports in `analysis.py` erhalten).
- `Completer.complete` von 16 auf 6 Parameter reduziert und Ausnahme `("processing/analysis.py", "complete")` aus `tests/unit/test_limits.py` entfernt; 108 Tests, Ruff & Mypy grün.

## 9.1.15 – `OpenRouterOptions` & `CompletionRequest` in `llm/openrouter.py` (Planung 9.1)

- `OpenRouterOptions` und `CompletionRequest` als unveränderliche Dataclasses in `src/mailhelp/llm/openrouter.py` eingeführt (`__init__` 16 → 8 Parameter, `complete` 17 → 6 Parameter, voll abwärtskompatibel).
- Beide Parameter-Ausnahmen für `llm/openrouter.py` aus `tests/unit/test_limits.py` entfernt; 34 Tests, Ruff & Mypy grün.

## 9.1.14 – `LoggingConfig` in `logging.py` eingeführt (32 → 8 Parameter, Planung 9.1)

- `LoggingConfig`-Dataclass in `src/mailhelp/logging.py` eingeführt und in `src/mailhelp/app/composition.py` verwendet; `JsonlLogger.__init__` bleibt für bestehende Aufrufer abwärtskompatibel und fällt unter das 10-Parameter-Limit.
- Ausnahme `("logging.py", "__init__")` aus `tests/unit/test_limits.py` entfernt; Tests, Ruff & Mypy grün.

## 9.1.13 – `i18n/en.py` (10.356 Zeilen) in 7 Fachkataloge aufgeteilt (Planung 9.1)

- Monolithisches `src/mailhelp/i18n/en.py` verlustfrei in `src/mailhelp/i18n/en_catalog/{common,settings,review,setup,oauth,help,telegram}.py` aufgeteilt und über `en.py` (16 Zeilen) bei unveränderter `EN`-API zusammengeführt.
- Duplikat-Schlüssel-Test (`test_en_catalog_shards_have_no_duplicate_keys`) in `tests/unit/test_i18n.py` ergänzt; 55 Lokalisierungs- und Architekturtests, Ruff & Mypy grün.

## 9.1.12 – `web/settings_pages.py` in Metadaten, Feld-Renderer und Seiten-Layout aufgeteilt (Planung 9.1)

- `src/mailhelp/web/settings_pages.py` (zuvor 793 Zeilen) in `setting_metadata.py` (Labels, Gruppen, Auswahloptionen, `SETTINGS_REGISTRY`), `settings_fields.py` (Feld-, Zeilen- und Abschnitts-HTML) und das Seiten-Layout in `settings_pages.py` getrennt (alle öffentlichen Symbole als Re-Exports erhalten).
- Prüfung: 81 Einstellungs- und Architekturtests, Ruff & Mypy grün.

## 9.1.11 – `web/setting_help.py` modularisiert & `SettingSpec`-Registry eingeführt (Planung 9.1)

- `src/mailhelp/web/setting_help.py` (zuvor 786 Zeilen) in die Fachkataloge `src/mailhelp/web/setting_help_catalog/{general,targets,operations}.py` aufgeteilt und als 37-Zeilen-Fassade erhalten.
- Neues Metadaten-Registry `src/mailhelp/web/setting_registry.py` (`SettingSpec`, `build_setting_registry`) mit Konsistenztest `tests/web/test_setting_registry.py` gegen Schlüssel-Drift; 100 % Zeilen- und Branch-Abdeckung, Ruff & Mypy grün.

## 9.1.10 – `config/configuration.py` von allen 6 Schicht-Ausnahmen und 2 Late-Imports befreit (Planung 9.1)

- `CommandSource`, `ResultStatus`, `REJECTED_STATUSES` und `ReviewResult` nach `src/mailhelp/domain/review_types.py` (Re-Exports in `review/commands.py` und `review/results.py`), `topics_document` nach `src/mailhelp/config/topics.py` (Re-Export in `llm/learning.py`), `profile_references` nach `src/mailhelp/config/profile_usage.py` (Re-Export in `proposals/profile_usage.py`) und `sender_filter` nach `src/mailhelp/persistence/sender_filter.py` (Re-Exports in `mailbox/sender_filter.py`) verlagert.
- `clear_local_draft()` liest und aktualisiert `"setup-state"` direkt ohne `runtime.setup`-Import; damit sind alle 13 `config/*`-Ausnahmen aus `tests/unit/test_layers.py` und 10 Late-Imports abgebaut.
- Prüfung: 153 Konfigurations-, Einstellungs- und Absendertests, Ruff & Mypy grün.

## 9.1.9 – `config/loader.py` von allen 6 Late-Imports und 4 Schicht-Ausnahmen befreit (Planung 9.1)

- `config_fingerprint` und Verwandte nach `src/mailhelp/config/fingerprints.py` (Re-Exports in `llm/fingerprints.py`), `account_id` nach `src/mailhelp/config/policies.py` (Re-Export in `mailbox/imap.py`) und `load_profile_secrets` nach `src/mailhelp/config/loader.py` (Re-Export in `proposals/target_profiles.py`) verlagert.
- Alle 6 Late-Imports aus `src/mailhelp/config/loader.py` und alle 4 `mailhelp.config.loader`-Ausnahmen aus `tests/unit/test_layers.py` entfernt; Ruff & Mypy grün.

## 9.1.8 – `config/runtime_settings.py` von Aufwärts-Import (`llm.ollama`) befreit (Planung 9.1)

- `parse_address()` nach `src/mailhelp/config/runtime_settings.py` verschoben (Re-Export in `src/mailhelp/llm/ollama.py` erhalten); Late-Import und Schicht-Ausnahme für `mailhelp.config.runtime_settings` in `tests/unit/test_layers.py` entfernt.

## 9.1.7 – `config/models.py` von Aufwärts-Imports und Late-Imports befreit (Planung 9.1)

- Reine Konfigurations- und Profilgeheimnis-Regeln (`merge_policy`, `target_profiles`, `active_profiles`, `effective_settings`, `validate_policies`, `PROVIDER_FIELDS`, `secret_name`, `profile_secrets`) in die Konfigurationsschicht nach `src/mailhelp/config/policies.py` verschoben (Re-Exports in `mailbox/mailbox_settings.py` und `proposals/target_profiles.py` erhalten).
- Beide Late-Imports und beide Schicht-Ausnahmen für `mailhelp.config.models` in `tests/unit/test_layers.py` entfernt; 313 Tests, Ruff & Mypy grün.

## 9.1.6 – `inboxstride_auth/service.py` in Kollaboratoren aufgeteilt (Planung 9.1)

- `src/inboxstride_auth/service.py` (zuvor 544 Zeilen / 29 Methoden) in `activation.py` (`ActivationCoordinator` für Protokoll-2-Übergänge), `tokens.py` (`TokenIssuer` für Token-Cache, Refresh und Trennen) und die schlanke Fassade `AuthService` in `service.py` aufgeteilt.
- Split-Brain-Fault-Injection-Test (`test_split_brain_secret_delete_failure_on_finalize_recovers_idempotently`) in `tests/auth/test_staged_activation.py` ergänzt; 124 Auth-Tests, 100 % Zeilen- und Branch-Abdeckung, Ruff & Mypy grün.

## 9.1.5 – `oauth_mailbox_activation_site.py` auf gemeinsamen Helfer umgestellt (Planung 9.1)

- `src/mailhelp/web/oauth_mailbox_activation_site.py` nutzt nun `oauth_activation_common.py` für Redirect-, Callback- und Beleg-Seiten sowie die neue öffentliche Methode `MailboxOAuthRuntime.complete_mailbox()` statt privater Runtime-Interna (`_client()`, `_adopt_reply()`).
- Prüfung: 169 OAuth-Tests, 100 % Zeilen- und Branch-Abdeckung, Ruff & Mypy grün.

## 9.1.4 – Gemeinsamer OAuth-Aktivierungs-Helfer für `oauth_activation_site.py` (Planung 9.1)

- Gemeinsame Hilfsfunktionen (`activation_title`, `oauth_page`, `returned_page`, `receipt_continue_page`, `validate_redirect_url`) nach `src/mailhelp/web/oauth_activation_common.py` ausgelagert und in `src/mailhelp/web/oauth_activation_site.py` verwendet.
- Direkten Zugriff auf privates `runtime._client()` beim Trennen durch die öffentliche Methode `ProfileOAuthRuntime.disconnect_connection()` abgelöst; 100 % Zeilen- und Branch-Abdeckung.

## 9.1.3 – Funktions- und Parameter-Gate auf `inboxstride_auth` und `devtools` ausgeweitet (Planung 9.1)

- `tests/unit/test_limits.py` prüft das Funktionslängen-Limit (80 Zeilen) und Parameter-Limit (10 Parameter) nun zusätzlich für `src/inboxstride_auth/` und `devtools/` (0 neue Ausnahmen).

## 9.1.2 – Geschützte UTF-8-Dekodierung und Nebenläufigkeitstests in `usage/ledger.py` (Planung 9.1)

- Bugfix in `src/mailhelp/usage/ledger.py`: `_read()` teilt nun zuerst auf Byte-Ebene an `\n` und führt `decode("utf-8")` im `try/except`-Block aus, sodass ungültiges UTF-8 in abgeschlossenen Zeilen definiert `UsageCorrupt` statt `UnicodeDecodeError` auslöst.
- Regressionstests (`test_regression_invalid_utf8_in_completed_line_raises_usage_corrupt`, `test_regression_torn_multibyte_utf8_tail_is_truncated_safely`) und Multi-Thread-`begin`/`settle`-Neustarttest (`test_concurrent_begin_and_settle_survive_restart_without_loss`) in `tests/usage/test_usage_ledger.py`, 100 % Zeilen- und Branch-Abdeckung.

## 9.1.1 – Thread-Safety und zweckspezifische Fehlermeldungen in `hosted_oauth.py` (Planung 9.1)

- Bugfix in `src/mailhelp/external/hosted_oauth.py`: `_disconnected`, der Token-Cache in `HostedTokenProvider.access_token()` und der Client-Wechsel in `cached_client()` sind nun über `threading.RLock` abgesichert; `HostedAuthClient` schließt seinen `httpx.Client` erst nach Abschluss noch laufender Anfragen.
- Bugfix: Abgelehnte oder getrennte Verbindungen für `microsoft`, `microsoft_targets` und `notion` nennen nun den jeweiligen Anbieter (`Microsoft` bzw. `Notion`) statt fest verdrahtet `Google`.
- Regressionstests in `tests/external/test_hosted_oauth.py` (`test_regression_hosted_errors_name_the_actual_provider_not_google`, `test_regression_concurrent_access_token_refresh_calls_service_once`, `test_regression_cached_client_swap_does_not_close_in_flight_request`), 100 % Zeilen- und Branch-Abdeckung.

## 9.0.4 – Landingpage bei jedem Deployment mitveröffentlichen

- Datenschutzseiten der Landingpage (Bereich `openid`) am 29.11.2026 veröffentlicht: Release `20261129T063031Z-privacy-c52a983` mit `devtools/landing_install.py`, Sicherung `pre-20261129T063049Z`, Formulardienst gesund, Mailhelp-Container unverändert.
- Neu `devtools/landing_release.py`: baut Archiv und Manifest reproduzierbar aus dem committeten `landing/` und vergleicht den Git-Stand mit dem veröffentlichten Release (`compare`, Exitcode 1 bei Abweichung); Regressionstest `test_regression_an_unpublished_privacy_page_is_reported`.
- Regel in AGENTS.md, Serverhandbuch (Update-Ablauf Schritt 4), `landing/README.md` und Betriebsnachweis: Bei jedem Deployment werden geänderte Landingpages und Unterseiten mitveröffentlicht.
- Bugfix: `docs/Planung-9.1.md` (9.0.3) fehlte im Dokumentenindex `docs/README.md`; `test_the_archive_holds_the_finished_plans_and_reports` schlug fehl.
- Prüfung: `devtools.check full` 6.979 Tests, 100 % Zeilen- und Branch-Abdeckung (danach nur der Indexeintrag ergänzt, Doku- und Landingtests erneut grün).

## 9.0.3 – Planung 9.1 (Code-Hygiene, Entflechtung und Test-Härtung)

- Neuer ausführlicher Plan [Planung 9.1](docs/Planung-9.1.md) mit 32 Einzelpatches (`9.1.1` bis `9.1.32`, strikt 1 refaktorierte Datei = 1 Patch) für die beiden gefundenen Fehlerpfade (`hosted_oauth.py`, `usage/ledger.py`), OAuth-/Auth-Entflechtung, Abbau der `config/`-Schichtverletzungen, einheitliches `SettingSpec`-Registry, Aufteilung von `i18n/en.py`, Reduktion langer Parameterlisten, Modulaufteilungen sowie fehlende Browser-, Neustart- und Property-Tests. Keine Änderung am Laufzeitcode.

## 9.0.2 – Auslieferung 9.0.1 und des Anmeldedienstes

- Seit 29.11.2026 laufen Anmeldedienst (`inboxstride-auth:9.0.1-85352be`, Protokoll 2, Zustand Schema 3; vorher 7.9.5), Produktion, Demo und `kunde` (`mailhelp-production:9.0.1-85352be`). Migration des Dienstzustands vorab an einer Kopie geprüft; Sicherungen `auth-upgrade-9.0.1-20261129T060404Z` (Schlüssel getrennt), `upgrade-9.0.1-20261129T060453Z`, `kunde-upgrade-9.0.1-20261129T060530Z`; keine Host-Updates ausstehend.
- Rauchtests bestanden; die Produktion bestätigt LLM, Telegram, Todoist und IServ. Google lehnt den alten Kalenderzugang weiter ab; mit 9.0.1 genügt **Google erneut verbinden**. Noch offen: Datenschutzseiten der Landingpage veröffentlichen.
- Nachweis in `docs/Betrieb.md` (DE/EN), Serverhandbuch, `ops/server/`, Release 9.0.

## 9.0.1 – Zugänge nach erfolgreicher Anmeldung direkt aktivieren (Planung 9.0)

- Gemeinsamer Aktivierungsvertrag für gehostete Google-, Microsoft- und Notion-Zielzugänge, Gmail-/Microsoft-Postfächer, direkte Browser- und Device-Code-Anmeldung sowie `--google-auth`/`--microsoft-login`: Journal `state/oauth-activations.json` (geheimnisfrei, wiederaufnehmbar), Prepare/Commit/Install/Finalize mit dem zentralen Protokoll 2, Übernahme durch die laufende Anwendung an der nächsten sicheren Zyklusgrenze. Kein „Verbindung übernehmen“, „Verbindungen prüfen“ oder Neustart mehr für diese Abläufe.
- Stabile Kontokennung und Zielbindung (`oauth_accounts`, `oauth_bindings`), getrennte Zielauswahl (`oauth_pending`, „Angemeldet – Ziel auswählen“), Postfächer ohne Erweiterung von Ordnern oder Abrufbeginn, deaktivierte Postfächer bleiben deaktiviert. Direkte Zugänge privat unter `.oauth-grants/`; die Browser-Rückkehr tauscht den Code erst nach CSRF-geschütztem Same-Origin-POST; CLI-Aufträge sind signiert.
- Zentraler Dienst: Aktivierungsprotokoll 2 (`/intern/activation/*`, `/intern/job`, `/intern/recover`), Schema 3 von `auth-state.json`; der alte Zugang bleibt bis zur Laufzeitbestätigung erhalten.
- Statusseiten zeigen „Aktivierung fehlgeschlagen“ und „Anmeldung abgebrochen“ statt weiterhin „Zugang wird aktiviert“; die neue Anmeldeseite bietet bei bestehender Verbindung wieder **Anderen Kalender wählen** und **Verbindung trennen**.
- Bugfix (Regressionstest `test_regression_a_disabled_mailbox_gets_the_access_but_stays_disabled_and_its_reader_is_closed`): Die Anmeldung eines deaktivierten Postfachs in der laufenden Anwendung blieb in „installing“ hängen, weil Zugangsdaten nur für aktive Postfächer erzeugt werden.
- Bugfix (Regressionstest `test_regression_a_running_google_sign_in_shows_no_microsoft_code_dialog`): Die Statusseite einer laufenden Google-Anmeldung zeigte den Microsoft-Codedialog.
- Bugfix (Regressionstest `test_regression_an_open_google_task_list_choice_links_the_task_list_page`): Bei offener Google-Tasks-Liste verlinkte die Statusseite die Kalenderauswahl.
- Bugfix: Umlaute in `config.example.yaml` und `docs/Web-Einstellungen.md` waren als „?“ gespeichert.
- Datenschutz (DATENSCHUTZ.md und Landingpage): zusätzlicher Bereich `openid` (Google) bzw. `User.Read` (Microsoft) nur für die Kontokennung; gespeichert wird ein SHA-256-Wert.
- Prüfung: `devtools.check full` 6.975 Tests, 100 % Zeilen- und Branch-Abdeckung; Browsersuite 1.013 bestanden.
- Dokumentation: Spezifikation (Ergänzung 9.0), Bedienung und Ziele einrichten (DE/EN), Web-Einstellungen, Konfigurationsbeispiel, Planung, Inventur und Protokoll 9.0, [Release 9.0](docs/Release-9.0.md). Noch nicht ausgeliefert.

## 8.9.8 – Hilfe-Manifest und Seitenliste für 8.9.7 nachgezogen

- `src/mailhelp/helpdocs/manifest.json` und `src/mailhelp/helpdocs/en/manifest.json`
  auf den aktuellen Versionsstand nachgezogen sowie `/onboarding` in
  `docs/Pruefung-Dokumentation-7.0.md` ergänzt.

## 8.9.7 – Architekturdokumentation auf Stand 8.9.6 aktualisiert

- `docs/Architektur.md`, `docs/Zustandsregeln-3.6.md`, `docs/Einrichtung-und-Qualitaetspruefung.md`,
  `docs/Entkopplung-Web-und-Abruf.md`, `Mailhelp-Projektspezifikation.md`, `AGENTS.md`,
  `docs/Serverhandbuch.md`, `ops/server/Dropbox-Backup.md`, `docs/Bewertungsvertrag-v5.md`
  und `docs/Pruefung-Dokumentation-7.0.md` gegen den Stand 8.9.6 geprüft und bereinigt
  (Schichtenmodell, `src/inboxstride_auth/`, Rollen-/Kundenmodus, Demo Deny-by-Default,
  Bewertungsvertrag v5 / aktive `prompt-baseline-8.9.json`, vier aktive Server-Container
  inkl. `kunde` im Serverhandbuch und Dropbox-Backup).

## 8.9.6 – Auslieferung 8.9.5 auf Produktion, Demo und kunde

- Produktion, Demo und `kunde` laufen seit 28.11.2026 mit `mailhelp-production:8.9.5-c0635c4` (Offline-`--check` bestanden, Sicherungen `upgrade-8.9.5-20261128T100804Z` und `kunde-upgrade-8.9.5-20261128T100852Z`, Rückkehr auf `8.8.7-9d00f43`). Keine Host-Updates ausstehend; ungenutzter Docker-Build-Cache entfernt (1,49 GB).
- Rauchtests bestanden; Produktion bestätigt LLM, Telegram, Todoist und IServ. Google lehnt weiter die Erneuerung des Kalenderzugangs ab.
- Bugfix: README und CHANGELOG verlinkten seit 8.9.3 die noch unversionierte `docs/Planung-9.0.md`; in einem sauberen Checkout schlug `tests/release/test_documentation_links.py` fehl. Der Verweis entfällt im README und steht im CHANGELOG nur noch als Pfadangabe.
- Hinweis: Die Produktion nutzt eigene `runtime/prompts.yaml` und `decisions_prompts.yaml`; die Promptregeln von 8.9.5 wirken dort erst nach bewusstem Ersetzen. Nachweis in `docs/Betrieb.md` (DE/EN), Serverhandbuch, `ops/server/`, Release 8.9.

## 8.9.5 – Promptregeln nach Vertrag v5 und Abnahme (Planung 8.9 AP4 und AP6)

- Promptregeln (`prompts.yaml`, `decisions_prompts.yaml` und Paketvorlagen): frühere Anwesenheit (Einlass, Check-in), eigene Belegungen ganztägig mit `user`, Kalenderbehandlung ohne zweite Aufgabe (die widersprüchliche Regel über administrative Folgeaufgaben entfällt), Teilnahme an Gruppen und Listen, Namen in Einsatzplänen, Relevanz von Änderungen und Absagen eigener Termine (auch Jev-Präzisierung), Wiederholungen, Bezugsdatum bei Änderung am selben Tag, Wochentag im Datumsfeld, „online“ ist kein Ort, zusammenhängender Beleg, Antwortbedarf nur bei belegtem Mailkanal, Fremdberichte und versandte Bitten ohne Aktion. Beispiele sind neutral formuliert und stammen nicht aus dem Bewertungskorpus.
- Bugfix: „14.05.2027, Abreise 17.05.2027“ und „Anreise …, Abreise …“ wurden nicht als Zeitraum erkannt (Nachher-Lauf vom 28.11.2026, K11); Regressionstest `tests/unit/test_stay_ranges.py`.
- Abnahme (AP6) auf Korpus v5 nach Vertrag 5 mit `deepseek/deepseek-v4.1-flash` und Jev: Vorher-Lauf mit den bisherigen Prompts 19/0/4 Aufgaben (erkannt/übersehen/Fehlalarme), 50/1/2 Termine, 54 Feldfehler, 2 Ende-zu-Ende-Verluste; unabhängiger Nachher-Lauf 20/0/0 und 51/0/2, 0 Feldfehler, 0 Reviews, 0 Verluste, 0 Ausfälle – Gate bestanden. Aktive Baseline `quality-reports/prompt-baseline-8.9.json` über `quality-reports/active-baseline.json`. Verbrauch 1.085 von 1.200 freigegebenen Aufrufen, 0,74 USD. Offen ausgewiesen: Zusatzthemen in sechs Fällen und zwei Zusammenfassungen.
- Übernommen aus der Vorarbeit vom 26.11.2026: Promptentwurf, angepasste Vertragstests (`test_perspective`, `test_reply_needed`), Prüfkorpora und -tests für Ankunftszeiten und Verfeinerung sowie die Entwurfsberichte als historische Nachweise nach Vertrag 4.

## 8.9.4 – Latenzphasen und Berichtsimport (Planung 8.9 AP5)

- AP5: Der Latenztest der Sofortsuche weist Wartezeit, Anfrage und Darstellung (Resource Timing) sowie die Python-Wanduhr aus; die Grenze bleibt 95 von 100 in 300 ms ab dem Eingabeereignis (Entscheidung des Betreibers vom 28.11.2026). Die JavaScript-Abdeckung ist seit 8.7.11 vollständig.
- Bugfix: Der Qualitätsbericht wertete „meinem Büro“ gegen „Büro von Jonas Weber“ als falschen Ort (Vorher-Messung vom 28.11.2026, Fall 08). Ortsangaben werden ohne Artikel, Präpositionen und Possessivpronomen verglichen; „Raum 12“ bleibt verschieden von „Raum 14“.
- Neu: `mailhelp-quality-report` liest einen Bericht von `mailhelp-evaluate` direkt (`answers_from_run`).
- Regressionstests: `tests/evaluation/test_quality_report_runs.py`.

## 8.9.3 – Wochentag der Quelle bleibt erhalten (Planung 8.9 AP3)

- Bugfix (Auditfall 45): Stand in der Mail „Dienstag, den 19.11.2026“ (ein Donnerstag) und lieferte die Extraktion nur „19.11.2026“ mit `certain`, fragte Mailhelp nur nach der Endzeit und übernahm den 19.11. als bekanntes Datum. Jetzt prüft die Anwendung den Wochentag selbst an der aktuellen Quellenstelle (Mailtext ohne Zitat und Anhänge) und fragt zuerst nach dem Datum; das gilt für einzelne Termine, Zeiträume und Aufgabenfristen. Zitate, Kopfzeilen und andere Tabellenzeilen erzeugen keinen Widerspruch.
- Bugfix: „Dienstag, den 19.11.2026“ im Datumsfeld war ein nicht unterstütztes Format; jetzt wird es wie „Dienstag, 19.11.2026“ geprüft.
- Bugfix: Eine Antwort, die nur eine Endzeit nennt, beantwortete die Wochentagsfrage; jetzt bleibt sie offen, bis ein Tag genannt ist. Quellenstelle, Rückfrage und bekannte Uhrzeit bleiben über Neustart und erneute Verarbeitung erhalten; eine Revision einer veralteten Version wird abgelehnt.
- Regressionstests: `tests/unit/test_source_weekday.py`. Keine Modellaufrufe; Prompts unverändert.

## 8.9.2 – Prüfer nach Bewertungsvertrag v5 (Planung 8.9 AP2)

- Bugfix (Audit vom 26.11.2026): Der Qualitätsbericht zählte einen anders formulierten, belegten Titel derselben Handlung als übersehen und als Fehlalarm, ignorierte vorab erlaubte leere Alternativen, ließ „Rechnung prüfen“ als „Rechnung bezahlen“ gelten und hing von der Ausgabereihenfolge ab. Neu: `llm/action_matching.py` mit Verbgruppen, Vereinheitlichung des Gegenstands, Aliasen, verifiziertem Quellenbeleg und reihenfolgeunabhängiger bester Zuordnung; mehrdeutige Paare werden zum Review.
- Bugfix: Das Gate prüfte die Fakten erkannter Aktionen nicht. Jetzt werden Klassifikation, Zuständigkeit, Sicherheit, Frist, Beginn/Ende/Tagesbereich, Zeitart, Zeitzone, Ort, Link, Bezugsdatum und Beleg geprüft; Feldfehler, offene Reviews und Ende-zu-Ende-Verluste (`irrelevant` beendet wie im Produktivpfad die Verarbeitung) sperren die Freigabe. Grenzen unverändert.
- Bugfix: `mailhelp-evaluate` ignorierte in den Extraktionsstufen die Handlung, verlangte exakt gleiche Themenmengen und machte Monate und Uhrzeiten der Zusammenfassung zu einem `<ohne Datum>`. Für einen v5-Korpus gelten jetzt Themenvertrag, Bestandteile der Zeitangaben (jede zusätzliche muss in der Quelle stehen) und Aktionsidentität; `end_to_end_lost` nennt verlorene Fälle.
- Bugfix: Neue Fingerprints in `quality-reports/prompt-baseline.json` genügten, um geänderte Prompts freizugeben. Die Datei ist eingefroren; eine neue Prompt-Baseline wird nur als `model_approved_baseline` über `quality-reports/active-baseline.json` aktiv, wenn die gespeicherten Modellberichte das Gate offline erneut bestehen, der Lauf dieselben Prompts nutzte und eine Freigabe benannt ist.
- Regressionstests: `tests/evaluation/test_action_identity.py`, `test_evaluation_contract_v5.py`, `test_prompt_baselines.py`, `test_action_matching.py` (vor dem Fix 23 von 24 Fällen des Prüfers rot). Keine Modellaufrufe; Prompts unverändert.

## 8.9.1 – Bewertungsvertrag v5 und Korpus v5 (Planung 8.9 AP1)

- Neu: `docs/Bewertungsvertrag-v5.md` legt vor jedem Modelllauf fest, wann eine Antwort richtig ist: sechs Fachregeln (Kalenderbehandlung ohne zweite Aufgabe, Teilnahme, mehrere Themen, Zeitangaben in der Zusammenfassung, Antwortbedarf nur bei belegtem Mailkanal, Ankunft und Belegung), getrennte Bewertung von Identität, Fakten und Formulierung, Reviews bei mehrdeutiger Zuordnung und die Ende-zu-Ende-Wirkung eines Relevanzstopps.
- Neu: eingefrorener Korpus `tests/fixtures/mail_corpus_v5/` mit den 46 v4-Fällen (unveränderte Mails; jede geänderte Sollangabe mit Regel und Begründung unter `migration`), Themenverträgen, Aliasen der neun im Audit geprüften Titelpaare (Diagnosefälle) und 22 neuen Kontrollfällen. `quality-reports/baseline-8.9.json` friert Prüfsumme, unveränderte Grenzen und zehn kritische Keine-Aktion-Fälle ein. Korpus v4 und `baseline-5.1.json` bleiben unverändert.
- Übernommen: Planung 8.9 und die Prüfberichte vom 26.11.2026 (Audit, Restprüfungen, Promptverfeinerung, Ankunftszeiten) als Grundlage. Prompts, Modelle und Prüfer sind unverändert; keine Modellaufrufe.

## 8.8.8 – Auslieferung 8.8.7 auf Produktion, Demo und kunde

- Produktion, Demo und `kunde` laufen seit 28.11.2026 mit `mailhelp-production:8.8.7-9d00f43` (Offline-`--check` bestanden, Sicherungen `upgrade-8.8.7-20261128T055331Z` und `kunde-upgrade-8.8.7-20261128T055414Z`, Rückkehr auf `8.5.4-1ea1c98` bzw. `8.7.15-e63cb15`). Host-Update: `libsqlite3-0` eingespielt, kein Neustart nötig, nginx-Binary geprüft.
- Rauchtests der Demo über eine neue Besuchersitzung: Kundenseiten 200 ohne Betreiberangaben, Betreiberseiten und Hilfe 403. Nachweis in `docs/Betrieb.md` (DE/EN); Serverhandbuch, `ops/server/` und Release 8.8 nennen den neuen Istzustand.
- Befund unabhängig vom Update: Google lehnt seit 25.11.2026 die Erneuerung des produktiven Kalenderzugangs ab (HTTP 400); der Betreiber muss Google neu verbinden.

## 8.8.7 – Abschluss Planung 8.8 (AP8)

- Hilfe: „Weitere Ziele“, „Wenn etwas nicht klappt“ und „CalDAV und Apple Erinnerungen“ verwiesen Kunden nur auf **Zugriffe prüfen** (`/diagnose`, für Kunden gesperrt) bzw. auf das Hinterlegen von Zugangsdaten. Sie nennen jetzt in Deutsch und Englisch den Kundenweg **Eigene Verbindungen prüfen** und dass der Betreiber die Zugangsdaten hinterlegt.
- Plan 8.8 abgeschlossen: Abnahmeszenarien 1–12 automatisiert (Zuordnung in `docs/Release-8.8.md`), Vollprüfung und Browsersuite grün. Keine Auslieferung; `kunde` läuft mit 8.7.15, Produktion und Demo mit 8.5.4.

## 8.8.6 – Beispiel-Verbrauch in der Demo und Kunden-Crawler (Planung 8.8 AP5 und AP7)

- Bugfix: `/verbrauch` meldete in der Demo „Die Verbrauchserfassung ist für diese Instanz noch nicht eingerichtet.“ Jetzt zeigt die Seite einen festen Beispielsatz (`SAMPLE_USAGE`) in Punkten mit demselben Aufbau wie die echte Seite: Gesamtwert, nach Verarbeitungsschritt und nach Tag, deutlich als Beispiel markiert. Kein Ledger, keine Preise oder Wechselkurse; Deutsch und Englisch zeigen dieselben Werte.
- Entscheidung: Themen bleiben in der Demo eine Infokarte (403 statt bisher 503). Die Demo hat keine eigenen Themendateien, und die mitgelieferten Standardthemen gibt es nur auf Deutsch.
- Bugfix: Kundensitzungen erreichten `/hilfe/google-playground`, die Betreiberanleitung für eigene Google-Clientdaten mit `.env`-Einträgen; die Zielprofilseite verlinkte sie. Die Seite ist keine Kundenroute mehr, der Link entfällt für Kunden.
- AP7: `tests/web/test_customer_crawl.py` läuft in Deutsch und Englisch über alle von einer Kundensitzung erreichbaren Seiten (mit den Verbindungsabläufen und dem Lernlauf wie im Betrieb): kein Link auf 403/404, jedes Formular auf eine Kundenroute, keine Preise, Wechselkurse, `.env`-Hinweise oder Schlüsselnamen. Für die Demo prüft das `test_demo_customer_view.py` (8.8.5).
- Tests: `test_acceptance_9_the_demo_usage_is_a_fixed_example_in_points` (scheitert mit 8.8.5); der Kunden-Crawler fand die Google-Anleitung.

## 8.8.5 – Demo mit Kundenoberfläche und Deny-by-Default (Planung 8.8 AP5/AP6)

- Die Demo-Anmeldung läuft im Kundenmodus (Instanz `demo`): Besucher haben die Rolle `customer`, sehen die Kundennavigation und die Kundenübersicht der Einstellungen. Sitzungen einer früheren Demo ohne Rolle enden beim ersten Start einmalig.
- Deny-by-Default: `demo_may` lässt nur Kundenrouten (`CUSTOMER_ROUTES`) zu und nimmt davon Konten- und OAuth-Abläufe, alle Einstellungsunterseiten, Benachrichtigungen, Geräte, Hilfe, Berichte, Themen, Absenderregeln, Entwürfe, Nachanalyse und Lernläufe aus. Alles andere, auch `/status`, `/abgleich`, `/auswertung` und `POST /einstellungen/speichern` (bisher 503), antwortet mit 403 „In der Demo nicht verfügbar“. Die Demo ist damit immer eine Teilmenge des Kundenmodus; neue Routen sind in der Demo gesperrt, bis sie ausdrücklich freigegeben werden.
- Links: Jede Demo-Seite und die 403-Seite laufen durch `filter_links(…, demo_may_link)`; die Einstellungsübersicht zeigt nicht angebotene Bereiche als Infokarten („In deiner eigenen Mailhelp-Instanz verfügbar – in der Demo deaktiviert.“); der Hilfe-Chat erscheint in der Demo nicht mehr (seine Formulare führten auf das gesperrte `/hilfe`).
- Tests: `tests/web/test_demo_customer_view.py` (Kundenrahmen, Infokarten DE/EN, Link- und Formular-Crawler DE/EN, Teilmenge, Sitzungen ohne Rolle; scheitern mit 8.8.4); `test_demo_site` prüft die neuen Sperren; Demo-Helfer nach `tests/fakes/demo_web.py`.
- Offen in AP5: deterministischer Beispiel-Verbrauch unter `/verbrauch` und eine schreibfreie Themenansicht in der Demo.

## 8.8.4 – Eigene Verbindungen prüfen (Planung 8.8 AP4)

- Neu: `POST /einstellungen/verbindungen/pruefen` (Kundenroute) mit Knopf **Eigene Verbindungen prüfen** auf `/einstellungen/postfaecher` und `/einstellungen/zielprofile`. Ein Durchlauf prüft lesend nur die eigenen Verbindungen (`imap`, `calendar`, `todoist`, `calendar:<n>`, `tasks:<n>`), nie KI, Telegram, Push, IServ oder Dateisystem. Jede Prüfung hat ihr Zeitlimit, der Durchlauf zusätzlich 30 Sekunden insgesamt; es läuft immer nur ein Durchlauf, und dieselbe Sitzung wartet danach 15 Sekunden (sonst 429 mit `Retry-After`).
- Ergebnisse erscheinen nur als Zustand und nächster Schritt: erreichbar, Anmeldung erneuern, vorübergehend nicht erreichbar, Einstellung prüfen, nicht eingerichtet (`web/own_checks.py`).
- Bugfix: Die Prüfknöpfe eines Postfachentwurfs (8.7.15) zeigten Kunden die Diagnose-Hinweise, etwa „Zugangsdaten oder App-Passwort in .env … prüfen“. Sie zeigen jetzt dieselben Kundenzustände; die technischen Hinweise bleiben auf `/diagnose`.
- Demo: `/einstellungen/allgemein` und `/einstellungen/verbindungen/*` stehen in der Sperrliste (bis zur Umstellung auf Deny-by-Default in AP5).
- Tests: `tests/web/test_own_checks.py` (Regressionstest scheitert mit 8.8.3).

## 8.8.3 – Hinweisbanner und Neustart für Kunden (Planung 8.8 AP3)

- Neu: allgemeiner Banner-Baustein `web/banners.py` (`SystemBanner`, `PAGE_BANNERS`), den der Sitzungswächter je Anfrage befüllt; `layout()` zeigt die Banner am Anfang von `main`. Links laufen durch denselben Filter wie alle anderen, Kunden sehen also nie einen Betreiberlink.
- Erster Anwendungsfall: Weicht `config.yaml` vom laufenden Stand ab, steht auf jeder Seite „Gespeicherte Änderungen werden erst nach einem Neustart aktiv.“ mit **Mailhelp neu starten**. Sofort wirksame Werte lösen keinen Hinweis aus, Abweichungen schon beim Start (z. B. durch Startparameter) ebenfalls nicht. Nach dem Neustart verschwindet der Hinweis. `ConfigurationService.restart_pending` merkt sich das Ergebnis, solange sich Datei und laufender Stand nicht ändern.
- `/einstellungen/neustarten` ist eine Kundenroute; der Lifecycle erlaubt einen Neustart jeder gültigen Sitzung (`authorize_restart`) und prüft die Sitzung erneut, wenn er ausgeführt wird. `/einstellungen/beenden` bleibt dem Betreiber vorbehalten.
- Tests: `tests/web/test_restart_banner.py`; `test_customer_mode` führt den Neustart nicht mehr unter den Betreiberseiten.

## 8.8.2 – Eigene Werte unter `/einstellungen/allgemein` (Planung 8.8 AP2)

- Bugfix: Sprache, Zeitzone, persönliche Angaben, Termindauern, Kalendererinnerung von Profil 1, Entwürfe und Briefings waren Kundenfelder. Ihr einziges Formular schickte aber an die Betreiberroute `/einstellungen/speichern` (403), Kunden konnten sie also nicht ändern. Neu: `GET/POST /einstellungen/allgemein` als erster Bereich der Kundenübersicht, mit demselben Prüf- und Bestätigungsablauf wie die Abschnittsformulare (CSRF, Dateistand, Idempotenzschlüssel, Sprach-Cookie).
- Die Seite nimmt nur ihre eigenen Felder an (`GENERAL_FIELDS`); jedes andere Feld, ein Zurücksetzen fremder Felder und Einzelfeldformulare werden mit 403 abgelehnt, bevor ein Befehl entsteht. Der Befehl wird vor dem Schreiben erneut gegen die Kundenfelder geprüft.
- Hilfe: neuer Kundenabschnitt „Eigene Werte in einer Kundeninstanz“ (DE/EN).
- Tests: `tests/web/test_customer_general.py` (scheitern mit 8.8.1).

## 8.8.1 – Gehostete Anmeldung im Kundenmodus (Planung 8.8 AP1)

- Kundensitzungen erreichen die gehosteten Anmelde- und Auswahlschritte: `/google/verbinden`, `/google/kalender(/wechseln)`, `/google/trennen`, `/microsoft|notion/verbinden|ziele|trennen`, `/postfach/oauth(/ordner|/trennen)`, `POST /einrichtung/postfach/abschluss` und `/auth/status/<64 Hex>`. Bis 8.7.16 antworteten sie mit 403. Sitzung, CSRF, Entwurfsversion und Idempotenz prüfen weiterhin die Handler.
- Nach Übernehmen, Kalenderwechsel oder Trennen kommen Kunden auf `/einstellungen/zielprofile` statt auf die Betreiberseite `/einrichtung`; dort übernehmen sie den Entwurf. Für Betreiber und im Selbstbetrieb bleibt der Weg unverändert.
- Sicherheitsfix: Eine Postfachaktivierung (Anmeldung über Inboxstride oder Passwort) nutzte eine Kopie des Konfigurationsdienstes ohne die Feldgrenzen für Kunden. Kunden konnten dadurch Betreiberfelder eines Postfachs ändern (etwa `own_addresses`). Die Kopie übernimmt jetzt die Grenzen, und die Rechteprüfung läuft, bevor `.env` geschrieben wird. Neu für Kunden änderbar sind nur `auth_method` und `oauth_connection` (Verbindungsverweis, kein Token).
- Tests: `tests/web/test_customer_oauth.py` (Regressionstests scheitern mit 8.7.16), darunter ein Konsistenztest für alle registrierten Anmelderouten.

## 8.7.16 – Auslieferung von 8.7.15 auf `kunde`

- `kunde` läuft seit 27.11.2026 mit `mailhelp-production:8.7.15-e63cb15` (Sicherung, Vorzustand `compose.yaml.before-8.7.15`, Rückkehr auf `8.7.9-d15df13`). Host-Update mit 15 Paketen, kein Neustart nötig. Produktion, Demo und Auth unverändert. Nachweis in `docs/Betrieb.md`.
- Keine Codeänderung.

## 8.7.15 – Abnahme 3: Kunden übernehmen eigene Postfachentwürfe (Abschluss 8.7)

- Bugfix: Eine Kundensitzung konnte Postfach-, Benachrichtigungs- und Zielentwürfe speichern, aber nie übernehmen. Die Vorschau schickte die Übernahme an die Betreiberroute `/einrichtung/uebernehmen` (403), jede `imap.`-Änderung verlangte eine Diagnose auf `/diagnose` (für Kunden gesperrt), und die Rechteprüfung lehnte die ganze Postfachliste ab. Neu: `POST /einstellungen/postfaecher/uebernehmen` mit demselben bestätigten, versionierten und idempotenten Ablauf.
- Die Postfachliste zählt nach den tatsächlich geänderten Feldern. Kunden ändern nur Kundenfelder und dürfen eigene Postfächer hinzufügen oder entfernen; ein Entwurf mit Betreiberfeldern bleibt für sie gesperrt.
- Eine Diagnose verlangen nur Verbindungsfelder; Bezeichnung und Postfachregeln (Signatur, Ruhezeiten, Kategorien, Aufbewahrung) nicht. Fehlende Prüfungen eigener Verbindungen startet die Vorschau selbst (`/einstellungen/postfaecher/pruefen`; nur lesend, kein LLM-Test).
- Plan 8.7 abgeschlossen: Abnahme 3 automatisiert bestanden. Ersteinrichtung, Abnahme vor Ort und echter Lernlauf auf `kunde` entfallen auf Entscheidung des Betreibers vom 27.11.2026. Keine Kundenfreischaltung, keine Serveränderung.
- Tests: `tests/web/test_customer_acceptance_3.py` (Regressionstest schlägt mit 8.7.14 fehl).

## 8.7.14 – Lastgrenze auf GitHub-Runnern (Querschnitt 8.7)

- Der Lasttest `test_load_store_lock` hat auf Wunsch des Betreibers eine eigene Grenze, die nur bei `GITHUB_ACTIONS=true` gilt: Median unter 1000 ms, höchstens 2000 ms. Gemessen wurden dort für jede Annahme 323–353 ms, ohne auf die Sperre zu warten. Lokal und auf jedem anderen Rechner bleibt sie bei Median unter 100 ms und höchstens 300 ms. Beide Grenzen liegen weit unter der Sperrdauer von 5000 ms. Damit fällt jede Annahme, die auf die Speichersperre wartet, weiterhin auf.
- Test `test_the_accept_budget_is_strict_locally_and_looser_only_on_hosted_runners` prüft, wann welche Grenze gilt. `CI=true` allein lockert sie nicht.

## 8.7.13 – Hängende Linux-Browsersuite (Querschnitt 8.7)

Der CI-Job `ui-tests` lief seit 8.7.12 bis zur Abbruchgrenze von sechs Stunden; in WSL hing die Suite gelegentlich bei 98 %.

- Bugfix Browsertests: Das Aufräumen eines Tests holte die JavaScript-Abdeckung über eine DevTools-Abfrage ohne Zeitlimit. Blieb eine Navigation hinter dem Service Worker stehen, antwortete der Renderer nicht mehr, und aus einem Fehlschlag nach 30 s wurde ein Hänger ohne Ende. `Page.settle` sammelt nur noch von einer Seite, die binnen 5 s antwortet; nach einem Fehlschlag zählt die Abdeckung ohnehin nicht.
- Bugfix Browsertests: `wait_for_function` zählt ein zurückgegebenes Promise als erfüllt, auch wenn es `false` ergibt. Fünf asynchrone Wartebedingungen warteten deshalb nicht: Ein Neuladen überholte das Schließen des Hilfefensters, und test78 ging offline, während der neue Service Worker noch aktiviert wurde. Neuer Helfer `wait_until`; eine Quelltextprüfung verhindert neue Fälle.
- test78 prüft die Offline-Sprache je Sprache in einem frischen Browserkontext. Den laufenden Worker im selben Kontext zu ersetzen (Browsermechanismus, kein Mailhelp-Code) blockierte Chrome unter Playwright gelegentlich; der neue Worker wartete auf den Debugger.
- Der Hilfefenster-Test mit gesperrtem Speicher wartet auf die Navigation der Suche; vorher prüfte er oft noch die alte Seite.
- CI: Der Browserschritt endet nach höchstens 45 Minuten (normal etwa 21), die Annotationen nennen danach die fehlgeschlagenen Tests.
- Regressionstests `ui_tests/test_ui_harness_bounds.py` und `tests/release/test_ci_workflows.py`. Offen: `test_load_store_lock` überschreitet auf dem GitHub-Windows-Runner seine Grenze (bis 353 ms); die Grenze bleibt bis zu einer Entscheidung des Betreibers unverändert.

## 8.7.12 – CI auf Linux (Querschnitt 8.7)

Die öffentlichen CI-Annotationen aus 8.7.11 zeigten erstmals, woran CI seit Wochen scheiterte.

- Bugfix: Die Cache-Schlüssel (`?v=…`) und die Service-Worker-Version hashen die ausgelieferten Bytes. Windows-Checkouts wandelten Stylesheet und Skripte in CRLF um, deshalb passten die unter Windows eingefrorenen Seiten auf Ubuntu nie (`app.css?v=78f1…` gegen `5a32…`), und das Docker-Image meldete andere Schlüssel als eine lokale Windows-Installation. `.gitattributes` legt LF für `src/mailhelp/web/static` fest; die Golden-Seiten enthalten nur neue Schlüssel. Regressionstest `tests/release/test_asset_line_endings.py`.
- Bugfix Browsertests: Kontexte ohne Sprachangabe übernahmen die Sprache des Rechners; auf Ubuntu kamen die Seiten englisch, und zehn Tests warteten vergeblich auf „Code per Telegram senden“. Jeder Kontext ist jetzt deutsch mit Zeitzone Berlin, sofern ein Test nichts anderes angibt.
- Bugfix: Links in Tabellenzellen (Betreff im Tätigkeitsbericht, Mail in der Stufenansicht) hatten keine eigene Mindesthöhe; ihre Tippfläche hing vom Zeilenumbruch der Schrift ab (43 px unter Linux). Neue Klasse `cell-link` mit mindestens 44 px.
- Bugfix Ersteinrichtung: `setup.js` setzte die Browser-Zeitzone auch dann ein, wenn schon etwas eingegeben war, bevor das verzögert geladene Skript lief; eine solche Eingabe bleibt jetzt stehen.
- CI-Browsersuite mit Roboto als Standardschrift wie auf Android (vorher das deutlich breitere DejaVu Sans); WebKit-Kontexte von Demo und Notion mit ausdrücklicher Sprache; die Umbruchprüfung der Breitbildseiten übergeht reine Screenreader-Beschriftungen (`.visually-hidden`).
- Abdeckung unter Linux: Der Zweig ohne `chmod` im Geheimnisspeicher (`inboxstride_auth`) wurde unter Linux nie durchlaufen (99 % Branch-Abdeckung); ein Test erzwingt ihn jetzt auf jeder Plattform.
- Der Lasttest `test_load_store_lock` läuft wie die übrigen Latenztests getrennt nach dem parallelen Lauf (auf dem Windows-Runner bis 410 ms bei acht Prozessen auf vier Kernen).
- CI-Annotationen nennen zusätzlich die Datei mit fehlender Zeile oder fehlendem Zweig.

## 8.7.11 – Prüfstabilität (Querschnitt 8.7)

- Bugfix: Unter Windows scheiterten der Demo-Start (Besucherbereich, Antwort 503), der Demo-Export (`devtools.demo.dataset`) und das Speichern von Zustandsdateien und Prüfberichten (`JsonStore.save`, `atomic_replace`, `write_report`; beobachtet bei `briefing_state.json` und als leeres Abrufergebnis im e2e-Lauf, weil der Abruf den Fehler abfing), wenn ein Virenscanner, der Indexer oder ein Leser die frische Datei bzw. das Ziel kurz offen hielt (`[WinError 5] Zugriff verweigert`). Alle setzen die Datei oder das Verzeichnis jetzt über `replace_path` mit bis zu acht Versuchen (zusammen etwa 1,3 s Pause) ein, danach mit der ursprünglichen Fehlermeldung. Regressionstests.
- Browsertest Live-Suche: Die Antwortzeit wird im Browser vom Eingabeereignis bis zu den angezeigten Treffern gemessen statt in Python mit den Rundläufen von Playwright; die Grenze bleibt 300 ms für 95 von 100 Suchen.
- Browser-Abdeckung `settings.js` wieder vollständig: Die wirkungslose Sonderbehandlung versteckter Felder in der
  Änderungszählung entfällt (ein verstecktes Feld weicht nie von seinem Ausgangswert ab), und der Test der
  Speicherleiste prüft auch die Rückkehr auf 0 Änderungen.
- CI: Vollprüfung und Browsersuite schreiben ihre Ausgabe mit; fehlgeschlagene Tests und die Abdeckung erscheinen als Annotationen, die ohne GitHub-Anmeldung lesbar sind (die Job-Logs sind es nicht).
- Der Rest von AP6 (Ersteinrichtung von `kunde`, Abnahme 3, Lernlauf mit Kostenabgleich) ist auf Wunsch des Betreibers zurückgestellt.

## 8.7.10 – `kunde` auf 8.7.9, Abnahme 15/17/19/20 (AP6, automatisierter Teil)

- Betrieb: `kunde` am 26.11.2026 auf 8.7.9 aktualisiert; `--check-instance` am Server meldet nur noch Ersteinrichtung und Betreiberzugang als offen; Trennung von Produktion und Demo geprüft.
- Abnahmetests: Beträge in Mails bleiben sichtbar (15), Verbrauch hängt nicht an Logs (17), Rollen und Verbrauch überstehen einen Neustart (19), hoher Verbrauch sperrt nichts und fordert keine Zahlung (20).
- Checkliste für Abnahme 3 und den Lernlauf mit Kostenabgleich nach der Ersteinrichtung (Betrieb).

## 8.7.9 – Einrichtungsprüfung und Trennung der Instanzen (AP5)

- Neu: `mailhelp --check-instance` meldet am Host, auch vor der Ersteinrichtung, Kundenmodus, Bewertungsstand, Preisannahme für Lernläufe, Ersteinrichtung und Betreiberzugang mit OK/FEHLT und nächstem Schritt; liest nur und gibt keine Geheimnisse aus.
- Tests mit zwei getrennten Instanzen: vertauschte Cookies, fremde Kopplungscodes und Referenzen wirken nur in der eigenen Instanz.

## 8.7.8 – Hilfe und Suche nach Rolle (AP4c)

- Kundensitzungen sehen im Hilfeindex und auf den Abschnittsseiten nur ausdrücklich freigegebene Abschnitte (`helpdocs/roles.py`); andere, auch künftige, antworten mit 404.
- Der Hilfschat zieht für Kunden nur freigegebene Abschnitte heran (Rolle beim Ausführen geprüft) und nennt ihnen keine Einstellungsbereiche.
- „Lernen in einer Kundeninstanz“ und die Lernübersicht sprechen nicht mehr von Preisen und Kosten.
- Tests prüfen jeden freigegebenen Abschnitt in Deutsch und Englisch auf Geld-, Server-, Prompt- und Hostbefehlsbegriffe. Nicht ausgeliefert.

## 8.7.7 – Kostenhinweise in Punkten, Berichte und Notion für Kunden (AP4b)

- Tätigkeitsberichte sind für Kundensitzungen freigegeben. Kunden sehen die gemessene Schätzung in Punkten statt in USD bzw. Strom-EUR und starten mit „Bericht starten (verbraucht Punkte)“; ohne Messwerte oder Bewertung nennt die Seite das statt einer Zahl.
- Die Nachanalyse nennt Kunden KI-Aufrufe, die Punkte verbrauchen, und verweist auf „Verbrauch“ statt auf die Auswertung.
- Betreiberentscheidung 26.11.2026: Kunden dürfen „Datenquelle wählen“ und „Eigenschaften zuordnen“ für Notion aufrufen; danach geht es zu „Zielprofile“.
- „Verbrauch“ fasst beide Berichtsschritte als „Tätigkeitsberichte“ zusammen.
- Neue Prüfung: keine Geldbegriffe auf den erreichbaren Kundenseiten (außer der Produktdokumentation, AP4c). Nicht ausgeliefert.

## 8.7.6 – Navigation und Links nach Rolle (AP4a)

- Kundensitzungen sehen in der Navigation nur für sie erlaubte Seiten und zusätzlich „Verbrauch“; Status, Auswertung, Berichte und Vorschlagsabgleich entfallen. Betreiber behalten die bisherige Navigation.
- Der Seitenrahmen entfernt für Kundensitzungen jeden Link auf einen für Kunden gesperrten Weg (z. B. Zugangsdaten, IServ-Konten, Diagnose, Einrichtung) samt verwaister Trenner.
- `/einstellungen` zeigt Kunden eine Übersicht ihrer eigenen Bereiche; Betreiberbereiche, Suche und Zugangsdaten bleiben gesperrt.
- Bugfix: Die Eingabetaste in einem Feld des Lernformulars löste „Ordner laden“ aus statt der Schätzung (Regressionstest).
- Neue Prüfung aller Links und Formulare der Kundenseiten (`tests/web/test_customer_links.py`). Nicht ausgeliefert.

## 8.7.5 – Kundeninstanz `kunde` auf 8.7.4, Preisrahmen und Arbeitspakete (Betrieb)

- Preisrahmen für Lernläufe aus den LLM-Logs der Produktion (13.–25.11.2026) berechnet: `deepseek/deepseek-v4.1-flash` kostet höchstens 0,30 (Eingabe) bzw. 1,20 USD (Ausgabe) je Million Tokens, im Mittel 0,30. Für `kunde` gilt `learning_usd_per_million_tokens: "1.2"`, damit kein Lauf seine Punktegrenze überschreitet ([Planung](docs/Planung-8.7-Lernen.md) §4.5); `operator.example.yaml` nennt die Regel.
- `kunde` am 26.11.2026 auf `mailhelp-production:8.7.4-4e86ee4` aktualisiert (Hostpakete, Sicherung, Prüfungen, Rückkehr in [Betrieb](docs/Betrieb.md)); weiterhin im Ersteinrichtungsmodus. Produktion und Demo unverändert auf 8.5.4.
- Offene Punkte als Arbeitspakete AP4a–AP6 und Prüfstabilität geplant ([Planung](docs/Planung-8.7-Lernen.md) §8).

## 8.7.4 – Lernen in Punkten

- Umsetzung von [Lernen in Punkten](docs/Planung-8.7-Lernen.md) §4: Kunden wählen für „Aus dem Postfach lernen“ eine ganze Punktegrenze (1–10.000.000) als Ausführungsgrenze des Laufs. Der Server rechnet sie mit dem gültigen Bewertungsstand und der neuen Betreibereinstellung `learning_usd_per_million_tokens` (`operator.yaml`) in die USD-Grenze um (`usage/budget.py`, abgerundet, nie darüber). Ohne Preisannahme oder Bewertungsstand bietet die Kundenansicht keinen Lauf an.
- Kundenansicht ohne Geld-, Preis-, Token- und Modellangaben, auch nicht im versteckten Formularfeld: geschätzter Verbrauch und ungünstigster Fall, reservierte und tatsächlich verbrauchte Punkte (mit Zahl der noch nicht bewertbaren Aufrufe). Eingeschleuste Geldfelder oder eine zwischen Schätzung und Start geänderte Bewertung lehnen den Start vollständig ab.
- Punktegrenze und Bewertungsrevision liegen in `web-learning-points.json`; `web-learning.json` behält sein Format. Aufrufe eines Lernlaufs werden als `learning.<Schritt>` erfasst und unter „Verbrauch“ als „Aus dem Postfach lernen“ zusammengefasst; „Aus Entscheidungen lernen“ und „Hilfschat“ erscheinen mit eigenem Namen.
- Übernahme durch Kunden ändert in `config.yaml` nur Kundenfelder (sonst vollständige Ablehnung) und übernimmt die neuen Themen wie das Speichern unter „Themen“, ohne Link auf „Konfiguration neu laden“.
- `/lernen`, `/lernen/entscheidungen` und das Hilfschat-Formular sprechen für Kunden von Punkten statt Kosten; ein fehlender Schritt `decision_rule_learning` nennt Kunden gegenüber nicht `prompts.yaml`. Die Lernwege sind für Kundensitzungen freigegeben (`web/permissions.py`). Berichte bleiben gesperrt.
- Betreiber behalten das USD-Formular und sehen zusätzlich Punkte; selbst betriebene Instanzen sind unverändert. Noch nicht ausgeliefert; keine Kundenfreischaltung.

## 8.7.3 – Kundeninstanz `kunde` eingerichtet (Betrieb)

- Serverbestand 25.11.2026: eigener Container `mailhelp-kunde` mit Image `mailhelp-production:8.7.2-e00a136` unter `kunde.inboxstride.de` (nginx, Let's-Encrypt-Zertifikat, Erneuerung per Cron), Kundenmodus über schreibgeschützt eingebundene `operator.yaml`, Bewertungsstand 1 (1 USD je EUR, Aufschlag 900 %), Aufnahme in die tägliche Sicherung. Läuft im Ersteinrichtungsmodus; keine Kundenfreischaltung. Produktion und Demo unverändert auf 8.5.4.
- Vorlagen `ops/server/kunde.compose.example.yaml`, `ops/server/nginx-kunde.example.conf`, `ops/server/backup-config.example.yaml`; Serverhandbuch und Betrieb nachgeführt.

## 8.7.2 – Bugfix: Bewertungsstand vor der Ersteinrichtung; Plan „Lernen in Punkten“

- `mailhelp --set-valuation` brach ohne `config.yaml` mit einem Traceback ab. Gerade vor der Ersteinrichtung einer Kundeninstanz muss der Bewertungsstand aber schon bestehen (Planung 8.7 §5.2). Jetzt schreibt das Kommando dorthin, wo Ersteinrichtung und anschließender Dienst lesen (`data/production`). Regressionstest `test_regression_the_valuation_can_be_set_before_the_first_setup`.
- [Planung 8.7 – Lernen in Punkten und Kundeninstanz `kunde`](docs/Planung-8.7-Lernen.md): Umstellung der Lernfunktionen auf Punkte, Betreiberentscheidungen vom 25.11.2026 (eigener Container unter `kunde.inboxstride.de`, Kurs 1 USD je EUR, Aufschlag Faktor 10 = 900 %).
- Compose-Vorlage `ops/server/kunde.compose.example.yaml` für die Kundeninstanz (noch nicht als Serverbestand bestätigt).

## 8.7.1 – Kundenmodus und Verbrauch in Punkten: Grundlagen

Umsetzungsschritt nach [Planung 8.7](docs/Planung-8.7.md). Noch keine Kundenfreischaltung, siehe `docs/Release-8.7.md`.

- Verbrauch in Punkten (1 Punkt = 0,1 Cent): Jeder OpenRouter-Versuch, Wiederholungen und Fallbacks eingeschlossen, wird vor dem Senden mit seinem Bewertungsstand in `usage/attempts.jsonl` gebunden und genau einmal mit den gemeldeten Kosten abgeschlossen. Fehlende oder ungültige Kosten bleiben „noch nicht bewertbar“, nie kostenlos. Rechnung mit `Decimal`, Rundung nur in der Anzeige.
- `mailhelp --set-valuation USD_JE_EUR AUFSCHLAG_PROZENT`: neuer Bewertungsstand am Host nach Anzeige von Alt/Neu und Beispiel; ohne Bewertungsstand wird nichts erfasst.
- Seite „Verbrauch“ (`/verbrauch`): heute, laufender Monat, Zeitraum, nach Schritt und Tag, nur in Punkten.
- Kundenmodus über `operator.yaml` (Vorlage `operator.example.yaml`): Sitzungen tragen Rolle und Instanz. Nur `mailhelp --pair --operator` ergibt Betreiberrechte. Für Kunden gesperrt ist alles, was nicht ausdrücklich freigegeben ist. Einstellungsänderungen mit einem gesperrten Feld werden vollständig abgelehnt. Neustart, Beenden, Zugangsdaten und Neuladen prüfen beim Ausführen Betreiberrechte.
- Selbst betriebene Instanzen bleiben unverändert, auch im gespeicherten Sitzungsformat.

## 8.6.3 – Bugfix: Vollprüfung in GitHub Actions

- Ursache der seit dem 20.11.2026 scheiternden CI-Jobs `tests (ubuntu-latest)` und `tests (windows-latest)`, unter WSL-Ubuntu nachgestellt:
  - `landing/ASSETS.md` verlinkte eine lokale Datei unter `C:/Users/...`, die nur auf dem Entwicklungsrechner existiert. Der Linktest lehnt lokale absolute Pfade jetzt auf jeder Plattform ab. Regressionstest `test_regression_a_local_absolute_path_is_broken_even_where_it_exists`.
  - `tests/auth/test_auth_secret_store.py` legte die absichtlich ungültige Schlüsseldatei für andere lesbar an. Unter Linux wurde sie deshalb schon an der Rechteprüfung abgewiesen, die Inhaltsprüfung blieb ungetestet, und die Abdeckung fiel auf 99,99 %. Die Datei ist jetzt wie ein echter Schlüssel privat.
- Korrektur zu 8.6.2: Die neuen Pages-Actions beheben „No artifacts named github-pages were found“ nicht. Das Artefakt wird in jedem Lauf hochgeladen; dieselbe Konfiguration lief am 24.11. um 06:41 noch erfolgreich. Die Ursache liegt außerhalb des Repositorys. Abhilfe ist ein erneuter Lauf von „GitHub Pages“. Die aktuellen Action-Versionen bleiben.

## 8.6.2 – Bugfix: Veröffentlichung der Website auf GitHub Pages

- `pages.yml` verwendet `actions/configure-pages@v6`, `actions/upload-pages-artifact@v5` und `actions/deploy-pages@v5` (Node.js 24). Mit den Node.js-20-Versionen scheiterte „Publish website“ wiederholt mit „No artifacts named github-pages were found“. Regressionstest in `tests/release/test_ci_workflows.py`.

## 8.6.1 – Stabile Python-3.12-CI für Ubuntu 26.04

- Alle GitHub-Workflows (`CI`, `Mutation audit`, `Release`, `Weekly`) verwenden `python-version: '3.12'` statt der festen Patchversion `3.12.10`, für die es auf `ubuntu-latest` (Ubuntu 26.04) keinen Build gibt.
- `ui-screenshots` und `mutation-results` laden mit `if-no-files-found: ignore` hoch: Ein Abbruch im Setup erzeugt keine irreführende Folgemeldung mehr.
- `Dockerfile` und `ops/auth/Dockerfile` bauen auf `python:3.12.16-slim`.
- Regressionstest `tests/release/test_ci_workflows.py` prüft Python-Kanal, Artefakt-Uploads und das gemeinsame Basisimage.
- Betriebsnachweis: Produktion und Demo laufen 8.5.4 (Commit `1ea1c98`); die Schleife der aufgegebenen Mail ist beendet.

## 8.5.4 – Bugfix: aufgegebene Mail nach Konfigurationsänderung einmal neu versuchen

- Ursache der Schleife aus 8.5.3: Nach einer Konfigurationsänderung gibt die Wiederaufnahme eine aufgegebene Mail für einen neuen Versuch frei, der Orchestrator wies sie aber vorher als aufgegeben ab, ohne etwas zu speichern. So wurde sie bei jeder Wiederaufnahme erneut geholt (`resume_failed`). Jetzt erhält die geänderte Konfiguration genau einen neuen Versuch, dessen Ergebnis gespeichert wird; danach bleibt die Mail liegen. Regressionstest in `tests/services/test_orchestrator_flow.py`.
- Betriebsnachweis: Produktion und Demo laufen 8.5.3 (Commit `241e23e`).

## 8.5.3 – Bugfix: aufgegebene Mail nicht bei jedem Abruf neu holen

- Eine Mail, deren Verarbeitung aufgegeben wurde (nicht wiederholbarer Fehler wie `mime_limit_exceeded` oder fünf Fehlversuche), wird jetzt im IMAP-Checkpoint als erledigt vermerkt. Bisher wurde sie bei jedem Abruf erneut geholt und sofort wieder aufgegeben; auf dem Server waren es seit dem 21.11.2026 mehrere Tausend Durchläufe. „Erneut versuchen“ nimmt sie weiterhin über den gespeicherten Mailzustand auf. Fehler, die noch automatisch wiederholt werden, bleiben wie bisher außerhalb des Checkpoints. Regressionstest in `tests/services/test_mailbox_checkpoints.py`.

## 8.5.2 – Betriebsnachweis des Updates auf 8.5.1

- Produktion und Demo laufen 8.5.1 (Commit `6eefc1d`); Sicherung, Prüfungen und Rückkehr in `docs/Betrieb.md`, Serverhandbuch und Vorlagen unter `ops/server/` nachgeführt.

## 8.5.1 – Übersichtliche Einstellungen

- Einstellungen in sechs Bereichen nach Aufgaben: Allgemein, Benachrichtigungen, Antworten und Termine, KI und Auswertung, Daten und Datenschutz, Erweitert; frühere Adressen leiten weiter.
- Ein Formular je Abschnitt: mehrere Werte ändern, auf einer Prüfseite gemeinsam prüfen und mit einem Befehl übernehmen; ungültige Werte werden benannt, nichts wird teilweise gespeichert.
- Felder mit Wirkung, Standardkennzeichen, „Auf Standard zurücksetzen“ und technischen Details; Ja/Nein statt `true`/`false`; Zeitlimits als Tabelle unter „Erweitert“.
- Übersicht mit Handlungsbedarf zuerst; auf dem Smartphone eine Bereichsauswahl statt neun Knöpfen.
- Einrichtung und Benachrichtigungsprofil zeigen Kategorien, Kanäle, Anbieter und Zugangsdaten mit Namen statt Rohwerten.

## 8.4.3 – Abschluss 8.0 bis 8.4 und Planung 8.5

- Bugfix: Eine Übernahme mit geänderter Verbindung ohne aktuelle Verbindungsprüfung meldete nur „Bestätigung und Sitzung prüfen“ (so scheiterte die Pilotübernahme der zentralen Google-Verbindung). Die Prüfseite nennt das fehlende „Verbindungen prüfen“ jetzt vorab; eine abgelehnte Übernahme antwortet mit Grund und Knopf.
- Betriebsnachweis des Updates auf 8.4.2 (Betrieb, Serverhandbuch).
- Status der Planungen 8.0 bis 8.2 nachgeführt: umgesetzt, offen nur Betreiberschritte (Pilotübernahme, Anbieterregistrierungen).
- Neu: [Planung 8.5](docs/Planung-8.5.md) für übersichtliche Einstellungen.

## 8.4.2 – Bugfix: Smartphone-JPEGs im MPO-Format für die Bilderkennung akzeptieren

- Bugfix in `src/mailhelp/processing/vision.py`: `IMAGE_FORMATS` akzeptiert nun auch
  `MPO` (Multi-Picture Object, eine JPEG-Variante moderner iPhone-/Android-HDR-Fotos).
  Bisher verwarf `open_image()` solche JPEGs als `skipped_unreadable`, sodass Datum und
  Uhrzeit aus abfotografierten Terminen nicht per Bilderkennung gelesen wurden.
- Regressionstest `test_mpo_jpeg_from_smartphone_is_accepted_by_vision_pipeline` in
  `tests/services/test_vision.py` ergänzt.

## 8.4.1 – Automatische Erinnerungen für neue Kalendereinträge

- Zielprofile (`TargetSettings` / `TargetProfileSettings`) erhalten
  `calendar_reminder_enabled` (Standard `true`) und `calendar_reminder_minutes`
  (Standard `5`, Bereich `0`–`1440`, `0` = zum Beginn); bestehende Konfigurationen
  übernehmen beim Upgrade implizit `true` und `5`.
- Gemeinsame Hilfsfunktionen in `src/mailhelp/external/reminders.py` speisen Vorschau
  (Web und Telegram, DE/EN), Kalender-Write-Pfad und Nachleseprüfung aus derselben Quelle.
  Ganztägige Termine, Absagen, reine Videolink-Ergänzungen und übersprungene Dubletten
  erhalten keinen minutengenauen Alarm.
- Provider-Payloads und Nachleseprüfung für Google Kalender (`reminders.overrides`),
  Outlook / Microsoft 365 (`isReminderOn`, `reminderMinutesBeforeStart`) und CalDAV / iCloud
  (`VALARM` inkl. Update-Erhaltung fremder Eigenschaften) umgesetzt.
- Zweisprachige Einstellungen und Hilfetexte auf `/einstellungen` und
  `/einstellungen/zielprofile` sowie Aktualisierung von `config.example.yaml`,
  `docs/Web-Einstellungen.md` (DE/EN) und [Release 8.4](docs/Release-8.4.md).

## 8.3.3 – Serverdokumentation: verbindliche Host-Updates beim Deployment

- `docs/Serverhandbuch.md`, `docs/Betrieb.md` und `AGENTS.md` um die verbindliche Regel
  ergänzt, bei jedem Server-Deployment auch alle installierten Host-Programme und
  Systempakete zu aktualisieren (`apt-get update && apt-get upgrade -y`, `nginx`-Binary-
  und `/var/run/reboot-required`-Prüfung).
- Betriebsnachweise für das Produktiv-/Demo-Deployment `8.3.2-86dcfc5` sowie das
  Host-Paketupdate inkl. kontrolliertem Neustart auf Kernel `7.0.0-44-generic` ergänzt.

## 8.3.2 – Konfigurierte Sprache hat Vorrang vor Browser-Accept-Language

- In konfigurierten Mailhelp-Instanzen (`create_web()`) hat die in `config.yaml` eingestellte
  Sprache (`language`) nun Vorrang vor dem `Accept-Language`-Header des Browsers; nur eine
  ausdrückliche Wahl über den Sprachumschalter (`mailhelp_lang`-Cookie) überschreibt sie.
  In der öffentlichen Demo bleibt `Accept-Language` für Besucher ohne Cookie weiterhin aktiv.
- Beim Speichern der Einstellung `language` in den Web-Einstellungen wird gleichzeitig das
  `mailhelp_lang`-Cookie im Browser auf die gewählte Sprache gesetzt, damit ein älteres Cookie
  die neue Auswahl nicht überdeckt.
- Regressionstest in `tests/web/test_i18n_83_regressions.py` ergänzt.

## 8.3.1 – Vollständige Bereinigung der Sprachausgabe (DE/EN)

- Seitentitel (`Sign in`, `Initial setup`, `Help`, `Web password`), Web-Passwort-Seite,
  Login-Fehlerseiten, Einrichtungs-Änderungsliste, Zugangsdaten-Gruppen/Labels,
  Status-Dienstnamen (`Google Calendar`, `IMAP mailbox`, `Jev (relevance)`),
  Vorschlagsabgleich (`Source email`), Konsistenzhinweise (`Review hints` samt Belegen),
  Entscheidungsmodell-Begründungen (`Decision model: …`) und Auswertungslabels
  (`Without topic`, `Sender removed`) auf Englisch vollständig übersetzt.
- Bugfix (DE & EN): Auf `/mail/<id>` wird in der Liste der erkannten Aktionen das lesbare
  Statuslabel statt des rohen Enum-Werts `pending_confirmation` angezeigt.
- Bugfix: `Message(str)`-Subklassen-Falle bei `"; ".join(...)` in der Ordnerdiagnose
  (`/einrichtung`) behoben; mobile `data-label`-Attribute im EN-Katalog und deutsche
  Übersetzungsreste in `docs/en/Web-Einstellungen.md` und `docs/en/Ziele-einrichten.md`
  bereinigt.
- Neue Regressionstests (`tests/web/test_i18n_83_regressions.py`) für alle in
  `docs/Planung-8.3.md` erfassten Sprachbefunde.

## 8.2.1 – Geführtes Self-Service-Onboarding und zentrale Ziel-OAuths (in Prüfung)

- Zentrale Ziel-OAuths über `inboxstride_auth` für Microsoft-Ziele (`microsoft_targets`:
  Outlook-Kalender und Microsoft To Do) sowie Notion (`notion`, `set-notion-client`,
  `/auth/notion/callback`); gleichzeitige Zielverbindungen verschiedener Anbieter je
  Zielprofil bleiben unabhängig aktiv.
- Instanzanbindung (`/microsoft/verbinden`, `/notion/verbinden`, `/microsoft/ziele`,
  `/notion/ziele`) mit `SameSite=Strict`-sicherer Rückkehr, Zielprüfung, lokaler
  Speicherung vor zentraler Aktivierung (`targets.microsoft_connection`,
  `targets.notion_connection`), Verbindungsbindung (`outlook-<Verbindung>`) und
  direkter Wiederverbindung aus Verbindungsproblemen.
- Geführtes 3-Schritte-Self-Service-Onboarding (`/onboarding`) mit Zustandsmodell
  (`onboarding.json`), Anbietererkennung, Zielprüfung, Starter-Themenprofilen,
  schreibfreiem Testmodus-Probelauf und ausdrücklicher Aktivierung (DE/EN).

## 8.1.1 – Postfach-Anbieter, Mail-OAuth und zuverlässige Terminantworten (in Prüfung)

- Acht lokal verfügbare IMAP-Anbietervorlagen, Domainvorschlag, Anbieterhinweise und
  manuell bearbeitbare Serverdaten in Ersteinrichtung und Postfachverwaltung.
- Getrennte OAuth2-Zugänge für Gmail und Microsoft-IMAP, zentrale verschlüsselte
  Refresh-Tokens, zweckgebundene Tokenausgabe, Ordnerprüfung und explizite Übernahme.
  Anbieterregistrierung und Google-Mail-Freigabe sind noch Voraussetzung für Produktivbetrieb.
- Neue und ersetzte Reader werden zwischen Mailzyklen installiert; Fehler behalten
  den bisherigen Reader. Bestehende Passwortkonten und Analysefingerabdrücke bleiben kompatibel.
- Bugfix: Ein fehlendes Datum lässt sich zu einer bekannten Uhrzeit ergänzen, ohne
  dass die Schutzprüfung den Vorgang fälschlich pausiert; bekannte Zeiten bleiben geschützt.
- Gezieltes Reparaturwerkzeug mit schreibfreier Vorprüfung für pausierte Rückfragen.
  Revisionsfehler protokollieren einen datensparsamen Vertragscode ohne Rohantwort.
- Vorlagen mit Quellenprüfdatum, TLS-Port und Benutzernamensmuster; iCloud-Vorschau
  berücksichtigt den lokalen Namen. Fehlerhafte Adressen erzeugen keinen Anbietervorschlag.
- Direkte Wiederverbindung betroffener OAuth-Postfächer; fremde Konfigurationsänderungen
  verhindern auch nach lokalem Speichern eine wiederholte Aktivierung.
- Bekannte Termindaten werden bei vollständigen UTC-Zeitintervallen in der konfigurierten
  Zeitzone geschützt. Die Hilfesuche gewichtet direkte Worttreffer und seltene Begriffe.
- Serverhandbuch und ergänzende nginx-, Rechte-, Firewall- und TLS-Vorlagen aus Planung 8.0.
  Produktivstand und noch nicht aktivierte Erweiterungen werden getrennt dokumentiert.
- Zentraldienst gegen gleichzeitige Callbacks, verlorene parallele Geheimnisschreibvorgänge
  und verspätete Token-Erneuerung nach Trennung oder Kontowechsel abgesichert.

## 7.9.11 – Betriebsnachweis des Updates auf 7.9.10

- Produktion und Demo laufen 7.9.10 (mit den Bugfixes aus 7.9.9 und 7.9.10); Sicherung, Prüfungen und Rückkehr in `docs/Betrieb.md`, Servervorlagen unter `ops/server/` auf das neue Image.

## 7.9.10 – Bugfix: angenommenes Terminende verschob vorhandene Termine

- Bugfix: Nannte eine Mail zu einem schon eingetragenen Termin nur den Beginn (etwa Zugangsdaten mit „Beginn um 9.00 Uhr“), bot Mailhelp das aus der Standarddauer angenommene Ende als Änderung an („Ende 16:30 → 10:00“). Ein solches Ende übernimmt jetzt die Dauer des gefundenen Kalendertermins; ein in der Mail genanntes Ende ändert den Termin weiterhin.
- Landingpage: Der Nachbau war nur im ursprünglichen Arbeitsverzeichnis byte-gleich. Git normalisierte die Zeilenenden der Assets, deren Dateinamen aus Inhaltsprüfsummen entstehen; `landing/public/**` bleibt jetzt byte-genau (`-text`), und `build_site.py` schreibt CRLF auf jedem System.
- README: Verweis auf eine noch nicht versionierte Planung entfernt (seit 7.9.6 in einem frischen Checkout ein toter Link).

## 7.9.9 – Bugfix: „Verbindung übernehmen“ scheiterte

- Bugfix: Nach der Google-Anmeldung endete „Verbindung übernehmen“ mit „Die Verbindung wurde inzwischen geändert oder ist abgelaufen“. Der Einstellungsentwurf lehnte `targets.google_connection` als nicht angebotene Einstellung ab; das Feld ist jetzt für diese Übernahme zugelassen, ohne als Eingabefeld zu erscheinen.
- Die Übernahme speichert zuerst das Zielprofil und aktiviert erst danach beim Anmeldedienst. Die Aktivierung ersetzt die bisherige Verbindung unwiderruflich; scheitert das Speichern, bleibt sie jetzt erhalten. Nach einem Ausfall des Dienstes wiederholt eine erneute Übernahme die Aktivierung ohne doppelte Wirkung.
- Betriebsnachweis des Updates auf 7.9.8.

## 7.9.8 – Bugfix: „Weiter zu Google“ blieb ohne Wirkung

- Bugfix: Der Klick auf „Weiter zu Google“ graute nur den Button aus. Browser prüfen die Weiterleitung nach dem Absenden gegen `form-action` der Sicherheitsrichtlinie, die nur die eigene Adresse erlaubte. Die Seite „Mit Google verbinden“ erlaubt jetzt zusätzlich `https://accounts.google.com`; alle anderen Seiten bleiben unverändert.

## 7.9.7 – Vorbereitung 8.0: Landingpage im Repository

- Quellen der Landingpage unter `landing/`, geprüft gegen das aktive Server-Release; ein Test baut die ausgelieferte Seite Byte für Byte nach.
- Formulardienst und Seitenbau stehen unter der 100-%-Abdeckung; Installationswerkzeug `devtools/landing_install.py` mit Tests; Playwright-Prüfungen unter `ui_tests/landing/`.
- Entscheidungen zu 8.0: Landingpage im Mailhelp-Repository statt eigenem Repository; die getrennte Wiederherstellungsprobe entfällt.
- Ruff und mypy über das ganze Repository wieder ohne Befund.

## 7.9.6 – Vorbereitung 8.0: Anmeldedienst in Betrieb, Serversicherung

- Zentraler Anmeldedienst unter `auth.inboxstride.de` eingerichtet; Produktion und Demo laufen 7.9.5, die Produktion ist per mTLS angebunden. Ihr bisheriger Google-Zugang bleibt bis zur Pilotanmeldung aktiv.
- Tägliches Dropbox-Backup des Servers (`devtools/server_backup.py`, systemd-Timer) mit 14-Tage-Bereinigung nach Kalendertagen und geheimnisfreier Dokumentkopie auf dem Server.
- Betriebsdokumentation und Servervorlagen auf den verifizierten Stand gebracht; englische Abschnitte ergänzt.

## 7.9.5 – Vorbereitung 8.0: Kalenderwechsel, Trennen und Paketierung

- „Anderen Kalender wählen“ mit der bestehenden Google-Verbindung, ohne neue Google-Anmeldung.
- „Verbindung trennen“: zentrale Tokenausgabe und lokal zwischengespeicherte Tokens enden sofort; Termine, andere Profile und die Google-Freigabe bleiben unberührt.
- Zentraler Dienst bündelt gleichzeitige Token-Erneuerungen je Verbindung; eigenes Docker-Image mit gepinnter Abhängigkeitsteilmenge und geplante Servervorlagen (Compose, nginx für `auth.inboxstride.de`).

## 7.9.4 – Vorbereitung 8.0: Dienstschnittstellen und Instanzanbindung

- Zentraler Anmeldedienst: öffentlicher Google-Callback, interne mTLS-Schnittstelle, eigene CA und Betreiberkommandos.
- Instanz: „Mit Google verbinden“ in Ersteinrichtung und Zielprofilen ohne Client-Daten; Tokens vom zentralen Dienst; „Google erneut verbinden“ aus der Warnung.
- Neue Einstellungen `hosted_auth` und `targets.google_connection`; Zielbindung an die Verbindung, damit ein Kontowechsel keine alte Bestätigung umlenkt.

## 7.9.3 – Vorbereitung 8.0: Grundlage des zentralen Google-Anmeldedienstes

- Neue Komponente `inboxstride_auth`: versionierter Zustand für Instanzen, Anmeldeaufträge und Verbindungen; verschlüsselter Geheimnisspeicher (Fernet, Schlüssel außerhalb des Zustands).
- Anmeldeablauf mit State, PKCE, einmaligem Code-Tausch, kurzlebigem Abschlussbeleg, lokaler Bestätigung und atomarer Aktivierung; Tokenausgabe mit Erneuerung, Rotation und `reconnect_required`.
- Noch ohne HTTP-/mTLS-Schicht, Instanzanbindung und Betrieb; die Mailhelp-Anwendung ist unverändert.

## 7.9.2 – Anmeldeprobleme sichtbar machen

- Warnbereich „Verbindungsprobleme“ über Offen und Mails mit Dienst, Postfach oder Zielprofil, Auswirkung, Zeitpunkt und Link „Verbindung prüfen“.
- Dauerhafter, lesbarer Anmeldestatus je Verbindung aus abgelehnten Token-Erneuerungen, HTTP 401/403 sowie IMAP- und IServ-Anmeldungen; Timeouts und Netzwerkfehler zählen nicht.
- Rein lesende Zugriffsprüfung beim Start und danach alle 15 Minuten; geöffnete Seiten aktualisieren sich bei neuen oder behobenen Problemen.

## 7.9.1 – Konferenzlink für bestehende Kalendertermine

- Bugfix: Eine spätere Mail mit Einwahllink zu einem vorhandenen Termin ohne Link wird nicht mehr als Duplikat abgeschlossen, sondern als bestätigungspflichtige Aktualisierung angeboten.
- Gemeinsamer deterministischer Linkvergleich für Vorabprüfung, Zielzuordnung und Schreibpfad; native Konferenzfelder von Google und Outlook werden berücksichtigt.
- Gespeicherte, zielgebundene Änderung `calendar_supplement`; vor dem Schreiben wird der Termin neu gelesen, ein inzwischen vorhandener Link führt zu keinem weiteren Schreibzugriff.
- Anderer Konferenzlink im Kalender: Widerspruch mit Auswahl; Ersetzung erst nach Auswahl und Bestätigung.
- „Mit Kalender erneut abgleichen“ für ältere Duplikate mit Link; Web- und Telegram-Vorschau auf Deutsch und Englisch.
- Betriebsdokumentation: verifizierter Serverstand von 7.8 (Image-Update, Sprach-Einstiege hinter dem Proxy) und Dokumentationspflicht für Serveränderungen.

## 7.8.2 – Abschluss von 7.8

- Öffentliche Demo: `/de/` und `/en/` werden nativ von Mailhelp bedient; die Sprachweiterleitung im Proxy entfällt.
- Release-Bericht 7.8 mit Serverabnahme, öffentlichem englischem Durchlauf über HTTPS und Messwerten.
- Englische Hilfedokumente verlinken Archiv- und Prüfdokumente wieder auf gültige Pfade.

## 7.8.1 – Lokalisierung und englische Demo

- Öffentliche Sprachwahl und native `/de/`- und `/en/`-Einstiege mit gewichteter Browserauswahl.
- Englische synthetische Demo: 30 Mails, zehn relevante Mails, sechs Termine und fünf Aufgaben ohne Klärungsbedarf.
- Sprach- und generationsgebundene Besucherbereiche, gesicherte Metadaten und atomarer Neustart.
- Erweiterte englische Weboberfläche, JavaScript-Meldungen, Offline-Seite und Installationsmanifest.
- Sieben englische Hilfequellen mit stabilen Quellenkennungen und getrennten Sprach-Caches und Chats.
- Frühe CLI-Sprachwahl über `--language {de,en}`.
- Explizite Aufgaben-Uhrzeiten bleiben bei der Normalisierung erhalten.
- Status-, Filter- und Zeitraumbeschriftungen erscheinen auf Englisch; gespeicherte Uhrzeiten behalten ihr Format.

## 7.7.6 – Abschluss von 7.7

- Bedienung: neuer Abschnitt „Absender-Regeln und Vorfilter“.
- `irrelevant-senders.example.json` zeigt das Schema 3 mit Regeln und Kopfzeilen-Vorfiltern (aus).
- Abnahme von 7.7 nach den Kriterien des Plans im Release-Bericht.

## 7.7.5 – Hinweise für Vorfilter-Regeln und Kennzahlen

- Unter Lernen → Vorschläge erscheinen Hinweise für neue Regeln aus gespeicherten Entscheidungen:
  Absender, deren Mails die KI wiederholt als irrelevant einstufte (ignorieren, bei mehreren Adressen
  einer Domain auch die ganze Domain), und Absender, deren Mails alle zu bestätigten Vorschlägen führten
  (VIP). „Als Regel übernehmen“ legt die Regel an, „Nicht mehr vorschlagen“ blendet den Hinweis aus.
  Schwellwerte stehen unter `learning.prefilter_hint_*` in `config.yaml`.
- Die Auswertung zeigt einen Abschnitt „Vorfilter“: ohne Relevanzprüfung entschiedene Mails nach Grund,
  eine als Schätzung gekennzeichnete Ersparnis aus den echten Relevanzprüfungen des Zeitraums, die Regeln
  mit den meisten Treffern und Regeln ohne Treffer seit 90 Tagen.

## 7.7.4 – Kopfzeilen-Vorfilter mit Probelauf

- Auf der Seite „Absender-Regeln“ lassen sich die Filter „Automatische Systemmails“ und „Newsletter und
  Verteiler“ je auf aus, Probelauf oder an stellen. Nach dem Update sind beide aus.
- Im Probelauf entscheidet weiter die KI; Mailhelp zählt nur, wie viele Mails seit Beginn des Probelaufs
  aussortiert worden wären, und zeigt Anzahl und letzten Treffer.
- Verteiler-Ausnahmen (`List-Id`) sortiert der Filter für Newsletter nie aus. Eine `List-Id` wird an
  ihrer Kennung in spitzen Klammern erkannt, auch mit Beschreibung davor.

## 7.7.3 – Absender-Regeln verwalten (Web und Telegram)

- Neue Seite „Absender-Regeln“ (`/einstellungen/absender`; die alte Adresse leitet weiter): VIP-Absender,
  ignorierte Absender und Ausnahmen mit Postfach, Treffern und letztem Treffer; Regeln ein- und
  ausschalten oder entfernen. Eine neue Regel zeigt vor dem Speichern, wie viele der letzten 200 Mails
  sie treffen würde, und warnt bei großen Mailanbietern.
- Bisherige Postfach-Ausnahmen lassen sich mit „Als VIP übernehmen“ zu VIP-Regeln machen.
- An der Mailseite: „Domain … ignorieren“ (nicht bei großen Mailanbietern) und „Als VIP einstufen“.
- Telegram: Die Relevanzrückfrage hat den Knopf „🚫 Absender immer ignorieren“; die Antwort bietet
  „Rückgängig“, das nur die Regel entfernt.
- Änderungen von der Regelseite sind an den Stand der Regeldatei gebunden; jede Änderung ist
  idempotent. Alle Texte gibt es auf Deutsch und Englisch.

## 7.7.2 – Vorfilter-Regeln in der Verarbeitung

- Mails von VIP-Absendern gelten ohne Relevanz-Aufruf als relevant und werden normal weiter
  analysiert; jeder Kalender- oder Aufgabeneintrag braucht weiterhin die Bestätigung.
- Sperrregeln (Adresse, Domain, Muster, Betreff) und eingeschaltete Kopfzeilen-Vorfilter ordnen eine
  Mail ohne jeden Modellaufruf als irrelevant ein, auch ohne Bilderkennung.
- Die Begründung nennt die auslösende Regel („Vorfilter: no-reply@*“, „VIP-Absender: schule.test“);
  „So wurde diese Mail verarbeitet“ zeigt sie mit „ohne KI-Aufruf“.
- Trefferzahl und letzter Treffer jeder Regel stehen in `prefilter-hits.json`.
- Entscheidungstest und Lernmodus wenden dieselben Regeln an wie die Verarbeitung.

## 7.7.1 – Vorfilter-Regeln: Datenmodell und Auswerter

- Absenderfilter Schema 3: Neben den bisherigen Listen (Adressen, Domains, Postfach-Ausnahmen) gibt es
  Regeln für Adressen, Domains mit Subdomains, Muster wie `no-reply@*` und Betreffe. Jede Regel kann
  ignorieren, als VIP gelten oder nur eine Ausnahme sein. Dazu kommen die Schalter des
  Kopfzeilen-Vorfilters (standardmäßig aus).
- Ein gemeinsamer Auswerter (`prefilter`) entscheidet für alle Aufrufer; bestehende Listen wirken
  nachweislich genau wie bisher. Muster werden ohne reguläre Ausdrücke abgeglichen.
- Verteiler- und Automatik-Kopfzeilen (`List-Id`, `List-Unsubscribe`, `Precedence`, `Auto-Submitted`)
  werden je Mail neben der Mail gespeichert; die Eingaben an das Sprachmodell bleiben unverändert.
- Vor dem ersten Schreiben von Schema 3 bleibt die alte Datei als `irrelevant-senders.json.v1` bzw.
  `.v2` erhalten. Die Verarbeitung ändert sich in diesem Patch noch nicht.

## 7.6.3 – Schnellere Ergebnisanzeige bei großem Bestand

- Fehlerkorrektur: Solange Telegram-Nachrichten auf eine offene Entscheidung warteten, las jeder
  Durchlauf des Hauptthreads alle gespeicherten Vorschlagsversionen ein. Bei 500 Vorschlägen waren das
  über 1.000 Dateien je Durchlauf; eine Web-Aktion wartete so lange. Jetzt werden Versionen am Namen
  erkannt und entschiedene Vorschläge über ihren zwischengespeicherten Status übersprungen.
- Der Abgleich der Vorschläge liest das Zustandsverzeichnis je Prüfung einmal statt viermal.
- Der Lasttest „Ergebnis in 0,5 s bei 2.000 Mails“ lag zuvor knapp an seiner Grenze (Median 465–515 ms)
  und erreicht jetzt 377–453 ms.

## 7.6.2 – Schneller Entscheidungsfluss

- `1` bestätigt und `2` verwirft den ausgewählten Vorgang (wie `A` und `X`); danach ist die nächste
  Karte ausgewählt, sodass sich ein Stapel Taste für Taste entscheiden lässt.
- Die Demo nennt die beiden Tasten auf dem Desktop über der Liste. Ist alles entschieden, bietet die
  Abschlussansicht „Demo zurücksetzen und nochmals testen“.
- Ein Browsertest entscheidet den ganzen Demo-Stapel per Tastatur in unter 30 Sekunden.

## 7.6.1 – Klärungsfreie Demo-Vorschläge

- Die zehn relevanten Demo-Mails nennen jetzt Datum, Beginn, Ende und wer gemeint ist. Alle zehn
  Vorschläge der Demo sind sofort bestätigbar; keine Karte stellt eine Rückfrage, keine Mail wartet
  auf eine Relevanzentscheidung.
- Der Demo-Bestand `standard-v1` ist über die echte Pipeline neu erzeugt (30 Mails, eine Erzeugung
  über OpenRouter). Ein Test lässt die Prüfung scheitern, sobald eine spätere Änderung wieder eine
  offene Frage in die Demo bringt.
- Vorbereitete Antworten bleiben für Bestände mit Rückfragen erhalten; der mitgelieferte braucht keine.

## 7.5.5 – Vollständige Datumsbereiche und mehrtägige Klärung

- Integriert den 7.4-Nachtrag in den mehrsprachigen Stand 7.5.4. Jahreslose benannte und numerische Datumsbereiche sowie Monats- und Jahreswechsel folgen der bestehenden Jahresregel für Einzeltage.
- Bei fehlender Enduhrzeit bleibt das validierte Enddatum in `known_temporal_facts.end_date` gespeichert. Klärungsantworten verwenden den letzten Kalendertag, auch nach einem Neustart und bei Spannen über mehr als zwei Tage. Revisionen schützen dieses Datum.
- Regressionen sichern die Jahresherkunft, ungültige und widersprüchliche Eingaben sowie mehrstufige Klärungen. Das optionale Zustandsfeld ist mit älteren JSON-Dateien kompatibel und durch aktualisierte Schemas und einen Upgrade-Zustand abgesichert.

## 7.5.4 – Offene Entscheidungen und Telegram-Meldungen in beiden Sprachen

- Die Seite „Offen“ mit Filtern, Karten, Aktionen, Ergebnis- und Detailseite erscheint auf Englisch;
  Ergebnisse von Aktionen werden deutsch gespeichert und in der Sprache des Lesers angezeigt.
- Telegram-Quittungen, `/hilfe`, `/status` und Fehlermeldungen erscheinen in der eingestellten Sprache.
- Fehlerkorrektur: Die zwischengespeicherte Übersicht zeigte Lesern einer anderen Sprache die Karten der
  zuerst gewählten Sprache.

## 7.5.3 – Telegram in beiden Sprachen

- Telegram-Karten, Knöpfe, Rückfragen, Antwortbeispiele und Zusammenfassungen erscheinen in der
  eingestellten Sprache (`language`); Telegram-Befehle wie `/abbrechen` bleiben gleich.
- Zuständigkeit, Sicherheit, Einordnung und angezeigte Rückfragen auf Karten sind übersetzt; die
  gespeicherten Fragen bleiben deutsch.

## 7.5.2 – Formate in beiden Sprachen

- Datum, Uhrzeit, Zahlen, Dauern und die Terminzeile der Karten erscheinen auf Englisch im
  englischen Format; die deutsche Ausgabe bleibt unverändert.

## 7.5.1 – Sprachkern und Spracheinstellung

- Neue Einstellung `language` (de, en) und Sprachwahl im Browser über einen Link in der Navigation;
  der Browser darf seine Sprache auch über `Accept-Language` vorgeben.
- Seitenrahmen, Navigation und Statusbezeichnungen erscheinen auf Englisch; weitere Bereiche folgen.
- KI-Prompts, Themen und die Auswertung der Mails bleiben deutsch.

## 7.4.1 – Mehrtägige Termine und Datumsbereiche

- Datumsbereiche mit Wochentagen, Kurzformen (`07./08.01.2027`) und über Monats- und Jahresgrenzen
  werden erkannt; widersprüchliche Wochentage führen zur Rückfrage.
- Getaktete Mehrtagestermine beginnen am ersten und enden am letzten Tag; ohne Endzeit fragt
  Mailhelp nach dem Ende am letzten Tag.
- Fehlerkorrektur: Die Endfrage eines Mehrtagestermins wird nach Bearbeitung, Standarddauer oder
  Zusammenführen wie die einfache Endfrage erledigt.

## 7.3.4 – Prüfung von 7.3

- Fehlerkorrektur: Mit JavaScript führen „Erneut versuchen“ und „Ignorieren“ zurück zur Fehlerliste
  oder Mailseite statt zur Übersicht; das gilt auch für die Knöpfe im Fehlerbericht-Dialog.

## 7.3.3 – Fehlgeschlagene Mails: Sammelaktionen

- „Alle erneut versuchen“ und „Alle ignorieren“ über der Fehlerliste, mit Bestätigung der Anzahl;
  jede Mail erhält einen eigenen, versionsgebundenen Befehl, geänderte Mails werden übersprungen.
- Abnahme von 7.3.

## 7.3.2 – Fehlgeschlagene Mails: Fehlerbericht und Fehlerkarte

- Die Mailseite zeigt einen Fehler ganz oben mit Ursache, Empfehlung und Aktionen; der vollständige
  Fehlerbericht klappt auf und lässt sich kopieren.
- „Details“ in der Fehlerliste öffnet den Bericht als Dialog; ohne JavaScript führt der Link zur Mailseite.

## 7.3.1 – Fehlgeschlagene Mails: Ursache und Aktionen in der Liste

- Die Fehlerliste (`/mails?state=failed`) nennt je Mail Ursache, Stufe und Fehlversuche und bietet
  „Erneut versuchen“, „Ignorieren“ und „Details“ direkt an; danach geht es zurück zur Liste.
- „Ablegen“ heißt auf der Mailseite jetzt einheitlich „Ignorieren“.

## 7.2.6 – Abschluss von 7.2

- Fehlerkorrektur: Nach der Auswahl eines Google-Kalenders, einer Google-Tasks-Liste oder einer
  Notion-Zuordnung führt die laufende Anwendung zum Entwurf statt auf eine 404-Seite.
- Browserprüfung der Notion-Auswahl in Chrome und WebKit; drei wacklige Browsertests behoben.
- Abnahmebericht 7.2; reale Abnahme mit Testkonten bleibt offen.

## 7.2.5 – Notion-Anmeldung mit OAuth

- „Notion verbinden“ meldet eine öffentliche Notion-Verbindung an; die rotierenden Tokens liegen
  in `notion-token.json`, gebunden an Arbeitsbereich und Bot.
- Erneuerung erst nach Ablehnung; ein inzwischen rotiertes Paar wird übernommen statt verbraucht.

## 7.2.4 – Notion-Auswahl in der Oberfläche

- Unter Zielprofile lassen sich die Notion-Datenquelle auswählen und ihre Eigenschaften zuordnen;
  beim Speichern wird das Schema neu gelesen und geprüft.
- Notion ist in den Einstellungen als Aufgabendienst wählbar.

## 7.2.3 – Notion als Aufgabenziel (interne Verbindung)

- Neuer Aufgabendienst `notion`: eine Seite je bestätigter Aufgabe in einer Notion-Datenquelle,
  Eigenschaften über IDs, Token `NOTION_TOKEN`.
- Schemaprüfung bei „Zugriffe prüfen“ und vor jeder Anlage; fehlende Eigenschaften oder geänderte
  Typen sperren neue Anlagen.
- Abgleich nach Vorgangsschlüssel; doppelte Treffer und unvollständige Abfragen bleiben unklar.

## 7.2.2 – Google-Tasks-Listenauswahl und Fristvorschau

- Bestehende Google-Tasks-Listen lassen sich in der Ersteinrichtung und je Zielprofil
  auswählen. Die Auswahl liest alle Seiten und speichert einen versionierten Entwurf.
- Die Auswahl prüft Sitzung, CSRF, Zugangsdatenrevision, verfügbare Listen und Entwurfsversion.
- Webkarten und Telegram zeigen die Einschränkung auf Datumsgenauigkeit vor der Bestätigung.

## 7.2.1 – Google Tasks als Aufgabenziel

- Neuer Aufgabendienst `google_tasks` (`targets.google_tasks_list`, Standard `@default`): Anlage
  nach Bestätigung, Abgleich über alle Seiten, unklare Schreibresultate werden nie blind wiederholt.
- Google Tasks übernimmt nur den Tag; eine genaue Frist steht im Text.
- Die Google-Anmeldung fordert je Profil genau die genutzten Rechte an und behält frühere.
- Fehlerkorrektur: „Wieder entfernen“ erscheint nur noch bei Zielen, die sicher entfernen können;
  bei Microsoft To Do, CalDAV-Aufgaben und Apple Erinnerungen scheiterte es bisher intern.

## 7.1.5 – Demo-Modus: Docker-Betrieb und Abschluss von 7.1

- `compose.demo.yaml` startet die Demo mit eigenem Volume, ohne `.env` und Produktionsdateien, in
  einem internen Netz ohne Internetzugang; der Reverse Proxy tritt diesem Netz bei.
- Die Paketprüfung verifiziert den Beispielbestand aus dem installierten Wheel.
- Abnahmebericht 7.1 mit allen Abweichungen.

## 7.1.4 – Demo-Modus: vorbereitete Antworten und Neustart

- Rückfragen lassen sich in der Demo mit vorbereiteten Beispielantworten beantworten; das Ergebnis
  stammt aus dem aufgezeichneten echten Antwortlauf, andere Antworten werden ohne KI abgelehnt.
- „Demo neu starten“ setzt nach Bestätigung nur die eigene Kopie zurück; Knöpfe und Ergebnisse
  heißen „In der Demo anlegen“ und „In der Demo angelegt“.
- Höchstens 5 Starts je Client und 60 insgesamt pro Stunde (`MAILHELP_DEMO_TRUST_PROXY` hinter
  einem Reverse Proxy); abgelaufene Kopien werden jede Minute entfernt.
- Beispielbestand neu erzeugt: alle zehn Abläufe einschließlich der offenen Relevanzentscheidung.
- Browserprüfung der Demo in Chrome und WebKit.

## 7.1.3 – Demo-Modus: eigene Kopie je Besucher

- „Demo starten“ öffnet eine Sitzung ohne Code und kopiert den geprüften Beispielbestand atomar in
  einen eigenen Bereich; derselbe Startauftrag erzeugt keine zweite Kopie, höchstens 50 Bereiche.
- Normale Oberfläche je Besucher; Bestätigungen laufen im Testmodus gegen ein lokales Demo-Ziel.
- Einrichtung, Zugangsdaten, Konten, Geräte, Push, Diagnose, Hilfschat, Berichte und Lernläufe sind
  in der Demo serverseitig gesperrt.

## 7.1.2 – Demo-Modus: Beispielbestand

- `devtools.demo.dataset` verarbeitet 30 synthetische Mails (10 Abläufe, 20 nicht relevant) über den
  normalen Eingang mit den konfigurierten Modellen, ohne Telegram oder Schreibziele.
- Ergebnis mit Manifest unter `src/mailhelp/defaults/demo/standard-v1`; fachliche Prüfung und
  Abweichungen im Release-Bericht 7.1.

## 7.1.1 – Demo-Modus: Startmodus und Verzeichnisgrenze

- `mailhelp --demo` und `mailhelp -demo` starten eine Demo-Instanz; der Modus lässt sich mit keiner
  anderen Option kombinieren.
- Das Demo-Verzeichnis muss beim ersten Start leer sein und wird markiert; der normale Start lehnt
  es ab, und die Demo lehnt jedes andere Verzeichnis ab.
- Anmeldeseite mit Demo-Hinweis ohne Telegram-Code, Konsolenweg oder Passwort; Planung 7.1 und 7.2
  aufgenommen.

## 7.0.16 – Abnahme von 7.0

- Abnahme gegen die Kriterien der Planung 7.0: Zustandsdateien unverändert (gleiche Prüfsumme über
  4 840 Dateien), Mutationswerte im Kern nicht schlechter (1 158 → 1 163 getötet), 100 % Abdeckung.
- Abweichungen mit Begründung im Release-Bericht: Parameterlisten der Konstruktoren, 25 statt 20
  späte Importe, Prüfdauer 9,5 statt 6 Minuten.

## 7.0.15 – Prüfung der lebenden Dokumente

- Alle lebenden Dokumente Abschnitt für Abschnitt gegen Code und Oberfläche geprüft; 25 veraltete
  Abschnitte korrigiert, unter anderem IServ-Direktaktivierung, Datenschutzerklärung (Stand 3.4.5),
  Statusüberschrift und Knopftexte; Protokoll in `docs/Pruefung-Dokumentation-7.0.md`.
- Neue Tests prüfen genannte Schlüssel, Optionen, Umgebungsvariablen, Beschriftungen, Dateien und
  die Stand-Zeile „Geprüft für Mailhelp 7.0“ jedes lebenden Dokuments.
- README auf Einstieg, Schnellstart und Verweise gekürzt; die Versionsgeschichte steht im CHANGELOG.

## 7.0.14 – Archiv, Inhaltsverzeichnis und Architektur

- 114 abgeschlossene Pläne, Berichte und Konzepte nach `docs/archiv/` verschoben; alle Verweise
  vom neuen Ort aus neu berechnet.
- `docs/README.md` als Inhaltsverzeichnis der lebenden Dokumente, `docs/Architektur.md` ersetzt
  die drei alten Architekturdokumente und `Paketstruktur.md`.
- Neuer Test: jeder relative Link aller Markdown-Dateien muss auflösen.

## 7.0.13 – Testdateien nach Thema

- 185 Testdateien mit Versionsnummer im Namen nach ihrem Thema umbenannt (`git mv`); Verweise in
  Prüfwerkzeug, mutmut-Auswahl und Spezifikation nachgezogen.
- Die drei größten Testdateien (bis 2 336 Zeilen) in 18 Themendateien geteilt.
- Gesammelte Tests vorher und nachher eins zu eins gleich (5 345 Python-, 1 136 Browsertests).

## 7.0.12 – Frontend nach Bereichen

- `app.js` in sechs Dateien geteilt (`app.js`, `open-list.js`, `dialogs.js`, `push.js`, `settings.js`,
  `help.js`), die jede Seite in der bisherigen Reihenfolge lädt; jede Datei mit eigenem Hash.
- Sechs Stilregeln entfernt, deren Klassen nirgends mehr erzeugt werden (gemessen über die ganze
  Browsersuite und einzeln gegen den Quelltext geprüft).
- JavaScript-Abdeckung weiterhin 100 % der Blöcke in allen Dateien.

## 7.0.11 – Vollständige Typangaben im ganzen Paket

- `disallow_untyped_defs`, `disallow_incomplete_defs` und `disallow_untyped_calls` gelten in
  `pyproject.toml` für das ganze Paket; mypy meldet 0 statt 12 Fehler.
- Zugelassene Werte als benannte Typen (`MeetingMode`, `JobStatus`, `Matcher`); Lambdas mit
  Standardargumenten durch `functools.partial` oder kleine Fabrikmethoden ersetzt.
- `ExperienceRuntime.__init__` bleibt unter 80 Zeilen; Ruff meldet 27 statt 29 Befunde.

## 7.0.10 – Konfigurationsmodelle geteilt, Grenzwerte als Test

- `config/models.py` in sechs Bereichsmodule geteilt; `mailhelp.config` exportiert dieselben Namen.
- Keine Funktion mehr über 80 Zeilen; Parameterlisten über 10 nur noch als benannte Ausnahmen;
  beides durch `tests/unit/test_limits70.py` erzwungen.

## 7.0.9 – Große Klassen nach Aufgaben

- Methodenrümpfe von `Application`, `Orchestrator`, `MailboxRunService`, `ReviewService`, `MailboxSite`
  und `MailPipeline` in je zwei Aufgabenmodule; die Klassen leiten weiter (156–366 statt 465–578 Zeilen).
- Typangabe von `_writer_for` korrigiert (`TargetWriter`).

## 7.0.8 – Prüfdienst und Telegram in kleineren Teilen

- Auswertung der Vorschläge, Bestätigungsablauf und Darstellung in Telegram sowie die Kartenansicht
  aus benannten Schritten; eingefrorene Ausgaben byte-gleich.
- Eine unerreichbare Zeile entfernt; ein alter Typfehler und eine Komplexitätswarnung entfallen.

## 7.0.7 – Weboberfläche in kleineren Teilen

- Auswertungsseite (179 Zeilen), Postfachseite (102) und Statusseite (87) aus Abschnittsfunktionen
  zusammengesetzt; Ausgabe byte-gleich, durch neue eingefrorene Vergleichsseiten abgesichert.
- Gemeinsamer Baustein für die Tabellenabschnitte der Auswertungsseite.

## 7.0.6 – Zusammenbau in benannten Schritten

- `build_application` (111 → 77 Zeilen) und `_attach_web` (103 Zeilen) bestehen aus benannten Schritten
  in unveränderter Reihenfolge; öffentliche Signatur unverändert.

## 7.0.5 – Laufzeit der Prüfung

- Nur die echten Container-Tests laufen im parallelen Gesamtlauf noch nacheinander; Prozess- und
  Ende-zu-Ende-Tests verteilen sich auf alle Prozesse (10 statt 44 Minuten mit 12 Prozessen).
- Unzuverlässiger Wischtest gegen die Einführungsbewegung und ein noch nicht fertiges Layout abgesichert.
- `AGENTS.md` nennt die gemessenen Aufrufe für Python- und Browserprüfung.

## 7.0.4 – Schichten und späte Importe

- Schichtentest (`tests/unit/test_layers70.py`) mit 23 benannten Ausnahmen; neue Pakete `app`
  (Zusammenbau) und `support` (Kennzahlen, Sperrmessung, YAML-Bearbeitung); weitere Module in ihre
  Schicht verschoben.
- Fassade in `app/application.py` entfernt; Importzyklus zwischen `application` und `composition` aufgelöst.
- Importe innerhalb von Funktionen von 328 auf 25; jeder verbliebene nennt seinen Grund.
- Regressionstest für eine beim Umbau entdeckte Namensverdeckung (Sortierung der Aufrufliste).

## 7.0.3 – Fassaden entfernt, Module in ihren Paketen

- `mailhelp.models` und `mailhelp.telegram._core` entfallen; Importe zeigen auf das definierende Modul.
- `storage` liegt in `persistence`, `configuration` in `config`, `temporal_answers` und `german_dates`
  im neuen Paket `text`.
- Konfiguration für Mutationsprüfung, mypy und ruff nachgezogen; Tests ändern nur Importpfade.

## 7.0.2 – Nur Mailhelp im Repository

- `output/`, `tmp/`, `.tools/` und sechs lokale Dateien im Wurzelverzeichnis sind nicht mehr versioniert
  und stehen in `.gitignore`; die Dateien bleiben auf der Festplatte, die Historie ist unverändert.
- Ein Wächtertest verhindert, dass sie wieder in das Repository gelangen.

## 7.0.1 – Sicherungsnetz für das Aufräumen

- Eingefrorene Ausgaben: elf Kernseiten und die Telegram-Darstellung aller synthetischen Vorschläge
  werden bei fester Uhr byte-genau verglichen (`tests/golden`).
- `python -m devtools.code_metrics` misst Funktionslängen, Parameter, Klassengrößen, späte Importe
  und Importe zwischen den Paketen; Vorher-Werte in `quality-reports/refactoring-7.0-vorher.json`.
- `python -m devtools.state_roundtrip <Verzeichnis>` prüft auf einer Kopie, dass jede Zustandsdatei
  mit ihrem Modell gelesen und unverändert geschrieben wird; der Bericht enthält nur Zählwerte und
  eine Prüfsumme.
- Mutationswerte des Ausgangsstands in `quality-reports/mutation-7.0-vorher.json`.

## 6.9.3 – Wischaktionen und feste Navigation auf dem iPhone

- Beim Loslassen zählt der tatsächliche letzte Fingerpunkt auch ohne vorheriges Bewegungsereignis; die Originalformulare mit Sitzung, CSRF, Version und Idempotenz bleiben erhalten.
- Horizontale Ein-Finger-Gesten werden vor nativer Scrollübernahme geschützt; vertikale Gesten, Abbrüche und Zwei-Finger-Zoom lösen keine Aktion aus.
- Untere Navigation aus dem scrollenden Kopf gelöst; bei messbarer WebKit-Abweichung am sichtbaren Viewport verankert, einschließlich Safe Area und Größenwechseln.
- Regressionstests mit Chromium und WebKit; WebKit wird in der Browser-CI installiert.

## 6.9.2 – Abschlussprüfung und Serverfreigabe

- Der Scrolltest prüft die native Geste unabhängig von der zeitgesteuerten Einführung; deren Verhalten bleibt separat abgesichert.
- Neue Browsertests formatiert; vollständige Python-, Browser- und Abdeckungsprüfung vor dem Serverupdate.
- Geräteabnahme auf echtem iPhone und Android bleibt offen.

## 6.9.1 – Karten am Finger und aktuelle Übersicht

- Die Karte folgt dem Finger in beiden Achsen ohne Bremse oberhalb der Schwelle.
  Neigung um den Griffpunkt, begrenzter Schwung, Gummiband bei gesperrten Aktionen,
  einmaliger Schwellenimpuls und Darstellung einmal pro Animationsbild.
- Nach dem Auslösen Flug und Ergebnisstreifen; bei Ablehnung Rückkehr zur Karte,
  bei unterbrochener Antwort weiterhin Statusprüfung ohne erneutes Senden.
- Reduzierte Bewegung: direktes Folgen ohne Neigung, kurze Rückkehr oder Überblenden.
- Auf dem Telefon Titel und Absender/Zeit vor den Aktionen; Status und Fristen darunter.
  Überschrift und Tab-Zähler bleiben nach Entscheidungen aktuell, auch mit Filtern und bei null.
- Filterchips zeigen verbleibenden Inhalt am Rand; Relevanzerklärung ist aufklappbar.
  Die Erklärung der Vorschlagsentscheidungen bleibt in der Liste ausgeblendet.
- Steile Bewegungen über 45° bleiben Scrollen; die Karte zuckt nicht mehr kurz mit.
- Web-Push (6.8): Ein Vorschlag, der im selben Uhrtakt wie die Aktivierung eines Geräts
  erscheint, wird dort jetzt gemeldet statt still übergangen.
- Die Aktionsleiste klebt in der Liste auf dem Telefon nicht mehr am unteren Rand,
  damit sie den nun oben stehenden Titel nicht verdeckt.
- Eine einmalige sanfte Bewegung ersetzt den Erklärungskasten; Schließen und der erste
  erfolgreiche Wisch beenden den Hinweis dauerhaft. Alte gespeicherte Zustände gelten weiter.
- Unveränderte Befehle, Sitzung, CSRF-, Versions- und Idempotenzprüfung. Umsetzung und
  noch offene reale Geräteabnahme stehen in `docs/archiv/Release-6.9.md`.

## 6.8.2 – Releaseumfang bereinigen

- Die lokale Planung für 7.0 gehört nicht zur Veröffentlichung von 6.8 und wird
  aus dem Versionsbestand genommen; die lokale Datei bleibt erhalten.
- Funktionsstand und geprüfte Push-Korrekturen entsprechen 6.8.1.

## 6.8.1 – Web-Push prüfen und wiederherstellen

- Neun Prüfstufen pro angemeldetem Gerät, konkrete Fehlerhinweise und neutraler
  Test-Push mit Anbieterergebnis, Geräterückmeldung und Wartezeitbegrenzung.
- Abonnements mit abweichendem VAPID-Schlüssel werden ersetzt. 401/403 sperren
  bis zur Neuaktivierung; 404/410 entfernen abgelaufene Geräte. Sichere Ergebnislogs
  gelten auch für den älteren Versandweg.
- Feste Texte und Ziele für jede Push-Art; Nachrichten übertragen nur die Art.
- Ungültige Aktivierungsdaten können ein bestehendes Abonnement nicht mehr abmelden.
- Neue Vorlagen aktivieren den Kanal für Entscheidungen und Tagesüberblick.
  Bestehende Postfachprofile werden ausschließlich nach bestätigter Vorschau geändert.
- Dauerhafte Aktivierungszeit und Versionsherkunft verhindern Meldungen für alte
  offene Vorschläge und eigene Änderungen aus Web oder Telegram.
- Produktivbefund vor dem Update: Push ausgeschaltet, kein Gerät registriert.
  Reale Geräteabnahme bleibt offen; Details und Prüfstand in `docs/archiv/Release-6.8.md`.

## 6.7.5 – Schnelle Ergebnisanzeigen bei vielen gespeicherten Mails

- Lernhinweise verwenden die vorhandenen Dateisignaturen und validierten Projektionen
  des Zustandsspeichers. Unveränderte Mail- und Vorschlagsdateien werden beim Rendern
  mehrerer Ergebniskarten nicht mehr wiederholt gelesen und validiert.
- Neue Entscheidungen und externe Dateiänderungen erneuern den betroffenen Eintrag.
- Alle Ergebniskarten einer Seitenanfrage teilen dieselbe Auswertung; sie wird nicht
  je Karte erneut über den gesamten Bestand aufgebaut.
- Regression für wiederholte Lesezugriffe und Aktualisierung nach Änderungen;
  zusätzliche Abdeckung für defensive Lösch-, Autorisierungs- und Legacy-Fälle.

## 6.7.4 – Offene Punkte der Bedienung abschließen

- Vorschlagsabgleich verständlich machen:
  - Schaltflächen heißen „Zu diesem Eintrag hinzufügen“ (mit Erklärsatz „Fügt die Angaben aus ‚…‘ zu ‚…‘ hinzu. Es entsteht kein zweiter Eintrag; den ergänzten Vorschlag bestätigst du danach unter Offen.“) und „Als eigenen Vorschlag behalten“ („Beide bleiben getrennte Vorschläge unter Offen.“).
  - „Dauerannahme übernehmen“ ersetzt die frühere Beschriftung. Das Wort „ausdrücklich“ entfällt aus den Schaltflächen; die Bestätigungspflicht selbst bleibt unverändert.
  - Genau eine Schaltfläche ist primär hervorgehoben, und nur dann, wenn Mailhelp die Zuordnung selbst zur Prüfung vorgelegt hat (`merge_review_required`).
  - Gekürzte, maskierte Titel und bereinigte Begriffe auch in Telegram („Möglicher zweiter Eintrag“, „Zu diesem Eintrag hinzufügen“).
- Wischgesten-Tipptext:
  - Dynamischer Hinweistext unter der ersten Karte richtet sich nach dem Kartentyp: Bei Relevanzfragen „Tipp: Karte nach rechts wischen für relevant, nach links für irrelevant“, bei Vorschlägen „zum Anlegen, nach links zum Verwerfen“.
- Bedienungsanleitung und Hilfeindex:
  - `docs/Bedienung.md` folgt dem täglichen Arbeitsablauf (Offen entscheiden mit Tippen/Wischen/Tastatur → Rückfragen und Widersprüche → Vorschlagsabgleich → Nach dem Anlegen → Mails und Verlauf → Lernen → Bedienung auf dem Telefon → Fehlgeschlagene Mails → Weitere Seiten).
  - Historische Versionsangaben im Fließtext entfernt; aktueller Versionsstand im Dokumentenkopf.
  - Zehn typische Alltagsfragen finden deterministisch den passenden Abschnitt im Hilfeindex.
- Fristzeile in Telegram:
  - Zusammenfassungsbenachrichtigungen in Telegram enthalten als letzte Zeile die erkannten Fristen (`\nFristen: <frist1>; <frist2>; <frist3>`).
  - Höchstens drei Fristen werden genannt; vergangene Fristen werden herausgefiltert.

## 6.6.5 – Angelegte Einträge wieder entfernen

- Angelegte Einträge wieder entfernen: Innerhalb von 10 Minuten (konfigurierbar über
  `targets.removal_window_minutes`) können versehentlich angelegte Kalendertermine und Aufgaben
  aus Mailhelp heraus wieder entfernt werden.
- Strenge zweistufige Bestätigung: Im Web führt „Eintrag wieder entfernen“ zu einer
  Bestätigungsseite mit Details (Titel, Zeit, Ziel) vor dem endgültigen Löschaufruf; in Telegram
  fordert eine Inline-Rückfrage „Wirklich entfernen?“ eine ausdrückliche Bestätigung.
- Schutz vor Datenverlust: Vor dem Entfernen gleicht Mailhelp den externen Eintrag ab. Wurde er
  beim Anbieter zwischenzeitlich bearbeitet, wird er nicht gelöscht.
- Vorschlagsstatus und Annahmequote: Wieder entfernte Einträge erhalten den Endzustand „Angelegt
  und wieder entfernt“ (`ProposalStatus.REMOVED`), werden in der Annahmequote separat aufgeführt
  und zählen nicht als angenommen.

## 6.5.5 – Annahmequote messen und gezielt verbessern

- Auswertung „Vorschläge“ unter Lernen (`/lernen/vorschlaege`): Annahmequote gesamt, für Aufgaben
  und Termine; Verlauf je Kalenderwoche; sortierbare Tabellen nach Thema und Absender; Ablehnungsgründe;
  Zeitraumauswahl.
- Grund einer Ablehnung: Nach dem Verwerfen bietet die Ergebniskarte im Web und Telegram freiwillig
  fünf feste Gründe („Betrifft mich nicht“, „Nur zur Information“, „Werbung oder Rundschreiben“,
  „Falsch erkannt (Datum, Inhalt)“, „Anderer Grund“). Der Grund wird am Vorschlag und in `decisions.jsonl`
  gespeichert und fließt in das Regellernen ein.
- Absender-Hinweise: Automatische Hinweise bei Absendern mit auffällig vielen Ablehnungen (>= 5 Vorschläge,
  <= 10 % Annahmequote in 90 Tagen). Vorschau aller betroffenen Mails mit Hervorhebung angenommener Vorschläge;
  ausdrücklich bestätigte Aufnahme in den Absender-Vorfilter; Hinweise ausblendbar und wiederzulassend.
- Hinweis auf Regellernlauf: Empfehlung eines neuen Regellernlaufs auf „Offen“ und „Lernen“ bei >= 20 neuen
  Ablehnungen seit dem letzten Lauf (höchstens wöchentlich, für 7 Tage ausblendbar).

## 6.4.5 – Wiederkehrende Verarbeitungsfehler begrenzen

- Dauerhafte Versuchszähler je Mail, Schritt, Fehlercode und Konfiguration; nach fünf
  Versuchen aufgeben, Rate-Limit-Wartezeiten ohne zusätzlichen Versuch.
- Status mit Beginn, Versuchszahl und nächstem Versuch; lokale, sitzungs-, versions-
  und idempotenzgebundene Aktionen „Erneut versuchen“ und „Ablegen“ mit Verlauf.
- Telegram meldet das Aufgeben einmal; `/status` nennt aufgegebene Mails.
- Unveränderte Ordnerzahlen stündlich, nur langsame/fehlerhafte Webanfragen,
  ein Telegram-Poll-Eintrag und zusammengefasste Fehler; ausführlicher Modus zuschaltbar.

## 6.3.2 – Wiederaufnahme nach Aufbewahrung und natürliche Wischbewegungen

- Abgeschlossene Mails mit fehlgeschlagener Aktionserkennung und entfernten Ergebnissen
  von Vorbereitung, Relevanzprüfung oder Zusammenfassung werden einmalig mit
  `resume_abandoned` beendet. Der Fehler bleibt im Archiv sichtbar. Wiederholungen und
  Neustarts führen zu keinem weiteren Abruf und verbrauchen kein Wiederaufnahmebudget.
- Die Pipeline meldet fehlende Analyse-Daten als benannten dauerhaften Fehler.
- Wischgesten werden ab 12 px mit einem Verhältnis von 1,5 zwischen waagerechtem und
  senkrechtem Weg erkannt. Eine große erste Bewegung mit leichtem Höhenversatz ist möglich.
- Titel, Zusammenfassungen und Schaltflächen erlauben den Beginn einer Wischgeste.
  Der zugehörige Klick wird nach erkanntem Wischen abgefangen. Eingabefelder bleiben geschützt.
- Stylesheet und Skript erhalten Inhaltskürzel, damit auch der erste Aufruf nach einem
  Update unter einem alten Service Worker die passenden Dateien verwendet.
- Regressionen wurden vor dem Fix nachgestellt. Die Abnahme auf einem echten Telefon
  und die Prüfung des Produktivbestands durch den Betreiber stehen aus.

## 6.3.1 – Wischen auf „Offen“

- Auf Telefon und Tablet (unter 1024 px) lässt sich eine Karte in „Offen“ mit dem Finger entscheiden:
  nach rechts legt an bzw. stuft als relevant ein, nach links verwirft bzw. stuft als irrelevant ein.
  Der Wisch sendet genau das Formular der Schaltfläche (Version, CSRF-Token, Idempotenzschlüssel
  unverändert). Mit der Maus und in der geteilten Ansicht gibt es kein Wischen.
- Ausgelöst wird nur durch Weg (40 % der Kartenbreite, höchstens 160 px), nicht durch Tempo. Unter der
  Karte steht der Wortlaut der Schaltfläche; hell heißt „Loslassen tut nichts“, kräftig heißt „Loslassen
  löst aus“ (mit kurzem Vibrationsimpuls). Die Karte bleibt danach an ihrem Platz und zeigt das Ergebnis.
- Ohne Bestätigungsmöglichkeit ist rechts gesperrt: Schloss, höchstens 24 px Nachgeben und beim Loslassen
  der Grund („Erst die Rückfrage beantworten.“ usw.). Ungesendeter Antworttext sperrt beide Richtungen.
- Scrollen, Zoomen, Textmarkieren, die Zurück-Geste am Rand sowie Berührungen auf Schaltflächen, Links,
  Eingabefeldern und seitlich scrollendem Inhalt lösen nie aus.
- Ein einmaliger Tipp unter der ersten Karte erklärt die Geste auf Touch-Geräten; die erste Entscheidung
  bleibt dadurch in den oberen 60 % des Fensters.
- Doku berichtigt: Bestätigen hat seit den parallelen Webaktionen keine 5-Sekunden-Rückgängig-Frist mehr.
- Entfernt: ungenutzte CSS-Klasse `.card.leaving`. Abnahme in `docs/archiv/Release-6.3.md`.

## 6.2.11 – Abnahme 6.2

- Abnahme von Version 6.2 (Bedienkonzept und Design): `docs/archiv/Release-6.2.md` mit Zuordnung der Planschritte,
  Vorher-Nachher-Messwerten, Abweichungen und Prüfergebnissen.
- Planung 6.2 als umgesetzt markiert. Keine Änderung am Programmverhalten.

## 6.2.10 – Auswertung mit Kacheln und Abschnitten

- Die Kennzahlen der Auswertung sind Kacheln (Beschriftung über dem Wert); jede öffnet weiterhin die
  passenden Aufrufe.
- Ohne erfasste Aufrufe steht statt einer Tabelle voller Nullen ein Satz mit dem Hinweis auf Zeitraum und
  Filter; beschädigte Zeilen oder Erfassungsfehler bleiben sichtbar.
- Sprunglinks führen zu Kennzahlen, Diagrammen, Ablauf und „Nach Modell und Schritt“. Auf dem Telefon sind
  die Diagramme beim Laden zugeklappt (bisher rund 14 Bildschirmhöhen).

## 6.2.9 – Einstellungen ohne Doppelungen, Status mit klarer Kopfzeile

- Einstellungen: 18 statt 22 Kacheln. „Verbindungen prüfen“ ersetzt „Diagnose“ und „Lesender Selbsttest“
  (die Seite verlinkt den Selbsttest); Benachrichtigungsprofil und Zustellhistorie sind im Bereich
  „Benachrichtigungen“ verlinkt; „Geräte“ steht nur noch in der Hauptnavigation. Alle Adressen bleiben gültig.
- Status: Unter dem Kopf steht zuerst „Alles in Ordnung“ oder „Handlungsbedarf“ mit Links zu den Mails mit
  Fehler und den IMAP-Abruffehlern; beschädigte Datensätze werden dort genannt. Danach folgen die Kennzahlen.

## 6.2.8 – „Offen“ auf dem Telefon

- Unter 900 px stehen nur die Schnellfilter in einer seitlich scrollbaren Zeile; Suche, Sortierung und
  Gruppierung liegen unter „Suchen und sortieren“ und sind beim Laden zugeklappt, außer wenn etwas gesetzt
  ist (dann nennt die Zusammenfassung die Werte). Ohne JavaScript bleiben sie offen.
- Die erste Entscheidung beginnt bei 390 × 844 und 320 × 640 in den oberen 60 % des Fensters (bisher bei
  rund 800 px); gemessen im echten Fenster, nicht im Ganzseiten-Screenshot.
- Die Leiste unten führt zu Offen, Mails, Abgleich und Verlauf; „Status“ liegt jetzt unter „Mehr“.
- Geklärt: Der Leerraum unter den Entscheidungsknöpfen in Ganzseiten-Screenshots ist die am Fensterrand
  haftende Entscheidungsleiste; im Fenster sitzt sie direkt über der Erklärung (Test ergänzt).

## 6.2.7 – Dichte Zeilenlisten

- Mails, Verlauf und Vorschlagsabgleich zeigen je Eintrag eine Zeile statt einer hohen Karte: Titel als Link,
  Absender und Zeit (im Verlauf Zeit, Ereignis, Quelle, Version), rechts die Plaketten; ab 1024 px in Spalten.
  Bei 1920 × 1080 passen jetzt mindestens zwölf Einträge auf den Bildschirm (bisher etwa fünf).
- Der Status ist überall dieselbe Plakette; die Farbe wiederholt nur den Text (grün angelegt, gelb Klärung,
  rot fehlgeschlagen).
- Vorschlagsabgleich: Vorschläge mit Vergleich oder Angebot bleiben Karten, ihr Titel ist ein Link statt
  einer Schaltfläche; alle anderen erscheinen als Zeilen.

## 6.2.6 – Gemeinsame Werkzeugleiste für Listen

- Verlauf, Mails und Auswertung: Suche und die wichtigsten Auswahlfelder in einer Zeile neben genau einer
  hervorgehobenen Hauptaktion; weitere Filter unter „Mehr Filter“ mit der Zahl der aktiven Filter;
  „Zurücksetzen“, sobald gefiltert wird.
- Verlauf: statt sechs Freitextfeldern (darunter „Aufgabe (task) oder Termin (event)“) Auswahlfelder für
  Status, Art und Ereignis mit deutschen Namen und Datumsfelder für Von/Bis. Der Schnellfilter bleibt beim
  Absenden erhalten.
- „Offen“: „Anzeigen“ ist als Hauptaktion hervorgehoben, „Zurücksetzen“ ein Textlink.

## 6.2.5 – Domain für Weblinks bevorzugen

- `/web` und die Web-Statusadresse bevorzugen automatisch die erste Domain/Subdomain
  aus `web.allowed_hosts` per HTTPS vor eingetragenen IP-Adressen und der LAN-IP.
  So führen Telegram-Links bei vorhandener Domain konsistent zur selben Adresse.
- Ohne Domain bleiben die bisherigen LAN-/IP-/localhost-Rückfälle verfügbar.
  Die Auswahl verwendet ausschließlich konfigurierte Hosts, keine Anfrage-Header oder DNS-Ermittlung.
- Regressionstests reproduzieren die falsche IP-Auswahl und prüfen Wiederholung,
  Neustart, mehrere Domains, optionale Ports und Rückfälle ohne Domain.

## 6.2.4 – Links zur Einstellung statt Konfigurationsschlüsseln

- „Berichte“ (ausgeschaltet): statt „activity_report.enabled in config.yaml“ ein Link auf
  „Einstellungen → Tätigkeitsberichte aktivieren“ und die Hilfe zu Tätigkeitsberichten.
- „Lernen“: Fehlt `decision_rule_learning` in `prompts.yaml`, verlinkt die Karte die passende Hilfe.
- Einrichtung: Postfächer verweisen auf „Einstellungen → Postfächer“, Modelle auf „Einstellungen → KI und
  Auswertung“.
- Vorschlagsabgleich: Vorschläge ohne gespeicherten Zieldienst zeigen „Ziel: Zielprofil „Familie““ statt
  „Anbieter nicht gespeichert“.
- Ein Test stellt sicher, dass jeder Hilfelink der Seiten auf einen vorhandenen Abschnitt zeigt.
- Nachgezogen aus 6.2.3: zwei Browsertests erwarteten noch „1 gespeicherte Mails“ und
  „aus 1 Entscheidungen“.

## 6.2.3 – Verständliche Bezeichnungen statt interner Werte

- Verlauf und Revisionsliste zeigen Zeiten in der eingestellten Zeitzone („14.11.2026, 07:12 Uhr“)
  statt ISO-Zeitstempeln und deutsche Bezeichnungen statt interner Werte (`rejected` → „Verworfen“,
  `web` → „Weboberfläche“, `edit` → „Felder bearbeitet“). Unbekannte Werte erscheinen als
  „unbekannt (Wert)“. Altbestand zeigt keine leere Versionsangabe mehr.
- Zählangaben stimmen mit dem Substantiv überein: „1 Vorschlag“, „1 gespeicherte Mail“, „1 Ereignis“,
  „1 Durchlauf“, „1 Änderung, 1 neues Thema“ (bisher „1 Vorschlägen“, „1 Änderungen“ …).
- Alle Seiten sprechen mit „du“ an (bisher teils „Sie“ auf den Lernseiten und im Themeneditor).
- Wächtertests: Seitentexte ohne Sie-Form; Kernseiten ohne ISO-Zeitstempel und interne Statuswerte.
- Nachgezogen aus 6.2.2: Die Themenseite verzichtet auf den Zurück-Link im Kopf, damit die erste
  Themenzeile auch bei 320 px im ersten Bildschirm bleibt; zwei Browsertests erwarteten noch den alten
  Titel „Kosten und Zeiten“.

## 6.2.2 – Einheitlicher Seitenkopf und zwei Seitenbreiten

- Jede Kernseite beginnt mit demselben Seitenkopf: Bereich, Titel, eine Zeile Erklärung, bei
  Unterseiten ein Link zurück. Schnellfilter stehen bei Mails und Verlauf jetzt unter der Überschrift.
- Seitentitel gleich dem Navigationseintrag: „Auswertung“ (bisher „Kosten und Zeiten“), „Berichte“
  (bisher „Tätigkeitsberichte“), „Geräte“ (bisher „Gekoppelte Geräte“).
- Zwei Seitenbreiten statt einer je Seitenart: Standard 1100 px, breit 1500 px für Themenliste,
  Regellernen und die geteilte Ansicht von „Offen“. Neben der Seitenleiste beginnen alle Seiten an
  derselben linken Kante; beim Seitenwechsel springt der Inhalt nicht mehr seitlich.
- Karten ohne eigenen Kopf beginnen ohne zusätzlichen Leerraum (Status, Abgleich, Berichte).
- Behoben: „Aus Entscheidungen lernen“ hatte ohne verfügbare Lernfunktion keine Überschrift und keinen
  Weg zurück.

## 6.2.1 – Gestaltungsregeln als Variablen

- Weboberfläche: Ecken, Schriftgrößen, Schatten und Rahmenabstände kommen aus einer gemeinsamen Skala
  von CSS-Variablen (`--radius-*`, `--text-*`, `--space-*`, `--shadow-*`); feste Werte in `app.css`
  sind ersetzt. Das Aussehen ändert sich höchstens um wenige Pixel.
- Ein Test scheitert, sobald `app.css` außerhalb der Variablen feste Farben, Ecken, Schriftgrößen oder
  Schatten enthält.
- Plan für Version 6.2 ([Planung 6.2](docs/archiv/Planung-6.2.md)): Bedienkonzept und Design vereinheitlichen.

## 6.1.9 – Abnahme 6.0 und 6.1

- Abnahme von Version 6.0 (Planschritt 6.0.8) und 6.1: `docs/archiv/Release-6.0.md` mit der Messreihe der
  Browsertests (Median seriell 1313 s, mit 4 Workern 416 s, Faktor 3,16) und `docs/archiv/Release-6.1.md`.
- Ersteinrichtung: Tabelle der häufigsten Meldungen beim Prüfen mit dem jeweils nächsten Schritt.
- Tests: Die Konfliktprüfung beim Speichern der Ersteinrichtung (Änderung während der Passwortprüfung)
  hat einen gezielten Test; ihre Abdeckung hing seit 6.1.2 vom Zufall ab.
- Planungen 6.0 und 6.1 als umgesetzt markiert. Keine Änderung am Programmverhalten.

## 6.1.8 – Schrittzeiten in der Auswertung

- Auswertung: neue Kennzahlen „Durchlaufzeit je Mail (Median / 95 % / Maximum)“ und „Wartezeit auf
  Entscheidungen“; Rangliste „Zeit je Verarbeitungsschritt“ nach tatsächlicher Dauer (die
  KI-Rangliste bleibt daneben); Punktwolke der Durchlaufzeit; „Aufbereitung im Detail“.
- Der Ablaufplan zeigt jeden gemessenen Schritt mit Dauer und KI-Anteil („davon KI 2,1 s“) statt
  „lokal · nicht gemessen“; die größte Wartezeit richtet sich nach der tatsächlichen Dauer.
- Neue Liste `/auswertung/schritte`: die langsamsten Durchläufe eines Schritts oder ganzer Mails mit
  Link zur Mail, sortierbar, nur lesend.
- Status: Der laufende Schritt nennt die Zeit in Sekunden und wie lange er üblicherweise dauert.
- Zeiträume ohne Schrittdaten (vor 6.1.6) erscheinen unverändert.

## 6.1.7 – Schrittzeiten verdichten und abfragen

- Metriken: Zeilen des Schritt-Journals jenseits der Aufbewahrungsdauer werden bei der Wartung zu
  Tageswerten verdichtet – wiederanlauffest wie beim KI-Journal; nach einem Abbruch mitten in der
  Verdichtung wird nichts doppelt gezählt.
- Abfragen für die Auswertung: je Schritt Anzahl, Summe, Median, 95 %, Maximum, Fehler, KI-Anteil und
  Median je Mail; Durchlaufzeiten und Wartezeit; Teilzeiten der Aufbereitung; mit den Filtern
  Zeitraum, Erfassung, Schritt und Von/Bis.

## 6.1.6 – Dauer jedes Verarbeitungsschritts erfassen

- Verarbeitung: Jeder Schritt von der Aufbereitung bis zum Abschluss wird gemessen – nicht mehr nur
  die KI-Aufrufe. Je Mail und Schritt entsteht eine inhaltsfreie Zeile mit Dauer, Ergebnis
  (abgeschlossen, zurückgestellt, fehlgeschlagen) und dem Anteil der KI-Aufrufe; die Aufbereitung
  nennt Zerlegen, Anhänge und Bilderkennung getrennt. Am Ende steht die Durchlaufzeit der Mail; die
  Wartezeit auf deine Relevanzentscheidung wird herausgerechnet und getrennt geführt.
- Eigenes Journal neben dem KI-Protokoll, gleiche Aufbewahrung; Schreibfehler unterbrechen nichts;
  bei ausgeschalteten Metriken wird nichts gemessen. Die Anzeige in der Auswertung folgt mit 6.1.8.
- Tests: zwei sporadisch scheiternde Browsertests stabilisiert (mehrdeutiger Selektor im
  Vorschlagsabgleich, zu knappe Wartezeit auf Chrome-Fehlermeldungen unter Last); eine
  Testhilfe aus 6.1.2 in die gemeinsamen Testhilfen verschoben (Architekturregel).

## 6.1.5 – Prüfergebnis in der Ersteinrichtung bedienbar

- Einrichtung: Das Prüfergebnis erhält beim Laden den Fokus und wird angesagt; jede Meldung führt mit
  einem Link zum betroffenen Feld („Feld „Web-Passwort““), das Feld ist als fehlerhaft markiert.
  Während einer Prüfung steht „Wird geprüft …“ auf der Seite; ein zweiter Klick sendet nichts.
- „Prüfen“ umgeht die Formularprüfung des Browsers, damit der Server erklärt, was nicht stimmt –
  bisher blockierte der Browser etwa ein zu kurzes Passwort mit einer knappen Blase (vom Browsertest
  gefunden).
- Behoben: Die Übersicht konnte mit HTTP 500 antworten, wenn Windows eine Eingangsquittung kurz
  sperrte, während der Hauptthread sie ersetzte (`PermissionError`, in einem seriellen Browserlauf
  beobachtet). Das Lesen wird jetzt wie das Ersetzen kurz wiederholt; Regressionstest.
- Browsertests für Ergebnisanzeige, Feldlinks, Ordnerauswahl, Übersicht im Abschluss und Betrieb
  ohne JavaScript.

## 6.1.4 – KI-Anbieter und Ziele: genaue Gründe

- Ziele: Abgelehnte Zugriffe tragen einen festen Grund (`TargetAccessError.reason`: nicht gefunden,
  keine Berechtigung, API deaktiviert). Todoist meldete bei 403/404 bisher nur einen allgemeinen
  Fehler, die Prüfung zeigte daher „Unerwarteter Fehler“; jetzt „Projekt nicht gefunden“ bzw.
  „keine Berechtigung“ (Regressionstest). Bei Google heißt eine deaktivierte Calendar API jetzt so,
  mit dem Weg zur Aktivierung in der Cloud Console.
- Schreibzugriffe behandeln diese Fehler unverändert als dauerhafte Ablehnung.
- Die KI-Prüfung unterscheidet seit 6.1.1 ungültigen Schlüssel, fehlendes Guthaben, fehlende
  Modelle, überlasteten Anbieter, nicht erreichbares Ollama und Ollama ohne Modelle.
- Korrektur zu 6.1.3: Die Zuordnung eines `IMAP4.error` folgt ruff-konform in einem eigenen Zweig.

## 6.1.3 – Postfach-Prüfung gegen einen echten IMAP-Server getestet

- Einrichtung: Bietet ein Server STARTTLS gar nicht an, lautet die Meldung jetzt „Port und
  Verschlüsselung passen nicht zusammen“ statt „Server antwortet nicht“.
- Tests: Ein kleiner synthetischer IMAP-Server auf 127.0.0.1 belegt die Meldungen mit echten
  Verbindungen – erfolgreiche Prüfung mit Ordnerliste, falsches Passwort, fehlender Posteingang,
  TLS gegen einen unverschlüsselten Server, abgelehntes oder fehlendes STARTTLS, geschlossener Port,
  Server ohne Antwort und unbekannter Servername.

## 6.1.2 – „Prüfen“ in jedem Schritt der Ersteinrichtung

- Einrichtung: Jeder Schritt hat „Prüfen“, auch „Web-Zugang und Zeitzone“; der Abschluss bietet
  „Alles prüfen“ mit ✓/✗ je Schritt und Link dorthin.
- Prüfen speichert nichts – weder `.env` noch `config.yaml` noch den Entwurf. Bisher übernahm
  „Verbindung jetzt prüfen“ die Zugangsdaten, sobald sie funktionierten (Regressionstest).
- Ergebnisse und Fehler stehen über dem Formular: Ursache, Lösungsschritte und ein Link zum
  betroffenen Feld; eingegebene Werte bleiben stehen, Passwörter werden nie angezeigt. Auch ein
  fehlgeschlagenes „Speichern und weiter“ erklärt sich so, statt eine Sammelseite zu zeigen.
- Höchstens zehn Prüfungen pro Minute und Sitzung (Schutz vor Passwortraten und Kontosperren).
- Die alte Route `/einrichtung/test/…` entfällt.

## 6.1.1 – Aussagekräftige Prüfmeldungen der Ersteinrichtung (Grundlage)

- Einrichtung: Die Verbindungsprüfungen für Postfach, KI-Anbieter sowie Kalender und Aufgaben
  ordnen jeden Fehler einem festen Meldungskatalog zu – etwa „Servername unbekannt“, „Port und
  Verschlüsselung passen nicht zusammen“, „Anmeldung abgelehnt“ mit Hinweis auf App-Passwörter,
  „Posteingang nicht gefunden“ mit den vorhandenen Ordnern, „Schlüssel ungültig“, „kein Guthaben“,
  „Google-Freigabe abgelaufen“. Jede Meldung nennt Ursache, Lösungsschritte und das betroffene Feld.
- Eingeordnet wird nur über Fehlerart und Status, nie über Antworttexte der Dienste; Zugangsdaten
  können so nicht in Meldungen gelangen (Regressionstests mit Passwort im Fehlertext).
- Die Anzeige im Browser folgt mit 6.1.2 und 6.1.5. Planung 6.1 aufgenommen.

## 6.0.7 – Browsertests parallel

- Tests: Die Browser-Suite läuft mit `pytest-xdist` parallel (`-n 4 --dist worksteal`), auch in der
  CI; die Workerzahl ist über `-n` einstellbar, ohne `-n` läuft sie seriell wie bisher.
- Jeder Lauf und jeder Worker hat eigene Ordner für Screenshots, Messdateien und
  JavaScript-Abdeckung. Der Hauptprozess führt die Abdeckung aller Worker zusammen und prüft sie
  zentral auf 100 %. Ein ausgefallener Worker, fehlende, beschädigte oder unpassende Ergebnisse lassen
  den Lauf scheitern; Tests prüfen genau das.
- Erste Messung auf einem i5-12400F (6 Kerne, 12 Threads, 32 GiB): seriell 21 Min. 39 s, mit vier
  Workern 6 Min. 15 s bzw. 6 Min. 22 s. Die vollständige Vergleichsmessung folgt mit der Abnahme.

## 6.0.6 – Kompakte Werkzeugleiste der Offen-Ansicht

- Web: Schnellfilter, Suche, Sortierung und „Nach Bearbeitungsbedarf gruppieren“ stehen in einer
  kompakten Leiste über den offenen Entscheidungen; die Überschrift zählt „4 von 12“.
- Suche in Vorschlagstitel, Betreff und Absender (bei Relevanzfragen Betreff und Absender);
  kombinierbar mit den Schnellfiltern. Ohne Treffer bleiben Leiste und „Zurücksetzen“ sichtbar.
- Sortierung „Neueste Mail zuerst“ (Standard), „Älteste Mail zuerst“ und „Nächster Termin /
  nächste Frist zuerst“ (ohne Datum am Ende, stabil).
- Gruppierung in „Rückfrage nötig“, „Bereit zum Bestätigen“ und „Weitere Prüfung nötig“; jede
  Entscheidung genau einmal.
- Alles über die Adresse, auch ohne JavaScript; die Leiste ändert nur die Anzeige und legt nichts an.
- Behoben und durch einen Regressionstest abgesichert, dass mehrere Vorschläge aus derselben
  Mail die gewählte Sortierreihenfolge anderer Entscheidungen verändern konnten.

## 6.0.5 – Abgelehnte Regelvorschläge nicht wieder vorschlagen

- Regellernen: Die KI erhält bei der nächsten Analyse die abgelehnten Änderungen (Feld `rejected`,
  nur Thema, Art und Änderung) mit der Anweisung, sie nicht erneut vorzuschlagen; beide
  mitgelieferten Prompts sind ergänzt.
- Liefert sie dieselbe Änderung oder nur bereits abgelehnte Einträge trotzdem, blendet Mailhelp den
  Vorschlag aus und nennt die Zahl in der Zusammenfassung. Bleibt nichts übrig: „Keine neuen
  Vorschläge; 1 bereits abgelehnter Vorschlag wurde ausgeblendet.“
- Nach „Wieder zulassen“ darf der Vorschlag wieder erscheinen.

## 6.0.4 – Regelvorschläge verwerfen und wieder zulassen

- Web: Jede Vorschlagskarte auf `/lernen/entscheidungen` bietet **Übernehmen**, **Verwerfen – nicht
  wieder vorschlagen** und **Offen lassen** (Standard). Die Leiste zählt „2 zur Übernahme
  ausgewählt · 1 zum Verwerfen markiert“.
- Die Prüfansicht nennt die zu verwerfenden Vorschläge; gespeichert wird erst mit der ausdrücklichen
  Bestätigung (Sitzung, CSRF, Version und Idempotenzschlüssel wie bei der Übernahme). Werden nur
  Vorschläge verworfen, bleibt jede Regeldatei unverändert.
- „Zuvor verworfene Vorschläge anzeigen“ listet alle Sperren mit Datum und abgelehnter Änderung;
  **Wieder zulassen** hebt eine Sperre auf (versionsgeprüft, wiederholungssicher).
- Alles funktioniert auch ohne JavaScript.

## 6.0.3 – Datenmodell für abgelehnte Regelvorschläge

- Regellernen: `RuleHistory` kann abgelehnte Vorschläge dauerhaft speichern (höchstens 500) –
  mit Thema, Art und der normalisierten Änderung, ohne KI-Begründung und ohne Belege.
- Ein Fingerabdruck erkennt dieselbe Änderung wieder; ein Vorschlag, der nur bereits abgelehnte
  Einträge enthält, gilt ebenfalls als abgelehnt. Bedienung und Filter folgen in 6.0.4 und 6.0.5.
- Bestehende Lernhistorien bleiben ohne Umwandlung lesbar.

## 6.0.2 – Breitbild-Prüfung aller Kernseiten

- Tests: `ui_tests/test_ui_widescreen60.py` prüft alle Kernseiten bei 2560 × 1440 und 1920 × 1080,
  hell und dunkel: keine über mehrere Zeilen zerlegten Wörter in Tabellenköpfen, Abzeichen und
  Schaltflächen, kein waagerechter Überlauf, ausgewogene Seitenbreite, Barrierefreiheitsprüfung
  und Bildschirmfotos. Die Lernseite wird mit offenem Prüfstand geprüft.
- Ein Wächtertest scheitert, wenn eine Seite der Hauptnavigation nicht in der Liste steht; neue
  Seiten werden so automatisch erfasst. Eine Selbstprüfung belegt, dass die Erkennung zerlegte
  Wörter und Überlauf tatsächlich meldet.
- Die bisherigen Geräte (Desktop, Mobil, schmal) bleiben unverändert.

## 6.0.1 – Lernseite für breite Bildschirme

- Web: Die Vergleichstabelle auf `/lernen/entscheidungen` trennt Wörter nur noch an Wortgrenzen.
  „Bisher“ stand zuvor als „Bi/sh/er“, „Keine“ als „K/ei/n/e“ untereinander; die Spalte „Bisher“
  ist jetzt mindestens 6,5 rem breit, Kopfzeilen und Abzeichen bleiben einzeilig.
- Die Lernseite nutzt ab 1024 px bis zu 1600 px Breite. Vergleich und Formular stehen nebeneinander,
  sobald die Karte mindestens 1000 px breit ist, sonst untereinander (Container-Abfrage statt
  Fensterbreite, denn neben der Seitenleiste ist die Karte schmaler als das Fenster).
- Gilt ebenso für den Vergleich im Themeneditor, der selbst schmal bleibt.
- Planung 6.0 überarbeitet und um Werkzeugleiste der Offen-Ansicht und parallele Browsertests
  ergänzt.

## 5.9.11 – Abnahme der Version 5.9

- Gesamtprüfung von 5.9.1 bis 5.9.10: Python-Suite mit 100 % Zeilen- und Branch-Abdeckung,
  Browser-Suite auf Desktop, Mobil und schmalem Gerät; Ergebnis in `docs/archiv/Release-5.9.md`.
- Planung 5.9 auf den umgesetzten Stand gebracht (Zuordnung der Planschritte zu den Versionen).
- Behoben: Der Ablaufplan der Auswertung löste in `app.js` einen Skriptfehler aus, weil jede
  Diagrammabbildung eine Vergrößern-Schaltfläche erwartete. Kennzahl-Links sind auf Mobilgeräten
  mindestens 44 px hohe Tippflächen; die Tabelle „Nach Modell und Schritt“ ist per Tastatur
  erreichbar. Neue Browsertests für Auswertung und Aufrufliste.
- Die Prüfung unter Linux/Docker steht noch aus (Docker auf dem Abnahmerechner nicht vorhanden).

## 5.9.10 – Kennzahlen zum Anklicken: Aufrufliste

- Web: Jeder Wert in der Faktentabelle von `/auswertung` ist ein Link (unterstrichen, mit „›“)
  auf die neue, rein lesende Aufrufliste `/auswertung/aufrufe` mit passender Voreinstellung,
  zum Beispiel nur fehlgeschlagene Aufrufe, teuerste zuerst oder längste zuerst. Der aktive Filter
  wird in beide Richtungen übernommen.
- Die Liste zeigt Zeit, Schritt, Modell und Anbieter, Status mit Ursache, Dauer, Tokens, Kosten und
  die Mail (Link mit Betreff, „Mail nicht mehr gespeichert“ oder „Vergleichslauf“), 100 Zeilen je
  Seite, sortierbar nach Zeit, Dauer oder Kosten. Oben erklärt ein Kasten die Kennzahl, etwa die
  Ursachen der Fehler, die Kosten je Modell oder die Formel der Stromkosten.
- Das Metrik-Journal speichert bei fehlgeschlagenen Versuchen das inhaltsfreie Feld `error_kind`
  (Zeitüberschreitung, Anfragelimit, Anbieterfehler, kein JSON, Schema, abgebrochen, sonstige).
  Ältere Zeilen bleiben gültig und erscheinen als „Ursache nicht erfasst (vor 5.9)“.
- Unbekannte Kennzahlen, Sortierungen oder Filter ergeben 422; ohne Anmeldung keine Liste.
- Zeilenlängen in `charts.py` und eine Typzusicherung in der Auswertung korrigiert; die seit 5.9.8
  ungenutzte Formatfunktion `seconds` entfernt (stellt die 100-%-Abdeckung wieder her).
- Neue Seite im Dokumentationsinventar eingetragen.

## 5.9.9 – Webbefehle in Eingangsreihenfolge (Fehlerbehebung)

- Behoben: Unter Windows mit Python 3.12 rückt die Systemuhr nur etwa alle 15,6 ms vor. Zwei kurz
  nacheinander eingereichte Webbefehle erhielten denselben Eingangszeitpunkt und wurden dann nach
  ihrer zufälligen Kennung sortiert. So konnte „Bestätigen“ vor einem zuvor gesendeten „Verwerfen“
  ausgeführt werden und den Eintrag anlegen. Der Eingangszeitpunkt steigt jetzt innerhalb des
  Prozesses streng an und wird zwischen den Uhrschritten mit einem hochauflösenden Zähler geordnet.
- Regressionstest mit grob auflösender Uhr; der zuvor gelegentlich scheiternde Sicherheitstest
  P4 (Verwerfen, dann Bestätigen) läuft wieder stabil.

## 5.9.8 – Auswertung: Kostenmittel, Dauer-Punktwolke, Rechenzeit und Ablaufplan

Umsetzung der Planschritte K8 bis K10 in einer Version, weil sie dieselben Diagrammbausteine ändern.

- **Cloudkosten:** gestrichelte Durchschnittslinie ab dem ersten erfassten Tag (Tage vor Beginn der
  Erfassung drücken den Schnitt nicht) und ab 14 Tagen ein 7-Tage-Mittel als gerade Linie, das am
  7. erfassten Tag beginnt. Die Werte stehen in der Legende; die Tabelle hat die Spalte
  „7-Tage-Mittel“ und die Zeilen „Summe“ und „Durchschnitt“.
- **Aufrufdauer:** Statt starrer Dauerklassen zeigt eine Punktwolke jeden Aufruf zu seinem
  Zeitpunkt auf einer logarithmischen Achse (0,1 s bis mindestens 100 s) mit dem Median je Tag
  bzw. Stunde (ab drei Aufrufen). Fehler sind Kreuze, nicht nur andersfarbig. Punkte sind keine
  Tab-Stopps; die Wertetabelle (Aufrufe, Fehler, Median, 95 %, Maximum) ist der Tastaturweg. Über
  3000 Aufrufe werden deterministisch ausgedünnt; Fehler und langsame Aufrufe bleiben erhalten.
- **Rechenzeit je Verarbeitungsschritt:** deutsche Schrittnamen, je Balken Anteil und Dauer
  („48,9 % · 2 Std. 25 Min.“), Tabelle mit Aufrufen und Median je Mail.
- **Ablauf der Mailverarbeitung:** alle Schritte in der Reihenfolge der Pipeline als Liste;
  lokale Schritte als „lokal · nicht gemessen“, Termin- und Aufgabenerkennung als Verzweigung,
  der größte Anteil als „⏱ größte Wartezeit“, unbekannte Schlüssel unter „Weitere KI-Aufrufe“.

## 5.9.7 – Statuszähler „Mails verarbeitet“

- Web: Die Zusammenfassung auf `/status` nennt nach den offenen Vorgängen „Bisher 1.234 Mails
  verarbeitet, zuletzt am …“; der Abschnitt „Mails“ zeigt „Verarbeitet (abgeschlossen)“ und
  „Gespeichert (alle Zustände)“. Es gibt bewusst keine weitere Kachel.
- Telegram: `/status` beginnt mit „📊 Bisher 1.234 Mails verarbeitet.“; `/offen` bleibt unverändert.
- Gezählt werden Mails mit abgeschlossener Verarbeitung, auch irrelevante und Duplikate. Die Zahl
  wird bei jedem Aufruf aus dem Zustand berechnet; Neustarts zählen nichts doppelt, eine Mail in
  Neuanalyse zählt erst nach ihrem erneuten Abschluss wieder.

## 5.9.6 – Themenliste für breite Bildschirme

- Web: `/themen` nutzt ab 1024 px bis zu 1320 px Breite; die Bearbeitungsseiten bleiben schmal.
- Wörter in der Tabelle werden nur noch an Wortgrenzen umbrochen („Geltungsbereich“,
  „Ausschlüsse“ und „Bearbeiten“ bleiben ganz). Nur die technische Themen-ID darf beliebig umbrechen.
- Suchfeld, Statusauswahl, „Themen suchen“ und „Neues Thema“ stehen ab 720 px in einer
  Werkzeugzeile; die Kopfzeile der Bearbeiten-Spalte ist nur für Screenreader sichtbar.
- Mindestbreiten der Spalten gelten erst ab 1280 px, damit die Tabelle neben der Seitenleiste
  auch bei 1024 px nicht waagerecht scrollt.
- Browsertest der Bildvorschau an den seit 5.9.5 eingeklappten Quellbeleg auf Mobilgeräten angepasst.

## 5.9.5 – Quellbeleg je nach Bildschirmbreite

- Web: Ab 1024 px Breite (geteilte Ansicht und Detailseite) ist der Quellbeleg eines Vorschlags
  sofort aufgeklappt, für Termine und Aufgaben gleichermaßen. Eine Aufgabe aus einer reinen
  Textmail zeigt ihre Mail jetzt ebenfalls sofort.
- Auf schmalen Bildschirmen und ohne JavaScript ist er immer zunächst eingeklappt, auch bei
  Bildanhängen. Die Zusammenfassung nennt den Inhalt, etwa „(Mail von Schule, 2 Bilder)“.
- Ein späteres Verkleinern des Fensters klappt den gerade gelesenen Beleg nicht zu.

## 5.9.4 – Widersprüche in Telegram mit einem Klick auflösen

- Telegram: Widersprüche stehen als eigener Block mit allen Werten und ihrer Herkunft in der
  Nachricht; darüber hinaus gibt es je Wert eine Schaltfläche („18:30 Uhr behalten“,
  „20:30 Uhr übernehmen“).
- Die Schaltfläche führt denselben versionsgebundenen Befehl wie im Web aus; danach wird die neue
  Version zur Bestätigung vorgelegt. Angelegt wird nichts ohne diese Bestätigung.
- Die Quittung nennt Feld und gewählten Wert („Endzeit 20:30 Uhr übernommen; neue Version bitte
  separat bestätigen.“), in Telegram wie im Web.
- Wiederholte oder veraltete Schaltflächen ändern nichts und melden „veraltet“. Die Auswahl
  benötigt einen dauerhaften Callback-Token und übersteht Neustarts.

## 5.9.3 – Widersprüche im Web mit einem Klick auflösen

- Web: Widersprüche erscheinen auf der Vorschlagskarte als Gegenüberstellung beider Werte mit
  Herkunft. „… behalten“ bzw. „… übernehmen“ übernimmt den Wert mit einem Klick als neue Version;
  das Feld gilt danach als von dir festgelegt.
- Die Auswahl ist keine Freigabe: Die neue Version wird erneut vorgelegt und erst nach deiner
  Bestätigung angelegt. Formulare tragen CSRF-Token, Version und Idempotenzschlüssel; Sitzung,
  Version und Widerspruch werden bei Ausführung erneut geprüft.
- Veraltete Formulare melden „inzwischen geändert“ und ändern nichts; ein wiederholter Klick hat
  keine zweite Wirkung. Funktioniert ohne JavaScript.

## 5.9.2 – Widersprüche mit beiden Werten

- Widersprüche zusammengeführter Quellen nennen beide Werte und ihre Herkunft, etwa
  „Widerspruch bei der Endzeit: bisher 16:30 Uhr, laut Mail „Elternabend“ vom 08.11. 19:30 Uhr.
  Welche Endzeit soll gelten?“ statt „Widerspruch bei end: Angaben aus den Quellen vergleichen.“.
- Beginn und Ende bilden einen gemeinsamen Zeitraum; ein neuer Beginn ohne Ende übernimmt die
  bisherige Dauer. Vom Nutzer festgelegte Werte heißen „von dir festgelegt“.
- Die Werte werden typisiert als `Proposal.field_conflicts` gespeichert (bis zu drei Varianten),
  als Grundlage für die Auswahl per Klick ab 5.9.3. Ein vierter Wert führt zur Bitte, den
  Vorschlag zu bearbeiten.
- Ganztägig gegen zeitgebunden und Widersprüche zum festgelegten Datum nennen ebenfalls die Werte.
- Eine Bearbeitung oder Antwort, die das Feld ändert, erledigt den Widerspruch. Gespeicherte
  Vorschläge laden unverändert; das gespeicherte Format ist abwärtskompatibel erweitert.

## 5.9.1 – Lesbare Dauern in der Auswertung

- Auswertung: Dauern erscheinen in der passenden Einheit (`42,3 s`, `4 Min. 12 s`,
  `20 Std. 54 Min.`, `3 Tage 4 Std.`) statt als große Sekundenzahl. Die summierte
  Aufrufdauer nennt ab einer Minute die genauen Sekunden in Klammern.
- Gerundet wird vor der Wahl der Einheit; 59,96 s ergibt „1 Min.“.
- Planung 5.9 überarbeitet und Entscheidungen vom 12.11.2026 aufgenommen.

## 5.8.2 – Abnahme des Regellernens mit echtem Modell

- Vier Analysen „Alle bisherigen“ über die realen 187 Entscheidungen auf Kopien der Daten,
  mit dem Code von 5.7.7 und `deepseek/deepseek-v4.1-flash`. Kein Lauf erreichte das
  Ausgabelimit; drei lieferten beim ersten Versuch 2–3 gültige Änderungsvorschläge.
- Ein Lauf scheiterte zweimal an der Schemaprüfung. Der Grund ist nicht protokolliert, weil
  Antwortinhalte standardmäßig nicht geloggt werden.
- Messwerte: 25 875 Eingabetokens (119 Ablehnungen nur gezählt), 7 251–10 927 Ausgabetokens,
  davon 6 453–10 508 Reasoning, 0,9–2,1 Cent und 22–38 s je erfasstem Aufruf.
  `max_tokens: 16000` bleibt; 8000 hätte bei zwei der vier erfassten Aufrufe nicht gereicht.

## 5.8.1 – Anklickbare Statuskennzahlen

- Die vollständigen Statuskacheln „Offene Vorschläge“, „Relevanzfragen“, „Mails mit Fehler“
  und „Wartende Web-Aktionen“ sind per Klick, Touch und Tastatur erreichbar.
- Eigene Übersichten trennen Vorschläge, Relevanzfragen und die wartenden Web-Aktionen;
  Mailfehler öffnen die vorhandene Mailübersicht mit aktivem Fehlerfilter.
- Verknüpfungen führen zu den einzelnen Vorgängen. Leerzustände und manuelles Aktualisieren
  sind vorhanden. Fremde wartende Verwaltungsaktionen zeigen keine privaten Inhalte.
- Das Öffnen einer Statusübersicht führt keine Aktion aus; Bestätigungen bleiben erforderlich.

## 5.8.0 – Verlässliche Vorschauen und kompakte Bedienung

- Regellernen: gesonderter beständiger Prüfstand aus bearbeiteten Feldern oder YAML;
  die ausdrückliche Übernahme verwendet ausschließlich diesen Stand. Ersetzte oder
  veraltete Vorschauen werden abgelehnt; Wiederholungen bleiben idempotent.
  „Weiter bearbeiten“ erhält Auswahl, Feldwerte und YAML.
- Kostenschätzung: Eingaben und Auswahl bleiben erhalten, auch bei Fehlern. Ordner
  des gewählten Postfachs sind auswählbar; „Ordner laden“ funktioniert ohne JavaScript
  und startet keinen Abruf. Modelle und manuelle Preisannahmen werden benannt.
- Themeneditor: deutsche Fehler, Feld-/Hilfsverknüpfung und fokussierte Zusammenfassung;
  kompakte Feldgruppen. Themenkatalog und Vorschlagskarten benötigen mobil weniger Platz.
- Offene Regelvorschläge stehen vor einer neuen Analyse. Lernübersicht mit korrektem
  Erstzustand und lesender Aktualisierung; Einstellungen mit Alt-Neu-Vergleich und
  konkreter Wirkung; leere Werte heißen „nicht gesetzt“. Statuszusammenfassung trennt
  Browserverbindung von Dienstprüfungen; aktuelle Abruffehler bleiben unmittelbar sichtbar.
- Zuordnungs- und Ablehnungsentscheidungen erläutern ihre Folgen. Keine Änderung an
  erforderlichen Bestätigungen für externe Schreibaktionen.

## 5.7.7 – Regellernen mit kleiner, verlässlicher KI-Antwort

- Behoben: „Aus Entscheidungen lernen“ scheiterte im Betrieb auch mit `max_tokens: 16000`
  am Ausgabelimit. Das Modell musste je Vorschlag das vollständige Thema mit allen Beispielen
  zurückschreiben. Jetzt liefert es nur die Änderungen (`add_examples`, `remove_examples`,
  `add_exclusions`, `remove_exclusions`, `name`, `description`, `enabled`; höchstens
  10 Vorschläge). Mailhelp setzt das vollständige Thema aus der aktuellen Datei zusammen
  und prüft es wie bisher. Nicht zusammensetzbare Antworten erhalten die vorhandene
  begrenzte Schemareparatur.
- Behoben: Nach einem Abbruch am Ausgabelimit wurde dieselbe Anfrage wiederholt. Jetzt folgt
  genau ein verkleinerter Versuch (`output_token_retry`: knapper Prompt, höchstens
  5 Vorschläge, halbe Belegmenge).
- Behoben: Abgeschnittene Antworten wurden ohne Tokenverbrauch protokolliert. Das KI-Protokoll
  nennt jetzt für jeden KI-Schritt `token_usage`, `completion_tokens`, `reasoning_tokens`,
  Kosten sowie Länge und Hash der Teilantwort, nie deren Text. Die Kostenstatistik erfasst
  damit auch abgeschnittene Aufrufe.
- Geändert: Die Eingabe wird verdichtet. Korrekturen, Relevanzabweichungen und „bereits
  erledigt“ gehen vollständig hinein. Wiederholte Ablehnungen gehen als Anzahl je
  Themenkombination hinein, mit höchstens 5 gekürzten Beispielen. Themen ohne Belege gehen
  nur mit Kennung, Name und Beschreibung hinein. Die Prüfansicht nennt die nur gezählten
  Ablehnungen.
- Geändert: Die Fehlermeldung zum Ausgabelimit empfiehlt nicht mehr „weniger Entscheidungen“.

## 5.7.6 – Regellernen: Ausgabelimit, Fehlerursachen und Auswahl der Entscheidungen

- Behoben: Die Analyse „Aus Entscheidungen lernen“ scheiterte mit dem echten Modell, weil
  `max_tokens: 4000` schon vor der ersten Antwortzeile aufgebraucht war. Der Schritt
  `decision_rule_learning` erhält 16000 Tokens (`prompts.yaml` und mitgelieferte Vorlage).
- Behoben: Ein Fehlschlag zeigte nur „Analyse nicht abgeschlossen …“. Seite und
  Anwendungsprotokoll (`rule_learning`/`analysis_failed`) nennen jetzt die Ursache, z. B.
  das Ausgabelimit, eine unbrauchbare Anbieterantwort oder eine abgelaufene Sitzung –
  ohne Mailinhalte, Belege oder Zugangsdaten.
- Behoben: Es wurde nur das letzte Megabyte des Entscheidungsprotokolls gelesen; bei realen
  Einträgen von rund 20 KB waren das nur etwa 50 Entscheidungen. Jetzt wird das ganze
  Protokoll gelesen (Schutzgrenze 50 MB bzw. 10 000 Zeilen).
- Neu: Beim Start wählbar „Nur neue Entscheidungen seit der letzten Analyse“ (höchstens 100,
  Standard) oder „Alle bisherigen verwertbaren Entscheidungen“ (höchstens 500). Beide zeigen
  ihre Anzahl; die Zusammenfassung nennt die Auswahl und wie viele ältere Belege die
  Nutzlastgrenze ausgelassen hat. Bereits analysierte Entscheidungen werden bis zu 10 000 IDs
  gemerkt.

## 5.7.5 – Abnahme und Release 5.7 (S6)

- Gesamtabnahme von Version 5.7 (S1–S5) mit vollständigem Python-, Last- und Browserprüfpfad.
- Browser-Coverage: Die Prüfung der Themensuche sammelt die Skriptabdeckung vor dem Wechsel auf
  die Bearbeitungsseite; zuvor ging die Abdeckung des Sofortfilters mit dem Dokument verloren.
- Keine Verhaltensänderung gegenüber 5.7.4.

## 5.7.4 – Dokumentation, Hilfe und Suche (S5)

- Bedienungsanleitung: „Aus Entscheidungen lernen“ steht jetzt im Kapitel zum Lernen, zusammen
  mit Lernübersicht, Lernlauf und Lernbestand; Seitenübersicht um Lernen und Themen ergänzt.
- Hilfebestand neu erzeugt. Fragen wie „Wo finde ich das Regellernen?“, „Was zeigt die
  Lernübersicht?“ oder „Wie bearbeite ich ein Thema?“ erreichen die passenden Abschnitte.
- Einstellungssuche: „Regellernen“ und „Lernübersicht“ als Synonyme; „Thema bearbeiten“ findet
  die Themenseite.

## 5.7.3 – Einheitliche Gestaltung der Lernseiten (S4)

- Gemeinsamer Vergleich „bisher/neu“ für Themenvorschau und Regellernen: nur geänderte
  Felder offen, Beispiele und Ausschlüsse zeilenweise als „+ neu“ oder „− entfernt“
  markiert, unveränderte Felder eingeklappt. Markierungen stehen als Text, nicht nur als Farbe.
- Regellernen: Zusammenfassung mit Anzahl je Art und Sprunglinks, Auswahl im Kopf jeder
  Vorschlagskarte, kurze Belegliste (Betreff, Entscheidung, Datum) mit aufklappbarem Auszug
  und eine feste Aktionsleiste mit „n von m Vorschlägen ausgewählt“.
- Lernlauf: Startformular in Schritte gegliedert (Postfach und Ordner, Umfang, Kosten und
  Budget, Schätzung); verfügbare Ordner stehen direkt unter dem Ordnerfeld.

## 5.7.2 – Themenbearbeitung mit Vorschau (S3)

- Eigene Bearbeitungsseite je Thema mit deutschen Beschriftungen, Kurzhilfe, Schalter
  „Aktiv“ und einem Eintrag je Zeile; leere Zeilen werden ignoriert.
- „Änderung prüfen“ zeigt bisherige und neue Regel mit markierten Feldern. Erst dort wird die
  Änderung ausdrücklich bestätigt und als AdminCommand eingereiht; ohne Änderung gibt es
  nichts zu bestätigen.
- Neue Themen erhalten eine aus dem Namen vorgeschlagene ID; bestehende IDs bleiben fest.
- Feldfehler stehen am Feld, Eingaben bleiben erhalten; Dateikonflikte bieten „Neu laden“.
- Vorschauen gehören der Websitzung, sind versioniert, verfallen nach 24 Stunden und
  autorisieren keinen Schreibzugriff. Doppelte Bestätigungen führen zur selben Aktion.

## 5.7.1 – Kompakte Themenübersicht (S2)

- Themen als Tabelle bzw. mobile Karten statt vollständiger Formularstapel; Reiter,
  Anzahlen, Status, Geltungsbereich, Beispiele/Ausschlüsse und kurze Beschreibung.
- Serverbasierte Suche und Filter funktionieren ohne JavaScript; mit JavaScript wird
  die vollständig geladene Liste sofort gefiltert. Neue und bestehende Themen haben eigene Seiten.
- Ausstehende Themenbefehle werden angezeigt; deaktivierte Themen stehen am Ende.
- Vorgezogene Grundlagen aus S3: Regressionen für verlorene Postfachbereiche und beim
  Speichern zerlegte Semikolons behoben. Bestehende Bereiche werden aus der Datei erhalten;
  neue Formulare verwenden einen Eintrag je Zeile. Der bestehende AdminCommand-Schreibpfad bleibt.

## 5.7.0 – Gemeinsame Lernübersicht (S1)

- `/lernen` bündelt beide Lernfunktionen mit Zweck, aktuellem Stand, Kennzahl und
  eingeklapptem Kostenhinweis; das Öffnen startet keinen Modellaufruf.
- Lernlauf unter `/lernen/postfach`, Regellernen unter `/lernen/entscheidungen`;
  gemeinsamer Seitenkopf, Rückweg, aktives Menü und Hilfschat auf allen Lernseiten.
- Alte GET-Adresse wird dauerhaft weitergeleitet. Alte POST-Formulare führen nichts
  aus und verlangen eine erneute Bestätigung auf der aktualisierten Seite.
- Suchkatalog und Anleitungen kennen die neuen Wege; die Themenverwaltung verlinkt sie.
- Öffentliche Analysemetadaten und Startdatum bleiben für Statusanzeigen erhalten;
  private Belege anderer Sitzungen erscheinen nicht in der Übersicht.

## 5.6.0 – Themenregeln aus Entscheidungen lernen

- Begrenzte Auswertung des bestehenden Entscheidungsprotokolls mit getrennten Signalen
  für Ablehnung, Korrektur, Relevanzabweichung und positive „bereits erledigt“-Beispiele.
- Optionaler Prompt `decision_rule_learning`, aktive Modellroute und bestehende Budgets;
  Modellaufrufe erst nach authentifizierter, ausdrücklicher Kosten- und Datenfreigabe.
- Neue Seite `/themen/lernen`: Alt-Neu-Vergleich, Belege, Begründung, bearbeitbare Felder
  und optionales vollständiges Themen-YAML; Übernahme nur ausgewählter Vorschläge.
- Strikte Gesamtvalidierung beider Themendateien, unveränderte bestehende IDs und
  Postfachbereiche, Versions-/Hashprüfung, CSRF und idempotente Bestätigung.
- Dauerhaftes Übernahmejournal und atomarer Austausch je Datei; Wiederaufnahme nach
  Schreibabbruch ohne Modellwiederholung und ohne Überschreiben fremder Änderungen.
- Nach Ablauf eines Analyseauftrags werden private Belege entfernt; seine Revision bleibt
  erhalten, damit alte kostenpflichtige Startbestätigungen nicht erneut gültig werden.
- Verspätete KI-Antworten ersetzen keinen neueren Auftrag derselben Sitzung; vor dem
  Speichern werden Eigentümer, Status und Auftragsversion verglichen.
- Regressionstests für wiederholte Webbestätigung, beschädigte UTF-8-Protokollzeilen,
  Geheimnisentfernung beim Kürzen der Nutzlast und getrennte Formularbeschriftungen;
  Browserabläufe auf Desktop und schmalen Ansichten, auch ohne JavaScript.


## 5.5.7 – Hilfschat mit echtem Modell geprüft und abgesichert

Vier Läufe mit je 10 Fragen gegen `deepseek/deepseek-v4.1-flash` (insgesamt 41 Anfragen, etwa
0,04 USD; Berichte unter `quality-reports/help-chat-5.5.*-2026-11-11*.json`) zeigten:

- Behoben: Das Modell schickt Markdown nie mit Zeilenumbrüchen. Eine Überschrift verschluckte
  so alle Schritte, Listen erschienen nicht. Der Renderer stellt einzeilige nummerierte Listen
  (1., 2., 3. … in Folge) und an Überschriften angehängten Text wieder her; Daten wie „3. Mai“
  und Codeblöcke bleiben unverändert.
- Behoben: Bei Abschnittstiteln mit Versionsangaben geriet das Modell in eine Endlosschleife
  („3.0+ / 5.3+ / …“) bis zum Tokenlimit. Der Prompt verbietet Überschriften und
  Versionsangaben aus Titeln; eine sich wiederholende Antwort wird abgewiesen statt angezeigt.
- Behoben: Antworten ohne `source_ids` und `short_answer`. Der Prompt verlangt alle Felder; eine
  Antwort ohne Quellen (außer einer Rückfrage) wird abgewiesen und im Betrieb einmal korrigiert.
- `settings_help.max_tokens` von 1500 auf 3000 erhöht.
- Anleitung Lernmodus: Terminalbefehl als Codeblock (stand vorher in einer umbrochenen Codezeile).
- Ergebnis des letzten Laufs: 9 von 10 Antworten erfüllen alle Anforderungen (Quellen,
  Kurzantwort bis 300 Zeichen, Formatierung, richtige Bezeichnungen, keine behaupteten Aktionen);
  eine wurde vom Validator abgewiesen (im Betrieb folgt dann ein Korrekturversuch).

## 5.5.6 – Formatierte Chatantworten und Hilfe zur Lernfunktion

- Behoben: Der Hilfschat konnte Fragen zur Lernfunktion nicht beantworten. Die freigegebenen
  Anleitungen beschrieben den Lernmodus nur als zwei Einstellungen, und Wörter wie
  „Lernfunktion“, „lernt“ oder „Lernen“ fanden keinen Abschnitt. Neu: Anleitung **Lernmodus
  (Lernfunktion)** in `docs/Bedienung.md` (Lernlauf starten, Kosten und Budget, Ergebnis prüfen
  und übernehmen, Terminal, Einstellungen, Lernbestand) und eine Synonymgruppe für Hilfschat und
  Einstellungssuche (Regressionstests mit sieben typischen Fragen).
- Behoben: Antworten erschienen als unformatierter Fließtext. `settings_help` liefert `answer`
  und `short_answer` jetzt als Markdown; das Fenster zeigt Absätze, nummerierte Schritte,
  Aufzählungen, **fett**, *kursiv*, `Code`, Zwischenüberschriften und Codeblöcke formatiert an.
- Sicherheit: Ein eigener, kleiner Renderer (`helpdocs/markdown.py`) maskiert zuerst den ganzen
  Text und erzeugt nur diese Elemente; HTML, Bilder und Links der KI-Antwort werden nie zu Markup
  (Links zeigen nur ihren Text). Unterstriche formatieren nicht, damit Einstellungsschlüssel
  erhalten bleiben. Kurzantworten werden aus dem Text ohne Markdown-Zeichen abgeleitet.
- Eigene `prompts.yaml`: Die Formatierungsregeln stehen im Schritt `settings_help` der
  mitgelieferten Vorlage; ältere Prompts liefern weiter Fließtext, der als Absatz erscheint.

## 5.5.5 – Abnahme und Release 5.5 (Planung 5.5, S6)

- Releasebericht [docs/archiv/Release-5.5.md](docs/archiv/Release-5.5.md) mit allen Schritten 5.5.0–5.5.4,
  Abweichungen vom Plan, Upgrade, Rückkehr, Nachweisen und Grenzen; Planung 5.5 abgeschlossen.
- Browsertests: Wartebedingungen als Funktionen (die Inhaltsrichtlinie der Seite verbietet
  `eval`, das Playwright für wiederholt geprüfte Ausdrücke braucht); Größentest wartet auf das
  Anpassen nach einer Bildschirmänderung.

## 5.5.4 – Kurze Chatantworten (Planung 5.5, S5)

- Der Schritt `settings_help` liefert zusätzlich `short_answer` (Kernaussage in 1–2 Sätzen,
  höchstens 300 Zeichen) im selben Aufruf: keine zusätzlichen Kosten oder Wartezeit.
- Das Fenster zeigt die Kurzantwort; **Ausführliche Antwort anzeigen** klappt die vollständige
  Antwort auf (natives `<details>`, ohne JavaScript bedienbar). Fehlt eine verwendbare Kurzantwort
  (eigenes Prompt ohne das Feld, zu lang, Verlauf von vor 5.5.4), leitet Mailhelp den ersten Satz
  ab. Eigene Hinweise wie „kein passender Abschnitt“ erscheinen immer vollständig.
- Die Kurzantwort wird wie die Antwort um bekannte Zugangsdaten bereinigt gespeichert.
- Eigene `prompts.yaml`: Das neue Feld ist optional; zum Übernehmen den Absatz „Antworte nur als
  JSON …“ aus der mitgelieferten Vorlage in `settings_help` kopieren.

## 5.5.3 – Fenstergröße am Rand ändern (Planung 5.5, S4)

- Das Chatfenster lässt sich an allen vier Rändern und Ecken größer und kleiner ziehen; der
  Mauszeiger zeigt die Richtung (`ew-`, `ns-`, `nwse-`, `nesw-resize`). Die gegenüberliegende
  Kante bleibt stehen. Grenzen: mindestens 280 × 180 Pixel, höchstens bis 8 Pixel vor den
  Bildschirmrand bzw. bis über die untere Navigation.
- Per Tastatur ändern Umschalt+Pfeiltasten auf dem fokussierten Titel die Größe.
- Die Größe bleibt im Tab gespeichert (`width`, `height`); ein kleinerer Bildschirm begrenzt
  sie, ein ungültiger gespeicherter Wert führt zur Standardgröße. Ohne JavaScript gilt die
  feste Standardgröße.

## 5.5.2 – Leseposition im Hilfschat (Planung 5.5, S3)

- Das Chatfenster merkt sich die Leseposition des Gesprächs im Tab (`sessionStorage`, Feld
  `scroll`) und stellt sie nach Seitenwechsel, Neuladen, erneutem Öffnen und der Rückkehr aus
  einer Dokumentationsquelle wieder her. Wer am Ende liest, folgt neuen Antworten; wer weiter
  oben liest, bleibt dort. „Chat leeren“ beginnt oben; ein ungültiger gespeicherter Wert auch.
- Behoben: Das Öffnen fokussierte das Fragefeld und scrollte dabei ans Ende des Verlaufs.
- Behoben: Bestätigungsformulare lagen immer über dem Hilfschat, auch bei geschlossenem
  Fenster. Auf dem Handy verdeckte die Themenseite so den Schließen-Knopf und danach das
  Chatsymbol. Jetzt liegen nur noch die Schaltflächen solcher Formulare und nur bei geöffnetem
  Fenster darüber (Regressionstest im Browser).

## 5.5.1 – Kostenhinweis eingeklappt (Planung 5.5, S2)

- Der Kosten- und Datenschutzhinweis unter dem Fragefeld belegt nur noch eine Zeile
  **Kostenpflichtig**; Klick oder Eingabetaste klappt den vollständigen Hinweis auf. Er bleibt
  ohne JavaScript bedienbar und ist im Ruhezustand nie geöffnet (Tests im Browser und Python).

## 5.5.0 – Hilfschat: Schlüssel über HTTP, aufgeräumte Bedienelemente (Planung 5.5, S1)

- Behoben: Beim Aufruf über `http://` im Heimnetz (kein sicherer Kontext) zeigte das Chatfenster
  „crypto.randomUUID is not a function“, und der Entwurf wurde nicht gesichert. Schlüssel entstehen
  jetzt über `crypto.randomUUID`, sonst `crypto.getRandomValues`, sonst eine Zufallsfolge
  (Regressionstests im Browser für beide Fälle).
- Die vier Pfeilschaltflächen zum Verschieben entfallen. Das Fenster wird an der Kopfzeile
  gezogen; per Tastatur verschiebt der fokussierte Titel es mit den Pfeiltasten.
- „Antwort prüfen“ und „Entwurf behalten“ entfallen. Der Entwurf wird beim Tippen gesichert;
  ohne JavaScript erscheinen neue Antworten beim nächsten Seitenaufruf.
- Anleitungen, Fehlerhilfe, Spezifikation und ausgelieferter Hilfebestand angepasst.

## 5.4.1 – Abschluss der Hilfschat-Überarbeitung und Korrekturen aus der 5.3-Prüfung

- Regressionen behoben: Leeren entfernt Fragen und Feldbezüge auch aus gespeicherten
  Aufträgen; zuvor geleerte Altbestände werden beim Start bereinigt. Inhaltsfreie
  Idempotenznachweise bleiben erhalten, damit alte Anfragen nicht erneut gesendet werden.
- Deaktivierung, gültige Sitzung und Chatversion werden unmittelbar vor jedem Modellversuch
  einschließlich Antwortkorrekturen erneut geprüft. Wartende Fragen starten nach dem
  Ausschalten keinen Aufruf mehr.
- Die gemeinsame Live-/Formularsuche umfasst auch Datei-, Einrichtungs-, Postfach-, IServ-
  und Zielprofileinstellungen. Texte und sichere Dokumentationsziele werden aus der
  geprüften Referenz erzeugt und mit dem Paket ausgeliefert.
- Echte Prozessabbrüche vor, während und nach einer Chatantwort mit zwei frischen
  Neustarts geprüft; keine automatischen Wiederholungen kostenpflichtiger Aufrufe.
- Der vollständige Qualitätslauf prüft Last-/Zeitgrenzen separat ohne Messaufwand durch
  parallele Coverage-Erfassung; die harte 100-%-Zeilen-/Branch-Prüfung bleibt bestehen.
- Behoben: Die Abmeldung unter **Geräte** („dieses Gerät“ oder „Alle Geräte abmelden“) ließ den
  privaten Chatentwurf im Browserspeicher zurück. Formulare, die die eigene Sitzung beenden,
  löschen ihn jetzt schon beim Absenden; das Abmelden eines anderen Geräts nicht (Regressionstests).
- Behoben: Ein Sprung zu einer Einstellung derselben Seite (Live-Suchtreffer, Einstellungsverweis
  im Chat) löste `popstate` aus und lud die ganze Seite neu; ungespeicherte Eingaben gingen
  verloren. Neu geladen wird nur noch bei einem History-Schritt zu anderem Inhalt (Regressionstest).
- Browsertests: Navigationen werden nicht mehr im Browser abgefangen (das blockierte die
  Testumgebung); die Abdeckung vor einer Navigation erfasst `navigate_collected` serverseitig.

## 5.4.0 – Hilfschat im Fenster über den Einstellungen

- Chatsymbol und „Dazu fragen“ öffnen ein kleines, verschiebbares Fenster auf der aktuellen
  Einstellungsseite. Öffnungszustand, Position und Frageentwurf bleiben beim Suchen,
  Bereichswechsel, Bestätigen, Speichern und Neuladen erhalten. Nur ausdrückliches Schließen
  blendet es aus; Chat leeren verwirft Inhalte und hält es geöffnet.
- Antworten, Fehler und Dokumentationsquellen erscheinen im Fenster. Der bisherige
  Vollseiten-Reload nach einer Antwort entfällt; bearbeitete Einstellungswerte und Fokus
  bleiben erhalten. Aufträge werden nach Seitenwechseln gelesen, nicht erneut gesendet.
- Authentifizierte, versionsgeprüfte und idempotente Zustandsaktionen bieten einen Fallback
  ohne Browserspeicher und ohne JavaScript; Entwürfe lassen sich ausdrücklich behalten.
  Alte `/hilfe`-Links führen zu den Einstellungen mit geöffnetem Fenster.
- Regressionstests für bisherigen Seitenwechsel, Fensterverlust und Antwort-Reload;
  Anleitungen und ausgelieferte Hilfedokumentation aktualisiert. [Release 5.4](docs/archiv/Release-5.4.md).

## 5.3.13 – Beenden und Neustart nach Ablehnung wieder möglich

- Behoben: Nach einem Neustart über die Weboberfläche führten **Mailhelp beenden** und
  **Mailhelp neu starten** nur zur Meldung „nicht bestätigt oder Anforderung veraltet“, ohne
  Grund und ohne Weg nach vorn. Eine abgelehnte Bestätigung nennt jetzt den Grund und zeigt bei
  einer Bestätigung von einem früheren Start oder einer unvollständigen Bestätigung sofort eine
  neue, an den laufenden Prozess gebundene Bestätigung (Regressionstests).
- Das Protokoll enthält bei jeder Ablehnung `stop_refused` mit festem Grundcode
  (`stale_process`, `unconfirmed`, `invalid_key`, `unauthorized`, `already_requested`); ohne
  gültige Sitzung oder bei bereits laufendem Stopp gibt es keine neue Bestätigung.

## 5.3.12 – Chatsymbol für den Hilfschat

- Auf allen Einstellungsseiten (`/einstellungen…` und `/themen`) öffnet ein rundes Chatsymbol
  unten rechts den Hilfschat **Hilfe zu Einstellungen**. Auf dem Handy liegt es über der unteren
  Leiste, im Druck entfällt es; es funktioniert ohne JavaScript und ist für Screenreader als
  „Hilfschat öffnen“ benannt. Auf der Hilfeseite selbst und in anderen Bereichen erscheint es nicht.
- Behoben vor der Auslieferung: Unter 720 Pixel Breite blendete die allgemeine Regel für
  Navigationssymbole das Symbol im Knopf aus (Regressionstest im Browser).

## 5.3.11 – Abnahme und Release 5.3 (Planung 5.3, Schritt H12)

- Release-Bericht [docs/archiv/Release-5.3.md](docs/archiv/Release-5.3.md) mit allen Änderungen 5.3.0 bis 5.3.10,
  Einrichtung, Upgrade, Rückkehr, Nachweisen und Grenzen; Planung 5.3 ist abgeschlossen.
- Abnahme unter Windows 11: 100 % Zeilen- und Branch-Abdeckung, Browser-Gesamtsuite 351 von 351,
  Live-Suche unter 300 ms, Lasttests, Ruff, mypy, Prompt-Gate, Inventur- und Hilfebestandsprüfung,
  Paketprüfung. Offen und benannt: Linux/Docker (nicht verfügbar) und die Bewertung echter
  Modellantworten (Freigabe erforderlich); der Chat ist eine eigene Seite statt eines
  Seitenbereichs.
- Das Quellarchiv enthält Planung, Release-Bericht, Prüfbericht und alle aktuellen Anleitungen.

## 5.3.10 – Abnahmematrix, Fragenkorpus und Paketbetrieb (Planung 5.3, Schritt H11)

- Synthetischer Fragenkorpus mit 40 Fällen (Einstellungen, Einrichtung, Fehler, fehlende Quellen,
  Manipulationsversuche) und deterministischer Prüfung der Kontextauswahl und des Quellenvertrags;
  die Qualität echter Modellantworten ist damit ausdrücklich nicht gemessen.
- Bessere Kontextauswahl: Vergleich über Wortstämme, Synonyme zählen nicht zur Länge der Frage,
  seltene Fachwörter (ab acht Buchstaben, höchstens drei Abschnitte) gelten als Bezug, neue
  Synonyme für Rückkehr, Sicherung, Neustart und Ruhezeiten; einzelne häufige Wörter reichen
  weiterhin nicht.
- Paketbetrieb: Ein entpacktes Wheel liefert Hilfebestand und Suche außerhalb des Checkouts.
- Prüfbericht mit der vollständigen Abnahmematrix und ihren Nachweisen und Grenzen.

## 5.3.9 – Hilfschat in der Weboberfläche (Planung 5.3, Schritt H10)

- Neue Seite **Hilfe zu Einstellungen** (`/hilfe`), erreichbar über die Einstellungsübersicht und
  über „Dazu fragen“ an jeder Einstellung und jedem Treffer der Sofortsuche (mit Bezug auf die
  Einstellung). Antworten erscheinen als Text mit den verwendeten Dokumentationsabschnitten und
  Einstellungen als Links, die der Server selbst erzeugt; Abschnitte einer früheren
  Dokumentationsfassung werden nicht mit neuen Inhalten verlinkt.
- Ohne JavaScript nutzbar: Frage senden, „Antwort wird vorbereitet“ mit automatischem Neuladen,
  Fehler- und Unterbrechungsmeldungen, **Chat leeren**. Mit JavaScript fragt die Seite stattdessen
  den Status ab (`GET /api/hilfe/auftrag/<id>`, nur eigene Sitzung).
- Absenden mit Sitzung, CSRF, Chatversion und Idempotenzschlüssel; Ablehnungen mit passendem
  Status (Konflikt, zu viele Fragen, ausgelastet, veraltet). Vor dem Absenden steht sichtbar, was an
  den KI-Anbieter geht.
- Einstellungsreferenz: Abschnitt „Hilfschat“ mit Quellen, Grenzen, Datenschutz, Kosten,
  Aufbewahrung und Ablauf.

## 5.3.8 – Sitzungsgebundener Hilfschat-Dienst (Planung 5.3, Schritt H9)

- Neuer Dienst `mailhelp.helpdocs.chat`: Fragen werden nur durch ausdrückliches Absenden zu
  Aufträgen (`queued`, `running`, `completed`, `failed`, `interrupted`, `cancelled`), gebunden an die
  Sitzung (gespeichert unter einem Hash, nie die Sitzungskennung), mit Chatversion und
  Idempotenzschlüssel: derselbe Schlüssel mit gleicher Frage liefert denselben Auftrag, mit anderer
  Frage einen Konflikt.
- Grenzen: eine laufende Frage je Chat, `help_chat.requests_per_minute_per_session`, höchstens acht
  wartende Fragen für alle Sitzungen, zwei Worker-Threads; Modellaufrufe laufen außerhalb aller
  Zustandssperren, die Sitzung wird unmittelbar davor erneut geprüft.
- Ohne passende Dokumentation antwortet der Chat lokal ohne KI-Aufruf; fehlender Hilfebestand oder
  fehlender Schritt `settings_help` ergeben einen Einrichtungshinweis; Budget-, Anbieter- und
  Antwortfehler enden in festen, sicheren Meldungen.
- „Chat leeren“ erhöht die Chatversion; spätere Antworten älterer Fragen werden nicht angehängt.
  Nach einem Neustart sind offene Fragen „unterbrochen“ und werden nie automatisch erneut
  gesendet. Chats beendeter Sitzungen und solche ohne Aktivität seit 24 Stunden werden gelöscht.
- Bekannte Geheimnisse aus `.env` werden vor Übertragung und Speicherung entfernt.
- Neue Einstellungen `help_chat.enabled`, `max_question_chars`, `max_context_bytes`,
  `requests_per_minute_per_session` (Bereich „KI und Auswertung“, im laufenden Betrieb wirksam).
- Kontextauswahl: Einstellungsbezüge aus dem Verlauf zählen nur, wenn die neue Frage dazu passt.

## 5.3.7 – Hilfeschritt über die aktive KI-Anbindung (Planung 5.3, Schritt H8)

- Neuer optionaler Prompt-Schritt `settings_help` in `prompts.yaml` (und in den Paketvorgaben).
  Er verwendet über die neue, validierte Routenreferenz `model_route: action_router` dasselbe
  Modell und dieselbe Anbieterroute wie die Mailabfragen, mit eigenen Parametern (bis 1500
  Ausgabetokens, geringer Begründungsaufwand). Im Ollama-Modus gilt das aktive lokale Modell.
  Aufrufzähler, Budget, Wiederholungen und Antwortkorrekturen sind die vorhandenen.
- Strukturierte Antwort (`answer`, `source_ids`, `setting_ids`, `needs_clarification`): Quellen nur
  aus den übergebenen Abschnitten, Einstellungen nur aus dem Katalog; alles andere zählt als
  ungültige Antwort und nutzt höchstens die vorhandenen Korrekturversuche.
- Kein Einfluss auf vorhandene Mails: Der Fingerprint der Mail-Analyse ist mit und ohne den
  Schritt identisch; eine nicht genutzte Routenreferenz wird nicht gespeichert. Das Prompt-Gate
  und die eingefrorene Qualitätsgrundlage 5.1 bewerten `prompts.yaml` ohne den Hilfeschritt, weil er
  nie eine Mail sieht; beide Grundlagen bleiben unverändert gültig.
- Eigene `prompts.yaml`: Der Schritt wird nicht still eingefügt; ohne ihn bleibt der übrige Betrieb
  unverändert, der Hilfschat (ab 5.3.8) nennt dann einen Einrichtungshinweis. Zum Übernehmen den
  Block `settings_help` aus der mitgelieferten `prompts.yaml` kopieren.

## 5.3.6 – Geprüfte Dokumentation als Hilfebestand (Planung 5.3, Schritt H7)

- Die freigegebene Dokumentation (Einstellungsreferenz und die sechs Anleitungen; keine Planungen,
  Release-Berichte oder privaten Dateien) wird mit `python -m devtools.help_index` reproduzierbar
  in Abschnitte zerlegt und als Paketressource `mailhelp/helpdocs` mit Versionsmanifest
  (Anwendungsversion, Revision, Quellen-Prüfsummen) ausgeliefert; `--check` und ein Buildtest
  stellen sicher, dass der Bestand den Quellen entspricht und im Wheel steckt.
- Lokaler Leser unter `/hilfe/dokumentation` (nur angemeldet): alle Abschnitte ohne KI und ohne
  Repository erreichbar. Ein fehlender, beschädigter oder fremder Bestand wird verständlich
  gemeldet; Einstellungen und Suche funktionieren weiter.
- Deterministische Kontextauswahl für den Hilfschat: höchstens sechs Abschnitte innerhalb eines
  Bytebudgets, Vorrang für genannte Einstellungen, Anschlussfragen über den Verlauf; ein einzelnes
  gemeinsames Wort reicht nie für einen Zusammenhang.
- Neuer Abschnitt „Speichern, Aktivieren, Neuladen und Neustart“ im Betriebsdokument.

## 5.3.5 – Anleitungen für Ziele, Bedienung, Fehlerbehebung und Betrieb (Planung 5.3, Schritt H6)

- Neue Anleitungen [Kalender und Aufgaben verbinden](docs/Ziele-einrichten.md) (alle Anbieter mit
  Fähigkeiten, Zugängen, Kennungen und Grenzen; Konto, Zielprofil und Kalender-ID erklärt),
  [Bedienung](docs/Bedienung.md), [Fehler beheben](docs/Fehlerbehebung.md) und
  [Betrieb und Update](docs/Betrieb.md).
- Korrigiert: Die Ersteinrichtung nannte eine Schaltfläche „Bestätigen“; in der Weboberfläche
  heißt sie „Als Aufgabe anlegen“ bzw. „Im Kalender anlegen“.
- Die Funktionsinventur verweist jede Seite auf ihre Anleitung; der Linktest umfasst alle sechs
  Anleitungen. Der Prüfbericht nennt Umfang und Grenzen der Verständlichkeitsprüfung.

## 5.3.4 – Anleitungen Ersteinrichtung und Konten verwalten (Planung 5.3, Schritt H5)

- Neue Anleitung [docs/Ersteinrichtung.md](docs/Ersteinrichtung.md): Installation unter
  Windows 11 und Linux, Docker-Weg, Terminal-Code, Koppeln, die fünf Schritte des Assistenten mit
  den tatsächlichen Feld- und Schaltflächennamen, Verbindungen prüfen, gespeicherten und aktiven
  Stand erkennen, ein erster Testfall mit geprüfter Eintragung und Fehlerhilfe.
- Neue Anleitung [docs/Konten-verwalten.md](docs/Konten-verwalten.md): weiteres Postfach,
  Zuordnung zu einem anderen Kalender, Regeln je Postfach, IServ, weitere Zielprofile sowie Ändern,
  Deaktivieren und Entfernen mit Wirkung und Fehlerhilfe.
- Ein Test prüft, dass jede fett genannte Bedienbezeichnung in der Anwendung existiert und jeder
  Link samt Anker auflöst. Das README verweist auf die aktuellen Anleitungen; Release-Berichte
  sind als Historie gekennzeichnet. Der Docker-Weg ist nicht nachvollzogen (Docker nicht verfügbar).

## 5.3.3 – Live-Suche in den Einstellungen (Planung 5.3, Schritt H4)

- Beim Tippen erscheinen ab dem ersten Zeichen bis zu zehn Treffer direkt unter dem Suchfeld,
  auf der Übersicht und jetzt auch auf jeder Bereichsseite; mehr Treffer über „Alle … Ergebnisse
  anzeigen“. Kein Klick, kein Neuladen, kein Verlaufseintrag je Buchstabe, kein KI-Aufruf.
- Suche 150 ms nach der letzten Eingabe; neue Eingaben brechen die vorige Anfrage ab, verspätete
  Antworten werden verworfen; Leeren entfernt Treffer sofort; während einer Eingabekomposition
  (IME) wird nicht gesucht. Eine `aria-live`-Ansage nennt Trefferzahl oder Fehler; bei einem
  Fehler bleibt „Suchen“ nutzbar.
- Neuer Endpunkt `GET /api/einstellungen/suche` (nur mit Sitzung, `no-store`) mit Bezeichnung,
  Bereich, Kurzbeschreibung, Schlüssel, Sprungziel und Bedienweg – nie Werte, Token oder
  Zugangsdaten.
- Laufzeit: 100 von 100 Suchläufen innerhalb von 300 ms (Median 217,8 ms) auf dem Referenzsystem.

## 5.3.2 – Gemeinsamer Suchkatalog für Einstellungen (Planung 5.3, Schritt H3)

- Neuer Katalog `web/settings_search.py`: jede Einstellung der allgemeinen Bereiche und alle
  Sonderseiten (Postfächer, IServ, Zielprofile, Zugangsdaten, Einrichtung, Diagnose, Themen,
  ignorierte Absender, Benachrichtigungsprofil, Geräte, Neustart, Neuladen, Selbsttest, Beenden)
  mit Bezeichnung, Bereich, Kurzbeschreibung, Hilfetext, Synonymen und Sprungziel.
- Die Suche findet jetzt auch Hilfetexte und Synonyme („KI“/„Modell“, „Postfach“/„Konto“,
  „Abruf“/„Intervall“ …), behandelt Umlaute und ausgeschriebene Formen gleich und ordnet exakte
  Treffer vor Wortanfängen und übrigen Treffern. Die Ergebnisseite nennt die Trefferzahl und
  listet Seiten getrennt von Einstellungen.
- Jede Einstellung hat einen stabilen Anker (`#einstellung-<schlüssel>`); ein solcher Link klappt
  die Einstellung auch nach einem direkten Seitenaufruf auf.

## 5.3.1 – Vollständige und geprüfte Einstellungsreferenz (Planung 5.3, Schritt H2)

- Alle 229 Einstellungen haben einen eigenen Eintrag in `docs/Web-Einstellungen.md` mit Wirkung,
  Werten und Bedienweg; neu beschrieben sind 117 Einstellungen für Postfächer, IServ-Konten,
  Zielprofile, Benachrichtigungen, Sicherheitsgrenzen, Protokolle, Pfade, Webserver,
  KI-Anbindung, Nachanalyse und Nachprüfung.
- Korrigiert: Die Aufbewahrungshilfen sagten, offene Vorgänge blieben „geschätzt“ – richtig ist
  „geschützt“ (Regressionstest). Fehlende Wertebereiche und Standards ergänzt; beschädigte Umlaute
  in der Briefing-Tabelle repariert.
- Tests gleichen jetzt jede Zahlengrenze und jeden Zahlenstandard des Codes mit der Referenz ab
  und verlangen für jede Einstellung einen eigenen Eintrag. Die Inventur unterscheidet Postfach-,
  IServ- und Zielprofilseite als Bedienweg.

## 5.3.0 – Bestandsaufnahme der Einstellungen und Funktionen (Planung 5.3, Schritt H1)

- Neuer Prüfbericht [docs/archiv/Pruefung-Dokumentation-5.3.md](docs/archiv/Pruefung-Dokumentation-5.3.md):
  Abgleich des Stands nach 5.2, festgelegte Verträge für Suchkatalog, Such-API, Hilfebestand,
  Modellanbindung, Chatzustand und Worker (zwei Threads, acht wartende Aufträge, je Chat einer).
- Inventur aus dem Code: `python -m devtools.inventory` listet alle 229 Einstellungen mit Typ,
  Standard, Grenzen, Bedienweg (Weboberfläche, Einrichtung, Datei) und ob die Einstellungsreferenz
  sie beschreibt, dazu alle Kommandozeilenoptionen; `--check` erkennt einen veralteten Bericht.
  Die Seiten der Weboberfläche sind mit ihrer Dokumentation aufgeführt; ein Test gleicht sie mit
  den registrierten Seiten ab.
- Befund der Inventur: 117 Einstellungen, vor allem Postfach-, IServ- und Dateieinstellungen,
  haben noch keinen eigenen Eintrag in der Einstellungsreferenz; sie werden in H2 ergänzt.

## 5.2.9 – Abnahme und Release 5.2 (Planung 5.2, Schritt V12)

- Release-Bericht [docs/archiv/Release-5.2.md](docs/archiv/Release-5.2.md) mit allen Änderungen 5.2.0 bis
  5.2.8, Einrichtung, Upgrade, Rückkehr, Anbieter-/Operationsübersicht, Nachweisen und Grenzen;
  Planung 5.2 ist abgeschlossen.
- Abnahme unter Windows 11 mit 100 % Zeilen- und Branch-Abdeckung, Browser-Gesamtsuite, Lasttests,
  Ruff, mypy, Prompt-Gate, Paketprüfung und harten Prozessabbrüchen. Die Linux/Docker-Abnahme ist
  nicht durchgeführt (Docker nicht verfügbar) und als offener Punkt benannt.

## 5.2.8 – Anbieter- und Fehlermatrix, Prozessabbrüche (Planung 5.2, Schritt V11)

- Matrix über alle sieben Online-Adapter mit ihrem echten Transport (Google Kalender, Todoist,
  Outlook, Microsoft To Do, CalDAV-Kalender, CalDAV-Aufgaben, Apple Erinnerungen): korrekter
  Eintrag, erst später sichtbar, dauerhaft 404, 401, 403, 429, 5xx, ungültige Antwort und ein von
  Hand geänderter Titel. Jeder Fall endet im erwarteten Prüfstand mit genau einem Schreibzugriff;
  vor 5.2 hätte jeder Fall direkt nach der Schreibantwort als „angelegt“ gegolten.
- Harte Prozessabbrüche (echter Kindprozess, `kill`) nach dem Schreibbeleg vor dem ersten Abruf
  und nach einem bestandenen Abruf vor dem Speichern von „angelegt“: nach zwei Neustarts ist der
  Eintrag geprüft angelegt, das Aktionsledger hat einen Eintrag, der Anbieter genau eine Anlage.
- Testhilfe: Der simulierte Anbieterspeicher kennt den Abruf erledigter Todoist-Aufgaben und
  das Verwerfen eines Microsoft-Tokens.

## 5.2.7 – Upgrade, Aufbewahrung, Testmodus und Rückkehr (Planung 5.2, Schritt V10)

- Aufbewahrung: Prüfnachweise enthalten bestätigte Fachangaben und folgen deshalb der Frist für
  vollständige Mailinhalte (`retention.full_mail_days`). Der Nachweis eines Eintrags, der noch
  geprüft wird, bleibt erhalten; beschädigte Nachweise bleiben der Quarantäne überlassen.
- Upgrade: Vor 5.2 angelegte Einträge bleiben „Angelegt“ und werden nicht rückwirkend geprüft;
  das Upgrade löst keine Abrufe aus. Wird nach einem unklaren Schreiben aus der Zeit vor 5.2 ein
  Eintrag wiedergefunden, steht er ausdrücklich auf „Angelegt (vor 5.2, nicht nachgeprüft)“.
- Testmodus: weiterhin weder Schreib- noch Lesezugriffe und kein erfundener Prüfnachweis.
- Rückkehr: Versionen ab 5.2.0 kennen „wird geprüft“ und schreiben solche Einträge nie erneut.
  Für eine Rückkehr zu einer früheren Version stellt `mailhelp --prepare-rollback` (bei beendetem
  Dienst) alle Einträge „wird geprüft“ auf „angelegt“ um; die externe ID bleibt, nichts wird
  angelegt. Solange eine „Erneut prüfen“-Aktion wartet, lehnt der Befehl ab.

## 5.2.6 – Prüfstand in Web und Telegram, geschütztes „Erneut prüfen“ (Planung 5.2, Schritt V9)

- Weboberfläche: Karte und Detailseite zeigen den Prüfstand eines geschriebenen Eintrags –
  „Gespeichert – Eintrag wird geprüft“ (mit nächstem Versuch), „Angelegt und geprüft“ (mit
  Prüfzeit), „Eintragung noch nicht bestätigt“ (mit Grund und letzter Prüfung), „Eintrag
  vorhanden, Angaben weichen ab“ mit einer Tabelle „Bestätigt / Beim Anbieter“ und „Kalenderdatei
  bereitgestellt – Übernahme nicht prüfbar“. „Zuletzt erledigt“ nennt denselben Stand und
  aktualisiert sich, wenn eine Prüfung endet.
- „Erneut prüfen“ (Web und Telegram) liest den Eintrag nur erneut: angeboten nur bei einer
  beendeten, nicht bestandenen Prüfung der aktuellen Version, mit gültiger, bei Ausführung erneut
  geprüfter Sitzung, CSRF-Schutz, Versionsbezug und Idempotenzschlüssel bzw. autorisiertem
  Telegram-Chat. Ein wiederholtes Absenden hat keine zweite Wirkung; es wird nie geschrieben.
- Telegram-Meldungen zu nicht bestätigten Einträgen tragen die Schaltfläche „Erneut prüfen“.
- Nach „Bestätigen“ meldet die Weboberfläche „Gespeichert – der Eintrag wird beim Anbieter
  geprüft.“ statt „Angelegt.“, solange die Prüfung aussteht.
- Gespeichertes Format: Befehle kennen die Art `verify_entry` (ergänzend); ältere Versionen
  verwerfen einen solchen noch offenen Befehl.

## 5.2.5 – Dauerhafte Lese-Wiederholungen, Anbieterlimits und parallele Prüfungen (Planung 5.2, Schritt V8)

- Ein `Retry-After` des Anbieters (Sekunden oder Datum, höchstens eine Stunde) verschiebt den
  nächsten Abruf; reicht die Prüfdauer dafür nicht, endet die Prüfung verständlich ungeprüft
  („der Anbieter hat zu viele Anfragen gemeldet“), ohne schnelle Schleife.
- Je Operation läuft höchstens eine Prüfung gleichzeitig, auch wenn ein zweiter Aufrufer
  (Neuladen, zweiter Durchlauf) sie zeitgleich anstößt.
- Abgesichert durch Tests: Der Abruf hält keine Zustandssperre, ein Neustart setzt die
  gespeicherte Prüfung mit Versuchszähler und Termin fort, ein neuer Token für dasselbe Konto ist
  erlaubt, ein anderes Konto oder Ziel stoppt die Prüfung.

## 5.2.4 – Nachprüfung von Änderungen, Absagen, Dubletten und Kalenderdateien (Planung 5.2, Schritt V7)

- Jede vorbereitete Kalenderoperation trägt ihre Operation und ihren Sollstand: geänderter
  Termin (`update`), ergänzte Dublette (`append`), erkannte Dublette ohne Schreibzugriff
  (`duplicate`) und Absage (`cancel`). Verglichen wird der vorhandene Eintrag mit genau den
  bestätigten Änderungen; sein eigener Titel bleibt Teil des Sollstands.
- Eine Absage gilt erst als geprüft, wenn der Termin am gebundenen Ziel abgesagt oder entfernt
  ist; bleibt er aktiv, meldet Mailhelp nach den Lese-Wiederholungen „Status: erwartet abgesagt,
  gefunden weiterhin aktiv“. Ein schon vorher abgesagter Termin wird ohne Schreibzugriff geprüft.
- Auch eine unklar gebliebene Änderung oder Ergänzung wird nach dem Wiederfinden gegen ihre
  gespeicherte Schreibabsicht geprüft. Wählt eine neue Vorbereitung eine andere Operation,
  ersetzt sie die alte Schreibabsicht derselben Version.
- Meldungen nennen das Ergebnis: „… geändert und geprüft“, „… abgesagt und geprüft“, „… ergänzt
  und geprüft“, „… erkannt und frisch geprüft“.
- Kalenderdateien über Telegram: „📎 Kalenderdatei … bereitgestellt – Übernahme in den Kalender
  nicht prüfbar“ statt „Angelegt“; der Prüfnachweis steht auf `unsupported`.
- Serien: Jeder Termin einer Serie ist ein eigener Vorschlag mit eigenem Prüfnachweis;
  wiederkehrende Kalenderserien werden weiterhin nie verändert.

## 5.2.3 – Nachprüfung bei CalDAV und Apple Erinnerungen (Planung 5.2, Schritt V6)

- CalDAV-Kalender, CalDAV-Aufgaben und Apple Erinnerungen lesen die geschriebene Ressource
  frisch aus der gebundenen Sammlung und prüfen VEVENT bzw. VTODO: UID, Titel, Beschreibung,
  Zeiten bzw. Fälligkeit und Ort. Eine Zusage des Servers zum PUT allein gilt nicht als Nachweis.
- Erledigte Aufgaben gelten als vorhanden, abgesagte Termine und Aufgaben als nicht sichtbar;
  ein 404 zählt nur, wenn die Sammlung selbst erreichbar ist. Adressen außerhalb der Sammlung
  werden nie gelesen.
- Antwortet ein PUT mit 412, weil die Ressource derselben Vorschlagsversion schon besteht, wird
  sie wie ein wiedergefundener Eintrag geprüft.
- Kontobindung: der konfigurierte Benutzer am Server; ein neues App-Passwort ist kein Kontowechsel.
- Damit prüfen alle Online-Zielanbieter neue Einträge; ein Vertragstest sichert das ab.

## 5.2.2 – Nachprüfung bei Outlook und Microsoft To Do (Planung 5.2, Schritt V5)

- Outlook-Kalender: neue Termine werden nach dem Anlegen im gebundenen Kalender frisch
  abgerufen (Graph, UTC, Textinhalt) und wie bei Google verglichen; abgesagte oder gelöschte
  Termine gelten nur bei erreichbarem Kalender als nicht auffindbar.
- Microsoft To Do: neue Aufgaben werden in der gebundenen Liste frisch abgerufen; Titel,
  Beschreibung und Fälligkeit werden geprüft. Microsoft To Do speichert nur den Fälligkeitstag,
  deshalb vergleicht Mailhelp dort tagesgenau. Eine erledigte Aufgabe gilt als vorhanden.
- Kontobindung für beide über die Microsoft-Benutzerkennung (`/me`), damit ein Kontowechsel
  während der Prüfung erkannt wird.

## 5.2.1 – Nachprüfung neuer Aufgaben und Termine bei Google Kalender und Todoist (Planung 5.2, Schritte V2–V4)

- Gemeinsamer Ablauf: Vor dem Schreiben wird eine Schreibabsicht mit dem tatsächlich
  vorbereiteten Sollstand gespeichert, nach einer eindeutigen Schreibantwort der Schreibbeleg –
  beides vor dem ersten Kontrollabruf. Der Vorschlag steht dann auf „Gespeichert – Eintrag wird
  geprüft“ und wird erst nach einem frischen, bestandenen Abruf „Angelegt und geprüft“.
- Auch ein nach unklarem Schreiben über den Schlüssel wiedergefundener Eintrag wird geprüft,
  und zwar gegen die gespeicherte Schreibabsicht. Ohne Schreibabsicht (andere Operation oder
  vor 5.2 geschrieben) bleibt es beim bisherigen Ergebnis; es wird nichts geraten.
- Google Kalender: Einzelabruf im gebundenen Kalender; Titel, Beschreibung (mit Videolink und
  Standarddauer-Hinweis), Beginn/Ende als Zeitpunkte, Ganztägigkeit und Ort werden verglichen.
  Abgesagte oder gelöschte Termine gelten nur als nicht auffindbar, wenn der Kalender selbst
  erreichbar ist. Die Kontobindung ist die Kalender-ID des Anbieters, bei `primary` also das
  Konto und nicht der Alias.
- Todoist: Einzelabruf der Aufgabe mit Projekt, Titel, Beschreibung und Fälligkeit (Datum oder
  Zeitpunkt, `Z` und Offset gleichwertig). Eine bereits erledigte Aufgabe wird unter den kürzlich
  erledigten Aufgaben des Projekts gefunden und gilt nicht als fehlend. Kontobindung über `/user`.
- Nur Lesezugriffe werden wiederholt: höchstens fünf Versuche mit 1, 5, 15 und 60 Sekunden
  Abstand innerhalb von 300 Sekunden (neuer Block `write_verification` in `config.yaml`). 401/403,
  ungültige Antworten und echte Abweichungen beenden die Prüfung sofort; ein Timeout, 429 oder
  5xx gilt nie als Löschung. Ein anderes Ziel oder Konto stoppt die Prüfung mit Hinweis.
- Ein verspätetes Prüfergebnis bestätigt nie eine neuere Vorschlagsversion. Jedes Endergebnis
  wird in Telegram genau einmal gemeldet: „✅ Angelegt und geprüft …“, „⚠️ Eintrag vorhanden,
  Angaben weichen ab …“ mit Soll/Ist oder „⚠️ Eintragung noch nicht bestätigt …“ mit Grund.
  Mailhelp ändert, repariert oder wiederholt dabei nie eine Anlage.
- Outlook, Microsoft To Do, CalDAV/Apple, Änderungen, Absagen, Dubletten und Kalenderdateien
  folgen in den nächsten Schritten; dort bleibt es vorerst beim bisherigen Ablauf.

## 5.2.0 – Zustands- und Prüfvertrag für Eintragungen (Planung 5.2, Schritt V1)

- Neuer Vorschlagsstatus `VERIFYING` („Gespeichert – Eintrag wird geprüft“): geschrieben mit
  bekannter externer ID, aber noch nicht durch einen frischen Abruf beim Anbieter bestätigt.
  Er erlaubt nie einen weiteren Schreibversuch.
- Prüfnachweis `WriteVerification` (`write-verification-<operation>.json`): Identität,
  gebundenes Ziel (Profil, Anbieter, Konto, Kalender/Projekt/Liste), Schreibbeleg, Sollstand
  mit Fingerabdruck, Prüfstand (`pending`, `verified`, `not_found`, `mismatch`, `unavailable`,
  `unsupported`, `legacy_unverified`, `simulated`), Wiederanlauf und begrenzte Abweichungen.
- Erlaubte Übergänge der Schreibzustände festgelegt: `CREATED` nur noch über `VERIFYING`.
- Alle Statusverbraucher behandeln `VERIFYING` sicher: Aktionsledger bucht den Eintrag,
  Vorschlagsabgleich und Aufbewahrung schützen ihn, Serien und Schreibablauf werten ihn als
  geschrieben. Noch erzeugt kein Schreibweg diesen Status (folgt mit 5.2.1).
- Gespeichertes Format: Vorschläge kennen den Wert `verifying` (rein ergänzend, keine Migration);
  Nachanalyse-Aufträge und Prüfnachweise stehen in der Liste der gespeicherten Modelle mit
  Schema-Schnappschuss. Ältere Versionen lesen `verifying` nicht; die Rückkehr regelt 5.2.9.

## 5.1.9 – Abnahme und Release 5.1 (Planung 5.1, Schritt R10)

- Release-Bericht [docs/archiv/Release-5.1.md](docs/archiv/Release-5.1.md) mit allen Änderungen 5.1.0 bis
  5.1.8, Einrichtung, Upgrade, Rückkehr, Nachweisen und Grenzen; Planung 5.1 ist
  abgeschlossen.
- Abnahme unter Windows 11 mit 100 % Zeilen- und Branch-Abdeckung, Browser-Gesamtsuite,
  Ruff, mypy, Prompt-Gate und Paketprüfung. Die Linux/Docker-Abnahme und ein echter
  Modellvergleich sind nicht durchgeführt (Docker nicht verfügbar; Modelllauf nicht
  freigegeben) und als offene Punkte benannt.

## 5.1.8 – Aufbewahrung und Gesamtsicherheit der Nachanalyse (Planung 5.1, Schritt R9)

- Aufbewahrung gilt auch für Nachanalyse-Aufträge, weil Belege und Hinweis Mailinhalt sind:
  beendete Aufträge (fehlgeschlagen, abgebrochen, übernommen) folgen der Analysefrist
  (`analysis_days`, sonst `debug_llm_days`), nicht übernommene Ergebnisse `full_mail_days`;
  laufende Aufträge bleiben. Die Bereinigung meldet die Zahl entfernter Aufträge.
- Eine beschädigte Auftragsdatei wird isoliert und protokolliert; Liste, Mailansicht und
  Hintergrunddienst arbeiten mit den übrigen Aufträgen weiter.
- Abgesichert: Auftragsdateien von vor 5.1.5 bleiben lesbar; gleichzeitige Starts für eine
  Mail ergeben genau einen Auftrag. Fehlende Originale, Versionskonflikte und Neustarts
  waren bereits mit 5.1.2 bis 5.1.5 geprüft.

## 5.1.7 – Gezielte Erkennungsverbesserungen (Planung 5.1, Schritt R8)

- Fehlerbehebung: Die Wiederaufnahme unfertiger Mails verglich deren Konfiguration mit der
  globalen statt mit der des eigenen Postfachs (seit 3.2 je Postfach). Mails eines Postfachs
  mit eigenen Einstellungen warteten deshalb dauerhaft („configuration_changed“ bei jedem
  Abruf), und eine abgeschlossene Mail mit fehlgeschlagener Aktionserkennung wurde nie
  wiederholt – aus ihr konnte so keine Aufgabe und kein Termin entstehen. Die Wiederaufnahme
  prüft jetzt wie die Verarbeitung selbst: nur unfertige Mails, gegen ihr Postfach.
  Regressionstest.
- Eingefrorene Qualitäts-Baseline `quality-reports/baseline-5.1.json`: Fingerabdruck von
  Korpus v4, Prompt-Baseline, feste Abnahmeschwellen (Erkennungsrate je Art mindestens 90 %,
  höchstens zwei Fehlalarme, keine technischen Ausfälle, sieben Sicherheitsfälle ohne Aktion)
  und dokumentierte Vergleichsmethode.
- `mailhelp-quality-report --baseline … [--before …]` prüft einen Bericht gegen die Baseline
  und endet mit 1 bei einem Verstoß; nur tatsächliche Modellausgaben können eine Änderung
  belegen. Ein echter Modelllauf wurde nicht durchgeführt; er braucht eine gesonderte
  Freigabe.

## 5.1.6 – Qualitätskorpus und Bericht (Planung 5.1, Schritt R7)

- Korpus v4 (`tests/fixtures/mail_corpus_v4`): alle 38 Fälle aus v3 unverändert, jeder Fall
  mit Zweck, dazu acht synthetische Fälle für Besprechung mit und ohne Arbeitsauftrag,
  mehrere Aufgaben in einer Mail, fremde Zuständigkeit, eigene versandte Bitte, Datum ohne
  Uhrzeit, widersprüchliche Angaben und eine vorgetäuschte Schreibfreigabe.
- Neuer Befehl `mailhelp-quality-report`: Erkennung, Auslassungen, Fehlalarme und
  Feldkorrektheit (Frist bzw. Datum und Uhrzeit, Zuständigkeit, Beleg, Zuordnung) getrennt
  nach Aufgaben und Terminen; technische Ausfälle und unlesbare Antworten gesondert.
- Aufgezeichnete synthetische Antworten mit bekannten Fehlern und der Bericht
  `quality-reports/quality-5.1-recorded.json`. Er weist ausdrücklich aus, dass die
  Modellqualität damit nicht nachgewiesen ist. Prompt-Fingerabdruck und bestehende
  Qualitätsgates bleiben unverändert.

## 5.1.5 – Bedienung der Nachanalyse (Planung 5.1, Schritt R6)

- Die Mailansicht bietet „Aufgabe oder Termin übersehen?“ mit Analyserunde, Budget
  (höchstens `max_llm_calls_per_job` Modellaufrufe, verbleibende Nachanalysen des Tages) und
  einem optionalen Hinweis. Danach zeigt sie Fortschritt, Modellaufrufe, Fehlergrund und
  „Vorher und nachher“ mit der Wirkung jedes Eintrags.
- „Ergebnis übernehmen“ wird vorgemerkt und vom Hintergrunddienst ausgeführt; neue Befunde
  erscheinen als unbestätigte Vorschläge. Nichts wird angelegt.
- Start, Abbruch und Übernahme prüfen Sitzung und CSRF; Analyserunde und angezeigte Versionen
  werden bei der Ausführung erneut geprüft, die auslösende Sitzung ebenfalls. Wiederholte
  Klicks bleiben wirkungslos. Ohne JavaScript nutzbar.
- Ergibt eine Nachanalyse nichts Neues, kann sofort eine weitere gestartet werden.
- Der Hintergrunddienst läuft mit der Weboberfläche, stellt unterbrochene Aufträge nach einem
  Neustart wieder ein und öffnet je Auftrag höchstens eine IMAP-Sitzung zum gebundenen Postfach.

## 5.1.4 – Konsistenzhinweise (Planung 5.1, Schritt R5)

- Der Prüfverlauf zeigt „Prüfhinweise“ aus den gespeicherten Ergebnissen, je mit stabiler
  Regel, Schwere, Beleg und Analyserunde: Zählkonflikt zwischen Router und Extraktion,
  mögliche Auslassung (Frist in der Zusammenfassung ohne Aufgabenvorschlag), nicht
  zugeordnete Anmelde- oder Rückmeldepflicht zu einem Termin, widersprüchliche Angaben oder
  eine Frist vor dem Eingang der Mail sowie unvollständige Verarbeitung (Fehler, gekürzter
  Text, ausgelassene oder unlesbare Anhänge).
- Ein Hinweis behauptet keine übersehene Aktion und startet keine Nachanalyse; eine Frist
  allein erzeugt keine Aufgabe. Gleiche Hinweise erscheinen nur einmal.
- Die Plakette „info“ (etwa „Bereits vorhanden“) hat jetzt eine eigene, kontrastgeprüfte Farbe.

## 5.1.3 – Ergebnisvergleich und sichere Übernahme (Planung 5.1, Schritt R4)

- Der Vergleich einer abgeschlossenen Nachanalyse mit den Vorschlägen der Mail benennt je
  Eintrag: unverändert, neu, geändert (mit geänderten Feldern), geschützt (angelegt, in
  Anlage oder unklar geschrieben), früher verworfen und nicht mehr erkannt.
- Die Übernahme prüft Analyserunde und alle Vorschlagsversionen erneut und erfolgt höchstens
  einmal je Auftrag. Neue Befunde werden unbestätigte Vorschläge mit Vorabprüfung,
  Vorschlagsabgleich und Meldung; offene Vorschläge erhalten eine neue Version ohne
  übertragene Bestätigung.
- Angelegte oder unklar geschriebene Vorschläge behalten externe ID, Zielbindung,
  Idempotenzschlüssel und Schreibbeleg; verworfene werden nicht wieder aktiv; nicht mehr
  erkannte werden nicht gelöscht. Die Übernahme löst keinen Schreibzugriff aus.

## 5.1.2 – Dauerhafte Nachanalyse-Aufträge (Planung 5.1, Schritt R3)

- Neue Aufträge für eine gezielte Nachanalyse (`reanalysis-<id>.json`): gebunden an die
  Mail, ihre Analyserunde, ihren Konfigurations-Fingerabdruck und ihre ursprüngliche
  Postfachidentität (Konto, Ordner, UIDVALIDITY, UID).
- Höchstens ein aktiver Auftrag je Mail und Analyserunde; derselbe Idempotenzschlüssel
  liefert denselben Auftrag. Gestartet wird nur bei abgeschlossener Verarbeitung und
  passender Analyserunde.
- Jeder Modellaufruf wird vor dem Aufruf gezählt; jedes Teilergebnis wird gespeichert, bevor
  der nächste Schritt beginnt. Nach einem Neustart setzt der Auftrag nach dem letzten
  gespeicherten Schritt fort; ein unterbrochener Lauf zählt als Versuch.
- Grenzen in `config.yaml` unter `reanalysis`: `enabled`, `max_llm_calls_per_job` (5),
  `max_attempts` (2), `max_jobs_per_day` (20). Budget und Versuche beenden einen Auftrag mit
  Begründung statt einer Kostenschleife.
- Entfernter Mailinhalt wird nur über die gebundene Identität neu gelesen; geänderte
  UIDVALIDITY, nicht lesbarer Ordner, fehlendes Postfach oder fehlende Mail beenden den
  Auftrag mit erklärtem Fehler. Relative Daten beziehen sich auf den ursprünglichen Eingang.
- Der Auftrag ändert den Mailzustand nicht und schreibt nichts nach außen; seine Vorschläge
  sind Kandidaten für die geprüfte Übernahme (5.1.3). Noch ohne Bedienung (5.1.5).

## 5.1.1 – Prüfverlauf in der Mailansicht (Planung 5.1, Schritt R2)

- Die Mailansicht zeigt „So wurde diese Mail verarbeitet“: Eingang, Relevanz,
  Aktionsentscheidung, Extraktion, Bewertung und Ergebnis mit Analyserunde, Ausgang als
  beschriftete Plakette und festem Text. So lässt sich etwa „Warum wurde aus dieser Mail
  keine Aufgabe?“ direkt beantworten.
- Modellbegründungen stehen getrennt als „Modellbewertung, keine geprüfte Tatsache“;
  Themen erscheinen mit ihrem Namen. Fehlende, ausgelassene und fehlgeschlagene Schritte
  sind klar unterschieden; ein beschädigter Zustand wird gemeldet.
- Funktioniert ohne JavaScript und auf 320 px Breite.

## 5.1.0 – Erklärungsmodell für den Verarbeitungsweg (Planung 5.1, Schritt R1)

- Neues Erklärungsmodell (`review/explanation.py`): Für jede Mail beschreibt es aus dem
  gespeicherten Zustand die Schritte Eingang und Vorfilter, Relevanz, Aktionsentscheidung,
  Extraktion, Bewertung und Abgleich sowie das Ergebnis – mit festen Texten, ohne
  zusätzlichen Modellaufruf.
- Fünf getrennte Ausgänge: erledigt, ausgelassen, fehlgeschlagen, ausstehend und „nicht mehr
  aufbewahrt“. Eine leere Liste gilt nie als Erfolg; nach der Aufbewahrungsfrist entfernte
  Ergebnisse werden als fehlend ausgewiesen, nicht rekonstruiert.
- Von Mailhelp selbst gesetzte Gründe (Absender-Vorfilter, eigenes Briefing, IServ, eigene
  Notiz, deine Entscheidung) erscheinen als Regel; jeder andere gespeicherte Grund wird
  getrennt als Modellbewertung geführt. Gespeicherte Fehler erscheinen am betroffenen
  Schritt, Zählkonflikte zwischen Router und Extraktion als Hinweis.
- Noch ohne Anzeige; die Mailansicht folgt mit 5.1.1.

## 5.0.12 – Abnahme und Release 5.0 (Planung 5.0, Schritt 21.8)

- Release-Bericht [docs/archiv/Release-5.0.md](docs/archiv/Release-5.0.md) mit allen Änderungen 5.0.0 bis
  5.0.11, Upgrade, Rückkehr und Prüfnachweisen; Planung 5.0 ist abgeschlossen.
- Abnahme unter Windows 11: 100 % Zeilen- und Branch-Abdeckung, 324 Browser-Tests,
  Ruff und mypy ohne Befunde. Die Linux/Docker-Abnahme ist nicht durchgeführt, weil Docker
  auf dem Abnahmerechner fehlte; sie ist nachzuholen.

## 5.0.11 – Tippflächen von 44 px (Planung 5.0, Schritt 21.7)

- Die Browser-Prüfung verlangt auf Telefonen jetzt mindestens 44 px hohe Tippflächen
  (bisher 40 px); Links im Fließtext bleiben ausgenommen.
- Kleine Knöpfe (`.button.small`, etwa Filterchips, „Abmelden“, „Speichern“,
  „Vergrößern“) sind dafür 44 px hoch. Alle Seiten bestehen die Prüfung auf allen Breiten.
- Fokusring (`--focus`) und `aria-current` der unteren Leiste waren bereits umgesetzt.

## 5.0.10 – Inbox Zero mit Kennzahlen-Kacheln (Planung 5.0, Schritt 21.6)

- Ohne offene Entscheidungen zeigt die Übersicht die heutigen Ergebnisse zusätzlich als
  vier Kacheln: Termine, Aufgaben, Abgleiche und Verworfen, mit gleich breiten Ziffern
  (`tabular-nums`); Termine und Aufgaben tragen ihre Artfarbe.
- Dezente Einblendung, die nur bewegt (volle Lesbarkeit von Beginn an) und bei
  „Bewegung reduzieren“ entfällt.

## 5.0.9 – Tastenkürzel ergänzt (Planung 5.0, Schritt 21.5)

- `A` bestätigt den ausgewählten Vorgang wie `C` und Enter; die Hilfe nennt „A / C / Enter“.
- Die Seitenleiste bietet „? Tastenkürzel“ zum Öffnen der Hilfe; eingeklappt bleibt der
  Knopf als „?“ mit seinem Namen für Screenreader. Ohne JavaScript erscheint er nicht, weil
  es dann keine Tastenkürzel gibt.

## 5.0.8 – Geteilte Ansicht verfeinert (Planung 5.0, Schritt 21.4)

- Im Detailbereich der geteilten Ansicht (ab 1.024 px) bleibt die Entscheidungsleiste
  („Anlegen“, „Verwerfen“, „Schon erledigt“) beim Scrollen am unteren Rand sichtbar, auch
  bei langen Beschreibungen und Belegen.
- Die Liste zeigt je Eintrag Art-Kennzeichen (5.0.7) und Statusplakette; Beleg und
  Entscheidungen erscheinen nur im Detailbereich. Der Breakpoint bleibt 1.024 px.

## 5.0.7 – Kennzeichnung der Karten (Planung 5.0, Schritt 21.3)

- Jede Vorschlagskarte trägt ihre Art als farbigen Streifen am linken Rand, als Symbol und
  als Text: „📅 Termin“ (blau), „✅ Aufgabe“ (orange), „🔄 Terminänderung“ (blau mit
  Doppelstreifen) und „🚫 Terminabsage“ (rot). Farbe ist nie das einzige Merkmal.
- Der Beleg erscheint als gestaltetes Zitat mit Anführungszeichen in der Farbe der Art.
- Der Antwortentwurf (4.8) ist als „✍️ Antwortentwurf“ in der Entwurfsfarbe markiert.
- Auch die in Telegram aktuelle Karte behält in der Liste der geteilten Ansicht ihren Streifen.
- Wartung: Der gleichzeitige Eingang desselben Befehls wird deterministisch getestet, statt
  nur zufällig unter Last abgedeckt zu werden.

## 5.0.6 – Abgleich zeigt beide Vorschläge vollständig

- Jeder Vergleich im Vorschlagsabgleich zeigt jetzt den Vorschlag, um den es geht, und den
  möglichen Doppelgänger nebeneinander (auf dem Telefon untereinander), jeweils mit Titel,
  Art, Zeit bzw. Frist, Ort, Beschreibung, Beleg, Herkunftsmail (Absender · Betreff) und
  Stand. Bisher erschienen nur Titel des Kandidaten und zwei Beschreibungen.
- Der Vorschlag, um den es geht, ist auf einen Blick erkennbar: kräftiger Rahmen und
  getönter Hintergrund in der Akzentfarbe sowie das Schild „Um diesen Vorschlag geht es“;
  der Kandidat hat einen gestrichelten, neutralen Rahmen und das Schild „Möglicherweise
  dasselbe“. Unter 480 px stehen Bezeichnung und Wert untereinander; der Titel-Link hat
  44 px Tippfläche.
- Planung 5.0: Schritte 21.3 bis 21.8 rücken auf 5.0.7 bis 5.0.12.

## 5.0.5 – Vorschlagsabgleich nur für den betroffenen Vorschlag

- „Im Vorschlagsabgleich entscheiden“ auf einer Karte öffnet den Abgleich jetzt auf diesen
  Vorschlag beschränkt (`/abgleich?mail=…&vorschlag=…`): Er zeigt nur ihn und die
  Vorschläge, mit denen Mailhelp ihn verwechseln könnte, mit „Zusatz ausdrücklich
  zuordnen“ und „Als eigenen Vorschlag behalten“. „Alle Vorschläge im Abgleich anzeigen“
  führt zur vollständigen Seite. Ist der Vorschlag nicht mehr offen oder kein Kandidat
  mehr übrig, sagt die Seite das.
- Wartung: Typangabe der Antwortauswertung und Codeprüfung (ruff, mypy) wieder fehlerfrei.
- Planung 5.0: Schritte 21.3 bis 21.8 rücken auf 5.0.6 bis 5.0.11.

## 5.0.4 – Details in der geteilten Ansicht wieder ladbar

- Fehlerbehebung: Bei Vorschlägen mit „📧 Original-Mail öffnen“ zeigte die geteilte Ansicht
  „Details nicht geladen. Bitte Verbindung und Anmeldung prüfen.“. Sie lud den ersten Link
  der Karte – den Link zur Original-Mail (`message://…` oder Gmail) – statt der
  Detailseite. Der Details-Link ist jetzt eigens markiert (`data-detail`) und wird allein
  geladen. Regressionstest im Browser für Apple-Mail- und Gmail-Links. Der Fehler bestand
  seit 4.7.3.
- Planung 5.0: Schritte 21.3 bis 21.8 rücken auf 5.0.5 bis 5.0.10.

## 5.0.3 – Antworten melden ihr echtes Ergebnis; Zuordnungssperren über den Abgleich

- Fehlerbehebung: Die Rückfrage „Zuordnung zu bestehenden Entscheidungen prüfen“ ließ sich
  per Text beantworten. Die Antwort ging ans Sprachmodell, wurde als unvollständig
  verworfen, und die Weboberfläche meldete trotzdem „Antwort übernommen“. Der Vorschlag
  kam nicht weiter. Regressionstests für Web und Telegram.
- Ist nur noch die Zuordnung offen, zeigt die Karte kein Antwortfeld mehr, sondern
  „Im Vorschlagsabgleich entscheiden“. Textantworten darauf werden ohne Sprachmodell
  abgelehnt und nennen den Weg über den Abgleich. Weitere echte Fragen bleiben beantwortbar.
- Fehlerbehebung: Die Weboberfläche meldet bei Antworten das tatsächliche Ergebnis. Eine
  unbrauchbare Antwort zeigt die Nachfrage direkt auf der Karte (bisher nur in Telegram);
  eine verschobene Auswertung heißt „Antwort gespeichert – die Auswertung wird automatisch
  wiederholt“.

## 5.0.2 – Bestätigte Aufgaben erreichen wieder Todoist

- Fehlerbehebung: Enthielt eine Mail mehrere Aufgaben, hielten sie sich gegenseitig für
  mögliche Dubletten. Jede Bestätigung wurde abgefangen, die Aufgaben auf „Zuordnung zu
  bestehenden Entscheidungen prüfen“ zurückgesetzt und nie an Todoist geschickt.
  Regressionstest mit dem betroffenen Fall (zwei verschiedene Aufgaben aus einer Mail).
- Aufgaben werden eher angelegt als blockiert: Weitere Aufgaben derselben Mail gelten als
  eigene Aufgaben; nur ein gleicher Titel gilt als dieselbe Aufgabe. Aus einer späteren
  Mail desselben Verlaufs fragt Mailhelp nur noch bei deutlich ähnlichem Titel nach
  (mindestens 60 % gemeinsame Titelwörter), sonst wird die Aufgabe normal angelegt.
- Bereits blockierte Aufgaben gibst du unter „Vorschlagsabgleich“ mit „Als eigenen
  Vorschlag behalten“ frei und bestätigst sie danach erneut.

## 5.0.1 – Navigation für alle Bildschirmbreiten (Planung 5.0, Schritt 21.2)

- Auf dem Telefon (unter 900 px) liegt die Navigation in einer festen Leiste am unteren
  Rand: „Offen“, „Mails“, „Verlauf“, „Status“ und „Mehr“ mit den übrigen Bereichen. Das
  Menü „Mehr“ funktioniert ohne JavaScript; die Aktionsleiste der Karten und der
  Rückgängig-Hinweis bleiben oberhalb der Leiste.
- Die Seitenleiste erscheint schon ab 900 px; bis 1.199 px als schmale Symbolleiste mit
  zugänglichen Namen. Ab 1.200 px lässt sie sich einklappen; die Wahl gilt je Gerät.
- „Offen“ zeigt die Zahl offener Entscheidungen, für Screenreader als Beschreibung
  („3 offene Entscheidungen“).

## 5.0.0 – Kontrastsichere Design-Tokens (Planung 5.0, Schritt 21.1)

- Neue Farbpalette für hell und dunkel (Slate-Grautöne, Smaragd als Akzent) und eigene
  Farben je Art: Termin, Aufgabe und Antwortentwurf. Alle Text- und Flächenpaare erreichen
  mindestens 4,5:1 (WCAG AA); ein Test berechnet die Kontraste direkt aus `app.css`.
- Die erste Fassung der Planung 5.0 sah hellere Töne vor, die nur 3,6:1 bis 3,8:1
  erreichten; die überarbeitete Planung nutzt die dunkleren 700er-Stufen.
- Die Seitenleiste nutzt Variablen statt fest eingetragener Farben; `theme-color`,
  Offline-Seite und Manifest verwenden dieselbe Akzentfarbe.
- Zahlen in Kennzahlen und Zählern mit gleich breiten Ziffern; weichere Schatten.

## 4.9.7 – Lernmodus in der Weboberfläche startet wieder (Planung Lernen, L.1–L.6)

- Fehlerbehebung: Ein Lernlauf ließ sich nicht starten. Die Schätzung setzte je Mail 17
  bis 69 Millionen Tokens an (die Nutzlastgrenze doppelt für jeden Aufruf und Versuch),
  sodass jedes realistische Budget mit „Budget reicht nicht“ abgelehnt wurde.
  Regressionstest mit den Werten der betroffenen Installation.
- Die Schätzung ist jetzt typisch (vier Aufrufe je Mail zu je 5.000 Tokens); der
  ungünstigste Fall wird getrennt angezeigt. Das Budget schützt weiter hart vor jedem
  Aufruf.
- Jeder Aufruf reserviert nur noch seine Anfragegröße plus `max_tokens` und wird nach
  der Antwort auf den vom Anbieter gemeldeten Verbrauch abgerechnet.
- Abgelehnte Aktionen nennen ihren Grund auf der Seite und im Protokoll; der Startknopf
  erscheint nur, wenn das Budget reicht.
- Ein pausierter Lauf mit geänderter Konfiguration kann durch einen neuen ersetzt werden.

## 4.9.6 – Gesamtabnahme der Postfach-Briefings (Planung 4.9, Schritt 20.7)

- Version 4.9 führt konfigurierbare Postfach-Briefings, dauerhafte Zeitfenster und sichere PWA-Verweise zusammen. Release-Bericht, Paketprüfung sowie Windows-, Linux- und Browserprüfungen dokumentieren die Abnahme.
- Regression behoben: Eigene Briefings im mit abgerufenen Entwurfsordner werden anhand von Konto und gespeichertem Inhaltsabdruck erkannt und erzeugen keine neuen Aufgaben oder LLM-Aufrufe. Betreff und Message-ID allein reichen zum Überspringen nicht aus.

## 4.9.5 – Zeitreisetests für Briefings (Planung 4.9, Schritt 20.6)

- Deterministische Tests mit time-machine prüfen 07:00, 13:00 und 18:00 an Werktagen und Wochenenden mit wieder geöffnetem Zustandsspeicher. Doppelte Herbststunden zählen einmal; fehlende Frühlingszeiten werden um die Zeitlücke verschoben. Verspätete Starts holen nur heutige Slots nach; ausgefallene Tage werden nicht künstlich nacherzeugt.

## 4.9.4 – IMAP-Briefings im Zielpostfach (Planung 4.9, Schritt 20.5)

- Briefings verwenden den gemeinsamen IMAP-Writer mit stabiler Message-ID, festem Inhaltsstand und dauerhaft gebundener Postfach- und Ordnerauswahl. Laufzeit und Testmodus sind unabhängig von Antwortentwürfen; vor APPEND werden die aktuellen Einstellungen erneut geprüft.

## 4.9.3 – HTML- und Text-Briefings (Planung 4.9, Schritt 20.4)

- Briefings enthalten ein responsives HTML-Layout und gleichwertigen Klartext mit offenen Karten, Fristen, Zusammenfassungen und Kennzahlen. HTML-Inhalte werden escaped; Links öffnen ausschließlich die bestehenden authentifizierten Mailhelp-Karten und autorisieren keine Anlage. Große Listen bleiben mit korrekten Gesamtzahlen und Überlaufhinweisen kompakt. Beschädigte Akten erzeugen einen Hinweis statt einer leeren Alles-ruhig-Meldung.

## 4.9.2 – Briefing-Inhalte aggregieren (Planung 4.9, Schritt 20.3)

- Der BriefingAggregator sammelt aktuelle offene Termin-, Aufgaben- und Relevanzkarten aller Postfächer sowie Zusammenfassungen und Fristen aus dem Zeitfenster. Gespeicherte Analysezeitpunkte verhindern erneutes Zählen durch spätere Bearbeitungen. Beschädigte Zustände werden schreibfrei übersprungen und als Hinweis gezählt; entfernte Zusammenfassungen werden nicht wiederhergestellt.

## 4.9.1 – Dauerhafte Briefing-Zeitsteuerung (Planung 4.9, Schritt 20.2)

- Der BriefingScheduler speichert Termine und Wiederholungszeitpunkte in briefing_state.json. Identitäten aus lokalem Datum und Uhrzeit verhindern Doppelläufe nach Neustart, Zielwechsel und rückwärts laufender Uhr. Verpasste heutige Zeiten werden geordnet nachgeholt; Inhaltsfenster beginnen beim letzten erfolgreichen Briefing.

## 4.9.0 – Briefing-Einstellungen (Planung 4.9, Schritt 20.1)

- Neue Postfach-Briefings sind standardmäßig aus; Uhrzeiten, Zielpostfach und Leerlaufverhalten lassen sich unter Einstellungen → Postfach-Briefings versions- und CSRF-geschützt ohne Neustart bearbeiten. Der bestehende Telegram-Tagesüberblick bleibt unabhängig.

## 4.8.6 – Abnahme Antwortentwürfe (Planung 4.8, Schritt 19.7)

- End-to-End-Abnahme mit synthetischer Mail und Offline-IMAP: Antwort ohne Aufgabe oder
  Termin, Threading und Signatur, voller Ordner, Verbindungsabbruch vor und nach APPEND,
  Wiederaufnahme nach einem Prozessabbruch und Schutz vor Doppelentwürfen.
- Release-Bericht `docs/archiv/Release-4.8.md` dokumentiert Funktion, Schalter, Tests und Grenzen.
- Regression: Der tatsächliche Entwurfsordner wird vor APPEND dauerhaft gebunden. Ein
  unklares Ergebnis wird auch nach einer Ordneränderung ausschließlich dort abgeglichen;
  ein nicht verfügbarer ursprünglicher Ordner löst keine neue Ablage an anderer Stelle aus.

## 4.8.5 – Einstellungen für Antwortentwürfe (Planung 4.8, Schritt 19.6)

- `drafts.enabled` (Standard an) erlaubt oder sperrt neue Antwortentwürfe global;
  `drafts.folder` überschreibt optional den Entwurfsordner. Beide sind unter Antworten
  ohne Neustart änderbar. `null` verwendet die bisherige Postfach- und SPECIAL-USE-Wahl.
- `auto_draft` ist nun global und je Postfach im Web einstellbar; der bestehende Standard
  bleibt aus. `smart_reply` ist weiterhin Voraussetzung. Bestehende Installationen
  werden nicht auf automatische Ablage umgestellt.
- Regression: Eine während der Generierung oder des IMAP-Abgleichs deaktivierte
  automatische Ablage verhindert APPEND an der Schreibgrenze; der Text bleibt lokal.

## 4.8.4 – Entwurfsvorschau (Planung 4.8, Schritt 19.5)

- Gespeicherte und simulierte Antwortentwürfe bleiben auf der Mail- und Vorschlagsseite
  lesbar. Antworttexte lassen sich kopieren; bei fehlender Zwischenablage oder verweigerter
  Berechtigung erklärt die Seite das manuelle Kopieren.
- Automatische Entwürfe erscheinen als versionsgebundene Aktionsergebnisse im bestehenden
  Benachrichtigungsprofil. Telegram zeigt den Text nur im Inhaltsmodus „Zusammenfassung“;
  Ruhezeiten, Bündelung und der Schutz vor Wiederholungen gelten weiterhin.

## 4.8.3 – Automatischer Antwortentwurf (Planung 4.8, Schritt 19.4)

- Neue Einstellung `auto_draft` (global und je Postfach, Standard aus): Erwartet eine Mail
  eine schriftliche Antwort, legt Mailhelp ohne Klick einen Entwurf im Entwurfsordner ab.
  Voraussetzung ist `smart_reply`. Mailhelp sendet nie selbst.
- Der automatische Entwurf trifft keine Entscheidung für dich: Offene Punkte stehen als
  Platzhalter wie „[Termin vorschlagen]“ im Text.
- Ein begonnener eigener Entwurf wird nie ersetzt, ein fertiger automatischer nicht doppelt
  abgelegt; ein Fehler beim Ablegen stoppt die Mailverarbeitung nicht.

## 4.8.2 – Antwortbedarf im Aktionsrouter (Planung 4.8, Schritt 19.3)

- Der Aktionsrouter erkennt, ob eine Mail eine schriftliche Antwort von dir erwartet
  (`reply_needed`, `reply_reason`), unabhängig von Aufgaben und Terminen.
- Das Schema für das Modell verlangt beide Felder; ältere gespeicherte Routen gelten als
  ohne Antwortbedarf. Korpus v3 und `mailhelp-evaluate` prüfen den Antwortbedarf.
- Prompt-Baseline als geprüfter Konfigurationsvertrag fortgeschrieben (ohne Nachweis der
  Modellqualität; die reale Prüfung folgt in der Abnahme).

## 4.8.1 – Betreff und Threading der Entwürfe (Planung 4.8, Schritt 19.2)

- Antwortentwürfe erhalten genau ein „Re: “: Aus „AW: Angebot“ wird „Re: Angebot“ statt
  „Re: AW: Angebot“. Weiterleitungskennzeichen wie „WG:“ bleiben.
- Threading (`In-Reply-To`, `References`, Reply-To als Empfänger) durch einen eigenen Test
  belegt.

## 4.8.0 – Entwurfsordner per SPECIAL-USE (Planung 4.8, Schritt 19.1)

- Fehlt der konfigurierte Entwurfsordner auf dem Server, legt Mailhelp einen Entwurf im
  vom Server als `\Drafts` markierten Ordner ab, sonst in einem gängigen Ordner wie
  „Entwürfe“. Ohne passenden Ordner wird nichts geschrieben.

## 4.7.5 – Abnahme Links zur Original-Mail (Planung 4.7, Schritt 18.6)

- End-to-End-Test: Der Link kommt in Todoist (Markdown) und im Google Kalender an;
  Sonderzeichen der Message-ID werden kodiert, ohne Message-ID entsteht kein Link.
- Release-Bericht `docs/archiv/Release-4.7.md`.

## 4.7.4 – Einstellung für den Mail-Client (Planung 4.7, Schritt 18.5)

- `imap.mailboxes[].mail_client`: `auto` (Standard), `apple_mail`, `gmail_web`,
  `outlook_web` oder `none`. In der Weboberfläche je Postfach im Reiter „Ziele“; wird ohne
  Neustart übernommen. `config.example.yaml` beschreibt die Werte.

## 4.7.3 – „Original-Mail öffnen“ in Web und Telegram (Planung 4.7, Schritt 18.4)

- Web-Karten verlinken die Original-Mail.
- Telegram: Schaltfläche für Gmail und Outlook im Browser; der Apple-Mail-Link steht als
  kopierbarer Text in der Nachricht, weil Telegram-Schaltflächen nur http(s) öffnen.

## 4.7.2 – Link zur Original-Mail in Aufgaben und Terminen (Planung 4.7, Schritt 18.3)

- Neue Aufgaben enden mit „📧 [Original-E-Mail öffnen](…)“ (in Todoist klickbar), neue
  Termine mit „📧 Original-E-Mail öffnen: …“. Gmail-Postfächer öffnen Gmail im Browser,
  alle anderen Apple Mail.
- Ohne Message-ID kein Link. Vorschlags-IDs und die Dublettenerkennung von Aufgaben bleiben
  unverändert; das Ledger zählt den Link zur Herkunft.

## 4.7.1 – Links für Gmail und Outlook im Browser (Planung 4.7, Schritt 18.2)

- Gmail im Browser: Suche nach genau der Message-ID (`rfc822msgid:`). Outlook im Browser:
  Suche nach der Message-ID (Outlook bietet keinen dokumentierten Direktlink).
- Automatische Wahl nach IMAP-Server: Gmail-Server öffnen Gmail im Browser, alle anderen
  Apple Mail. Outlook im Browser nur auf ausdrückliche Wahl.

## 4.7.0 – Message-ID und Apple-Mail-Link (Planung 4.7, Schritt 18.1)

- Neues Modul `domain/deep_links.py`: bereinigt die Message-ID einer Mail und erzeugt
  den Link `message://%3C…%3E`, der die Mail in Apple Mail öffnet. Ohne gültige
  Message-ID entsteht kein Link. Grundlage für die Links in Kalender und Aufgaben.

## 4.6.7 – Abnahme Terminänderungen und Absagen (Planung 4.6, Schritt 17.8)

- Fehlerbehebung: Der Aktionsrouter wertete die Absage eines bestimmten Termins als
  „keine Aktion“ (reale Auswertung, Fälle 10 und 38); es entstand kein Vorschlag. Er zählt
  sie jetzt als Terminkandidaten. Nachprüfung mit echtem Modell: Router 4/4.
- End-to-End-Test von der Mail bis zum verschobenen bzw. abgesagten Kalendereintrag für
  alle Abnahmekriterien aus Planung 4.6.
- Release-Bericht `docs/archiv/Release-4.6.md`.

## 4.6.6 – Korpus für Terminänderungen (Planung 4.6, Schritt 17.7)

- Korpus v3 enthält vier synthetische Fälle: Verschiebung um eine Woche, späterer Beginn,
  neuer Raum und ersatzlose Absage (38 Fälle insgesamt).
- `mailhelp-evaluate` vergleicht bei Terminen auch das frühere Datum einer Änderung.
- Prompt-Baseline als geprüfter Konfigurationsvertrag fortgeschrieben, ohne Nachweis der
  Modellqualität.

## 4.6.5 – Unklare Absagen sicher abgleichen (Planung 4.6, Schritt 17.6)

- Eine Absage mit verlorener Antwort wird nach einem Neustart über ihren Zieleintrag
  abgeglichen: abgesagt oder gelöscht heißt erfolgt, noch aktiv heißt weiter unklar. Sie
  wird nie automatisch wiederholt. Bisher blieb sie dauerhaft „unklar“, weil ein
  abgesagter Google-Eintrag in der Schlüsselsuche fehlt.

## 4.6.4 – Bestehende Termine ändern (Planung 4.6, Schritt 17.5)

- Eine bestätigte Änderung liest den Kalendereintrag vor dem Schreiben erneut und ändert
  nur Zeiten und Ort. Titel und Beschreibung des Eintrags bleiben; eine Notiz in der
  Beschreibung hält fest, was sich wann geändert hat. Bisher überschrieb Mailhelp Titel
  und Beschreibung mit den Angaben aus der Mail.
- Ein gelöschter Eintrag wird durch eine Änderung nie neu angelegt (Ergebnis
  „fehlgeschlagen“). Ein unklares Ergebnis wird nach einem Neustart über den Schlüssel der
  bestätigten Version abgeglichen und nicht wiederholt.
- Eine bestätigte Absage ändert nur den Status; ein bereits abgesagter oder gelöschter
  Eintrag braucht keinen zweiten Schreibzugriff.
- Fehlerbehebung: Ein CalDAV-Eintrag, der keine einfache Einzelveranstaltung ist (Serie),
  galt beim Lesen als „nicht vorhanden“; eine Absage wäre fälschlich als erledigt gemeldet
  worden. Er wird jetzt als nicht änderbar abgelehnt.

## 4.6.3 – Darstellung von Änderungen und Terminauswahl (Planung 4.6, Schritt 17.4)

- Web: Änderungen gegenüber dem Kalender mit durchgestrichenem altem und fettem neuem
  Wert; Absagen als roter Hinweis „Termin im Kalender stornieren“.
- Telegram (reiner Text): „Beginn: bisher … → neu …“.
- Mehrere passende Kalendertermine werden nummeriert angezeigt und lassen sich im Web und
  in Telegram auswählen (`choose_calendar_event`, versionsgebunden, nur angebotene
  Einträge). Die Auswahl erzeugt eine neue Version zur gesonderten Bestätigung.

## 4.6.2 – Kalenderabgleich für Änderungen und Absagen (Planung 4.6, Schritt 17.3)

- Änderungen und Absagen finden ihren bestehenden Kalendereintrag: ±1 Tag um das frühere
  bzw. abgesagte Datum, ohne früheres Datum per Titelsuche ±92 Tage um das neue Datum.
- Genau ein Treffer wird zum Ziel; fehlende Zeiten übernimmt Mailhelp aus dem Eintrag
  (alte Uhrzeit und Dauer bei „verschoben auf den 11.12.“, die Zeiten des abgesagten
  Termins). Die Rückfrage nach dem Eintrag entfällt.
- Kein oder mehrere Treffer: konkrete Rückfrage, mehrere Treffer werden als Kandidaten
  gespeichert; nie wird ein Termin geraten. Ein schon verschobener Eintrag ergibt „bereits
  vorhanden“.
- Ein gewähltes Ziel wird bei jeder weiteren Prüfung nur gelesen (`existing_event` für
  Google, CalDAV, Outlook); ist es gelöscht, öffnet sich die Frage erneut.
- Fehlerbehebung: Ein abgesagter Kalenderanhang ließ den Vorschlagsbau scheitern
  („Eine Stornierung erfordert eine Ziel-Event-ID“). Regressionstest ergänzt.

## 4.6.1 – Früheres Datum bei Terminänderungen (Planung 4.6, Schritt 17.2)

- `event_extraction` liefert bei `classification: "change"` zusätzlich
  `original_date_text`, das wörtliche frühere Datum; Datum, Zeit und Ort beschreiben den
  neuen Stand. Bei einer Absage beschreiben sie den abgesagten Termin.
- Der Vorschlag speichert das aufgelöste frühere Datum als `original_date` (nur bei
  Änderungen). `Proposal.calendar_candidates` nimmt später mehrdeutige Kalendertreffer
  auf. Gespeicherte Zustände bleiben ohne Migration gültig; Vorschlags-IDs für
  Extraktionen ohne das neue Feld bleiben gleich.

## 4.6.0 – Titelsuche im Kalender (Planung 4.6, Schritt 17.1)

- Alle Kalenderadapter (Google, CalDAV, Outlook) bieten `search_events(title_query,
  start, end)`: verwandte Termine in einem Zeitraum, Titelvergleich nur lokal
  (`domain/event_titles.py`, auch für zusammengesetzte Wörter). Abgesagte Termine fehlen;
  ein Lesefehler wird gemeldet statt als „kein Termin“ gewertet.
- Grundlage für den Abgleich verschobener und abgesagter Termine in den folgenden Schritten.

## 4.5.7 – Fristen in der Zusammenfassung (Planung Fristen, Schritte F.1 bis F.5)

- Ursache bestätigt (F.1, 11 reale Aufrufe): Das Modell ließ `deadlines` in 6 von 11
  Antworten ganz weg, weil das Schema nur `sentences` verlangte; Mailhelp setzte
  stillschweigend `[]` ein.
- Neues Antwortschema `SummaryAnswer`: `deadlines` ist Pflicht und steht vor
  `sentences`. Eine fehlende Liste ist ein Schemafehler mit Wiederholung. Gespeicherte
  Zusammenfassungen bleiben ohne Migration lesbar.
- Die Zusammenfassung erhält bei eigenen Notizen die Perspektive. Keine Fristen sind
  Kopfzeilendaten weitergeleiteter Nachrichten und eine Anmeldefrist, wenn die nutzende
  Person schon angemeldet ist (Entscheidung vom 8. November 2026).
- Korpus: Fall 30 erwartet die elf genannten Sitzungstermine statt eines kopierten
  Datums aus Fall 03.
- Fehlerbehebung: `src/mailhelp/defaults/prompts.yaml` hatte die Prompt-Änderungen aus
  4.5.2 und 4.5.3 nicht erhalten. Die Vorlage ist wieder identisch; ein Test sichert das.
- Reale Abnahme über alle 34 Fälle (126 Aufrufe, 0,07 $): Zusammenfassung 31 von 34
  (vorher 14 von 25).

## 4.5.6 – Eigene Notizen immer relevant und reale Auswertung (Planung 4.5, Schritt 16.6)

- Eigene Notizen und eigene Weiterleitungen (`self_mail`) gelten ohne Relevanzaufruf als
  relevant (`topic_ids: []`, Begründung „Eigene Notiz: immer relevant“, Quelle
  `self_mail`). Anlass: In der realen Auswertung wurde die weitergeleitete Einladung
  „Bitte eintragen“ als irrelevant eingestuft; es wäre kein Vorschlag entstanden. Ein
  Postfach ohne aktivierte Themen bleibt abgeschaltet, auch für eigene Notizen. Jede
  Anlage bleibt bestätigungspflichtig.
- `mailhelp-evaluate` wendet dieselbe Regel an und vergleicht ein Datum ohne
  vorangestellten Wochentag („Samstag, 5. Dezember 2026“ = „5. Dezember 2026“).
- Reale Auswertung (deepseek-v4.1-flash über OpenRouter): Router 25 von 25, darunter alle
  drei eigenen Notizen. Nachprüfung der Notiz-Fälle nach der Korrektur: Relevanz,
  Routing und Extraktion bestehen; offen sind nur Fristen der Zusammenfassung
  (eigener Plan: `docs/archiv/Planung-Fristen-Zusammenfassung.md`).

## 4.5.5 – Abnahme eigene Notizen (Planung 4.5, Schritte 16.6 und 16.7)

- End-to-End-Regressionstest der Landesversammlung, synthetisiert: Eine eigene Notiz
  mit drei Einladungsfotos ergibt einen Terminvorschlag für die nutzende Person.
- Das Offline-Prompt-Gate besteht für alle 34 Fälle. Release-Bericht:
  `docs/archiv/Release-4.5.md`. Die Auswertung mit einem echten Modell steht aus.

## 4.5.4 – Korpus für eigene Notizen (Planung 4.5, Schritt 16.5)

- Korpus v3 enthält drei synthetische eigene Notizen (Einladungsfoto mit „Ich nehme
  teil“, weitergeleitete Einladung mit „Bitte eintragen“, Aufgaben-Notiz); insgesamt
  sind es jetzt 34 Fälle.
- `mailhelp-evaluate` übergibt Routing und Extraktion dieselbe Perspektive wie die
  Verarbeitung (gemeinsames Modul `processing.perspective`). Den aus Bildanhängen
  erkannten Text kann ein Korpusfall unter `vision` mitliefern.

## 4.5.3 – Eigene Notizen in der Extraktion (Planung 4.5, Schritt 16.4)

- Aufgaben- und Terminextraktion erhalten wie der Router das Feld `perspective`.
  Eine Teilnahme- oder Eintragungsnotiz macht die Veranstaltung aus Anhang oder
  Weiterleitung zum eigenen Termin (`responsibility: user`). Die Fakten stammen aus
  dem Original, nicht aus der Notiz. Eine Absage erzeugt keinen Termin.
- Die Prompt-Baseline ist als geprüfter Konfigurationsvertrag fortgeschrieben,
  ohne Nachweis der Modellqualität.

## 4.5.2 – Eigene Notizen im Aktionsrouting (Planung 4.5, Schritt 16.3)

- `action_router` erhält bei eigenen Mails und Weiterleitungen das von der Anwendung
  gesetzte Feld `perspective`. Der Prompt kehrt die Perspektive um: „Ich nehme teil“
  oder „Bitte eintragen“ mit einem Termin aus Anhang oder Weiterleitung ist ein
  Termin der nutzenden Person, eine eigene Handlungsanweisung eine Aufgabe. Für
  andere Mails ändert sich die Eingabe nicht.
- Die Prompt-Baseline ist als geprüfter Konfigurationsvertrag fortgeschrieben.
  Die Modellqualität ist damit noch nicht belegt, das folgt in Schritt 16.6.

## 4.5.1 – Weiterleitungen erkennen (Planung 4.5, Schritt 16.2)

- Weiterleitungen werden am Betreff (`WG:`, `Fwd:`, `Fw:`) und an den Trennzeilen von
  Apple Mail, Outlook, Gmail und Thunderbird erkannt (deutsch und englisch).
  `MailState.is_forwarding` und `MailState.forwarded_headers` halten Absender, Datum,
  Betreff und Empfänger des Originals. Bei eigenen Mails ist `user_note` nur die Notiz
  über der Weiterleitung.

## 4.5.0 – Eigene Mails erkennen (Planung 4.5, Schritt 16.1)

- Mails von einer eigenen Adresse des Postfachs gelten als eigene Notiz:
  `MailState.self_mail` und `MailState.user_note`. Eigene Adressen sind der
  IMAP-Benutzername, neue Aliase unter `imap.mailboxes[].own_addresses` und Adressen
  in `personal_info`. Anzeigenamen zählen nicht. Die Markierung autorisiert keine
  Anlage, und gespeicherte Mails bleiben ohne Migration gültig.

## 4.4.1 – Schnelle Web-Aktionen bei großen Datenbeständen

- Fehlerbehebung mit Regressionstest: Der Bedien-Thread speicherte in jedem Durchlauf
  alle aktuellen Vorschläge und ihre Mails erneut, obwohl sich nichts geändert hatte.
  In einer Instanz mit 1.664 Mails waren das 224 Vorschläge etwa alle vier Sekunden.
  Die Reparatur läuft jetzt nur im ersten Durchlauf nach dem Start.
- Fehlerbehebung mit Regressionstest: Jeder Speichervorgang, auch der eines
  Postfachordners, baute die Übersicht aus allen Mails neu auf (rund 1 s bei 1.664
  Mails). Die Übersicht wird jetzt nur nach Änderungen an angezeigten Zuständen neu
  aufgebaut. Sie liest dabei nur geänderte Dateien.
- Fehlerbehebung mit Regressionstest: Identische Zustände werden nicht mehr neu
  geschrieben.
- Relevanzdialoge, Abgleichjournale und bestätigte Anlagen werden pro Durchlauf aus
  einem Verzeichnislauf und zwischengespeicherten Ausschnitten bestimmt. Ein
  Durchlauf dauert bei 2.000 Mails rund 55 ms statt 4,8 s.
- Die Karte fragt ihr Ergebnis in den ersten drei Sekunden alle 0,1 s statt alle
  0,5 s ab.
- Gemessen vom Absenden bis zum sichtbaren Ergebnis: mit 2.000 synthetischen Mails im
  Median 0,33 s statt 6,9 s mit 4.4.0. Mit einer lokalen Kopie der realen Daten
  (1.664 Mails) 0,33–0,35 s statt 2–9 s.

## 4.4.0 – Pufferschicht für Web-Eingaben und Bedienung ohne Wartezeit

- `POST /aktion` nimmt Befehle ohne Ablagesperre und ohne andere zwischen Threads
  geteilte Sperre an. Exklusive Kapazitätsmarken, unveränderliche Quittungen und
  Eingangsdateien sichern jeden quittierten Befehl. Der Bedien-Thread übernimmt sie
  vor allen anderen Arbeiten. Absturz, Doppelklick und Neustart erzeugen weder Verlust
  noch doppelte Ausführung. Beschädigte Dateien werden isoliert und ohne Inhalt gemeldet.
- Nach dem Absenden erscheint sofort die Übersicht. Die Karte zeigt
  „Wird verarbeitet …“, bietet bis zum Ergebnis keine weitere Aktion an und zeigt
  danach das Ergebnis. Fehler, Ablehnungen und unklare Anlagen bleiben auf allen
  gekoppelten Geräten sichtbar, bis „Zur Kenntnis genommen“ gewählt wird.
- Gemessen bei laufender Mailanalyse, blockiertem Telegram-Versand, fünf
  gleichzeitigen Browsern und 5 s gehaltener Ablagesperre: Annahme im Median 9–33 ms,
  im Maximum höchstens 52 ms unter Windows, Linux und Docker; im Browser über HTTP 12–62 ms. Unter 4.3.0 wartete
  dieselbe Annahme 5.006 ms. `/status` zeigt die Annahmezeit der letzten 20 Web-Aktionen.
- Fehlerbehebungen mit Regressionstests:
  - Ohne JavaScript lud sich die Übersicht wegen der Sprungmarke nie neu.
    Der Refresh nennt jetzt ein Ziel ohne Sprungmarke.
  - `app.js` übernimmt keine `<noscript>`-Inhalte mehr aus nachgeladenem HTML.
  - Auf breiten Bildschirmen wählt die Übersicht die Karte der Sprungmarke aus,
    sodass das Ergebnis sichtbar bleibt.
  - Die Übernahme quittierter Befehle wird nicht mehr durch die Warteschlangengrenze
    abgewiesen.
  - Die Übersicht zeigt ein Ergebnis nur noch einmal auf der Karte. Die zusätzliche
    `?ergebnis=`-Meldung oben entfällt. Weiterleitungen von `/aktion/<id>` springen
    zur Karte.
  - Der Toast zeigt nur die Ergebnismeldung statt des ganzen Kartentexts und blendet
    sich nach sechs Sekunden aus. Auf schmalen Bildschirmen verdeckte er die Schaltflächen.
  - Eine noch unbekannte Aktion (404 nach verlorener POST-Antwort) gilt als
    „wird geprüft“ und nicht mehr als Verbindungsfehler.
  - „Zuletzt erledigt“ wird zusammen mit der Karte aktualisiert.
  - Eine Seriengruppe öffnet sich, solange eines ihrer Mitglieder eine Aktion zeigt.
  - Auf breiten Bildschirmen zeigt auch die kompakte Liste das Ergebnis einer Aktion.
    Bisher war es dort ausgeblendet und nur kurz im Toast zu sehen.
  - Die JavaScript-Pfade der Pufferschicht sind vollständig im Browser getestet
    (`ui_tests/test_ui_v44_paths.py`).
- 30 Browsertests aus 4.2 und 4.3 erwarteten noch das Verhalten vor den Ergebniskarten
  oder fragten das Lesemodell ab, bevor es veröffentlicht war. Sie prüfen jetzt das
  Verhalten von 4.4.
- Ein E2E-Test erwartete nach einem simulierten Antwortverlust fälschlich
  „Angelegt.“. Er prüft jetzt den Hinweis auf die unklare Anlage, die bis zur
  Kenntnisnahme sichtbar bleibt.

## 4.3.0 – Aufgaben ohne Mengenfragen und sichere Terminserien

- Router und Aufgabenextraktor schließen werbliche Download-/Leseangebote und
  unverbindliche Höflichkeitsweiterleitungen ausdrücklich aus. Der synthetische
  Qualitätskorpus enthält drei weitere Fälle; Offline-Verträge behaupten keine
  gemessene Qualität kostenpflichtiger Modelle.
- Extraktionszahlen bleiben als Diagnose gespeichert. Positive Ergebnisse
  erhalten keine künstliche Mengenfrage; ein vollständig leerer Befund trotz
  positiver Routerzählung meldet verständlichen Prüfbedarf zur Mail.
- Gleichnamige Termine derselben Quelle erhalten einen stabilen Serienschlüssel
  und bei aufgelöstem Datum unterscheidbare Titel. Abgleich und Aktionsschlüssel
  verwenden weiterhin den Grundtitel. Alte Akten werden ohne neue Version ergänzt.
- Telegram fragt bei einer eindeutigen Zeitantwort nach „Alle“ oder „Nur diesen“.
  Die Weboberfläche gruppiert Serien und erlaubt gemeinsame Uhrzeiten und Ausnahmen,
  auch ohne JavaScript. Gespeicherte Uhrzeiten bleiben als manuelle Fakten geschützt.
- Eine eigene Sammelbestätigung bindet die exakt angezeigten Versionen. Vorprüfungen
  erfolgen für die ganze Liste vor dem ersten Schreiben, ohne Netzaufrufe unter der
  Ablagesperre. Jeder Termin behält seinen eigenen Schlüssel und Wiederanlauf-Abgleich;
  geänderte Versionen oder widerrufene Sitzungen stoppen verbleibende Anlagen.

## 4.2.0 – Reaktionsschnelle Web-Aktionen und „Schon erledigt“

- Web-Befehle werden nach dem Neustart-Abgleich vor Schreib-/Revisionswiederaufnahmen
  und Telegram-Eingaben ausgeführt. Versand hält keine gemeinsame Dialog-/Ablagesperre;
  die dauerhafte Outbox bewahrt gleichzeitig neu eingehende Nachrichten.
- Wartezeit bis zum Beginn sowie Dialog- und Ablagesperrzeiten werden ohne Inhalte
  protokolliert. `/status` zeigt Median und Maximum der letzten 20 gemessenen Web-Aktionen.
- `/api/aktion/<id>` liefert nach erneuter Sitzungsprüfung ausschließlich Status und
  Weiterleitungsziel der eigenen Aktion. JavaScript fragt diesen Endpunkt ab; ohne
  JavaScript bleibt automatisches Neuladen erhalten. Der Hinweis auf eine angeblich
  abzuwartende Mailanalyse entfällt.
- „Schon erledigt“ schließt die genaue Vorschlagsversion lokal als `rejected` mit
  `resolution="already_done"`. Externe Anlagen werden nicht aufgerufen. Das Lernlog
  vermerkt die positive Relevanz; CLI- und Browser-Lernen schützen solche Beispiele
  vor erneuter negativer Kategorisierung. Status und Berichte weisen sie separat aus.
- Der Neustart-Abgleich ordnet „Schon erledigt“ ausschließlich der bestätigten
  Vorschlagsversion und ihrem tatsächlichen Abschlusskennzeichen zu; fremde
  Entscheidungen erzeugen kein positives Lernprotokoll für diese Aktion.
- Ein zufälliger Fehlalarm im PIN-Speichertest ist deterministisch abgesichert:
  erwartete Hashfelder werden feldgenau geprüft, statt kurze Zahlenfolgen auch
  innerhalb sicherer Hashwerte fälschlich als Klartextspeicherung zu bewerten.

## 4.1.11 – Messbare Qualitätsaufgaben und konservativer Prompt-Schutz

- Plattformübergreifende Befehle und VS-Code-Tasks für Schnelltest, vollständige
  Abnahme mit aktuellen Paketen, Browser-Smoke und Prompt-Gate. Der Schnelltest nutzt
  pytest-xdist mit Workstealing und dokumentiert seine Gesamtlaufzeit. Das nach den
  Messungen gemeinsam angepasste 15-Sekunden-Ziel gilt für ausdrücklich ausgewählte
  TDD-Tests (`python -m devtools.check tdd <Testdatei oder Node-ID>`).
- Mutationstests mit festgeschriebenem mutmut 3.8.0 und vollständiger Linux-Abhängigkeitssperre;
  manuell und wöchentlich ausführbarer Workflow mit 90-%-Schranke. Nur getötete Mutanten
  zählen als erkannt, Zeitüberschreitungen und ungetestete Mutanten verbessern den Wert nicht.
- Abschlussaudit: 1.001 von 1.011 Kernmutanten getötet (99,01 %); alle zehn Überlebenden
  einzeln bewertet. Direkte Invarianten prüfen Revisionen, Freigaben, Profilbindung,
  Autorisierung, Wiederaufnahme unklarer Ergebnisse und atomare Speicherung.
  Parallele Volltests führen Prozess- und E2E-Prüfungen gemeinsam sequenziell aus.
- Das Offline-Prompt-Gate verweigert auch Textänderungen gegenüber der geprüften
  Konfigurationsbasis. Simulierte Antworten werden ausdrücklich nicht als Beleg für
  echte Modellqualität gewertet.
- Sicheres YAML-Laden verwendet bei Verfügbarkeit den C-Parser; dieselben Typ- und
  Sicherheitsprüfungen testen den Python-Fallback und den kompilierten Parser.
- Behoben: Die Bereinigung eines erfolgreichen Tests konnte Coverage-Dateien eines
  parallel laufenden Volltests löschen. Volltests verwenden jetzt einen eigenen
  Coverage-Pfad je Aufruf; die Bereinigung berücksichtigt genau diesen Pfad.
  Der Regressionstest wurde gegen die alte und die korrigierte Bereinigung geprüft.
- Automatische Tests erzeugen unkonfigurierte HTTP-Clients mit einem gesperrten
  Simulationstransport. Versehentliche echte Provideraufrufe scheitern sofort;
  ausdrücklich übergebene Simulationstransporte bleiben unverändert wirksam.
- Behoben: Eine Zustandsdatei mit ungültigem UTF-8 umging die Behandlung beschädigter
  JSON-Daten. Schreibfreies Lesen meldet jetzt `CorruptState` ohne Verschieben;
  normales Laden isoliert die ursprünglichen Bytes als `.corrupt`. Der Regressionstest
  scheiterte vor dem Fix mit `UnicodeDecodeError` und besteht danach.

## 4.1.10 – Thema für persönliche Termine und Terminhinweise

- Neues Thema „Persönliche Termine und Terminhinweise“ in `topics.yaml`: Mails, die einen
  konkreten Termin mitteilen, bestätigen, ändern oder absagen, sowie Einsatz-, Dienst-,
  Stunden- oder Blockpläne mit eigenen Einsätzen, auch wenn die Termine nur im Anhang stehen.
  Ein Blockplan mit eigenen Unterrichtsstunden im PDF-Anhang wurde bisher ohne passendes
  Thema als irrelevant eingestuft. Werbung mit Fristen, allgemeine Veranstaltungshinweise
  und Paketankündigungen sind ausgeschlossen.
- Qualitätskorpus v3 um zwei synthetische Fälle erweitert: ein Einsatzplan mit zwei eigenen
  Terminen (relevant, zwei Termine) und eine Werbemail mit Frist (irrelevant). Das
  Evaluierungs-Gate scheitert, wenn das Thema in `topics.yaml` fehlt oder deaktiviert ist.

## 4.1.9 – Browser-Smoke und offline ausgelöste Aktionen

- Planung 4.1, Schritt 9.13: `python -m pytest ui_tests -m smoke --no-cov` prüft in rund
  40 Sekunden Anmeldung, Bestätigen, Übersicht, Offline-Seite, Einrichtung ohne JavaScript und
  Barrierefreiheit. Ein neuer Browsertest belegt, dass eine offline ausgelöste Bestätigung
  weder ausgeführt noch später vom Service Worker wiederholt wird.

## 4.1.8 – Deterministisches Evaluierungs-Gate für Prompts und Themen

- Planung 4.1, Schritt 9.12: Ein deterministisches Gate führt den Qualitätskorpus v3 mit dem
  echten `prompts.yaml` und `topics.yaml` durch den Auswertungspfad von `mailhelp-evaluate`;
  nur die Modellantworten sind simuliert. Fehlende oder umbenannte Stufen, nicht auflösbare
  Routen und entfernte oder deaktivierte Korpusthemen lassen jeden Testlauf scheitern, bevor ein
  bezahlter Aufruf entstünde. Die Wirkung neuer Formulierungen auf echte Modelle misst weiterhin
  `mailhelp-evaluate` mit echtem Anbieter.

## 4.1.7 – Deterministische Zeitreisen mit time-machine

- Planung 4.1, Schritt 9.11: `time-machine` ersetzt die Monkeypatches einzelner Uhrfunktionen
  in den Kalender-, iCalendar- und Telegram-Tests. Neue Tests reisen mit den echten
  Standarduhren durch Ablauf von Web-Sitzungen (30 Tage), Anmeldecodes (10 Minuten) und
  Google-Zugriffstokens (1 Stunde). Ein Kalendertest erwartete wegen seines Patches eine
  UTC-Uhrzeit in der Änderungsnotiz; er prüft jetzt die tatsächlich geschriebene Ortszeit.

## 4.1.6 – Property-Tests für MIME, Datumslogik und LLM-Antworten

- Planung 4.1, Schritt 9.10: Hypothesis prüft feindselige Multipart-Mails mit unpassenden
  Grenzen, Zeichensätzen und Transferkodierungen, Wochentags- und Jahreserkennung von 1900
  bis 2099, eindeutige oder abgewiesene Ortszeiten an Zeitumstellungen gegen ein unabhängiges
  Orakel sowie abgeschnittene, in Markdown gefasste oder falsch geformte LLM-Antworten bis zur
  Schemaprüfung der Analyse. Alle Eigenschaften bestehen ohne Änderung am Anwendungscode.

## 4.1.5 – Test-Factories für Vorschläge, Mailzustände und Einstellungen

- Planung 4.1, Schritt 9.9: `tests/fakes/factories.py` liefert gültige Standardobjekte für
  `Proposal`, `MailState` und `Settings` (minimal und vollständig aus `config.example.yaml`);
  Tests geben nur noch ihre Abweichungen an, verschachtelte Einstellungen werden
  zusammengeführt. Die bisherigen Builder nutzen die Factories, Roh-Dictionaries in den
  Profil- und Laufschleifentests sind ersetzt.

## 4.1.4 – Lastfeste Prozess-Sicherheitstests

- Planung 4.1, Schritt 9.5: `ProcessHarness` wartet nicht mehr starr 20 Sekunden auf den
  Kindprozess. Er wartet, solange der Prozess lebt, bis zu einer großzügigen Obergrenze
  (120 s, einstellbar über `MAILHELP_TEST_PROCESS_SECONDS`), und meldet einen ohne Ergebnis
  beendeten Prozess sofort. Unter hoher I/O-Last auf Windows scheitern gesunde Läufe dadurch
  nicht mehr an der Zeitgrenze.

## 4.1.3 – Testimporte ohne sys.path-Manipulation

- Planung 4.1, Schritt 9.4: Alle Tests importieren gemeinsame Doubles als
  `tests.fakes.<modul>` beziehungsweise `tests.scenarios.<modul>`; die `sys.path`-Schleifen in
  `tests/conftest.py` und `ui_tests/conftest.py` sind entfernt. Zwei Tests luden ein anderes
  Testmodul über `__import__`; sie nutzen jetzt die gemeinsamen Doubles, und der Grenztest
  erkennt solche dynamischen Importe. Der Docker-Smoke setzt `PYTHONPATH=/`.

## 4.1.2 – Testpakete tests.fakes und tests.scenarios

- Planung 4.1, Schritt 9.3: `tests/fakes` und `tests/scenarios` sind reguläre Pakete mit
  beschreibender Gliederung; das Projektverzeichnis steht über `pythonpath` im Importpfad.
  Die Umstellung aller Importe folgt in Schritt 9.4.

## 4.1.1 – Pytest-Marker für schnelle Entwicklungsläufe

- Planung 4.1, Schritt 9.2: Die Marker `slow`, `process` und `e2e` sind in `pyproject.toml`
  registriert und mit `--strict-markers` verbindlich. `pytest -m "not (slow or process or e2e)"
  --no-cov` lässt 130 lange oder prozessstartende Tests aus und braucht unter Windows rund ein
  Drittel der Gesamtlaufzeit. Ein Wächtertest verlangt die Markierung jedes Tests mit
  `ProcessHarness` und jedes Moduls unter `tests/e2e`.

## 4.1.0 – Korpus für Jimdo-Anfragen und Stellplatzbuchungen

- Planung 4.1, Schritt 9.1: Der Release-Korpus v3 enthält fünf neue synthetische Fälle für
  Jimdo-Kontaktanfragen sowie Buchungsbestätigung und Stornierung von Stellplätzen; Werbung
  von Jimdo und Roadsurfer muss irrelevant bleiben. Ein Test weist mit simuliertem Anbieter
  Erkennung, Zeitraum der Buchung und Newsletter-Ausschluss nach.

## 4.0.3 – Planung 4.2

- [Planung 4.2](docs/archiv/Planung-4.2.md): Web-Aktionen sollen innerhalb einer Sekunde beginnen,
  auch während Mailanalyse und Telegram-Versand. Grundlage sind die Messungen vom
  5. November 2026; Schritte 10.1–10.6 von der Messung der Wartezeiten bis zur Abnahme.

## 4.0.2 – Thema für Behörden und Auflagen

- Neues Thema „Behörden und Auflagen für Betrieb und Biogasanlage“ in `topics.yaml`:
  Anforderungen von Landratsamt, Gewerbeaufsicht, Immissionsschutz, Baurechtsamt oder
  Landwirtschaftsamt wie Prüfberichte, Schulungsnachweise, Fristen, Kontrollen und
  Auflagen. Solche Mails wurden bisher ohne passendes Thema als irrelevant eingestuft.

## 4.0.1 – Verklemmung von Weboberfläche und Mailabruf behoben

- Behoben: Nach einer Web-Aktion konnten Weboberfläche, Mailabruf und Telegram-Bedienung
  dauerhaft hängen bleiben; nur `/health` und der Telegram-Empfang antworteten noch, bis
  zum Neustart. Ursache war eine umgekehrte Sperrreihenfolge: Die
  Benachrichtigungszustellung hielt die Sperre der Zustandsablage und fragte den
  Befehlseingang beziehungsweise die Push-Abonnements, während eine Webseite deren eigene
  Sperre hielt und auf die Ablage wartete. Befehlseingang und Push-Abonnements nutzen
  jetzt die Sperre der Ablage selbst. Regressionstests stellen beide Verklemmungen mit
  zwei Threads nach.

## 4.0.0 – Browser-First Inbetriebnahme und Web-Lernmodus

Haupt-Release aus den abgenommenen Arbeitsständen 3.6.38, 3.7.19 und 3.8.28.

- Ersteinrichtung ohne vorbereitete `config.yaml` im Browser, geschützt durch einen
  beim Start ausgegebenen Terminal-Code; Übergang in den Normalbetrieb im selben Prozess.
- Anmeldung per Terminal-Code, Telegram-Code oder Web-Passwort; Google- und
  Microsoft-Konten werden im Browser verbunden.
- Web-Lernmodus unter `/lernen` mit Kostenschätzung, Hintergrundlauf, Pause, Abbruch
  und ausdrücklicher gemeinsamer Übernahme von Themen, Ausschlüssen, Absendern und Ordnern.
- `/dienst/neu-laden` ohne Prozessneustart, `/dienst/selbsttest` mit Empfehlungen,
  Monatskosten und letzte Abfrage je Postfach auf `/status`.
- Konkurrierende Bedienung und Prozessabbrüche für sieben Anbieter unter Windows,
  Linux und Docker abgesichert.
- Behoben: Wurde die Systemuhr während der Verarbeitung zurückgestellt (NTP oder
  Zeitabgleich einer VM wie WSL 2), scheiterte die Mail mit `internal_error` oder ihr
  Zustand wurde als `.invalid` isoliert. `updated_at` bewegt sich jetzt beim Speichern
  durch Orchestrator und Vorschlagsablage nie rückwärts, ein neuer Mailzustand liest die
  Uhr nur einmal, und die erneute Prüfung einer aussortierten Mail ist abgesichert.

## 3.8.28 – Gesamtabnahme 3.8

- Gesamtabnahme nach Q4.6 bestanden und im [Releasebericht 3.8](docs/archiv/Release-3.8.md)
  dokumentiert: vollständige Suite unter Windows und Linux mit 100 % Zeilen- und
  Branch-Abdeckung, 219 Browsertests mit 100 % JavaScript-Blockabdeckung, installiertes
  Wheel auf beiden Plattformen, Docker-Ablauf mit hartem Abbruch und zwei Neustarts.
- Abschlussbericht mit Szenario, Anbieter/Operation, Plattform, Testreferenz, Ergebnis,
  gefundenen Fehlern (behoben in 3.8.27) und begründeten Einschränkungen.
- Planung 3.8 und Gesamtfahrplan 4.0 auf „abgenommen“ gesetzt; offen ist nur Schritt 8.8
  (Release 4.0.0). Keine Verhaltensänderung.

## 3.8.27 – Lange Vorschlags-IDs entscheidbar

- Behoben: Vorschläge „Nachricht manuell prüfen“ für zu große Anhänge ließen sich
  weder verwerfen noch bestätigen; Web und Telegram meldeten „Die Eingabe ist ungültig.“
  Ihre ID `manual_attachment_<Mail-ID>` hat 42 Zeichen, das interne Entscheidungsmodell
  akzeptierte aber nur 32. Es akzeptiert jetzt wie der Vorschlag selbst 64 Zeichen;
  bereits wartende Vorschläge sind ohne Migration wieder entscheidbar.
- Ein Wächtertest stellt sicher, dass kein Modellfeld mit Vorschlagsbezug strenger
  ist als `Proposal.id`.
- Abgewiesene Prüfbefehle protokollieren das Ereignis `command_refused` mit
  Befehlsart, Status, Fehlerklasse und betroffenen Feldnamen, ohne Feldwerte.

## 3.8.26 – Web-Lernmodus, Laufzeitwechsel und Anbieterabnahme

- Gemeinsamer Lernkern für Terminal und Browser, persistierter Hintergrundjob mit
  Pause, Abbruch, Neustart-Wiederaufnahme und Budgetreservierung vor jedem Modellaufruf.
  Preisobergrenze und Budget werden vor dem ausdrücklichen Start angezeigt.
- Getrennte Laufgenerationen verhindern nach Abbruch und sofortigem neuem Start,
  dass verspätete Ergebnisse, Kostenreservierungen oder Fehler den neuen Job verändern.
- Der Erstzugangscode wird auch bei gepufferter Konsolenausgabe, etwa in Docker,
  sofort ausgegeben. Ein während der Abnahme reproduzierter Fehler ist damit behoben.
- Bearbeitbare Themenkarten mit Belegen, Postfachzuordnung, Ausschlussthemen und
  optionalen Absenderfiltern. Zusätzliche Abrufordner sind auswählbar; Spam und
  Papierkorb bleiben zunächst abgewählt. Erst die gemeinsame bestätigte Übernahme
  schreibt die lokalen Dateien über ein wiederherstellbares Journal.
- `/dienst/neu-laden` bereitet neue Verbindungen vor und wechselt am sicheren
  Mailzyklus. Sitzung und Dateistand werden vor der Aktivierung erneut geprüft;
  alte Verbindungen schließen erst danach. Unfertige Analysen werden zuerst beendet.
- Die Ersteinrichtung aktiviert den Normalbetrieb ohne Austausch des Prozesses.
  Der Lernmodus bleibt neben `--learn` erreichbar.
- Lesender Selbsttest mit Diagnoseempfehlungen; Monatskosten in der konfigurierten
  Zeitzone und letzte Abfrage je Postfach auf der Statusseite.
- Gemeinsame Sicherheitsmatrix über reale Google-, Todoist-, Microsoft-, CalDAV-
  und Apple-Erinnerungen-Adapter mit synthetischem HTTP-Transport; harte Prozessabbrüche
  und zweimaliger Wiederanlauf je Anbieter. CI enthält diese Matrix auch in Docker.
- Die 27 Entwicklungsschritte sind 3.8.0–3.8.26 zugeordnet. Die gesonderte Freigabe
  4.0.0 (Schritt 8.8) wird durch diesen Arbeitsstand nicht veröffentlicht.

## 3.7.19 – Ersteinrichtung und OAuth im Browser

- Ohne `config.yaml` startet ausschließlich der geschützte Einrichtungsserver.
  Ein beim Start automatisch im Terminal ausgegebener Einmalcode öffnet den
  fünfstufigen Assistenten; IMAP-Abruf und Schreibadapter starten erst nach Abschluss.
- Web-Passwörter werden als gesalzene scrypt-Hashes außerhalb der Konfiguration
  gespeichert. Passwort, Terminal-Code und Telegram-Code verwenden dieselben
  widerrufbaren Sitzungen; lokale Passwort-Rücksetzung meldet alle Geräte ab.
- Versionierte Einrichtungsentwürfe, HMAC-geschützte Wiederholungsbelege,
  leere Passwortfelder und erneute Autorisierung nach Verbindungsprüfungen.
  `config.yaml` wird als letzter atomarer Aktivierungsmarker geschrieben;
  unterbrochene Vorbereitungen können wieder aufgenommen werden.
- IMAP-Prüfung mit Ordnerliste und Special-Use-Vorauswahl, OpenRouter-Schlüssel-,
  Guthaben-/Limit- und Modellkatalogprüfung sowie Ollama-Modellauswahl.
  Der gewählte lokale Betrieb bleibt nach dem Neustart aktiv; bisherige
  OpenRouter-Konfigurationen behalten ihren Analyse-Fingerabdruck.
- Kalender- und Aufgabenprüfung bleibt lesend. Todoist benötigt für einen
  persönlichen API-Token keine ungenutzte OAuth-Client-ID oder Client-Secret mehr.
- Google-Playground-Anleitung im Assistenten und in den Zielprofilen; zusätzlich
  Google-Webanmeldung mit registrierter Rückleitung, State, PKCE und Sitzungsbindung.
  Kalenderliste mit Schreibrechten und Pagination, Auswahl als neuer Konfigurationsentwurf.
- Microsoft-Geräteanmeldung im Hintergrund mit dauerhaftem Status, Polling-Abstand,
  Wiederaufnahme nach Neustart und Codeanzeige samt Kopierknopf im Browser.
  Tokens werden nur bei weiterhin gültiger Sitzung und unveränderten Clientdaten gespeichert.
- Eigene Code-, Browser-, Fehler-, Wiederholungs- und Neustartprüfungen ergänzen die
  bisherigen Parallelbedienungs- und Prozessabbruchtests. Neue Persistenzmodelle besitzen
  schema-versionierte JSON-Verträge und Schema-Snapshots.
- Die Zuordnung der 20 Planschritte zu 3.7.0–3.7.19 steht in `docs/archiv/Planung-3.7.md`.
  Dieser Arbeitsstand bündelt die Umsetzung; Zwischenreleases wurden hier nicht veröffentlicht.
- Gesamtabnahme: jeweils 2.966 Tests unter Windows und Linux mit 100 % Zeilen- und
  Branch-Abdeckung; 215 Browsertests mit 100 % JavaScript-Blockabdeckung. Zusätzlich
  bestehen 78 Python- und 10 Browsertests gegen das installierte Wheel; `ruff` und
  `mypy` sind ohne Befund. Grenzen der Docker-Prüfung stehen in `docs/archiv/Release-3.7.md`.

## 3.6.39 – Feste DeepSeek-Provider: CoreWeave statt Together

- `action_router`, `task_extraction`, `event_extraction`, `mail_question_resolution` und
  `proposal_revision` verwenden jetzt `coreweave` und danach `parasail` statt `together`
  (weiterhin `allow_fallbacks: false`). Grund: Auswertung der LLM-Logs vom 12.10. bis
  04.11.2026 – Together verursachte 49 % der Kosten bei 1,20 USD je Million Ausgabe-Tokens;
  CoreWeave kostet 0,65 USD bei ähnlichem Durchsatz (etwa 270 statt 340 Tokens/s).
- Die Änderung an `prompts.yaml` ändert den Konfigurations-Fingerabdruck: Noch nicht
  abgeschlossene Mails warten wie bei jeder Analyseänderung, statt weiterzulaufen.

## 3.6.38 – Fehlende und beschädigte maßgebliche Akten (Schritt 7.8)

- Upgrade-Absicherung: Alte noch nicht begonnene Freigaben werden nur mit passendem
  ausgeführten Bestätigungsbeleg an die ursprüngliche gültige Websitzung beziehungsweise
  die weiterhin erlaubte Telegram-Identität gebunden.
  Fehlt der Nachweis, bleibt die Anlage sichtbar gesperrt. Lesender Abgleich bleibt möglich;
  die Blockademeldung wird pro Version und Prozess nur einmal ausgegeben.
- Fehlende alte Freigabemetadaten bleiben auch bei unterbrochener Schema-Migration ausdrücklich
  ungeprüft; ein erneuter Start darf daraus keine Telegram-Freigabe ableiten.
- Linux-Abnahme: Der Überblick erkennt extern hinzugefügte oder beschädigte Akten auch
  bei unverändertem Verzeichniszeitstempel; er prüft zusätzlich Dateinamen, Größe und
  Änderungszeit. Nicht sicher serialisierbare Mailkopfzeilen werden vor jedem IMAP-Aufruf
  als Eingabefehler abgewiesen. Deterministische Regressionen ergänzen den Property-Test.
- Regressionen für fehlende, beschädigte und schemawidrige Vorschlags-, Mail-, Ledger-,
  Inbox- und Merge-Akten nach hartem Abbruch und zwei Neustarts. Isolierte Akten bleiben
  sperrend; neue Merge-Revisionen behalten einen Journalverweis und dokumentieren, ob die
  Quelle bereits gespeichert war. Kein stilles Wiederanlegen fehlender Quellen oder Übergehen
  isolierter Journale. Optionale Absenderfilter bleiben rekonstruierbar.
- KI-Revisionsnachfolger dürfen die neuen anwendungseigenen Sitzungsbindungen und
  Journalverweise nicht verändern; zwei Regressionstests sichern diese Grenze ab.
- Eine gültig formatierte Vorschlagsakte unter falschem Dateinamen gilt als beschädigter
  Bestand. Neustarts rekonstruieren daraus keine fehlende maßgebliche Akte und führen nichts aus.
- Abschluss der restlichen 3.6-Implementierung im Arbeitsstand; Patch-Zuordnungen
  3.6.17–3.6.38 dokumentieren die einzelnen Planschritte, keine veröffentlichten Zwischenreleases.

## 3.6.37 – Merge-Abbruch nach beiden Revisionen (Schritt 7.7)

- A7 beendet den Prozess nach der Aliasakte und vor dem Journalabschluss; zwei Neustarts
  vervollständigen das Journal idempotent und erhalten manuell geschützte Werte und Quellen.

## 3.6.36 – Merge-Abbruch vor der Aliasakte (Schritt 7.6)

- A6 prüft harte Beendigung nach der kanonischen Revision, Wiederherstellung der Aliasakte
  sowie Konflikte bei inzwischen geänderter oder fehlender maßgeblicher Akte.

## 3.6.35 – Merge-Abbruch nach dem Journal (Schritt 7.5)

- A5 prüft harte Beendigung direkt nach dem vorbereiteten Merge-Journal; Wiederherstellung
  und zweiter Neustart bewahren beide Quellen und geschützte manuelle Angaben.

## 3.6.34 – Ergebnis vor Ledger-Abschluss (Schritt 7.4)

- A4 beendet den Prozess nach dem maßgeblichen Ergebnis und vor Projektion/Ledger.
  Die lokale Buchführung wird ohne zweiten externen Schreibaufruf repariert.

## 3.6.33 – Antwort vor Ergebnisspeicherung (Schritt 7.3)

- A3 beendet den Prozess vor dem Speichern der erfolgreichen Antwort. Vier Abgleichmodi
  prüfen die sichere Wiederaufnahme ohne erneute Anlage.

## 3.6.32 – Übernommene Anlage ohne Antwort (Schritt 7.2)

- A2 hält die Antwort nach dauerhafter Provider-Übernahme zurück und beendet den Prozess
  hart. Treffer, fehlender Treffer, temporärer Fehler und ungültige Antwort führen zu keiner Doppelanlage.

## 3.6.31 – Gespeicherte Freigabe vor Provider-Aufruf (Schritt 7.1)

- A1 prüft erstmals beginnende Schreibaufträge nach hartem Abbruch, unabhängigen Providerzustand,
  zwei frische Neustarts und weiterhin gültige Autorisierung.

## 3.6.30 – Sichtbare Konflikte in zwei Browserkontexten (Schritt 6.8)

- Zwei unabhängig gekoppelte Browser bearbeiten dieselbe Version. Beide Reihenfolgen prüfen,
  dass die erste Speicherung erhalten bleibt und die zweite sichtbar als Konflikt abgewiesen wird.

## 3.6.29 – Wiederholungen während und nach Ausführung (Schritt 6.7)

- Identische Web-Anfragen liefern trotz inzwischen entschiedenem Vorschlag denselben
  Inbox-Eintrag und sein Ergebnis. Regressionstest für Wiederholung während des Provider-Aufrufs.

## 3.6.28 – Widerruf und Ablauf vor Ausführung (Schritt 6.6)

- Neue Web-Freigaben speichern `confirmed_web_actor`. Sitzung und aktuelle Akte werden nach
  Provider-Vorbereitung und nach Neustarts erneut geprüft. Regressionstests für Widerruf und Ablauf.

## 3.6.27 – Merge gegen Bestätigen (Schritt 6.5)

- Deterministische Tests beider Reihenfolgen prüfen kanonische Version, Aliasakte, Journal,
  Inbox und höchstens eine externe Anlage.

## 3.6.26 – Verwerfen gegen Bestätigen (Schritt 6.4)

- Beide Reihenfolgen prüfen, dass nur eine Entscheidung gewinnt und keine verworfene Version ausgeführt wird.

## 3.6.25 – Bearbeiten gegen Bestätigen (Schritt 6.3)

- Entscheidungen und Bearbeitungen vergleichen vor dem Speichern atomar die aktuelle Akte.
  Regressionstests verhindern, dass eine langsame Vorprüfung eine neuere manuelle Revision überschreibt.

## 3.6.24 – Bestätigen aus zwei Websitzungen (Schritt 6.2)

- Beide Reihenfolgen mit verschiedenen Sitzungsschlüsseln prüfen fachlichen Dublettenschutz,
  persistierte Ergebnisse und eine einzige externe Anlage.

## 3.6.23 – Bestätigen aus Web und Telegram (Schritt 6.1)

- Reale Web- und Telegram-Einstiegspunkte mit gesteuerten Haltepunkten, beiden Reihenfolgen
  und unabhängiger Providerhistorie. CSRF-Matrix für P1–P7 ergänzt.

## 3.6.22 – Unterprozess-Harness (Schritt 1.5)

- Spawn-Prozesse mit echter Betriebssperre, Pipe-Checkpoints, harter Beendigung und begrenztem
  Aufräumen. Coverage wird vor dem Kill gespeichert; ein eigener Test prüft Zeilen und Branch-Arcs.

## 3.6.21 – Persistenter synthetischer Provider (Schritt 1.4)

- Prozessunabhängige JSON-Ablage für Einträge und Aufrufhistorie; Antwort nach Übernahme
  zurückhalten und alle vier Abgleichmodi deterministisch einstellen.

## 3.6.20 – Wiederverwendbare Testbarrieren (Schritt 1.3)

- Event-Haltepunkte mit festen Zeitgrenzen und Aufräumen auch bei fehlgeschlagenen Assertions;
  keine zeitabhängige Synchronisation mit `sleep()`.

## 3.6.19 – Zustandsregeln Schreiben, Ledger und Merge (Schritt 1.2)

- Verbindliche Persistenzgrenzen, Schreibunsicherheit und beide Konfliktreihenfolgen in
  `docs/Zustandsregeln-3.6.md` spezifiziert und mit der Projektspezifikation verknüpft.

## 3.6.18 – Zustandsregeln Review und Inbox (Schritt 1.1)

- Annahme, Ausführungsbeginn, fachlicher Commit, Wiederholung und Neustartabgleich verbindlich dokumentiert.

## 3.6.17 – Protokollierter Antwortzeitnachweis (Schritt 0.6)

- `command_finished` enthält `latency_ms` und `execution_ms`. Der gleichzeitige Betrieb von
  Mailabruf und Bedien-Thread prüft die JSONL-Ereignisse; synthetischer Windows-Messlauf:
  125,102 ms bis Abschluss, während die Analyse weiterhin angehalten war.

## 3.6.16 – Paket `mailhelp.runtime`, Bündelung abgeschlossen (Planung 3.6, Schritt 0.10f)

- Betrieb, Lebenszyklus, Einrichtung, Diagnose, Wartung und Zugangsdaten liegen jetzt im
  Paket `mailhelp.runtime` (`application`, `composition`, `service_coordinator`,
  `operator_thread`, `lifecycle`, `retention`, `metrics`, `diagnostics`, `setup`,
  `setup_runtime`, `standalone`, `experience`, `local_pairing`, `credentials`, `env_file`,
  `yaml_edit`, `google_login`). Damit ist die Bündelung der Wurzelmodule abgeschlossen; im
  Wurzelpaket bleiben `cli`, `models`, `configuration`, `state_names`, `storage`, `logging`,
  `paths`, `formatting`, `german_dates` und `temporal_answers`. Keine Verhaltensänderung;
  der Befehl `mailhelp` und der Neustart nutzen weiterhin `mailhelp.cli`.

## 3.6.15 – Paket `mailhelp.notifications` (Planung 3.6, Schritt 0.10e)

- Benachrichtigungen, Web-Push, Tagesüberblick und Antwortentwürfe liegen jetzt im Paket
  `mailhelp.notifications` (`notifications`, `notification_config`, `notification_context`,
  `notification_runtime`, `webpush`, `briefing`, `drafts`). Importe, Testpfade und
  Dokumentationsverweise sind angepasst; keine Verhaltensänderung.

## 3.6.14 – Paket `mailhelp.llm` (Planung 3.6, Schritt 0.10d)

- Sprachmodell-Clients, Entscheidungsprompts, Lernmodus, Bewertung und
  Konfigurations-Fingerprints liegen jetzt im Paket `mailhelp.llm` (`adapter`, `openrouter`,
  `ollama`, `decisions`, `laya`, `learning`, `evaluation`, `decision_test`, `fingerprints`).
  Der Befehl `mailhelp-evaluate` zeigt auf `mailhelp.llm.evaluation:main`. Importe, Testpfade
  und Dokumentationsverweise sind angepasst; keine Verhaltensänderung.
- Die mitgelieferten Prompt-Vorlagen (`defaults/decisions_prompts.yaml`,
  `defaults/laya_prompts.yaml`) werden vom neuen Ort aus weiterhin im Wurzelpaket gefunden.

## 3.6.13 – Paket `mailhelp.proposals` (Planung 3.6, Schritt 0.10c)

- Vorschläge, Abgleich und Ziele liegen jetzt im Paket `mailhelp.proposals`
  (`proposal_builder`, `proposal_matching`, `proposal_merge`, `proposal_reconciliation`,
  `action_normalization`, `event_defaults`, `precheck`, `profile_binding`, `profile_usage`,
  `target_profiles`, `integrations`). Importe, Testpfade und Dokumentationsverweise sind
  angepasst; keine Verhaltensänderung.

## 3.6.12 – Paket `mailhelp.processing` (Planung 3.6, Schritt 0.10b)

- Die Verarbeitung einer Mail liegt jetzt im Paket `mailhelp.processing` (`orchestrator`,
  `mail_pipeline`, `mail_duplicates`, `mail_questions`, `mail_recheck`, `analysis`,
  `attachment_extractor`, `attachments`, `calendar_parser`, `vision`). Importe, Testpfade und
  Dokumentationsverweise sind angepasst; keine Verhaltensänderung.

## 3.6.11 – Paket `mailhelp.mailbox` (Planung 3.6, Schritt 0.10a)

- Abruf, Postfächer, IServ und die Aktivierung im Betrieb liegen jetzt im Paket
  `mailhelp.mailbox` (`imap`, `mime`, `mailbox_run`, `mailbox_settings`, `mailbox_activation`,
  `mailbox_runtime`, `mailbox_briefing`, `connection_activation`, `connection_runtime`, `iserv`,
  `iserv_activation`, `iserv_runtime`, `sender_filter`). Alle Importe, Testpfade und
  Dokumentationsverweise sind angepasst; keine Verhaltensänderung, Zustandsnamen unverändert.

## 3.6.10 – Zielstruktur der Pakete festgelegt (Planung 3.6, Schritt 0.9)

- `docs/archiv/Paketstruktur.md` ordnet alle 78 Module des Wurzelpakets sechs Zielpaketen
  (`mailbox`, `processing`, `proposals`, `llm`, `notifications`, `runtime`) oder dem
  Wurzelpaket zu und legt die Regeln für den Umzug fest: keine Verhaltensänderung, keine
  dauerhaften Alias-Module, `mailhelp.cli` und `mailhelp.models` bleiben. Der Umzug folgt in
  den Schritten 0.10a–0.10f. Keine Verhaltensänderung.

## 3.6.9 – Strikte Typprüfung für die gesamte Weboberfläche (Planung 3.6, Schritt 0.8c)

- `pyproject.toml` stellt `mailhelp.web.*` vollständig unter die strikte mypy-Prüfung.
  Zuletzt wurden Tätigkeitsberichte, Benachrichtigungen und Antwortentwürfe, Absenderfilter,
  Vorschlagsabgleich, Übersicht und `site.py` annotiert; `MailhelpSite` und `ArchiveSite`
  nehmen Konfigurationsdienst, Metriken, Lebenszyklus und Modellübersicht typisiert entgegen.
  Damit ist der in Planung 3.3 offene Punkt erledigt. Keine Verhaltensänderung.

## 3.6.8 – Strikte Typprüfung für Einrichtung, Postfächer und IServ (Planung 3.6, Schritt 0.8b)

- `setup_site`, `mailbox_site`, `mailbox_add_site` und `iserv_site` stehen unter der strikten
  mypy-Prüfung; dazu wurden die lokale Kopplung (`issue`), die Zielprofilauswahl (`choices`)
  und die Verbindungsaktivierung (`ConnectionActivation`) annotiert. Keine Verhaltensänderung.

## 3.6.7 – Strikte Typprüfung weiterer Web-Module (Planung 3.6, Schritt 0.8a)

- Aktionen, Archiv, Verlauf, Vorschlagsbearbeitung, Beenden/Neustart, Zugangsdaten,
  Kontenstatus und Einstellungsseiten stehen unter der strikten mypy-Prüfung.
- Schritt 0.8 wurde wegen 262 Befunden in 0.8a–0.8c geteilt.
- Fehlerbehebung: Das Speichern eines Themas ohne Konfigurationsdienst endete über einen
  abgefangenen `AttributeError` mit 422; es meldet jetzt wie die Themenseite 503
  „Themenverwaltung nicht verfügbar“.

## 3.6.6 – Strikte Typprüfung der Web-Seiten (Planung 3.6, Schritt 0.7)

- `mailhelp.web.pages`, `forms` und alle `*_pages`-Module stehen unter der strikten
  mypy-Prüfung (vollständige Annotationen, parametrisierte Containertypen, keine
  untypisierten Aufrufe). Dafür wurden 32 Typangaben ergänzt; keine Verhaltensänderung.

## 3.6.5 – Nachweis der Entkopplung (Planung 3.6, Schritt 0.6, Tests)

- Neue Tests belegen ohne `sleep()`: Eine im Browser bestätigte Aktion wird ausgeführt und
  genau einmal angelegt, während der Hauptthread mitten in einer Mailanalyse festgehalten
  wird; eine währenddessen gespeicherte Themenänderung wirkt erst beim nächsten Zyklus.
  Die Messung der Antwortzeiten im laufenden Betrieb steht noch aus.

## 3.6.4 – Web-Aktionen warten nicht mehr auf den Mailabruf (Planung 3.6, Schritt 0.5)

- Telegram-Eingaben und Web-Aktionen verarbeitet ein eigener Bedien-Thread sofort bei
  Eingang. Bisher liefen sie erst nach dem kompletten Abrufstapel mit allen KI-Analysen
  (bis zu 25 Mails); der Hauptthread verarbeitet jetzt nur noch Mails.
- Der Telegram-Dialog ist durch eine Sperre serialisiert. Geänderte Live-Einstellungen
  und Themen übernimmt der Hauptthread am Beginn seines nächsten Zyklus, nie während einer
  Mailverarbeitung. Bei einer offenen Relevanzfrage wartet die Mailverarbeitung auf die
  Entscheidung des Bedien-Threads.
- Details und Prüfliste der Schreibpfade: `docs/Entkopplung-Web-und-Abruf.md`.

## 3.6.3 – Analyse zur Entkopplung von Bedienung und Mailabruf (Planung 3.6, Schritt 0.4)

- `docs/Entkopplung-Web-und-Abruf.md` beschreibt, wo Web-Befehle heute auf den Mailabruf
  warten, welche Ressourcen Hauptthread und künftiger Bedien-Thread teilen, welche Sperren
  in welcher Reihenfolge nötig sind und wie Schritt 0.5 umgesetzt und in 0.6 nachgewiesen
  wird. Keine Verhaltensänderung.

## 3.6.2 – „Erneut prüfen“ in der Weboberfläche (Planung 3.6, Schritt 0.3)

- Als irrelevant aussortierte Mails zeigen im Maildetail und in der Archivliste die
  Schaltfläche „Erneut prüfen“. Die Mail wird dann beim nächsten Abruf mit den aktuellen
  Themen neu analysiert, etwa nachdem ein passendes Thema angelegt wurde.
- Die Aktion prüft Sitzung, CSRF-Token, Idempotenzschlüssel und die angezeigte
  Analyserunde (neues Feld `analysis_round` im Mailzustand, ältere Zustände bleiben gültig)
  vor dem Einreihen und erneut bei der Ausführung. Der Verlauf verzeichnet jede
  Neuprüfung; ein durch Neustart unterbrochener Befehl wird anhand der Analyserunde
  abgeglichen und nie doppelt ausgeführt.

## 3.6.1 – Erneute Prüfung aussortierter Mails: Grundlage (Planung 3.6, Schritt 0.2)

- Eine als irrelevant abgeschlossene Mail kann bewusst erneut geprüft werden. Ihr Zustand
  wird dauerhaft auf eine unverarbeitete Mail der aktuellen Konfiguration zurückgesetzt;
  die reguläre Wiederaufnahme holt sie erneut vom Server und analysiert sie vollständig,
  auch wenn die Aufbewahrung Inhalt und Relevanzergebnis bereits entfernt hat.
  Wiederholte Anforderungen sind wirkungslos. Die Bedienung in der Weboberfläche folgt
  in Schritt 0.3.

## 3.6.0 – Klare Meldung bei fehlender Konfiguration (Planung 3.6, Schritt 0.1)

- Fehlerbehebung: Ohne `config.yaml` brach Mailhelp mit `FileNotFoundError` und Traceback
  ab. Fehlt `config.yaml` oder `prompts.yaml`, nennt Mailhelp jetzt die Datei, verweist auf
  `config.example.yaml` und `--config-directory` und endet mit Exitcode 2. Ein
  Regressionstest deckt das ab.

## 3.5.10 – Planung in 3.6, 3.7 und 4.0 aufgeteilt

- Die Planung bis 4.0 ist in drei Teilpläne aufgeteilt: `docs/archiv/Planung-3.6.md`
  (Vorarbeiten, Testgrundlage, Parallelbedienung und Prozessabbrüche; 31 Schritte),
  `docs/archiv/Planung-3.7.md` (Ersteinrichtung und OAuth im Browser; 18 Schritte) und
  `docs/archiv/Planung-4.0.md` (Zielbild, Gesamtfahrplan, Lernmodus, Neuladen, Anbietermatrix und
  Release; 28 Schritte). Schrittnummern bleiben über alle Pläne eindeutig. Keine
  Verhaltensänderung.

## 3.5.9 – Planung 4.0 auf Stand gebracht

- `docs/archiv/Planung-4.0.md` beschreibt den Ausgangsstand 3.5.8 je Pfeiler, führt die seit 3.4
  vorhandene Zugangsdatenverwaltung als weitgehend umgesetzt und ersetzt die sechs Phasen
  durch 77 einzeln lieferbare Schritte (S ≤ 1 Tag, M ≤ 2 Tage) in neun Stufen, von den
  Vorarbeiten in 3.6.x bis zum Release. Offene Entscheidungen zum Schutz des Erststarts und
  zum Google-OAuth-Client sind markiert. Keine Verhaltensänderung.

## 3.5.8 – Keine falschen ausstehenden Änderungen

- Fehlerbehebung: Die Einstellungsübersicht zeigte zahlreiche „Änderungen ausstehend“
  (z. B. 8 bei Mailabruf, 15 bei KI und Auswertung), obwohl nichts geändert war. Gezählt
  wurden Einstellungen, die in `config.yaml` fehlen und deshalb mit ihrem Standardwert
  aktiv sind; die Detailseiten nannten sie „Gespeichert: nicht gesetzt · wirkt erst nach
  einem Neustart“. Verglichen wird jetzt mit den Werten, die der nächste Start anwenden
  würde. Eine ungültige `config.yaml` zeigt weiterhin ihre wörtlichen Werte. Ein
  Regressionstest deckt das ab.

## 3.5.7 – Neustart unter Windows

- Fehlerbehebung: „Mailhelp neu starten“ scheiterte unter Windows mit
  `SyntaxError: invalid syntax`, und Mailhelp blieb beendet. `os.execv` setzt unter
  Windows die Argumente ohne Anführungszeichen zusammen, sodass vom Startcode nur
  `from` ankam; zudem verlor der neue Prozess die Konsole. Unter Windows startet der
  ursprüngliche Prozess Mailhelp jetzt als Kindprozess neu und bleibt im Terminal;
  Linux/Docker ersetzt den Prozess weiterhin mit `os.execv`. Ein Regressionstest deckt
  das ab.

## 3.5.6 – Ordnerliste der Postfächer

- Beim ersten Abruf nach jedem Start ruft Mailhelp die Ordnerliste jedes Postfachs ab und
  speichert sie in `mailbox-folders.json`: Name, Rolle (z. B. Spam-Ordner `junk`),
  Flags, ob der Ordner abgerufen wird, und konfigurierte, auf dem Server fehlende Ordner.
  Das Log meldet `folders_listed` je Postfach. Ein Fehlschlag wird einmal als
  `folder_list_failed` gemeldet und beim nächsten Abruf wiederholt; der Mailabruf läuft
  unabhängig davon weiter.

## 3.5.5 – Schnellere Weboberfläche

- Fehlerbehebung: Die Aufbewahrungsbereinigung schrieb bei jedem Abrufzyklus alle bereits
  entfernten Analysen neu (rund 580 Dateien mit `fsync`). Sie blockierte den
  Verarbeitungs-Thread mehrere Sekunden und machte den Archivindex jedes Mal ungültig.
  Bereits entfernte Inhalte werden nicht mehr geschrieben; ein Regressionstest deckt das ab.
- Neue Einstellung `retention.cleanup_interval_minutes` (Standard 60, 0 = jeder Zyklus):
  Die Bereinigung läuft beim Start und danach in diesem Abstand. Web-Aktionen warten
  dadurch nicht mehr bei jedem Zyklus mehrere Sekunden.
- Die Übersicht offener Entscheidungen wird zwischengespeichert und nur nach einer
  Zustandsänderung, Einstellungsübernahme, Änderung des Datenverzeichnisses oder nach
  höchstens 60 Sekunden neu aufgebaut (gemessen: 2 ms statt 0,3–2 s).
- Die Vorschlagsseite liest den Verlauf nur der eigenen Mail statt den gesamten Archivindex
  (gemessen: ca. 10 ms statt bis zu 3 s). Der Archivindex normalisiert Texte schneller.
- Ohne gewählten Anhangsfilter liest die Übersicht die Mails der Karten nicht mehr einzeln.

## 3.5.4 – Dublettenprüfung in der Weboberfläche wiederholen

- Fehlerbehebung: War die Dublettenprüfung eines Vorschlags fehlgeschlagen (z. B. wegen
  einer abgelaufenen Google-Anmeldung), bot die Weboberfläche nur Antworten und Verwerfen an;
  die Neuprüfung war allein unter „Vorschlagsabgleich“ erreichbar. Vorschlagskarte und
  Detailseite zeigen jetzt „Dublettenprüfung wiederholen“. Eine erfolgreiche Prüfung erzeugt
  eine neue, separat zu bestätigende Version; ein Regressionstest deckt den Ablauf ab.

## 3.5.3 – Lernbestand manueller Entscheidungen

- Jede manuelle Entscheidung aus Web oder Telegram (Bestätigen, Verwerfen, Klären,
  Antworten, Bearbeiten, Zusammenführen, Relevanz – auch als Telegram-Freitext) wird als
  ein Datensatz in `data/<Betriebsart>/learning/decisions.jsonl` abgelegt: Mailkopf und
  -inhalt, KI-Ergebnisse mit Aufruf-IDs, erster und entschiedener Vorschlag mit
  Feldänderungen, aktuelles Ergebnis sowie Entscheidung, Quelle und Antworttext.
  Wiederholte oder nach einem Neustart abgeglichene Entscheidungen erscheinen nur einmal.
- Neue Einstellung `retention.decision_learning_days` (Standard `unlimited`; Zahl in Tagen
  oder `disabled`). `learning.decision_llm_content: true` übernimmt zusätzlich vollständige
  KI-Anfragen und -Antworten aus dem KI-Protokoll (Standard `false`).
- Ein Fehler beim Aufzeichnen hält die Entscheidung nicht auf. Die neuen Einstellungen
  ändern den Konfigurationsfingerabdruck nicht; laufende Vorgänge werden nicht neu analysiert.
- Spezifikation, Datenschutzhinweise, README und Beispielkonfiguration aktualisiert.

## 3.5.2 – Weboberfläche mit zusammengeführten Vorschlägen

- Fehlerbehebung: Sobald ein zusammengeführter Vorschlag (Status `merged`) unter „Zuletzt
  erledigt“ stand, endete der Aufruf der Weboberfläche mit „Interner Fehler.“ (HTTP 500,
  `request_failed` / `KeyError`). Für diesen Status fehlte die Badge-Zuordnung. Er wird jetzt
  als „Zusammengeführt“ angezeigt; ein Regressionstest deckt Übersicht und Vorschlagskarte ab.
- `request_failed` der Weboberfläche protokolliert zusätzlich den Pfad (ohne Query-String).

## 3.5.1 – Betriebsproblem-Benachrichtigungen bei fehlgeschlagenen Mails

- Fehlerbehebung: Sobald eine Mail mit einem Verarbeitungsfehler endete (z. B. abgelehnter
  OpenRouter-Schlüssel), brach jeder Benachrichtigungsdurchlauf mit
  `notifications_failed` / `ValidationError` ab. Die Zustellreferenz wurde aus den deutschen
  Anzeigetexten („Zusammenfassung:Dienst lehnt dauerhaft ab“) gebildet und verletzte das
  Referenzformat. Dadurch blieben Betriebsproblem-Meldungen, Dienstfehler und der
  Tagesüberblick aus. Die Referenz verwendet jetzt Verarbeitungsschritt und Fehlercode
  (`<mail_id>:summary:permanent_adapter_error`); ein Regressionstest deckt den Fall ab.

## 3.5.0 – Einstellungsbereiche und Postfächer im Betrieb aktivieren

- Einstellungen zeigen eine Kachelübersicht mit Kontenzahlen, thematischen Bereichen,
  Suchfunktion und Hinweisen auf gespeicherte, noch nicht aktive Änderungen.
  Zugangsdaten, KI-Modelle und Push-Steuerung stehen im jeweiligen Bereich.
- Neue IMAP-Postfächer in einem Formular prüfen und aktivieren: Server, Verbindungsart,
  Anmeldung, Quell- und Entwurfsordner sowie Startgrenze. Erst nach erfolgreicher lesender
  Prüfung werden Konfiguration und Zugangsdaten gespeichert. Der Abruf beginnt im nächsten
  sicheren Mailzyklus ohne Neustart; bestehende Reader und ihre Fortschritte bleiben erhalten.
- Sitzungen werden vor Ausführung und Schreiben erneut geprüft; CSRF, Entwurfs- und
  Dateiversionen sowie Idempotenz sichern den Ablauf. Unterbrochene Schreibvorgänge erfordern
  die Prüfung des gespeicherten Stands. Andere Entwürfe bleiben erhalten.
- Doppelte Konten werden auch bei deaktivierten Postfächern zurückgewiesen.
  Fehler zeigen sichere Meldungen, erhalten die übrigen Eingaben und leeren das Passwortfeld.
- Anleitung, Konfigurationsbeispiel und Paketinhalt aktualisiert:
  [Planung 3.5](docs/archiv/Planung-3.5.md), [Betriebsanleitung 3.5](docs/archiv/Release-3.5.md).

## 3.4.7 – IServ gemeinsam prüfen und aktivieren

- Auf der IServ-Seite Schuladresse, Startgrenze, Postfach und Zugangsdaten gemeinsam
  eingeben und mit „Verbindung prüfen und Konto aktivieren“ übernehmen. Bereits hinterlegte
  Zugangsdaten können verwendet werden. Fehler bleiben direkt auf der Seite sichtbar.
- Nach erfolgreicher Prüfung wird nur das ausgewählte Konto aktiviert; andere Entwürfe
  bleiben erhalten. Neue Adapter werden im nächsten sicheren Mailzyklus geladen und alte
  Verbindungen geschlossen. Kein manueller Neustart und keine separate Diagnose nötig.
- Aktivierung prüft Sitzung, CSRF, Entwurfs- und Dateiversionen sowie Idempotenz; Zugangsdaten
  bleiben außerhalb von Konfiguration und Journal. Kalender- und Aufgabenfreigaben bleiben separat.

## Noch nicht veröffentlicht – Neustart über die Weboberfläche

- Neben „Mailhelp beenden“ steht „Mailhelp neu starten“ mit eigener Bestätigungsseite.
  Sitzung, CSRF, aktuelle Prozesskennung und aktionsgebundener Idempotenzschlüssel werden geprüft;
  die Sitzung wird nach Auslieferung der Antwort nochmals geprüft.
- Nach kontrolliertem Stopp und Freigabe aller Ressourcen ersetzt sich Mailhelp durch
  denselben Python-Interpreter mit denselben Startoptionen. Code, Konfiguration und
  Zugangsdaten werden unter Windows und Docker neu geladen; offene Vorgänge bleiben erhalten.
- Doppelte Anforderungen lösen keinen zweiten Stopp oder Neustart aus. Veraltete
  Rückrufe können keine zwischenzeitlich neu erteilte Anforderung ausführen.

## Noch nicht veröffentlicht – Große Anhänge manuell prüfen

- Textextraktion und OCR sind standardmäßig auf 5.000.000 Bytes je Anhang begrenzt.
  `limits.max_attachment_bytes` ist unabhängig von der Textgröße der Nachricht.
- Nachrichten mit größeren Anhängen erhalten zuverlässig einen lokalen Vorschlag
  „Nachricht manuell prüfen“, unabhängig von Relevanz und KI-Verfügbarkeit. Wiederholungen
  und Neustarts erzeugen keine weiteren Einträge; externe Aufgaben bleiben bestätigungspflichtig.
- IServ lädt größere Anhänge nur bis zur Erkennung der Überschreitung und verarbeitet
  anschließend die übrigen Elternbriefe weiter. Große Anhänge unterbrechen den Abruf nicht mehr.

## 3.4.6 – Interaktive Diagramme in der Auswertung

- Ein Klick auf ein Diagramm oder „Vergrößern“ öffnet die große Dialogansicht. Auf kleinen
  Bildschirmen lässt sich das vergrößerte Diagramm innerhalb des Dialogs horizontal verschieben.
- Balkendetails erscheinen sofort beim Darüberfahren, bei Tastaturfokus oder beim Antippen:
  Zeitraum bzw. Kategorie, Datenreihe und formatierter Wert mit Einheit.
- Escape und „Schließen“ schließen den Dialog und geben den Fokus zurück. Tabellen und
  SVG-Beschreibungen bleiben ohne JavaScript nutzbar; Inhalte werden nur als Text übernommen.
- Python- und Browserfälle prüfen Daten-Escaping, beide Balkenarten, Maus, Tastatur, Touch,
  Fokuswiederherstellung, eindeutige SVG-IDs, helle/dunkle Ansicht und den Betrieb ohne Skripte.

## 3.4.5 – Diagrammfarben und Stylesheet-Cache der Weboberfläche

- Fehler behoben: In der Auswertung hatten die Balken für erfolgreiche und fehlgeschlagene
  Aufrufe dieselbe schwarze Farbe, die Diagramme erschienen ohne Formatierung. Ursache war der
  Service Worker: Sein Cache-Name blieb seit 3.3.2 gleich, daher lieferte er nach Updates weiter
  das alte Stylesheet ohne Diagrammregeln. Der Cache-Name enthält jetzt einen Hash der
  zwischengespeicherten Dateien und erneuert sich mit jeder Änderung.
- Diagrammbalken, Legende und Achsen tragen zusätzlich eigene Farben und Schriftgröße als
  Rückfall; das Design (hell und dunkel) hat weiterhin Vorrang.
- Regressionstests für Cache-Erneuerung und Balkenfarben; der PWA-Browsertest prüft den
  versionierten Cache-Namen.

## 3.4.4 – Gemeinsamer Stand von Kontenstatus und IServ-Korrekturen

- Die vollständige Kontenübersicht der Statusseite mit den IServ- und Dokumentationsänderungen
  aus beta zusammengeführt. Beide Regressionstestgruppen bleiben erhalten.
- Eine gemeinsame Datumsumwandlung unterstützt `TT.MM.JJJJ [HH:MM]`, `JJJJ-MM-TT` und
  ISO-8601-Zeitpunkte mit Offset. Kopierte IServ-Links und Schuladressen ohne Schema werden
  normalisiert; ungültige Eingaben zeigen weiterhin eine verständliche Ursache im Formular.
- Versionskonflikte werden vor dem erneuten Rendern eines veralteten Entwurfs abgefangen:
  Eine inzwischen geänderte Konfiguration führt zu HTTP 409 und lässt Dateien sowie Entwurf
  unverändert. Ein Regressionstest reproduziert den zuvor erneut ausgelösten Fehler.

## 3.4.3 – Vollständige Kontenübersicht auf der Statusseite

- Die Statusseite zeigt alle konfigurierten IMAP- und IServ-Konten, Kalender und Aufgaben
  je Zielprofil sowie Telegram auch vor dem ersten erfolgreichen Kontakt an.
- Erfolg und Fehler werden je Konto getrennt erfasst; deaktivierte Konten, ungenutzte
  Zielprofile und übernommene Änderungen mit ausstehendem Neustart sind gekennzeichnet.
  Unbestätigte Entwürfe bleiben ausgeschlossen. Der Seitenaufruf prüft keine externen Dienste.
- Konten- und Statuswechsel aktualisieren die Seite, wiederholte erfolgreiche Abrufe allein
  lösen keinen ständigen Neuaufbau aus. Regressionstests prüfen Isolation, Wiederholung,
  Neustart, Fehlerbehebung, HTML-Escaping und die Ansicht in drei Browsergrößen.

## 3.4.3 – beta: Zusammenführung von beta 3.4.2 mit main 3.4.1

- Die Dokumentationsergänzung (beta 3.4.1) und die Korrektur beim Anlegen von IServ-Konten
  (beta 3.4.2) mit den lokalen Web-Korrekturen von main 3.4.1 zusammengeführt: Rückgängig-Sperre
  der Auswahl, Bereich „Zugangsdaten“ in den Einstellungen und die gemeinsame Speicherroute, die
  beide Zugangsdatenformulare unterstützt.
- Die Versionsnummer 3.4.1 wurde auf beiden Zweigen unabhängig vergeben; die beiden Abschnitte
  sind unten als „beta“ und „main“ gekennzeichnet.

## 3.4.2 – main: Datumsangaben für IServ-Konten im Web

- Fehler beim Anlegen und Ändern eines IServ-Kontos mit einer Startgrenze wie
  `01.09.2026` behoben: Das Webformular akzeptiert `TT.MM.JJJJ` und `JJJJ-MM-TT`
  und speichert den Tagesbeginn mit dem Offset der konfigurierten Zeitzone.
  ISO-8601-Zeitpunkte mit explizitem Offset und die leere Postfach-Vererbung bleiben gültig.
- Feldbeschriftung und Hilfe erklären die Eingaben. Regressionstests prüfen Datumsformate,
  Sommer-/Winterzeit, andere Zeitzonen, ungültige Daten, Neustart, Wiederholung,
  Sitzung, CSRF, Version und ausdrückliche Übernahme; der Browsertest füllt die Startgrenze aus.

## 3.4.2 – beta: IServ-Konto anlegen mit kopiertem Link und deutschem Datum

- Fehler behoben: Das Anlegen eines IServ-Kontos scheiterte mit „Entwurf nicht gespeichert;
  Angaben, Version und Sitzung prüfen.“, wenn die Adresse als kopierter IServ-Link (mit Pfad),
  ohne `https://` oder die Startgrenze als `01.10.2026` eingegeben wurde. Die Adresse wird jetzt
  auf die Schuladresse gekürzt, die Startgrenze nimmt `TT.MM.JJJJ [HH:MM]` in der konfigurierten
  Zeitzone an. `http://` und Adressen mit Zugangsdaten bleiben abgelehnt.
- Ungültige Eingaben zeigt die Seite jetzt mit ihrer Ursache an (z. B. „IServ-Adresse: …“ oder
  „Startgrenze: …“) statt der allgemeinen Meldung.
- Regressionstests einschließlich eines Browsertests für Desktop, Telefon und schmale Ansicht.

## 3.4.1 – beta: Dokumentation für IServ, Zugangsdaten und Einstellungen vervollständigt

- Neue [Release-Anleitung 3.4](docs/archiv/Release-3.4.md) mit Einrichtung der IServ-Elternbriefe über
  die Weboberfläche und über Dateien, der Zugangsdatenseite, den neuen Einstellungen und den
  Änderungen seit 3.3.2; im Quellarchiv enthalten und in der README verlinkt.
- Einrichtungsanleitung um einen Abschnitt zu IServ-Elternbriefen und die Zugangsdaten im Web
  ergänzt; Web-Einstellungen beschreiben die Seiten IServ-Konten und Zugangsdaten.
- Hilfetext zum Kalenderdienst nennt die Zugangsdatenseite; Planung 4.0 vermerkt die vorgezogene
  Zugangsdatenverwaltung.
- Projektwebsite: IServ-Elternbriefe, Zugangsdaten im Web und weitere Einstellungen auf Start-,
  Einrichtungs-, Konfigurations- und Datenschutzseite.

## 3.4.1 – main: Zusammenführung der lokalen Änderungen mit 3.4.0

- Lokale Korrekturen und den Stand 3.4.0 zusammengeführt; IServ-Elternbriefe,
  Web-Einstellungen und Auswertungsdiagramme bleiben erhalten.
- Die gemeinsame Speicherroute für Zugangsdaten ist eindeutig registriert und
  unterstützt beide Formulararten samt ihrer Bestätigungs- und Versionsprüfungen.
  Die vollständige Kontenübersicht für IServ und neue Konten ist im Bereich verlinkt.
- Prüfung unter WSL: 2532 Python-Tests mit 100 % Zeilen- und Branch-Abdeckung,
  180 Browsertests mit 100 % JavaScript-Blockabdeckung, Ruff und Mypy ohne Befund
  sowie Paketbau und zwei Smoke-Tests des installierten Wheels.

- Eigener Bereich „Zugangsdaten“ in den Einstellungen mit direkter Bearbeitung
  für Postfächer, OpenRouter, Telegram und die eingerichteten Zielprofile.
  Bestehende Werte bleiben verborgen; ein neuer Wert ersetzt nur den gewählten
  Schlüssel in `.env`. Prozessvariablen behalten Vorrang, Änderungen wirken nach Neustart.
- Sitzungs- und CSRF-Prüfung, Versionsabgleich und wiederaufnehmbare,
  idempotente Speichervorgänge. Geheimnisse gelangen weder in die Befehlswarteschlange
  noch in HTML, Logs oder JSON-Belege. Tests verwenden ausschließlich synthetische Werte.

- Während der Rückgängig-Frist von Bestätigen und Verwerfen bleibt die Auswahl
  auch bei Mausklicks gesperrt. Das ursprüngliche Formular bleibt erhalten und
  wird genau einmal gesendet, statt dauerhaft „wird verworfen …“ anzuzeigen.
- Browser-Regressionstests prüfen Bestätigen, Verwerfen, die unveränderte
  Vorschlagszuordnung und die Freigabe der Auswahl nach Rückgängig, ohne dabei
  einen Befehl zu senden. Sie reproduzieren den Fehler vor der Korrektur.

## 3.4.0 – beta: Quellen, Zugangsdaten und Einstellungen im Web (Planung 3.4)

Abschluss von Planung 3.4 (Phasen 1–3 in 3.3.10–3.3.12):

- Postfächer und IServ-Konten lassen sich vollständig über die Weboberfläche anlegen,
  ändern, deaktivieren und entfernen – als geprüfter Entwurf mit Diagnose und ausdrücklicher
  Übernahme.
- Zugangsdaten werden unter Einstellungen → Zugangsdaten nur schreibend gepflegt; gespeicherte
  Werte erscheinen nie in der Oberfläche oder in Protokollen.
- Alle für den Betrieb relevanten Einstellungen sind im Web änderbar; ausgenommen bleiben nur
  Werte, deren Fehlbedienung den Zugang zur Weboberfläche oder die Datenablage gefährdet.
- Gesamtabnahme: 2478 Tests mit 100 % Abdeckung, 167 Browsertests, ruff und mypy ohne Befund.

## 3.3.12 – beta: Weitere Einstellungen in der Weboberfläche (Planung 3.4, Phase 3)

- Unter Einstellungen sind 29 weitere Werte änderbar, jeweils mit Hilfetext: Stapelgröße und
  Reihenfolge des Mailabrufs, Telegram-Benutzer, -Chat und Fragen nacheinander, Antwortentwürfe,
  Bildauswertung, Inhalte des Tagesüberblicks, Tätigkeitsberichte, parallele Aufrufe im
  Lernmodus, Aufbewahrung von Tätigkeitsberichten, Sitzungsdauer, Zugriff im eigenen Netzwerk
  sowie Schalter und Stufen der Protokollierung.
- Die Einrichtung bietet je Postfach die Startgrenze `historical_start` an.
- Bewusst weiterhin nur in `config.yaml`: Datenverzeichnis, Logpfade, Adresse, Port und
  zugelassene Hostnamen der Weboberfläche sowie die Parser-Sicherheitsgrenzen.

## 3.3.11 – beta: Zugangsdaten in der Weboberfläche (Planung 3.4, Phase 2)

- Neu: Einstellungen → Zugangsdaten (`/einstellungen/zugangsdaten`) listet alle Zugangsdaten,
  die die Konfiguration benötigt – je Postfach, je IServ-Konto, OpenRouter, Telegram und die
  Zielanbieter je Zielprofil – und erlaubt, sie einzutragen oder zu ersetzen.
- Nur schreibend: gespeicherte Werte werden nie angezeigt. Speichern braucht eine gültige,
  vor dem Schreiben erneut geprüfte Sitzung, CSRF-Schutz, Idempotenzschlüssel, ausdrückliche
  Bestätigung und den unveränderten Stand von `.env`; nur die betroffene Zeile wird ersetzt.
- Protokolle nennen nur den Namen; neue Werte werden sofort maskiert. `MAILHELP_WEB_SECRET`
  bleibt ausgenommen, weil eine Änderung alle Sitzungen beenden würde.

## 3.3.10 – beta: IServ-Konten in der Weboberfläche (Planung 3.4, Phase 1)

- Neu: Unter Einstellungen → IServ-Konten (`/einstellungen/iserv`) lassen sich IServ-Konten
  hinzufügen, ändern, aktivieren, deaktivieren und entfernen. Jede Änderung ist ein Entwurf,
  der geprüft und erst nach aktueller Diagnose und ausdrücklicher Übernahme in `config.yaml`
  geschrieben wird.
- Fehler behoben: Nach dem Übernehmen eines Einrichtungsentwurfs (etwa eines neuen Postfachs)
  blieb der Entwurf auf dem alten Dateistand stehen; die Postfachseite brach danach ab und
  weitere Änderungen waren blockiert. Übernommene Entwürfe werden jetzt geleert.
- Neue Planung 3.4: Quellen, Zugangsdaten und Einstellungen vollständig im Web.

## 3.3.9 – beta: Diagramme in der Auswertung

- Die Auswertungsseite zeigt für die gewählten Filter Diagramme: KI-Aufrufe je Tag
  (erfolgreich und fehlgeschlagen), gemeldete Cloudkosten je Tag, die Verteilung der
  Aufrufdauer, die summierte Dauer je Verarbeitungsschritt und die Kosten je Modell.
  Bei „Heute“ gilt die Einteilung je Stunde in der konfigurierten Zeitzone.
- Die Diagramme sind serverseitiges SVG ohne Skripte, passen sich hellem und dunklem
  Design an und bieten ihre Werte zusätzlich als aufklappbare Tabelle für Screenreader.

## 3.3.8 – beta: IServ in Einrichtung und Diagnose

- Fehler behoben: Die Zugangsdatenübersicht der Einrichtung nannte die IServ-Zugangsdaten
  nicht. Sie zeigt jetzt je aktivem IServ-Konto `ISERV_<id>_USERNAME/ISERV_<id>_PASSWORD`
  als vorhanden oder fehlend; neu in `.env` eingetragene Werte erscheinen ohne Neustart.
- Die Diagnose hat eine eigene IServ-Prüfung: Anmeldung und Öffnen der Briefübersicht,
  ohne Briefe zu lesen. Eine abgelehnte Anmeldung wird als Zugangsdatenproblem gemeldet.

## 3.3.7 – beta: IServ-Elternbriefe als Quelle

- Neu: Elternbriefe aus dem IServ-Elternbriefmodul werden wie Mails verarbeitet.
  Mailhelp meldet sich mit dem Elternkonto an der IServ-Weboberfläche an, liest neue
  Briefe samt Anhängen und behandelt sie immer als relevant, ohne Modellaufruf und
  ohne Absenderfilter. Zielprofil und Standards folgen dem angegebenen Postfach.
- Konfiguration unter `iserv.accounts`, Zugangsdaten als `ISERV_<id>_USERNAME` und
  `ISERV_<id>_PASSWORD`; der Abschnitt ändert den Analyse-Fingerprint nicht.
- Abruf nur innerhalb der HTTPS-Adresse der Schule, Größengrenzen wie bei Mails,
  keine URLs oder Zugangsdaten in Logs. Unvollständige Briefe werden nach Fehlern
  wiederaufgenommen; Statusseite, `--check-access` und Startprüfung kennen IServ.
- Für Elternbriefe gibt es keine Antwortentwürfe; Mailhelp verändert in IServ nichts.
  Zwei-Faktor-Anmeldung und mehrseitige Übersichten werden noch nicht unterstützt.

## 3.3.6 – beta: Weboberfläche bleibt nach einem Code-Wechsel konsistent

- Fehler behoben: Der Webserver las Stylesheet, Skript, Service Worker und Offline-Seite
  bei jeder Anfrage von der Platte. Wechselte bei laufendem Dienst der Codestand im
  Installationsverzeichnis (Update, Branch-Wechsel einer editierbaren Installation),
  kombinierte ein Neuladen neue Seiten mit altem CSS, und das Layout zerfiel.
  Diese Dateien werden jetzt einmal beim Start geladen und passen bis zum Neustart
  zur laufenden Version.

## 3.3.5 – beta: Verständliche Meldung bei bereits laufender Instanz

- Fehler behoben: Ein zweiter Start mit demselben Datenverzeichnis endete mit einem
  Python-Traceback. Mailhelp meldet jetzt in einer klaren Zeile, dass bereits eine
  Instanz läuft, nennt das Verzeichnis und erklärt, wie die laufende Instanz beendet
  wird; der Exit-Code ist 1. Die Sperre selbst ist unverändert.

## 3.3.4 – beta: IMAP-Abruffehler und sichere UID-Grenzen

- Aktuelle Fehler beim Lesen eines Haupt- oder zusätzlichen Ordners erscheinen auf
  der Statusseite, auch wenn der Durchlauf keine Mail für die Analyse laden konnte.
  Hinweise bleiben je Postfach und Ordner erhalten, bis dieser wieder erfolgreich
  gelesen wird. Provider-Fehlertexte und Zugangsdaten werden nicht im Web angezeigt.
- Regressionstests für leere Durchläufe mit Ordnerfehlern, Status-Aktualisierung,
  erneute Fehler, isolierte Postfächer, erfolgreiche Wiederholung und sichere Darstellung.
- Lokale Ordnernamen und der Entwurfsordner anhand der lesenden IMAP-Liste korrigiert;
  Anleitung und Beispiel weisen auf anbieterspezifische Namen hin.
- Absturz bei Checkpoints behoben: Die IMAP-Suche kann bei `UID Start+1:*` die
  höchste vorhandene UID erneut liefern. Treffer an oder unter der gespeicherten
  Startgrenze werden vor dem Abruf ausgeschlossen. Der Abschluss alter
  Warteschlangeneinträge und separater Wiederaufnahmen verändert diese Grenze nicht.
  Regressionstests prüfen Wiederholungen, neue Mails und dauerhaft lesbare
  Checkpoints nach Neustarts.

## 3.3.3 – beta: Dienststatus sofort nach dem Start

- Fehler behoben: Ein Mailabruf ohne neue Mail ließ das IMAP-Postfach auf der Statusseite
  „unbekannt“, weil der Abruf seit 3.1 über `discover_since` läuft und dessen Ereignis nicht
  als Kontakt zählte. Ebenso zählt jede erfolgreiche Telegram-Abfrage, auch ohne Nachricht.
- Beim Dienststart prüft Mailhelp im Hintergrund lesend OpenRouter bzw. Ollama, Telegram
  (ohne Testnachricht) und die Ziele der aktiven Zielprofile. Die Statusseite zeigt diese
  Dienste damit sofort als erreichbar; die Mailverarbeitung wartet nicht auf die Prüfung.
  Fehlschläge werden nur als Warnung protokolliert.

## 3.3.2 – beta: Dokumentation geprüft und aktualisiert

- README, Changelog, Projektspezifikation, Einrichtungsanleitung, Datenschutzerklärung,
  Nutzungsbedingungen und Projektwebsite auf den Stand 3.3 gebracht: optionale
  Telegram-Nutzung, lokale Webkopplung, mehrere Postfächer und Zielprofile,
  Google-Desktop-OAuth mit Profilnummer, aktivierte Inhaltslogs im Beispiel.
- Neue [Release-Anleitung 3.3](docs/archiv/Release-3.3.md) (im Quellarchiv enthalten) und
  [Prüfbericht zur Dokumentation](docs/archiv/Pruefung-Dokumentation.md).
- 35 ältere Pläne, Konzepte und Release-Dokumente sind als historisch gekennzeichnet;
  Planung 3.3 trennt umgesetzte Phasen von offenen Architekturzielen.
- Keine Änderung am Anwendungsverhalten.

## 3.3.1 – beta: Entwicklungsregel für README-Aktualisierung

- Entwicklungsregeln in `AGENTS.md` um die Vorgabe ergänzt, bei jeder neuen Version auch die Datei `README.md` zu aktualisieren.
- Weboberfläche mit gruppierter Desktop-Seitenleiste, kompakter Handy-Navigation,
  klarerer Seitenhierarchie, aufklappbaren Vorschlagsbelegen und Einstellungs-Bereichslinks.
  Der Shell-Cache wird beim Update erneuert. Das Facelift wurde zunächst als 3.3.2
  committet; der folgende Versionskorrektur-Commit führt denselben Funktionsstand als 3.3.1.

## 3.3.0 – beta: Technische Konsolidierung (Planung 3.3)

Abschluss von Planung 3.3 (Phasen 1–4 in 3.2.4–3.2.7). Verhalten, CLI, Telegram-Befehle und Web-Routen sind unverändert.

- Strikte Typprüfung zusätzlich für Persistenz, Normalisierung, Zusammenführung, Vorprüfung, Evaluation,
  Konfiguration, Laufschleife, Dienstkoordination, Telegram und Review; `mailhelp.telegram` exportiert eine
  ausdrückliche Namensliste.
- `writer_for`, `retarget`, `profile_references` und `TelegramCommands` sind vollständig annotiert. Die Abbruchlogik
  liest die Dialogreferenz über `TelegramDialogState.reference()`.
- Gesamtabnahme: 2360 Tests mit 100 % Zeilen- und Branch-Abdeckung, 146 Browsertests, ruff und mypy ohne Befund.
- Noch offen sind die Strictness für `mailhelp.web.*` und die Bündelung der Wurzelmodule in Unterpakete
  (siehe Planung 3.3, Abschnitt 5).

## 3.2.7 – beta: Planung 3.3, Phase 4 – Parser und Konfiguration konsolidiert

- `config.py` ist das Paket `mailhelp.config`: Modelle und Validierungsregeln in `config/models.py`,
  Datei- und Umgebungszugriff in `config/loader.py`; alle bisherigen Namen bleiben über `mailhelp.config` importierbar.
- Deutsche Monats- und Wochentagsnamen, Jahreserkennung und Wochentagsprüfung liegen einmalig in
  `mailhelp.german_dates`; die Datumsnormalisierung nutzt sie mit unveränderten Mustern und ist in benannte
  Schritte zerlegt (numerisch, ausgeschrieben, ohne Jahr).
- Telegram-Receiver, Weboberfläche, Erlebnis- und Benachrichtigungslaufzeit starten und stoppen über den neuen
  `ServiceCoordinator`; `Application` führt `lifecycle`, `configuration` und `profile_writers` typisiert statt als `Any`/`object`.
- Verhalten unverändert; der Empfangsoffset wird weiterhin nur für Dialoge mit Telegram-Eingang gelesen (eigener Test).

## 3.2.6 – beta: Planung 3.3, Phase 3 – Weboberfläche entflochten

- `ArchiveSite` ist in fünf Seitenklassen zerlegt (Mailarchiv, Verlauf/Auswertung, Vorschlagsbearbeitung,
  Einstellungen/Themen, Beenden); der verbleibende Knoten hält nur noch gemeinsam genutzte Dienste.
- HTML-Erzeugung und Routing sind getrennt: `archive_pages`, `settings_pages`, `reconciliation_pages`,
  `sender_pages`; gemeinsame Formularbausteine (`post_form`, `field`, `select`) in `web/forms.py`.
- Routen, Seiten und Formulare unverändert; 146 Browsertests und 100 % JavaScript-Abdeckung bestätigt.

## 3.2.5 – beta: Planung 3.3, Phase 2 – Komplexitätsabbau

- Die verschachteltsten Funktionen sind in benannte Schritte zerlegt, ohne Verhaltensänderung:
  `merge_facts` (McCabe 29 → 6), `validate_consistency` (26 → 2, Prüfreihenfolge unverändert),
  Telegram-`overview` (21 → 8) und Schreib-`execute` (19 → 9), Vorschlagskarte (17 → 2),
  Metrikbeobachtung (17 → 2), IMAP-Ermittlung (17 → 3) und Abgleichvorschau (16 → 3).
- ruff prüft die McCabe-Komplexität dauerhaft (`C90`, höchstens 15 je Funktion).
- Zusätzlicher Test: unsichere Quellen behalten ihre offenen Zeitfragen.

## 3.2.4 – beta: Planung 3.3, Phase 1 – Typprüfung und Entkopplung von Telegram

- `mypy --check-untyped-defs` meldet keine Befunde mehr (vorher 18) und ist über `check_untyped_defs`
  dauerhaft Teil der CI-Typprüfung. Dafür u. a. ein `LlmCompleter`-Protokoll für die Evaluation und
  eindeutige Variablen in der Postfachseite.
- Die deterministische Zeitauflösung liegt als `mailhelp.temporal_answers` außerhalb des Telegram-Pakets;
  `analysis` und `mail_questions` importieren sie ohne späten Import. Die Revisionsfehler liegen in
  `mailhelp.domain.revision_errors`; der Importkreis Analyse ↔ Telegram ist aufgelöst.
- `ActionLedger` und `ProposalRepository` liegen in `mailhelp.persistence.ledger` bzw.
  `mailhelp.persistence.proposals`. Ein Architekturtest begrenzt Telegram-Importe außerhalb des Pakets auf
  Anwendung, Komposition, Orchestrator und Prüfdienst.
- Testsuite ohne Warnungen (Pydantic-Serialisierung, Assertion-Rewrite der gemeinsamen Fakes).
- Verhalten unverändert.

## 3.2.3 – beta: Planung 3.3 aktualisiert, Fehler in Antwortentwürfen behoben

- **Fehler behoben:** Ein Betreff mit Zeilenumbrüchen gelangte unverändert in die `Subject`-Kopfzeile
  eines Antwortentwurfs; mit `\r\n` scheiterte das Speichern. Der Betreff wird jetzt auf eine Zeile
  normalisiert (eingeschleuste Kopfzeilen bleiben ausgeschlossen). Eine Antwortadresse ohne Teil vor oder
  nach dem `@` (z. B. `@0`) wird abgelehnt statt als leerer Empfänger übernommen. Gefunden vom
  Eigenschaftstest `test_reply_drafts_never_carry_injected_headers`; Regressionstest
  `test_draft_subject_stays_one_line_and_recipients_need_both_address_parts` scheiterte vor der Korrektur.
- [Planung 3.3](docs/archiv/Planung-3.3.md) (technische Konsolidierung, Nachfolger der früheren Planung 2.5) mit
  gemessenen Ausgangswerten: 18 mypy-Befunde unter `--check-untyped-defs`, 8 Funktionen über
  McCabe-Komplexität 15. Planung 4.0 in das Repository aufgenommen.

## 3.2.2 – Überarbeitete README

- README als Produkt- und Betriebsdokumentation neu strukturiert: Funktionen, Installation,
  Konfiguration, Betrieb, Datenschutz und Qualitätssicherung übersichtlich zusammengefasst.
- Direkte Verweise auf Planungs- und Konzeptdokumente entfernt. Weiterführende Anleitungen
  sind nach Anliegen geordnet; Links und dokumentierte Schemaversion wurden geprüft.

## 3.2.1 – Einstellungen je Postfach

- Sparsame Postfachüberschreibungen mit globaler Vererbung für persönliche Angaben, Antwortentwürfe,
  Ruhezeiten/Kategoriekanäle, Tagesüberblick, Berichtsordner, kürzere Volltextaufbewahrung und Termindauern.
- Zielprofile 2–99 mit getrennten Geheimnissen und Adaptern; nur OAuth-App-Zugangsdaten dürfen gemeinsam
  genutzt werden. Google-Browseranmeldung und Microsoft-Gerätecode unterstützen `--profile`.
- Vorschläge Schema 3 binden ihr Profil dauerhaft. Lesender Vorabgleich und Wiederanlauf nach unklarem
  Schreibergebnis verwenden dieses Profil. Zielumstellen in Web/Telegram erzeugt eine neue unbestätigte
  Version; Profilfehler beeinträchtigen andere Profile nicht.
- Themen und ausgeschlossene Themen unterstützen `mailboxes`. Filter Schema 2 kombiniert globale und
  lokale Sperren mit lokalen `allow`-Ausnahmen; Schema 1 wird erst beim Schreiben mit Sicherung migriert.
  Lernen schlägt das Ursprungspostfach vor; Decision-Test und Berichte verwenden die wirksamen Filter.
- Fünf Postfach-Tabs, Profilverwaltung mit Verweisprüfung, versionierte Einrichtungsentwürfe und Vorschau
  betroffener laufender Mails. Profilgebundene Diagnosen und Anzeige in Telegram und Web.
- Postfachbezogene Benachrichtigungsrichtlinien und Tagesabschnitte erhalten Versandmarker beim Upgrade.
  Bereits eingereihte Abschnitte werden verworfen, wenn ihr Postfach inzwischen ausgeschlossen wurde.
- Sämtliche Ziele sind aus dem Analyse-Fingerprint entfernt. Beim Upgrade werden die bisherigen
  Fingerprints und Themenrichtlinien bis 3.1 als gleichwertig registriert; laufende Mails und gebundene
  Vorschlagsziele bleiben erhalten. Details zu Upgrade/Backup/Rollback stehen in
  [Release 3.2](docs/archiv/Release-3.2.md).
- Regression: CalDAV-URLs mit eingebetteten Benutzernamen werden abgewiesen. Kleine YAML-Feldänderungen
  behalten Kommentare; Mischentwürfe mit Listen und Benachrichtigungsregeln werden sicher bearbeitet.
  Die Einstellungs-Vorschau berücksichtigt registrierte Alt-Hashes und hält bei reinen Zieländerungen
  keine laufenden Mails zurück.
  Themenbeschränkungen halten auch bei migrierten 3.1-Mails nur Postfächer mit veränderten wirksamen
  Themen zurück.

## 3.1.3 – beta: Telefonansicht, Release-Texte und CI-Actions

- **Fehler behoben:** Auf Telefonen bricht die Navigation auf mehrere Zeilen um; als klebende Kopfleiste
  verdeckte sie einen großen Teil des Bildschirms, und Schaltflächen wie „Relevant“ rutschten beim
  Scrollen darunter. Der Browsertest `test_details_show_the_complete_mail[mobile]` scheiterte deshalb
  in der CI zufällig. Unter 720 px Breite scrollt die Kopfleiste jetzt mit der Seite. Regressionstest
  `test_phone_header_scrolls_away_and_never_covers_actions` scheiterte vor der Korrektur.
- **Fehler behoben:** Jedes GitHub-Release erhielt den Text von Release 1.0. Der Release-Workflow
  erzeugt den Text jetzt aus dem Changelog-Abschnitt der getaggten Version mit absoluten Links und dem
  Verweis auf `docs/Release-X.Y.md`; fehlt der Abschnitt, scheitert die Veröffentlichung. Tests in
  `tests/release/test_release_notes.py`.
- GitHub-Actions auf Node.js 24 umgestellt: `actions/checkout@v6`, `actions/setup-python@v6`,
  `actions/upload-artifact@v6`.

## 3.1.2 – beta: Lernmodus und Decision-Test über alle Postfächer

- `--mailbox alle` (auch `all`) wählt für `--learn` und `--decision-test` alle aktivierten Postfächer:
  `N` begrenzt die neuesten Mails über alle Postfächer zusammen (Reihenfolge wie beim Abruf; ohne
  globale Sortierung Postfach für Postfach). `--mailbox <n>` wählt weiterhin ein einzelnes Postfach;
  bei mehreren aktivierten Postfächern bleibt eine der beiden Angaben Pflicht.
- Der Decision-Test vergleicht identische Rohmails aus mehreren Postfächern nur einmal; der Bericht nennt
  `mailboxes` und bei mehreren Postfächern `historical_start` je Postfach.
- Der Lernmodus ergänzt neue Ordner im Eintrag des jeweiligen Postfachs.
- Spezifikation, Release-Anleitung 3.1, Planung 3.1 und `config.example.yaml` angepasst; neue Tests für
  Auswahl, Reihenfolge, Duplikate und CLI.

## 3.1.1 – Übernahme von beta nach main

- Den committierten beta-Stand mit offenem Vorschlagsabgleich, Standarddauern,
  Einrichtung, Diagnose, Benachrichtigungen und mehreren Postfächern für main vorbereiten.
- Patchversion in Paketmetadaten und Anwendung gemäß den Commit-Regeln erhöhen.
- Die Übernahme erfolgt nach erfolgreicher vollständiger GitHub-CI einschließlich
  Coverage-, Browser-, Paket- und Containerprüfungen.

## 3.1.0 – beta: Mehrere Postfächer

Planung: [docs/archiv/Planung-3.1.md](docs/archiv/Planung-3.1.md); Einrichtung, Upgrade und Rückkehr:
[docs/archiv/Release-3.1.md](docs/archiv/Release-3.1.md). Umgesetzt schrittweise in 3.0.1 bis 3.0.5 (Einträge unten).

- Bis zu zehn IMAP-Postfächer (`imap.mailboxes`, Zugangsdaten `IMAP_<n>_USERNAME`/`IMAP_<n>_PASSWORD`);
  das bisherige Format bleibt als Postfach 1 gültig.
- Gemeinsamer Abruf mit globaler Auswahl und gemeinsamem Kontingent, Fehler je Postfach isoliert,
  postfachübergreifende Duplikaterkennung, laufende Mails überstehen Upgrade und Umstellung.
- Entwürfe und Tätigkeitsberichte im jeweiligen Postfach; `--mailbox` für Lernmodus und Decision-Test.
- Postfach-Labels und -Filter in Weboberfläche und Telegram; Diagnose aller Postfächer.
- Release-Anleitung 3.1, Datenschutzhinweis und README ergänzt. Der Release-Tag `v3.1.0` wird erst nach
  erfolgreicher CI-Matrix (Linux, Docker, Paketinstallation) gesetzt.

## 3.0.5 – beta: Planung 3.1, Phase 5 – Weboberfläche, Telegram, bis zu 10 Postfächer

- Bis zu 10 Postfächer; zwei aktivierte Postfächer mit demselben Server, Port und Benutzer werden beim
  Start abgelehnt.
- Maildetail und Archivliste nennen das Postfach, das Archiv filtert nach `postfach=<n>`; Telegram-Karten
  zeigen `✉️ [Label] Absender · Betreff`. Mit einem Postfach bleibt die Darstellung unverändert.
- Diagnose `imap` prüft alle aktivierten Postfächer des Entwurfs; Ordnerauswahl im Einrichtungsschritt je
  Postfach; Anzeigename und Aktivierung sind dort bearbeitbar.
- Verschoben nach 3.2: Postfächer im Web hinzufügen/entfernen, Labels in Entscheidungsübersicht und
  Tagesüberblick, Telegram `/status` je Postfach.
- Abnahme: 2223 Python-Tests mit 100 % Zeilen- und Branch-Abdeckung, 134 Browsertests.

## 3.0.4 – beta: Planung 3.1, Phase 4 – postfachbezogene Funktionen

- Antwortentwürfe gehen nur in den Entwurfsordner des Ursprungspostfachs (eigene Verbindung und
  Absender); ein nicht mehr eingerichtetes Postfach wird abgelehnt, der Text bleibt erhalten.
- Tätigkeitsberichte gehören zu einem Postfach: Auswahl ohne JavaScript, Ordnervorschläge und -prüfung je
  Postfach, Zählen und Lesen nur dort. Schema-Snapshot `ActivityReport` um `mailbox` (Standard 1) ergänzt;
  ältere Berichte bleiben ohne Migration lesbar.
- `--learn` und `--decision-test` lesen genau ein Postfach; bei mehreren aktivierten Postfächern ist
  `--mailbox <n>` Pflicht. Der Lernmodus liest mit dem Reader dieses Postfachs.

## 3.0.3 – beta: Planung 3.1, Phase 3 – Duplikate über Postfächer hinweg

- Der Duplikatindex vergleicht mit den Einträgen aller Postfächer: Dieselbe Mail in zwei konfigurierten
  Postfächern wird nur einmal analysiert und verweist auf die zuerst verarbeitete Mail. Wiederverwendete
  Message-IDs mit anderem Inhalt bleiben auch postfachübergreifend `ambiguous`. Regressionstest
  `test_the_same_message_in_a_second_mailbox_is_skipped` scheiterte vor der Änderung.
- Sortierung offener Vorschläge geprüft: durch die Mail-ID als zweites Kriterium auch bei gleicher UID in
  zwei Postfächern eindeutig; unverändert.

## 3.0.2 – beta: Planung 3.1, Phase 2 – Laufzeitkern für mehrere Postfächer

- Ein Reader je aktiviertem Postfach (`MailboxSource`); ein nicht erreichbares Postfach hält die
  anderen nicht auf. Ordnerfehler werden mit Postfachnummer protokolliert.
- Gemeinsame Auswahl über alle Postfächer nach Empfangszeitpunkt mit gemeinsamem `batch_size`/`--max-mails`;
  ein dauerhafter Run je Postfach, Bearbeitung in Konfigurationsreihenfolge; unfertige Runs werden vor
  jeder neuen Suche fortgesetzt.
- Wiederaufnahme liest über das Postfach der gespeicherten `account_id`; Zustände entfernter oder
  deaktivierter Postfächer bleiben liegen (`mailbox_unavailable`, einmal je Prozess protokolliert).
  Abgeschlossene Wiederaufnahmen schreiben Run und Checkpoint ihres eigenen Kontos fort.
- `--check-access` und Laufzusammenfassung je Postfach. Die Konfiguration bleibt bis Phase 4 auf ein
  Postfach begrenzt.

## 3.0.1 – beta: Planung 3.1, Phase 1 – Postfächer im Konfigurationsvertrag

- `imap.mailboxes` mit stabiler Nummer `id`, Anzeigename `label` und `enabled`; das bisherige Format
  bleibt gültig und gilt als Postfach 1. Beide Schreibweisen zusammen werden abgelehnt.
  Bis Phase 2 wird genau ein Postfach unterstützt.
- Zugangsdaten je Postfach als `IMAP_<id>_USERNAME`/`IMAP_<id>_PASSWORD`; Postfach 1 startet weiterhin
  mit `IMAP_USERNAME`/`IMAP_PASSWORD`. Logs und Vergleichsberichte maskieren jedes IMAP-Passwort.
- `imap` ist nicht mehr Teil des Analyse-Fingerprints. Fingerprints und Themenrichtlinien bis 3.0
  werden für Postfach 1 exakt rekonstruiert und als gleichwertig registriert; laufende Mails werden
  durch das Upgrade oder die Umstellung auf `imap.mailboxes` nicht zurückgehalten (gegen 3.0.0
  nachgerechnet, Regressionstest mit unabhängig nachgebautem 3.0-Algorithmus).
- Kommentarerhaltende YAML-Bearbeitung versteht Listeneinträge (`imap.mailboxes.0.host`), auch beim
  Ergänzen fehlender Schlüssel. Einrichtungsschritt „Postfach“ und Lernmodus arbeiten mit beiden Formaten;
  der Assistent zeigt im Altformat wieder die wirksamen Standardwerte (z. B. `Drafts`, `ssl`).
- Gemeinsame Verbindungsargumente für alle IMAP-Leser (Betrieb, Entwürfe, Berichte, Decision-Test).
- Spezifikation, `config.example.yaml` und `.env.example` ergänzt; neue Tests für Formate, Grenzen,
  Geheimnisnamen, Fingerprint-Gleichwertigkeit, YAML-Listenpfade und den Assistenten.

## 2.3.3 – beta: Abschlussdokumentation zur Planung 2.4

- Umsetzung, Bedienung und Upgrade des offenen Vorschlagsabgleichs sowie der
  Standarddauern in Spezifikation, README und Betriebsanleitung dokumentiert.
- Wiederherstellung fehlender Akten erhält die ursprüngliche Version und den
  Idempotenzschlüssel; bestätigte Altbefunde werden ausschließlich abgeglichen.
- Technische Datenschutzhinweise für Quellen, Vergleichscache und Merge-Journal ergänzt.
- Paketprüfung wählt ausdrücklich die aktuelle Version, auch wenn ältere Builds
  im Distributionsverzeichnis liegen.
- Browserprüfung wartet nach der Gerätenavigation auf die sichtbare Sitzung,
  statt den noch laufenden Dokumentwechsel als Fehler zu werten.

## 2.3.2 – beta: Umsetzung der Planung 2.4

- Termine und Aufgaben werden vor Benachrichtigung auch gegen offene Entscheidungen
  abgeglichen. Kanonische IDs, versionierte Quellen und nicht ausführbare Aliasakten
  verhindern mehrere offene Vorschläge für denselben Vorgang.
- Neue Fakten ergänzen bestehende Vorschläge; ältere Mails ändern konkrete Absprachen
  nicht zurück. Manuelle Werte bleiben geschützt, Widersprüche und mehrere mögliche
  Treffer erfordern Klärung. Ungeprüfte Zusätze lassen sich in Web und Telegram
  zuordnen oder getrennt behalten, ohne externe Anlage.
- Standarddauern für belegte Videokonferenzen (60 Minuten) und Präsenztermine
  (180 Minuten), einstellbar in Einrichtung und Einstellungen. Explizite Zeiten und
  Dauern haben Vorrang; Annahmen sind sichtbar und werden als verstrichene Minuten berechnet.
- Bereits vorhandene Termine werden unabhängig von der Telegram-Zustellung gespeichert.
  Rückmeldeaufgaben zeigen die verknüpfte Sitzung. Fehlende Altakten und Dauerannahmen
  werden unter `/abgleich` nur nach ausdrücklich übernommener Vorschau aktualisiert.
- Wiederaufnehmbares Merge-Journal, versions- und policygebundener Vergleichscache,
  separate Normalisierungspolicy und erneute Sitzungs-/Zielprüfung vor einer Anlage.
  Fehlgeschlagene externe Abgleiche sperren die Anlage und können erneut geprüft werden.
- Synthetische Regressionen für die beobachteten Doppelvorschläge, fehlende Endzeiten
  und die nicht sichtbare bereits vorhandene Beiratssitzung; zusätzliche Konflikt-,
  Wiederanlauf-, Autorisierungs- und Browserprüfungen. Spezifikation und Beispiele ergänzt.

Die beta-Patchnummer folgt `AGENTS.md`; die fachliche Zielversion des Plans bleibt 2.4.
Dieser Commit erstellt keinen Release und keinen Tag.

## 3.0.0 – beta: Einrichtung, Diagnose und Benachrichtigungen

Planung: [docs/archiv/Planung-3.0.md](docs/archiv/Planung-3.0.md), Betrieb und Upgrade: [docs/archiv/Release-3.0.md](docs/archiv/Release-3.0.md).
Abnahme auf diesem Stand unter Windows 11: 2173 Python-Tests mit 100 % Zeilen- und Branch-Abdeckung,
134 Browsertests mit 100 % JavaScript-Abdeckung, ruff und mypy ohne Befund. Der Release-Tag `v3.0.0`
wird erst nach erfolgreicher CI-Matrix (Linux, Docker, Paketinstallation) gesetzt.

- Neue Planungen: mehrere Postfächer ([docs/archiv/Planung-3.1.md](docs/archiv/Planung-3.1.md), Geheimnisse
  `IMAP_<n>_USERNAME`/`IMAP_<n>_PASSWORD`) und Einstellungen je Postfach
  ([docs/archiv/Planung-3.2.md](docs/archiv/Planung-3.2.md)). Beide gehören nicht zu 3.0.

- Einrichtung unter `/einrichtung`: wiederaufnehmbare Entwürfe, Dateihash und Entwurfsversion,
  getrennte bestätigte Übernahme über die vorhandene, erneut autorisierte Kommando-Warteschlange.
- Unabhängige Diagnosen unter `/diagnose`, sichere Fehlercodes und bereinigter JSON-Export.
  Lesende IMAP-, Kalender- und Todoist-Prüfungen; separate Aktionen für Testnachrichten und synthetische LLM-Tests.
- Lokaler Erstzugang mit `mailhelp --pair`; ohne Telegram erzeugen Webanfragen und Dienststart keine Codes mehr.
- Gemeinsame persistente Benachrichtigungswarteschlange, Kategorie- und Kanalwahl,
  lokale Ruhezeiten einschließlich Zeitumstellung, Bündelung, begrenzter Backoff und sichtbare unklare Zustellungen.
  Pro Push-Gerät gelten Sitzung und Abonnementrevision; Web-Push bleibt neutral.
- Upgrade erhält vorhandene Inhaltsfreigaben und berücksichtigt alte Zustellmarker.
  Neue Profile beginnen mit neutralen Telegram-Hinweisen. Operative Profile ändern keine Analyse-Fingerprints.
- Synthetische Autorisierungs-, Zustell-, Neustart-, Upgrade- und Datenschutztests; neue Schema-Snapshots.
  Die Versionsfreigabe erfolgt nach Abschluss der Plattformmatrix; es wurde kein Release veröffentlicht.
- In der Abnahme abgesichert: unterbrochene alte Outbox-Zustellungen bleiben unklar, eine volle
  Queue wird weiter entleert, endgültige Fehler belegen keine ausstehenden Plätze und Migrationsdaten
  enthalten keine Kopien alter Mailtexte. Die Regressionstests scheiterten vor den jeweiligen Korrekturen.
- Ungültige Unicode-Werte in Kopplungssignaturen und CSRF-Tokens werden mit HTTP 403
  abgewiesen; Regressionstests belegen beide zuvor ausgelösten Serverfehler.

## 2.3.1 – Beta (Branch `beta`), Tätigkeitsberichte in fester Reihenfolge

- **Fehler behoben:** Zwei kurz nacheinander angelegte Tätigkeitsberichte konnten unter Windows denselben
  Anlagezeitpunkt erhalten (Uhrauflösung etwa 15 ms); die Bearbeitungsreihenfolge hing dann von den
  zufälligen Dateinamen ab, und der spätere Bericht konnte vor dem früheren gezählt werden. Berichte tragen
  jetzt eine fortlaufende Nummer (`sequence`, ältere Dateien 0) als zweites Sortierkriterium, danach die
  Kennung. Der Anlagezeitpunkt kommt aus der Uhr des Dienstes.
- Regressionstest `test_reports_created_in_the_same_clock_tick_stay_fifo` friert die Uhr ein und lässt das
  Dateisystem beide Reihenfolgen liefern; er scheiterte vor der Korrektur zuverlässig. Damit ist auch der
  gelegentlich fehlschlagende `test_report_counting_is_fifo` stabil. Schema-Snapshot `ActivityReport`
  um das optionale Feld ergänzt; alte Berichtsdateien bleiben ohne Migration lesbar.

## 2.3.0 – Beta (Branch `beta`), weitere Kalender- und Aufgabendienste, Volltextsuche, Originaldokumente

Planung: [docs/archiv/Planung-2.3.md](docs/archiv/Planung-2.3.md).

- **Kalender:** zusätzlich CalDAV (Nextcloud, iCloud, mailbox.org, Radicale …) und Outlook /
  Microsoft 365 (`targets.calendar_provider`). Duplikatprüfung, Ergänzung, Zeitänderung und Absage
  laufen für alle Kalender über denselben Ablauf (`TargetWriter`, `CalendarOperations`).
- **Aufgaben:** zusätzlich Microsoft To Do, CalDAV-Aufgabenlisten (VTODO) und Apple Erinnerungen über
  iCloud-CalDAV (`targets.task_provider`). Auf die neuen iCloud-Erinnerungen aktualisierte Listen sind
  über CalDAV nicht erreichbar; die Zugriffsprüfung meldet das.
- **Idempotenz je Anbieter:** CalDAV über einen aus dem Schlüssel abgeleiteten Ressourcennamen mit
  `If-None-Match: *`; Outlook über eine erweiterte Eigenschaft und `transactionId`; To Do über
  `linkedResources.externalId`. Unklare Ergebnisse werden wie bisher nur abgeglichen.
- **Microsoft-Anmeldung:** `mailhelp --microsoft-login` (Gerätecode); rotierte Refresh-Tokens werden in
  `microsoft-token.json` neben `.env` gespeichert.
- **Geheimnisse** werden nur noch für die gewählten Anbieter verlangt; neue Variablen `CALDAV_*`, `MICROSOFT_*`.
- **Volltextsuche** unter `/mails` über Mailtext, Anhangnamen und Anhangtext mit Fundstelle, UND-Verknüpfung,
  Phrasen und Umlaut-Gleichwertigkeit; Auswahl „nur Absender, Betreff und Zusammenfassung“.
- **Originaldokumente** (PDF, Office, OpenDocument, Text, Bilder) neu verarbeiteter Mails zum Herunterladen;
  Allowlist mit Signaturprüfung, Prüfsumme, Download-only-Header, Aufbewahrung wie Mailinhalte
  (`attachments.*`).
- Web-Einstellungen und Einrichtungsschritt „Analyse und Ziele“ bieten Anbieter und Ziele an; neue Zeitlimits
  `timeouts.caldav` und `timeouts.microsoft`. Bestehende Konfigurationen behalten ihren Analyse-Fingerprint.
- Anbieterneutrale Texte: „Als Aufgabe anlegen“, „Angelegt als Aufgabe“, „Aufgabe öffnen“,
  „Terminänderung gegenüber dem Kalender“.
- Tests mit simuliertem CalDAV-Server und simuliertem Microsoft Graph; 100 % Zeilen- und Branch-Abdeckung.

## 2.2.6 – Beta (Branch `beta`), Split-View ohne Flackern

- **Split-View:** Neue Daten ersetzen Liste und Detailbereich ohne Neuladen der Seite; kein Flackern
  mehr, Auswahl und Scrollposition bleiben. Ein laufender Rückgängig-Countdown wird nicht gestört.
  Der in Telegram aktuelle Vorgang ist in der Liste nicht mehr zusätzlich umrandet, nur noch die
  Auswahl. Regressionstests in `ui_tests/test_ui_v20.py` scheiterten vor der Korrektur.
- **Versionierung:** Auch jeder Commit in `beta` erhöht die Patch-Version (AGENTS.md, Spezifikation).
- WSL-Browserabnahme: Der Fehlerpfad der Hintergrundaktualisierung wird vor einer weiteren
  Navigation vermessen, damit seine ausgeführten JavaScript-Blöcke im Coverage-Gate erhalten bleiben.

## 2.2.5 – Beta (Branch `beta`), Entscheidungen aus Planung 2.1 und Testinfrastruktur

- **Web-Push je Gerät (Planung 2.1, 5.3):** Die Idempotenzschlüssel der An- und Abmeldung werden je Gerät begrenzt (500); ein aktives Gerät verdrängt nicht mehr die Schlüssel eines anderen. Test `test_push_operations_are_bounded_per_device`.
- **Tagesüberblick nach spätem Start (Planung 2.1, 5.1):** Entschieden, kein Zeitfenster – der Überblick wird auch nach einem Start lange nach der eingestellten Uhrzeit noch am selben Tag gesendet. Festgehalten mit `test_briefing_is_still_sent_after_a_late_start`.
- **`composition.py` (A4):** Der Aufbau der Anwendung (Logger, Metriken, IMAP, LLM, Telegram, Analyzer, Dialog, Orchestrator, Weboberfläche) liegt in eigenen Fabriken in `composition.py`; `application.py` enthält nur noch die Polling-Schleife und exportiert `build_application` weiter.
- **Tests ohne Querimporte (T1/T2):** Activity-Tests nutzen die gemeinsamen Fakes; ein Architekturtest verbietet Importe aus anderen `test_*`-Modulen.
- **Browsertests (T7):**
  - `axe-core` (WCAG 2.1 A/AA) läuft bei jedem Seiten-Audit, ohne Befund auf allen Seiten; ein Test belegt, dass axe Verstöße tatsächlich meldet.
  - Seitenobjekte `Overview`, `DetailPane`, `SettingsPage` in `ui_tests/pages.py`.
  - Der Test der echten 5-Sekunden-Rückgängig-Frist lud wegen einer Weiterleitung die verkürzte Testfrist und prüfte die 5 Sekunden nicht; er lädt die Seite jetzt selbst und stellt sicher, dass nach 3 Sekunden noch nichts gesendet ist.

## 2.2.4 – Beta (Branch `beta`), statische Prüfung: mypy fehlerfrei und verbindlich

- **mypy (Planung 2.1, A1):** Von 339 Fehlern auf 0, unter Windows und Linux (`--platform linux`). Der CI-Job `static-analysis` bricht jetzt bei jedem ruff- oder mypy-Befund ab (kein `continue-on-error` mehr).
  - `JsonStore.load_model`/`peek_model` liefern mit Default nie `None` (Overloads); `logger.metrics`, Metrics-Vergleich, Orchestrator-Themenpolitik und Review-Konfiguration sind typisiert.
  - Protokolle passen zu ihren Implementierungen: `Completer` mit den tatsächlichen Schlüsselwortparametern, `Decider` für Jev-Entscheidungen, `RelevanceHandler` mit `telegram_offset`, eine gemeinsame `EventLogger`-Definition.
  - pydantic-Plugin für mypy: Konstruktoren nehmen wie zur Laufzeit Strings für Enum-, Literal- und URL-Felder an.
  - `DisabledTelegram` erfüllt den Transportvertrag vollständig (`started_chats`, `answer_callback`).
  - `TelegramDialogState.reference()` liefert Mail, Vorschlag und Version eines offenen Dialogs typisiert.
  - Abweichende Typstubs von `imaplib` (bytes-Ordnernamen, `None` als Zeichensatz) und plattformabhängige Stubs von `fcntl`/`msvcrt` sind an je einer Stelle gekapselt.
- **Klassengröße (A4):** Minutenanteil und harte Aufrufgrenze eines Tätigkeitsberichts liegen in `activity.budget.ReportCalls`; `ActivityRunner` hat damit 19 statt 21 Methoden. Keine Klasse über 20 Methoden, keine Funktion über 80 Zeilen.
- **Bugfix – Telegram-Zeitantworten:** Eine unmögliche Uhrzeit oder ein unmögliches Datum („30“, „heute 25 Uhr“, „31.02.2026“) löste im deterministischen Zeitparser einen `ValueError` aus, statt wie jede freie Antwort an die Interpretation zu gehen. Gefunden durch den Eigenschaftstest; Regressionstest `test_impossible_times_and_dates_are_no_deterministic_answer`.
- **Bugfix – Rückfrage ohne validiertes Datum:** Widersprach eine Antwort auf die Frage nach dem Terminende einem Termin ohne validierte Datumsfakten (etwa aus einer Kalendereinladung), stürzte die Antwortverarbeitung mit `None + 1 Tag` ab, statt nachzufragen. Regressionstest `test_contradictory_end_without_validated_date_gets_a_question`.

## 2.2.3 – Beta (Branch `beta`), statische Prüfung: ruff fehlerfrei

Keine Verhaltensänderung.

- **ruff (Planung 2.1, A1):** Von 236 Befunden auf 0. Zu lange Zeilen von Hand im Stil des Codes umbrochen (Texte als implizit verkettete Literale, sodass Seiten und Meldungen byte-gleich bleiben; der Renderer-Vertragstest bestätigt das). Closures binden ihre Schleifenwerte ausdrücklich; Tests erwarten konkrete Ausnahmen (`ValidationError`, `RetryableError`, `PermanentError`, `UncertainWriteError`) statt `Exception`.
- **Konfiguration:** UP038 ist in ruff selbst veraltet und wird ignoriert; die Kompatibilitätsfassaden `models.py` und `domain/__init__.py` dürfen wie `telegram/_core.py` per Stern importieren.
- Protokollmethoden mit mehrzeiliger Signatur tragen einen Docstring statt `...`.

## 2.2.2 – Beta (Branch `beta`), Anforderungsprüfung 2.2

Behebt die Befunde aus [Pruefung-2.2.md](docs/archiv/Pruefung-2.2.md); jede Korrektur hat einen Regressionstest.

- **Korrekturen während der Analyse:** Eine laufende Terminsuche überschrieb danach gespeicherte Nutzerentscheidungen und von Hand ergänzte Termine. Ergebnisse werden jetzt mit dem aktuellen Stand zusammengeführt (`test_live_corrections_survive_the_in_flight_event_analysis`).
- **Harte KI-Grenze:** `max_llm_calls` wurde nur vor jeder Mail geprüft; Relevanz plus Terminsuche, Reparaturversuche und nachgeforderte Terminsuchen konnten sie überschreiten. Die Grenze gilt jetzt vor jedem Provideraufruf (`test_call_limit_stops_between_steps_and_resume_does_not_repeat_relevance`, `test_model_repair_also_consumes_the_hard_call_budget`, `test_requested_extraction_cannot_bypass_the_call_limit`).
- **Zählfehler und UIDVALIDITY:** Ein nicht erreichbares Postfach ließ einen Bericht endlos zählen; jetzt „fehlgeschlagen“ nach drei Versuchen. Eine geänderte UIDVALIDITY ließ den Bericht scheitern; jetzt wird der Ordner neu aufgelistet und Ergebnisse werden über die Message-ID wiederverwendet.
- **Gesendet-Ordner:** Ein ausdrücklich gewählter Gesendet-Ordner prüfte den Absender statt der Empfänger gegen die Ignorierliste.
- **Datumsprüfung:** Ein Modelldatum, das dem Belegzitat widerspricht (Zitat „20. Januar“, Datum 21.01.), wurde übernommen; jetzt verworfen (`test_model_date_must_agree_with_its_quote`).
- **Reihenfolge und Sitzung:** Wartende Berichte in Anlagereihenfolge; vor jedem KI-Aufruf wird die auslösende Sitzung erneut geprüft; Löschen verlangt einen Idempotenzschlüssel; die Ignorierliste wird beim kostenpflichtigen Start gesichert; nur Ordner aus der Serverliste.
- **Neu (Planung 2.2):** Filter, hervorgehobene Belege, Kostenschätzung aus Messwerten, „Mit anderem Thema neu bewerten“, Fortschritt über `/api/stand?bericht=<id>` (ungültige IDs: 404, Regressionstest `test_progress_signal_rejects_malformed_report_ids`).
- **Schema-Verträge:** `ActivityReport` und `ReportMail` sind Teil der Persistenzgrenze und der Schema-Snapshots.
- **Browsertests:** Die JavaScript-Abdeckung las CRLF-Dateien mit verschobenen Offsets und meldete fälschlich Lücken; Messung jetzt auf den ausgelieferten Bytes, auch vor Reload, Zurück und dem Schließen eigener Kontexte.
- **Paket:** Doku 2.1 und 2.2 im sdist.

## 2.2.1 – Beta (Branch `beta`)

- **Bugfix – Ordnervorschlag im Tätigkeitsbericht:** Konfigurierte Ordner, die der Server nicht kennt (z. B. `Trash` und `Sent`, wenn das Postfach `Papierkorb` und `Gesendet` nutzt), wurden vorgeschlagen, weil ihre Rolle unbekannt war, und beim Zählen als „nicht lesbar“ gemeldet. Vorgeschlagen werden jetzt nur vom Server gelistete Ordner; Regressionstest `test_suggested_folders_exist_on_the_server`. Gefunden beim ersten echten Bericht.
- **Bugfix – KI-Fehler im Tätigkeitsbericht:** Eine unbrauchbare KI-Antwort (z. B. Tokenlimit bei der Terminsuche) brach den Hintergrundschritt ab; die Schleife hätte dieselbe kostenpflichtige Anfrage alle fünf Sekunden wiederholt. Unbrauchbare Antworten werden jetzt an der Mail vermerkt (`failed_step`) und nicht wiederholt, die Seite bittet um eigene Entscheidung bzw. Termine von Hand; ein dreimal nicht erreichbarer KI-Dienst pausiert den Bericht, eine fehlschlagende Terminsuche auf Anfrage wird verworfen. Regressionstests `test_unusable_model_answers_are_recorded_once_and_never_retried`, `test_an_unreachable_model_pauses_the_report_after_repeated_failures`, `test_a_failing_requested_extraction_is_dropped_not_repeated`.
- **Prompts:** `max_tokens` für `activity_relevance` (2000) und `activity_events` (8000) angehoben; 2000 reichten dem konfigurierten Modell bei langen Mails nicht. Beim Upgrade die beiden Werte in der eigenen `prompts.yaml` übernehmen.

## 2.2.0 – Beta (Branch `beta`), Tätigkeitsbericht

- **Neu – Tätigkeitsbericht (`/berichte`):** Für ein Thema und einen Zeitraum liest Mailhelp die Mails der gewählten und der gesendeten Ordner schreibfrei, überspringt ignorierte Absender, Duplikate und verdächtige Mails, lässt jede übrige per KI auf das Thema prüfen (`activity_relevance`, mit `personal_info` als Kontext) und extrahiert aus relevanten Mails alle datierten Termine, auch vergangene (`activity_events`, wörtlicher Beleg je Termin). Zählen und kostenpflichtiger Start sind getrennt; Pausieren, Fortsetzen, Abbrechen und Neustart setzen an der nächsten Mail an.
- **Prüfen und korrigieren:** Termine chronologisch mit Quellmail, relevante Mails ohne Termin, „Doch relevant“ für abgelehnte Mails, Termine bearbeiten, ausschließen und ergänzen – mit Sitzungs-, CSRF-, Versions- und Idempotenzprüfung, ohne JavaScript bedienbar.
- **xlsx-Export:** Blätter „Termine“, „Ohne Termin“ und „Bericht“; Mailinhalte werden nie zu Formeln. Neue Abhängigkeit `openpyxl` (gepinnt).
- **Konfiguration:** Abschnitt `activity_report` (standardmäßig aus) und `retention.activity_report_days` (365); neue Prompts in `prompts.yaml`. Kein Analyse-Fingerprint ändert sich.
- **PWA:** Cache-Name `mailhelp-shell-v3`, damit installierte Apps das neue Stylesheet laden.
- Details: [Release-2.2.md](docs/archiv/Release-2.2.md).

## 2.1.1 – Beta (Branch `beta`)

- **Testkorrektur:** Der Kerntest prüfte noch die fest eingetragene Version 2.0.3 und brach in 2.1.0 vor seinen übrigen Prüfungen ab (Abdeckung 99,95 %). Er prüft jetzt nur das Format; die Übereinstimmung mit `pyproject.toml` sichert `test_release_package`.

## 2.1.0 – Beta (Branch `beta`), Planung 2.1 Abschluss

- **Modularisierung großer Komponenten (A4, A5, A6):** `MailhelpSite` in spezialisierte Teil-Sites zerlegt (`LoginSite` für Koppelung und Geräte, `ReviewSite` für offene Entscheidungen und Vorschläge, `ArchiveSite` für Archiv und Einstellungen). Seitenaufbau ohne `page.replace("</main>", ...)` über strukturierte Parameter. Modulgrößen gestrafft (Funktionen ≤ 80 Zeilen, Klassen ≤ 20 Methoden).
- **Fehlerbehandlung und Schnittstellen (A7, A8):** Einheitliche Ausnahmehierarchie für externe Dienste (`ExternalServiceError`, `ExternalUnavailable`, `ExternalRefused`, `ExternalUncertain`) in `external/contracts.py`. Neuer Helfer `log_and_continue` für prozessgrenzenübergreifende Fehlerprotokollierung. Zentrales Zeitformatierungsmodul `formatting.py` (`%d.%m.%Y, %H:%M Uhr`).
- **Einheitliche Bilderkennung (A8):** Bildvorschau in `attachments.py` und Texterkennung in `vision.py` nutzen dieselbe Funktion `is_image(filename, content_type)`. Regressionstest `test_raster_cache_matches_image_by_filename_extension` sichert Erkennung über Dateiendungen ab.
- **Bereinigte Client- und Einstellungsattribute (A8):** `getattr`/`hasattr`-Weichen auf Settings und Clients (`primary_folder`, `service_name`, `last_relevance_source`) durch feste Attribute und Protokolle ersetzt.
- **Browsertests & Stabilität (T7):** Automatisches Sammeln der Browser-Coverage vor jeder Navigation über DevTools-Hooks; konfigurierbare Rückgängig-Frist im Testserver via `data-undo-ms`. Alle 98 UI-Browsertests stabil.
- **Statische Analyse (A1):** `ruff` und `mypy --strict` auf dem Kern (`domain/`, `external/contracts.py`, `drafts.py`, `webpush.py`, `briefing.py`, `attachments.py`) fehlerfrei. Durchgängig `from __future__ import annotations`.
- **Qualitätssicherung:** 100 % Zeilen- und Branch-Abdeckung über alle 125 Module (1.721 Tests) verbindlich erreicht. Detaillierte Dokumentation in [Architektur-2.1.md](docs/archiv/Architektur-2.1.md) und [Release-2.1.md](docs/archiv/Release-2.1.md).

## 2.0.3 – Beta (Branch `beta`), Planung 2.1 Phase 3

- **Bugfix – Kalendereinladungen:** Der ICS-Parser löste Escape-Sequenzen nacheinander auf; ein maskierter Backslash vor `n`/`N` wurde so zum Zeilenumbruch (aus `C:\\new\\Nordsee` in einer Einladung wurde `C:\` + Umbruch + `ew\` + Umbruch + `ordsee`). Jetzt in einem Durchlauf; Regressionstest `test_an_escaped_backslash_before_n_stays_a_backslash`. Gefunden durch die neuen eigenschaftsbasierten Tests.
- **Typisierte vorbereitete Mail (A3):** Lesemodelle `PreparedMail`, `MailHeaders`, `PreparedAttachment`, `ImagePreview` (`domain/prepared.py`) über `MailState.prepared`. Orchestrator, Mail- und Archivansicht, Anhangsdarstellung und Antwortentwürfe lesen typisiert statt über Zeichenkettenschlüssel; die Dict-oder-Objekt-Weiche der Anhangsanreicherung entfällt. Gespeichert und an das Sprachmodell gesendet wird unverändert das bisherige Dict (Dateien und Anfragen byte-gleich). Beschädigte optionale Werte gelten wie bisher als fehlend. Die Duplikatsignatur rechnet bewusst weiter auf dem gespeicherten Dict.
- **Tests über öffentliche Schnittstellen (T3):** Keine Tests mehr über `Application._poll_imap`, `_poll_imap_global`, `_resume_pending`, `_complete_resumed_run_entry` oder `TelegramDialogController._decide`; diese reinen Durchreicher sind entfernt, `MailboxRunService.run_counters` ist öffentlich. Telegram-Befehle laufen in den Usability-Tests über `poll_once()`; nur Tests, die den Zustand zwischen Empfang und Weiterverarbeitung prüfen, nutzen `_handle` mit Begründung. Alle 282 Anweisungsketten mit `;` sind aufgelöst (AST-geprüft unverändert). `test_models_and_config` und der Darstellungstest für Terminänderung/Duplikat sind in benannte Einzeltests geteilt; `test_storage_windows_directory_sync` prüft jetzt ausdrücklich. Offen: 18 weitere Tests über 60 Zeilen.
- **Eigenschaftsbasierte Tests (T6):** `hypothesis` (gepinnt) prüft MIME-Vorbereitung beliebiger Bytes, Payload-Grenzen, Header-Injektion in Antwortentwürfen, zulässige Push-Anbieter, ICS-Escaping und -Faltung als Rundreise, Datumsparser und den Telegram-Zeitparser.

## 2.0.2 – Beta (Branch `beta`), Planung 2.1 Phase 2

Keine Verhaltensänderung für Nutzer; gespeicherte Zustände bleiben byte-gleich lesbar.

- **Speicher-Protokoll (A2):** `StateStore` (`typing.Protocol`) beschreibt, was Dienste vom Zustandsspeicher brauchen. Alle `hasattr`/`getattr`-Weichen auf den Store in `application`, `mailbox_run`, `orchestrator` und `telegram/*` sind entfernt; sie existierten nur für unvollständige Test-Fakes. `drafts` und `webpush` sperren über `store.locked()` statt `store._thread_lock`.
- **Zentrale Zustandsnamen (A2):** Neues Modul `state_names.py` (`mail`, `mail_run`, `draft`, `proposal`, `clarification`, `mail_state_names` …) ersetzt die verstreuten Namensmuster; ein Vertragstest hält die Muster byte-gleich.
- **Telegram-Client:** Die `getattr`-Weiche für Logger ohne `telegram_event` entfällt; das `EventLogger`-Protokoll verlangt die Methode.
- **Gemeinsame Test-Doubles (T2, Beginn):** `tests/fakes/store_fakes.py` (`DelegatingStore`, `InterruptingStore` über einen echten `JsonStore`) und `tests/fakes/log_fakes.py` (`RecordingLogger`, prüft die Log-Stufe wie der echte Logger) ersetzen sieben gleichartige Kopien.
- **Wirkungsloser Test korrigiert:** Der Test „Push-Zustellung hält keine Sperre“ prüfte die re-entrante Store-Sperre im selben Thread und hätte nie scheitern können. Er prüft jetzt aus einem zweiten Thread und schlägt bei gehaltener Sperre nachweislich an.
- **Upgrade-Verträge (T5):** `tests/upgrade/states/` enthält echte Zustände der Releases 1.1–2.0, erzeugt von deren eigenem Ende-zu-Ende-Test aus dem jeweiligen Release-Commit (je vier Szenarien). Geprüft wird: verlustfreies Laden ohne Quarantäne, kein erneuter Schreibzugriff auf Kalender/Todoist und keine erneute Analyse nach einem Neustart. JSON-Schema-Snapshots aller gespeicherten Modelle lassen jede ungeplante Formatänderung scheitern.

## 2.0.1 – Beta (Branch `beta`), Planung 2.1 Phase 1

Keine Verhaltensänderung für Nutzer.

- **Statische Prüfung (A1):** `ruff` und `mypy` sind in `pyproject.toml` konfiguriert (strikter Kern: `domain`, `external.contracts`, `drafts`, `webpush`, `briefing`, `attachments`). Die CI meldet die Befunde in einem eigenen Job, ohne vorerst zu scheitern. Ausgangsbestand: 1.312 ruff-Befunde (Anwendungscode 663) und 490 mypy-Fehler.
- **Abhängigkeiten (T8):** Neuer Test `tests/release/test_dependency_lock.py` prüft, dass die Lock-Dateien die vollständige installierte Abhängigkeitshülle festschreiben. Er fand `colorama` (pytest unter Windows), das bisher ungepinnt installiert wurde; es ist jetzt mit Plattform-Marker gepinnt. Die Werkzeuge für die statische Prüfung stehen in `requirements-lint.lock` und gelangen nicht ins Container-Image.
- **CI (T8):** Laufzeitbericht der 20 langsamsten Tests; wöchentlicher Workflow mit `pip-audit` gegen beide Lock-Dateien.
- **Tests nach Fachgebiet (T1):** Die Testmodule liegen jetzt in `tests/unit`, `services`, `telegram`, `web`, `external`, `evaluation`, `upgrade`, `e2e`, `release` und `scenarios`. Inhaltlich unverändert bis auf repo-relative Pfade; gleiche Testanzahl und 100 % Abdeckung. Pfade in CI, Compose-Smoke-Dateien, README und Architekturdokument angepasst.

## 2.0.0 – Beta (Branch `beta`)

- **Einstellungshilfe:** Alle Web-Konfigurationswerte erhalten Info-Blasen zu Wirkung und Wertewahl, erreichbar per Maus, Tastatur und Antippen. Identische Texte mit Übernahmezeitpunkt stehen in [Web-Einstellungen](docs/Web-Einstellungen.md); Vollständigkeit und Übereinstimmung werden getestet.
- **Auswahl in der Webübersicht (Bugfix):** Automatische und manuelle Aktualisierungen behalten den ausgewählten Vorgang im aktuellen Browser-Verlaufseintrag. Nur wenn er nicht mehr in der Liste vorhanden ist, wird der erste verbleibende Eintrag geöffnet. Regressionstest für wiederholte Hintergrundänderungen, Neuladen und entfernte Vorgänge.
- **Neue Weboberfläche:** Split-View ab 1024 px (Liste links, Details rechts, ohne Seitenwechsel), einklappbare Sektionen für Quellbeleg, Revisionshistorie und technische Analyse, Schnellfilter (`?filter=events|tasks|clarification|attachments|duplicates`) auf `/offen`, `/mails` und `/verlauf`, Daumenzonen-Aktionsleiste mit 48-px-Schaltflächen, Tastenkürzel (`J`/`K`/`C`/`E`/`X`/`?`), 5-Sekunden-Rückgängig vor dem Absenden sowie ein „Alles erledigt“-Zustand mit Tagesbilanz. Alle Funktionen bleiben ohne JavaScript nutzbar.
- **Bildanhänge im Browser:** Neu kodierte JPEG-Vorschauen (max. 1.600 px) unter `GET /mail/<id>/anhang/<index>` mit Sitzungsprüfung, `nosniff` und restriktiver CSP; zoombare Lightbox und erkannter Text. Vorschauen werden mit dem Mailtext gelöscht; ein Vorschaufehler hält die Analyse nie auf.
- **Web-Push (`push.enabled`):** VAPID-Schlüssel im Datenverzeichnis, Opt-in je Gerät unter Einstellungen, nur bekannte Push-Dienste, keine Weiterleitungen, inhaltsneutrale Meldungen für neue Entscheidungen und den Tagesüberblick. Der Versand blockiert weder Weboberfläche noch Mailverarbeitung.
- **Antwort-Entwürfe (`smart_reply`, Prompt `draft_reply`):** Die Mail- und Vorschlagsdetailseite zeigt immer „Zusagen“, „Absagen“ und „Rückfrage“. Ein Klick erzeugt per LLM genau einen passenden Entwurf (positiv, negativ, Rückfrage) in einem bearbeitbaren Textfeld; „Abbrechen“ verwirft ihn lokal, „Als Entwurf im Postfach speichern“ legt genau den angezeigten Text per IMAP `APPEND` mit `\Draft \Seen`, `In-Reply-To` und `References` in `imap.drafts_folder` ab. Keine Entwurfserzeugung im Hintergrund; doppelte Klicks lösen keinen zweiten LLM-Aufruf aus. Das Modell erhält die erkannten Anhangtexte (inklusive OCR) genau einmal und ohne technische Metadaten.
- **Persönliche Angaben für Antworten (`personal_info`):** Neues mehrzeiliges Textfeld unter Einstellungen → Antworten (bis 2.000 Zeichen) für Name, Rolle, Signatur und Anrede-Wünsche. Wird nur dem Prompt `draft_reply` als vertrauenswürdiger Kontext übergeben, wirkt ohne Neustart und ändert keinen Analyse-Fingerprint. Mehrzeilige Werte schreibt der Einstellungseditor als einzeiligen YAML-Wert in `config.yaml`. Kein SMTP-Versand. Unklare Ergebnisse werden über die Message-ID abgeglichen und nur bei nachweislich fehlendem Entwurf wiederholt.
- **Tagesüberblick (`daily_briefing`):** Einmal je lokalem Tag Termine, fällige Aufgaben und offene Entscheidungen, auch bei Teilausfällen; Text an Telegram, neutraler Hinweis per Push, Anzeige unter `/briefing`.
- **Betrieb ohne Telegram (`telegram.enabled: false`):** Nur mit Weboberfläche; Kopplungscodes erscheinen in der Konsole des PCs, `TELEGRAM_BOT_TOKEN` entfällt.
- **Fingerprints (Bugfix):** Die 2.0-Einstellungen gelangten in die Legacy-Fingerprints von 1.1/1.2; Mails aus diesen Versionen wären nach dem Upgrade hängen geblieben. Mit Regressionstest.
- **Abhängigkeiten:** `pywebpush==2.5.0` samt Abhängigkeiten in `requirements.lock`; Docker-Image neu bauen.
- Einrichtung, Upgrade und Rollback: [Release-2.0.md](docs/archiv/Release-2.0.md).

## 1.6.0 – Beta (Branch `beta`)

- **Webdarstellung getrennt:** Vorschlags-, Mail- und Review-Seiten bleiben in `web/review_pages.py`; Betriebsstatus und Laufzeitformatierung liegen in `web/status_pages.py`. Bestehende Importe bleiben kompatibel.
- **Eigener Mailbox-Service:** `mailbox_run.py` übernimmt Discovery, globale durable Queue, UID-Checkpoints, Mail-Budgets, Laufzusammenfassung und Wiederaufnahme. `Application` bleibt für Composition und Prozess-/Telegram-/Web-Lifecycle zuständig.
- **Integrationsgrenzen:** OAuth, Google-Kalender, Todoist, ICS-Dateien, HTTP-Transport und bestätigte Schreibausführung sind unter `external/` getrennt. `integrations.py` bleibt die kompatible Fassade für bisherige Importe und Konstruktoren.
- **Telegram-Revisionen entflechtet:** Antwortinterpretation mit eigenen Retries, validierte Nachfolge-Vorschläge und durable/Legacy-Recovery besitzen eigenständige Grenzen. Persistenz, Zustellung und versionsbezogene Autorisierung behalten ihre Reihenfolge.
- **Verhaltensverträge:** Zusätzliche Tests für die kompatiblen Schnittstellen, unabhängige Mailbox-Wiederaufnahme und identische Renderer-Ausgaben gegenüber 1.5. Bestehende JSON-Schemas, CLI-Optionen, Web-Routen, Konfiguration und externe API-Verträge bleiben unverändert.
- **Browsertests korrigiert:** Die Kopplungstesthilfe erkennt den seit 1.5 gültigen vierstelligen Telegram-Code; der Negativtest verwendet garantiert einen abweichenden Code. Die synthetische Hauptschleife wird für unveränderte Renderzustände stabilisiert; produktive Recovery bleibt unverändert.
- Architektur und Upgrade in [Architektur-1.6.md](docs/archiv/Architektur-1.6.md) und [Release-1.6.md](docs/archiv/Release-1.6.md) dokumentiert.

## 1.5.0 – Beta (Branch `beta`)

- **Schlanke 4-stellige Anmeldeverifizierung:** Reduzierung des Gerätekopplungscodes von 8 auf 4 Ziffern (`0000`–`9999`) für schnelles Eintippen am Smartphone; Telegram-Nachricht und `/web`-Befehl senden den kompakten Code ohne Leerzeichen; Formular-Input auf 4–5 Zeichen angepasst; vollständiger Brute-Force-Schutz durch 3 Versuche (`CODE_ATTEMPTS`) und Rate-Limiting (`PairingLimited`).
- **Standard-Wechselkurs für Euro-Kosten:** Fester Wechselkurs von 1 € = 1,10 $ (`metrics.usd_per_eur = 1.1`) ab Werk hinterlegt; Euro-Kosten werden in der Auswertung ohne manuelle Konfiguration berechnet; Bezugsdatum ist optional.
- **Kosten in $Cent in der Tabellenansicht:** Spalte `<th>$Cent</th>` in der Tabelle „Nach Modell und Schritt“ auf `/auswertung`; Beträge in US-Cent mit 2 Nachkommastellen formatiert; voller USD-Betrag bleibt im `title`-Attribut für Tooltips erhalten.
- **Kompakte Modellnamen:** Modellbezeichner in der Auswertungstabelle werden auf den Namen nach dem letzten Schrägstrich (`/`) gekürzt (z. B. `deepseek` statt `openrouter/deepseek`); voller Modellpfad weiterhin im `title`-Tooltip verfügbar.
- **Sauberes Shutdown-Handling im Telegram-Client (Bugfix):** `RetryInterrupted` während eines Long-Polling-Backoffs wird geordnet als `INFO poll_interrupted` behandelt; kein irreführendes `ERROR`-Log mit 50 Zeilen Stacktrace beim Beenden des Dienstes; inklusive automatisiertem Regressionstest.

## 1.4.0 – Beta (Branch `beta`)

- **Multimodale Bild- und OCR-Texterkennung:** Bildanhänge (`.jpg`, `.png`, `.webp`) sowie gescannte PDFs ohne Textlayer werden automatisch per Vision-LLM (`vision_ocr` in `prompts.yaml`, Standard: `google/gemini-3.5-flash-lite`) ausgewertet.
- **Null externe System-Tools:** Bildaufbereitung und Scan-Seitenextraktion vollständig über Python (`pypdf` + `Pillow`); kein Tesseract, kein PyTorch, keine C-Binaries.
- **Intelligente Bildfilterung & Token-Schutz:** Automatische EXIF-Ausrichtung, Skalierung auf maximal 1.600 Pixel, Dekompressions-Bombenschutz und automatische Verwerfung irrelevanter Logos/Symbole (<150 px oder <10 KB).
- **Konfigurierbare Limits:** Neuer Konfigurationsabschnitt `vision` in `config.yaml` (`enabled`, `max_images_per_mail: 3`, `max_image_bytes: 10485760`, `max_edge_pixels: 1600`).
- **Absender-Management in der Mail-Detailansicht:** Schaltfläche `[🚫 Absender ignorieren]` auf `/mail/<mail_id>` trägt die normalisierte Absenderadresse atomar und idempotent in `irrelevant-senders` ein. Reversibel mit `[Absender wieder zulassen]`.
- **Zentrale Liste ignorierter Absender:** Eigene Verwaltungsseite unter `/einstellungen/ignorierte-absender` zum manuellen Hinzufügen und Entfernen von Adressen und ganzen Domains.
- **Sofortiger Vorfilter im Orchestrator:** Mails blockierter Absender/Domains werden vor jedem KI-Aufruf ohne Benachrichtigung als `irrelevant` aussortiert (0 Cent Kosten).
- **100 % Testabdeckung:** 1.561 synthetische Tests bei 100,00 % Zeilen- und Branch-Coverage.

## 1.3.0 – Beta (Branch `beta`)

- **Intelligente Duplikat-Vorabprüfung (Stufen 1–3):** Vorab-Check gegen Action Ledger, Google Kalender und Todoist vor Benachrichtigung. Exakte Duplikate erhalten den Status `already_exists` und werden auf Telegram und unter `/offen` unterdrückt.
- **Intelligente Terminverschiebung (Reschedule):** Erkennt bestehende Google-Kalender-Termine, berechnet und visualisiert Zeitänderungen in Web und Telegram ("🔄 Terminänderung gegenüber Kalender") und aktualisiert nach Bestätigung per HTTP `PATCH` anstelle eines Neuanlage-`POST`.
- **Lokale Dokumenten-Textextraktion (PDF, Word, Text):** Sichere Extraktion von Textinhalten aus Anhängen (bis 10 MB, max. 20.000 Zeichen) mittels `pypdf` und nativer ZIP/XML-Verarbeitung ohne externe System-Tools; automatische Anreicherung des LLM-Kontexts für Routing und Detail-Extraktion.
- **RFC 5545 Kalenderanhänge (.ics):** Deterministische Übernahme von `VEVENT`-Einladungen und -Absagen ohne LLM-Halluzinationen.
- **Erweiterungen in Web & Telegram:** Diff-Boxen bei Terminänderungen, Duplikat-Badges mit Direktlinks, Anhangs-Statusbadges und kontextbezogene Bestätigungsschaltflächen ("Termin aktualisieren", "Termin absagen").
- Vollständige synthetische Testabdeckung (100 % Zeilen, 100 % Branches) inklusive 3 Regressionstests für Duplikatsunterdrückung, Kalender-PATCH und PDF-Aufgabenextraktion.

## 1.2.0 – Beta (Branch `beta`)

- Weboberfläche mit Mailarchiv (Suche, Filter, Analyse), Entscheidungsverlauf mit
  lesenden Altversionen, erweitertem Betriebsstatus und Kosten-/Zeitauswertung.
- Strukturierte Bearbeitung von Vorschlägen; Speichern erzeugt eine neue Version, die
  separat bestätigt werden muss.
- Einstellungen und Themen im Web, kommentarerhaltend in `config.yaml` gespeichert;
  kontrolliertes Beenden aus dem Web.
- Konfigurations-Fingerprint nur aus analyserelevanten Einstellungen; Vorgänge aus 1.1
  laufen nach dem Upgrade weiter.
- Lernmodus ergänzt IMAP-Ordner ohne Kommentarverlust.
- Bestätigung von Schreibzugriffen über Telegram oder die authentifizierte Weboberfläche.

Einrichtung, Upgrade und Rollback: [Release-Anleitung](docs/archiv/Release-1.2.md).

## 1.1.0 – Beta (Branch `beta`)

- Optionale Weboberfläche mit Übersicht, Vorschlagsdetail, Status und Geräteverwaltung,
  bedienbar am PC und als installierbare App (PWA) auf dem iPhone über Tailscale Serve.
- Bestätigen, Doppelanlage, Verwerfen, Antworten (auch Ja/Nein), Bearbeitung beenden
  und Relevanz im Web – versionsgebunden, über eine dauerhafte Befehlswarteschlange,
  idempotent und mit Abgleich nach Neustart.
- Kanalneutrale Review-Schicht; Telegram-Schaltflächen nutzen sie ebenfalls und melden
  im Web entschiedene Vorschläge als veraltet. Neue Befehle `/web` (Link mit
  vorausgefülltem Einmal-Code) und `/web_abmelden`.
- Anmeldung per Telegram-Kopplungscode, gehashte Sitzungen, CSRF, Host-Prüfung,
  strenge Sicherheits-Header; Service Worker speichert nur die App-Hülle.
- `JsonStore` ist zusätzlich thread-sicher (Regressionstest für `os.replace` unter Windows).
- Automatische Browsertests (Desktop und iPhone) mit Screenshots, Bedienbarkeits- und
  Kontrastprüfungen und 100 % JavaScript-Abdeckung; eigener CI-Job.

Einrichtung und Einschränkungen: [Release-Anleitung](docs/archiv/Release-1.1.md).

## 1.0.0 – 11. Oktober 2026

- Vollständiger Trockenlauf für Todoist und Google Kalender.
- Konservative Kurzlink-Vorprüfung mit synthetischen Regressionstests.
- Begrenzte Wiederholung vorübergehend blockierter Betriebssystem-Sperren.
- Qualitätsprüfung des produktiven Jev-Pfads mit gemeinsamem Aufrufbudget.
- Semantischer Uhrzeitvergleich, präzisierte Zuständigkeits- und Zusammenfassungsregeln.
- Prüfungen für Sicherungswiederherstellung, Paketinstallation und Release-Artefakte.

Upgrade und Einschränkungen: [Release-Anleitung](docs/archiv/Release-1.0.md).

## 0.1.0

Erste Implementierung des persönlichen IMAP-/LLM-/Telegram-Assistenten mit
versionsbezogenen Freigaben, dauerhaften JSON-Zuständen und Duplikatabgleich.
