# Synthetischer Zustand aus Mailhelp 9.6.1

`state-9.6.1.json` stammt aus `6d3f70a0e68e69e24fb25cf5b6e3d2114f799e68`.
Die SHA-256-Prüfsumme der UTF-8-Datei mit LF-Zeilenenden ist
`1785ac7d3c0df5a015b800cb81d78065a142c50c316c9a465e690946bca11594`.
Alle Adressen, Konten, Sitzungshinweise und Anbieterdaten sind synthetisch.

## Herstellung

1. Den genannten Git-Stand in ein leeres Verzeichnis entpacken und mit dessen
   `src` und Testdoppeln unter Python 3.12 ausführen. Die Uhr mit `time_machine`
   auf den 10. Dezember 2026 um 12 Uhr UTC stellen.
2. Mit `tests.fakes.safety_harness.seed` einen Telegram-Befehl für Aufgabe 1
   anlegen. `tests.scenarios.safety_process.run_application` am Prüfpunkt A2
   direkt nach der Annahme durch `PersistentWriter` per `SystemExit` unterbrechen.
   Das Anbieterverzeichnis unabhängig vom Anwendungsspeicher führen.
3. Über `tests.fakes.shared_application.app` mit `JsonStore` und globaler
   Sortierung drei gleich datierte Nachrichten im INBOX-Ordner des Kontos
   aus 24 Zeichen `b` anbieten. Beim Abruf von UID 2 die Verbindung unterbrechen.
   UIDVALIDITY ist 7. Nur UID 1 ist abgeschlossen.
4. Über `tests.scenarios.web_scenario.save_mail` drei weitere Aufgaben mit
   Fälligkeitsdatum 5. Januar 2027 speichern. Über `CommandInbox.submit` für
   Aufgabe 2 ausschließlich den Titel ändern und bei Aufgabe 3 mit `due=None`
   das Datum löschen. Aufgabe 4 wartet auf Bestätigung.
5. Die 22 JSON-Zustandsdateien nach relativem Pfad unter `files`, die erste
   Befehlskennung unter `entry` und den externen Antwortspeicher unter `provider`
   als sortiertes JSON sichern. Zufällige Kennungen bleiben im Prüfmuster fixiert.

## Erwartetes Ergebnis

Beide Webquittungen bleiben ihren Schlüsseln zugeordnet. Nach der Verarbeitung
ist das Datum bei Aufgabe 2 erhalten und bei Aufgabe 3 leer. Beide haben Version 2.
Aufgabe 4 bleibt in Version 1 offen. Für Aufgabe 1 existiert genau ein externer
Eintrag und ein Eintrag im Aktionsbuch. Nach dem Wiederanlauf erfolgt nur der
Abgleich. Der Mailabruf bearbeitet UID 2 und 3 einmal, die zweite Instanz findet
keine weitere Arbeit. Der abgeschlossene Bereich reicht von 1 bis 3.

