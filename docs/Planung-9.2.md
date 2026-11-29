# Mailhelp 9.2 – Landingpage, Kundennutzen und Demo-Analytics

**Stand:** 29. November 2026. **Status:** AP1–AP9 in 9.2.1 umgesetzt ([Release 9.2](Release-9.2.md)); AP10 (Veröffentlichung) und die Prüfung im Google-Konto stehen aus.
**Zielversion:** 9.2. Die Zuordnung dieses Plans erhöht die Anwendungsversion noch nicht.
**Ausgangsbasis:** Repository 9.1.32, öffentliche Landingpage und Demo am Prüftag.
**Ziel:** Besucher verstehen innerhalb weniger Sekunden, was inboxstride für ihren Alltag leistet, erleben dieses Ergebnis in der Demo und finden einen klaren nächsten Schritt.

## 1. Prüfung und belastbare Befunde

Geprüft wurden die öffentlich ausgelieferten HTML-Seiten unter `https://inboxstride.de/`, `/en/`, `https://demo.inboxstride.de/` und `/en/`, die eingebundene Consent-Datei sowie die unten genannten Repository-Quellen. Alle vier Seiten antworteten mit HTTP 200. Die öffentliche Consent-Datei stimmt bytegenau mit `landing/public/assets/consent.e01d71363a21.js` überein.

Eine visuelle Browserprüfung war in dieser Sitzung nicht möglich: Der Browserzugriff war nicht verfügbar. Die Aussagen über Inhalte, Reihenfolge, Skripte und Sicherheitsheader beruhen auf dem ausgelieferten HTML und Quellcode. Aussagen über tatsächliche Darstellung, Kontrast und Bedienbarkeit sind deshalb Abnahmepunkte, keine bereits bestandenen Prüfungen. Es wurde keine neue Demo-Sitzung gestartet und kein Zugriff auf die GA4-Verwaltung durchgeführt.

| Befund | Bedeutung aus Kundensicht | Konsequenz |
| --- | --- | --- |
| Einstieg „E-Mails im Griff. Mehr Zeit für dich.“ | Sympathisch, aber auch für viele andere Mailprodukte verwendbar | Konkretes Ergebnis bereits in der Hauptüberschrift erklären |
| Aufgaben, Fristen und Termine werden im Einleitungstext genannt | Die Kernleistung ist vorhanden, aber das sichtbare Ergebnis bleibt abstrakt | Eine zusammenhängende Beispielmail mit den daraus entstehenden Vorschlägen zeigen |
| Wiederholte Aussagen über Überblick, nächste Schritte und weniger Handarbeit | Viel Text erläutert denselben Vorteil | Abschnitte verdichten; jeder beantwortet eine andere Kundenfrage |
| Demo und KI-Illustrationsvideo stehen vor den ausführlichen Nutzenkarten | Besucher werden früh zum Ausprobieren aufgefordert, bevor sie das Ergebnis konkret sehen | Einen verständlichen Produktbeleg direkt nach dem Einstieg zeigen; Video nachordnen |
| Hauptbild ist als Illustration gekennzeichnet; ein weiteres Motiv zeigt die Demo auf einem Laptop | Die tatsächliche Bedienoberfläche ist nicht der klarste erste Beleg | Lesbare echte Screenshots mit synthetischen Daten einsetzen |
| FAQ nennt Google Tasks und Notion nicht, obwohl Anbindungen im Produkt vorhanden sind | Interessenten können passende Werkzeuge übersehen | Produktfähigkeit und tatsächlich angebotenen Hosting-Umfang getrennt darstellen |
| FAQ sagt, konkrete Datenschutzangaben stünden noch aus | Widerspricht dem inzwischen wesentlich ausführlicheren Datenschutztext | Kurze aktuelle Erklärung mit Verweis auf die veröffentlichten Details |
| Mobile Nutzung wird teilweise als erst vorgesehen beschrieben | Die bereits vorhandene Demo ist auch mobil prüfbar | Gegen tatsächliche Browserabnahme aktualisieren |
| Landingpage nennt inboxstride, Demo-Titel und Kopf nennen Mailhelp | Der Wechsel kann wie ein anderes Produkt wirken | Öffentliche Demo mit konsistenter Produktmarke erklären |
| `landing/README.md` bezeichnet die Demo noch als deutschsprachig | Wartungsdokumentation ist gegenüber der DE-/EN-Demo veraltet | Quellen, Texte und Dokumentation gemeinsam aktualisieren |

