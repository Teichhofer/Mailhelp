# Serverhandbuch Inboxstride

Geprüft für Mailhelp 11.0.3 (Produktion, Demo, Kundeninstanz `kunde`) und Anmeldedienst 9.10.10

Stand: 28. Dezember 2026. Diese Anleitung verbindet den bestätigten Serverbestand
mit den [Konfigurationsvorlagen](../ops/server/README.md). Detaillierte Änderungsnachweise
und ältere Rückkehrpunkte stehen in [Betrieb](Betrieb.md). Private Dateien werden
aus der getrennten Sicherung bereitgestellt, niemals aus Git.

## Bestätigter Bestand und Grenzen

Die Sammelauswahl lässt sich unter `/mails/fehler/alle?aktion=retry` mit einer
angemeldeten Sitzung lesend prüfen. Für eine Betriebsprüfung nur die angezeigte
Anzahl prüfen. Erst die Bestätigung beauftragt die erneute Verarbeitung.

Am 17.12.2026 wurde in Produktion der Kalenderentwurf neu auf die gültige
`config.yaml` bezogen. Image, Dienstkonfiguration und Vorlagen blieben gleich.
Bei `request_failed` mit `ConfigurationConflict` für `/einstellungen/zielprofile`
zuerst die Basis des Entwurfs mit der gesicherten Konfiguration vergleichen.
Den Entwurf nur bei nachweislich unabhängigen Änderungen wie im
[Betriebsnachweis](Betrieb.md) vom 17.12.2026 aktualisieren. Bei Überschneidungen
die Unterschiede vor einer Übernahme mit dem Nutzer klären.

Seit 28.12.2026, etwa 06:37 UTC, laufen Produktion, Demo und `kunde` mit
`mailhelp-production:11.0.3` aus `/opt/mailhelp/releases/11.0.3` (Commit `d56c6037`).
Prüfsummen stehen in `/opt/mailhelp/uploads/candidate-1103.json`.
Auth läuft unverändert auf `inboxstride-auth:9.10.10-2649cab` (Tag in `/opt/inboxstride-auth/.env`), die
Landingpage auf `20261219T165512Z-d1ae72c`. Rückkehr auf 11.0.1 und Sicherungen vom 28.12.
(`…-11.0.3-20261228T063409Z`)
siehe [Betriebsnachweis](Betrieb.md). Seit 9.9.8 prüft jede neue Version beim ersten Start ihre
Zustände, Hilfe und Statusseite (`update-check.json`); nicht lesbare Zustände halten den Start mit
Ursache an. Vor einem Update daher wie für 11.0.3 die Zustände mit dem Kandidaten an einer Kopie
prüfen (`stage1103/probe_copies.py`; das Stage-Verzeichnis braucht Rechte 755, damit der Container es lesen kann).
Zusätzlich mit `fingerprint_probe.py` altes und neues Image an der Produktionskonfiguration vergleichen. Weicht der
Fingerabdruck ab, bleiben nicht abgeschlossene Mails nach dem Wechsel liegen; dann nicht ausliefern, bis die Ursache klar ist.
Bei einem bewussten Modell- oder Promptwechsel ändert er sich immer; dann erst wechseln, wenn keine Mail in Arbeit ist.
Die Produktion liest ihre eigene `runtime/prompts.yaml` und
`runtime/decisions_prompts.yaml` (beide seit 28.12.2026 Repository-Stand `d56c6037`, Vorgänger als `*.before-11.0.3`); neue
Promptvorlagen wirken dort erst nach bewusstem Ersetzen, `kunde` und Demo nutzen die Vorlagen des Images. Seit 9.9.7 startet ein Wächter einen stehenden Mailhelp-Prozess
höchstens einmal je Stunde und dreimal am Tag neu (`worker-health.json`, Ereignis `worker_stalled`). Die Kalenderwahl erfolgt direkt über
`/google/kalender/wechseln?profile=1` für Profil 1. Andere Profile verwenden
ihre eigene Nummer. Bei einer abgelaufenen Google-Freigabe startet „Weiter zu Google“ die erneute Anmeldung. IServ meldete am 17.12. einen DNS-Fehler.

Centron, Deutschland; Ubuntu 26.04.1 LTS. Zuletzt ermittelt: Docker 29.1.3,
Compose 2.40.3, nginx 1.28.3 (Paket 1.28.3-2ubuntu1.16). Host-Pakete zuletzt am 28.12.2026 geprüft, zuletzt am 26.12.2026 aktualisiert;
Kernel `7.0.0-56-generic` seit dem Neustart vom 26.12.2026, keine offene Neustartanforderung.
Swap aktiv, kein Neustart erforderlich. Stand 15.12.2026: nginx und Formulardienst aktiv,
vier Container aktiv – Produktion, Demo, Kundeninstanz `kunde` und Auth gesund.
Der Host hat rund 1,8 GiB RAM und seit 04.12.2026 zusätzlich 1 GiB Swap
unter `/swapfile-mailhelp` (root/0600), aktiv und dauerhaft in fstab eingetragen.
Am 03.12.2026 um
21:11:03 UTC beendete der Kernel den Produktionsprozess wegen globalen
Speichermangels; Docker startete ihn automatisch neu. Der Tätigkeitsbericht
pausierte dadurch bei 1923 gelesenen Mails und 1812 Aufrufen, mit erhaltenen
Teilergebnissen. Nach ausdrücklicher Nutzerfreigabe wurde der Puffer am
04.12.2026 eingerichtet und der Bericht um 04:41 UTC authentifiziert fortgesetzt.
Die zuvor abgelehnte automatische Freigabe wurde damit durch die ausdrückliche
Nutzeranweisung abgelöst. Die Ursache des hohen Anwendungsspeicherverbrauchs
ist durch den Puffer nicht behoben.
Produktion, Demo und `kunde` verwenden nach dem Update vom 30.11.2026 (zweites Update des Tages) tatsächlich
`mailhelp-production:9.3.1-bba6803` (Commit `bba68036`, Rückkehrpunkt `9.2.3-8c7222e`), der Auth-Dienst
`inboxstride-auth:9.3.1-bba6803` (Aktivierungsprotokoll 2, Merkmal `slot`, Zustand Schema 3; Rückkehrpunkt `9.2.3-8c7222e`,
siehe [Betrieb](Betrieb.md)). Seit 02.12.2026 laufen alle vier Container auf 9.3.8: Produktion, Demo und `kunde` auf
`mailhelp-production:9.3.8-42162fe` (Rückkehrpunkt `9.3.1-bba6803`), der Auth-Dienst auf `inboxstride-auth:9.3.8-42162fe`
(zusätzlich Merkmal `google_tasks`, Zustand unverändert; Rückkehrpunkt `9.3.1-bba6803`). Seit 03.12.2026 laufen
Produktion, Demo und `kunde` auf `mailhelp-production:9.4.0-32182ca` (Rückkehrpunkt `9.3.8-42162fe`); der Auth-Dienst
bleibt auf `inboxstride-auth:9.3.8-42162fe`, weil 9.4 ihn nicht ändert.
Seit dem zweiten Update vom 03.12.2026 laufen Produktion, Demo und `kunde` auf
`mailhelp-production:9.5.0-ddaf5a1` (Commit `ddaf5a12`, Rückkehrpunkt `9.4.0-32182ca`), Auth weiterhin auf 9.3.8.
Der alte hängende Queue-Eintrag einer verschwundenen Mail wurde regulär übersprungen; danach wurden alle drei
Postfächer durchsucht und Folgemails verarbeitet. Der Betriebsnachweis nennt Sicherungen und Prüfungen.
Seit 03.12.2026, 21:08 UTC, läuft ausschließlich Produktion auf
`mailhelp-production:9.5.3-worktree-1198d94d`: geprüfter, noch nicht committeter
Arbeitsstand auf Basis `0c5d4205`, identifiziert durch das Quellarchiv und sein
Dateiprüfsummenmanifest. Demo und `kunde` bleiben auf 9.5.0, Auth auf 9.3.8.
Für Tätigkeitsberichte gelten produktiv 5000 Mails und ein KI-Budget von höchstens
1,5 Aufrufen je gezählter Mail innerhalb dieser Mailgrenze (abgerundet), maximal
7500. Kleinere konfigurierte Aufrufgrenzen bleiben wirksam. Rückkehrpunkt: 9.5.0;
Einzelheiten und überprüfte Ergebnisse im Betriebsnachweis.
Änderungen im lokalen Checkout sind damit
nicht automatisch produktiv. Der Betreiber bestätigt am 20.11.2026 den erfolgreichen
Google-Pilotabschluss einschließlich Übernehmen der Verbindung. Der anschließende
Serverabgleich fand jedoch nur eine zentrale aktive Verbindung und keine lokale
Kalenderreferenz. Am 30.11.2026 wurde diese verwaiste Verbindung getrennt; seitdem nutzt die Produktion den
zentralen Zugang `4008b84a…` (siehe [Betrieb](Betrieb.md), „Google-Zugang der Produktion wiederhergestellt“).

