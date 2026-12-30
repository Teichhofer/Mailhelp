# Alltagsbedienung

Geprüft für Mailhelp 11.0. Was im Alltag zu tun ist: Vorschläge prüfen und entscheiden, Mails
nachlesen, Rückfragen beantworten und den Stand von Eintragungen verfolgen.

## Offene Entscheidungen

**Offen** zeigt alle Vorschläge, die eine Entscheidung brauchen. Jede Karte nennt Art (Aufgabe
oder Termin), Titel, Zeiten, Ziel und den Beleg aus der Mail. Auf großen Bildschirmen steht die
Liste links und der gewählte Vorschlag rechts; die Taste `A` legt den gewählten Vorschlag an.
Der **Quellbeleg** (die Mail mit Anhängen) ist ab 1024 px Breite sofort aufgeklappt, auf
schmaleren Bildschirmen zunächst eingeklappt; seine Überschrift nennt Absender und Zahl der Bilder.

Über der Liste stehen die Schnellfilter und darunter Suche, Sortierung und Gruppierung.
Die Suche findet Vorschlagstitel, Betreff und Absender. Passen vier von zwölf Vorschlägen zur
Suche, zeigt die Überschrift 4 von 12. Die Sortierung bietet „Neueste Mail zuerst“ (Standard, nach Eingang bei
Mailhelp), „Älteste Mail zuerst“ und „Nächster Termin / nächste Frist zuerst“; Einträge ohne Datum
stehen am Ende. „Nach Bearbeitungsbedarf gruppieren“ teilt in „Rückfrage nötig“, „Bereit zum
Bestätigen“ und „Weitere Prüfung nötig“. Alle Einstellungen stehen in der Adresse und bleiben beim
Neuladen erhalten; „Zurücksetzen“ zeigt wieder alles. Die Leiste ändert nur die Anzeige.

| Schaltfläche | Wirkung |
| --- | --- |
| **Als Aufgabe anlegen** / **Im Kalender anlegen** | legt genau diese Version sofort an (kein Rückgängig) |
| **Verwerfen** | keine Anlage |
| **Schon erledigt** | als erledigt vermerken, keine Anlage |
| **Antwort senden** | beantwortet eine Rückfrage oder ändert Angaben („Titel: …“, „Ort: …“) |
| **Bearbeitung beenden** | verwirft eine angefangene Änderung |
| **Dublettenprüfung wiederholen** | nach einer fehlgeschlagenen Prüfung auf vorhandene Einträge |
| **Erneut anlegen** | nur nach Rückfrage, wenn derselbe Eintrag schon früher angelegt wurde |
| **Trotzdem anlegen** / **Schon im Kalender** | nur nach Rückfrage, wenn ein ähnlicher Termin im Kalender steht (ab 9.12.1) |

Die untere Navigation bleibt auf dem Telefon auch beim Scrollen am sichtbaren
Bildschirmrand. Der Sicherheitsabstand zum Home-Indikator bleibt frei. Über „Mehr“
sind unter anderem Status und Einstellungen erreichbar.

### Tagesübersicht

Ab 9.10.6 steht über den offenen Entscheidungen die Karte **Heute**, auf dem Telefon direkt unter ihnen,
damit die erste Entscheidung im ersten Bild bleibt. Zugeklappt nennt sie den Tag in einer Zeile, etwa
„1 Termin · 2 fällige Aufgaben (davon 1 überfällig) · 3 wichtige Nachrichten“; aufgeklappt zeigt sie die
Termine des Tages, fällige und überfällige Aufgaben und die wichtigen Nachrichten von heute. Jede Zeile führt
zu ihrem Vorschlag oder ihrer Mail. Die offenen Entscheidungen selbst stehen in der Liste; die Karte nennt,
wie viele davon heute fällig oder überfällig sind. Als **Frist** steht bei einer Nachricht nur ein Datum, das
noch nicht vergangen ist. Aufgeklappt bleibt sie auch bei neuen Ergebnissen offen. Der Tag richtet sich nach der eingestellten
Zeitzone: Ein Termin über Mitternacht erscheint an beiden Tagen, ein ganztägiger Termin nur an seinen Tagen,
eine Aufgabe mit Fälligkeit vor heute ist als „überfällig“ markiert. Die Übersicht zeigt, was Mailhelp selbst
angelegt hat oder anlegen will; den Kalender oder die Aufgabenliste liest sie beim Öffnen nicht und ruft auch
keine KI auf. Braucht ein Kalender oder eine Aufgabenliste eine Anmeldung, oder ist kein Kalender verbunden,
erscheint das unter **Datenlücken** mit einem Link zur Verbindung. Suchst oder filterst du die Liste, wird
die Karte ausgeblendet.

### Die nächsten sieben Tage

Ab 10.2.1 führt der Link **Die nächsten sieben Tage** am Ende der Karte **Heute** zur Seite `/woche`. Sie
zeigt heute und die sechs folgenden Tage nach der eingestellten Zeitzone, auch über Monatswechsel und
Zeitumstellung: An einem Freitag reicht sie bis Donnerstag. Je Tag stehen **Termine**, **Aufgaben**,
**Rückmeldefristen** (Mail-Wiedervorlagen) und **Wiedervorlagen** (geplante Erinnerungen mit Stufe). Jede
Zeile führt zu ihrem Vorschlag, ihrer Mail oder zur Wiedervorlage und ist als **Vorschlag** (noch zu
entscheiden) oder **übernommen** gekennzeichnet. Was vor heute fällig war, steht gesondert unter
**Überfällig**. Ein Termin über mehrere Tage erscheint an jedem Tag mit „Tag … von …“ und zählt in der
Kopfzeile einmal. Als erledigt markierte Aufgaben und Rückmeldefristen fallen heraus. Wie die Karte liest die
Seite nur den gespeicherten Stand; ein Kalender, der eine Anmeldung braucht, steht unter **Datenlücken**.

### Vorschläge direkt bearbeiten

Ab 9.10.9 hat jede offene Vorschlagskarte den Bereich **Bearbeiten** (auf dem Desktop in der
Detailansicht rechts neben der Liste). Dort änderst du Titel, Datum und Uhrzeit, bei Aufgaben das
Fälligkeitsdatum; gibt es mehrere Zielprofile, wählst du auch das Ziel. Ein verschobener Termin behält seine
Dauer, ein ganztägiger verschiebt sich um ganze Tage. Fehlt etwas oder stimmt ein Wert nicht, steht der
Hinweis direkt am Feld – etwa bei einem leeren Titel, einer fehlenden Uhrzeit oder einer Uhrzeit, die es
wegen der Zeitumstellung nicht gibt. **Änderung speichern** legt eine neue Version an; angelegt wird erst,
wenn du sie bestätigst, und eine Bestätigung der alten Version gilt dann nicht mehr. Ändert sich der
Vorschlag, während du tippst – etwa über Telegram oder in einem zweiten Fenster –, bleibt dein Entwurf
stehen. Beim Speichern zeigt Mailhelp dann **Vorschlag inzwischen geändert** mit dem jetzigen Stand neben
deinen Eingaben; gespeichert wird erst, wenn du für die neue Version noch einmal **Änderung speichern**
wählst. Alle Felder (Beschreibung, Ort, Videolink) bearbeitest du weiterhin über **Felder bearbeiten** in
der Detailansicht.

### Kalender

Ab 10.6.2 zeigt **Kalender** (`/kalender`) eine beliebige Woche mit den Terminen deiner verbundenen Kalender und den
Terminvorschlägen aus deinen Mails. Die Seite liest nur: Sie trägt nichts ein, verschiebt nichts und ruft keine KI auf.

1. Beim Öffnen steht dort die aktuelle Kalenderwoche. Mit **Zurück**, **Heute** und **Weiter** oder einem Datum
   wählst du eine andere Woche. Hast du mehrere Ziele, wählst du unter **Kalender** aus, welche gezeigt werden.
2. Jeder Eintrag sagt in Worten, was er ist. **Kalender** steht so beim Anbieter. **Vorschlag** hat Mailhelp erst
   vorgeschlagen. Bei **Änderung offen** bleibt der Termin an seinem Platz stehen und nennt den vorgeschlagenen neuen
   Zeitpunkt; dort steht zusätzlich **Verschiebung vorgeschlagen**. Freigegeben wird weiter auf der Vorschlagskarte,
   zu der der Link führt.
3. **Prüfung ausstehend** heißt, dass ein Eintrag gerade angelegt oder geändert wird oder das Ergebnis unklar ist.
   **Abweichung prüfen** heißt, dass Mailhelp den Termin eingetragen hat, der Kalender ihn an dieser Stelle aber nicht
   mehr nennt. **Ungeprüfter letzter Stand** steht dort, solange der Kalender nicht vollständig gelesen werden kann.
4. Private und vertrauliche Termine anderer erscheinen nur als **Belegt** mit ihrer Zeit.
5. Konnte ein Kalender nicht oder nur teilweise gelesen werden, steht er über den Tagen mit Grund, Prüfzeit und dem
   nächsten Schritt. Die Termine der anderen Kalender bleiben sichtbar. Ein leerer Tag heißt dann nicht, dass er frei
   ist.

Ab 10.6.3 wechselst du mit **Monat** und **Woche** die Ansicht; Datum und gewählte Kalender bleiben dabei erhalten.
Der Monat zeigt ganze Wochen, also auch die letzten Tage des Vormonats und die ersten des Folgemonats. Je Tag stehen
bis zu drei Einträge in der Tabelle. **3 weitere** oder die Tageszahl führt zur vollständigen Liste dieses Tages weiter
unten auf derselben Seite, die Kalenderwoche am Zeilenanfang und **Woche anzeigen** öffnen die Woche. Auf dem Handy siehst du statt der Tabelle
gleich die Liste der Tage.