### Analytics: Ergebnis der Prüfung

**Landingpage:** Google Tag Manager `GTM-55C4ZT5N` und GA4-Kennung `G-ZQP60GV6NS` sind in der ausgelieferten Consent-Datei hinterlegt. Das Skript lädt GTM erst nach Statistik-Zustimmung. Die Landingpage-CSP erlaubt die entsprechenden Google-Ziele. Das belegt die Einbindung, nicht den tatsächlichen Eingang aktueller Ereignisse in der GA4-Property.

**Demo:** Auf beiden geprüften öffentlichen Sprachseiten fehlen GTM-/GA-Skripte und Consent-Bedienelemente. Die ausgelieferten Direktiven `script-src 'self'` und `connect-src 'self'` erlauben keine Google-Tags oder Analytics-Verbindungen. Auch `src/mailhelp/web/demo_site.py`, die gemeinsame Webschicht und die Demo-Konfigurationsvorlagen enthalten keine entsprechende Integration. **Google Analytics ist damit im geprüften Demo-Stand nicht eingebunden. Die Ergänzung ist ein verbindliches Arbeitspaket dieses Plans.**

**Offen:** GA4-Datenstrom, aktive GTM-Tags, Aufbewahrung, automatische Ereignisse und tatsächlicher Dateneingang müssen bei der Umsetzung im Betreiberkonto geprüft werden. Die bestehende Landingpage-Dokumentation nennt dazu bereits offene Punkte. Ein vorhandener Identifier allein ist keine erfolgreiche Messprüfung.

## 2. Positionierung und Leistungsversprechen

### Hauptbotschaft

> inboxstride macht aus deinen E-Mails einen klaren Überblick und prüfbare Vorschläge für Aufgaben und Termine. Du siehst, was zu tun ist, und bestätigst, was in deine verbundenen Werkzeuge übernommen wird.

Die Seite richtet sich zunächst an Menschen, die regelmäßig handlungsrelevante Nachrichten erhalten: Selbstständige, Berufstätige und Menschen mit viel privater Organisationsarbeit. Situationen beschreiben, ohne mehrere konkurrierende Zielgruppen-Landingpages in einer Seite aufzubauen.

Die Seite muss fünf Fragen beantworten:

1. Was nimmt mir inboxstride konkret ab? Zusammenfassen, Aufgaben und Termine erkennen, Informationen für die Übernahme vorbereiten.
2. Was bekomme ich zu sehen? Zusammenfassung, Vorschlag mit Angaben und Bezug zur ursprünglichen Nachricht.
3. Was muss ich selbst tun? Vorschlag prüfen, bei Bedarf bearbeiten und ausdrücklich bestätigen oder verwerfen.
4. Wo landet das Ergebnis? Im verbundenen Kalender oder der verbundenen Aufgabenliste; in der Demo ausschließlich simuliert.
5. Wie kann ich anfangen? Demo ohne eigene Konten testen; für den gehosteten Start Informationen anfordern, solange allgemeiner Zugang nicht bestätigt ist.

Keine unbelegten Zeitersparnisse, erfundenen Kundenstimmen, garantierte Fehlerfreiheit oder Aussagen wie „nie wieder eine Frist verpassen“. KI-Erkennung kann Fehler machen; Prüfen gehört verständlich zum Ablauf. Auch nach einer Kontoverbindung erteilt der Kunde weiterhin jede notwendige Aktionsfreigabe.

## 3. Neuer Seitenaufbau mit konkreten Textvorschlägen

### 3.1 Kopfbereich und Einstieg

Navigation: **So hilft es dir · So funktioniert es · Verbindungen · Fragen**. Ein Hauptbutton **Demo ausprobieren**. Sprache bleibt direkt erreichbar.

**Hauptüberschrift:**

> Aus deinen E-Mails werden Aufgaben und Termine – mit deiner Freigabe.

**Unterzeile:**

> inboxstride fasst wichtige Nachrichten zusammen, erkennt Aufgaben, Fristen und Termine und bereitet passende Vorschläge vor. Du prüfst die Angaben und entscheidest, was in deinen Kalender oder deine Aufgabenliste übernommen wird.