| Dienst | Quelle / veränderliche Daten | Zugang |
| --- | --- | --- |
| Produktion | `/opt/mailhelp/releases/`, `/opt/mailhelp/runtime` | nginx → `127.0.0.1:8765`, `stefan.inboxstride.de` |
| Demo | `/opt/mailhelp-demo/compose.yaml`, Volume `mailhelp-demo-runtime` | nginx → `172.30.86.2:8765`, `demo.inboxstride.de` |
| Kundeninstanz (8.7, Test) | `/opt/mailhelp-kunde/compose.yaml`, `/opt/mailhelp-kunde/runtime`, `operator.yaml` (mit Preisannahme `learning_usd_per_million_tokens`); seit 01.12.2026 `operator.env` (root, 0600, `env_file`), `hosted-auth/` (65532, 0700/0600) und Netz `inboxstride-auth` (Planung 9.3, AP6); Image `mailhelp-production:9.7.1` (wie Produktion und Demo) | nginx → `127.0.0.1:8766`, `kunde.inboxstride.de` |
| Landingpage | Git `landing/`; `/opt/inboxstride/current` → Release (seit 02.12.2026 `20261202T082959Z-42162fe`) | `inboxstride.de`, `www.inboxstride.de` |
| Formulardienst | systemd `inboxstride`, `/var/lib/inboxstride/leads` | Loopback-Port 8877, nginx |
| OAuth | `/opt/inboxstride-auth/`, Compose `inboxstride-auth` | nginx → `127.0.0.1:8780`; intern mTLS `auth-intern:8443` |
| Sicherung | `/etc/mailhelp-backup`, `/opt/mailhelp-backup` | systemd-Timer, Dropbox |
| Testaccounts | `/usr/local/sbin/mailhelp-trial`, `/opt/mailhelp-trials` (noch leer, nicht im Backup), Timer `mailhelp-trial-expire` 03:15 | nginx je Testaccount; DNS-Platzhalter `*.inboxstride.de` fehlt noch |

Die ursprünglich geplante isolierte Neuaufbau-/Reparaturprobe wurde laut
[Planung 8.0](Planung-8.0.md) am 19.11.2026 vom Betreiber abgewählt. Die nachfolgende
Neuaufbauanleitung ist deshalb kein Nachweis eines vollständig getesteten VPS-Restores.
Dateirückdownload und Archivprüfsummen wurden dagegen geprüft, siehe Backup-Anleitung.

## Neuaufbau: Voraussetzungen und Reihenfolge

1. Linux-VPS mit ausreichend Speicher für aktive Daten, Images und ein zusätzliches
   konsistentes Backup bereitstellen. Administrationszugang mit SSH-Schlüssel
   unabhängig von Mailhelp testen. Aktuelle Paketquellen und Sicherheitsupdates verwenden.
2. Docker Engine mit Compose-Plugin, nginx, Python 3, PyYAML und rclone installieren.
   Die verwendeten Versionen und Paketquellen im Betriebsnachweis festhalten.
   Git-Checkout und passende private Sicherung derselben Installation bereitstellen.
3. Verzeichnisse gemäß Tabelle anlegen. Produktion/Demo laufen mit der UID aus dem
   jeweiligen Dockerfile; Runtime-Rechte daran ausrichten. Der Auth-Container nutzt
   UID 65532; dessen Daten-/Secretverzeichnisse benötigen Eigentümer 65532 und Modus
   0700, Geheimdateien 0600. Die private Auth-CA bleibt außerhalb der Container.
4. Versionierte Quellen nach `/opt/mailhelp/releases/<Version>-<Commit>` übertragen.
   Keine `.env`, Zustandsdateien oder privaten Schlüssel in den Buildkontext aufnehmen.
   Mailhelp-Image mit dem Repository-Dockerfile und Auth-Image mit
   `ops/auth/Dockerfile` bauen; unverwechselbare Versions-/Commit-Tags verwenden.
5. Auth-Compose gemäß Vorlage einrichten und starten; das Netz `inboxstride-auth`
   entsteht dadurch. Auth-Geheimnisse und mTLS gemäß folgendem Abschnitt bereitstellen.
