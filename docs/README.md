# Dokumentation

Geprüft für Mailhelp 11.0 am 26. Dezember 2026 · [Gesamtabnahme 11.0](Release-11.0.md)

Hier stehen die Dokumente, die den aktuellen Stand beschreiben. Abgeschlossene Pläne,
Release-Berichte, Konzepte und frühere Prüfberichte liegen im [Archiv](archiv/); sie beschreiben
den Stand ihrer Version und werden nicht mehr nachgeführt.

## Einrichten und bedienen

[Version 9.6: Kundeneinladungen und Absender-PDF-Berichte](Version-9.6.md)
beschreibt die neuen Abläufe, Grenzen, temporären Daten und Rückkehr zu 9.5.

| Dokument | Inhalt |
| :--- | :--- |
| [Ersteinrichtung](Ersteinrichtung.md) | Installieren, koppeln, Assistent, Verbindungen prüfen, erster Testfall |
| [Konten verwalten](Konten-verwalten.md) | Weitere Postfächer und IServ, Regeln und Ziele je Postfach, ändern und entfernen |
| [Kalender und Aufgaben verbinden](Ziele-einrichten.md) | Google, Microsoft, CalDAV und Todoist als Ziele; Zielprofile je Postfach |
| [Google über den OAuth Playground](Google-OAuth-Playground.md) | Google-Kalender ohne eigenes Anmeldefenster einrichten |
| [Alltagsbedienung](Bedienung.md) | Offene Entscheidungen, Rückfragen, Abgleich, Verlauf, Lernmodus, Telefon, Web-Push |
| [Einstellungen der Weboberfläche](Web-Einstellungen.md) | Jede Einstellung mit Bedeutung, Standardwert und Grenzen |

## Betreiben

| Dokument | Inhalt |
| :--- | :--- |
| [Betrieb und Update](Betrieb.md) | Starten und beenden, Neuladen, Sicherung, Update, Aufbewahrung, Rückkehr zur Vorversion |
| [Fehler beheben](Fehlerbehebung.md) | Meldungen, Ursachen und Abhilfe |
| [Einrichtung und Qualitätsprüfung](Einrichtung-und-Qualitaetspruefung.md) | Aktualisierung, Tailscale, IServ, Google OAuth, Docker, Prüfung der Erkennungsqualität |
| [Projektwebsite](GitHub-Pages.md) | Aufbau und Veröffentlichung von `website/` |

Serveränderungen werden nach erfolgreicher Prüfung gemäß [AGENTS.md](../AGENTS.md)
in der Betriebsdokumentation nachgeführt. Das in [Planung 8.0](Planung-8.0.md)
geforderte zusammengeführte [Serverhandbuch](Serverhandbuch.md) liegt vor;
seine Grenzen und der tatsächlich geprüfte Serverstand stehen im Dokument.
Geheimnisse und private Schlüssel werden getrennt gesichert und nicht in Git gespeichert.

## Aufbau und Regeln

| Dokument | Inhalt |
| :--- | :--- |
| [Architektur](Architektur.md) | Pakete und Schichten, Weg einer Mail, Bestätigungsweg, Zustände, Altformate |
| [Zustandsregeln](Zustandsregeln-3.6.md) | Regeln für Prüfbefehle, Schreibausführung und Merge mit ihren Testnachweisen |
| [Entkopplung von Bedienung und Abruf](Entkopplung-Web-und-Abruf.md) | Gemeinsame Ressourcen, Sperren und Antwortzeiten |
| [Prüfung der Dokumentation 7.0](Pruefung-Dokumentation-7.0.md) | Prüfprotokoll aller lebenden Dokumente und Inventur aller Einstellungen (von `devtools/inventory.py` geschrieben) |

## Laufende Arbeit