**Primäraktion:** „Demo ausprobieren“.
**Hinweis:** „Ohne Konto · mit Beispielmails · keine Verbindung zu deinem Postfach“.
**Sekundäraktion:** „Zum Start informieren lassen“.
**Verfügbarkeit:** „Demo verfügbar. Der gehostete Zugang für eigene Postfächer ist in Vorbereitung.“ Bis zur bestätigten Angebotsfreigabe beibehalten; ein technischer Versionsstand ist kein öffentlicher Verkaufsstart.

Daneben ein echter, lesbarer Ausschnitt der Vorschlagsansicht. Keine mehrspaltige Miniatur, deren Inhalte auf dem Handy verschwinden. Mobile Reihenfolge: Aussage, Nutzen, Hauptbutton, Ergebnisbeispiel.

### 3.2 Ein durchgehendes Beispiel statt mehrerer abstrakter Versprechen

**Überschrift:** „Eine Nachricht. Zwei Dinge, die du nicht mehr abtippen musst.“

Synthetische Nachricht: „Unser Workshop findet am 18. Dezember 2026 von 14 bis 16 Uhr im Seminarraum statt. Bitte melde dich bis zum 11. Dezember an.“

| Aus der Nachricht | Was inboxstride vorbereitet | Was du entscheidest |
| --- | --- | --- |
| Workshop am 18. Dezember, 14–16 Uhr | Terminvorschlag mit Zeit und Ort | Angaben prüfen und Kalenderübernahme bestätigen |
| Anmeldung bis 11. Dezember | Aufgabe „Zum Workshop anmelden“ mit Frist | Aufgabe prüfen und in die gewählte Liste übernehmen |
| Gesamte Nachricht | Kurze Zusammenfassung und Bezug zur Quelle | Bei Unklarheiten Originalnachricht heranziehen |

Den Zustand vor und nach der Freigabe sichtbar unterscheiden: **Vorschlag → geprüft → übernommen**. In Demo-Bildern ausdrücklich „simuliert“. Eine vorbereitete Anmeldeaufgabe bedeutet nicht, dass inboxstride die Anmeldung automatisch abschickt.

Das Beispiel mit einem vorhandenen Demo-Szenario abgleichen oder als getestetes synthetisches Szenario ergänzen. Keine Landingpage-Schaltfläche darf eine Bedienung vortäuschen, die die Demo nicht anbietet.

### 3.3 Drei Nutzenblöcke

1. **Schneller verstehen, was wichtig ist.** „Lange Nachrichten werden zu kurzen Zusammenfassungen. Du erkennst, welche Informationen wichtig sind und wo eine Entscheidung ansteht.“
2. **Weniger zwischen E-Mail, Kalender und Aufgabenliste übertragen.** „Aufgaben und Termindaten werden vorbereitet. Du prüfst sie, statt alles erneut abzutippen.“
3. **Den Zusammenhang behalten.** „Der Vorschlag bleibt mit seiner Ausgangsnachricht verbunden. So kannst du Angaben nachvollziehen und bei Bedarf korrigieren.“

Mehrere Postfächer und Tagesübersicht anschließend als ergänzende Möglichkeiten erklären, jeweils mit den tatsächlichen Voraussetzungen. Keine zweite gleichartige Liste aus allgemeinen Produktversprechen.

### 3.4 Ablauf in vier verständlichen Schritten

1. **Postfach und Ziele verbinden:** bestehende Werkzeuge auswählen; mehrere mögliche Kalender oder Listen selbst zuordnen.
2. **Nachrichten überblicken:** Zusammenfassungen und erkannte nächste Schritte ansehen.
3. **Prüfen und entscheiden:** Vorschläge bearbeiten, bestätigen oder verwerfen. Rückfragen bei unklaren Angaben sichtbar behandeln.
4. **Im eigenen Werkzeug weiterarbeiten:** bestätigte Aufgaben und Termine im angebundenen Ziel nutzen.

Kontoverbindung und Aktionsfreigabe ausdrücklich auseinanderhalten. Änderungen an bestehenden Terminen nur im tatsächlich unterstützten Umfang bewerben; keine allgemeine bidirektionale Vollsynchronisation versprechen.

### 3.5 Verbindungen und Voraussetzungen