6. Produktions-Compose aus Vorlage nach `/opt/mailhelp/compose.setup.yaml` übernehmen,
   Releasepfad/Image einstellen und Runtime wiederherstellen beziehungsweise eine
   frische Ersteinrichtung vorbereiten. Vorlagen niemals über private Konfiguration kopieren.
7. Demo aus der eigenen Vorlage mit eigenem Volume und isoliertem Netz einrichten.
   Sie erhält weder Produktions-Mounts noch Auth-Netz oder produktive Zugangsdaten.
   Kundeninstanzen (8.7) aus `ops/server/kunde.compose.example.yaml` mit eigenem Verzeichnis,
   schreibgeschützt eingebundener `operator.yaml`, ab 9.3 mit `operator.env` (Vorlage
   `ops/server/kunde.operator.env.example`) und Instanzzertifikat, und eigenem Bewertungsstand
   (`--set-valuation` vor der Ersteinrichtung) einrichten und mit `mailhelp --check-instance --online` prüfen,
   siehe [Betrieb](Betrieb.md). Kostenlose Testaccounts (9.1.34, noch nicht eingerichtet) legt
   `mailhelp-trial create` (`devtools/trial_instance.py`) als Kundeninstanzen unter `/opt/mailhelp-trials`
   an. Sie werden nicht wiederhergestellt, sondern nach einem Neuaufbau neu bereitgestellt (Testvereinbarung:
   keine Datensicherung). Ablauf in [Betrieb](Betrieb.md), Abschnitt „Kostenlose Testaccounts“.
8. Landingpage aus `landing/` bauen; Quell-README und `devtools/landing_install.py`
   für die Installation verwenden. Formulardaten außerhalb der Releases wiederherstellen.
9. DNS, nginx und TLS wie unten einrichten. Erst nach internen Gesundheitsprüfungen
   öffentlich freigeben. Anschließend Backup-Dienst installieren und Probesicherung prüfen.

## DNS, nginx, TLS und Netzwerk

Die DNS-A-/gegebenenfalls AAAA-Einträge von Hauptdomain, www, Demo, Auth und jeder
freigeschalteten Nutzerinstanz müssen auf den vorgesehenen Host zeigen. AAAA nur
setzen, wenn die komplette Erreichbarkeit über IPv6 geprüft ist. Subdomains allein
registrieren noch keine berechtigte Instanz beim Anmeldedienst.

nginx-Sites liegen überwiegend unter `/etc/nginx/sites-available`, aktivierte Links unter
`sites-enabled`. Ausnahme: `sites-enabled/mailhelp-domain` ist im bestätigten Bestand
eine reguläre Datei, kein Link. Die Auth-Vorlage ist
`ops/server/nginx-auth.inboxstride.de.example.conf`; die übrigen bestehenden Sites
werden aus der privaten Serverkonfigurationssicherung wiederhergestellt und an DNS
und Pfade angepasst. Bestehende Site-Namen: `inboxstride-http`, `inboxstride-https`,
`mailhelp-demo-http`, `mailhelp-demo-https`, `mailhelp-kunde-http`, `mailhelp-kunde-https`, `mailhelp-domain`, `mailhelp-http`,
`mailhelp-ip`, `auth.inboxstride.de`. Vor jedem Reload `nginx -t` ausführen.

Öffentlich erforderlich: HTTP 80 für ACME/Weiterleitung, HTTPS 443 sowie der bewusst
konfigurierte SSH-Administrationsport. Interne Anwendungsports nicht öffentlich öffnen.
Die zuletzt ermittelte ufw-Konfiguration war inaktiv; dies ist eine Bestandsangabe,
keine Empfehlung zum Abschalten einer Firewall. Neue Regeln erst mit getestetem
zweitem Administrationszugang aktivieren; Docker-Portfreigaben separat prüfen.
Die Produktionsvorlage `ops/server/nginx-mailhelp.example.conf` schaltet Zugriffslogs
aus, damit lokale OAuth-Abschlussbelege nicht in nginx-Querystrings landen. Gegenüber
der am 20.11.2026 gelesenen Produktions-Site ist dies eine noch zu übernehmende Härtung.

Let's Encrypt wird per certbot-Container v5.10.0 und Webroot erneuert. Schlüssel
und Konfiguration liegen unter `/etc/letsencrypt`. Die tatsächlich vorhandenen
Erneuerungsskripte unter `/usr/local/sbin` heißen `renew-inboxstride`,
`renew-inboxstride-auth`, `renew-mailhelp-demo`, `renew-mailhelp-kunde`, `renew-mailhelp-domain` und
`renew-mailhelp-ip`; zugehörige Zeitpläne liegen unter `/etc/cron.d`. Sie sind im
Backup enthalten. Bei Neuaufbau Webroot, Zertifikatnamen, DNS und nginx-Pfade zuerst
abgleichen, dann die wiederhergestellten Skripte prüfen. Testausstellung gegen
ACME-Staging verwenden; Produktionslimits nicht durch wiederholte Versuche belasten.

## Zentraler Google-Zugang und Instanzen

Öffentlicher Callback: `https://auth.inboxstride.de/auth/google/callback`.
Google-Webclient und Kalender-Scopes gemäß Planung 8.0 konfigurieren. Der Kalender-
Client erhält dadurch keinen Gmail-Zugriff. Seit 9.3.8 zusätzlich im Google-Cloud-Projekt die Google Tasks API
aktivieren und den Scope `https://www.googleapis.com/auth/tasks` auf dem Zustimmungsbildschirm (Datenzugriff)
eintragen und in die Verifizierung aufnehmen; angefordert wird er nur für Zielprofile mit Google Tasks. Ohne diese
Freigabe lehnt Google die Anmeldung solcher Profile ab, Kalenderanmeldungen bleiben unberührt. Private Clientdatei nur kurzfristig
geschützt bereitstellen und mit `python -m inboxstride_auth set-client` importieren.
Exakte CLI-Parameter vor Verwendung mit `python -m inboxstride_auth --help` prüfen.

`create-key` erstellt den Speicherschlüssel. `ca-init` erstellt die private CA,
`issue auth-intern --server` das Dienstzertifikat; `issue <Instanz>` erstellt das
Clientzertifikat. Die CLI-Kommandos laufen mit den in der Auth-Compose-Vorlage
genannten `INBOXSTRIDE_AUTH_*`-Pfaden. CA, Schlüssel und verschlüsselten Zustand
zusammen und getrennt vom Code sichern. Den privaten CA-Schlüssel nie in den
laufenden Auth-Container mounten.

Mit `register` werden Instanz-ID, erlaubter Host und Zertifikatsfingerabdruck gebunden.

