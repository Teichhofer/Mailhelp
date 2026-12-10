# Mailhelp 9.6: Kundeneinladungen und PDF-Berichte

Stand: 10. Dezember 2026. Version 9.6.1 ist auf Produktion, Demo und `kunde`
bereitgestellt. Die Kundeninstanz befindet sich weiterhin in der Ersteinrichtung;
PDF-Berichte stehen dort nach Abschluss der Einrichtung zur Verfügung.
Quellstand und Prüfstatus: [Planung](Planung-9.6.md); Servernachweis: [Betrieb](Betrieb.md).

Erneute lokale Abnahme für 9.6.1: 7255 Python-Tests und fünf Lasttests bestanden,
100 % Zeilen- und Branch-Abdeckung; 1045 Browserfälle bestanden und vollständige
JavaScript-Abdeckung. Ein Python-Test und 234 Browserkombinationen übersprungen.
Die zusätzliche Regression reproduziert die zuvor fehlenden Einladungsrouten
in der Ersteinrichtung und prüft Kundenrechte, CSRF, Widerruf und Sitzungsentzug.

## Kunden im Browser einladen

Im Kundenmodus (`operator.yaml`) öffnet ein angemeldeter Betreiber **Geräte →
Kundeneinladungen** und wählt **Kundeneinladung erstellen**. Der Link wird genau
einmal angezeigt und gilt zehn Minuten. Den Link über einen mit dem Kunden
vereinbarten Kanal weitergeben. Mailhelp versendet ihn nicht automatisch.
Unverbrauchte Einladungen können auf derselben Seite widerrufen werden.

Der Kunde öffnet den Link und bestätigt **Einladung bestätigen und anmelden**.
Erst diese Bestätigung legt eine Kundensitzung für die angezeigte Instanz an.
Weitere Geräte brauchen eine eigene Einladung oder das vorhandene Web-Passwort.
Ein abgelaufener, widerrufener oder verbrauchter Link benötigt eine neue Einladung.
Bei wiederholten falschen Anmeldeversuchen eine Stunde warten; die Begrenzung
verwendet denselben persistenten Fehlversuchszähler wie Code- und Passwortanmeldung.

Der Token steht im Fragment `#token=…` und wird durch das lokale Skript aus der
Adresszeile entfernt. Er gelangt nicht in HTTP-GET-URLs, Referrer oder Serverlogs.
Ohne JavaScript lässt sich der Teil hinter `#token=` in das beschriftete Feld
kopieren. Die Seite wird nicht zwischengespeichert. Nur ein Prüfabdruck liegt in
`web-invitations.json`; Betreiberänderungen benötigen eine aktuelle Sitzung,
CSRF-Token, Zustandversion und Idempotenzschlüssel. Höchstens 20 nicht abgelaufene
Einträge und 1000 kurzfristige Änderungsbelege begrenzen den Zustand.

Die Einlösung sperrt konkurrierende Zugriffe und speichert den Verbrauch vor der
Sitzungsanlage. Bei einem Schreibfehler oder Prozessabbruch dazwischen kann die
Anmeldung ausfallen, der Link bleibt verbraucht: Betreiber erstellt einen neuen.
Eine Wiederholung erzeugt keine weitere Sitzung. Betreiber-/Hostkopplung,
Passwortanmeldung und Sitzungswiderruf bleiben erhalten. Keine Anmeldung erteilt
eine Freigabe für Kalender- oder Aufgabenaktionen.

## E-Mails eines Absenders als PDF herunterladen

Unter **Berichte → E-Mails eines Absenders als PDF** eine vollständige
Absenderadresse und einen Stichtag eingeben. Die Suche vergleicht die tatsächliche
From-Adresse ohne Beachtung der Groß-/Kleinschreibung. Mehrdeutige From-Felder
passen nicht. Der Empfangszeitpunkt muss am Stichtag ab 00:00 Uhr in der
konfigurierten Zeitzone liegen; das vom Absender gesetzte Date-Feld entscheidet
nicht über die Auswahl.

Die Suche liest sämtliche vom jeweiligen Server aufgelisteten, auswählbaren Ordner
aller aktivierten IMAP-Postfächer schreibfrei, ohne Verarbeitungscursor oder
Absender-Ausschlussregeln. Bereits verarbeitete Mails sind eingeschlossen. Kopien
derselben Mail in verschiedenen Ordnern bleiben mit ihrer jeweiligen Quelle im
Bericht. IServ-Elternbriefe sind keine IMAP-Mails und gehören nicht zu diesem
Suchumfang. Die Vorschau zeigt Quellen, Trefferzahl, Anhangszahl und erkennbare
Abruflücken. Sie ist eine Momentaufnahme: spätere Mails erfordern eine neue Suche.
UID- und Empfangsmetadaten werden vor dem Abruf vollständiger Mails vollständig
abgeglichen. Die Mailgrenze wird erst danach angewendet, damit importierte ältere
Nachrichten mit hohen UIDs keine passenden Mails aus einem Suchfenster verdrängen.