Eine kompakte Tabelle mit getrennten Kategorien Postfach, Kalender und Aufgaben. Google Kalender, Outlook, CalDAV sowie Google Tasks, Microsoft To Do, Todoist, Notion und weitere vorhandene Ziele anhand der aktuellen Provider und Tests abgleichen. Gmail und Microsoft-Anmeldung von allgemeiner IMAP-Anbindung unterscheiden.

Für jede Nennung drei interne Prüffelder führen: **im Produkt vorhanden**, **im gehosteten Angebot freigegeben**, **Voraussetzungen/Einschränkungen**. Öffentlich nur bestätigte Aussagen verwenden. Wenn der Startumfang noch offen ist, dies direkt an der Tabelle erklären. Technische Integrationsmöglichkeiten sind kein Beleg dafür, dass jeder Kunde sie ohne Einrichtung sofort verwenden kann.

### 3.6 Vertrauen und Kontrolle

Kurzer eigener Abschnitt: „Du behältst die Entscheidung.“ Erklären: Vorschläge können Fehler enthalten; Bearbeiten allein legt nichts an; externe Kalender-/Aufgabenaktionen benötigen Bestätigung. Die Verbindung eines Kontos ist keine pauschale Schreibfreigabe.

Datenschutztext auf den veröffentlichten Stand abstimmen: Mailinhalte werden für die gewählten Funktionen verarbeitet; die KI-Verarbeitung und beteiligten Dienste sind in den Details erläutert. Keine Aussage „alles bleibt auf deinem Gerät“ für den gehosteten Dienst. Nicht pauschal behaupten, die Demo belege den Datenschutz eines echten Kundenkontos.

### 3.7 Demo und Abschluss

Demo-Einladung: **„Probiere aus, wie aus einer Mail dein nächster Schritt wird.“** Darunter: „Öffne eine Beispielmail, prüfe den Vorschlag und übernimm ihn testweise. Es werden keine echten Termine oder Aufgaben angelegt.“

Demoeinstieg konsistent als **inboxstride Demo** kennzeichnen. Intern kann der Projektname Mailhelp bestehen bleiben. Die Demo bleibt ohne Verknüpfung echter Konten nutzbar, besitzt getrennte Besucherbereiche und erklärt deren zweistündige Dauer.

Am Ende erneut Demo als Hauptaktion, Startinformationen als zweite Möglichkeit. Formular nicht als Registrierung für einen bereits verfügbaren Dienst darstellen. Keine Preise, Vertragslaufzeiten oder Verfügbarkeit erfinden.

FAQ auf konkrete Unsicherheiten kürzen: Wird automatisch etwas eingetragen? Muss ich mein Mailprogramm ersetzen? Welche Dienste passen? Was geschieht mit meinen Daten? Was kann die Demo? Wie erhalte ich Zugang? Funktionsaussagen vor Veröffentlichung gegen Kundenmodus und Demo abnehmen.

### 3.8 Gestaltung und Englisch

Vorhandene Markenfarben und Typografie weiterverwenden. Textmenge reduzieren, Produktbeispiel vergrößern, echte Screenshots mit synthetischen Daten einsetzen. Das vorhandene Illustrationsvideo ist optionaler Zusatz nach der Produkterklärung und bleibt als Illustration gekennzeichnet; kein Autoplay.

Englisch inhaltlich gleichwertig überarbeiten, nicht nur Wort für Wort übersetzen. Gleiche Funktionsgrenzen, Verfügbarkeit, Hauptaktionen und Consent-Auswahl. Beispieltermin, Datum und Sprache konsistent halten. Metatitel, Beschreibung, Open-Graph-Daten, Alternativtexte und Sprachverweise mitpflegen.

## 4. Verbindliches Arbeitspaket: Google Analytics in der Demo

### 4.1 Messzweck und Abgrenzung

Erkennen, ob Besucher die Demo erreichen, starten und den Kernablauf erleben. Analytics bleibt freiwillig; Ablehnung darf keinen Demo-Schritt behindern. Kein Tracking in echten Kundeninstanzen, lokaler Anwendung oder Administratoroberfläche durch diese Änderung.

Empfehlung: dieselbe GA4-Property wie für die Landingpage, ein klar getrennt konfigurierter Demo-Webdatenstrom mit eigenem, eng begrenztem Tag. Den vorhandenen Landingpage-Container nicht ungeprüft in die Demo übernehmen: Die Dokumentation erwähnt automatische Ereignisse und Erkennung nutzerbereitgestellter Daten. Die endgültigen Kennungen erst nach Prüfung des Betreiberkontos konfigurieren.