Betreiberkommandos mit Zustands-/Secretänderungen (`register`, `disable`, `set-client`,
`set-mail-client`, `set-notion-client`, `sweep`, Schlüsselrotation) im Wartungsfenster bei gestopptem
Auth-Dienst ausführen. Es gibt genau einen zustandsschreibenden Dienstprozess;
die Sperren koordinieren seine Threads, nicht unabhängig gestartete Container.
Vorher Zustand und Schlüssel getrennt sichern, danach Dienst wieder starten und
Healthcheck sowie mTLS-Zugriff prüfen. Kein zweiter Auth-Dienst auf denselben Dateien.

Die Nutzerinstanz erhält ihre Dateien unter `runtime/hosted-auth/` und `hosted_auth`
in `config.yaml`. Frische Instanzen können stattdessen mit den
`MAILHELP_HOSTED_AUTH_URL`, `_INSTANCE`, `_CERT`, `_KEY`, `_CA`-Variablen vorbereitet
werden. Beispiele und Dateizuordnung stehen in `ops/server/README.md`.
Keine Tokens oder Schlüssel als CLI-Werte in Shell-Historien schreiben.

### Kundeninstanzen: KI-Zugang und zentrale Anmeldung durch den Betreiber (9.3)

Kunden richten ihre Instanz selbst ein (vier Schritte, kein KI-Schritt). Alles, was sie nicht verwalten
dürfen, stellt der Betreiber vorher bereit:

1. `operator.env` neben `operator.yaml` anlegen (root, 0600) und mit einem Editor füllen; Namen siehe
   `ops/server/kunde.operator.env.example`. Compose übergibt sie als `env_file`; die Datei wird nie in den
   Container eingebunden. `operator.yaml` bleibt geheimnisfrei. Schlüsselmodell (Betreiberentscheidung 01.12.2026): ein
   gemeinsamer OpenRouter-Schlüssel für Kundeninstanzen und Testaccounts, mit Ausgabengrenze im OpenRouter-Konto.
   Er liegt zusätzlich unter `/root/mailhelp-secrets/openrouter-customers.key` (root, 0700/0600) für
   `mailhelp-trial create --openrouter-key-file`; Sicherung getrennt wie die übrigen Zugangsdaten.
2. Instanzzertifikat in einem Container ohne Netz ausstellen und die CA-Kette dazulegen:
   `docker run --rm --network none --user 0:0 -v /opt/inboxstride-auth/ca:/ca:ro -v <instanz>/hosted-auth:/out
   inboxstride-auth:<tag> issue /ca /out <id>`, danach `ca.pem` aus `/opt/inboxstride-auth/ca/` nach
   `hosted-auth/` kopieren und Verzeichnis und Dateien an 65532 übergeben (0700/0600).
3. Im Wartungsfenster: Zustand des Anmeldedienstes sichern, Dienst anhalten,
   `docker compose -p inboxstride-auth -f /opt/inboxstride-auth/compose.yaml run --rm --no-deps -T
   -v <instanz>/hosted-auth/<id>.pem:/register/<id>.pem:ro auth register <id> <host> /register/<id>.pem`,
   Dienst wieder starten (`up -d --no-deps auth`) und `/health` prüfen.
4. Compose-Datei um `env_file`, die schreibgeschützte Einbindung `./hosted-auth:/hosted-auth:ro` und das externe
   Netz `inboxstride-auth` ergänzen (Vorlage `kunde.compose.example.yaml`), `config --quiet`, `up -d`.
5. `docker exec <container> mailhelp --check-instance --online --config-directory /config`: KI-Zugang,
   zentrale Anmeldung und beide Online-Zeilen müssen `OK` sein. Ein angefangener Einrichtungsentwurf bleibt
   erhalten; nach dem Postfach folgen direkt Kalender und Aufgaben.

Abbau: Instanz mit `disable <id>` sperren (trennt ab 9.3 auch ihre Verbindungen und löscht deren Refresh-Tokens),
`operator.env` und `hosted-auth/` löschen, einen eigenen OpenRouter-Schlüssel im OpenRouter-Konto widerrufen.
Kostenlose Testaccounts erledigen die Schritte 1–4 und den Abbau mit `mailhelp-trial` (siehe [Betrieb](Betrieb.md)).

**Umsetzungsstand 30.11.2026:** Diese Bereitstellung ist mit 9.3.1 im Code vorbereitet und mit simulierten
Diensten geprüft; seit dem Abend laufen alle Instanzen und `mailhelp-trial` mit 9.3.1. Für `kunde` sind
seit 01.12.2026 alle Schritte ausgeführt (AP6); `--check-instance --online` meldet KI-Zugang, zentrale Anmeldung und
beide Online-Zeilen `OK`. Wichtig: Kein Werkzeug darf `register` per `docker compose run` aus einem Skript auf der
Standardeingabe ausführen, ohne `</dev/null` anzuhängen; sonst liest der Container den Rest des Skripts und der
Anmeldedienst bleibt angehalten (Betriebsnachweis 01.12.2026). Für Testaccounts ist die Bereitstellung noch nicht
ausgeführt.

nginx veröffentlicht ausschließlich den Callback; interne Tokenausgabe erfolgt über
mTLS im Docker-Netz. Falsches/fehlendes Zertifikat muss scheitern. Auth-Querystrings
nicht protokollieren. Healthchecks geben keine Verbindungen oder Geheimnisse aus.
Die lokale Übernahme braucht eine gültige Sitzung, CSRF, passende Entwurfsversion
und Idempotenzschlüssel. Eine neue Kalenderverbindung ist keine Schreibfreigabe.

### Google-Verifizierung des zentralen OAuth-Clients (Stand 02.12.2026)

Eingereicht im Google-Cloud-Projekt `430708375705` (Google Auth Platform, Verifizierungscenter). Client-ID
`430708375705-unk71re8vjpe17qhd2he04cn8qcbgn9g.apps.googleusercontent.com` (öffentlich, kein Geheimnis).

Voraussetzungen im Projekt: Google Calendar API und Google Tasks API aktiviert; auf dem Zustimmungsbildschirm
(Datenzugriff) eingetragen sind die nicht vertraulichen Scopes `calendar.calendarlist.readonly` und `openid` sowie die
vertraulichen Scopes `calendar.events`, `calendar.calendars.readonly` und `tasks`. Jede Änderung an angeforderten Scopes
erfordert neue Begründungen, ein neues Video und eine Anpassung der Datenschutzerklärung (`landing/content/`,
`DATENSCHUTZ.md`).

Begründung der vertraulichen Scopes (eingereicht auf Deutsch, höchstens 1000 Zeichen; Aussagen gegen Code und
veröffentlichte Datenschutzerklärung geprüft):