Die Seite [Die nächsten sieben Tage](#die-nächsten-sieben-tage) bleibt der schnelle Blick auf Termine, Aufgaben und
Fristen, ohne einen Kalender abzurufen. Von dort und vom Kalendertag eines Vorschlags führt **Woche im Kalender
anzeigen** hierher.

### Einen Termin vorbereiten

Ab 10.6.5 führt **Vorbereitung öffnen** bei einem Termin im Kalender zu einer Seite mit allem, was Mailhelp genau dazu
kennt. Vor der Anzeige liest Mailhelp ihn noch einmal aus dem Kalender.

- **Termin** nennt Beginn, Ende, Zeitzone, Ort, Kalender und den Zeitpunkt der Prüfung.
- **Was hat sich geändert?** zeigt übernommene Änderungen mit altem und neuem Zeitpunkt. Offene Vorschläge, neuere
  Einladungen und Abweichungen stehen gesondert dabei und ändern den Termin nicht.
- **Noch offen** nennt Aufgaben und Antwortfristen aus den zugehörigen Mails und ihrem Vorgang.
- **Nachrichten** beginnt mit der neuesten Mail. Unter **Mögliche weitere Nachrichten** stehen Mails, deren Zuordnung
  nicht sicher ist. **Für diese Ansicht verwenden** öffnet sie nur für diesen Blick.
- **Unterlagen** führt zu Vorschau und Original der Anhänge, solange Mail und Datei gespeichert sind.

**Zurück zum Kalender** bringt dich zum selben Tag mit derselben Auswahl. Der Link zu einem Termin gilt zwei Stunden und
nur in deiner Anmeldung. Danach und nach einem Neustart öffnest du den Termin neu über den Kalender. Ist der Kalender
gerade nicht erreichbar, zeigt die Seite weder alte Uhrzeiten noch Unterlagen. Private Termine anderer haben keine
Vorbereitung.

### Kalendertag vor der Übernahme

Ab 9.12.0 steht bei jedem Terminvorschlag mit Datum im Bereich **Bearbeiten** der Link **Kalendertag ansehen**.
Die Seite liest den Tag aus dem Kalender des gewählten Ziels und ordnet den Vorschlag ein: ganztägige Einträge
zuerst, dann alle übrigen nach Uhrzeit, der Vorschlag selbst als **Dieser Vorschlag**. Überschneidet sich ein
Termin mit dem Vorschlag, steht das als Text daneben; ganztägige Termine überschneiden sich nie. Termine, die
über Mitternacht reichen, tragen „ab Vortag“ oder „bis Folgetag“. Private Termine anderer Personen erscheinen nur
als **Belegt**, ohne Titel und Ort. An den Tagen der Zeitumstellung nennt die Seite die Umstellung; eine Uhrzeit,
die es an diesem Tag nicht gibt, wird nicht stillschweigend verschoben, sondern als Hinweis genannt.

Mit **Datum**, **Uhrzeit** und – bei mehreren Zielprofilen – **Ziel** probierst du einen anderen Tag oder ein
anderes Ziel aus; **Vorschau aktualisieren** zeigt den neuen Tag, **Vortag** und **Folgetag** blättern. Die Seite
liest nur: Beim Öffnen und bei jeder Vorschau landet nichts im Kalender und nichts wird gespeichert. Unter
**Diese Angaben übernehmen** speichert **Änderung speichern** die gezeigten Werte als neue Version, die wie jede
Änderung noch deine Freigabe braucht. Konnte der Kalender nicht gelesen werden, sagt die Seite das
ausdrücklich – ein nicht gelesener Tag sieht nie wie ein freier Tag aus.

### Wischen auf dem Telefon

Beim Loslassen zählt die endgültige Fingerposition. Nach rechts bzw. links über die
Schwelle gezogen löst die angezeigte Aktion aus; normales Scrollen und ein vom
Browser abgebrochener Wisch senden nichts.

Auf dem Smartphone und Tablet wischst du nach rechts, um einen Termin oder eine
Aufgabe anzulegen, und nach links, um einen Vorschlag zu verwerfen. Die Karte folgt
deinem Finger auch schräg. **Nach rechts**
legt an (bzw. „Relevant“), **nach links** verwirft (bzw. „Irrelevant“). Unter der Karte
stehen Symbol und Wortlaut der Aktion. Ab etwa 40 % der Kartenbreite wird sie beim
Loslassen ausgelöst. Auch ein kurzer schneller Wisch reicht, wenn er mindestens die
halbe Strecke zurücklegt und in dieselbe Richtung weitergeht. Steileres Ziehen scrollt
weiter die Liste; ein Wisch vom Bildschirmrand bleibt der Systemgeste vorbehalten.

Ohne Auslösung federt die Karte zurück. Mit Auslösung fliegt sie zu einem schmalen
Ergebnisstreifen. Dieser zeigt „Wird verarbeitet …“ und wird durch das Serverergebnis
ersetzt. Lehnt der Server ab, kommt die Karte mit der Fehlermeldung zurück. Bei einer
unterbrochenen Antwort bleibt die Statusprüfung aktiv; Mailhelp sendet nichts erneut.

Braucht ein Vorschlag erst eine Klärung, erscheint rechts ein Schloss. Die Karte
bewegt sich dort wie ein Gummiband; beim Loslassen nennt ein Hinweis den Grund.
Verwerfen bleibt möglich. Ungesendeter Text sperrt beide Richtungen, bis du die
Antwort sendest oder das Feld leerst. Eingabefelder und seitlich scrollende Bereiche
behalten ihre Bedienung. Ein gewöhnlicher Tipp auf Titel, Link oder Schaltfläche
funktioniert weiterhin. Maus und breite Bildschirme ab 1024 px verwenden keine Geste.

Beim ersten Besuch bewegt sich eine vollständig sichtbare, entscheidbare Karte nach
kurzer Ruhe einmal sanft. Das löst keine Aktion aus. Die Zeile darunter erklärt die
Richtungen. „×“ (Hinweis schließen) oder der erste erfolgreiche Wisch beendet beides
auf diesem Gerät; ein bereits früher geschlossener Hinweis bleibt geschlossen.
Mit „Weniger Bewegung“ im System gibt es keine Vorführung, Neigung oder Fluganimation.
Die Karte folgt dem Finger trotzdem direkt. Ohne JavaScript bleiben die Formulare
und Schaltflächen der vollständige Bedienweg.

Auf dem Telefon liest du Titel und Absender/Zeit vor den Aktionen. Die Zahlen bei
„Offene Entscheidungen“ und „Offen“ aktualisieren sich nach der Entscheidung, auch
bei gesetzten Filtern. Nach der letzten Entscheidung erscheint „Alles erledigt“.
Rechts verblassende Filterchips lassen sich seitlich weiterschieben; der aktive
Filter wird beim Öffnen sichtbar gehalten. Erklärungen zur Relevanz findest du unter
„Was bedeuten diese Entscheidungen?“.

## Rückfragen und Widersprüche

Bei Änderungen oder Absagen eines vorhandenen Termins heißt die Schaltfläche **Bestehenden
Termin aktualisieren** bzw. **Termin absagen**. Passt eine Änderung zu mehreren Terminen, wählst
du mit „Diesen Termin meinen: …“ den richtigen.

Bringt eine weitere Mail andere Angaben zum selben Termin oder zur selben Aufgabe, nennt die
Rückfrage beide Werte und ihre Herkunft, zum Beispiel „Widerspruch bei der Endzeit:
bisher 16:30 Uhr, laut Mail „Elternabend“ vom 08.11. 19:30 Uhr. Welche Endzeit soll gelten?“.
Beide Werte stehen auf der Karte nebeneinander. Eine Schaltfläche wie „18:30 Uhr behalten“
oder „20:30 Uhr übernehmen“ setzt den Wert mit einem Klick und erzeugt eine neue Version; angelegt wird erst, wenn du diese
Version bestätigst. Für einen ganz anderen Wert änderst du den Vorschlag oder antwortest frei.
In Telegram stehen dieselben Werte in der Nachricht und als Schaltflächen darunter.

Nennt die Mail einen Wochentag, der nicht zum Datum passt (etwa Dienstag, den 19.11.2026, für einen
Donnerstag), fragt Mailhelp zuerst „Wochentag und Kalenderdatum widersprechen sich.“ Die Frage bleibt
offen, bis du den richtigen Tag nennst; eine Endzeit allein beantwortet sie nicht. Wochentage in zitierten
älteren Mails zählen dabei nicht.

### Beleglage je Angabe

Ab 10.5.0 zeigt jede Karte unter **Beleglage**, wie gut Datum, Uhrzeit und Ort eines Termins oder die Frist einer
Aufgabe durch die Mail belegt sind. In der Liste steht die Beleglage unter **Beschreibung und Beleg**, auf der Seite
des Vorschlags direkt auf der Karte.

- **✓ ausdrücklich genannt:** Der Wert steht so in der Mail, etwa *6.11.2026* oder *17 Uhr*.
- **≈ abgeleitet, nicht wörtlich im Text:** Mailhelp hat den Wert erschlossen, etwa aus „nächsten Freitag“.
- **⚠ widersprüchlich:** Die Mail nennt noch einen anderen Wert, etwa eine zweite Uhrzeit, oder zusammengeführte
  Mails widersprechen sich. Die geschlossene Karte trägt dann den Hinweis *⚠ Uhrzeit widersprüchlich*. Die Endzeit
  des Termins, das Ende einer Zeitspanne wie *13:00 bis 14:00 Uhr*, eine ersetzte Uhrzeit (*statt um 9:30 Uhr*),
  Zeitstempel mit Sekunden aus dem Kopf einer weitergeleiteten Mail und die Uhrzeiten anderer Vorschläge derselben
  Mail zählen nicht als Widerspruch.
- **– nicht genannt:** Die Angabe fehlt.
- **✎ von dir eingetragen:** Du hast den Wert geändert oder gewählt, und die Mail belegt ihn nicht allein. Ändert eine
  Korrektur nur die Uhrzeit, bleiben die Hinweise zu den anderen Angaben, wie sie waren.
- **Quelle nicht mehr lesbar:** Der Mailtext ist nicht mehr gespeichert, etwa nach Ablauf der Aufbewahrungsfrist.

Mit **Textstelle zeigen** klappst du die belegende Stelle der Mail auf, bei einem Widerspruch beide Stellen. Ist die
Quelle nicht mehr verfügbar, etwa weil die Freigabe gesendeter Nachrichten widerrufen wurde, bleibt der Hinweis
stehen, aber keine Textstelle. Mailhelp zeigt dabei keine Prozentwerte, sondern nur geprüfte Aussagen.

### Geänderte Einladungen

Ab 9.11.1 erkennt Mailhelp eine neue Fassung einer Kalendereinladung an ihrer Kennung (UID) und ihrer
Fassungsnummer (SEQUENCE). Hat Mailhelp den Termin einer früheren Fassung angelegt, wird die neue Fassung zur
Änderung genau dieses Eintrags; gibt es mehrere solche Einträge, wählst du den richtigen. Ändert die Einladung
nur einen Termin einer Serie, sucht Mailhelp genau diesen Termin anhand seines ursprünglichen Beginns – die
übrigen Termine der Serie bleiben unverändert. Eine ältere Fassung, die nach einer neueren eintrifft, ändert
nichts und erscheint als bereits vorhanden. Die Karte zeigt „Bisheriger und neuer Termin“ mit der Zeitzone des
Kalendereintrags nebeneinander. Geschrieben wird erst nach deiner Bestätigung dieser Version.

### Absagen

Ab 9.11.2 wird nur eine ausdrückliche Absage des Termins selbst zum Vorschlag, ihn im Kalender abzusagen. Steht
die Absage nur in einer zitierten älteren Mail oder schreibt jemand *Ich kann leider nicht teilnehmen*, entsteht
kein Vorschlag. Fragt die Mail nur (*Fällt der Elternabend aus?*) oder vermutet sie eine Absage, bleibt der
Vorschlag unsicher und mit einer Rückfrage offen. Sagt der Absender einer Kalendereinladung sie ab, betrifft das
genau den Eintrag, den Mailhelp für diese Einladung angelegt hat – bei einer Serie nur den abgesagten Termin.
Kommt die Absage von einem anderen Absender als die Einladung, fragt Mailhelp zuerst nach. Ist der Termin schon
abgesagt oder gelöscht, erscheint der Vorschlag als bereits vorhanden, und nichts wird ein zweites Mal gelöscht.
Unmittelbar über der Bestätigung nennt die Karte, was geschieht: welcher Eintrag mit welcher Zeit und Zeitzone
abgesagt wird, bei einer Serie „Nur dieser Termin der Serie“, und dass kein anderer Eintrag geändert wird.
Eine Anweisung in der Mail, etwas automatisch zu löschen, ersetzt deine Bestätigung nicht.

### Videolink für einen bestehenden Termin

Steht ein Online-Termin schon ohne Einwahllink im Kalender und liefert eine spätere Mail den Link,
legt Mailhelp keinen zweiten Termin an. Die Karte zeigt „Bestehenden Termin aktualisieren:
Videolink ergänzen“ mit dem Link; erst **Bestehenden Termin aktualisieren** schreibt ihn in die
Beschreibung des vorhandenen Termins. Titel, Zeiten, Teilnehmer und deine Notizen bleiben unverändert.
Hat der Termin schon einen anderen Konferenzlink, fragt Mailhelp, welcher gelten soll; der alte Link
wird nur nach deiner Auswahl und Bestätigung ersetzt. Ist derselbe Link schon da, bleibt es beim
Hinweis „Bereits vorhanden“. Als Konferenzlink gelten nur Adressen bekannter Anbieter wie Zoom,
Microsoft Teams, Google Meet oder Webex, keine Anmelde- oder Veranstalterseiten.

Ein Vorschlag, den eine ältere Version schon als vorhanden abgeschlossen hat, obwohl er einen Link
enthält, bietet **Mit Kalender erneut abgleichen** an. Das vergleicht den Link mit dem aktuellen
Kalender und erzeugt höchstens eine neue Version, die du separat bestätigst.

## Vorschlagsabgleich

Hält Mailhelp zwei Vorschläge für dieselbe Sache oder bringt eine Mail Zusatzangaben zu einem bestehenden Vorschlag,
entscheidest du im **Vorschlagsabgleich** (`/abgleich`):

- **Zu diesem Eintrag hinzufügen:** Fügt die Angaben aus dem einen Vorschlag zum bestehenden Eintrag hinzu. Es entsteht kein zweiter Eintrag; den ergänzten Vorschlag bestätigst du danach unter Offen.
- **Als eigenen Vorschlag behalten:** Beide bleiben getrennte Vorschläge unter Offen.
- **Dauerannahme übernehmen:** Merkt sich eine feste Zuordnungsregel für künftige Vorschläge.

Hat Mailhelp die Zuordnung selbst zur Prüfung vorgelegt, ist die empfohlene Schaltfläche hervorgehoben.

### Korrekturen und Widersprüche zwischen Mails

Ab 10.3.2 übernimmt Mailhelp eine ausdrückliche Korrektur – etwa *Korrektur: Dienstag 11 Uhr* auf *Montag
10 Uhr* – in den bestehenden Vorschlag, wenn sie eindeutig zugeordnet ist: im selben Mailverlauf, vom selben
Absender und zu genau einem passenden Vorschlag. Die Karte zeigt dann unter **Korrigiert durch eine spätere Mail**
für Zeit, Frist, Ort oder Videolink den bisherigen und den neuen Wert, jeweils mit der Mail, aus der er stammt.
Wie jede Änderung entsteht eine neue Fassung, die du erneut freigibst.

Kommt die Korrektur von einem anderen Absender oder passt sie zu mehreren Vorschlägen, ändert Mailhelp nichts
und legt sie zur Entscheidung vor (Vorschlagsabgleich oder Widerspruch mit beiden Werten und Quellen). Zitiert
eine spätere Mail nur den alten Text, gilt das nicht als neue Angabe; die Korrektur bleibt bestehen. Steht der
Termin schon im Kalender, wird daraus ein Änderungsvorschlag, und der Kalendereintrag ändert sich erst nach
deiner neuen Bestätigung. Gleichnamige Termine an verschiedenen Tagen bleiben getrennt.

### Ähnliche Termine im Kalender

Ab 9.12.1 erkennt Mailhelp einen Termin auch dann im Kalender, wenn er dort anders heißt – etwa *Infoabend für
Eltern der 5b* und *Elternabend Klasse 5b*. Zuerst zählt wie bisher, was eindeutig ist: ein schon über Mailhelp
angelegter Termin, dieselbe Einladung oder derselbe Titel. Findet sich so nichts, vergleicht Mailhelp die
Termine desselben Tages: ähnlicher Titel, gleiche Klasse oder Gruppe, Uhrzeit, Ort, ob der Absender der Mail am
Termin teilnimmt und ob der Termin aus einer früheren Mail desselben Verlaufs angelegt wurde. Termine anderer
Tage werden nie verglichen; gleichnamige Termine verschiedener Wochen bleiben getrennt, ebenso *Elternabend 5b*
und *Elternabend 7a*.

Die Karte nennt den gefundenen Termin und jeden Grund, etwa „ähnlicher Titel“ und „gleiche Uhrzeit“. Ein
solcher Treffer schließt nichts ab: Bevor etwas angelegt wird, fragt Mailhelp im Web und in Telegram nach.
**Trotzdem anlegen** legt den Termin neu an, **Schon im Kalender** vermerkt ihn als erledigt, ohne etwas
anzulegen.

### Erinnerung vor dem Termin

Ab 9.12.2 schlägt Mailhelp für jeden neuen Termin eine Erinnerung passend zur Art des Termins vor und nennt auf
der Karte den Grund: drei Stunden vor Reisen, eine Stunde vor Arztterminen, Ämtern und Prüfungen, 30 Minuten vor
Schulterminen, zehn Minuten vor Videoterminen. Nennt die Mail den Termin wichtig, kommt die Erinnerung doppelt so
früh, mindestens eine Stunde vorher. Die für das Ziel eingestellten Minuten der Kalendererinnerung gelten als
kürzester Vorlauf; ist „Kalendererinnerung hinzufügen“ ausgeschaltet, schlägt Mailhelp keine vor. Ganztägige Termine
erinnern am Vortag um 18:00 Uhr Ortszeit.

Im Bearbeitungsbereich der Karte wählst du unter „Erinnerung“ einen anderen Vorlauf, „Keine Erinnerung“ oder
wieder den „Vorschlag von Mailhelp“. Wie jede Änderung entsteht dabei eine neue Fassung, die du erneut freigibst;
die frühere Freigabe gilt nicht mehr. Ändert Mailhelp einen Termin, der schon im Kalender steht, bleibt dessen
Erinnerung, wie sie ist („Erinnerung: bleibt wie im Kalender“), damit sie nicht doppelt erscheint.

### Teilschritte einer Aufgabe

Ab 9.12.3 lässt sich eine umfangreiche Aufgabe in Teilschritte gliedern. Im Bearbeitungsbereich einer Aufgabe
führt „Teilschritte bearbeiten“ zu einer eigenen Seite: Dort änderst du die Hauptaufgabe und jeden Teilschritt
mit der Stelle der Mail, aus der er stammt („Quelle in der Mail“). Ein leerer Text entfernt einen Teilschritt,
„Neuer Teilschritt“ fügt einen hinzu. Zählt die Beschreibung der Aufgabe mehrere Punkte auf, schlägt Mailhelp sie
als Teilschritte vor; erst Speichern übernimmt sie. Wie jede Änderung entsteht eine neue Fassung, die du erneut
freigibst – eine geänderte Liste macht die frühere Freigabe ungültig.

Ab 10.5.1 erkennt Mailhelp Teilschritte auch im Fließtext: Reiht ein Satz mehrere Tätigkeiten aneinander –
etwa *Formular ausfüllen, unterschreiben lassen und bis Freitag abgeben* –, schlägt schon die Analyse sie als
Teilschritte vor. Das geschieht nach festen Regeln ohne zusätzlichen Modellaufruf; eine einfache Aufgabe bleibt
ungeteilt, und ein Schritt, der schon in einer Aufzählung steht, kommt nur einmal vor. Ein Teil, der nur die
Aufgabe selbst wiederholt oder nur sagt, sie zu erledigen (*fristgerecht erledigen*), ist kein Teilschritt. Vor der Freigabe nennt die
Karte, wie der Zieldienst die Schritte anlegt. Höchstens 20 Schritte werden übernommen; die Karte nennt die Zahl
der übrigen. „Alle Teilschritte verwerfen“ auf der Seite der Teilschritte entfernt die Liste, die Aufgabe selbst
bleibt.

Google Tasks und Todoist legen die Teilschritte als Unteraufgaben unter der Hauptaufgabe an, einen nach dem
anderen. Microsoft To Do, CalDAV-Listen und Notion kennen keine Unteraufgaben; dort stehen die Teilschritte als
Liste im Text der Aufgabe. Die Seite zeigt dafür unter „Vorschau beim Anbieter“, wie die Aufgabe dort aussieht.

Bricht die Verbindung oder Mailhelp mittendrin ab, prüft Mailhelp beim nächsten Durchlauf zuerst, welche
Teilschritte schon beim Anbieter stehen, und legt nur die fehlenden an – solange deine Freigabe noch gilt. Ein
Teilschritt, dessen Anfrage den Anbieter vielleicht erreicht hat, wird nur gesucht und nie ein zweites Mal
gesendet. Telegram meldet, wie viele Teilschritte angelegt sind.

## Nach dem Anlegen

Bei einem verschobenen Google-Termin öffnest du in der Vorschlagsansicht **Terminänderung zurücknehmen**. Vergleiche den vorherigen Stand mit der zuletzt geprüften Änderung und der Korrektur. Erst **Diese Korrektur bestätigen** gibt den Schreibzugriff frei. Die Frist entspricht der für das Entfernen einer Neuanlage. Bei unklarer Antwort liest **Rücknahme prüfen** den Termin erneut. Hat sich der Termin inzwischen geändert, prüfe ihn beim Anbieter. Das gilt auch für Löschungen und Änderungen ohne sicheren Vorzustand.

Mailhelp ruft jeden geschriebenen Eintrag frisch beim Anbieter ab. Was die jeweilige Anzeige für deine Eintragung bedeutet, siehst du hier.

| Anzeige | Bedeutung |
| --- | --- |
| Gespeichert – Eintrag wird geprüft | geschrieben, Kontrollabruf läuft |
| Angelegt und geprüft | der Anbieter zeigt den Eintrag mit den bestätigten Angaben |
| Eintragung noch nicht bestätigt | nicht auffindbar oder Abruf nicht möglich; der Grund steht dabei |
| Eintrag vorhanden, Angaben weichen ab | Tabelle „Bestätigt / Beim Anbieter“ |
| Kalenderdatei bereitgestellt – Übernahme in den Kalender nicht prüfbar | per Telegram gesendete Datei |

**Erneut prüfen** liest nur noch einmal; Mailhelp ändert, repariert oder wiederholt nie eine
Anlage.

### Angelegte Einträge wieder entfernen

Hast du einen Vorschlag versehentlich bestätigt oder hat sich der Anlass erledigt, kannst du den
Eintrag innerhalb einer Frist (standardmäßig 10 Minuten nach dem Anlegen, einstellbar über
`targets.removal_window_minutes`) wieder aus dem Kalender oder der Aufgabenliste löschen:

- **Weboberfläche:** Auf der Ergebniskarte („Deine Aktion“) und auf der Vorschlagsdetailseite
  erscheint während der Frist die Schaltfläche **Eintrag wieder entfernen**. Sie führt auf eine
  Bestätigungsseite, die Titel, Zeit und Ziel anzeigt. Mit **Eintrag wirklich entfernen** wird der
  Eintrag beim Anbieter gelöscht; **Abbrechen** führt ohne Änderungen zurück. Nach Ablauf der Frist
  erscheint stattdessen der direkte Link zum Anbieter („Im Kalender öffnen“ bzw. „Aufgabe öffnen“).
- **Telegram:** Unter der Meldung „✅ Angelegt …“ erscheint die Schaltfläche **Wieder entfernen**.
  Ein Klick fragt nach („Wirklich entfernen: …?“ mit „Ja, entfernen“ und **Abbrechen**).
- **Sicherheit:** Wurde der Eintrag beim Anbieter inzwischen von Hand geändert (z. B. durch ein
  Familienmitglied), verweigert Mailhelp das Löschen, um fremde Änderungen zu schützen.
- **Verlauf:** Ein entfernter Vorschlag wird im Verlauf und unter „Zuletzt erledigt“ als
  **Wieder entfernt** gekennzeichnet und zählt in der Annahmequote nicht als angenommen.

## Wiedervorlage und Erinnerungsstufen

Unter **Wiedervorlage** (`/wiedervorlage`) erinnert Mailhelp an offene Mails, Aufgaben und Termine nach
deinen Regeln. Eingeschaltet wird das unter **Einstellungen → Benachrichtigungen → Wiedervorlage**
(Standard aus).

- **Regeln:** Je Art (Mail, Aufgabe, Termin) und Wichtigkeit (normal, wichtig) legst du Stufen fest, etwa
  `2d@09:00, 0d@09:00`: zwei Tage vorher und am Fälligkeitstag jeweils um 9 Uhr. `-1d@09:00` erinnert am
  Tag danach erneut, solange nichts erledigt ist. Höchstens vier Stufen.
- **Kanäle und Ruhezeiten:** Die Kategorie **Wiedervorlagen** unter **Einrichtung → Benachrichtigungen**
  bestimmt Telegram und Web-Push. In der Ruhezeit wartet die Erinnerung bis zu ihrem Ende.
- **Vorschau:** Jede offene Zeile nennt Datum, Uhrzeit und Stufe der nächsten Erinnerung.
- **Einzelne Vorgänge:** **Stufen speichern** ersetzt die Regel nur für diesen Vorgang, **Regel verwenden**
  kehrt zurück, **Keine Erinnerung** stellt sie ab. **Erledigt** beendet weitere Erinnerungen; **Wieder öffnen**
  macht das rückgängig.
- **Mails:** Auf der Mailseite setzt **Wiedervorlage** ein Datum, optional eine Uhrzeit, und die Wichtigkeit.
- **Nur lokal:** Wiedervorlagen sind Erinnerungen von Mailhelp. Sie legen nie einen Eintrag im Kalender oder
  in der Aufgabenliste an; dafür gilt weiter die ausdrückliche Bestätigung.
- **Andere Geräte:** Wurde eine Wiedervorlage inzwischen auf einem anderen Gerät geändert, lehnt Mailhelp die
  Aktion ab und zeigt den neuen Stand.
- **Verschobene Termine:** Ändert sich ein Datum, plant Mailhelp neu; Erinnerungen für das alte Datum
  entfallen. Nach einem Neustart wird nichts doppelt gesendet.

## Vorgänge

Ein Vorgang (ab 10.4.0) bündelt Mails, Aufgaben, Termine und Vorschläge eines Anlasses, etwa Elternbrief,
Formularhinweis und Ausflug einer Klassenfahrt. Die Übersicht erreichst du über **Alle Vorgänge** am Ende der
Karte **Heute** (`/vorgaenge`).

- **Vorschläge:** Mails desselben Gesprächs, die noch zu keinem Vorgang gehören, stehen unter **Vorschläge zum
  Zusammenführen**. **Als Vorgang übernehmen** legt den Vorgang mit diesen Mails und ihren offenen oder
  übernommenen Aufgaben und Terminen an, **Nicht vorschlagen** blendet den Vorschlag aus, bis eine weitere Mail
  zum Gespräch kommt.
- **Auf der Mailseite:** Die Karte **Vorgang dieser Mail** nennt den Vorgang oder bietet **Neuen Vorgang
  anlegen** und **Zu Vorgang hinzufügen** an. Ein Vorgang enthält nur Mails eines Postfachs.
- **Überblick:** Je Vorgang stehen **Nächste Frist** (die früheste offene Aufgabe oder Rückmeldung),
  **Nächster Termin**, **Zuständigkeit** und **Offene Punkte** oben, darunter unter **Zugehörig** alles
  mit seinem eigenen Stand. Ist eine Aufgabe unter **Wiedervorlage** erledigt, fällt ihre Frist weg; Termine bleiben
  sichtbar.
- **Eigene Zustände:** Bestätigen, Ändern und Erledigen geschieht wie bisher beim Vorschlag, beim Termin oder
  unter **Wiedervorlage**. Der Vorgang selbst legt nichts an und verschickt nichts.
- **Korrigieren:** Unter **Vorgang ändern** benennst du den Vorgang um, verschiebst gewählte Elemente mit
  **Trennen** in einen neuen Vorgang, führst zwei Vorgänge mit **Zusammenführen** zusammen oder löst ihn mit
  **Vorgang auflösen** auf. **Zuordnung lösen** nimmt ein einzelnes Element heraus. Dabei wird kein Termin
  gelöscht, kein Vorschlag geändert und keine Erinnerung verschickt.
- **Woche:** In der Siebentageübersicht trägt eine Frist den Zusatz *Vorgang: …*; der Vorgang fügt keine
  eigene Zeile hinzu, die Frist steht also nur einmal da.
- **Andere Geräte:** Wurde inzwischen auf einem anderen Gerät etwas geändert, lehnt Mailhelp die Aktion ab
  und zeigt den neuen Stand. Wird eine Mail nach der Aufbewahrungsfrist gelöscht, verschwindet sie aus ihrem
  Vorgang.

## Projekte

Ein Projekt (ab 10.4.1) fasst mehrere Vorgänge eines Postfachs zusammen, die dieselbe Projektnummer, dasselbe
Aktenzeichen oder dieselbe Auftragsnummer tragen. Die Übersicht erreichst du über den Link **Projekte** auf der
Seite der Vorgänge (`/projekte`).

- **Vorschläge:** Steht dieselbe Nummer mit Bezeichnung (etwa *Projekt-Nr. 2026-117* oder *Az. 4 C 12/26*) in
  Betreff oder Text von Mails aus zwei oder mehr Vorgängen, erscheint sie unter **Projektvorschläge**, mit den
  Mails, in denen sie steht. Gleiche Absender und Themen werden als Beleg dazu genannt, ergeben allein aber keinen
  Vorschlag; ein Vorgang desselben Absenders mit anderer Nummer bleibt getrennt.
- **Bestätigen oder ablehnen:** Unter **Name des Projekts** vergibst du den Namen und bestätigst mit **Als
  Projekt bestätigen**. **Nicht vorschlagen** blendet den Vorschlag aus, auch nach einem Neustart, bis ein weiterer
  Vorgang oder eine weitere Mail mit der Nummer hinzukommt.
- **Überblick:** Je Projekt stehen **Referenz**, **Nächste Frist** und **Nächster Termin** über alle Vorgänge (mit
  dem Vorgang in Klammern) und **Offene Punkte** oben, darunter **Vorgänge des Projekts** und **Quellen**. Alles
  wird aus den aktuellen Vorgängen abgeleitet: Löst du eine Mail aus ihrem Vorgang oder wird sie gelöscht,
  verschwindet sie auch aus den Quellen und Fristen des Projekts.
- **Korrigieren:** **Aus Projekt lösen** nimmt einen Vorgang heraus; er wird nicht erneut vorgeschlagen, solange
  sich seine Belege nicht ändern. Unter **Weitere Vorgänge mit dieser Referenz** stehen Vorgänge ohne Projekt mit
  derselben Nummer: **Zum Projekt hinzufügen** oder **Nicht zuordnen**. Unter **Projekt ändern** benennst du das
  Projekt um (**Name speichern**), fügst einen beliebigen Vorgang hinzu (**Vorgang hinzufügen**) oder löst es auf
  (**Projekt auflösen**).
- **Grenzen:** Ein Projekt enthält nur Vorgänge eines Postfachs und zeigt nie etwas aus einem anderen. Es ändert
  keinen Vorgang, keinen Vorschlag und keinen Termin und verschickt keine Erinnerung. Die Seite des Vorgangs nennt
  sein Projekt.

## Mails nachlesen und Verlauf

Unter **Verarbeitung über alle Versuche** findest du die letzten 50 Versuche mit Dauer, Ergebnis und Hinweisen auf wiederverwendete Analysen. Nach Ablauf der Aufbewahrungsfrist können Details fehlen.

**Mails** listet alle verarbeiteten Mails. Die Mailseite zeigt „So wurde diese Mail
verarbeitet“ mit jedem Schritt und seinem Ergebnis. Hat Mailhelp etwas übersehen, startet
**Aufgabe oder Termin übersehen?** eine gezielte Nachanalyse (**Erneut analysieren**, begrenzt
durch ein Tageslimit). Neue Befunde übernimmst du mit **Ergebnis übernehmen** als unbestätigte
Vorschläge; **Nachanalyse abbrechen** beendet eine laufende.

Gehört eine Mail zu einem Gespräch, zeigt ihre Seite ab 9.11.0 die Karte **Mailverlauf** mit allen
gespeicherten Mails dieses Gesprächs in der Reihenfolge ihres Eingangs. Jeder Eintrag führt zu seiner Mail und
nennt, warum er dazugehört („Antwort auf“, „Verweist auf“ oder – bei einer Antwort ohne entsprechende
Kopfzeilen – „Gleicher Betreff und Absender wie“). Darunter steht, was diese Mail selbst geschrieben hat;
zitierter Text erscheint nur bei der Mail, von der er stammt. Zwei Gespräche mit gleichem Betreff bleiben
getrennt, Mails anderer Postfächer gehören nie dazu, und eine gelöschte Mail verschwindet samt ihrem Text aus
dem Verlauf – auch aus Antworten, die sie zitiert haben. Ein Verlauf zeigt höchstens 50 Mails, die zeitlich
nächsten.

**Gesendete Nachrichten im Verlauf (ab 10.3.0):** Unter **Postfächer → Postfach → Verlauf** wählst du den
**Gesendet-Ordner** und gibst ihn mit **Gesendete Nachrichten für Verlauf und Analyse freigeben** ausdrücklich
frei; ohne Freigabe bleiben gesendete Mails draußen. Mailhelp liest den Ordner nur, beim nächsten Abruf, und
übernimmt nur Nachrichten von deinen eigenen Adressen (IMAP-Benutzername und Aliase). Entwürfe zählen nicht,
der Ordner darf weder ein gelesener Ordner noch der Entwurfsordner sein. Im Mailverlauf erscheint eine solche
Nachricht als **Eigene Antwort** an ihrer Stelle; liegt dieselbe Nachricht (gleiche Message-ID) in einem
zweiten Ordner, gibt es nur einen Eintrag. Nimmst du die Freigabe zurück, verschwinden die Nachrichten sofort
aus dem Verlauf, und Mailhelp löscht seine Kopien beim nächsten Abruf. Gespeichert werden Kopfzeilen,
Empfänger, Betreff und der eigene Text ohne Zitate, höchstens 2000 Nachrichten der letzten 365 Tage; die
Datenschutzübersicht nennt das unter **Gesendete Nachrichten**. Mailhelp sendet, verschiebt oder markiert
dabei nichts.

**Verlauf in der Analyse (ab 10.3.1):** Die Analyse einer Mail kann die früheren Beiträge ihres Gesprächs
berücksichtigen – in Reihenfolge, ohne wiederholte Zitate und je Beitrag mit der Angabe, ob er von dir oder von
einer anderen Person stammt. Das geschieht nur in Schritten, deren Promptvorlage den Verlauf erklärt; die
Postfachseite sagt unter **Verlauf**, ob das schon der Fall ist. Stammt der Beleg eines Vorschlags aus einem
früheren Beitrag, nennt die Karte unter **Beleg aus dem Verlauf** „Eigene Nachricht vom …“ oder „Nachricht einer
anderen Person vom …“ mit Link zum Verlauf. Die Karte **Mailverlauf** zeigt, wie viele frühere Beiträge die
Analyse erhielt, wie viele wegen der Grenze für den Modellkontext außen vor blieben (höchstens 30 Beiträge und
8000 Zeichen) und ob Nachrichten fehlen, auf die sich der Verlauf bezieht („Lücke“). Ändert sich eine Quelle
oder wird die Freigabe gesendeter Nachrichten zurückgenommen, verwendet Mailhelp kein früheres Ergebnis wieder.

**Nach dem Widerruf (ab 10.3.3):** Stammt der Beleg eines Vorschlags aus einer deiner gesendeten Nachrichten und
nimmst du die Freigabe zurück, zeigen Vorschlagskarte, Telegram-Nachricht, Vorschlagsabgleich und Antworten zu
Fragen ans Mailarchiv statt der Stelle den Hinweis *Beleg aus einer eigenen gesendeten Nachricht – ausgeblendet,
weil sie nicht mehr freigegeben ist*; der Verweis auf die Nachricht entfällt. Eine schon gegebene Antwort zum
Mailarchiv verschwindet, sobald sich die Freigabe ändert. Neue Analysen erhalten die Nachricht nicht mehr. Gibst
du den Ordner wieder frei, erscheint die Stelle erst wieder, wenn Mailhelp die Nachricht erneut gelesen hat.
Titel und Beschreibung eines Vorschlags bleiben stehen; verwirf den Vorschlag, wenn auch sie nicht mehr
sichtbar sein sollen. Schon zugestellte Telegram-Nachrichten kann Mailhelp nicht zurückholen.

Im **Verlauf** findest du jede Änderung und Entscheidung mit ihrer Version. Du kannst nach Begriffen,
Status und Art filtern, unter **Mehr Filter** auch nach Ereignis und Zeitraum.

## Lernmodus (Lernfunktion)

Der Lernmodus hilft, Themen und Filter einzurichten: Mailhelp liest eine Auswahl vorhandener
Mails, ordnet sie frei ein und schlägt daraus Themen, Ausschlussthemen, zu ignorierende Absender
und zusätzliche Abrufordner vor. Er liest nur: Das Postfach wird nicht verändert, und es entstehen
keine Termine oder Aufgaben. Übernommen wird erst, was du ausdrücklich bestätigst.

Alle Lernfunktionen liegen unter **Lernen** (`/lernen`). Die Lernübersicht zeigt drei Karten mit
Zweck, aktuellem Stand und Kennzahlen: **Aus dem Postfach lernen** (der Lernlauf unten),
**Aus Entscheidungen lernen** (Regeln aus deinen bisherigen Entscheidungen verbessern, siehe
[Aus Entscheidungen lernen](#aus-entscheidungen-lernen)) und **Vorschläge** (Annahmequote messen nach Art, Thema und Absender, siehe [Annahmequote messen und verbessern](#annahmequote-messen-und-verbessern)). Das Öffnen der Übersicht oder einer
Karte startet nichts und verbraucht nichts. Die Themen selbst werden unter Einstellungen → Themen
verwaltet.

### Lernlauf in der Weboberfläche starten

1. In der Navigation unter **Verwaltung** die Seite **Lernen** öffnen (`/lernen`) und
   „Aus dem Postfach lernen öffnen“ wählen (`/lernen/postfach`). Die Übersicht startet nichts.
2. Unter **Neuer Lernlauf** im Schritt „1. Postfach und Ordner“ das **Postfach** wählen und die
   **Ordner laden** wählen. Die gespeicherten Ordner dieses Postfachs ankreuzen; weitere
   Ordner sind unter **Weitere Ordner (ein Name je Zeile)** möglich. Das Laden startet
   keinen Mailabruf und funktioniert ohne JavaScript. Im Schritt „2. Umfang“ die
   **Anzahl Mails** (1–1000, vorbelegt 20) angeben.
3. Im Schritt „3. Kosten und Budget“ **Preisobergrenze USD je Million Tokens** und **Budget USD** angeben. Die Preisobergrenze ist
   deine Annahme; aktuelle Modellpreise einschließlich Ausgabe und Reasoning selbst prüfen.
4. **Schätzung anzeigen** wählen. Mailhelp nennt die typische Schätzung und den ungünstigsten
   Fall in Tokens und USD. Reicht das Budget nicht, steht dort der nötige Mindestbetrag.
   Postfach, Ordner, Anzahl, Preis und Budget bleiben im Formular erhalten. Die aufgeführten
   Modelle stammen aus der Konfiguration; die Preisobergrenze bleibt deine manuelle Annahme.
5. **Lesenden Lernlauf kostenpflichtig starten** wählen. Für 20 Mails reicht je nach Modell
   typischerweise ein Budget von etwa 1 USD.

Während des Laufs zeigt die Seite „Läuft: … Mails geprüft, … Fehler“. Mit **Pausieren**,
**Fortsetzen** und **Abbrechen** steuerst du ihn. Das Budget wird vor jedem KI-Aufruf geprüft;
der Lauf hält an, bevor es überschritten würde. Wurde die Konfiguration seit dem Start geändert,
lässt sich der Lauf nicht fortsetzen; ein neuer Lernlauf ersetzt ihn.

### Lernen in einer Kundeninstanz

In einer vom Betreiber geführten Kundeninstanz (Kundenmodus, ab 8.7.4) zählt der Lernlauf in
Punkten statt in Geld. Modelle und Abrechnung legt der Betreiber fest; du siehst sie nicht.

1. Postfach, Ordner und Anzahl wie oben wählen. Im Schritt „3. Punktegrenze“ die
   **Punktegrenze für diesen Lauf** angeben (ganze Zahl von 1 bis 10.000.000). Die Grenze ist kein
   Guthaben, sondern die Obergrenze dieses einen Laufs.
2. **Schätzung anzeigen** wählen. Mailhelp nennt den geschätzten Verbrauch und den ungünstigsten
   Fall in Punkten. Reicht die Grenze nicht, steht dort die nötige Mindestzahl an Punkten.
3. **Lesenden Lernlauf starten (verbraucht Punkte)** wählen. Ändert der Betreiber zwischen
   Schätzung und Start die Bewertung, wird der Start abgelehnt; die Schätzung erneut anzeigen.

Während des Laufs stehen reservierte und tatsächlich verbrauchte Punkte auf der Seite; Aufrufe, deren
Verbrauch noch nicht feststeht, werden gezählt und genannt. Der Lauf hält an, bevor er die Grenze
überschreiten würde. Nach der Übernahme gelten neue Themen ab der nächsten Analyse, neue Abrufordner
beim nächsten Start; ein Neuladen durch dich ist nicht nötig. Den Verbrauch zeigt auch die Seite
„Verbrauch“ unter „Aus dem Postfach lernen“. Hat der Betreiber Lernen noch nicht
eingerichtet, sagt die Seite das und bietet keinen Start an. Die Eingabetaste in einem Feld des
Formulars zeigt die Schätzung (ab 8.7.6).

In einer Kundeninstanz zeigt die Navigation ab 8.7.6 nur Seiten, die du nutzen darfst: Offen,
Mails, Verlauf, Verbrauch, Einstellungen, Lernen und Geräte. „Einstellungen“ führt zu deinen
Bereichen (Postfächer, Zielprofile, Themen, Absender-Regeln, Benachrichtigungen, Lernen,
Verbrauch, Geräte, Web-Passwort). Zugangsdaten, Modelle, Diagnose und Betrieb verwaltet der
Betreiber; Verweise darauf entfallen auf deinen Seiten.

Ab 8.7.7 stehen dir auch Tätigkeitsberichte zur Verfügung. Ihre Schätzung und die Nachanalyse einer
Mail nennen den Verbrauch in Punkten; den tatsächlichen Verbrauch zeigt „Verbrauch“ unter
„Tätigkeitsberichte“. Für Notion-Ziele kannst du Datenquelle und Eigenschaften selbst auswählen;
danach geht es zurück zu „Zielprofile“.

Die Hilfe zeigt dir ab 8.7.8 nur die Abschnitte, die für deine Nutzung gelten; Kapitel über
Server, Zugangsdaten und Abrechnung verwaltet der Betreiber. Auch der Hilfschat stützt
sich nur auf diese Abschnitte.

### Ergebnis prüfen und übernehmen

Nach dem Lauf zeigt **Themen, Ausschlüsse und Belege** je Vorschlag Titel, Beschreibung, die
Belege aus den Mails und die Absender:

- **Übernahme:** **Nicht übernehmen**, **Thema** (relevant, `topics.yaml`) oder **Ausschlussthema**
   (irrelevant, `irrelevant_topics.yaml`).
- **Für alle Postfächer** übernimmt das Thema global statt nur für das gewählte Postfach.
- **Absender bei Ausschlussthema ignorieren** setzt bei einem Ausschlussthema die Absender
   zusätzlich auf die Liste der ignorierten Absender (`irrelevant-senders.json`).
- **Auswahl als Entwurf speichern** merkt die Entscheidung je Vorschlag.

Unter **Zusätzliche Abrufordner** wählst du Ordner aus, die künftig mit abgerufen werden
(**Ordnerauswahl speichern**). Erst **Ausgewählte Themen, Filter und Ordner ausdrücklich
übernehmen** schreibt alles gemeinsam in die Konfiguration; **Verwerfen** verwirft das Ergebnis.
Danach **Konfiguration neu laden** wählen, damit der Mailabruf die neuen Themen verwendet.

### Lernmodus im Terminal und Einstellungen

Alternativ läuft der Lernmodus interaktiv im Terminal. Dieser Befehl liest 20 Mails und fragt
die Themen nacheinander ab:

```sh
mailhelp --learn 20 --mailbox 1 --config-directory .
```

Bei mehreren
Postfächern ist `--mailbox NUMMER` oder `--mailbox alle` nötig. In Docker ist dafür
`compose.learn.yaml` mit schreibbarer Konfiguration vorgesehen.

Unter **Einstellungen → KI und Auswertung** stehen dazu `learning.parallel_llm_calls`
(gleichzeitige KI-Aufrufe im Lernmodus, Standard 4) und `learning.decision_llm_content`.

### Lernbestand

Unabhängig vom Lernmodus legt Mailhelp jede manuelle Entscheidung über einen Vorschlag mit Mail,
KI-Ergebnissen, ursprünglichem und entschiedenem Vorschlag im Lernbestand ab
(`data/<Betriebsart>/learning/decisions.jsonl`). Er ist das Material für
[Aus Entscheidungen lernen](#aus-entscheidungen-lernen); Mailhelp ändert dadurch nicht
selbständig seine Themen oder Entscheidungen, sondern nur nach deiner Freigabe und Bestätigung. Vollständige
KI-Anfragen und -Antworten kommen nur mit `learning.decision_llm_content` hinzu. Die
Aufbewahrung regelt `retention.decision_learning_days` (Standard unbegrenzt).

### Aus Entscheidungen lernen

Das Regellernen findest du unter Lernen: „Aus Entscheidungen lernen öffnen“ wählen
(`/lernen/entscheidungen`). Auch
die Themenverwaltung (Einstellungen → Themen) verlinkt diese Seite. Diese Funktion verwendet die
bereits protokollierten Entscheidungen; sie ruft keine Mails ab. Die Funktion benötigt den
Promptblock `decision_rule_learning` in `prompts.yaml`. Bei älteren Installationen den Block
aus dem mitgelieferten Beispiel übernehmen und die Promptkonfiguration wie üblich neu laden.

1. Unter „Welche Entscheidungen?“ wählen: **Nur neue Entscheidungen seit der letzten Analyse**
   (Standard, höchstens 100) oder **Alle bisherigen verwertbaren Entscheidungen** (höchstens 500,
   mehr Belege und höhere Kosten). Hinter jeder Option steht die aktuelle Anzahl. Gibt es keine
   neuen, „Alle bisherigen“ wählen. Den Hinweis zur Datenübertragung und möglichen Kosten lesen. Nur nach Ankreuzen der
   ausdrücklichen Freigabe „Entscheidungen analysieren“ wählen. Begrenzte Auszüge und
   Korrekturen werden an den aktiven KI-Anbieter übertragen. Ohne Freigabe erfolgt kein Aufruf.
2. Nach Abschluss oben die Zusammenfassung lesen; die Links springen zu den einzelnen
   Vorschlägen. Sie nennt auch, wie viele gleichartige Ablehnungen nur als Anzahl an die KI
   gingen. In jeder Karte zeigt „Bisherige Regel und Vorschlag“ nur die geänderten Felder;
   neue und entfernte Beispiele sind mit „+ neu“ und „− entfernt“ markiert, unveränderte Felder
   öffnet „Unveränderte Felder anzeigen“. „Entscheidungsbelege“ listet Betreff, Entscheidung und Datum; der
   Auszug öffnet sich mit „Auszug anzeigen“. Eine abgelehnte Aufgabe macht
   ihre Mail nicht automatisch irrelevant; „bereits erledigt“ bleibt ein positives Beispiel.
3. Name, Beschreibung, Beispiele, Ausschlüsse und Aktivierung bei Bedarf ändern. Beispiele
   und Ausschlüsse stehen einzeln je Zeile. Vorhandene Themen-IDs und Postfachbereiche bleiben
   stabil. Optional unter „Vollständiges Themen-YAML bearbeiten (optional)“ ein vollständiges
   Thema eintragen; dieses ersetzt dann die Feldwerte.
4. In jeder Karte unter „Entscheidung zu diesem Vorschlag“ **Übernehmen**, **Verwerfen – nicht
   wieder vorschlagen** oder **Offen lassen** (Standard) wählen. Die Leiste am unteren Rand zählt,
   wie viele übernommen und wie viele verworfen werden. **Ausgewählte Änderungen prüfen** wählen. Der gesonderte
   Vergleich **Bearbeitete Änderungen prüfen** zeigt genau deine Feld- oder YAML-Änderungen.
   Erst dort **Ausgewählte Regeländerungen ausdrücklich bestätigen** ankreuzen und
   **Geprüfte Änderungen übernehmen** wählen. „Weiter bearbeiten“ öffnet die Bearbeitung;
   anschließend erneut prüfen. Ein neuer Prüfstand ersetzt den vorherigen. Ohne Auswahl oder
   bei ungültigem YAML/Schema wird nichts übernommen. Die Eingaben bleiben zur Korrektur stehen. Bei extern
   geänderten Dateien den Konflikt klären und eine neue Analyse des aktuellen Standes starten.
5. Bei „Analyse fehlgeschlagen“ steht die Ursache darunter. Nach „am Ausgabelimit
   abgeschnitten“ hat Mailhelp bereits einen zweiten, verkleinerten Versuch gemacht. Später
   erneut versuchen oder „Nur neue Entscheidungen“ wählen. Im KI-Protokoll stehen dazu
   Tokenverbrauch und Länge der abgeschnittenen Antwort.
6. Bei unterbrochenem Schreiben nach Anmeldung „Übernahme abschließen“ ausdrücklich bestätigen.
   Mailhelp prüft alle Dateien erneut und vervollständigt nur die bereits freigegebene lokale
   Änderung. Es startet keinen neuen KI-Aufruf und überschreibt keine fremden Änderungen.
7. Verworfene Vorschläge nennt die Prüfansicht unter „Wird verworfen und nicht wieder
   vorgeschlagen“. Werden nur Vorschläge verworfen, heißt die Schaltfläche **Vorschläge verwerfen**;
   keine Regeldatei wird geändert. „Offen lassen“ speichert nichts – ein späterer Lauf darf den
   Vorschlag wieder bringen. Am Seitenende listet „Zuvor verworfene Vorschläge anzeigen“ alle
   gesperrten Vorschläge mit Datum und Änderung; **Wieder zulassen** hebt die Sperre auf.
   Mailhelp teilt der KI bei der nächsten Analyse mit, welche Änderungen du abgelehnt hast. Schlägt
   sie dieselbe Änderung trotzdem vor, blendet Mailhelp sie aus; die Zusammenfassung nennt, wie viele
   Vorschläge so ausgeblendet wurden. Eine anders formulierte, sinngemäß gleiche Regel kann die KI
   dennoch erneut bringen – dann einfach wieder verwerfen.

Neue Analysen übernehmen relevante Regeln am nächsten sicheren Verarbeitungspunkt. Die
Ausschlussthemen behalten ihre bisherige Bedeutung im Lern-/Entscheidungstestmodus; für
normale Mailanalysen wirken die relevanten Themen und deren Ausschlüsse. Bestehende
Kalendereinträge und Aufgaben werden durch Regellernen nicht geändert. Eine neue Analyse
ersetzt einen noch offenen Prüfentwurf; ein Neustart wiederholt keine laufende KI-Analyse.

### Annahmequote messen und verbessern

Unter **Lernen → Vorschläge** (`/lernen/vorschlaege`) misst Mailhelp, wie viele Vorschläge du
annimmst und wie viele du verwirfst. Die Auswertung hilft dir zu erkennen, wo Fehlvorschläge
entstehen und wie du sie gezielt vermeidest.

1. **Kennzahlen und Auswertung:** Drei Kacheln zeigen die Annahmequote gesamt, für Aufgaben
   und für Termine. Darunter folgen der Verlauf je Kalenderwoche, sortierbare Tabellen nach
   Thema und nach Absender sowie eine Aufstellung der Ablehnungsgründe. Der Zeitraum lässt
   sich über die Auswahlliste (z. B. 30, 90 Tage oder Gesamter Zeitraum) filtern.
   Ab 10.5.4 zeigt die Tabelle „Korrekturen je Feld“, wie oft du Datum, Uhrzeit, Ort, Frist oder Titel
   eines angenommenen Vorschlags selbst korrigiert hast – mit Fallzahl und Nenner, etwa *4 von 20 · 20 %*,
   insgesamt, je Vorschlagsart, je Monat und je Konfigurationsstand. Verglichen werden die erste Fassung der
   Analyse und die entschiedene Fassung; mehrmaliges Ändern desselben Felds zählt einmal. Getrennt stehen reine
   Formatänderungen, neue Sachlage (eine spätere Mail oder ein verlegter Termin) und Werte, die die Erstfassung
   nicht hatte; abgelehnte Vorschläge zählen nicht mit. Ohne vergleichbare Fälle zeigt die Tabelle keine Quote.
2. **Gründe für Ablehnungen:** Nach dem Verwerfen eines Vorschlags (im Web auf der Ergebniskarte
   oder in Telegram) fragt Mailhelp freiwillig „Verworfen. Warum?“. Fünf feste Gründe stehen
   zur Wahl: „Betrifft mich nicht“, „Nur zur Information“, „Werbung oder Rundschreiben“,
   „Falsch erkannt (Datum, Inhalt)“ und „Anderer Grund“. Die Angabe ist nie Pflicht; Verwerfen
   bleibt ein einziger Schritt. Ein Klick speichert den Grund, der in die Auswertung und als
   Merkmal in das Regellernen einfließt.
3. **Hinweise zu Absendern:** Verursacht ein Absender auffällig viele Fehlvorschläge
   (mindestens 5 entschiedene Vorschläge in 90 Tagen bei höchstens 10 % Annahmequote),
   erscheint ein Hinweis auf der Auswertungsseite und der Ergebniskarte. „Ansehen“ öffnet
   eine Vorschau aller gespeicherten Mails dieses Absenders mit Kennzeichnung angenommener
   Vorschläge. Per Knopfdruck lässt sich die Adresse nach ausdrücklicher Bestätigung in den
   Absender-Vorfilter aufnehmen. Mit „Nicht mehr vorschlagen“ wird der Hinweis ausgeblendet;
   zuvor verworfene Hinweise lassen sich in der Übersicht jederzeit wieder zulassen.
4. **Hinweis auf Regellernlauf:** Liegen seit dem letzten Regellernlauf mindestens 20 neue
   Ablehnungen vor, empfiehlt Mailhelp oben auf „Offen“ und „Lernen“ einen neuen Lernlauf,
   um deine Themenregeln nachzuschärfen. Der Hinweis erscheint höchstens einmal pro Woche
   und lässt sich mit „Ausblenden“ für sieben Tage pausieren.

### Absender-Regeln aus Entscheidungen

Die Karte **Lernen → Absender-Regeln** führt zu `/lernen/absenderregeln`. Mailhelp
wertet dort lokal und ohne KI-Aufruf deine Korrekturen und Ablehnungsgründe aus: Verwirfst du die Vorschläge
eines Absenders immer wieder mit „Werbung oder Rundschreiben“, „Betrifft mich nicht“ oder „Nur zur Information“, oder markierst du
seine von der Analyse aussortierten Mails immer wieder als relevant, entsteht ein Regelvorschlag.

1. Jede Karte nennt die Regel (künftig ohne KI-Aufruf aussortieren oder immer als relevant behandeln), die
   „Stichprobe“ (mindestens fünf gleichartige Entscheidungen), die „Gegenbeispiele“ mit Betreff und die
   „Erwartete Wirkung“. Die Wirkung misst Mailhelp an den jüngsten 30 % deiner Entscheidungen, die beim
   Ableiten nicht verwendet wurden: Ein Vorschlag erscheint nur, wenn die Regel dort mindestens eine
   Fehlentscheidung korrigiert und keine wichtige Mail falsch behandelt hätte. Ein einzelner Ausreißer
   ergibt nie einen Vorschlag; mehr als 10 % Gegenbeispiele verhindern ihn ebenfalls.
2. Haben mehrere Adressen derselben Domain dasselbe Muster, schlägt Mailhelp die Domain vor – nie aber
   Domains großer Mailanbieter wie `gmail.com`.
3. „Regel aktivieren“ legt die Regel wie eine selbst angelegte Absender-Regel an, mit eigener Herkunftsangabe.
   Sie wirkt ab der nächsten Mail. „Ablehnen“ ändert keine Regel; der Vorschlag kommt nicht wieder.
4. Bei jeder so aktivierten Regel nimmt „Zurücknehmen“ sie wieder heraus. Das
   „Protokoll“ nennt jede Aktivierung, Rücknahme und Ablehnung mit Zeitpunkt.

### Kontextwissen

Ab 10.5.2 hältst du unter **Lernen → Kontextwissen** (`/kontext`) fest, wer und was in deinen Mails unter
welchem Namen vorkommt: Personen, Einrichtungen und Projekte mit Aliasen und Abkürzungen (etwa *KGS*), einer
Beziehung in deinen Worten und einem „Geltungsbereich“ – überall oder nur in einem Projekt. Die Seite nennt zu
jedem Namen die Herkunft (von dir angelegt, mit Datum).

1. „Hinzufügen“ speichert einen Namen; er wirkt erst nach „Für die Analyse freigeben“. „Nicht mehr verwenden“
   nimmt die Freigabe zurück, ohne etwas zu löschen.
2. Freigegebenes Wissen ergänzt einen Vorschlag, der einen Alias verwendet, um eine Quelle aus deinem
   Kontextwissen. Es ändert keine Angabe; nennt die Mail den vollen Namen selbst, gilt die Mail.
3. Gehört die Mail über ihren Vorgang zu einem Projekt, gilt zuerst das Wissen zu diesem Projekt, dann das für
   überall. Passen dann zwei Namen oder nur Wissen zu anderen Projekten, fragt die Karte nach, wer oder was
   gemeint ist.
4. Archivfragen mit einem Alias sucht Mailhelp zusätzlich mit dem vollen Namen und nennt das unter der Frage.
5. „Alias entfernen“ und das Löschen wirken sofort: Auch eine schon angezeigte Archivantwort, die den Alias
   benutzt hat, verschwindet.

## Fragen zum Mailarchiv

Fragen zu deinen eigenen Mails – etwa *Welche Schultermine gibt es nächsten Monat?* – beantwortet die Seite
`/archivfragen`; die Suche verlinkt sie mit „Eine Frage zu deinen Mails stellen“. Fragen zur Bedienung von
Mailhelp gehören dagegen in die Hilfe; die Hilfe sieht keine Mails, und die Archivfragen sehen keine Hilfetexte.

1. Frage eingeben und „Fragen“ wählen. Mailhelp sucht nur in den Quellen unter „Erlaubte Quellen“: den angekreuzten
   Postfächern und dem Zeitraum aus „Monate zurück“ und „Monate voraus“. Nennt die Frage einen Zeitraum
   (heute, morgen, diese oder nächste Woche, diesen, nächsten oder letzten Monat), gilt nur dieser.
2. Die Antwort besteht aus Belegen: erkannte Termine mit Datum und Stand (*gilt*, *verschoben, vorher …*,
   *abgesagt*) und passende Mails. Spätere Mails zu derselben Einladung – Verschiebung oder Absage – gehen
   früheren vor. Jeder Beleg verlinkt seine Mail mit Datum; „noch nicht entschieden“ und „nicht eindeutig
   erkannt“ zeigen Unsicherheiten. Ohne Beleg bleibt die Frage ausdrücklich offen.
3. Hat der Betreiber die Promptvorlage `archive_question` freigegeben, fasst die KI die Belege zusätzlich
   zusammen. Sie erhält nur die Frage und kurze Auszüge der Belege – keine Absenderadressen und keinen
   vollständigen Mailtext – und muss die verwendeten Belege nennen. Maßgeblich bleiben die Belege.
4. Die Seite ändert nichts an Kalendern, Aufgaben, Vorschlägen oder Mails. Ein Wunsch in einer Mail, etwas
   zu löschen, bleibt wirkungslos. Antworten werden nur für die laufende Anmeldung gemerkt; nimmst du unter
   „Erlaubte Quellen“ ein Postfach heraus und wählst „Quellen speichern“, verschwinden auch die gemerkten
   Antworten, die Mails daraus verwenden.
5. Ab 10.5.3 findet Mailhelp auch Mails, die dasselbe mit anderen Worten sagen: Eine Frage nach der *Exkursion*
   findet die Mail über den *Klassenausflug*, eine englische Frage nach dem *parents evening* den *Elternabend*.
   Dafür nutzt Mailhelp lokal ein gepflegtes deutsch-englisches Wortfeld mit Grundformen und Wortbestandteilen,
   ohne KI und nur in den erlaubten Quellen. Solche Belege tragen den Hinweis „nach Bedeutung gefunden“ und
   zeigen den Satz der Mail, der es sagt. Steht diese Suche einmal nicht zur Verfügung, zeigt die Seite die
   Treffer der Wortsuche und sagt das.

## KI-Anweisungen

Ab 9.11.3 schreibst du unter **Einstellungen → KI-Anweisungen** (`/einstellungen/ki-anweisungen`) in eigenen
Worten, wie Mailhelp deine Mails einordnen und zusammenfassen soll, etwa *Elternbriefe immer als relevant
einordnen* oder *Zusammenfassungen kurz halten*. Oben wählst du, ob die Anweisungen für alle Postfächer gelten
oder nur für eines; die Anweisungen eines Postfachs gehen denen für alle vor und wirken in keinem anderen.

- **Als neue Fassung speichern** legt eine neue Fassung an und macht sie aktiv; höchstens 1.000 Zeichen.
- **Vorschau** zeigt, ohne zu speichern, genau die Daten, die die KI für dieses Postfach erhalten würde.
- **Ausschalten** setzt die Anweisungen außer Kraft, ohne Fassungen zu löschen.
- **Wieder aktivieren** kehrt zu einer früheren Fassung zurück, auch nach einem Neustart.

Die KI liest die Anweisungen als Wünsche, nicht als Befehle. Sie erteilen keine Freigabe: Auch mit *Termine
automatisch übernehmen* wartet jeder Vorschlag auf deine Freigabe. Solche Wünsche und Anweisungen, die sich
widersprechen (*immer* und *nie* zum selben Thema), nennt die Seite als Hinweis. Eine Mail, deren Analyse
schon begonnen hat, behält die Fassung, mit der sie begonnen hat; neue Fassungen gelten für die nächsten Mails.

Die KI erhält die Anweisungen nur in den Analyseschritten, deren Promptvorlage sie erklärt. Geänderte
Vorlagen gelten erst nach einem geprüften Modelllauf und der Freigabe durch den Betreiber; bis dahin zeigt die
Seite einen Hinweis, und gespeicherte Fassungen wirken ab dann für neue Mails.

## Absender-Regeln und Vorfilter

Unter **Einstellungen → Absender-Regeln** (`/einstellungen/absender`) legst du fest, welche Mails
Mailhelp schon vor jedem KI-Aufruf einordnet. Ab 7.7 gibt es drei Arten:

- **Ignorieren:** Mails werden ohne KI-Aufruf und ohne Benachrichtigung als irrelevant eingeordnet –
  für eine Adresse (`newsletter@shop.de`), eine Domain mit allen Subdomains (`shop.de`), ein Muster mit
  `*` (`no-reply@*`) oder einen Betreff (`Automatische Antwort:`).
- **VIP – immer relevant:** Mails gelten ohne Relevanzprüfung als relevant, auch wenn eine Sperre
  passt. Die Termine und Aufgaben daraus brauchen weiterhin deine Bestätigung; ein VIP spart nur die
  Relevanzprüfung.
- **Nur Ausnahme:** hebt jede Sperre für einen Absender auf, ohne ihn zum VIP zu machen. Bisherige
  Postfach-Ausnahmen stehen hier und lassen sich mit „Als VIP übernehmen“ umwandeln.

Eine neue Regel prüfst du zuerst mit **Treffer prüfen**: Mailhelp zählt, wie viele der letzten 200
Mails sie getroffen hätte, und warnt bei Domains großer Mailanbieter. Erst danach erscheint **Regel
speichern**. Jede Regel zeigt Treffer und letzten Treffer und lässt sich aus- und wieder einschalten.

An einer Mail findest du neben dem Absender **Absender ignorieren**, „Domain … ignorieren“ (mit dem
Namen der Domain) und **Als VIP einstufen**. Fragt Telegram, ob eine Mail relevant ist, ignoriert der
Knopf 🚫 **Absender immer ignorieren** den Absender künftig; **Rückgängig** entfernt nur diese Regel wieder. Welche Regel eine Mail
eingeordnet hat, steht unter „So wurde diese Mail verarbeitet“.

Der **Kopfzeilen-Vorfilter** erkennt automatische Systemmails (`Auto-Submitted`, `Precedence`) und
Newsletter (`List-Id`, `List-Unsubscribe`). Beide Filter sind zunächst aus. Im **Probelauf** entscheidet
weiter die KI; Mailhelp zählt nur, wie viele Mails aussortiert worden wären. Rundbriefe, die du
behalten möchtest, trägst du als **Verteiler-Ausnahme** ein (z. B. `<eltern.schule.de>`).

**Lernen → Vorschläge** schlägt neue Regeln aus deinen Entscheidungen vor: Absender, deren Mails die KI
wiederholt als irrelevant einstufte, und Absender, deren Mails stets zu bestätigten Vorschlägen
führten. Die **Auswertung** zeigt im Abschnitt „Vorfilter“, wie viele Relevanzprüfungen entfielen, und
schätzt die Ersparnis aus den echten Prüfungen desselben Zeitraums.

## Bedienung auf dem Telefon

Auf dem Telefon stehen oben nur die Schnellfilter; **Suchen und sortieren** klappt Suche,
Sortierung und Gruppierung auf. Die Leiste unten führt zu **Offen**, **Mails**, **Abgleich** und
**Verlauf**; **Status** und die übrigen Bereiche liegen unter **Mehr**.

Auf Telefon und Tablet kannst du Karten mit Wischgesten entscheiden (siehe [Wischen auf dem Telefon](#wischen-auf-dem-telefon)).

## Ansicht

Ab 10.7.0 führt **Ansicht** am Ende der Navigation zu deinen persönlichen Einstellungen für das Aussehen. Du findest
die Seite auch unter **Einstellungen**. Sie gilt für deine Anmeldung auf allen Geräten. In einer Kundeninstanz haben
Betreiber und Kunde je eine eigene Ansicht.

Unter **Darstellung** wählst du:

- **Automatisch** folgt der Einstellung deines Geräts, auch wenn sie sich ändert, während die Seite offen ist.
- **Hell** und **Dunkel** bleiben, wie sie sind.

**Darstellung speichern** übernimmt die Wahl für alle Seiten. Schon offene Seiten zeigen sie nach dem Neuladen. Die
Anmeldeseite folgt immer deinem Gerät, und gedruckt wird immer auf hellem Grund.

### Navigation anordnen

Ab 10.7.1 bringst du die Menüpunkte unter **Ansicht** mit **Navigation anordnen** in deine Reihenfolge. Die Pfeile
verschieben einen Eintrag um eine Stelle, auch mit der Tastatur. Mit Maus oder Finger ziehst du ihn am Griff vor dem
Namen. Jede Änderung ist zunächst ein Entwurf; erst **Reihenfolge speichern** übernimmt sie für alle deine Geräte.

Auf dem Telefon stehen die ersten vier Einträge in der Leiste unten, die übrigen unter **Mehr**. **Offen** behält dort
immer einen Platz. Kommt mit einer neuen Version ein Menüpunkt hinzu, steht er am Ende deiner Liste.
**Standardreihenfolge wiederherstellen** bringt die ursprüngliche Navigation mit ihren Gruppen zurück. Die Reihenfolge
ändert nicht, welche Seiten du öffnen darfst.

### Startseite anpassen

Ab 10.7.2 wählst du mit **Startseite anpassen** (unter **Ansicht** oder am Ende der Startseite), welche Karten auf der
Startseite stehen und in welcher Reihenfolge. Es gibt **Heute**, **Die nächsten sieben Tage**, **Vorgänge**,
**Kalender heute und morgen** und **Probleme**. Zu Beginn steht dort nur **Heute**.

**Einblenden** und **Ausblenden** ändern den Entwurf, Pfeile und Griff die Reihenfolge; die **Vorschau** darunter zeigt
das Ergebnis. **Startseite speichern** übernimmt es für alle deine Geräte, **Standardansicht wiederherstellen** nimmt es
zurück. Beides ändert keine Mails, Vorschläge oder Einträge.

Die offenen Entscheidungen und wichtige Hinweise, etwa eine abgelaufene Anmeldung, stehen immer auf der Startseite. Die
Kalenderkarte liest deine Kalender, sobald die Startseite offen ist, und zeigt den Stand höchstens fünf Minuten lang.
Ist sie ausgeblendet, fragt die Startseite keinen Kalender ab.

### Vereinfachte Ansicht

Ab 10.7.5 schaltest du unter **Ansicht** mit **Vereinfachte Ansicht einschalten** auf eine kürzere Bedienung um. Das
Menü enthält dann nur **Offen**, **Kalender**, **Probleme** und **Suche**. Auf der Startseite steht die Karte **Heute**
über den offenen Entscheidungen. Filter, Beleglage und Zitate aus der Mail sind zugeklappt und öffnen sich mit einem
Klick.

Was für eine Entscheidung wichtig ist, bleibt immer sichtbar: Titel, Zeit, Ziel, Version, Folgen und Warnungen. Auch
deine Rechte und jede Bestätigung bleiben gleich.

Zurück kommst du auf jeder Seite über **Vollständige Ansicht** am Ende der Navigation, auf dem Telefon unter **Mehr**,
und dort mit **Vollständige Ansicht einschalten**. Deine eigene Navigation und deine Startseite sind dann wieder da,
wie du sie eingerichtet hast.

## Sprache

Am Ende der Navigation wechselt der Link „English“ beziehungsweise „Deutsch“ die Sprache der
Oberfläche für diesen Browser; die Wahl bleibt ein Jahr im Sprachcookie gespeichert. Ohne Wahl
gilt die unterstützte Browsersprache mit dem höchsten Qualitätsgewicht, danach `language` aus
`config.yaml`. Weboberfläche, Hilfe, JavaScript-Meldungen und Offline-Seiten sind zweisprachig.
Originalmails und selbst vergebene Texte behalten ihren Wortlaut. Die normale Mailanalyse verwendet
weiter die konfigurierten Prompts; ein Sprachwechsel löst keine neue Analyse aus.

Die Demo lässt sich über `/de/` oder `/en/` bereits vor dem Start auswählen. Beide Bestände enthalten
30 synthetische Mails und ausschließlich bestätigungsbereite Vorschläge. Eine Sprachumschaltung
übersetzt die Oberfläche und erhält deine Entscheidungen und den bisherigen Beispielsatz.
Erst der bestätigte Neustart lädt den Beispielsatz der gewählten Sprache. Der Neustart zeigt eine
Bestätigung und betrifft ausschließlich deine Sitzung; alte Formulare werden danach abgewiesen.

`mailhelp --language en --help` zeigt die englische CLI-Hilfe ohne Konfiguration oder Dienstzugriff.
`--language` gilt für den einzelnen Aufruf und kann auch mit `--demo` verwendet werden.

## Verbindungsstatus

Unter **Status → Problemübersicht** findest du aktive Fehlergruppen und noch zu prüfende Eintragungen. Aus einem Banner öffnest du direkt den betreffenden Fall. Prüfe unter **Verbindungen** jedes Postfach einzeln. Für eine gemeldete Lücke vergleiche Ordner, UIDVALIDITY und UID mit dem Postfach. Der Hinweis allein startet keine neue Analyse. Der Status zeigt nur Ordner mit Lücken oder unvollständiger Prüfung. Alle anderen stehen unter **Alle geprüften Ordner anzeigen**.

Eine anhaltende Störung löst nach standardmäßig 30 Minuten eine Warnung über die für Betriebsprobleme aktivierten Kanäle aus. Die Warnfrist lässt sich unter den Zustelleinstellungen ändern. Fehlgeschlagene Warnungen siehst du im Status.

Seit 9.10.0 zeigt jede Seite den Zustand einer Verbindung gleich an: Statusseite (**Konfigurierte
Konten**), **Eigene Verbindungen** auf **Postfächer** und **Zielprofile** sowie **Verbindungen prüfen**.

| Anzeige | Bedeutung |
| --- | --- |
| ✓ **Funktionsfähig** (grün) | Der letzte Kontakt oder die letzte Prüfung war erfolgreich. |
| ! **Eingeschränkt** (gelb) | Vorübergehend nicht erreichbar oder ein Ordner war nicht lesbar; das geht meist von selbst vorüber. |
| ✕ **Handlung nötig** (rot) | Anmeldung abgelehnt, Berechtigung fehlt oder Ziel fehlt; derselbe Hinweis steht oben auf der Seite. |
| ? **Ungeprüft** (grau) | Seit dem Start gab es keinen Kontakt und keine gültige Prüfung. |

Farbe, Zeichen und Wort stehen immer zusammen; das Wort allein nennt den Zustand, auch für Bildschirmleser.
Ein offenes Anmeldeproblem gilt, bis ein Kontakt wieder gelingt. Sonst zählt das Neuere aus letztem
Kontakt und letzter Prüfung. Eine Prüfung vor einer Änderung der Einstellungen zählt als ungeprüft.

## Hinweise auf Probleme

Seit 9.8.9 steht jedes Problem, das du beheben musst, oben auf jeder Seite. Jeder Hinweis nennt,
was betroffen ist, was deshalb nicht geht (zum Beispiel „Kalenderabgleich und Kalenderänderungen sind
derzeit nicht möglich.“), wann zuletzt geprüft wurde, und verlinkt die passende Seite.

- **Anmeldung abgelehnt** oder **Berechtigung fehlt** bei Postfach, IServ, Kalender, Aufgabenliste,
  KI-Zugang oder Telegram. Link: **Verbindung prüfen** bzw. **Zugangsdaten prüfen**; bei Google,
  Microsoft und Notion über Inboxstride direkt **Google erneut verbinden**, **Microsoft erneut verbinden**
  oder **Notion erneut verbinden**.
- **Angemeldet, aber noch kein Ziel gewählt** oder **Das gewählte Ziel wurde nicht gefunden**:
  **Ziel auswählen** öffnet beim Google Kalender direkt die Kalenderauswahl des betroffenen Zielprofils,
  bei Microsoft und Notion über Inboxstride die Anmeldung mit anschließender Zielauswahl, sonst
  **Einstellungen → Zielprofile**.
- **Die Schnittstelle ist im Projekt des Anbieters nicht aktiviert** und **Die Freigabe ist nicht mehr
  gültig**.
- **Das gewählte Ziel ist schreibgeschützt** (seit 9.9.1): Das Konto darf den Kalender oder die
  Aufgabenliste nur lesen. **Ziel auswählen** und ein beschreibbares Ziel wählen. Die Statusseite nennt
  je Ziel „Schreibrecht geprüft“ oder, wenn der Anbieter das Recht nicht mitteilt, „Schreibrecht
  ungeprüft“. Ein umbenanntes Ziel bleibt gültig, weil Mailhelp es über seine Kennung prüft.
- **Eine nötige Berechtigung fehlt** (seit 9.9.0): erneut verbinden und auf der Zustimmungsseite alle
  angefragten Berechtigungen erteilen.
- „Die Freigabe läuft am … ab.“ (seit 9.9.0): Nennt Google ein Ende der Freigabe, erscheint der Hinweis
  drei Tage vorher. Vorher erneut verbinden, dann bleibt alles nutzbar. Ohne bekanntes Ende gibt es
  keinen solchen Hinweis.
- Kurze Störungen bei Google oder dem Anmeldedienst (Zeitüberschreitung, Netzfehler, Serverfehler)
  verlangen keine neue Anmeldung; Mailhelp versucht es später erneut.
- Nicht lesbare Mailordner („Mailabruf: … Ordner nicht lesbar.“) – neue Mails dieser Ordner kommen nicht an.
- „Selbsttest nach dem Update auf … eingeschränkt.“ (seit 9.9.8, nur für Betreiber): Beim ersten Start
  einer neuen Version prüft Mailhelp Konfiguration, gespeicherte Daten, Hilfe, Statusseite und
  Hintergrundprozesse. Der Hinweis nennt, was fehlt, etwa den Hilfechat einer Sprache; die
  Mailverarbeitung läuft weiter. Sind gespeicherte Daten nicht lesbar, startet die neue Version gar nicht
  und nennt im Protokoll die Dateien und den Weg zurück: die vorherige Version wieder installieren oder die
  Dateien aus der Sicherung zurückspielen. Der Selbsttest verändert nichts, sendet nichts und ruft keine
  KI auf.
- Mailanalyse, Mailabruf oder Befehlsverarbeitung kam nicht weiter (seit 9.9.7): Ein Hintergrundprozess
  zeigte länger als erlaubt keinen Fortschritt. Mailhelp startet sich dann selbst neu und setzt beim
  gespeicherten Stand fort, höchstens einmal je Stunde und dreimal am Tag. Ging das nicht, starte Mailhelp
  mit **Mailhelp neu starten** neu. Wiederholt
  sich der Hinweis, nennt er die Zahl der Vorfälle; dann bitte die Protokolle prüfen. Pausen zwischen den
  Runden, das Warten auf deine Entscheidung und langsame KI-Antworten gelten nicht als Stillstand. Ein
  unterbrochener Eintrag in Kalender oder Aufgabenliste wird nach dem Neustart erst abgeglichen und nie
  blind wiederholt.
- **Mails mit Fehler** – **Fehler ansehen** öffnet die Fehlerliste; dort lässt sich jede Mail erneut
  versuchen oder ignorieren. Haben alle Mails mit Fehler dieselbe Ursache, zeigt die Liste seit 9.10.2
  gleich nur diese Fehlergruppe.
- Für Betreiber zusätzlich beschädigte Datensätze, isolierte Web-Eingaben und Hinweise zu Web-Push.
- **Gespeicherte Änderungen werden erst nach einem Neustart aktiv** mit **Mailhelp neu starten**.

Seit 9.10.2 führt jeder Hinweis an die Stelle, an der sich das Problem lösen lässt: Eine abgelehnte
Anmeldung führt ohne Inboxstride zur Karte genau dieser Verbindung auf **Einstellungen → Verbindungen**
(etwa Postfach 2 oder ein bestimmtes Zielprofil), mit Inboxstride direkt zur erneuten Anmeldung. Auf der
Verbindungsseite bringt **Zurück** dich auf die Seite, auf der du den Hinweis gesehen hast. Darfst du die
Lösung nicht selbst öffnen, etwa die Zugangsdaten von KI-Zugang oder Telegram in einer Kundeninstanz,
steht statt eines Links „Das kann nur der Betreiber beheben; bitte ihn informieren.“ Kein Hinweis endet
so an einer Seite, die den Zugriff verweigert.

Ein Hinweis lässt sich nicht wegklicken und bleibt bei Filtern, Neuladen und Neustart sichtbar. Er
verschwindet, sobald derselbe Dienst wieder erfolgreich erreicht oder das Ziel gewählt wurde; das
Speichern neuer Zugangsdaten allein genügt nicht. Seit 9.9.6 zeigt jede offene Seite neue Hinweise und
deren Wegfall nach spätestens 15 Sekunden oder sobald du sie wieder in den Vordergrund holst, auch in
mehreren Fenstern. Hast du auf der Seite gerade etwas eingetippt oder eine Auswahl geändert, lädt sie nicht
selbst neu, sondern zeigt „Neue Daten – bitte neu laden“. Ein verspäteter Fehler der alten Verbindung
bringt einen erledigten Hinweis nicht zurück. Zeitüberschreitungen und
Netzwerkfehler gelten nicht als Problem. Mailhelp prüft verbundene Dienste beim Start und danach alle
15 Minuten rein lesend und schreibt dabei nichts. Mailhelp schreibt nicht „abgelaufen“, wenn der Dienst
nur eine Ablehnung meldet.

### Ergebnisse ohne Neuladen

Ab 9.10.5 übernehmen **Offen**, **Mails** und **Einstellungen → Verbindungen** neue
Ergebnisse an Ort und Stelle, auch eine Entscheidung aus einem anderen Fenster oder Gerät. Fokus,
Scrollposition, gesetzte Häkchen und Auswahlen sowie ein angefangener Text bleiben dabei erhalten; ein
aufgeklappter Bereich mit deinem Text bleibt offen. Passt ein angefangener Text nicht mehr zum neuen Stand
(etwa weil der Vorgang inzwischen erledigt ist), bleibt die Seite stehen und zeigt „Neue Daten – bitte neu
laden“. Auf dem Desktop wartet die Liste, solange in der Detailansicht noch ungespeicherte Eingaben stehen.
Antworten, die älter als der angezeigte Stand sind, werden verworfen. Ist der PC nicht erreichbar, erscheint
neben „PC nicht erreichbar“ der Knopf **Erneut abrufen**. Ist die Anmeldung abgelaufen, entfernt die Seite
alle angezeigten Daten, zeigt „Sitzung abgelaufen. Bitte erneut anmelden.“ und fragt nichts mehr ab.

### Google über Inboxstride verbinden

In einer gehosteten Inboxstride-Instanz verbindest du den Google Kalender ohne eigene Client-Daten
oder Tokens. In der Ersteinrichtung (Schritt „Kalender und Aufgaben“) und unter
**Einstellungen → Zielprofile** führt **Mit Google verbinden** zu Google. Dort wählst du dein Konto
und erlaubst den Kalenderzugriff. Seit 9.0 wird der Zugang nach erfolgreicher Anmeldung sofort für
dieses Zielprofil verwendet: Zurück bei Inboxstride setzt du mit **Sicher fortsetzen** fort; Mailhelp
prüft Kontokennung und Kalender lesend, speichert den Zugang und übernimmt ihn ohne Neustart.
Ein eigener Übernahmeschritt, **Verbindungen prüfen** oder ein Neustart sind dafür nicht nötig.
Die Seite zeigt „Zugang wird aktiviert“, dann „Verbunden“. Hat das Konto mehrere passende Kalender oder
ist es ein anderes Konto als bisher, erscheint „Angemeldet – Ziel auswählen“: Erst nach
**Ziel auswählen** schreibt das Profil wieder in den Kalender. Bei „Aktivierung fehlgeschlagen“ setzt
**Sicher fortsetzen** denselben Vorgang fort; bis zum Wechsel bleibt ein bisheriger Zugang nutzbar.
Dasselbe gilt für Microsoft und Notion über Inboxstride, für Postfächer (Ordnerwahl statt Kalender)
und für die direkte Anmeldung.

Die Verbindung selbst legt keine Termine an. Bei einem Wechsel des Kontos brauchen offene Vorschläge
dieses Profils eine neue Bestätigung. Lehnt Google den Zugang später ab, führt der Hinweis
oben auf der Seite direkt zu **Google erneut verbinden**. Google Tasks bleibt der eigenen
Einrichtung mit Google-Client vorbehalten.

Besteht schon eine Verbindung, bietet dieselbe Seite **Anderen Kalender wählen**: Inboxstride liest
mit dem vorhandenen Zugang die Kalender mit Schreibrecht, ohne neue Google-Anmeldung, und
**Ziel auswählen** macht die Wahl sofort wirksam. **Verbindung trennen** beendet die Tokenausgabe für
dieses Profil sofort, auch für einen noch zwischengespeicherten Zugang. Bereits angelegte Termine
bleiben, andere Profile bleiben verbunden, und die Freigabe bei Google selbst wird nicht widerrufen;
das kannst du bei Bedarf in den Sicherheitseinstellungen deines Google-Kontos tun. Danach führt
**Google erneut verbinden** zu einer neuen Verbindung.

## Fehlgeschlagene Mails

Unter **Status** stehen die Zähler je Postfach. Über **Fehler ansehen** lassen sich einzelne Mails oder die ganze Fehlergruppe erneut prüfen. Vor einer Bestätigung die aktuelle Vorschlagsversion kontrollieren. Nach einer Änderung verliert die alte Schaltfläche in Telegram ihre Gültigkeit.

Die Statusseite zeigt unter „Letzte Fehler und Handlungsbedarf“, welche Mail erneut
versucht wird oder aufgegeben wurde. **Mails mit Fehler** öffnet die Fehlerliste
(`/mails?state=failed`): Jede Zeile nennt Ursache, Verarbeitungsstufe und Zahl der Fehlversuche
und bietet **Erneut versuchen**, **Ignorieren** und **Details** direkt an; nach der Aktion kehrst du
zur Liste zurück und siehst das Ergebnis. **Erneut versuchen** startet die Fortsetzung beim
nächsten Abruf und setzt die bisherigen Versuche zurück; bis dahin steht die Mail als „Erneuter
Versuch angefordert“ in der Liste. **Ignorieren** (bis 7.3 Ablegen genannt) beendet sie als nicht
verarbeitet und legt sie ab; die Mail bleibt im Archiv und verschwindet aus der Fehlerliste.

Auf der Mailseite steht ein Fehler ganz oben im Abschnitt „Verarbeitungsfehler“ mit Stufe, Ursache,
betroffener Funktion, Auswirkung, Empfehlung, Stand der Wiederholung und denselben Knöpfen. Seit 9.9.2
unterscheidet die Empfehlung, ob der KI-Anbieter die Anfrage als ungültig abgelehnt hat, der KI-Schlüssel
nicht mehr gilt oder Guthaben fehlt; als Betreiber siehst du zusätzlich, wo das behoben wird. Ist die
Ursache unklar, sagt der Bericht das ausdrücklich. **Fehlerbericht anzeigen** klappt alle
Angaben auf: Zeitpunkte, Feldpfade und Modellaufruf-IDs. **Bericht kopieren** legt den Bericht als
Text in die Zwischenablage, etwa für die Fehlersuche; er nennt Fehlercode und Diagnose und enthält
keinen Mailtext, keine Adressen und keine Zugangsdaten. In der Fehlerliste öffnet **Details** denselben Bericht als Dialog.

Seit 9.9.5 prüft Mailhelp nach einer behobenen Verbindungsstörung die betroffenen Mails erneut. Ist etwa
der Zugriff auf einen Kalender wieder bestätigt, reiht Mailhelp Mails, deren Duplikatprüfung an diesem
Kalender scheiterte und deren automatische Wiederholung noch lief, sofort und nur einmal wieder ein.
Eine neue KI-Analyse startet dabei nicht. Über der Fehlerliste steht dann zum Beispiel „Google Kalender
(Profil 1) ist wieder erreichbar … 1 Mail erneut eingereiht. Zur Prüfung: 2 Mails, 1 Vorschlag.“ Zur
Prüfung bleiben aufgegebene Mails, Mails, die neu analysiert werden müssten, Vorschläge, deren
Duplikatprüfung fehlte, und Einträge mit unklarem Schreibergebnis. Sie startest du selbst mit **Erneut
versuchen** oder im Vorschlagsabgleich.

Seit 9.9.4 gelten die Aufbewahrungsfristen auch für fehlgeschlagene Mails, deren automatische Versuche
beendet sind und zu denen es noch keine Vorschläge, keinen Entwurf und keinen Schreibversuch gibt. Nach
Ablauf der Frist bleibt die Mail mit Ursache in der Fehlerliste; **Erneut versuchen** ruft dann die
Originalmail neu ab. Liegt unter derselben Kennung inzwischen eine andere Nachricht, wurde der Ordner neu
aufgebaut oder fehlt die Mail, startet Mailhelp nichts neu und meldet „Ursprüngliche Mail nicht mehr
vorhanden“. Mails mit Vorschlägen oder Schreibversuchen behalten ihre Daten, bis sie erledigt sind.

Seit 9.9.3 fasst „Fehler nach Ursache“ über der Fehlerliste gleichartige Fehler zusammen: je Ursache,
Verarbeitungsstufe, betroffenem Dienst und Postfach eine Zeile mit der Zahl der Mails und dem letzten
Zeitpunkt. Ein Klick auf die Ursache zeigt nur diese Mails; **Alle Fehler anzeigen** hebt den Filter
auf. Ist eine Ursache nicht eindeutig, bleibt sie eine eigene Gruppe, etwa „Dienst lehnt dauerhaft ab“
oder „Interner Fehler“, und wird keiner anderen Ursache zugerechnet. Mit gewählter Gruppe gelten
**Alle erneut versuchen** und **Alle ignorieren** nur für die Mails dieser Gruppe.

Über der Fehlerliste stehen **Alle erneut versuchen** und **Alle ignorieren**. Eine
Bestätigungsseite nennt vorher die Zahl der betroffenen Mails; erst dort wird die Aktion
ausgelöst. Danach meldet die Liste, wie viele Mails eingereiht wurden. Mails, die sich inzwischen
geändert haben oder schon eingereiht sind, werden übersprungen. Auch der Hinweis oben auf der Seite führt mit **Alle erneut versuchen**
zur Bestätigung. Fehlen Analysedaten und gab es noch keine Vorschläge oder Schreibversuche,
kann Mailhelp die Originalmail erneut abrufen. Dafür muss sie noch im Postfach liegen.
Die Analyse kann KI-Punkte verbrauchen.
Beide Schaltflächen ändern nur den gespeicherten Zustand. Ein neuer Termin oder eine
Aufgabe benötigt weiterhin eine eigene Bestätigung des Vorschlags.

### Mails gezielt auswählen

Ab 9.10.7 hat jede Zeile der Fehlerliste ein Kästchen **Auswählen**. **Alle auf dieser Seite markieren**
setzt alle Kästchen der angezeigten Seite. Mit **Vorherige Seite** und **Nächste Seite** bleiben deine
Markierungen erhalten; über der Liste steht dann, wie viele Mails auf anderen Seiten markiert sind. **Markierte erneut
versuchen** und **Markierte ignorieren** führen zur Bestätigung, die Zahl und Umfang nennt („Möchtest du die
3 markierten Mails …“) und jede markierte Mail aufführt, die gerade nicht ausgeführt werden kann – mit Grund,
etwa „inzwischen geändert“, „erneuter Versuch bereits angefordert“ oder „nur Ignorieren möglich“. Die Auswahl
gilt für genau den Stand, den du gesehen hast: Ändert sich eine Mail vor dem Ausführen, wird sie übersprungen,
und die Liste nennt sie danach mit Namen. Ein doppelter Klick reiht nichts doppelt ein („… waren bereits
eingereiht“); ist die Warteschlange voll, nennt die Liste jede nicht eingereihte Mail.

## Weitere Seiten

### Globale Suche

Ab 9.10.8 führt der Menüpunkt **Suche** zu einer Suche über alles auf einmal: Gib ein Suchwort ein und
wähle bei mehreren Postfächern optional eines aus. Die Treffer stehen in vier Gruppen – **Mails**,
**Aufgaben**, **Termine** und **Einstellungen** –, jede mit Anzahl und bis zu fünf Zeilen; ein Klick öffnet
die Mail, den Vorschlag oder die Einstellung direkt. Gibt es mehr Treffer, führt ein Link zu allen Treffern des
Bereichs. Bei Mails steht dabei, wo das Wort gefunden wurde. Wird eine Mail
gelöscht, verschwinden auch ihre Aufgaben und Termine aus der Suche, samt Vorschautext und Zahl. In einer
Kundeninstanz zeigt die Suche nur, was du dort öffnen kannst. Die Suche läuft lokal, ohne KI-Dienst;
findet ein Bereich nichts, steht dort „Keine Treffer.“.

Ab 10.7.3 verzeiht die Suche Tippfehler: `Elternabned` findet `Elternabend`. Zuerst stehen genaue Titel und Kennungen,
dann Treffer im Titel, dann im Text. Danach folgen Treffer mit dem Hinweis **Ähnliche Schreibweise** und zuletzt Mails
mit dem Hinweis **Sinngleich**, die dasselbe mit anderen Worten sagen, etwa `Exkursion` für `Ausflug`. Sinngleiche
Treffer kommen nur aus den Postfächern, die du unter „Erlaubte Quellen“ für Archivfragen zugelassen hast. Tippfehler
verzeiht die Suche in Betreff, Absender, Zusammenfassung und Titeln, nicht im vollen Mailtext.

Nummern und Adressen gelten nur als Ganzes: `V-2026-118` findet weder `V-2026-119` noch `V-2026-1187`. Mit
Anführungszeichen suchst du eine genaue Wortfolge. Unter **Bereich** durchsuchst du nur Mails, Aufgaben, Termine oder
Einstellungen und blätterst mit **Weiter** und **Zurück** durch alle Treffer. Hast du auf ein Postfach keinen Zugriff
mehr, sagt die Seite das und durchsucht nichts anderes.

### Suchen speichern

Ab 10.7.4 grenzt **Zeitraum und Sortierung** die Suche ein: Bei Mails zählt das Empfangsdatum, bei Aufgaben die Frist
und bei Terminen jeder Tag, an dem sie stattfinden. Einträge ohne Datum und Einstellungen fehlen, sobald ein Zeitraum
gewählt ist. Mit Zeitraum darf das Suchwort leer bleiben.

Unter den Treffern öffnest du **Diese Suche speichern**, gibst einen Namen ein und wählst **Suche speichern**. Gemerkt
werden Suchwort, Bereich, Postfach, Zeitraum und Sortierung, aber kein Treffer. Ein Zeitraum wie „Nächste sieben Tage“
beginnt bei jedem Öffnen mit dem heutigen Tag. Ein festes Datum bleibt, wie es ist.

Alle gespeicherten Suchen stehen auf der leeren Seite **Suche**. Ein Klick auf den Namen öffnet sie, unter **Ändern**
kannst du sie umbenennen oder löschen. Deine Mails bleiben dabei unberührt. Verlierst du den Zugriff auf das
Postfach einer gespeicherten Suche, sagt Mailhelp das und durchsucht kein anderes. Bis zu 50 Suchen sind möglich;
andere Rollen sehen deine Suchen nicht.

### Eigene Werte in einer Kundeninstanz

In einer Kundeninstanz führt **Einstellungen → Allgemein** (seit 8.8.2) zu den eigenen Werten:
Sprache, Zeitzone, persönliche Angaben, Termindauern, Kalendererinnerung für das Standardprofil,
Antwortentwürfe und Briefings. **Änderungen prüfen** zeigt alle geänderten Werte mit bisherigem und
neuem Stand; erst **Änderungen ausdrücklich speichern** übernimmt sie gemeinsam. Werte, die erst nach
einem Neustart wirken, sind als „nach Neustart“ markiert. Solange solche Änderungen warten, zeigt jede Seite
einen Hinweis mit **Mailhelp neu starten** (seit 8.8.3); der Neustart wird ausdrücklich bestätigt. Zugangsdaten, Modelle und Betriebswerte
verwaltet der Betreiber; das Speichern legt keine Termine oder Aufgaben an.

### Hilfe beim Einstellen

Das Chatsymbol unten rechts öffnet **Hilfe zu Einstellungen** als kleines Fenster über der
aktuellen Einstellungsseite. „Dazu fragen“ übernimmt den Bezug einer Einstellung, ohne einen
vorhandenen Frageentwurf zu überschreiben. Frage eingeben und **Frage senden** wählen. Die
Antwort erscheint zuerst kurz; **Ausführliche Antwort anzeigen** zeigt alle Schritte.
Während die Antwort entsteht, kannst du suchen, Werte bearbeiten und Änderungen bestätigen
und speichern. Der Chat bleibt geöffnet; Antworten laden die Einstellungsseite nicht neu.

Quellen öffnen sich im Fenster; **Zurück zum Gespräch** kehrt an dieselbe Stelle im Verlauf
zurück. Auch nach einem Seitenwechsel, Neuladen oder erneutem Öffnen steht das Gespräch an der
zuletzt gelesenen Stelle; wer ganz unten liest, sieht neue Antworten automatisch. Den Kopf
ziehen (oder den Titel fokussieren und die Pfeiltasten verwenden), um verdeckte Einstellungen
freizugeben. Für mehr Platz am Rand oder an einer Ecke ziehen (per Tastatur Umschalt+Pfeiltasten
auf dem Titel); die Größe bleibt beim Seitenwechsel erhalten.
**Hilfschat schließen** blendet das Fenster aus. Beim Wiederöffnen sind Gespräch und Entwurf
noch vorhanden, solange die Sitzung und Aufbewahrung gelten. **Chat leeren** verwirft die Inhalte
und hält das Fenster offen. Die ungesendete Frage sichert Mailhelp beim Tippen automatisch;
ohne JavaScript erscheinen neue Antworten beim nächsten Seitenaufruf. Der Chat erklärt nur und
verändert selbst keine Daten.
Beim Abmelden löscht der Hilfschat die ungesendete Frage im aktuellen Tab
sofort. Auch eine verspätete Antwort bringt sie nicht zurück.

### Seitenübersicht

Listen (Verlauf, Mails, Auswertung) haben oben eine Werkzeugleiste: Suche und die wichtigsten
Auswahlfelder in einer Zeile neben der Hauptaktion. Weitere Filter stehen unter **Mehr Filter**; dort
steht, wie viele davon aktiv sind. **Zurücksetzen** erscheint, sobald etwas gefiltert ist. Die Filter
stehen in der Adresse, ein Lesezeichen behält sie also.
Mails, Verlauf und Vorschlagsabgleich zeigen je Eintrag eine Zeile: Titel, Absender und Zeit, rechts
der Status als Plakette. Ein Klick auf den Titel öffnet die Mail bzw. den Vorschlag.

| Seite | Inhalt |
| --- | --- |
| **Verlauf** | jede Änderung und Entscheidung mit Version; filtern nach Suche, Status und Art, unter **Mehr Filter** nach Ereignis und Zeitraum |
| **Briefing** | Tagesüberblick über offene Entscheidungen und Termine |
| **Themen** | was als relevant gilt (Einstellungen → Themen): Übersicht, Suche, Bearbeitung mit Vorschau |
| **Lernen** | Lernlauf aus dem Postfach und Regeln aus Entscheidungen verbessern |
| **Auswertung** | Kosten, Dauern und Diagramme der KI-Aufrufe |
| **Status** | letzter Kontakt je Dienst, laufender Schritt; anklickbare Kennzahlen öffnen passende Übersichten |

Auf **Status** öffnet ein Klick auf eine der vier Kennzahlen die zugehörigen Einträge:
**Offene Vorschläge** und **Relevanzfragen** führen zu getrennten Übersichten mit
Details je Vorschlag beziehungsweise Mail. **Mails mit Fehler** öffnet die Mailablage
mit dem Filter „mit Fehler“. **Wartende Web-Aktionen** zeigt die Warteschlange mit
Links zu deinen einzelnen Aktionen. Andere Sitzungen werden ohne private Inhalte
aufgeführt. Auch bei null Einträgen ist die Übersicht erreichbar. „Übersicht aktualisieren“
lädt den aktuellen Stand; das Öffnen und Aktualisieren führt keine Aktion aus.
Darunter steht, wie viele Mails Mailhelp bisher vollständig verarbeitet hat (auch irrelevante
und doppelte); Telegram `/status` beginnt mit derselben Zahl. Während eine Mail neu analysiert
wird, zählt sie kurz nicht mit.

### Auswertung

Oben stehen die Kennzahlen als Kacheln; ein Klick öffnet die passenden Aufrufe. Die Links darüber
springen zu Diagrammen, Ablauf und der Tabelle „Nach Modell und Schritt“. Auf dem Telefon sind die
Diagramme zugeklappt (**Verlauf und Verteilung** öffnet sie). Ohne erfasste Aufrufe im Zeitraum steht
dort nur ein Hinweis.

**Auswertung** zeigt Kosten und Zeiten der KI-Aufrufe für den gewählten Zeitraum. Dauern
erscheinen in der passenden Einheit, etwa `4 Min. 12 s`, `20 Std. 54 Min.` oder
`3 Tage 4 Std.`; bei der summierten Aufrufdauer stehen die genauen Sekunden in Klammern
dahinter. Die summierte Aufrufdauer addiert alle Versuche, auch parallele, und ist keine
Durchlaufzeit.

Das Kostendiagramm zeigt eine gestrichelte Durchschnittslinie und ab 14 Tagen ein
7-Tage-Mittel. Die **Aufrufdauer** ist eine Punktwolke: jeder Punkt ein Aufruf, Kreuze sind Fehler,
die Linie ist der Median je Tag. **Rechenzeit je Verarbeitungsschritt** nennt Anteil und Dauer
jedes Schritts, der **Ablauf der Mailverarbeitung** zeigt alle Schritte in ihrer Reihenfolge und
markiert die größte Wartezeit; lokale Schritte heißen „lokal · nicht gemessen“.

Jeder Wert der Faktentabelle ist ein Link. Er öffnet die Aufrufliste mit passender
Voreinstellung, etwa nur die fehlgeschlagenen Aufrufe mit ihrer Ursache, die teuersten oder die
längsten. Status und Sortierung lassen sich dort ändern; „← Zurück zur Auswertung“ behält den
Filter. Einzelaufrufe gibt es nur für die Aufbewahrungsdauer der Metriken (Standard 90 Tage).

Mailhelp misst jeden Verarbeitungsschritt, nicht nur die KI-Aufrufe. Die Faktentabelle nennt
die **Durchlaufzeit je Mail** (ohne die Zeit, in der eine Mail auf deine Entscheidung wartet; diese steht
darunter). „Zeit je Verarbeitungsschritt“ zeigt, wie viel Zeit jeder Schritt tatsächlich braucht, der
Ablaufplan nennt je Schritt Dauer und KI-Anteil („davon KI“) und markiert die größte Wartezeit.
„Aufbereitung im Detail“ teilt die Aufbereitung in Zerlegen, Anhänge und Bilderkennung. Ein Klick
auf einen Schritt unter „Langsamste Durchläufe“ zeigt die langsamsten Mails dieses Schritts. Auf
**Status** steht beim laufenden Schritt, wie lange er üblicherweise dauert.

Antwortentwürfe legt Mailhelp nur im Entwurfsordner ab; es versendet nie Mails.
Antworten und Briefings werden nach einem Verbindungsabbruch zuerst im bisherigen
Ordner gesucht. Bei unklarer Antwort bleibt der Vorgang offen. Ein erneuter
Versuch ist erst möglich, wenn der Server das Fehlen eindeutig bestätigt.

Verschwindet bei der Suche für den Absender-PDF-Bericht eine einzelne Nachricht,
nennt die Vorschau die unvollständige Quelle. Die weiteren verfügbaren Treffer
erscheinen im Bericht. Bei einem Verbindungsfehler kann der Rest des Ordners fehlen.


## Web-Push ab 6.8.1

Die Einstellungen zeigen neun Prüfstufen für das angemeldete Gerät. Unter iOS
Mailhelp vom Home-Bildschirm als installierte Web-App über HTTPS öffnen.
Server-Push unter Einrichtung einschalten, gültigen VAPID-Kontakt eintragen und
neu starten. Anschließend das Gerät aktivieren. Fehlende Postfachkanäle lassen
sich nach einer ausdrücklichen, versionsgeprüften Vorschau ergänzen.

Ein Test-Push überträgt ausschließlich einen festen neutralen Typ. Anbieterannahme
und Geräterückmeldung sind getrennte Zustände; die sichtbare Systemmeldung muss
am Gerät geprüft werden. Nach Schlüsselwechsel oder 401/403 neu aktivieren.
429, 5xx und Netzwerkfehler bleiben wiederholbar. Eigene Änderungen und vor der
Aktivierung offene Vorschläge erzeugen keinen neuen Push. Abonnements, VAPID,
Aktivierungszeiten und Versionsherkunft im dauerhaften Datenverzeichnis sichern.
Einzelheiten: [Release 6.8](archiv/Release-6.8.md).

## Dokumentenarchiv

Unter **Suche → Dokumentenarchiv** kannst du auch nach einem Wort im Anhang suchen.
Ohne lesbaren Text helfen Dateiname, Absender, Betreff, Typ und Eingangsdatum.
**Dokument öffnen** zeigt den Text, die Quellmail und verfügbare Vorschauen oder Originale.
Mit **Kategorie bestätigen** kannst du die Zuordnung korrigieren. Die Filter verwenden
die Begriffe aus `document_categories` in `topics.yaml`. Die Vorgaben gelten für alle Postfächer.

**Weitere Quelle** führt zu einer weiteren Zustellung desselben Originals. Bei gleicher
Referenz kannst du die Fassungen vergleichen, die Zusammengehörigkeit bestätigen oder
sie trennen. Mit **Als gültig markieren** entscheidest du, welche Fassung du verwenden willst.
Eine spätere Zustellung ändert deine Wahl nicht automatisch.

Öffne eine Aufgabe oder einen Termin und wähle **Dokument auswählen**. Öffne die gewünschte
Fassung und bestätige **Fassung verknüpfen**. Du kannst auch direkt im Archiv ein Ziel wählen.
Ein Hinweis auf eine neuere Fassung bietet einen Wechsel an. Prüfe vor dem Wechsel den Inhalt.
Der Bezug bleibt in Mailhelp. Beim Entfernen bleiben andere Bezüge bestehen.

Prüfe Vertragsangaben am Original. Bei `Kündigung bis: 31.12.2027` zeigt Mailhelp den genannten
Stichtag. Bei `Vertragsende: 31.12.2027` und `Kündigungsfrist: 3 Monate vor Vertragsende`
ergibt die Rechnung den 30.09.2027. Jede Angabe muss auf einer eigenen Zeile stehen.
Verlängerungen werden als Beleg angezeigt. Es wird kein weiterer Vertragszeitraum unterstellt.
Bei Unklarheiten oder einem Nachtrag prüfe die maßgebliche Fassung erneut.
Mailhelp sendet keine Kündigung und erstellt keinen Kalendereintrag.

## Datenschutz und Export

Die Mailansicht zeigt den Anzeigenamen und die Adresse aus der Absenderzeile getrennt.
Trage für eine Person oder Einrichtung im persönlichen Kontext auch die geprüfte
Mailadresse und bekannte Vertretungsadressen als Aliase ein. Gib das Profil für die
ganze Instanz frei. Ein unbekannter Name allein löst keine Warnung aus. Eine andere
Adresse im Namen, Abweichungen und ähnliche Namen können einen Hinweis auslösen.
Bei Terminabsagen siehst du die Angaben auch vor der Entscheidung in Telegram und im Web.
Vergleiche sie bei Zweifeln über einen bekannten Kontaktweg. Die Absenderzeile belegt keine Identität.

Unter **Einstellungen → Datenschutz** zeigt **KI-Anfragen und Datenarten** die Metadaten.
Öffne eine Zeile, um Dienst, Modell, Datenarten und verfügbare Quelle zu sehen.
Eine gestartete Anfrage belegt keinen Empfang. Auch eine empfangene Antwort kann
inhaltliche Fehler enthalten. Bei einem Abbruch kann der Empfang unklar bleiben.
Die Messung verwendet `metrics.enabled` und `metrics.retention_days`. Hinweise auf
wiederverwendete Ergebnisse folgen der Aufbewahrung des Verarbeitungsverlaufs.
Ältere Messdaten können Lücken haben.

**Export herunterladen** erstellt eine unverschlüsselte ZIP-Datei für deine Sitzung.
Verwahre sie geschützt. Die Anforderung gilt einmalig für fünf Minuten. Bei Änderungen
an deinen Daten oder nach einem Abbruch öffne Datenschutz neu. Die Datei enthält eine Übersicht,
strukturierte Daten, verfügbare Originale unter neutralen Dateinamen und `manifest.json`.
Prüfe dort fehlende Teile, leere Kategorien und SHA-256-Prüfsummen. Originalnamen stehen
in `originals.json`. Es gibt keine dauerhafte Downloadadresse. Eine bereits gespeicherte
Kopie bleibt bei dir, auch wenn du dich abmeldest.

## Verbrauch, Einsparungen und langsame Schritte

Die Seite **Verbrauch** zeigt je Postfach und Schritt, wie viele KI-Aufrufe der Vorfilter und
wiederverwendete Ergebnisse im gewählten Zeitraum vermieden haben. Diese Anzahl ist belegt. Punkte und
Tokens daneben sind eine Schätzung: Mailhelp multipliziert die Anzahl mit dem mittleren Verbrauch echter
Aufrufe desselben Postfachs und Schritts. „n“ nennt die Zahl dieser Vergleichswerte. Ohne Vergleichswert
steht ein Strich. Geldbeträge sieht nur der Betreiber. Für die Schätzung startet kein KI-Aufruf.

**Hoher Tagesverbrauch** erscheint, wenn der heutige Verbrauch mindestens doppelt so hoch ist wie der
mittlere Verbrauch der sieben Vortage. Fehlt an einem dieser Tage ein Verbrauch, entfällt der Vergleich.
Zusätzlich lässt sich unter **Einstellungen → Kosten und Messung** eine feste Punktzahl angeben. Eine geänderte
Punktebewertung nennt der Hinweis eigens. Er stoppt keine Verarbeitung.

Unter **Probleme** nennt **Drei langsame Fälle in Folge** den betroffenen Schritt: KI-Verarbeitung,
Anhangsextraktion, Mailabruf, Warteschlange oder Anbieterabgleich. Dafür müssen die letzten drei Fälle
mindestens eine Sekunde und doppelt so lange gedauert haben wie üblich, bei wenigstens elf Messungen. Große
Mails ab 1 MB werden nur untereinander verglichen. Wartezeiten auf deine Entscheidung zählen nicht. Ist ein
Fall wieder normal schnell, verschwindet der Hinweis.

Der Betreiber kann je Schritt zwei Modelle einrichten, eines für einfache und eines für anspruchsvolle
Mails. Mailhelp wählt vor dem Aufruf genau eines davon. Den Grund zeigt **Datenschutz** bei der
KI-Anfrage unter „Modellwahl“. Ohne diese Einrichtung gilt die feste Auswahl.