Hostname und `surface=landing|demo` für getrennte Berichte verwenden. Eine durchgehende personenbezogene Zuordnung über beide Hosts ist kein erforderliches Ziel. Zunächst getrennte, aggregierte Trichter auswerten; keine gemeinsame Sessionquote vortäuschen.

### 4.2 Einwilligung und technische Isolation

- Consent-Bedienung in DE und EN auf Demo-Einstieg und Besucheroberfläche anbieten: „Nur notwendige“ und „Statistik erlauben“ gleich gut erreichbar; Auswahl später änderbar.
- Google-Skripte und Messanfragen erst nach Zustimmung laden; ohne Auswahl, nach Ablehnung oder ohne JavaScript keine Google-Anfragen. Kein vorgezogener Preconnect und keine nachträgliche Übermittlung zuvor gesammelter Aktionen.
- Hostgebundene Demo-Einwilligung verwenden. Der bestehende Landingpage-Consent setzt kein übergreifendes Domain-Cookie; Zustimmung deshalb nicht stillschweigend von der Hauptseite übernehmen. Eine gemeinsame Domain-Einwilligung wäre ein gesondertes Konzept.
- Widerruf beendet die Messung, entfernt betroffene Analytics-Cookies soweit technisch möglich und entfernt bereits geladenen Tracking-Code durch Neuladen. Mehrere Tabs, Ablauf, neue Hinweisfassung und blockierter Speicher berücksichtigen.
- Analytics ausschließlich bei verifiziertem Demo-Modus und gültiger expliziter Konfiguration rendern. Standardwert aus; fehlende oder fehlerhafte Konfiguration darf die Demo nicht verhindern.
- Einstellungen in die vorgesehene Konfigurationsstruktur integrieren; Mess-ID ist öffentlich, private Verwaltungszugänge bleiben außerhalb des Codes. `operator.yaml` bestimmt weiterhin den Instanzmodus; keine nur vom Host-Header abhängige Freischaltung.
- CSP nur für die aktivierte Demo und die konkret benötigten Google-Ziele ergänzen. Globale Kunden-CSP nicht lockern; kein `unsafe-inline`, kein `unsafe-eval`. Server-Netzwerkisolation der Demo bleibt bestehen: Browsermessung erfordert keinen ausgehenden Serverzugriff.
- Analytics-Ressourcen und Messungen nicht durch Service Worker offline speichern, nachträglich wiederholen oder als erforderliche App-Ressourcen behandeln.

### 4.3 Ereigniskatalog

| Ereignis | Auslöser | Zulässige Zusatzwerte |
| --- | --- | --- |
| `demo_cta_click` | Klick auf einen Demo-Link der Landingpage | feste Position `header`, `hero`, `example`, `footer`; Sprache |
| `demo_entry_view` | Sichtbarer Demo-Einstieg nach Zustimmung | Sprache, `surface=demo` |
| `demo_start` | Besucherbereich erfolgreich eröffnet und angezeigt | Sprache; keine Sitzungskennung |
| `demo_proposal_view` | Erster sichtbarer Vorschlag des Demo-Durchlaufs | Typ `task`, `event`, `other` |
| `demo_action_success` | Erfolgreich simulierte Übernahme, nicht bloßer Buttonklick | Aktion `accept`, Typ aus fester Liste |
| `demo_action_reject` | Erfolgreiches Verwerfen | Typ aus fester Liste |
| `demo_reset` | Erfolgreich zurückgesetzte Demo | Sprache |
| `lead_submit_success` | Formular bestätigt erfolgreiche Vormerkung | Sprache, `surface=landing`; keine Adresse |

Ereignisse an bestätigte UI-Ergebnisse binden. Doppelklicks, erneute Darstellung derselben Antwort, Reload und Zurücknavigation dürfen keinen weiteren Erfolg vortäuschen. Lokale kurzlebige Deduplizierung darf keine Mail-, Besucher- oder Vorschlagskennung an Google übertragen. Ohne Consent weder Ereignisse senden noch eine spätere Versandwarteschlange aufbauen.

### 4.4 Datenminimierung und Google-Konfiguration

