# Release 9.2 – Landingpage, Kundennutzen und Demo-Analytics

**Stand:** 29. November 2026 · **Version:** `9.2.1` · **Plan:** [Planung 9.2](Planung-9.2.md)

Version 9.2 setzt die Arbeitspakete AP1 bis AP9 des Plans im Repository um. AP10 (Veröffentlichung von Landingpage
und Demo) ist ein gesondert freizugebender Schritt und **nicht** erfolgt. Die Demo-Statistik ist vorbereitet,
aber nicht aktiviert (`demo_analytics.enabled: false`). Ohne Zugriff auf das Google-Konto wurde sie nicht gegen
die GA4-Property geprüft.

## Abweichung vom Plan: Testaccounts statt Startinformationen

Der Plan vom 29.11.2026 sah als zweite Aktion „Zum Start informieren lassen“ vor. Die Verfügbarkeit sollte
„in Vorbereitung“ heißen. Am selben Tag hat der Betreiber die Landingpage auf kostenlose Testaccounts umgestellt
(9.1.34: „Kostenlos testen“, Bereitstellung innerhalb von 24 Stunden, Testvereinbarung). Diese spätere
Entscheidung gilt. Die zweite Aktion bleibt deshalb „Kostenlos testen“, und das Formular bleibt ein Testantrag.
Alle anderen Vorgaben des Plans gelten unverändert: echte Produktbelege, keine erfundenen Preise oder Zahlen,
Prüfen als Teil des Ablaufs.

## AP1 – Leistungs- und Verfügbarkeitsmatrix

Jede öffentliche Funktionsaussage der Landingpage, geprüft gegen Code und Tests am 29.11.2026.
„Im Test freigegeben“ bedeutet: Der Betreiber nennt die Anbindung mit den Zugangsdaten (Testvereinbarung Nr. 3).
Öffentlich wird keine Anbindung als im Test garantiert genannt.

| Aussage auf der Seite | Im Produkt vorhanden (Beleg) | Im gehosteten Test freigegeben | Voraussetzungen / Einschränkungen |
| --- | --- | --- | --- |
| IMAP-Postfach | `mailbox/`, Ersteinrichtung | ja | App-Passwort bzw. IMAP-Freischaltung beim Anbieter |
| Gmail / Microsoft mit eigener Anmeldung | `external/hosted_oauth.py`, 9.0 | nein, nur nach Freischaltung | Google-Verifizierung (eingeschränkter Scope), Microsoft-App-Registrierung |
| Google Kalender | `external/calendar.py` | nur auf Anfrage | Google-App im Status `Testing`: Testnutzer eintragen, Neuverbindung alle 7 Tage |
| Outlook-Kalender | `external/microsoft_calendar.py` | nur nach Freischaltung | Microsoft-App-Registrierung |
| CalDAV (Kalender und Aufgaben) | `external/caldav.py` | ja | CalDAV-Zugang des Anbieters |
| Google Tasks | `external/google_tasks.py` | nur auf Anfrage | wie Google Kalender |
| Microsoft To Do | `external/microsoft_todo.py` | nur nach Freischaltung | Microsoft-App-Registrierung |
| Todoist | `external/todoist.py` | ja | Todoist-Konto |
| Notion | `external/notion.py`, `notion_oauth.py` | nur nach Freischaltung | Notion-Integration, Datenbankzuordnung |
| Apple Erinnerungen | `external/reminders.py` (CalDAV) | ja | iCloud-App-Passwort |
| Eintrag erst nach ausdrücklicher Bestätigung | Spezifikation, Schreibautorisierung (AGENTS.md) | ja | gilt für jede Aktion; Kontoverbindung ist keine Schreibfreigabe |
| Postfach bleibt unverändert | IMAP-Abruf ohne Flags, Spezifikation | ja | optionale Entwurfsablage nur je Postfach einschaltbar |
| Demo: 30 Beispielmails, DE/EN, 2 Stunden, simuliert | `defaults/demo/standard-v1`, `standard-en-v1`, `web/demo_site.py` | – | – |
| Mobil im Browser nutzbar | Browsersuite 390/320 px, Demo-Browsertests | ja | – |

## Stand der Arbeitspakete