| Dokument | Inhalt |
| :--- | :--- |
| [Gesamtplan bis 11.0](Planung-bis-11.0.md) | 38 Funktionen, zwei Betriebsprüfungen und drei Freigabeschritte mit eigenen Commits |
| [Planung 10.1](Planung-10.1.md) | Stabilität, Fehlerbehandlung und Überwachung · [Abnahme 10.1](Release-10.1.md) |
| [Planung 10.2](Planung-10.2.md) | Wiedervorlage und Nachverfolgung · [Abnahme 10.2](Release-10.2.md) |
| [Planung 10.3](Planung-10.3.md) | Mailverläufe und eigene Zusagen · [Abnahme 10.3](Release-10.3.md) |
| [Planung 10.4](Planung-10.4.md) | Vorgangsverwaltung und Fristen · [Abnahme 10.4](Release-10.4.md) |
| [Planung 10.5](Planung-10.5.md) | KI-Qualität und persönliche Intelligenz · [Abnahme 10.5](Release-10.5.md) |
| [Planung 10.6](Planung-10.6.md) | Wochen- und Monatskalender, Terminvorbereitung · [Abnahme 10.6](Release-10.6.md) · [Commitfolge](Planung-10.6.md#commitfolge) · [Testmatrix](Planung-10.6.md#testmatrix) |
| [Planung 10.7](Planung-10.7.md) | Dashboard und Bedienkomfort · [Abnahme 10.7](Release-10.7.md) |
| [Planung 10.8](Planung-10.8.md) | Dokumentenmanagement · [Prüfbericht 10.8](Release-10.8.md) |
| [Planung 10.9](Planung-10.9.md) | Datenschutz und Sicherheit · [Prüfbericht 10.9](Release-10.9.md) |
| [Planung 10.10](Planung-10.10.md) | Kosten- und Leistungsoptimierung · [Prüfbericht 10.10](Release-10.10.md) |
| [Planung 10.11](Planung-10.11.md) | Kundenverwaltung und Betrieb · [Prüfbericht 10.11](Release-10.11.md) |
| [Planung 11.0](Planung-11.0.md) | Gesamtabnahme und persönlicher Organisationsassistent · [Release 11.0](Release-11.0.md) |
| [Gesamtplan bis 10.0](Planung-bis-10.0.md) | 34 Funktionen und drei Freigabeschritte von 9.9 bis 10.0, Commit- und Prüfregeln, Zuordnung der Arbeitspakete |
| [Planung 10.0](Planung-10.0.md), [Release 10.0](Release-10.0.md) | Upgrade und Rückkehr proben, Bedienwege und Störungen abnehmen, Release freigeben |
| [Planung 9.14](Planung-9.14.md), [Release 9.14](Release-9.14.md) | Datenschutz-Dashboard mit Löschfristen |
| [Planung 9.13](Planung-9.13.md), [Release 9.13](Release-9.13.md) | Kosten und Geschwindigkeit: Vorfilter, Wiederverwendung, Prognose, Abruffortschritt |
| [Planung 9.12](Planung-9.12.md), [Release 9.12](Release-9.12.md) | Kalender und Aufgaben: Tagesansicht, Duplikate, Erinnerungen, Unteraufgaben |
| [Planung 9.11](Planung-9.11.md), [Release 9.11](Release-9.11.md) | KI und Mailzusammenhänge: Verläufe, Verschiebungen, Absagen, eigene Anweisungen |
| [Planung 9.10](Planung-9.10.md), [Release 9.10](Release-9.10.md) | Bedienung und Navigation: Verbindungsstatus, Einstellungen, Ersteinrichtung, Suche |
| [Planung 9.9](Planung-9.9.md), [Release 9.9](Release-9.9.md) | Stabilität und Zuverlässigkeit: Anmeldungen und Ziele prüfen, Fehler erklären und gruppieren, gezielt wiederholen, Selbsttest |
| [Planung 9.8](Planung-9.8.md), [Release 9.8](Release-9.8.md) | Tests überarbeiten und beschleunigen, doppelte Entwürfe und verspätete Hilfschat-Antworten absichern, PDF-Suche, Upgrades und Wiederherstellung prüfen |
| [Planung 9.7](Planung-9.7.md), [Release 9.7](Release-9.7.md) | Refactoring der Ersteinrichtung, Schichtgrenzen und Befehlsverarbeitung mit messbaren Zielen und Prüfungen je Arbeitspaket |
| [CI-Admission reparieren](Planung-CI-Admission.md) | Windows-Zeitüberschreitung eingrenzen, Sperrunabhängigkeit und Antwortzeit getrennt prüfen, vollständige Coverage erhalten |
| [Release 9.3](Release-9.3.md) | Umsetzung von Planung 9.3: Ersteinrichtung von Kundeninstanzen ohne KI-Schritt, Betreiberprüfung, Testaccounts mit zentraler Anmeldung; Prüfnachweise |
| [Release 9.2](Release-9.2.md) | Umsetzung von Planung 9.2: Leistungsmatrix, Stand der Arbeitspakete, Aktivierung der Demo-Statistik, Prüfnachweise |
| [Planung 9.5](Planung-9.5.md) | Verschwundene IMAP-Nachrichten nach exaktem Abwesenheitsnachweis überspringen, damit Folgemails und andere Postfächer weiter verarbeitet werden |
| [Planung 9.6](Planung-9.6.md) | Kundenzugang per einmaliger Einladung ohne Serverkonsole oder Telegram; sichere Einlösung und klare Anmeldeseite |
| [Planung 9.4](Planung-9.4.md) | Verständliche Fehlermeldungen an allen Fehlerstellen: typisierte Fehlercodes, Ursache und nächster Schritt auf Deutsch und Englisch, Anlass Google Tasks API nicht aktiviert |
| [Planung 9.3](Planung-9.3.md) | Ersteinrichtung von Kundeninstanzen und Testaccounts ohne KI-Schlüssel des Kunden: Instanzmodus in der Einrichtung, vom Betreiber bereitgestellter KI-Zugang und zentrale Anmeldung |
| [Planung 9.2](Planung-9.2.md) | Landingpage aus Kundensicht überarbeiten, Google Analytics für die Demo ergänzen; Seitenstruktur, Texte, Umsetzung und Abnahme |
| [Planung 7.0](Planung-7.0.md) | Umbau des Codes und Prüfung der Dokumentation |
| [Release 7.0](Release-7.0.md) | Stand und Nachweise der Patches von 7.0 |
| [Lernmodus reparieren](Planung-Lernen.md) | Offener Plan zum Lernmodus in der Weboberfläche |
| [Planung 7.1](Planung-7.1.md), [Release 7.1](Release-7.1.md) | Demo-Modus mit vorbereiteten Beispieldaten |
| [Planung 7.2](Planung-7.2.md), [Release 7.2](Release-7.2.md) | Notion und Google Tasks als Aufgabenziele |
| [Planung 7.3](Planung-7.3.md), [Release 7.3](Release-7.3.md) | Verwaltung fehlgeschlagener Mails |
| [Planung 7.4](Planung-7.4.md), [Release 7.4](Release-7.4.md) | Mehrtägige Termine und Datumsbereiche |
| [Planung 7.5](Planung-7.5.md), [Release 7.5](Release-7.5.md) | Mehrsprachigkeit und englische Lokalisierung |
| [Planung 7.6](Planung-7.6.md), [Release 7.6](Release-7.6.md) | Klärungsfreie Demo-Vorschläge und Flow-Optimierung |
| [Planung 7.7](Planung-7.7.md), [Release 7.7](Release-7.7.md) | Vorfilter-Regeln und VIP-Absender |

| [Planung 7.8](Planung-7.8.md), [Release 7.8](Release-7.8.md) | Vollständige Lokalisierung und englische Demo |
| [Planung 7.9](Planung-7.9.md), [Release 7.9](Release-7.9.md) | Kalender-Zugangsdaten ergänzen und Anmeldeprobleme sichtbar machen |
| [Planung 8.0](Planung-8.0.md), [Release 8.0](Release-8.0.md) | Zentraler Google-Zugang, Ersteinrichtung und Serverhandbuch mit Konfigurationsvorlagen |
| [Planung 8.1](Planung-8.1.md), [Release 8.1](Release-8.1.md) | Anbietervorlagen und Postfach-OAuth2; Fehlerbehebung für Datumsergänzung bei bekannter Uhrzeit und Wiederaufnahme pausierter Rückfragen |
| [Planung 8.2](Planung-8.2.md), [Release 8.2](Release-8.2.md) | Geführtes Self-Service-Onboarding und zentrale Ziel-OAuths (Microsoft & Notion) |
| [Planung 8.3](Planung-8.3.md) | Vollständige Bereinigung der Sprachausgabe (DE/EN) nach Live-Prüfung auf Produktiv- und Demo-Server |
| [Planung 8.4](Planung-8.4.md), [Release 8.4](Release-8.4.md) | Automatische Erinnerungen für neue Kalendereinträge, standardmäßig fünf Minuten vor Beginn |
| [Planung 8.5](Planung-8.5.md), [Release 8.5](Release-8.5.md) | Übersichtliche Einstellungen: Bereiche nach Aufgaben, Abschnittsformulare mit gemeinsamer Prüfung, verständliche Werte |
| [Planung 8.6](Planung-8.6.md), [Release 8.6](Release-8.6.md) | Stabile Python-3.12-CI für Ubuntu 26.04, saubere Workflow-Artefakte und aktualisierte Docker-Basisimages |
| [Planung 8.7](Planung-8.7.md), [Release 8.7](Release-8.7.md) | Kundenmodus mit Rollen und Verbrauch in Punkten (abgeschlossen mit 8.7.15, noch keine Kundenfreischaltung) |
| [Planung 8.7 – Lernen in Punkten](Planung-8.7-Lernen.md) | Lernfunktionen in Punkten, Kundeninstanz `kunde`, Bewertung Kurs 1 / Aufschlag 900 % |
| [Planung 8.8](Planung-8.8.md), [Release 8.8](Release-8.8.md) | Gehostete OAuth-Routen im Kundenmodus vervollständigen und Demo-Modus per Deny-by-Default an den Kundenmodus angleichen (abgeschlossen mit 8.8.7, ausgeliefert am 28.11.2026) |
| [Planung 9.1](Planung-9.1.md), [Release 9.1](Release-9.1.md) | Code-Hygiene, Entflechtung und Test-Härtung in Einzelpatches 9.1.1–9.1.32 (abgeschlossen mit 9.1.32 am 29.11.2026) |
| [Planung 9.0](Planung-9.0.md), [OAuth-Inventur](OAuth-Inventur-9.0.md), [Aktivierungsprotokoll](OAuth-Aktivierungsprotokoll-9.0.md) | Zugänge nach erfolgreicher Anmeldung sofort für Profil oder Postfach aktivieren, ohne Übernahmeschritt oder Neustart (umgesetzt mit 9.0.1, ausgeliefert am 29.11.2026, [Release 9.0](Release-9.0.md)) |
| [Planung 8.9](Planung-8.9.md), [Bewertungsvertrag v5](Bewertungsvertrag-v5.md) | Bewertungsvertrag, Aktionszuordnung, Quellen-/Datumsvalidierung, Relevanz, Promptregeln und vollständige Abnahme reparieren (abgeschlossen mit 8.9.5, ausgeliefert am 28.11.2026, [Release 8.9](Release-8.9.md)) |

Außerhalb dieses Ordners: [README](../README.md) (Einstieg), [Spezifikation](../Mailhelp-Projektspezifikation.md),
[Änderungen](../CHANGELOG.md), [Datenschutz](../DATENSCHUTZ.md),
[Nutzungsbedingungen](../NUTZUNGSBEDINGUNGEN.md).