Erlaubt sind ausschließlich feste Ereignisnamen und geprüfte Werte aus kleinen Positivlisten. Keine Mailtexte, Betreffzeilen, Namen, Adressen, Freitexte, Antwortentwürfe, Suchbegriffe, IDs aus Vorschlägen oder Sitzungen, OAuth-Werte, CSRF-Token oder sonstige Zugangsdaten senden. Das gilt auch für synthetische Demodaten: Besucher können eigene Texte eingeben.

Automatische Seitenaufrufe und Enhanced Measurement für die Demo deaktivieren bzw. durch kontrollierte Erfassung ersetzen. Roh-URLs, Querystrings, Hashes, dynamische Dokumenttitel und Referrer nicht ungeprüft senden. Bei erforderlichen Seitenereignissen ausschließlich feste Routenbezeichnungen wie `/demo/start` und `/demo/proposals` und einen statischen Titel verwenden. Automatische Formular-, Such- und Nutzerdatenerfassung ausschließen. Werbe-Freigaben, Google Signals, User-ID und Remarketing nicht aktivieren.

Im Betreiberkonto tatsächliche Tags, Trigger, Aufbewahrung, Berechtigungen und Datenstromeinstellungen prüfen und dokumentieren. Datenschutzseiten in DE/EN um Demo-Messung, Zwecke, Empfänger, Datenkategorien und Widerruf ergänzen; vorhandene pauschale Trennungsaussagen sorgfältig aktualisieren. Keine rechtliche Freigabe allein aus technischen Tests ableiten.