| Paket | Ergebnis |
| --- | --- |
| AP1 | Matrix oben. Die Häufigen Fragen nennen die Ziele als „im Produkt vorhanden“ und verweisen für den Test auf die Zugangsdaten. |
| AP2 | Neue Hauptaussage „Aus deinen E-Mails werden Aufgaben und Termine.“; Navigation „So hilft es dir · So funktioniert es · Verbindungen · Fragen“. Ein durchgehendes Beispiel (Workshop 18.12., Anmeldung bis 11.12.) mit Mail, Zusammenfassung, Aufgabe und Termin. Drei Nutzenblöcke, Abschnitt „Du behältst die Entscheidung“, Ablauf in vier Schritten, Tabelle der Verbindungen. Sechs Häufige Fragen wie im Plan, Video nach der Produkterklärung. Texte in `landing/content/customer-copy.json`, gleichwertig in DE und EN. |
| AP3 | Echte Demo-Karten mit synthetischen Daten als Hauptbild: `demo-de.png` (322×297) und `demo-en.png` (322×245) mit festen, pro Sprache korrekten Maßen. Belegt in `landing/ASSETS.md`. |
| AP4 | Die Demo heißt in Titel, Kopf und App-Name „inboxstride Demo“ und hat einen Rückweg zur Landingpage (`web/demo_analytics.present_demo`). Interne Module behalten den Namen Mailhelp. |
| AP5 | Konfiguration `demo_analytics.enabled` / `measurement_id` (Standard aus, Fehler führen zu „aus“). Gilt nur beim Demo-Start, Kundeninstanzen ignorieren sie. Ereigniskatalog wie im Plan. **Offen:** Datenstrom, Tags, Aufbewahrung und Dateneingang im Google-Konto prüfen. |
| AP6 | Eigene hostgebundene Einwilligung in der Demo (`inboxstride_demo_consent`, Fassung `9.2-v1`, 180 Tage). Google und die CSP-Ausnahmen nur bei aktivierter Konfiguration und erteilter Zustimmung. Ereignisse nur nach bestätigtem Ergebnis, mit lokaler Doppelzählungssperre und ohne Kennungen an Google. Automatische Seitenaufrufe aus, Widerruf entfernt Cookies und lädt neu. |
| AP7 | Landingpage: `demo_cta_click` mit Position `header`, `hero`, `example` oder `footer` sowie `lead_submit_success` (einmal, ohne Adresse), nur nach Zustimmung. |
| AP8 | Datenschutzerklärung DE/EN: Landingpage-Ereignisse und Abschnitt „Statistik in der Demo“. Die Aussage „In der Demo wird kein Google Analytics eingebunden“ ist ersetzt. Aktualisiert sind auch `landing/README.md`, `ASSETS.md`, `docs/Web-Einstellungen.md`, `config.example.yaml` und die Spezifikation. |
| AP9 | Siehe Prüfnachweise. |
| AP10 | Nicht erfolgt; braucht eine gesonderte Freigabe. |

## Aktivierung der Demo-Statistik (später, nach Freigabe)

1. Im Google-Konto einen eigenen Webdatenstrom für `demo.inboxstride.de` in der Property der Landingpage anlegen.
   Enhanced Measurement, Google Signals, Werbefreigaben und die Erfassung nutzerbereitgestellter Daten bleiben aus;
   die Aufbewahrung wird geprüft (empfohlen 2 Monate).
2. In der `config.yaml` der Demo `demo_analytics.enabled: true` und die geprüfte `measurement_id` (`G-…`) eintragen
   und die Demo neu starten.
3. Prüfen: ohne Auswahl und nach Ablehnung keine Anfragen an `googletagmanager.com` oder `google-analytics.com`;
   nach Zustimmung erscheinen die Ereignisse in DebugView. Kundeninstanz und Produktion liefern weiterhin die
   unveränderte CSP.
4. Rückkehr: `enabled: false`, Demo neu starten, per Netzwerkprüfung bestätigen.

## Prüfnachweise

- Gezielte Tests `tests/landing`, `tests/web/test_demo_analytics.py`, Demo-, Fingerprint- und Experience-Tests: grün.
- `python ui_tests/landing/landing_browser_check.py`: `BROWSER_CHECKS_OK` (Chromium und WebKit, DE und EN, 1440/390/320 px,
  Formular, Rechtsseiten, Netzfehler, ohne JavaScript).
- `python ui_tests/landing/landing_consent_video_check.py`: `CONSENT_VIDEO_OK`. Neu: Messung nur nach Zustimmung,
  genau ein Ereignis je CTA-Position, Formularerfolg nur einmal, unbekannte Positionen und Ereignisse verworfen,
  keine Adresse und keine Suchparameter.
- Bildschirmfotos unter `landing/.checks/` (nicht in Git) wurden gesichtet: Kopf, Beispiel und Abschnitte auf
  1440 px, mobile Reihenfolge auf 390 px ohne horizontales Scrollen.
- `python -m devtools.check full --workers 12`: 7.047 bestanden, 1 übersprungen, 100 % Zeilen- und Branch-Abdeckung,
  Lasttests bestanden. Der erste Lauf deckte vier Fehler aus dem Zwischenstand auf, alle behoben: veraltete
  Dokumentationsinventur, Testhilfen außerhalb von `tests/fakes`, eine nicht abgedeckte Zeile in `build_site.py`
  und ein Hypothesis-Test mit Zeitgrenze trotz Dateizugriff.
- `python -m pytest ui_tests -n 6 --dist worksteal --no-cov`: 1.034 bestanden, 234 übersprungen. Der erste Lauf
  scheiterte am neuen Demo-Statistik-Test. Er wartete mit reinen Ausdrücken (`wait_for_function`), die die strenge
  Demo-CSP zu Recht als `eval` blockiert, und klickte blind die erste Karte an. Beides ist im Test behoben, die
  CSP bleibt unverändert; danach dreimal stabil grün.

## Offen

- Verständnistest mit fünf unbeteiligten Personen (Plan §6) – nur durch den Betreiber möglich.
- Prüfung im Google-Konto (AP5) und kontrollierter Live-Test in DebugView.
- AP10: Release bauen, mit `devtools.landing_release compare` abgleichen, installieren, Demo aktualisieren, Betriebsnachweis.