```text
Inboxstride erkennt Termine und Aufgaben in den E-Mails des Nutzers und schlägt sie vor. Geschrieben wird erst, wenn der Nutzer jeden Vorschlag ausdrücklich bestätigt.
calendar.events: bestätigte Termine anlegen, bestätigte Änderungen oder Absagen ausführen, Termine im Zeitraum des Vorschlags lesen, um Dubletten zu vermeiden, und angelegte Termine zur Kontrolle erneut lesen. Gelöscht werden nur von Inboxstride angelegte Termine auf ausdrücklichen Wunsch. Den umfassenden Scope calendar fordern wir nicht an.
calendar.calendars.readonly: prüfen, ob der gewählte Zielkalender erreichbar ist.
tasks: nur, wenn der Nutzer Google Tasks wählt. Aufgabenlisten zur Auswahl der Zielliste anzeigen, diese Liste gegen Dubletten lesen, bestätigte Aufgaben anlegen. tasks.readonly erlaubt kein Anlegen; einen engeren Schreib-Scope gibt es nicht.
Die Daten dienen nur diesen Funktionen gemäß Limited Use: kein Verkauf, keine Werbung, kein KI-Training.
```

Englische Fassung für Rückfragen:

```text
Inboxstride detects appointments and to-dos in the user's e-mails and proposes them. Nothing is written until the user explicitly confirms each proposal.
calendar.events: create confirmed events, apply confirmed changes or cancellations, read events in the proposal's time range to avoid duplicates and re-read created events for verification. Deleting is limited to events Inboxstride created, on explicit request. The broader calendar scope is not requested.
calendar.calendars.readonly: check that the chosen target calendar is reachable.
tasks: requested only when the user selects Google Tasks. Show task lists to choose the target list, read that list to avoid duplicates, create confirmed tasks. tasks.readonly cannot create tasks; no narrower write scope exists.
Data is used only for these features under the Limited Use requirements: not sold, not used for advertising or AI training.
```

Video: `https://youtu.be/TuHxOVhc8bM` (YouTube, nicht gelistet, 2:10 Minuten, aufgenommen am 02.12.2026 auf `kunde`;
Ablauf im Betriebsnachweis). Titel: `Inboxstride – Google OAuth: Google Kalender und Google Tasks verbinden`. Die
Beschreibung nennt App, Client-ID, Datenschutzerklärung, alle Scopes mit Zweck und die Zeitmarken des Ablaufs.

Zusätzliche Informationen:

```text
Inboxstride ist ein Assistent für das eigene Postfach. Jeder Kunde hat eine eigene Instanz (z. B. kunde.inboxstride.de). Die Google-Anmeldung aller Instanzen läuft zentral über auth.inboxstride.de mit diesem einen OAuth-Client; weitere Projekte mit OAuth gibt es nicht.
Dieser Client fordert keinen Gmail-Zugriff an. E-Mails liest Inboxstride getrennt per IMAP mit den Zugangsdaten, die der Nutzer selbst einträgt.
Der Scope tasks wird nur angefordert, wenn der Nutzer Google Tasks als Aufgabendienst wählt; sonst nur die Kalender-Scopes.
Refresh-Tokens liegen verschlüsselt nur beim Anmeldedienst; die Instanzen erhalten kurzlebige Zugriffstoken. Der Nutzer kann die Verbindung in Inboxstride jederzeit trennen.
Das Video zeigt den vollständigen Ablauf auf einer echten Kundeninstanz. Einen Testzugang zu einer Instanz stellen wir auf Anfrage bereit.
```

Fragt Google nach einem Testzugang, wird eine Testinstanz mit `devtools/trial_instance.py` eingerichtet; Kopplung
über einen Einmalcode vom Host, keine Zugangsdaten per Mail.

## Sicherung und Wiederherstellung

Verbindliche Detailanleitung: [Dropbox-Backup](../ops/server/Dropbox-Backup.md).
Täglich 03:30 Europe/Berlin sichert der Timer `mailhelp-dropbox-backup.timer` nach
`mailhelp-dropbox:Backup/Mailhelpserver`, ausdrücklich einschließlich Zugangsdaten
und ohne zusätzliche Archivverschlüsselung auf Wunsch des Betreibers. Die aktive
Ablage enthält heute plus 13 vorangehende Berliner Kalendertage. Erst nach erfolgreichem
Upload und Prüfung werden ältere eigene Archive samt Prüfsumme gelöscht. Dropbox-
Papierkorb/Versionshistorie können darüber hinaus bestehen.
Kostenlose Testaccounts (`/opt/mailhelp-trials`) gehören ausdrücklich **nicht** in die
Sicherung. Die Landingpage-Datenschutzhinweise sagen das zu, damit der Abbau eines Testaccounts
alle Kopien sofort löscht. Den Pfad nicht in `required_paths` oder `optional_paths` aufnehmen.

Backup-Konfiguration `/etc/mailhelp-backup/config.yaml`, rclone-Zugang
`/etc/mailhelp-backup/rclone.conf`, Werkzeug `/opt/mailhelp-backup/server_backup.py`;
Private Rechte 0700/0600. Zeitplan, Unit und Konfigurationsvorlage stehen in Git.
Der Sicherungspunkt stoppt nur zuvor laufende Dienste und nimmt sie anschließend
wieder auf. Fehlgeschlagene Wiederaufnahme über Recovery-Zustand untersuchen,
nicht blind zusätzliche Container starten. Status und sichere Ereignisse liegen
unter `/var/lib/mailhelp-backup`. Kein Backup rekursiv in seine Quellen aufnehmen.

Bei Serververlust zuerst Archiv und SHA256-Datei herunterladen und Hash abgleichen.
Archivinhalt vor Extraktion prüfen; auf einem isolierten Ersatzsystem mit passenden
Pfaden, Eigentümern und Codeversion wiederherstellen. Keine zweite aktive Instanz
auf denselben Mail-/Kalenderzugängen starten. Auth-Zustand braucht den passenden
Speicherschlüssel, Konfiguration die privaten Zugangsdaten und mTLS-Zertifikate.
Fehlende Schlüssel oder defekte Archive verhindern die Freigabe. Neue Produktions-
Schreibnachweise niemals mit einem älteren Gesamtbackup überschreiben.

Vor Wiederfreigabe Lösch-/Sperrnachweise seit dem Sicherungszeitpunkt abgleichen:
gelöschte Konten nicht reaktivieren. Bei unklarer Lage Instanz deaktiviert lassen
und neu autorisieren. Google-seitig widerrufene Tokens werden durch Restore nicht
wieder gültig. Vertragsende: Daten binnen 14 Tagen löschen, soweit keine gesetzlichen
Aufbewahrungspflichten bestehen; Dropbox-Historie und zentrale Geheimnisse einbeziehen.

