# Mailhelp 9.0 – Zugänge nach erfolgreicher Anmeldung direkt aktivieren

**Stand:** 28. November 2026. **Status:** Umgesetzt mit 9.0.1 ([Release 9.0](Release-9.0.md)),
Auftrag des Betreibers vom 28.11.2026. Noch nicht ausgeliefert; die laufenden Instanzen sind unverändert.

**Zielversion:** 9.0, erste geplante Auslieferung 9.0.1. Die Anwendungsversion
wird durch diesen Plan nicht erhöht. Commits in `main` und `beta` folgen weiterhin
den [Entwicklungsregeln](../AGENTS.md).

**Grundlagen:** [Spezifikation](../Mailhelp-Projektspezifikation.md),
[Planung 8.0](Planung-8.0.md), [Planung 8.2](Planung-8.2.md),
[Planung 8.8](Planung-8.8.md), [Serverhandbuch](Serverhandbuch.md).
Die Arbeiten an [Version 8.9](Planung-8.9.md) bleiben davon unabhängig.

## 1. Anlass und verbindliches Ziel

Bei der Diagnose der Produktivinstanz am 28.11.2026 lehnte Google den bisherigen
Refresh-Token mit HTTP 400, `invalid_grant`, „Token has been expired or revoked“
ab. Eine erneute Anmeldung war erfolgreich und der zentrale Dienst führte den
neuen Zugang als aktiv. Seine Referenz lag jedoch nur im Einrichtungsentwurf;
die laufende Anwendung nutzte weiterhin den ungültigen bisherigen Zugang.
Der genaue Grund für Ablauf oder Widerruf wurde durch diese Antwort nicht belegt.

**Ab 9.0 wird ein erfolgreich angemeldeter und geprüfter Zugang unmittelbar für
das zugehörige Zielprofil oder Postfach wirksam.** Es gibt keinen zusätzlichen
Schritt „Verbindung übernehmen“, „Entwurf übernehmen“, „Verbindungen prüfen“ oder
„Mailhelp neu starten“, um genau diesen Zugang in Betrieb zu nehmen. Die dafür
notwendige lesende Prüfung übernimmt die Anwendung automatisch.

Der Anmeldestart erklärt verständlich: „Nach erfolgreicher Anmeldung wird dieser
Zugang für dieses Profil/Postfach sofort verwendet.“ Beim Ersetzen eines Kontos
wird das betroffene Profil/Postfach vorher benannt. Es gibt keine zusätzliche
Bestätigung nach erfolgreicher Anmeldung, sofern keine Zielauswahl erforderlich ist.

Die Aktivierung eines Zugangs autorisiert keine externen Anlagen, Änderungen oder
Löschungen. Die ausdrückliche Bestätigung der jeweiligen Vorschlagsversion über
Telegram oder die authentifizierte Weboberfläche bleibt verbindlich. Insbesondere
werden wartende Vorschläge durch eine neue Anmeldung nicht automatisch ausgeführt.

## 2. Umfang

| Anmeldeweg | Ziel von 9.0 |
| --- | --- |
| Google über Inboxstride | Kalenderzugang des betroffenen Zielprofils sofort nutzen |
| Microsoft über Inboxstride | Outlook-Kalender und Microsoft To Do entsprechend dem Profil sofort nutzen |
| Notion über Inboxstride | Zugang sofort nutzen; notwendige Datenquellen-/Eigenschaftsauswahl gesondert anzeigen |
| Google und Microsoft für Postfächer über Inboxstride | OAuth-Zugang nach automatischer lesender Postfachprüfung sofort im betroffenen Postfach nutzen |
| Direkte Google-, Microsoft- und Notion-Anmeldung im Selbstbetrieb | Gleiche Aktivierungsregeln, einschließlich unterstützter Browser- und Device-Code-Verfahren |
| Unterstützte CLI-Anmeldung | Zugang dauerhaft aktiv speichern; laufende Instanz sicher benachrichtigen oder ausdrücklich melden, wenn keine Instanz läuft |
| Weitere bereits unterstützte OAuth-Verfahren, z. B. Todoist, sofern vorhanden | Bei AP1 vollständig inventarisieren und denselben Vertrag anwenden |