Technische Referenzen: [Google Basic Consent Mode](https://developers.google.com/tag-platform/security/guides/consent?consentmode=basic) beschreibt das Blockieren der Tags bis zur Zustimmung. [Google: Personenidentifizierbare Informationen vermeiden](https://support.google.com/analytics/answer/6366371?hl=de) behandelt insbesondere URLs, Titel und Nutzereingaben. Beide am Prüftag abgerufen.

## 5. Umsetzung in überprüfbaren Arbeitspaketen

| Paket | Änderungen und betroffene Stellen | Fertig, wenn … |
| --- | --- | --- |
| AP1: Leistungsabgleich | `README.md`, aktuelle Spezifikation, Provider, Kundenmodus, Demo und Release 9.0/9.1 prüfen; interne Leistungs-/Verfügbarkeitsmatrix erstellen | Jede öffentliche Funktionsaussage belegt und Hosting-Verfügbarkeit separat markiert ist |
| AP2: Texte und Aufbau | `landing/build_site.py`: DE-/EN-Texte, Abschnittsfolge, FAQ, Metadaten; Gestaltung in `landing/public/assets/site.css` | Einstieg und Beispiel den kompletten Weg von Mail bis bestätigtem Ergebnis erklären |
| AP3: Produktbelege | Echte Demo-Screenshots mit synthetischen Daten; `landing/ASSETS.md`; mobile Ausschnitte und Alternativtexte | Screenshots zur aktuellen Demo passen und auf kleinen Bildschirmen lesbar bleiben |
| AP4: Demo-Übergang | `src/mailhelp/web/demo_site.py`, geeignete Layout-/Markenoptionen, DE-/EN-Kataloge; kein globales Umbenennen interner Module | Einstieg, Titel, Hinweise und Rückweg zur Landingpage konsistent inboxstride vermitteln |
| AP5: Messkonzept und Konfiguration | GA4-/GTM-Bestand prüfen; Demo-Datenstrom, erlaubte Ereignisse, Konfigurationsmodell und Aus-Schalter definieren | Bereinigte Tags und dokumentierte Konfiguration vorliegen; keine tatsächlichen Kundeninhalte erfasst werden |
| AP6: Demo-Consent und Analytics | Demo-spezifische Einbindung, `web/app.py`-Assetregistrierung, Demo-Response/Layout, gezielte CSP, Ereignisse nach erfolgreichen Aktionen | Zustimmung steuert sämtliche Messung; Kundenmodus und Demo ohne Consent bleiben frei von Google-Anfragen |
| AP7: Landingpage-Messung | `site.js`/`consent.js`, CTA-Positionen und Formularerfolg; doppelte automatische Erfassung ausschließen | Demo-Klick und Formularerfolg nur nach Consent, ohne Kontaktadresse und ohne Doppelzählung erfasst werden |
| AP8: Datenschutz, Build und Dokumentation | Rechtstextquellen und `build_site.py`, `landing/README.md`, `ASSETS.md`, Konfigurationsbeispiele; `python landing/build_site.py` | DE/EN und generierte Dateien übereinstimmen; keine veralteten Aussagen zu Sprache oder Analytics bestehen |
| AP9: Abnahme | Inhaltsprüfung, Browser-, Regression-, Isolations- und vollständige Qualitätstests | Alle Kriterien aus Abschnitt 6 belegt sind |
| AP10: Veröffentlichung | Erst als gesonderter autorisierter Schritt: Releasevergleich/-bau, Installation, Demo-Update, Betriebsnachweise und Rückkehrtest | Öffentliche Seiten und Demo nachweisbar den geprüften Stand ausliefern |

Reihenfolge: AP1 → AP2/AP3 → AP4; AP5 vor AP6/AP7; anschließend AP8 → AP9 → AP10. Textarbeit kann unabhängig von noch fehlendem Google-Verwaltungszugriff abgeschlossen werden. Ohne diesen Zugriff Analytics als vorbereitet, nicht als erfolgreich aktiviert melden.

Bestehende Quellen bearbeiten, nicht nur generierte HTML-Dateien. Keine neue Website-Plattform oder Hostingmigration erforderlich. Die Arbeitspakete sind für Version 9.2 vorgesehen; bei späteren Commits in `main` oder `beta` gelten Versionssprung, Changelog und README-Pflege gemäß AGENTS.md.

## 6. Abnahmekriterien und Tests

### Inhalt und Kundensicht

- Eine bisher unbeteiligte Testperson kann nach kurzem Blick sagen: Welche Arbeit wird vorbereitet? Was muss sie bestätigen? Wo erscheint das Ergebnis? Was lässt sich jetzt ausprobieren?
- Als praktische Abnahme fünf kurze Verständnistests durchführen; mindestens vier Personen beantworten diese Fragen korrekt. Das ist ein geplantes Prüfziel, kein bereits vorliegendes Forschungsergebnis.
- DE und EN enthalten dieselben Leistungsgrenzen. Kein Text verspricht automatische Ausführung ohne Freigabe, universelle Anbindung oder bereits offenen Kundenzugang.
- Eine Beispielmail, ihre Zusammenfassung und beide Vorschläge stimmen in Datum, Frist und Inhalt überein.
- Demo-Marke, Landingpage und Hinweise widersprechen einander nicht. Preise und Leistungsumfang sind nur enthalten, wenn bestätigt.

### Oberfläche und Funktion

- Desktop und mobile Breiten 1440, 768, 390 und 320 Pixel prüfen: keine abgeschnittenen Texte, kein horizontales Scrollen, lesbares Beispiel und erreichbare Hauptaktion.
- Tastatur, sichtbarer Fokus, semantische Überschriften, Kontrast, Zoom, Screenreader-Namen und reduzierte Bewegung prüfen.
- Demo-, Sprach-, Datenschutz- und Formularlinks in beiden Sprachen testen. Mit blockierten Google-Diensten und ohne JavaScript bleiben wesentliche Inhalte und Demo-Formular nutzbar.
- Bilder responsiv und mit festen Abmessungen ausliefern; Hauptinhalt nicht von Video oder Drittanbietern abhängig machen. Ladeverhalten vor/nach Umbau unter gleichen Bedingungen vergleichen.

### Analytics und Isolation

- Neue Sitzung ohne Auswahl, Ablehnung, Ablauf und Widerruf: null Anfragen an GTM/GA; auch keine zustimmungslosen Pings.
- Zustimmung: genau ein Tag-Ladevorgang, erlaubte Ereignisse in definierter Reihenfolge, keine doppelten Erfolgsereignisse durch Reload/Doppelklick.
- Ablehnung auf der Demo beeinträchtigt Start, Prüfen, simulierte Übernahme, Verwerfen und Rücksetzen nicht.
- Cookies blockiert, beschädigt, abgelaufen oder aus alter Hinweisfassung: kontrollierter Zustand, keine ungewollte Aktivierung; mehrere Tabs und Seitenwechsel prüfen.
- Kundenmodus, Adminmodus, lokaler Betrieb und deaktivierte Demo-Konfiguration: keine Analytics-Skripte, Google-CSP-Ausnahmen oder Messanfragen.
- Testdaten mit markierten synthetischen Adressen, Betreffzeilen, Freitexten und URL-Parametern einspeisen. Sämtliche simulierten Requests und Event-Payloads prüfen: keiner dieser Werte darf enthalten sein.
- Automatisierte Tests simulieren Google vollständig und senden keine Analytics-Daten. Ein späterer kontrollierter Live-Test prüft mit Zustimmung den Eingang in GA4/DebugView und die Einordnung als Demo; Testverkehr getrennt kennzeichnen bzw. filtern.

### Verbindliche technische Prüfung

Bestehende Tests unter `tests/landing/`, `tests/web/test_demo_site.py`, `tests/web/test_demo_customer_view.py`, `tests/release/test_demo_flow.py` und `ui_tests/test_ui_demo.py` ergänzen. Consent-/Video-Prüfung in `ui_tests/landing/landing_consent_video_check.py` um die neuen Fälle erweitern. Neue eigene Anwendungscodepfade erreichen 100 % Zeilen- und Branch-Abdeckung; Bugfixes erhalten vorab nachweislich fehlschlagende Regressionstests.

Nach gezielten Prüfungen vollständig und nacheinander ausführen:

```powershell
python -m devtools.check full --workers 12
python -m pytest ui_tests -n 6 --dist worksteal --no-cov
python ui_tests/landing/landing_browser_check.py
python ui_tests/landing/landing_consent_video_check.py
```

Python- und Browserprüfungen nicht gleichzeitig ausführen. Auswertung und Bildschirmfotos dokumentieren. Die Erstellung dieses Plans hat keinen Anwendungscode verändert; diese Implementierungsprüfungen wurden deshalb noch nicht als bestanden durchgeführt.

## 7. Erfolgsmessung nach Veröffentlichung

Berichte nach Sprache, Oberfläche und CTA-Position aufteilen. Kernfragen: Welche Einstiege führen zur Demo? Wie viele eingewilligte Demo-Besucher starten? Wie viele gestartete Durchläufe erreichen eine erfolgreich simulierte Übernahme? Wo brechen sie ab? Wie häufig entstehen bestätigte Interessentenanfragen?

Quoten nur mit passendem Nenner innerhalb derselben messbaren Population bilden. Landingpage-Zustimmung und Demo-Zustimmung sind getrennt; daraus ohne weitere Grundlage keinen lückenlosen Personen-Funnel errechnen. Ablehnung, Blocker und geringe Fallzahlen führen zu Messlücken. Keine scheinbare Vollerfassung und keine unbegründeten Conversion-Zielwerte behaupten. Zunächst eine Vergleichsbasis sammeln und danach Änderungen bewerten.

## 8. Veröffentlichung und Rückkehr

Bei späterem Deployment den veröffentlichten Landingpage-Stand mit `devtools.landing_release compare` vergleichen, Release bauen und mit dem bestehenden Installationswerkzeug veröffentlichen. Geänderte Datenschutz-/Nutzungsseiten mit ausliefern. Die Demo benötigt zusätzlich die geprüfte Anwendungsversion und ihre explizite Analytics-Konfiguration.

Gemäß AGENTS.md Hostpakete aktualisieren, nginx-Binary und `/var/run/reboot-required` kontrollieren. Erfolg erst nach HTTP-, Header-, Demo-, Consent- und Messprüfung dokumentieren. `docs/Serverhandbuch.md`, `docs/Betrieb.md` und betroffene `ops/server/`-Vorlagen aktualisieren; geheimnisfreie Serverkopie unter `/opt/mailhelp/server-docs` synchronisieren und Backup-Einbindung prüfen.

Rückkehr: vorherigen Landingpage-Releasepfad, vorheriges Demo-Image und Konfigurationsstand dokumentieren. Analytics bei Problemen über den getesteten Aus-Schalter deaktivieren und danach per Netzwerkprüfung verifizieren. Keine Interessentendaten oder Demo-Zustände für einen Text-/Analytics-Rollback löschen. Fehlgeschlagene Versuche getrennt vom gültigen Istzustand dokumentieren.

**Ergebnis dieser Arbeit:** Analyse und konkret ausführbarer Plan. Landingpage, Demo, Google-Konto und Server wurden nicht verändert. Die Plan-Datei ist lokal vorbereitet; Commit und Push sind noch nicht erfolgt.