## Update, Prüfung und Rückkehr

Bestehen kostenlose Testaccounts, nach dem Update von Produktion, Demo und `kunde` auch
`mailhelp-trial set-image mailhelp-production:<version>` ausführen und das Ergebnis (`IMAGE_UPDATED <n>`)
im Betriebsnachweis festhalten.

Bei jedem Deployment einer neuen Mailhelp-Version auf dem Server ist verpflichtend
auch ein Update aller installierten Host-Programme und Systempakete durchzuführen:
1. Paketlisten aktualisieren und ausstehende Paket- und Sicherheitsupdates einspielen
   (`apt-get update && apt-get upgrade -y`, einschließlich `nginx`, `openssl`, `systemd`,
   `docker`, `rclone`, `python3` sowie Kernel-/Bibliothekspaketen; zurückgehaltene Kernelpakete mit
   `apt-get --with-new-pkgs upgrade -y`, vorher mit `-s` prüfen, dass nichts entfernt wird); zusätzlich aktuelle
   Container-Hilfsimages (z. B. `certbot/certbot`) auf Aktualität prüfen.
2. Nach `nginx`-Updates `nginx -t`, `systemctl status nginx` und das tatsächlich laufende
   Binary (`/proc/$(cat /run/nginx.pid)/exe`, kein `(deleted)`) prüfen.
3. `/var/run/reboot-required` prüfen: Falls ein Neustart (z. B. nach Kernel- oder
   `libc6`-Updates) erforderlich ist, diesen kontrolliert nach Abschluss der Sicherung
   einplanen/ausführen, gestoppte Container danach mit `docker start` starten und alle Container, `nginx` und HTTPS-Endpunkte verifizieren.

4. Landingpage und Unterseiten abgleichen und geänderte veröffentlichen (seit 9.0.4 Pflicht bei jedem
   Deployment, auch wenn nur Mailhelp aktualisiert wird). Auf dem Server im aktiven Release
   `cd /opt/inboxstride/current && find . -type f | sort | xargs sha256sum > /tmp/landing-live.txt`,
   die Datei holen und lokal `python -m devtools.landing_release compare landing-live.txt` ausführen.
   Meldet das Werkzeug `LANDING_VEROEFFENTLICHEN`, mit `python -m devtools.landing_release build <ordner>`
   Archiv und Manifest aus dem committeten Stand bauen, beide zusammen mit `devtools/landing_install.py`
   nach `/opt/inboxstride/uploads/` kopieren und dort `python3 landing_install.py
   inboxstride-<release>.tar.gz manifest-<release>.json` ausführen. Das Werkzeug prüft Archiv und
   Prüfsummen, sichert nginx-/systemd-Dateien unter `/opt/inboxstride/backups/pre-<zeit>`, schaltet
   `/opt/inboxstride/current` atomar um, startet den Formulardienst neu und bricht ab, wenn sich der
   Mailhelp-Container verändert hat. Danach `https://inboxstride.de/`, `/en/`, die geänderten Unterseiten
   und `http://127.0.0.1:8877/health` prüfen und das Release im Betriebsnachweis festhalten. Rückkehr:
   `current` auf das vorherige Release unter `/opt/inboxstride/releases/` zurückstellen und
   `systemctl restart inboxstride`; Interessentendaten liegen außerhalb der Releases.

Quellen und Images zunächst separat bauen. Mit `docker compose -p <Projekt>
-f <Datei> config --quiet` prüfen; Aufruf gegebenenfalls mit privater Env-Datei,
deren Werte nicht ausgeben. Danach konsistenten Sicherungspunkt und vorherige
Compose-/Image-Zuordnung festhalten. Auth, Produktion, Demo und Kundeninstanz `kunde`
(`mailhelp-kunde`) sind getrennte Projekte; Images und Konfiguration jeweils ausdrücklich auswählen.

Nach Wechsel Containerzustand, HTTPS mit richtigem Host, Anmeldeseite und lesende
Verbindungsprüfungen kontrollieren. Demo mit `Host: demo.inboxstride.de` testen,
sonst ist HTTP 421 erwartbar. Google-Pilot prüft Anmeldung und Kalenderliste,
erst eine gesonderte bestätigte Vorschlagsversion erlaubt Kalender-/Todoist-Schreiben.
Bei fehlerhafter neuer Anwendung zunächst den vorherigen Image-/Compose-Stand
verwenden; Daten nur nach gesondertem Kompatibilitätsabgleich zurückspielen.

### Besonderheit bei Rückkehr von 9.5 auf 9.4

9.5 kann in einem vorhandenen MailState `error.code: message_not_found` speichern. 9.4 kennt diesen
Enumwert nicht. Vor einem Rückwechsel die betroffenen Dienste stoppen und die JSON-MailStates in
ihren `runtime/data`-Verzeichnissen prüfen (JSON parsen und `error.code` vergleichen, keine Inhalte
ausgeben). Bei einem Treffer keinen automatischen Wechsel auf 9.4 durchführen; zunächst ein
kompatibles Reparaturimage oder eine gezielt geprüfte Rückmigration bereitstellen. Auch beschädigte
oder nicht lesbare Zustände erlauben keinen ungeprüften Rückwechsel. Der beim Deployment verwendete
Rückkehrpfad hält deshalb zuerst an und prüft diesen Wert vor der Wiederherstellung der Compose-Dateien.
Der reine Queue-Skip verwendet bereits unter 9.4 bekannte Felder und Werte.

Für 9.5.0: Produktion/Demo haben die ursprünglichen Compose-Dateien im Sicherungssatz
`upgrade-9.5.0-20261203T072938Z`; `kunde` in `kunde-upgrade-9.5.0-20261203T073049Z/compose.yaml`
und zusätzlich `/opt/mailhelp-kunde/compose.yaml.before-9.5.0`. Nach bestandenem Kompatibilitätsabgleich
die ursprünglichen Compose-Dateien zurückkopieren, `config --quiet`, danach `up -d --no-build --no-deps`
mit den jeweiligen Projekten ausführen und Version, Health und HTTPS prüfen. Das alte Image ist
`mailhelp-production:9.4.0-32182ca`. Keinen gesamten alten Datenbestand über inzwischen bearbeitete
Mails zurückspielen; das könnte bereits bestätigte Aktionen erneut ausführbar machen. Ein Rückwechsel
kann die ursprüngliche Blockade wiederherstellen und ersetzt keine Fehlerbehebung.

### Aufbewahrung der Update-Sicherungen: drei je Deployment-Ziel