Die Inventur erfasst alle tatsächlich vorhandenen Anmeldewege, Rollen und
Aufrufer. Neue Anbieter und ein allgemeiner Umbau manueller Passwort- oder
API-Schlüssel-Eingaben gehören nicht zum Umfang. Die Demo bildet den Ablauf mit
synthetischen Daten ab und eröffnet keine echten Provider-Anmeldungen.

## 3. Anmeldung, Zugang und Zielauswahl

1. **Erneute Anmeldung zum gleichen Konto:** Bestehende Kalender-, Listen-,
   Datenquellen- und Ordnerzuordnungen bleiben erhalten, wenn Identität, Rechte und
   Erreichbarkeit geprüft sind. Keine erneute Auswahl eines weiterhin gültigen Ziels.
2. **Kontowechsel:** Alte Ziel-IDs werden nicht ungeprüft dem neuen Konto zugeordnet.
   Der neue Zugang wird aktiviert; die betroffenen Funktionen warten gegebenenfalls
   auf die erforderliche Auswahl. Andere Profile und Postfächer bleiben unverändert.
3. **Erste Verbindung:** Zugang direkt aktivieren. Ein eindeutig bestimmbares Ziel
   darf automatisch gewählt werden, wenn genau ein zulässiges Ziel vorliegt oder
   eine vorab ausdrücklich gewählte Zuordnung eindeutig validiert wurde. Bei mehreren
   Zielen folgt nur die notwendige Auswahl; kein beliebiger erster Kalender und
   keine zweite allgemeine Übernahmebestätigung.
4. **Unvollständiges Ziel:** „Angemeldet – bitte Kalender/Aufgabenliste/Datenquelle
   auswählen“ statt „Anmeldung fehlgeschlagen“. Nach der Auswahl wird die geprüfte
   Zuordnung unmittelbar wirksam. Notion benötigt gegebenenfalls auch das Mapping.
5. **Mehrere Funktionen eines Zugangs:** Gültige Kalender- und Aufgabenlistenziele
   werden getrennt geprüft. Ein fehlendes Listenziel darf einen gültigen Kalender
   nicht als fehlgeschlagene Anmeldung darstellen. Keine stillen Scope-Erweiterungen.
6. **Postfach:** Eine erneute Anmeldung aktiviert nicht nebenbei ein bewusst
   deaktiviertes Postfach. Ein neues Postfach benötigt weiterhin eine vollständige
   Zuordnung und die ausdrücklich gewählten Abrufeinstellungen. Die Anmeldung
   erweitert nicht die ausgewählten Ordner oder den historischen Abrufzeitraum.
7. **Ersteinrichtung:** Der Zugang wird bereits dauerhaft wirksam hinterlegt und
   geprüft. Eine insgesamt unvollständige Ersteinrichtung startet dadurch weder
   Mailabruf noch Analyse oder externe Schreibaktionen. Die übrigen
   Einrichtungsschritte bleiben erforderlich.

## 4. Sichere und sofortige Wirksamkeit

### 4.1 Bindung und Autorisierung

Der Anmeldestart ist eine authentifizierte, CSRF-geschützte Aktion mit
Idempotenzschlüssel und passender Konfigurationsversion. Der Auftrag bindet
Anbieter, Zweck, Instanz, Benutzer, Sitzung, Profil/Postfach, bisherige
Zugangsgeneration und erforderliche Rechte. Kunden dürfen nur ihre freigegebenen
Felder und Verbindungen verändern; Betreiberfelder bleiben geschützt.

Provider-Callback, OAuth-State, PKCE und gegebenenfalls Device-Code-Abschluss
werden geprüft. Ein fremder Callback allein aktiviert keinen Zugang. Vor der
lokalen Aktivierung werden Sitzung, Berechtigung und Version erneut geprüft.
Bei Cross-Site-Rückkehr erfolgt der Abschluss über einen sicheren Same-Origin-POST;
eine GET-Anfrage verändert keine Konfiguration. Ein technisch notwendiger
Sitzungswechsel wird automatisch abgewickelt, soweit sicher möglich. Bei abgelaufener
Sitzung wird lokale Neuanmeldung verlangt; ein noch gültiger gebundener Auftrag
kann danach fortgesetzt werden. Ohne JavaScript bleibt ein sicherer Fortsetzungsweg
verfügbar, jedoch keine zusätzliche fachliche Freigabe der Verbindung.

