# OAuth-Inventur für Mailhelp 9.0

Stand: 28. November 2026. Grundlage: [Planung 9.0](Planung-9.0.md).
Dies ist die Bestandsaufnahme von AP1 (Ausgangslage vor 9.0). Umgesetzt ist der Plan mit 9.0.1,
siehe [Release 9.0](Release-9.0.md); die Spalte „heutige Wirksamkeit“ beschreibt den Stand bis 8.9.8.

## Vorhandene Anmeldewege

| Anbieter / Zweck | Einstieg und Abschluss | Speicherung und heutige Wirksamkeit | Aufrufer |
| --- | --- | --- | --- |
| Google Kalender, gehostet | `HostedGoogleSite`: `/google/verbinden`, `/einrichtung/google/abschluss`, `/google/kalender` | `HostedProfiles.save` schreibt in den Einrichtungsvorschlag; anschließend aktiviert `/intern/activate` den Kandidaten zentral. Der laufende Kalenderadapter wird dadurch nicht ersetzt. | Ersteinrichtung und laufende Anwendung; Betreiber und Kunde |
| Microsoft Kalender und To Do, gehostet | `HostedTargetsSite`: `/microsoft/verbinden`, `/einrichtung/microsoft/abschluss`, `/microsoft/ziele` | `HostedTargetContext.save` schreibt den Einrichtungsvorschlag. Kalender und Aufgabenliste werden gemeinsam übernommen; die Eingaben werden bislang nicht einzeln auf Erreichbarkeit geprüft. | Ersteinrichtung und laufende Anwendung; Betreiber und Kunde |
| Notion, gehostet | `HostedTargetsSite`: `/notion/verbinden`, `/einrichtung/notion/abschluss`, `/notion/ziele` | Datenquellen werden lesend aufgelistet; Verbindungsreferenz und Datenquelle landen im Entwurf. Danach folgt gegebenenfalls die Eigenschaftszuordnung. | Ersteinrichtung und laufende Anwendung; Betreiber und Kunde |
| Gmail und Microsoft IMAP, gehostet | `MailboxOAuthSite`: `/postfach/oauth`, `/einrichtung/postfach/abschluss`, `/postfach/oauth/ordner` | Lesende Ordnerprüfung; in der Ersteinrichtung dauerhaft im Ersteinrichtungszustand, im laufenden Betrieb über `ReconnectActivation` in Konfiguration und Zugangsspeicher. Adapterübernahme über `MailboxRuntime` am nächsten sicheren Zyklus. | Ersteinrichtung und laufende Anwendung; Betreiber und Kunde |
| Google Kalender und Google Tasks, direkt | `OAuthSite` und `BrowserOAuth`: `/auth/google/start`, `/auth/google/callback` | Profilbezogener Refresh-Token in `.env`; Kalender-/Listenauswahl separat als Entwurf. Laufende Tokenanbieter werden nicht ersetzt. | Ersteinrichtung und laufende Anwendung; Websitzung |
| Microsoft Kalender und To Do, direkt | `/auth/microsoft/device`, Hintergrundabfrage in `BrowserOAuth` | Refresh-Token in `.env` und profilbezogener `microsoft-token*.json`; Laufzeitwechsel fehlt. | Ersteinrichtung und laufende Anwendung; Websitzung |
| Notion, direkt | `/auth/notion/start`, `/auth/notion/callback` | Rotierender Grant in profilbezogener privater Tokendatei; Datenquelle und Mapping separat. | Ersteinrichtung und laufende Anwendung; Websitzung |
| Google, CLI | `mailhelp --google-auth [--profile N]`, `runtime/google_login.py` | Loopback-Callback, State und PKCE; Refresh-Token dauerhaft in `.env`. Keine Benachrichtigung einer laufenden Instanz. | Lokaler Administrationsauftrag |
| Microsoft, CLI | `mailhelp --microsoft-login [--profile N]`, `MicrosoftTokenProvider.device_login` | Device-Code-Verfahren; profilbezogene Tokendatei. Keine Benachrichtigung einer laufenden Instanz. | Lokaler Administrationsauftrag |

Google-Tasks-Zugriff wird nur im direkten Google-Verfahren unterstützt; der gehostete
Google-Kalenderzugang hat keine Tasks-Rechte. Ein direkter Postfach-OAuth-Dialog ist
nicht vorhanden. Todoist verwendet einen eingegebenen API-Token; vorhandene
Client-ID-/Client-Secret-Felder begründen keinen implementierten OAuth-Anmeldeweg.
CalDAV, Apple Erinnerungen, IServ und manuelle Geheimniseingaben sind keine weiteren
OAuth-Anmeldeverfahren dieses Plans.

Die Demo setzt keine Provideranmeldung um; sie muss den neuen Ablauf später mit
synthetischen Zugängen darstellen. Die Kundenrouten werden in
`web/permissions.py`, die erlaubten Felder zusätzlich durch die
Konfigurationsdienste begrenzt. Die Inventur ersetzt keine Prüfung dieser Grenzen
bei der späteren Aktivierung.

## Nachweis des Ausgangsfehlers

`app/browser_accounts.py::save_targets` ruft ausschließlich `SetupService.save`
auf. `HostedGoogleSite.adopt` ruft diesen Callback auf und aktiviert danach den
Kandidaten beim zentralen Dienst. Weder dieser Callback noch der Abschluss ersetzen
den laufenden Kalenderadapter. Der bestehende Test
`tests/profiles/test_hosted_wiring.py::test_the_running_app_binds_target_profiles_and_offers_the_connection`
prüft ausdrücklich das Speichern im Entwurf. Ein zentral aktiver Kandidat ist
deshalb kein Nachweis einer lokalen Übernahme.

Die direkte Browser-Rückkehr tauscht den Code bisher sogar in einer GET-Anfrage.
Die Umstellung auf einen authentifizierten Same-Origin-POST samt CSRF-Prüfung ist
Bestandteil von AP4 und noch nicht mit der Protokollerweiterung erledigt.

## Vorbereiteter Teil des Aktivierungsvertrags

Das neue zentrale [Aktivierungsprotokoll](OAuth-Aktivierungsprotokoll-9.0.md)
trennt Vorbereitung, Commit und Laufzeitbestätigung. Der Regressionstest
`tests/auth/test_staged_activation.py::test_regression_replacement_keeps_previous_secret_until_runtime_acknowledges`
scheiterte vor Einführung der neuen Methoden und besteht danach. Er schützt den
alten Zugang bis zum bestätigten Wechsel, behebt allein jedoch noch nicht den
oben beschriebenen Entwurfsfehler der Anwendung.

Mit 9.0.1 sind lokaler Aktivierungskoordinator mit Journal, stabile Identitätsprüfung, getrennte
Zielauswahl, Anschluss aller oben inventarisierten Wege, Laufzeitübernahme und verbindungsgenaue
Meldungen umgesetzt und mit der vollständigen Prüfung abgenommen ([Release 9.0](Release-9.0.md)).
