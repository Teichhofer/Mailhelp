# Mailhelp 10.4 – Vorgangsverwaltung und Fristen

Stand 24. Dezember 2026 · [Versionsplan](Planung-10.4.md) · [Bedienung](Bedienung.md) · [Gesamtplan](Planung-bis-11.0.md)

Die Reihe baut auf 10.3.3 auf. Die Abnahme verwendet synthetische Mails und simulierte Dienste für Kalender und Aufgaben. Die Ergebnisse gelten für den lokalen Quellstand. Ein Produktivbetrieb ist damit nicht belegt. Bis zu diesem Bericht ist nichts gepusht oder ausgeliefert. Der Bericht wird mit jedem Paket fortgeschrieben und mit der gemeinsamen Abnahme abgeschlossen.

## Ausgangslage

Vor 10.4 zeigte Mailhelp Mails, Vorschläge, Wiedervorlagen und die Woche jeweils für sich. Der Mailverlauf (9.11.0) verband nur die Mails eines Gesprächs. Was zu einem Anlass gehört, etwa Elternbrief, Formular und Ausflug, musste man selbst zusammensuchen.

## Arbeitspakete

| Paket | Stand und Commit | Abnahme und Grenze |
| --- | --- | --- |
| [19](Planung-10.4.md#ap-19) | 10.4.0 (`de3fd6ed`) | [Vorgänge](../tests/web/test_cases_104.py): Ein Elternbrief mit Ausflug und ein Formularhinweis als Antwort darauf werden als ein Vorgang vorgeschlagen und übernommen. Er zeigt die Rückmeldefrist als nächste Frist, den Ausflug als nächsten Termin, „Du“ als Zuständigkeit und zwei offene Punkte. Die Woche nennt die Frist genau einmal mit „Vorgang: …“. Nach „Erledigt“ unter Wiedervorlage entfällt die Frist, der Ausflug bleibt sichtbar. Trennen verschiebt den Ausflug in einen eigenen Vorgang, ohne einen Vorschlag zu ändern, etwas anzulegen oder geplante Erinnerungen zu verändern. Geprüft sind außerdem abgelehnte und veraltete Vorschläge, veraltete Revision, wiederholtes Formular, Anlegen und Hinzufügen auf der Mailseite, die Abweisung eines anderen Postfachs, Zuordnung lösen, Zusammenführen, Auflösen, Obergrenzen, zusammengeführte, verworfene, fehlende und beschädigte Elemente, Aufbewahrung, Kundenrechte und Englisch. [Browser](../ui_tests/test_ui_cases.py): Desktop, 390 und 320 Pixel, Deutsch und die englische Kundenansicht. |
| [31](Planung-10.4.md#ap-31) | 10.4.1 (`3650ae66`) | [Projekte](../tests/web/test_projects_104.py): Zwei Vorgänge mit „Projekt-Nr. 2026-117“ werden gemeinsam vorgeschlagen, mit beiden Fundstellen als Quellen und gleichem Absender und Thema als Zusatzbeleg. Der Carport desselben Absenders mit 2026-204 bleibt getrennt. Nach „Nicht vorschlagen“ und einem Neustart erscheint der Vorschlag nicht erneut; erst ein weiterer Vorgang mit der Nummer ergibt einen neuen. Das bestätigte Projekt zeigt Referenz, die früheste Frist und den nächsten Termin über alle Vorgänge und die Quellen. Wird die Mail aus ihrem Vorgang gelöst, gelöscht oder der Vorgang aufgelöst, verschwindet sie aus Quellen und Fristen. Geprüft sind außerdem Hinzufügen und „Nicht zuordnen“ weiterer Vorgänge bis zu neuen Belegen, Herausnehmen auch nach Neustart, Hinzufügen von Hand, Abweisung und Ausblendung eines anderen Postfachs, veraltete Revision, wiederholtes Formular, Formular ohne Schlüssel, Obergrenzen, veraltete Vorschläge, Erkennungsregeln mit und ohne Treffer, Aufbewahrung im Benachrichtigungslauf, Datenschutzseite, Kundenrechte und Englisch. [Browser](../ui_tests/test_ui_projects.py): Desktop, 390 und 320 Pixel, Deutsch und die englische Kundenansicht. |
| Gemeinsam | 10.4.2 | [Gemeinsame Abnahme](../tests/notifications/test_acceptance_104.py), siehe unten. |

## Gemeinsame Abnahme (10.4.2)

[`test_two_projects_of_one_name_stay_apart_through_move_finish_and_removed_source`](../tests/notifications/test_acceptance_104.py) spielt zwei Projekte durch, die beide „Umbau“ heißen. Das eine trägt die Projekt-Nr. 2026-117 (Vorgänge Küche und Elektrik), das andere 2026-300 (Dach und Fassade). Jeder Vorgang hat eine Mail und eine Aufgabe mit Frist; jede Aufgabe erinnert an ihrem Fälligkeitstag um 09:00 Uhr. Beide Referenzen werden getrennt vorgeschlagen und unter demselben Namen bestätigt. Dann:

- **Verschieben:** Die Aufgabe „Steckdosen planen“ wird aus dem Vorgang Elektrik abgetrennt und mit dem Vorgang Dach zusammengeführt. Sie gehört damit zum Projekt 2026-300.
- **Abschließen:** „Ziegel bestellen“ wird unter Wiedervorlage erledigt.
- **Quelle entfernen:** Die Mail des Vorgangs Fassade wird aus ihrem Vorgang gelöst; ihre Aufgabe bleibt darin.

Ergebnis:

- Projekt 2026-117 zeigt als nächste Frist „Fliesen auswählen – 14.10.2026 (Küche)“ und einen offenen Punkt, Projekt 2026-300 „Steckdosen planen – 15.10.2026 (Dach)“ und zwei offene Punkte. Keines nennt Vorgänge, Aufgaben oder die Referenz des anderen.
- Die Quellen von 2026-300 nennen die Mail des Dachs, nicht mehr die der Fassade.
- Die Vorgangsseiten stimmen damit überein und verweisen auf ihr eigenes Projekt; Elektrik hat keine offene Frist mehr.
- Die Woche zeigt jede offene Aufgabe einmal unter Aufgaben mit dem Vorgang, dem sie jetzt angehört („Vorgang: Dach“ für die verschobene), und einmal unter Wiedervorlagen. Die erledigte Aufgabe fehlt.
- Am Tag der erledigten Aufgabe geht keine Erinnerung hinaus, an den drei folgenden Tagen je eine. Die Nachrichten nennen keinen Inhalt. Kalender und Aufgabendienst wurden nicht angesprochen.

Die Abnahme fand keinen Fehler. Die Prüfregel „Desktop und Telefon, beide Sprachen, beide Rollen“ deckt für 10.4.2 die Browsersuite mit den Abläufen aus 10.4.0 und 10.4.1 ab; 10.4.2 ändert keine Seite.

## Prüfungen

Protokoll für Windows mit Python 3.12.10 am 24. Dezember 2026.

| Stand | Prüfung | Ergebnis |
| --- | --- | --- |
| 10.4.0 | `python -m devtools.check full --workers 12` | Bestanden: ruff und mypy ohne Befund, 8.179 Tests bestanden, 1 übersprungen, 54.241 Anweisungen und 14.970 Verzweigungen zu 100 % abgedeckt, 5 Lasttests bestanden. |
| 10.4.0 | Browsersuite | 1.173 bestanden, 234 übersprungen, 1 Fehler: `test_evaluation59_charts_and_pipeline_fit_every_screen[desktop]` scheiterte an der bekannten Windows-Netzwerkmeldung `net::ERR_NO_BUFFER_SPACE`. Die Datei ist durch 10.4.0 unverändert, einzeln wiederholt 6 von 6 bestanden. |
| 10.4.1 | `python -m devtools.check full --workers 12` | Bestanden: ruff und mypy ohne Befund, 8.202 Tests bestanden, 1 übersprungen, 54.650 Anweisungen und 15.078 Verzweigungen zu 100 % abgedeckt, 5 Lasttests bestanden. |
| 10.4.1 | Browsersuite | 1.179 bestanden, 234 übersprungen, 1 Fehler: `test_personal_information_is_saved_with_line_breaks[mobile]` scheiterte an derselben Windows-Netzwerkmeldung `net::ERR_NO_BUFFER_SPACE`. Die Datei ist unverändert, einzeln wiederholt 49 von 49 bestanden. |
| 10.4.2 | `python -m devtools.check full --workers 12` | Bestanden: ruff und mypy ohne Befund, 8.203 Tests bestanden, 1 übersprungen, 54.650 Anweisungen und 15.078 Verzweigungen zu 100 % abgedeckt, 5 Lasttests bestanden. |
| 10.4.2 | Browsersuite | Bestanden: 1.180 bestanden, 234 übersprungen, Exit-Code 0. |

## Bekannte Grenzen

- Vorschläge entstehen nur aus Gesprächen (Message-ID, In-Reply-To, References, Betreffregel). Zusammengehöriges ohne gemeinsames Gespräch ordnest du auf der Mailseite zu.
- Ein Vorgang und ein Projekt umfassen jeweils nur ein Postfach; postfachübergreifende Bündel gibt es nicht.
- Projekte erkennt Mailhelp nur an bezeichneten Nummern mit mindestens einer Ziffer (etwa „Projekt-Nr.“, „Az.“, „Auftragsnummer“, „Reference“). Unbezeichnete Nummern, Kundennummern und reine Namen ergeben keinen Vorschlag; solche Vorgänge fügst du von Hand hinzu. Gesucht wird in Betreff und den ersten 20.000 Zeichen des Texts, nicht in Anhängen.
- Ein abgelehnter Vorschlag kehrt zurück, sobald ein weiterer Vorgang oder eine weitere Mail mit derselben Nummer hinzukommt; das ist gewollt, kann aber bei häufig zitierten Nummern wiederholt erscheinen.
- **Erledigt** bleibt ein lokaler Vermerk der Wiedervorlage (10.2.0). Eine beim Anbieter abgehakte Aufgabe erkennt Mailhelp nicht.
- Nach Trennen gibt es keine Rückgängig-Funktion. Zusammenführen stellt den vorherigen Zuschnitt wieder her.
- Der persönliche Datenexport folgt mit AP 69. Die Datenschutzseite führt den neuen Bestand bereits.

## Daten und Rückkehr

- **Vor jeder Rückkehr:** Verarbeitung anhalten und Programmstand, `config.yaml`, `state/` und die getrennt aufbewahrten Geheimnisse sichern.
- **10.4.0:** Neu ist nur `state/cases.json` (`CaseState`). Ältere Stände lesen die Datei nicht und lassen sie unbeachtet liegen. Bei einer Rückkehr auf 10.3.3 bleiben alle Vorschläge, Termine, Aufgaben und Wiedervorlagen unverändert. Die Datei kann liegen bleiben oder gelöscht werden; beim erneuten Umstieg sind die Vorgänge wieder da.
- **10.4.1:** Neu ist nur `state/projects.json` (`ProjectState`). Bei einer Rückkehr auf 10.4.0 bleibt sie unbeachtet liegen; Vorgänge und alle Einzelelemente sind unverändert, die Seite der Vorgänge zeigt dann keinen Projektlink.