CLI-Verfahren verwenden den ausdrücklich gestarteten lokalen Administrationsauftrag
als Berechtigungsgrundlage und dürfen keine Websitzungsprüfung umgehen.

### 4.2 Aktivierung als wiederaufnehmbarer Vorgang

Eine gemeinsame Aktivierungslogik ersetzt die getrennten Entwurfswege. Sie führt
Tokenaustausch, Identitäts-/Rechteprüfung, lesende Zielprüfung, dauerhafte Speicherung
und Übernahme durch die Laufzeit zusammen. Der Zugang gilt erst als vollständig
aktiv, wenn die Laufzeit genau die gespeicherte Generation verwendet; die bloße
Erfolgsmeldung des Providers oder des zentralen Dienstes genügt nicht.

Ein versioniertes JSON-Journal hält Vorgangs-ID, Bindung, Revisionen, Generationen,
Prüfergebnis und Fortschritt, jedoch keine Tokenwerte. Vorgesehene Zustände:
`pending`, `validated`, `prepared`, `committing`, `active`, `needs_target`,
`failed`, `superseded`. `needs_target` bedeutet: Zugang aktiv, betroffene
Zielfunktion bis zur gültigen Zuordnung gesperrt. JSONL-Ereignisse protokollieren
geheimnisfreie Übergänge und sichere Fehlercodes.

Lokale Konfiguration, Geheimnisspeicher, zentraler Dienst und laufender Prozess
bilden keine gemeinsame Dateitransaktion. Deshalb ist ein verbindliches
Prepare-/Commit-/Abgleichverfahren erforderlich: Vorgang dauerhaft vormerken,
neuen Zugang vorbereiten und prüfen, gebundene Konfiguration atomar speichern,
Laufzeit übernehmen lassen und abschließend den bisherigen Zugang stilllegen.
Der zentrale Dienst darf den bisherigen Zugang und dessen Geheimnis nicht vor
dem abgesicherten Wechsel unwiederbringlich entfernen. Sein Protokoll und seine
Zustandsmodelle müssen dafür gegebenenfalls erweitert werden.

- Doppelte Rückkehr, Doppelklick und Wiederholung verwenden denselben Vorgang.
- Nach Timeout erst Status und Generation abgleichen, dann sicher fortsetzen.
- Ein Neustart setzt angefangene Vorgänge fort oder stellt einen belegbaren
  sicheren Zustand her. Unklare Ergebnisse werden nicht als Erfolg angezeigt.
- Bei konkurrierenden Anmeldungen gewinnt nur eine passende Revision; ein älterer
  Callback überschreibt weder neue Einstellungen noch einen neueren Zugang.
- Ein Fehler vor dem Wechsel lässt einen noch gültigen bisherigen Zugang bestehen.
  Scheitert die Übernahme nach gespeichertem Commit, wird der Abgleich sichtbar
  fortgesetzt; keine Behauptung einer unveränderten Altverbindung.
- Bestehende, sachfremde Einrichtungsentwürfe werden nicht mitübernommen. Den
  betroffenen Entwurf gezielt auf die neue Generation abgleichen oder als veraltet
  markieren, damit späteres Speichern den alten Zugang nicht wiederherstellt.
- Provider-Clients und kurzlebige Token-Caches der betroffenen Verbindung werden
  ersetzt. Laufende Lesevorgänge werden geordnet beendet/neu angesetzt; unklare
  externe Schreibvorgänge werden vor jeder Wiederholung abgeglichen.
- Bereits freigegebene Vorschläge erhalten keine neue Schreibberechtigung. Ändern
  sich Konto, Zweck, Rechte oder Zielbindung, ist eine neue versionsbezogene
  Freigabe erforderlich. Gleiches Konto und unverändertes Ziel werden über
  stabile Identitätsmerkmale geprüft, niemals über Anzeigenamen allein.

## 5. Status und Bedienung