**Verbindliche Vorgabe ab 29. November 2026:** Bei jedem erfolgreich geprüften Deployment
bleiben je Ziel ausschließlich die **drei neuesten vollständigen Update-Sicherungen** erhalten.
Ältere Update-Sicherungen dieses Ziels werden im selben Update-Ablauf gelöscht.
Produktion, Demo, Auth-Dienst, einzelne Kundeninstanzen und Landingpage zählen jeweils
getrennt; ein Update eines Ziels bereinigt keine Sicherungen anderer Ziele.

1. Vor dem Wechsel eine vollständige, konsistente Update-Sicherung erstellen und prüfen.
   Ziel, Erstellungszeit in UTC, bisherige Version, Compose-/Konfigurationsstand und
   benötigte Rückkehrartefakte eindeutig zuordnen. Zusammengehörige Dateien bilden einen
   Sicherungssatz; ein Archiv mit Prüfsumme zählt als eine Sicherung.
2. Neue Version bereitstellen und die oben beschriebenen Funktions- und Betriebsprüfungen
   erfolgreich abschließen. Bei einem fehlgeschlagenen oder zurückgenommenen Update
   keine Sicherungen löschen; zunächst den letzten verifizierten Zustand wiederherstellen.
3. Im zuvor festgelegten Sicherungsverzeichnis des jeweiligen Ziels die vollständigen
   Update-Sicherungssätze nach ihrem dokumentierten Erstellungszeitpunkt absteigend ordnen.
   Die drei neuesten behalten, alle älteren Sätze einschließlich ihrer zugehörigen
   Prüfsummen und ausschließlich zugehörigen Metadaten löschen. Bei weniger als vier
   Sätzen nichts löschen. Unvollständige oder nicht eindeutig zuordenbare Bestände zuerst
   untersuchen; sie dürfen keine vollständige Rückkehrsicherung aus der Dreierauswahl verdrängen.
4. Vor dem Löschen die aufgelösten absoluten Pfade gegen das konkrete Sicherungsverzeichnis
   prüfen. Keine symbolischen Verknüpfungen verfolgen und keine pauschalen Löschbefehle
   über `/opt`, laufende Runtime-Verzeichnisse, gemeinsame Imagebestände oder fremde Ziele ausführen.
   Für die Landingpage betrifft dies die Update-Sätze unter `/opt/inboxstride/backups/pre-<zeit>`.
   Für die anderen Ziele das tatsächlich verwendete Verzeichnis im Deployment-Nachweis benennen.
5. Danach die verbliebenen höchstens drei vollständigen Sätze und deren Lesbarkeit prüfen.
   Datum, Ziel, behaltene und gelöschte Satzkennungen sowie Ergebnis im Betriebsnachweis
   festhalten. Scheitert die Bereinigung, das Deployment nicht als vollständig abgeschlossen
   melden; den laufenden erfolgreich geprüften Dienst deswegen nicht zurücksetzen.

Diese Regel betrifft **Update-Sicherungen**, nicht das tägliche Dropbox-Backup mit seiner
eigenen Aufbewahrung. Aktive Releases und die für die drei Rückkehrpunkte benötigten
Release-/Image-Artefakte bleiben nutzbar. Eine separate Bereinigung alter Releases oder
Images darf diese Abhängigkeiten nicht beschädigen. Die bestehende Regel, Testaccounts
von Sicherungen auszunehmen, gilt weiterhin.

**Umsetzungsstand:** Am 02.12.2026 erstmals angewendet für Auth-Dienst (`/opt/mailhelp/backups/auth-upgrade-*`),
`kunde` (`/opt/mailhelp/backups/kunde-upgrade-*` mit den zugehörigen `/opt/mailhelp-kunde/compose.yaml.before-<version>`)
und Landingpage (`/opt/inboxstride/backups/pre-*`); Einzelheiten im Betriebsnachweis. Am selben Tag nach dem Update
auch für Produktion und Demo (`/opt/mailhelp/backups/pre-*` und `upgrade-*`, gemeinsamer Satz je Update). Eine automatische Bereinigung
durch die Deployment-Werkzeuge gibt es nicht; die Schritte werden von Hand ausgeführt.

**Releases, Images und Einzelsicherungen (seit 21.12.2026).** Neben den Update-Sicherungen bleiben nur die
laufende Version und die beiden Rückkehrpunkte als Image und Quellverzeichnis unter `/opt/mailhelp/releases/`
(dazu der Anmeldedienst in laufender und vorheriger Fassung, das Basis-Image aus dem `Dockerfile` und Certbot),
drei Landing-Releases und drei `server-docs.previous-*`. Ältere Bestände nach Freigabe des Betreibers mit
Probelauf löschen, Vorbild `stage9124/cleanup_1221.py` (Betriebsnachweis vom 21.12.2026). Den Build-Cache mit
`docker builder prune -af` leeren. Das Systemprotokoll ist mit
[`journald-mailhelp-size.example.conf`](../ops/server/journald-mailhelp-size.example.conf) auf 200 MB begrenzt.
Vor einem Update mindestens 2 GB freien Platz sicherstellen (`df -h /`).

## Fehlerdiagnose

| Symptom | Lesende Prüfung | Begrenzte Abhilfe |
| --- | --- | --- |
| HTTPS nicht erreichbar | DNS, Zertifikatablauf, `nginx -t`, `systemctl status nginx` | DNS/Webroot/Pfade korrigieren, Konfiguration prüfen, dann reload |
| HTTP 502 | `docker ps`, `docker inspect`, erwartete Loopbackports | Gestoppten richtigen Dienst starten oder fehlerhaften Upstream reparieren |
| Demo HTTP 421 | Hostheader und erlaubte Hosts | Vorgesehenen Host verwenden; keinen Produktionszugang eintragen |
| Auth-mTLS scheitert | Zertifikatlaufzeit, Name `auth-intern`, CA, Instanzregister | Passende Identität/Dateirechte wiederherstellen; interne Schnittstelle nicht veröffentlichen |
| Google abgelehnt | Sicheren Fehlercode, aktuelle Verbindung und Clientrevision prüfen | Betroffene Verbindung erneut autorisieren, keine Tokenwerte protokollieren |
| Schreibrechte fehlen | Mountpfade, UID 65532 und Modi prüfen | Nur betroffene Pfade korrigieren; kein pauschales chmod 777 |
| Speicher voll | `df -h`, `docker system df`, Backupstatus | Nach Inventur unbenötigte Images/Cache entfernen; keine aktiven Daten löschen |
| Backup überfällig | `systemctl list-timers`, Unitstatus, status.json | Dropbox/Platz/Quellen prüfen, Recovery beachten, begrenzt erneut ausführen |
| Formular defekt | `systemctl status inboxstride`, Loopback 8877 | Richtigen Releasepfad und Dateneigentümer wiederherstellen |