**PDF-Bericht erstellen** erzeugt ein PDF mit Inhaltsverzeichnis, Lesezeichen,
chronologisch sortierten Mails, Absender, Empfänger, Cc, Empfangszeit, Betreff und
Nachrichtentext. HTML wird ohne externe Ressourcen und aktive Inhalte in Text
umgewandelt. PDF-, Einzelbild- und UTF-8-/deklarierte Textanhänge erscheinen
zusätzlich als Seiten. Sämtliche Originalanhänge und jede vollständige Originalmail
liegen als eingebettete Dateien vor. Zum Öffnen eingebetteter Dateien ist ein
PDF-Programm mit Unterstützung für Dateianhänge erforderlich. Dateinamen werden
für das Anhangsverzeichnis entschärft und mit Mail-/Anhangsnummer versehen.

Andere Dateiformate, verschlüsselte oder beschädigte PDFs, defekte Anhänge und
mehrseitige Bilddateien erhalten einen Hinweis im Anhangsverzeichnis; verfügbare
Originale bleiben eingebettet. Nicht unterstützte Schriftzeichen werden ebenfalls
ausgewiesen, die Originalmail bleibt vollständig erhalten. Fehler beim Abruf werden
als unvollständige Quellen angezeigt. Bei Überschreitung der Suchgrenzen entsteht
kein stillschweigend verkürzter Bericht. Bei einer fehlgeschlagenen Konvertierung
kann dieselbe Vorschau erneut verwendet werden.

## Grenzen, Zustand und Rückkehr

Die Werte unter `web.pdf_reports` in `config.yaml` gelten unabhängig von
`activity_report` und benötigen keine Modellprompts:

| Einstellung | Standard | Bedeutung |
| --- | --- | --- |
| `max_messages` | 500 | Untersuchte Mails insgesamt, einschließlich nicht passender Absender |
| `max_bytes` | 25000000 | Gelesene Originalmail-Bytes insgesamt; PDF-Ausgabe höchstens das Sechsfache |
| `max_pages` | 500 | Maximale Seitenzahl des fertigen Dokuments |
| `timeout_seconds` | 120 | Suchbudget zwischen Abrufen; harter Timeout für den Konvertierungsprozess |
| `retention_minutes` | 30 | Gültigkeit und Aufbewahrung ab Beginn der Suche |

Ein einzelner IMAP-Aufruf verwendet zusätzlich die bestehenden IMAP-Timeouts und
Wiederholungsregeln. Pro Instanz arbeitet höchstens eine PDF-Suche oder -Erstellung
gleichzeitig. Ein Grenzfehler fordert zum Prüfen der Grenzen oder zu einem späteren
Stichtag auf. Konvertierung läuft im separaten Python-Prozess; Fehlerausgaben werden
verworfen. Importierte PDF-Seiten übernehmen keine Anmerkungen oder Seitenaktionen.
Die eingebetteten Originaldateien bleiben unverändert und werden nicht ausgeführt.

Snapshots und das fertige PDF liegen befristet in lesbaren JSON-Dateien
`web-pdf-report-<id>.json` im Zustandsverzeichnis; Binärdaten sind Base64-kodiert.
Diese Dateien enthalten personenbezogene Maildaten und benötigen dieselben
Dateirechte und Schutzmaßnahmen wie der übrige Mailzustand. Die Bereinigung läuft
im Hintergrund und vor Zugriffen. Nach einem Neustart können noch gültige Berichte
derselben Sitzung weiterverwendet werden. Jeder Zugriff prüft Sitzung, Besitzer,
Instanz und Ablauf erneut, ebenso die Speicherung nach langsamen Abrufen oder
Konvertierungen. Downloads sind `no-store` und nur in der erstellenden Sitzung
zugänglich. Mailinhalte, Anhänge und Einladungstoken werden nicht protokolliert.

Für eine Rückkehr zu 9.5 Anwendung stoppen, vorherigen geprüften Quellstand bzw.
Image und die vorherige Konfigurationssicherung wiederherstellen. Der neue Block
`web.pdf_reports` muss aus einer für 9.5 bestimmten Konfiguration entfernt werden,
da unbekannte Einstellungen abgewiesen werden. Neue Zustandsdateien verwenden
separate Namen; bestehende Sitzungs- und Pairingformate werden nicht erweitert.
Nach Rückkehr liegen Einladungen und PDF-Snapshots ungenutzt vor; vor einem späteren
Upgrade abgelaufene sensible Dateien gemäß Aufbewahrung entfernen. Produktive
Serverupdates folgen weiterhin dem Serverhandbuch einschließlich Hostupdates,
Landingpage-Abgleich, Betriebsnachweis und Synchronisierung der Serverdokumentation.

Kundeneinladungen stehen ab 9.6.1 auch vor Abschluss der Ersteinrichtung unter
`/einstellungen/kundeneinladungen` für angemeldete Betreiber zur Verfügung.
Eingeladene Kunden gelangen in die noch offene Einrichtung. PDF-Berichte stehen
im anschließenden Normalbetrieb mit eingerichteten Postfächern zur Verfügung.