Die Oberfläche unterscheidet „Anmeldung läuft“, „Zugang wird aktiviert“,
„Verbunden“, „Angemeldet – Ziel auswählen“, „Anmeldung abgebrochen“ und
„Aktivierung fehlgeschlagen“. Eine konkrete nächste Handlung erscheint direkt
bei der betroffenen Verbindung. Erfolgsanzeige und Hintergrundverarbeitung
müssen dieselbe aktive Generation verwenden.

Die bisherige Anmeldewarnung verschwindet nach erfolgreichem Kontakt über den
neuen Zugang automatisch. Ein Fehler einer anderen Verbindung bleibt sichtbar.
Authentifizierungsstatus wird je Anbieter, Zweck und Profil/Postfach zugeordnet;
die bisherige globale Zusammenfassung etwa unter `google_oauth` reicht dafür
nicht aus. Speicherung allein löscht keine Warnung ohne belegten Prüferfolg.

Alle Texte, Rückleitungen, Kundenberechtigungen und Hilfen werden in Deutsch und
Englisch angepasst. Für diesen Aktivierungsvorgang erscheint kein Neustart-Hinweis.
Andere Änderungen dürfen weiterhin ihren eigenen Neustartbedarf anzeigen.

## 6. Migration und Rückkehr

Das Update aktiviert keine alten, nur gespeicherten Anmeldeentwürfe automatisch.
Bestehende aktive Zuordnungen bleiben gültig. Bereits vor 9.0 begonnene Aufträge
werden als Altvorgänge erkannt und sicher beendet oder verlangen einen neuen
Anmeldestart; keine stille Umdeutung ihrer Autorisierung. Inkonsistenzen zwischen
zentralem Status, lokaler Referenz und Laufzeit werden erkannt und verständlich
gemeldet. Ein bloß zentral aktiver Zugang wird nicht ungeprüft übernommen.

Neue Zustandsformate erhalten explizite Schemaversionen. AP2 legt die
Kompatibilitätsmatrix zwischen Anwendung und Auth-Dienst sowie die Reihenfolge
des Updates fest. Unpassende Versionen lehnen die Aktivierung sicher ab.
Vor Deployment werden Konfiguration, Zustandsdateien und getrennte Geheimnisse
konsistent gesichert. Rückkehr auf 8.x erfolgt nur mit kompatiblem Auth-Dienst
und geprüftem Wiederherstellungsstand; widerrufene Provider-Tokens lassen sich
durch ein Backup nicht wieder gültig machen. Neue aktive Verbindungen dürfen
bei einer Rückkehr nicht unbemerkt durch alte Referenzen ersetzt werden.

## 7. Arbeitspakete

| Paket | Inhalt | Abnahme |
| --- | --- | --- |
| AP1 | Vollständige Inventur der gehosteten, direkten und CLI-Anmeldewege, Rollen, Zielauswahl und aktuellen Regression | Verbindliche Anbietermatrix und reproduzierender Test des Falls „zentral aktiv, lokal nur Entwurf“ |
| AP2 | Gemeinsamer Aktivierungsvertrag, Identitätsbindung, Journal, Auth-Protokoll, Migration und Rückkehrverfahren | Zustandsübergänge, Abbruchpunkte und Versionskompatibilität getestet |
| AP3 | Gehostete Zielzugänge: Google, Microsoft und Notion | Bestehende Ziele nach erneuter Anmeldung sofort nutzbar; notwendige Auswahl ohne allgemeine Entwurfsübernahme |
| AP4 | Postfach-OAuth und direkte Browser-, Device-Code- sowie CLI-Verfahren | Neue Generation ohne manuellen Neustart wirksam; Rollen und Abrufeinstellungen gewahrt |
| AP5 | Laufzeitwechsel, gezielter Entwurfsabgleich, verbindungsgenauer Status und DE-/EN-Oberfläche | Keine falschen Erfolgsanzeigen, fremden Warnungslöschungen oder Rücksetzungen durch alte Entwürfe |
| AP6 | Gesamtprüfung, Spezifikation, Konfigurationsbeispiele, Bedienung und Releaseunterlagen | Alle unten genannten Regressionen und vollständigen Prüfungen bestanden |