## Pflegepflicht

### Speicherspitzen: 1-GiB-Swap eingerichtet (04.12.2026)

[`swap.example.txt`](../ops/server/swap.example.txt) beschreibt den geprüften
Stand: 1 GiB unter `/swapfile-mailhelp`, root/0600, und genau ein zusätzlicher
Swap-Eintrag in `/etc/fstab`. Vor Änderung waren 5,3 GiB auf `/` frei, danach
4,3 GiB. Original-fstab und Prüfbeleg liegen unter
`/opt/mailhelp/backups/swap-20261204T044020Z/` (`fstab.before`, `setup.json`).
Fstab wurde vor Übernahme und danach mit `findmnt --verify` fehlerfrei geprüft;
der Hinweis auf eine reguläre Datei ist beim Swapfile erwartbar.
Nach `systemctl daemon-reload` ist die generierte Swap-Unit geladen und aktiv.
Eine Bootprobe wurde nicht durchgeführt. Der bestehende Dienst wurde nicht
neu gestartet; der Bericht wurde über gültige Sitzung, CSRF, Versionsprüfung
und Idempotenzschlüssel fortgesetzt. Nach jeder solchen Änderung RAM-/Swap-Nutzung,
Berichtsfortschritt und neue OOM-Ereignisse beobachten. Rückkehr und Voraussetzungen
zum sicheren `swapoff` stehen in der Vorlage. Dies ist ein Puffer für Speicherspitzen,
kein Nachweis einer behobenen Ursache für den hohen Anwendungsspeicherverbrauch.

### Produktionsgrenze für Tätigkeitsberichte (03.12.2026)

Auf Produktion gilt seit 03.12.2026 `activity_report.max_mails: 5000` in
`/opt/mailhelp/runtime/config.yaml` (zuvor 2000). Die separate Grenze
`max_llm_calls: 3000` galt zunächst zusätzlich. Seit der nachfolgend beschriebenen
Umstellung auf 9.5.3 gilt die proportionale Begrenzung mit Obergrenze 7500.
Geheimnisfreier Konfigurationsausschnitt:
[`production.activity-report.example.yaml`](../ops/server/production.activity-report.example.yaml).
Demo, Kundeninstanz und allgemeine Anwendungsvorgaben wurden nicht geändert.

Mailhelp 9.5.0 übernimmt diese Einstellung erst beim Dienststart. Vor Änderung die
private Konfiguration mit unveränderten Rechten sichern, nur `max_mails` ersetzen,
mit `Settings.model_validate(read_yaml(Path('/config/config.yaml')))` im
Produktionscontainer prüfen und ausschließlich `mailhelp-update-mailhelp-1`
neu starten. Ein laufender Bericht pausiert beim Neustart; nach gültiger Anmeldung
auf seiner Berichtsseite mit aktuellem Versionsstand, CSRF-Token und neuem
Idempotenzschlüssel fortsetzen. Fortschritt und HTTPS-Health danach prüfen.
Die erfolgreiche Anwendung und der konkrete Rückkehrpunkt stehen im
[Betriebsnachweis](Betrieb.md).

Rückkehr: denselben Konfigurationswert auf 2000 zurücksetzen, erneut validieren
und den Produktionscontainer neu starten. Einen dadurch pausierten Bericht nur
über die authentifizierte Berichtsaktion fortsetzen; ab 2000 gelesenen Mails
bleibt er unter der alten Grenze pausiert. Die private Sicherung niemals in
die Dokumentationskopie übernehmen.

### Proportionales KI-Budget der Produktion (9.5.3, 03.12.2026)

Produktiv steht `activity_report.max_llm_calls` auf 7500. Je Bericht gilt
`min(max_llm_calls, 7500, floor(1,5 × min(gezählte Mails, max_mails)))`.
Relevanzprüfung, Terminsuche, Reparaturen und nachgeforderte Extraktionen teilen
sich das Budget. Fortsetzen und Neustarts erhalten den verbrauchten Zähler.
Bei 3648 gezählten Mails beträgt die wirksame Grenze 5472 Aufrufe; dies wurde
im laufenden Produktionsimage bestätigt. Alte Konfigurationswerte bis 50000
bleiben lesbar, können die absolute Grenze von 7500 aber nicht erhöhen.

Reproduzierbarer Ablauf: geheimnisfreies Quellarchiv und Dateimanifest aus dem
Arbeitsstand erstellen und SHA-256 vor und nach der Übertragung vergleichen;
separates Image bauen und Konfiguration sowie Berichtsgrenze ohne Netz mit
schreibgeschütztem Runtime-Mount prüfen. Nach den automatisierten Prüfungen nur
Produktion stoppen, Compose und vollständige Runtime konsistent sichern,
`gzip -t` und Archivstruktur prüfen. Nur die zusätzliche Aufrufgrenze auf 7500
setzen, Konfiguration validieren, Image/Buildkontext der Produktions-Compose
umstellen und `up -d --no-build --no-deps mailhelp` ausführen. Anschließend
Version, HTTPS-Health, wirksames Budget und fortlaufenden Bericht prüfen und
gegebenenfalls über die gültig angemeldete Berichtsaktion fortsetzen.

Rückkehr: Produktionsdienst stoppen, Compose aus
`/opt/mailhelp/backups/production-report-budget-9.5.3-20261203T210811Z/production-compose.yaml`
wiederherstellen und die Aufrufgrenze auf den vorherigen Wert 3000 setzen;
`production-config.yaml` nur vollständig übernehmen, wenn keine späteren
Konfigurationsänderungen verloren gehen. Konfiguration prüfen und altes Image
9.5.0 starten. Berichts-/Mailzustand bleibt kompatibel und wird nicht zurückgesetzt.
Nach Neustart gegebenenfalls authentifiziert fortsetzen; die alte Grenze bleibt
wirksam. Private Sicherungen enthalten Secrets und gehören nicht in Git oder
die Dokumentationskopie.

Nach erfolgreich verifizierter Serveränderung dieses Handbuch, passende Vorlagen
und [Betriebsnachweis](Betrieb.md) aktualisieren. Danach geheimnisfreie Kopie unter
`/opt/mailhelp/server-docs` samt Manifest synchronisieren und Backupaufnahme prüfen.
Abgebrochene Versuche als solche dokumentieren; lokale Änderungen sind ohne Commit
noch keine Git-Sicherung. Konkrete Geheimwerte gehören ausschließlich in private
Konfiguration und die ausdrücklich dafür vorgesehene Sicherung.
