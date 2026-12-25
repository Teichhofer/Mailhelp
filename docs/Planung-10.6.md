# Mailhelp 10.6 – Kalender und intelligente Zeitplanung

**Umgesetzt · 25. Dezember 2026** · [Abnahme 10.6.6](Release-10.6.md) · [Gesamtplan](Planung-bis-11.0.md) · [Prüfregeln](Planung-bis-11.0.md#prüfregeln) · [Abnahme 10.5](Release-10.5.md) · [Weiter zu 10.7](Planung-10.7.md)

**Ziel** ist ein Kalender, in dem man eine beliebige Woche oder einen Monat überblickt, einen Termin öffnet und seine aktuellen Unterlagen findet. Die wichtigste Unterscheidung ist jederzeit sichtbar. Was steht beim Anbieter, was hat Mailhelp erst vorgeschlagen und welche Informationen fehlen?

[Bedienablauf](#bedienablauf) · [Commitfolge](#commitfolge) · [Kalender](#ap-42) · [Terminvorbereitung](#ap-45) · [Abnahme](#gemeinsame-abnahme) · [Rückkehr](#rückkehr)

## Bedienablauf

Eine Schulsitzung wurde von Mittwoch 9 Uhr auf Donnerstag 11 Uhr verlegt. Zwei Wochen später gibt es einen zweiten Termin mit demselben Titel.

1. **Kalender** öffnet die aktuelle Kalenderwoche. Über **Monat** und **Heute**, **Zurück**, **Weiter** oder ein Datum wählt die Nutzerin den Zeitraum. Der Filter zeigt die für sie verfügbaren Kalender mit Profilnamen.
2. Im Monat wählt sie Donnerstag. **Woche anzeigen** öffnet die passende ISO-Woche und setzt den Fokus auf Donnerstag. Auf dem Telefon führt derselbe Weg über eine nach Tagen gegliederte Liste.
3. Solange die Änderung aussteht, bleibt Mittwoch der Kalenderstand. Am Donnerstag steht **Verschiebung vorgeschlagen**. Nach bestätigter und beim Anbieter geprüfter Änderung steht der Termin nur noch am Donnerstag. Im Verlauf bleibt der frühere Zeitpunkt sichtbar.
4. Ein Klick auf den Termin öffnet **Terminvorbereitung**. Oben stehen Datum, Uhrzeit, Zeitzone, Ort und Stand der Prüfung. Darunter folgen Änderungen, offene Aufgaben, Mails und Unterlagen. Die zweite Sitzung hat eigene Unterlagen.
5. Die Nutzerin öffnet die neueste passende Mail und kehrt über **Zurück zum Termin** und **Zurück zum Kalender** zum selben Filter, Datum und Eintrag zurück. Private Fremdtermine zeigen lediglich **Belegt** und haben keine Detailaktion.

**Abgrenzung.** Die lokale Übersicht [`/woche`](../src/mailhelp/web/week_overview.py) bleibt der schnelle Blick auf die nächsten sieben Tage einschließlich Aufgaben und Fristen. Die [Tagesvorschau](../src/mailhelp/web/calendar_day_site.py) bleibt beim Bearbeiten eines Vorschlags verfügbar. Beide erhalten einen Link zum passenden Datum. Erst das Öffnen des Kalenders löst die zusätzlichen Kalenderabrufe aus. 10.6 liest gebundene Ziele und vorhandene Mailhelp-Daten. Neue Kalender verbinden, Termine verschieben oder löschen, Einladungen verschicken und automatische KI-Zusammenfassungen gehören nicht zum neuen Bedienweg.

## Commitfolge

Ausgangsstand ist **10.5.6** (`58f4bc8f`). Die beiden fachlichen Pakete bleiben AP 42 und AP 45. Damit jeder Teil separat geprüft und zurückgenommen werden kann, ersetzt diese Aufteilung die bisherigen zwei Zielstände. Alle Nummern sind geplant. Ein zusätzlicher Korrekturcommit verschiebt die folgenden Patchnummern.

| Stand | Geplanter Commit | Voraussetzung | Sichtbares oder prüfbares Ergebnis |
| --- | --- | --- | --- |
| 10.6.0 | Mailhelp 10.6.0 – AP 42a – Kalenderzeiträume und Tagesbelegung berechnen | [AP 16](Planung-10.2.md#ap-16) | Reine Berechnung mit Zeit- und Datenschutztests |
| 10.6.1 | Mailhelp 10.6.1 – AP 42b – Gebundene Kalender je Zeitraum lesen | 42a, [AP 03](Planung-10.1.md#ap-03) | Getrennte Ergebnisse und Fehler je Kalender |
| 10.6.2 | Mailhelp 10.6.2 – AP 42c – Wochenkalender mit Filtern und Vorschlägen anzeigen | 42b | Erste nutzbare Kalenderseite für beide Rollen |
| 10.6.3 | Mailhelp 10.6.3 – AP 42d – Monatsansicht und mobile Tageslisten ergänzen | 42c | Monat, Tagesauswahl und Wechsel zur Woche |
| 10.6.4 | Mailhelp 10.6.4 – AP 45a – Termine ihren belegten Quellen zuordnen | 42b, [AP 19](Planung-10.4.md#ap-19), [AP 27](Planung-10.3.md#ap-27) | Eindeutige Zuordnung, getrennte Kandidaten und Ausschlüsse |
| 10.6.5 | Mailhelp 10.6.5 – AP 45b – Terminvorbereitung mit Aufgaben und Unterlagen öffnen | 42d, 45a | Termin → Mail oder Anhang → zurück zum Kalender |
| 10.6.6 | Mailhelp 10.6.6 – Abnahme – Kalender und Terminvorbereitung gemeinsam prüfen | 42a–42d, 45a–45b | Integrationsprüfung, Upgrade, Rückkehr und Releasebericht |

Jeder Teil erhält einen eigenen Commit mit Tests. Die nachfolgend genannten neuen Dateien und Routen sind Umsetzungsvorschläge. Verlinkte Quelldateien existieren im Ausgangsstand. Der erste Einstieg für Nutzer erscheint mit 42c, die Detailaktion erst mit 45b. Bis dahin gibt es keine leeren Menüpunkte.

## AP 42

### 42a – Zeitraum, Zeitzone und Belegung

**Bausteine.** In `review/calendar_period.py` eine reine Berechnung ergänzen. Aus [`review/calendar_day.py`](../src/mailhelp/review/calendar_day.py) die Berechnung von Tagesgrenzen, Intervallen und Sichtbarkeit gemeinsam nutzbar machen. Die Tagesvorschau mit ihren bisherigen Tests absichern. Eine Kalenderwoche darf keinen künstlichen Vorschlag benötigen.

1. Eingaben sind Ansicht, lokales Bezugsdatum und konfigurierte IANA-Zeitzone. Die Woche beginnt montags und endet vor dem nächsten Montag. Für die Beschriftung ISO-Wochenjahr und Wochennummer gemeinsam ermitteln. Die Monatsansicht zeigt die vollständigen Montag-bis-Sonntag-Zeilen, die den Monat schneiden, also 28, 35 oder 42 Tage.
2. Für den Anbieter die lokale Mitternacht des ersten Tages und des Tages nach dem letzten sichtbaren Tag einzeln nach UTC umrechnen. Das Ende ist exklusiv. Zeitspannen schneiden einen Tag, wenn sie vor dessen Ende beginnen und nach dessen Beginn enden. Bei Dauer null gilt der Starttag. Ganztägige Daten bleiben Kalenderdaten. Ein Enddatum am Freitag schließt Freitag aus.
3. Jeden Termin einmal identifizieren und für jeden betroffenen Tag einen sichtbaren Abschnitt erzeugen. Fortsetzungen kennzeichnen. Gesamtzahlen zählen die Identität einmal. Ganztägige zuerst, dann Uhrzeit, dann stabiler Schlüssel. Zwei lokale 02:30 Uhr bei der Herbstumstellung nach UTC sortieren und den UTC-Versatz anzeigen.
4. Gemeinsames Lesemodell festlegen. `CalendarPeriod` enthält Ansicht, Bezugsdatum, lokale Tage und UTC-Grenzen. `CalendarItem` enthält interne Identität, Anzeigezeit, Herkunft, Sichtbarkeit und erlaubte Anzeigefelder. `CalendarSourceResult` enthält Profil, Status, Prüfzeit und Einträge. Keine Anbietermodelle direkt an HTML oder JSON übergeben.
5. Die Regel für fremde private und vertrauliche Termine aus der Tagesvorschau vor der Darstellung anwenden. Bei reinem Belegungsrecht ebenfalls nur Zeit und „Belegt“ liefern. Titel, Ort, Konferenzlink, Quelle und anklickbare Identität schon im Anzeigemodell entfernen. Auch zugängliche Beschriftungen, Tooltips und Protokolle prüfen.

**Abnahme 42a.** In `tests/review/test_calendar_period_106.py` die Grenzfälle K01–K04 der [Testmatrix](#testmatrix) ohne Netzwerk prüfen. [Bestehende Tagesvorschau](../tests/review/test_calendar_day_preview_912.py) unverändert mitprüfen. Ein Fehler im Zeitraum muss vor dem ersten Anbieteraufruf auffallen.

### 42b – Kalenderquellen und unvollständige Antworten

**Anschluss.** [`app/composition_web.py`](../src/mailhelp/app/composition_web.py) bindet bereits `bound_reader` aus [`web/calendar_day_site.py`](../src/mailhelp/web/calendar_day_site.py) an die aktuell geladenen Dienste. Für die Kalenderseite eine nur lesende Schnittstelle bereitstellen. Sie erhält ausschließlich die nach Rollen- und Profilprüfung ausgewählten Ziele. Für den Fensterabruf `fetch_events_in_window(..., strict=True)` verwenden. Die heutigen Adapter vorab auf die folgenden Unterschiede prüfen.

| Quelle | Ausgangslage und Umsetzung | Nachweis je Adapter |
| --- | --- | --- |
| [Google Kalender](../src/mailhelp/external/calendar.py) | Die Abfrage nutzt bereits `singleEvents` und Folgeseiten. Unerwartete Eintragslisten, ungültige oder wiederholte Seitentoken dürfen im strikten Pfad keinen vollständigen Erfolg liefern. Abgesagte Vorkommen ausschließen. | 51 Einträge auf zwei Seiten, wiederholtes Token, Fehler auf Seite zwei, verschobene Einzelinstanz |
| [Outlook](../src/mailhelp/external/microsoft_calendar.py) | Die bestehende `calendarView`-Abfrage und Seitennavigation verwenden. Serienbezug und ursprünglichen Beginn im Lesemodell ergänzen, soweit der Anbieter sie liefert. Abgesagte Ereignisse auslassen und Vertraulichkeit übernehmen. | Zweite Seite, ganztägig, private Fremdeinladung und verschobenes Vorkommen |
| [CalDAV](../src/mailhelp/external/caldav.py) | [`event_summary`](../src/mailhelp/external/icalendar_data.py) behandelt Einzeltermine und kann Serien auslassen. Für die Zeitraumansicht expandierte Instanzen mit UID und ursprünglichem Serienzeitpunkt verarbeiten. Bei nicht auflösbaren Serien die Quelle als unvollständig ausweisen. | Einzeltermin, Ausnahme, Absage und nicht expandierbare Serie. Keine fiktive freie Zeit |
| Kein lesbares Ziel | Fehlende Zielwahl, Datei ohne Lesefunktion und getrennte Verbindung unterscheiden. Nur erlaubte bestehende Lösungslinks anbieten. | Lokale Vorschläge bleiben erreichbar. Ein Kunde sieht keine Betreiberaktion. |

**Ablauf je Anfrage**

1. Sitzung und Rolle prüfen, die aktiven Zielprofile serverseitig ermitteln und die erlaubte Auswahl bilden. Kein beliebiges Kalenderkonto über URL-Parameter zulassen. Mehrere Postfächer mit demselben gebundenen Kalender teilen sich einen Abruf. Postfachrechte für Mailquellen bleiben getrennt.
2. Pro eindeutigem Ziel einen logischen Abruf für das ganze sichtbare Fenster starten. Folgeseiten gehören zum selben Abruf. Anbieteraufrufe außerhalb der Zustandssperre ausführen. Zeitlimits und Wiederholungsregeln der bestehenden Adapter respektieren. Ein langsames Ziel darf die Anzeige erfolgreicher Ziele nicht verhindern.
3. Je Ziel zwischen **vollständig**, **unvollständig**, **nicht erreichbar** und **kein lesbarer Kalender** unterscheiden. Bei einem Teilfehler nur nachweislich gelesene Einträge zeigen. Bei fehlender Berechtigung alle Details dieser Quelle verwerfen. Ein leerer Kalender ist nur bei vollständiger, erfolgreicher Antwort leer.
4. Vor Ausgabe Sitzung, aktive Bindung und geladene Konfigurationsversion erneut prüfen. Eine verspätete Antwort des alten Kalenders nach Zielwechsel verwerfen. Rohdaten, Tokens, Mailbetreffe und Anbieterfehlermeldungen aus Protokollen heraushalten.
5. [`CalendarOverlapEvent`](../src/mailhelp/external/contracts.py) wird auch für den Abgleich genutzt. Zusätzliche Serien- und Sichtbarkeitsfelder von dessen Eingaben ausschließen. Bei strengerem Verhalten den bisherigen Umgang mit nicht strikten Abrufen und den Schreibabgleich separat testen.

**Abnahme 42b.** `tests/external/test_calendar_windows_106.py` und `tests/review/test_calendar_sources_106.py` mit simulierten Diensten ergänzen. Ein Zeitlimit bei B erhält die Termine von A. Bei zwei Profilen mit identischer Bindung und einem unabhängigen Ziel entstehen zwei logische Fensterabrufe, auch im 42-Tage-Monat. Den Fall „nicht lesbar“ gegen eine wirklich leere Antwort testen. Kein automatischer Wechsel auf einen anderen Kalender.

### 42c – Wochenansicht und Kalenderfilter

1. `web/calendar_site.py` über [`web/site.py`](../src/mailhelp/web/site.py) mit `site.signed_in` registrieren. Die zulässigen GET-Routen in [`web/permissions.py`](../src/mailhelp/web/permissions.py) ergänzen. Einstieg in der [Navigation](../src/mailhelp/web/pages.py), in der [Siebentageübersicht](../src/mailhelp/web/week_overview.py) und in der Tagesvorschau einbauen. Bestehende Aufrufe von `/woche` bleiben lokal.
2. `GET /kalender?ansicht=woche&datum=2026-12-31&profil=1&profil=2` ist ein geplanter Direktlink. Ohne Parameter gelten aktuelle Woche und alle erlaubten Kalender. Die Auswahl ist eine Liste von Profilnummern. Doppelte Nummern zusammenführen. Unbekannte Ansicht, widersprüchliche Einzelfelder und ungültiges Datum als Eingabefehler behandeln. Bei unzulässigem Profil keine fremden Daten und keinen stillen Rückfall auf alle liefern.
3. Mit [`AgendaEntry`](../src/mailhelp/review/view_models.py) die lokalen Kandidaten eingrenzen und die aktuelle [Vorschlagsversion](../src/mailhelp/domain/proposal.py) für Profil, Ziel und externe Identität laden. Die Agenda enthält diese Bindung nicht vollständig. Nur Termine einbeziehen. Offene Aufgaben und Wiedervorlagen bleiben in `/woche` und später in der Terminvorbereitung.
4. Die Wochenansicht erhält eine Kopfzeile mit Zeitraum, ISO-KW, Datumsauswahl und Kalenderfilter. Sieben Tagesabschnitte zeigen ganztägige und zeitgebundene Einträge. Text und Symbol unterscheiden **Kalender**, **Vorschlag**, **Änderung offen** und **Prüfung ausstehend**. Ein Vorschlag führt in seine bestehende Detailansicht. Seine Freigabe erfolgt weiter im bisherigen Verfahren.
5. Bei gestörten Quellen oberhalb der Tage betroffenen Kalender, Prüfzeit und erlaubten nächsten Schritt nennen. **Erneut laden** behält den Filter. Ohne vollständig gelesene Quellen lautet der leere Zustand etwa „Keine weiteren Termine sichtbar. Kalender Arbeit konnte nicht geprüft werden.“ Keine Aussage über freie Zeit ableiten.

| Konstellation | Darstellung |
| --- | --- |
| Geprüfte Anlage und identischer Anbietereintrag | Ein Eintrag mit Herkunft. Gegen gleichen Titel allein nie zusammenführen. |
| Verschiebung oder Absage offen | Original am bestätigten Zeitpunkt und klar gekennzeichneter Vorschlag. Bei Verschiebung den neuen Zeitpunkt nennen. |
| Schreiben unklar oder in Prüfung | Bestehenden Anbieterstand erhalten und zur Einzelprüfung führen. Keine erneute Ausführung. |
| Lokal bestätigt, im Fenster nicht gefunden | Bei vollständiger Quelle als Abweichung zur Prüfung kennzeichnen. Bei Ausfall als ungeprüften letzten Stand zeigen, sofern weiterhin zugänglich. |
| Abgelehnt, entfernt oder simuliert | Nicht als tatsächliche Belegung zählen. Ein unabhängig eingelesener Termin bleibt sichtbar. |
| Privater Fremdtermin mit möglicherweise passender Mail | Nur **Belegt**. Keine Verknüpfung oder ergänzende Angaben über den Kalender offenlegen. |

**Abnahme 42c.** `tests/web/test_calendar_week_106.py` prüft Direktlinks, Filter, Rechte und alle Tabellenzeilen. Neue Browserfälle prüfen deutsche und englische Navigation sowie Formulare ohne JavaScript. [Bisherige Wochenansicht](../tests/web/test_week_overview_102.py) und [Tagesvorschau](../tests/web/test_calendar_day_912.py) bleiben funktionsfähig.

### 42d – Monatsansicht und mobile Navigation

- **Monatsraster.** Dieselbe Route mit `ansicht=monat` verwenden. Je Zelle Datum, unterscheidbare Einträge und bei Platzmangel einen Link wie „3 weitere“ zur vollständigen Tagesliste zeigen. Randtage als Vormonat oder Folgemonat kennzeichnen. Der Tageswechsel im selben Raster benötigt keinen weiteren Kalenderabruf.
- **Datum und Filter.** **Heute** springt auf das lokale Datum. Vor und zurück bewegt die Woche um sieben Tage, den Monat um einen Kalendermonat. Den 31. Januar beim Wechsel in den Februar auf dessen letzten Tag begrenzen. Wechsel zwischen Woche und Monat behält Bezugsdatum und Filter. Nachbarwochen über die Jahresgrenze hinweg unterstützen.
- **Mobil und Tastatur.** Bei 320 und 390 Pixel Breite dieselben Tage und Aktionen als nach Datum gruppierte Liste darstellen. Keine horizontale Seitennavigation erzwingen. Heute, Auswahl und Fehler durch Text kennzeichnen. Tabellenüberschriften, Fokusreihenfolge und verständliche Linknamen vorsehen. Keine Funktion setzt Ziehen, Hover oder Wischen voraus.
- **Rücksprung.** Per URL nur validierte Kalenderparameter und ein internes Tagesziel mitgeben. Aus ihnen die Rückkehradresse neu aufbauen. Keine frei angegebene Rücksprung-URL übernehmen. Beim Zurückkehren den betreffenden Tag fokussieren, auch wenn der Termin inzwischen verschoben oder entfernt wurde.

**Abnahme 42d.** `tests/web/test_calendar_month_106.py` und `ui_tests/test_ui_calendar_106.py` prüfen K01–K08, einen Tag mit vielen Einträgen, Browser-Zurück, Tastatur und schmale Geräte. Dieselben Daten liefern im Monatsraster und in der Liste dieselben Tageszahlen.

## AP 45

### 45a – Eindeutige Terminidentität und Quellenauswahl

**Ergebnis.** Ein neuer rein lesender Dienst `review/event_context.py` ermittelt die zulässigen Quellen eines Vorkommens. Die Zusammenfassung entsteht aus vorhandenen strukturierten Angaben. Ein Modellaufruf oder ein neuer dauerhafter Suchindex ist dafür nicht vorgesehen.

1. **Kalenderstand bestimmen.** Interner Schlüssel aus Anbieter, stabil gebundenem Konto, Kalender und Ereignis-ID. Die [Zielbindung](../src/mailhelp/domain/verification.py) gegen die aktuelle Profilbindung prüfen. Bei Serien zusätzlich Serienkennung und ursprünglichen Beginn der Instanz heranziehen. Eine verlegte Uhrzeit ändert den angezeigten Beginn, nicht die ursprüngliche Zuordnung.
2. **Direkte Belege suchen.** Über geprüfte Schreibbelege und aktuelle [Vorschläge](../src/mailhelp/domain/proposal.py) mit passender externer ID oder eindeutig bestätigter Ziel-ID die Quellmails bestimmen. Eine ID allein reicht bei mehreren Konten nicht. Zu jedem Treffer Herkunft und Begründung intern mitführen.
3. **Einladungen einordnen.** [`InvitationIdentity`](../src/mailhelp/domain/proposal_models.py) und die Vergleichsregeln in [`invitation_match.py`](../src/mailhelp/proposals/invitation_match.py) verwenden. UID, ursprüngliches Vorkommen, Absender und Revisionsfolge prüfen. Eine höhere `SEQUENCE` kennzeichnet eine neuere Einladung, keine bestätigte Kalenderänderung. Keine Vorschlagsänderung über `assign` oder `CalendarTargetFinder.choose` auslösen.
4. **Vorgang und Verlauf ergänzen.** Für einen eindeutigen Treffer über [`review/cases.py`](../src/mailhelp/review/cases.py) den Vorgang desselben Postfachs lesen. Offene Punkte aus dessen aktueller Sicht beziehen. [`web/mail_threads.py`](../src/mailhelp/web/mail_threads.py) nur für noch freigegebene Nachrichten verwenden. Weitere Mails im Vorgang als Kontext kennzeichnen. Bei mehreren Terminen im selben Vorgang keine Unterlagen des anderen Termins automatisch zuordnen.
5. **Mehrdeutigkeit auflösen.** Eindeutige Quellen direkt anzeigen. Bei widersprüchlichen Belegen die erlaubten Kandidaten mit Datum, Absender und Zuordnungsgrund zur Wahl stellen. Die Wahl öffnet nur diese Quelle für die aktuelle Ansicht. Sie ändert keine Zuordnung im Bestand. Eine dauerhafte Zuordnung geschieht über die bestehende Vorgangsverwaltung. Titelähnlichkeit allein ergibt keinen Treffer.
6. **Letzte Rechteprüfung.** Vor Rückgabe jeden Treffer auf Postfachzugriff, Quelle, Freigabe und Aufbewahrung prüfen. Entzogene Inhalte mitsamt Dateinamen und Textausschnitten weglassen. Pro Mail-ID und Anhang nur einmal anzeigen, auch wenn Einladung, Verlauf und Vorgang auf dieselbe Mail verweisen.

**Abnahme 45a.** In `tests/review/test_event_context_106.py` die Fälle V01–V05 mit zwei Postfächern, zwei gleichnamigen Terminen, mehreren Revisionen und einem verschobenen Serienvorkommen prüfen. [Einladungsabgleich](../tests/services/test_invitation_match_911.py) und [Vorgänge](../tests/web/test_cases_104.py) als Regressionen mitführen. Kein Aufruf eines Schreibdienstes oder KI-Modells.

### 45b – Terminvorbereitung und sichere Rückkehr

**Zugriff.** In `web/event_context_site.py` eine angemeldete GET-Route `/kalender/termin/<referenz>` vorsehen. Der Link enthält eine undurchsichtige, an Sitzung und Zielbindung gebundene Referenz sowie validierte Ansichtsparameter. Keine Anbieter-URL, Mailadresse oder Termindaten in der Referenz ablegen. Ein möglicher Weg ist eine kurzlebige serverseitige Zuordnung im Arbeitsspeicher mit begrenzter Größe. Diese speichert nur Schlüssel und den Zeitraumausschnitt. Nach Neustart oder Ablauf die Kalenderansicht zum erneuten Öffnen anbieten.

**Beim Öffnen** Berechtigung und Zielbindung neu ermitteln, das Vorkommen aus dem Kalender erneut prüfen und erst danach Quellen laden. Ist das Ereignis außerhalb des Fensters verschoben, nur über eine verlässlich gebundene Einzelabfrage nachsehen. Fehlender Zugriff, Löschung und nicht eindeutige Auflösung dürfen keine alten Unterlagen anzeigen. Bei einer privaten Fremdbelegung wird keine Referenz erzeugt. Ein manipulierter oder fremder Link liefert eine neutrale Antwort ohne Hinweis auf die Existenz des Eintrags.

| Abschnitt der Seite | Inhalt und Aktion | Verhalten bei fehlenden Daten |
| --- | --- | --- |
| Termin | Aktuell geprüfter Beginn, Ende, Zeitzone, Ort, Kalender und Prüfzeit | Bei Ausfall erneutes Prüfen anbieten. Keine alte Uhrzeit als aktuell ausgeben. |
| Was hat sich geändert? | Bestätigte Änderung mit vorherigem und neuem Wert, Datum und Beleg. Offene Widersprüche gesondert kennzeichnen. | Fehlende Historie kenntlich machen. Eine Rundmail überschreibt keinen bestätigten Stand. |
| Noch offen | Aufgaben, Fälligkeit, Vorgang und Link zur bestehenden Aufgabe | Erledigte Punkte ausblenden. Bei keinem offenen Punkt kurzen Leerzustand anzeigen. |
| Nachrichten | Neueste zugeordnete Nachricht zuerst, darunter ältere Quellen und gesondert Vorgangskontext | Nur die für die Sitzung lesbaren Nachrichten anzeigen. Gleichnamige Fremdtermine bleiben getrennt. |
| Unterlagen | Dateiname, Quellmail, vorhandene Vorschau oder Download | Fehlende, abgelaufene oder gesperrte Anhänge weglassen. Keine erneute Beschaffung beim Postfachanbieter. |

Anhänge über die bestehenden Prüfungen in [`web/review_site.py`](../src/mailhelp/web/review_site.py) und [`processing/attachments.py`](../src/mailhelp/processing/attachments.py) öffnen. Beim tatsächlichen Zugriff erneut prüfen. Originale bleiben Downloads. Mail-, Datei- und Anbieterdaten als nicht vertrauenswürdig behandeln und korrekt maskieren. Die bestehende Mailansicht erhält nur für eine gültige Herkunft den Rücklink zum Termin. Die Standardantworten mit [`Cache-Control: no-store`](../src/mailhelp/web/http.py) beibehalten.

**Anschluss an 10.8.** Für eine Unterlage reichen zunächst Quellmail, Anhangindex und erlaubte Aktionen. [AP 66](Planung-10.8.md#ap-66) kann später einen weiteren Quellentyp mit Dokument-ID und Version ergänzen. 10.6 muss ohne Dokumentenarchiv, Datenmigration oder Kopie der Datei funktionieren. [AP 46](Planung-10.7.md#ap-46) kann die Datumslinks für Dashboardkarten nutzen.

**Abnahme 45b.** `tests/web/test_event_context_site_106.py` und `ui_tests/test_ui_event_context_106.py` prüfen das Öffnen, den Zugriffsentzug zwischen Anzeige und Download, die Quellenwahl, einen Neustart und den Rücksprung. Bei einem Termin ohne Mailhelp-Bezug genügt die Terminansicht mit dem Hinweis „Keine zugeordneten Nachrichten oder Unterlagen“.

## Testmatrix

Alle Daten sind synthetisch. Kalender, Mailabruf und KI durch Testdoppel ersetzen. Die angegebenen Werte sind Abnahmekriterien für die künftige Implementierung.

| Fall | Eingabe oder Störung | Erwartetes Ergebnis |
| --- | --- | --- |
| K01 | Datum 01.01.2027, Woche und Monat | ISO-KW 53/2026 vom 28.12.2026 bis 03.01.2027. Monatsansicht Januar 2027 behält den 1. Januar als Auswahl. |
| K02 | Februar 2027, Februar 2028, August 2026 | 28, 35 und 42 sichtbare Tage einschließlich der Randtage. Der 29.02.2028 ist auswählbar. |
| K03 | `Europe/Berlin` am 29.03. und 25.10.2026 | Lokale Tage umfassen 23 und 25 Stunden. Beide realen Herbstzeitpunkte um 02:30 bleiben unterscheidbar. |
| K04 | Ganztägig 29.12. bis exklusiv 01.01., dazu 23:00–00:00 Uhr | Drei Tagesabschnitte für den ersten Termin, einer für den zweiten, zwei eindeutige Termine insgesamt. |
| K05 | A liefert 51 Einträge, B bricht bei Seite zwei ab, C hat keine Zielwahl | A bleibt vollständig. B und C haben getrennte Hinweise. Keine Aussage über freie Zeit. Ein erneuter Abruf kann die Hinweise auflösen. |
| K06 | Fremdtermin enthält markanten privaten Titel, Ort und Besprechungslink | Nur „Belegt“ und Zeit. Keine Details in HTML, JSON, zugänglichen Namen, Logs oder Terminreferenzen. |
| K07 | Zielprofil wechselt während des Abrufs, danach wird ein alter Link geöffnet | Weder die verspätete Antwort noch ein alter Link gibt Daten des vorigen Kontos preis. |
| K08 | Bereits eingetragene Sitzung, offene Verlegung, bestätigter Wechsel, verlorene Schreibantwort | Den jeweiligen Status aus der Tabelle zu 42c anzeigen. Der Kalender löst selbst keinen Schreibversuch aus. |
| V01 | Identischer Titel bei zwei Terminen und dieselbe externe ID in zwei Konten | Nur die jeweils belegten Mails und Unterlagen des erlaubten Ziels erscheinen. |
| V02 | Eine Serieninstanz wechselt von Mittwoch 9 Uhr auf Donnerstag 11 Uhr, die Folgewoche bleibt unverändert | Zuordnung über ursprüngliches Vorkommen. Der neue Zeitpunkt steht oben und der alte im Verlauf. Die Folgewoche bleibt getrennt. |
| V03 | Neuere unbestätigte Einladung, ältere verspätete Antwort, zwei mögliche Quellen | Aktueller Anbieterstand bleibt erhalten. Widerspruch und Kandidaten sind sichtbar. Die Wahl erzeugt keine dauerhafte Änderung. |
| V04 | Anhang wird nach Seitenaufruf gesperrt, Freigabe gesendeter Mails entfällt | Der alte Download scheitert. Nach Neuladen verschwinden gesperrte Unterlagen und zurückgezogene Angaben vollständig. |
| V05 | Gleiche Mail über Vorgang und Einladung, eine offene und eine erledigte Aufgabe | Eine Mail, ein Eintrag pro Anhang, eine offene Aufgabe. Der Vorgang bleibt erreichbar. |
| V06 | Sitzungsende, Neustart oder fremde Referenz, externer Rücklink als Parameter | Keine Termindetails für Unberechtigte und keine externe Weiterleitung. Nach erneuter Anmeldung den Kalender frisch öffnen. |

## Gemeinsame Abnahme

**10.6.6** verbindet die Pakete in einem durchgängigen Test. Den Ablauf als `tests/services/test_joint_acceptance_106.py` und `ui_tests/test_ui_acceptance_106.py` vorsehen.

1. Mit zwei Postfächern, zwei Kalendern, einem privaten Fremdtermin, zwei gleichnamigen Sitzungen und einem offenen Änderungsvorschlag starten. Den lokalen Siebentageblick öffnen und null Anbieterabrufe nachweisen.
2. Monat → Woche → verschobene Sitzung → Vorbereitung → neueste Mail → zurück ausführen. Bezugsdatum, Filter und Fokus vergleichen. Kalender B währenddessen ausfallen und wieder erreichbar werden lassen. Die Daten von A bleiben lesbar.
3. Eine Quelle entziehen und die alte Referenz erneut öffnen. Die Unterlage darf auch über den direkten Download nicht mehr zugänglich sein. Dann einen Neustart mit dem gleichen synthetischen Bestand durchspielen.
4. Über alle Schritte die externen Schreibaufrufe und KI-Aufrufe zählen. Erwartet werden jeweils **null**. Vorschlagsversionen, Bestätigungen, Schreibbelege und Vorgangszuordnungen bleiben unverändert. Normale Sitzungspflege und Diagnoseprotokolle getrennt betrachten.
5. Die Bedienwege auf Desktop, 390 und 320 Pixel Breite auf Deutsch und Englisch mit Kunden- und Betreiberrolle prüfen. Tastatur, sichtbarer Fokus, Kontraste, lange Titel, leere Tage, fehlende Berechtigungen und bedienbare Rücksprünge einschließen.

**Leistungsprüfung.** Vor der Änderung den Siebentageblick und die Tagesvorschau mit einem festen Bestand messen. Für 10.6 zusätzlich einen 42-Tage-Monat mit drei Zielen, 1.000 Vorkommen und 100 offenen Vorschlägen simulieren. Dauer, Anzahl der Fensterabrufe, Seitenabrufe und gelesenen lokalen Dateien für Erstaufruf und Wiederholung dokumentieren. Pro Ziel nur ein logischer Fensterabruf, keine Einzelabfrage je Tageszelle und keine Anhanginhalte im Raster. Ein Wechsel innerhalb der bereits dargestellten Tagesliste löst keinen zusätzlichen Anbieterabruf aus.

**Lieferumfang je Commit.** Die [Entwicklungsregeln](../AGENTS.md) und [Commit-Regeln](Planung-bis-11.0.md#commit-regeln) anwenden. Versionsdateien, README, Changelog, Spezifikation, betroffene Konfigurationsbeispiele, deutsche und englische Bedienhilfe sowie Routenverzeichnis nachführen. Neue persistente Felder sind derzeit nicht vorgesehen. Falls sie erforderlich werden, vor Aufnahme Schema, Migration, Datenschutzübersicht, Aufbewahrung, Export und Rückkehr ergänzen.

**Prüfreihenfolge.** Pro Teil zuerst die genannten Tests und angrenzenden Regressionen ausführen. Für Fehlerkorrekturen einen zunächst fehlschlagenden Test nachweisen. Die vollständigen Läufe nacheinander durchführen.

```text
python -m devtools.help_index
python -m devtools.inventory --check
python -m ruff check
python -m mypy src/mailhelp
python -m devtools.check full --workers 12
python -m pytest ui_tests -n 6 --dist worksteal --no-cov
```

Freigabekriterium sind vollständige Zeilen- und Zweigabdeckung des eigenen Anwendungscodes und die bestehende JavaScript-Prüfung. Windows 11 und Linux in Docker mit synthetischen Beständen prüfen. In `docs/Release-10.6.md` je Teil tatsächlichen Stand, Commit, Testfälle, Resultate, übersprungene Varianten, bekannte Grenzen und Rückkehr dokumentieren. Den Gesamtplan erst nach erfolgreicher Prüfung auf „Umgesetzt“ setzen.

## Rückkehr

Vor dem Upgrade einen synthetischen 10.5.6-Bestand mit offener Verschiebung, ungeklärtem Schreibvorgang, Vorgang und gesperrtem Anhang sichern. Mit 10.6 öffnen, neu starten, den Abnahmeweg durchlaufen und anschließend die getrennte Sicherung mit 10.5.6 lesen. Zugriffsrechte, Status und Vorschlagsversionen vergleichen. Alte Kalenderlinks dürfen keine gespeicherten Schreibbefehle erzeugen. Falls sich ein Datenformat ändert, nur den passenden gesicherten Stand verwenden.

Bei einem Fehler in der Terminvorbereitung kann auf den geprüften Kalenderstand 10.6.3 zurückgegangen werden. Bei einem Fehler in den Quellen ist der Ausgangsstand 10.5.6 der Rückkehrpunkt. Unklare externe Aktionen vor der Wiederaufnahme gesondert abgleichen. Push, Veröffentlichung und Deployment bleiben gesonderte Schritte.