AP1 und AP2 gehen der Implementierung voraus. AP3/AP4 nutzen denselben Vertrag.
AP6 schließt erst nach AP3–AP5 ab. Dieser Plan beauftragt keine Bereitstellung.

## 8. Verbindliche Tests und Freigabe

Alle automatisierten Tests verwenden synthetische Daten und simulierte Anbieter.
Jeder Bugfix enthält eine Regression, die vor dem Fix fehlschlägt und danach besteht.

- Ausgangsfehler: alter Google-Zugang `invalid_grant`, neue Anmeldung erfolgreich;
  unmittelbar danach benutzt der laufende Kalenderadapter die neue Generation,
  die Warnung verschwindet und kein zusätzlicher Übernahme-/Neustartschritt ist nötig.
- Dieselbe Prüfung für Microsoft, Notion, Postfächer und alle inventarisierten Wege,
  einschließlich mehrerer Profile und getrennter Zwecke beim selben Anbieter.
- Erstverbindung, gleiches Konto, anderes Konto, fehlende Rechte, keine/eine/mehrere
  Zieloptionen, ungültig gewordenes Ziel, Notion-Mapping und deaktiviertes Postfach.
- Ablehnung und Abbruch beim Provider, Netzwerkfehler, Timeout, kaputte Antwort,
  Fehler der lesenden Prüfung, Speicherversagen und fehlgeschlagene Laufzeitübernahme.
- Prozessabbruch/Neustart an jedem dauerhaften Übergang sowie unklare Antworten
  zwischen Anwendung und Auth-Dienst; keine verlorene oder doppelte Aktivierung.
- Wiederholung, Browser-Zurück, doppelter Callback, zwei parallele Anmeldungen,
  gleichzeitige Profiländerung, Löschung/Deaktivierung des betroffenen Profils
  sowie alte Einrichtungsentwürfe und Caches.
- Fehlende/abgelaufene/widerrufene Sitzung, CSRF, falscher State/PKCE, fremder
  Benutzer/Instanz/Zweck, veraltete Version, manipulierte IDs und Kundenfeldgrenzen.
- Kein Kalender-/Aufgaben-Schreibaufruf durch Anmeldung oder lesende Prüfung;
  neue Verbindung führt keine wartenden Vorschläge ohne gültige Freigabe aus.
- Migration aus 8.x, inkompatible Dienstversion, Rückkehrverfahren, keine Secrets
  in HTML, Logs, Journal oder Statusantworten; gleichwertiger Demoablauf.
- Browsersuite prüft echte Bedienfolgen einschließlich Same-Origin-Rückkehr,
  abgelaufener Sitzung, Auswahlbedarf und unmittelbar wirksamer erneuter Anmeldung.

Für sämtlichen eigenen Anwendungscode gelten **100 % Zeilen- und 100 %
Branch-Abdeckung**, ohne Coverage-Ausnahmen oder wirkungslose Tests.
Vollständige Python-Prüfung: `python -m devtools.check full --workers 12`.
Danach, niemals gleichzeitig: `python -m pytest ui_tests -n 6 --dist worksteal --no-cov`.
Unterschreitung eines der Coverage-Werte muss die Prüfung scheitern lassen.

Bei Umsetzung werden Spezifikation, `config.example.yaml`, betroffene weitere
Vorlagen, Bedienung, DE-/EN-Hilfe, README und Changelog angepasst. Die bisherige
Dokumentation des getrennten Speicherns/Übernehmens bleibt bis dahin gültig und
wird mit 9.0 für die hier beschriebenen Anmeldeabläufe ausdrücklich ersetzt.

Ein später ausdrücklich beauftragtes Deployment umfasst die Host-Paketupdates
(`apt-get update && apt-get upgrade -y`), nginx-Binary-Prüfung und Kontrolle von
`/var/run/reboot-required`. Nach verifiziertem Erfolg werden Serverhandbuch,
Betriebsnachweis, betroffene Vorlagen und die geheimnisfreie Serverkopie unter
`/opt/mailhelp/server-docs` einschließlich Backup-Aufnahme synchronisiert und
geprüft. Dokumentiert werden Datum, Versionen, Schritte, Ergebnisse und Rückkehrweg.
Erst danach darf der neue Serverstand als bestätigt gelten.
