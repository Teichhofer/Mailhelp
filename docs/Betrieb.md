# Betrieb und Update

Geprüft für Mailhelp 11.0.7 und Anmeldedienst 9.10.10 am 30.12.2026.

## Version 11.0.7 mit Anhangstext in der Relevanz am 30.12.2026

Produktion, Demo und `kunde` laufen seit etwa 06:34 UTC auf `mailhelp-production:11.0.7`.
Quellstand `c0790e2e`, Image und Paketprüfsummen im [Releasebericht](Release-11.0.md).
Auth bleibt auf `inboxstride-auth:9.10.10-2649cab`, die Landingpage auf `20261219T165512Z-d1ae72c`
(mit `python -m devtools.landing_release compare` abgeglichen).

1. Unter `/opt/mailhelp/uploads/stage1107` prüfte `build_remote.py` das Git-Archiv gegen `../candidate-1107.json`, baute
   das Image und las die Konfiguration ohne Netz. Kopien von 9.739, 3 und 6 JSON-Dateien waren lesbar.
   `fingerprint_probe.py` zeigte für 11.0.5 und 11.0.7 denselben Fingerabdruck (`5634d219…`).
2. `backup_remote.py` sicherte bei kurz gestoppten Diensten die Daten und Compose-Dateien aller vier Container.
   `apt-get upgrade -y` aktualisierte sechs Pakete (`/opt/mailhelp/uploads/apt-1107.log`): `cryptsetup`,
   `cryptsetup-bin` und `libcryptsetup12` auf `2:2.8.4-1ubuntu4.1`, `libsqlite3-0` auf `3.46.1-9ubuntu0.7`, `rsyslog`
   auf `8.2512.0-1ubuntu4.6`, `sudo` auf `1.9.17p2-1ubuntu3.4`. Kernel `7.0.0-56-generic`, keine Neustartanforderung,
   nginx läuft mit `/usr/sbin/nginx`.
3. `rollout_remote.py` stellte die drei Mailhelp-Dienste um. Konfiguration und Promptdateien blieben unverändert. Zehn
   HTTPS-Prüfungen und in Produktion alle fünf Selbsttests bestanden, kein Container startete neu. Bis 06:37 UTC keine
   Warnung und kein Fehler in den Protokollen von Produktion und `kunde`. Nachweis in
   `/opt/mailhelp/uploads/deployment-1107-result.json`.
4. Unter `/opt/mailhelp/backups` blieben für `upgrade-`, `kunde-upgrade-` und `auth-upgrade-` jeweils
   `11.0.7-20261230T063239Z`, `11.0.5-20261228T155043Z` und `11.0.3-20261228T063409Z`. `verify.py` bestätigte
   Lesbarkeit und SHA-256 dieser 15 Archive, danach entfernte `retention_remote.py` jeweils
   `11.0.1-20261226T131057Z`. 8,5 GB frei.
5. Zur Rückkehr auf 11.0.5 neue Daten sichern, die Compose-Dateien aus dem Satz `11.0.7-20261230T063239Z` verwenden und
   mit dem Image 11.0.5 starten. Speicherformat, Fingerabdruck und Promptdateien sind gleich. Danach HTTPS, Selbsttests
   und Warteschlangen prüfen.

## Version 11.0.5 mit kürzerer Statusseite am 28.12.2026

Produktion, Demo und `kunde` laufen seit etwa 15:51 UTC auf `mailhelp-production:11.0.5`.
Quellstand `ff66c03e`, Image und Paketprüfsummen im [Releasebericht](Release-11.0.md).
Auth bleibt auf `inboxstride-auth:9.10.10-2649cab`, die Landingpage auf `20261219T165512Z-d1ae72c`
(mit `python -m devtools.landing_release compare` abgeglichen).

1. Unter `/opt/mailhelp/uploads/stage1105` prüfte `build_remote.py` das Git-Archiv gegen `../candidate-1105.json`, baute
   das Image und las die Konfiguration ohne Netz. Kopien von 9.605, 3 und 6 JSON-Dateien waren lesbar.
   `fingerprint_probe.py` zeigte für 11.0.3 und 11.0.5 denselben Fingerabdruck (`5634d219…`).
2. `backup_remote.py` sicherte bei kurz gestoppten Diensten die Daten und Compose-Dateien aller vier Container.
   `apt-get update` und `apt-get upgrade -y` fanden kein offenes Paket (`/opt/mailhelp/uploads/apt-1105.log`).
   Kernel `7.0.0-56-generic`, keine Neustartanforderung, nginx läuft mit `/usr/sbin/nginx`.
3. `rollout_remote.py` stellte die drei Mailhelp-Dienste um. Konfiguration und Promptdateien blieben unverändert. Zehn
   HTTPS-Prüfungen und in Produktion alle fünf Selbsttests bestanden, kein Container startete neu. Bis 15:55 UTC keine
   Warnung und kein Fehler in den Protokollen von Produktion und `kunde`. Nachweis in
   `/opt/mailhelp/uploads/deployment-1105-result.json`.
4. Unter `/opt/mailhelp/backups` blieben für `upgrade-`, `kunde-upgrade-` und `auth-upgrade-` jeweils
   `11.0.5-20261228T155043Z`, `11.0.3-20261228T063409Z` und `11.0.1-20261226T131057Z`. `verify.py` bestätigte
   Lesbarkeit und SHA-256 dieser 15 Archive, danach entfernte `retention_remote.py` jeweils
   `10.0.0-20261221T065120Z`. 9,0 GB frei.
5. Zur Rückkehr auf 11.0.3 neue Daten sichern, die Compose-Dateien aus dem Satz `11.0.5-20261228T155043Z` verwenden und
   mit dem Image 11.0.3 starten. Speicherformat, Fingerabdruck und Promptdateien sind gleich. Danach HTTPS, Selbsttests
   und Warteschlangen prüfen.

## Version 11.0.3 mit neuen KI-Modellen am 28.12.2026

Produktion, Demo und `kunde` laufen seit etwa 06:37 UTC auf `mailhelp-production:11.0.3`.
Quellstand `d56c6037`, Image und Paketprüfsummen im [Releasebericht](Release-11.0.md).
Auth bleibt auf `inboxstride-auth:9.10.10-2649cab`, die Landingpage auf `20261219T165512Z-d1ae72c`
(mit `python -m devtools.landing_release compare` abgeglichen).

1. Unter `/opt/mailhelp/uploads/stage1103` prüfte `build_remote.py` das Git-Archiv gegen `../candidate-1103.json`, baute
   das Image und las die Konfiguration ohne Netz mit alten und neuen Promptdateien. Kopien von 9.524, 3 und 6
   JSON-Dateien waren lesbar.
2. `backup_remote.py` sicherte bei kurz gestoppten Diensten die Daten und Compose-Dateien aller vier Container.
   `apt-get update` und `apt-get upgrade -y` fanden kein offenes Paket (`/opt/mailhelp/uploads/apt-1103.log`).
   Kernel `7.0.0-56-generic`, keine Neustartanforderung, nginx läuft mit `/usr/sbin/nginx`.
3. Die neuen Modelle ändern den Fingerabdruck der Auswertung. Offene Mails würden deshalb zurückgehalten. Das
   Rolloutskript prüfte vor dem Wechsel, dass keine Mail in Arbeit war.
4. **Fehlgeschlagener erster Versuch:** `rollout_remote.py` brach nach dem Stopp der Produktion ab, weil seine Suche auch
   Dateien erfasste, die keine Mails sind. Die Produktion stand etwa eine Minute und wurde unverändert mit 11.0.1 wieder
   gestartet. Danach las das Skript nur noch Maildateien und startete den Dienst bei einem Abbruch selbst.
5. Der zweite Versuch gelang. In `/opt/mailhelp/runtime` ersetzte er `prompts.yaml` und `decisions_prompts.yaml` durch
   die Vorlagen aus `d56c6037`. Die Vorgänger liegen als `prompts.yaml.before-11.0.3` und
   `decisions_prompts.yaml.before-11.0.3` daneben. Demo und `kunde` nutzen die Vorlagen des Images.
6. Zehn HTTPS-Prüfungen und in Produktion alle fünf Selbsttests bestanden, kein Container startete neu. Nachweis in
   `/opt/mailhelp/uploads/deployment-1103-result.json`. Bis 06:41 UTC keine Warnung und kein Fehler in den Protokollen
   von Produktion und `kunde`. Eine neue Mail war bis dahin nicht eingegangen, die neuen Modelle waren auf dem Server
   also noch nicht im Einsatz.
7. Unter `/opt/mailhelp/backups` blieben für `upgrade-`, `kunde-upgrade-` und `auth-upgrade-` jeweils
   `11.0.3-20261228T063409Z`, `11.0.1-20261226T131057Z` und `10.0.0-20261221T065120Z`. `verify.py` bestätigte
   Lesbarkeit und SHA-256 dieser 15 Archive, danach entfernte `retention_remote.py` jeweils
   `9.12.4-20261220T093628Z`. 9,2 GB frei.
8. Zur Rückkehr auf 11.0.1 die Verarbeitung stoppen, wenn keine Mail in Arbeit ist, und neue Daten sichern. Beide
   Dateien `*.before-11.0.3` zurückkopieren (Eigentümer 65532, 0600), weil 11.0.1 die neue `prompts.yaml` beim Start
   ablehnt. Compose-Dateien aus dem Satz `11.0.3-20261228T063409Z` verwenden, mit dem Image 11.0.1 starten und HTTPS,
   Selbsttests und Warteschlangen prüfen.

## Version 11.0.1 mit Kernelwechsel am 26.12.2026

Produktion, Demo und `kunde` laufen seit etwa 13:18 UTC auf `mailhelp-production:11.0.1`.
Quellstand `528d9793`, Image und Paketprüfsummen im [Releasebericht](Release-11.0.md).
Auth bleibt auf `inboxstride-auth:9.10.10-2649cab`. Die Prüfung der Landingpage mit
`python -m devtools.landing_release compare` bestätigte den unveränderten Stand `20261219T165512Z-d1ae72c`.

1. 11.0.0 wurde gebaut und geprüft, aber nicht ausgeliefert: Die Leseprobe `fingerprint_probe.py` zeigte
   einen anderen Fingerabdruck der Auswertung als 10.0.0. Mit 11.0.1 stimmen beide überein
   (`acb06947…`). Image, Releaseverzeichnis und Archiv von 11.0.0 sind wieder entfernt.
2. Vor dem Bau waren 11 GB frei. Unter `/opt/mailhelp/uploads/stage1101` prüfte `build_remote.py` das Git-Archiv gegen
   `../candidate-1101.json`, baute das Image und las die Konfiguration ohne Netz. `probe_copies.py` las Kopien
   von 9.385, 3 und 6 JSON-Dateien und bestand die synthetischen Funktionstests. Alle 3.851 Mails gehören
   zu einer eingerichteten Quelle, was die Rechteprüfung ab 10.11.3 voraussetzt.
3. `backup_remote.py` sicherte bei gestoppten Diensten die Daten und Compose-Dateien der vier Container mit
   getrennten Auth-Geheimnissen. `host_update_remote.py` prüfte die Prüfsummen und führte `apt-get update` und
   `apt-get upgrade -y` aus. Der zurückgehaltene Kernel kam mit `apt-get --with-new-pkgs upgrade -y` dazu, kein
   Paket wurde entfernt. Protokoll: `/opt/mailhelp/uploads/apt-1101.log`.
4. `/var/run/reboot-required` nannte `libc6`. Die vier Container wurden mit 90 Sekunden Frist gestoppt, der Host neu
   gestartet und die Container danach mit `docker start` gestartet, weil manuell gestoppte Container mit
   `unless-stopped` nicht von selbst anlaufen. Danach Kernel `7.0.0-56-generic`, Swap, nginx, Docker, Firewall
   und Backup-Timer aktiv, keine Neustartanforderung, kein offenes Paket, HTTPS auf allen fünf Adressen in Ordnung.
5. `rollout_remote.py` prüfte die Compose-Dateien und startete die drei Mailhelp-Dienste mit
   `up -d --no-build --no-deps`. Zehn HTTPS-Prüfungen, Einladung und geschützter PDF-Zugang bestanden. Nach 150
   Sekunden keine Neustarts oder Speicherabbrüche, in Produktion bestanden alle fünf Selbsttests. nginx 1.28.3,
   laufende Binärdatei `/usr/sbin/nginx`. Seit dem Wechsel keine Warnung und kein Fehler in den Protokollen.
   Nachweis in `/opt/mailhelp/uploads/deployment-1101-result.json`.
6. Unter `/opt/mailhelp/backups` blieben für `upgrade-` (Produktion und Demo), `kunde-upgrade-` und
   `auth-upgrade-` jeweils `11.0.1-20261226T131057Z`, `10.0.0-20261221T065120Z` und `9.12.4-20261220T093628Z`.
   `verify.py` bestätigte Lesbarkeit und SHA-256 dieser 15 Archive, danach entfernte `retention_remote.py` jeweils
   `9.11.7-20261219T165059Z`. 9,3 GB frei.
7. Zur Rückkehr Verarbeitung stoppen und neue Daten sichern. Den Satz `11.0.1-20261226T131057Z` anhand von
   `deployment.json` prüfen und getrennt mit 10.0.0 testen. Entscheidungen, Schreibresultate und Berechtigungen
   abgleichen; 10.0.0 kann neuere Felder in Mail-, Vorschlags- und Messdaten ablehnen. Erst dann gesicherte
   Compose-Dateien und abgeglichenen Zustand verwenden, mit dem alten Image starten und HTTPS, Selbsttests und
   Warteschlangen prüfen. Bei Kernelproblemen über die Serverkonsole `7.0.0-48-generic` im Startmenü wählen.

## Version 10.0.0 am 21.12.2026

Produktion, Demo und `kunde` laufen seit etwa 06:53 UTC auf `mailhelp-production:10.0.0`.
Quellstand `7d5c3b84`, Image und Paketprüfsummen im [Releasebericht](Release-10.0.md).
Auth bleibt auf `inboxstride-auth:9.10.10-2649cab`. Die Prüfung der Landingpage mit
`python -m devtools.landing_release compare` bestätigte den unveränderten Stand `20261219T165512Z-d1ae72c`.

1. Unter `/opt/mailhelp/uploads/stage1000` mit `build_remote.py` das Git-Archiv gegen
   `../candidate-1000.json` prüfen, Image bauen und ohne Netz die Konfiguration lesend prüfen.
   Der erste Durchlauf von `probe_copies.py` hielt vor dem Wechsel an, da die Demo ein eigenes
   Datenverzeichnis hat. Nach Einbeziehung von `demo` bestanden die isolierten Prüfungen
   von 8.942, 3 und 6 JSON-Dateien sowie die synthetischen Funktionstests.
2. `backup_remote.py` sicherte bei gestoppten Diensten die Daten und Compose-Dateien der
   vier Container mit getrennten Auth-Geheimnissen. Nach Wiederanlauf prüfte
   `host_update_remote.py` die Prüfsummen und führte `apt-get update` und `apt-get upgrade -y` aus.
   Keine Pakete offen, nginx 1.28.3 aktiv, `nginx -t` bestanden, laufende Binärdatei
   `/usr/sbin/nginx`, Certbot v5.10.0 aktuell, Kernel 7.0.0-48-generic, kein Neustart erforderlich.
3. `rollout_remote.py` prüfte die Compose-Dateien und startete die drei Mailhelp-Dienste mit
   `up -d --no-build --no-deps`. Zehn HTTPS-Prüfungen mit HTTP 200, Einladung und geschützter
   PDF-Zugang geprüft. Nach 150 Sekunden keine Neustarts oder Speicherabbrüche. In Produktion
   bestanden alle fünf Selbsttests. Die Trial-Aktualisierung meldete null geänderte Instanzen.
   Nachweis in `/opt/mailhelp/uploads/deployment-1000-result.json`.
4. Unter `/opt/mailhelp/backups` blieben für `upgrade-` (Produktion und Demo), `kunde-upgrade-`
   und `auth-upgrade-` jeweils `10.0.0-20261221T065120Z`, `9.12.4-20261220T093628Z` und
   `9.11.7-20261219T165059Z`. Nach erfolgreicher Abnahme entfernte `retention_remote.py` jeweils
   `9.10.10-20261219T060040Z`. `verify.py` bestätigte vor und nach der Bereinigung Lesbarkeit
   und SHA-256 aller 15 verbleibenden Archive.
5. Zur Rückkehr Verarbeitung stoppen und neue Daten sichern. Den Satz `10.0.0-20261221T065120Z`
   anhand von `deployment.json` prüfen und getrennt mit 9.12.4 testen. Neuere Entscheidungen,
   Schreibresultate und Berechtigungen abgleichen, insbesondere ab 9.13 geänderte Felder prüfen.
   Erst dann gesicherte Compose-Dateien und abgeglichenen Zustand verwenden, Compose prüfen,
   mit dem alten Image starten und HTTPS, Selbsttests und Warteschlangen erneut prüfen.

## Serverbereinigung: alte Images, Releases und Einzelsicherungen (21.12.2026)

Auf Freigabe des Betreibers vom 21.12.2026 im Chat; vorher 1,9 GB frei (90 %), danach 10 GB frei (46 %).
`stage9124/cleanup_1221.py` lief zuerst als Probelauf (Liste aller Pfade und Images), dann mit `--apply`.
Es prüft vor dem Löschen, dass keine laufende Version, kein Rückkehrpunkt, keine Laufzeitdaten, keine aktuelle
Doku-Kopie und keine Update-Sicherung (`upgrade-`, `kunde-upgrade-`, `auth-upgrade-`) betroffen ist, und dass alle
laufenden Container ein behaltenes Image nutzen. Ergebnis in `/opt/mailhelp/uploads/cleanup-20261221.json`.

- Entfernt: 192 Pfade (1,43 GB). Darunter alle Mailhelp-Releaseverzeichnisse außer 9.12.4, 9.11.7 und 9.10.10
  (6.2 bis 9.9.9 sowie die entpackten Kandidaten und alte Archive) und alle Landing-Releases außer dem aktiven
  `20261219T165512Z-d1ae72c` und den Vorgängern `20261202T082959Z-42162fe` und `20261129T193535Z-988f55b`.
  Außerdem Landing-Sicherungen außer den drei neuesten `pre-*` und Quellarchive über 1 MB in `uploads` außer
  9.12.4, 9.11.7 und `server-docs-5a6e9948.tar`. Ferner die Einzelsicherungen
  `production-report-budget-9.5.3-20261203T210811Z` (194 MB), `auth-orphan-disconnect-…`, `hosted-auth-…`,
  `kunde-ap6-…`, `mailhelp-trial.before-9.3.1`, `profile-repair-…`, `swap-…`, `topics-pre-schule-….yaml`, alle
  `backups/server-docs-before-*`, die Doku-Vorstände `server-docs.previous-*` außer den drei neuesten und
  `/opt/mailhelp-previous.KjThmV` vom 13.11.
- Entfernt: 33 Images (Mailhelp 9.2.1 bis 9.9.9, Anmeldedienst 9.2.3, 9.3.1 und 9.3.8, `mailhelp-mailhelp:latest`
  samt dem seit fünf Wochen gestoppten Container `mailhelp-mailhelp-1`, `python:3.12-slim`) und der gesamte
  Build-Cache (2,6 GB). Das Volume `mailhelp_mailhelp-config` dieses alten Containers blieb erhalten.
- Behalten: `mailhelp-production` 9.12.4, 9.11.7 und 9.10.10 (je mit Kandidaten-Tag), `inboxstride-auth`
  9.10.10-2649cab und 9.9.9-0d0bf0e, `python:3.12.16-slim` (Basis der Dockerfiles), Certbot v5.10.0, die drei
  Update-Sicherungen je Ziel, alle Laufzeitdaten und die lokale Ablage des Dropbox-Backups.
- Systemprotokoll: neu `/etc/systemd/journald.conf.d/mailhelp-size.conf` mit `SystemMaxUse=200M`
  (Vorlage `ops/server/journald-mailhelp-size.example.conf`); nach `systemctl restart systemd-journald`
  164 MB statt 843 MB.

Prüfungen danach: alle vier Container unverändert auf 9.12.4 bzw. 9.10.10 und gesund, Health-Seiten von
Produktion, Demo, `kunde` und Anmeldedienst sowie `/` und `/en/` der Landingpage lieferten 200,
`docker compose … config --quiet` der Produktion bestand, Buildpfad `/opt/mailhelp/releases/9.12.4` vorhanden.
Weil `/opt/mailhelp/releases` als optionaler Pfad im täglichen Dropbox-Backup liegt, wird dieses kleiner.

Rückkehr: Gelöschte Daten sind nicht wiederherstellbar außer aus älteren Dropbox-Ständen (14 Tage). Für die
Rückkehrpunkte 9.11.7 und 9.10.10 sind Image, Quellverzeichnis und Update-Sicherungen vorhanden. Ältere Versionen
lassen sich nur aus Git neu bauen. Die Begrenzung des Protokolls endet, wenn man `mailhelp-size.conf` entfernt
und `systemd-journald` neu startet.

## Version 9.12.4 mit neuen Produktionsprompts und Host-Update (20.12.2026)

Auf Freigabe des Betreibers vom 20.12.2026 im Chat (Push, Auslieferung auf alle drei Instanzen und Ersetzen der
veralteten Produktions-`prompts.yaml`) laufen seit 20.12. etwa 09:36 UTC Produktion, Demo und `kunde` auf
`mailhelp-production:9.12.4` (Image-ID
`sha256:7e98752fc7a444c3943eec882c07497b6301d6d54f3b8a8c5a952e2185d0f3d7`) aus Commit `da6ad3cf` auf
`origin/main`; die Commits 9.12.0 bis 9.12.4 waren vorher gepusht. Der Anmeldedienst blieb auf
`inboxstride-auth:9.10.10-2649cab`, weil sich `ops/auth` und `src/inboxstride_auth` seit `2649cabb` nicht
geändert haben.

1. Lokal bestanden 8.025 Python-Tests und die Lasttests bei 100 % Zeilen- und Branch-Abdeckung sowie
   1.144 Browsertests (Einzelheiten und der knappe Latenz-Lasttest im [Releasebericht 9.12](Release-9.12.md)).
   Das Quellarchiv aus `git -c core.autocrlf=false archive da6ad3cf` mit den Pfaden von 9.11.7 enthielt
   1.227 Dateien, SHA-256 `445d8d06ee2a0c80d154a7bcf6ae7744dd6b3026c32dbff816e58d851d5fb119`
   (`/opt/mailhelp/uploads/candidate-9124.json`). `stage9124/build_remote.py` prüfte Archiv und Dateien und
   baute mit `docker build --pull` den Kandidaten `mailhelp-production:9.12.4-candidate-445d8d06ee2a`; ohne
   Netzwerk bestanden Version und Hilfeindex beider Sprachen, `--check` mit schreibgeschützter
   Produktionskonfiguration sowie die Prüfung der Paketvorlagen und Empfängerzeilen. Neu prüfte
   `check_new_prompts.py` den Import der 9.12-Funktionen (Teilschritte, Erinnerungsplan, Seite
   `/teilschritte`) und `--check` gegen eine temporäre Kopie der Produktionskonfiguration (nur YAML-Dateien,
   `.env` und `hosted-auth`, Rechte 0700, danach gelöscht) mit der neuen `prompts.yaml`: gültig. Die
   Rauchtests von 9.11.7 bestanden. `states_probe.py` las Kopien aller Bestände; alle sechs geprüften
   Bereiche bestanden, die Kopien wurden danach gelöscht.
2. `backup_remote.py` sicherte bei gestoppten Containern die Archive unter `/opt/mailhelp/backups/` mit
   den Präfixen `upgrade-`, `kunde-upgrade-` und `auth-upgrade-` und der Endung `9.12.4-20261220T093628Z`
   (Hashes in `/opt/mailhelp/uploads/backup-9124.json`) und startete die Dienste wieder. Das Produktionsarchiv
   enthält auch die bisherige `prompts.yaml`.
3. `host_update_remote.py` führte `apt-get update` und `apt-get upgrade -y` aus: 0 Pakete aktualisiert,
   keine ausstehend. `nginx -t` bestand, Binary `/usr/sbin/nginx` (1.28.3), Certbot v5.10.0 aktuell, Kernel
   7.0.0-48-generic, kein `/var/run/reboot-required`.
4. `/opt/mailhelp/runtime/prompts.yaml` ersetzt: Die bisherige Datei (SHA-256
   `a169097f39c12535fea89537157b3b529c1d370b4c0cee1bb2138e57d3476cbd`, inhaltlich gleich Repository-Stand
   `8e512ec2` vom November, nur CRLF; keine eigenen Anpassungen) liegt als `prompts.yaml.before-9.12.4` daneben.
   Neu ist der Stand `da6ad3cf` (SHA-256 `22732bde8f14d640b04ba4e6691c6608f782b2076ba3cba2220bbe153605a80c`),
   Eigentümer 65532:65532, Rechte 0600. Damit wirken die in 9.11.7 freigegebenen Vorlagen (persönliche
   KI-Anweisungen, Archivfragen, Empfängerabgleich) jetzt auch in der Produktion. Die geänderte Konfiguration
   ändert den Konfigurationsfingerabdruck; bereits abgeschlossene Mails werden nicht neu ausgewertet.
   `runtime/decisions_prompts.yaml` blieb unverändert (Repository-Stand `d5e74d6c` vom 11.10.2026).
5. `rollout_remote.py` kopierte die Quelle nach `/opt/mailhelp/releases/9.12.4`, markierte
   `mailhelp-production:9.12.4`, ersetzte in den drei Compose-Dateien das Image (Produktion auch den
   Buildpfad), prüfte je Projekt `config --quiet` und wechselte mit `up -d --no-build --no-deps`. Alle zehn
   HTTPS-Prüfungen lieferten 200, die Einladungsseiten von `kunde` waren korrekt. Nach 150 Sekunden: alle
   Container 9.12.4, kein Neustart, keine Fehler im Protokoll; der Selbsttest der Produktion bestand alle fünf
   Prüfungen. `mailhelp-trial set-image` meldete IMAGE_UPDATED 0.

`python -m devtools.landing_release compare` gegen die Prüfsummen von `/opt/inboxstride/current`
(`20261219T165512Z-d1ae72c`) meldete LANDING_AKTUELL; keine Installation nötig. `retention_remote.py` behielt je
Ziel die Sätze 9.12.4, 9.11.7 und 9.10.10 und entfernte die drei Sätze zu 9.9.9; danach 1,4 GB frei (93 %).
Prüfprotokolle in `/opt/mailhelp/uploads/stage9124/`. Der Speicherplatz ist knapp: Vor dem nächsten Update
alte Images und den Build-Cache nach Rücksprache bereinigen.

Rückkehr: zuerst den aktuellen Stand sichern und offene Schreibvorgänge abgleichen. Aus den Sätzen
`upgrade-9.12.4-20261220T093628Z` und `kunde-upgrade-9.12.4-20261220T093628Z` die Compose-Dateien
wiederherstellen, je Projekt `config --quiet` prüfen und mit `up -d --no-build --no-deps` auf das
vorhandene Image 9.11.7 wechseln; der Anmeldedienst bleibt. Achtung: 9.12 speichert an Vorschlägen die neuen
Felder `reminder`, `subtasks` und `subtask_results`. 9.11.7 lehnt unbekannte Felder ab und könnte solche
Vorschläge nicht lesen; vorher prüfen, ob gespeicherte Vorschläge diese Felder enthalten, und sie abschließen
oder die Rückkehr mit der Zustandssicherung vom Stand vor dem Update verbinden. Die bisherige `prompts.yaml`
bei Bedarf aus `prompts.yaml.before-9.12.4` zurückkopieren (Eigentümer 65532, 0600). HTTPS-Prüfungen wiederholen.

## Version 9.11.7 mit Host-Update und Landingpage (19.12.2026)

Auf Freigabe des Betreibers vom 19.12.2026 im Chat (Promptvorlagen, Push und Auslieferung) liefen am
19.12. um 16:52 UTC Produktion, Demo und `kunde` auf `mailhelp-production:9.11.7` (Image-ID
`sha256:28ed1d5f96d135bfab54a262bab4770d2805f620af0c403e19eea3b975e10c82`) aus Commit `d1ae72ca` auf
`origin/main`; alle Commits der Reihe 9.11 (9.11.0 bis 9.11.7) waren vorher gepusht. Der Anmeldedienst blieb
auf `inboxstride-auth:9.10.10-2649cab`, weil sich `ops/auth` seit `2649cabb` nicht geändert hat.

1. Lokal bestanden 7.912 Python-Tests und fünf Lasttests bei 100 % Zeilen- und Branch-Abdeckung sowie
   1.141 Browsertests (Einzelheiten im [Releasebericht 9.11](Release-9.11.md)). Das Quellarchiv aus
   `git -c core.autocrlf=false archive d1ae72ca` mit den Pfaden von 9.10.10 enthielt 1.221 Dateien,
   SHA-256 `91df69a74ee070750fe1a31b9d3656b233f1fed7f14d305816635ccda570dd85`
   (`/opt/mailhelp/uploads/candidate-9117.json`). `stage9117/build_remote.py` prüfte Archiv und Dateien und
   baute mit `docker build --pull` den Kandidaten `mailhelp-production:9.11.7-candidate-91df69a74ee0`; ohne
   Netzwerk bestanden Version und Hilfeindex beider Sprachen, `--check` mit schreibgeschützter
   Produktionskonfiguration und neu eine Prüfung der Paketvorlagen und Empfängerzeilen (Paketvorlagen mit `archive_question` und
   fünf Schritten mit `user_instructions`, `prepare` liefert `to` und `cc`). Die Rauchtests von 9.10.10
   bestanden. `states_probe.py` las Kopien aller Bestände: Produktion 8.876 Dateien, Demo 3, `kunde` 6,
   alle lesbar.
2. `backup_remote.py` sicherte bei gestoppten Containern die Archive unter `/opt/mailhelp/backups/` mit
   den Präfixen `upgrade-`, `kunde-upgrade-` und `auth-upgrade-` und der Endung `9.11.7-20261219T165059Z`
   (Hashes in `/opt/mailhelp/uploads/backup-9117.json`) und startete die Dienste wieder.
3. `host_update_remote.py` prüfte die Hashes und führte `apt-get update` und `apt-get upgrade -y` aus:
   keine Pakete ausstehend, keine Holds. `nginx -t` bestand, Binary `/usr/sbin/nginx` (1.28.3),
   Certbot v5.10.0 aktuell, Kernel 7.0.0-48-generic, kein `/var/run/reboot-required`.
4. `rollout_remote.py` kopierte die Quelle nach `/opt/mailhelp/releases/9.11.7`, markierte
   `mailhelp-production:9.11.7`, ersetzte in den drei Compose-Dateien das Image (Produktion auch den
   Buildpfad), prüfte je Projekt `config --quiet` und wechselte mit `up -d --no-build --no-deps`. Alle zehn
   HTTPS-Prüfungen lieferten 200. Nach 150 Sekunden: alle Container 9.11.7, kein Neustart, keine Fehler im
   Protokoll; der Selbsttest der Produktion bestand alle fünf Prüfungen. `mailhelp-trial set-image` meldete
   IMAGE_UPDATED 0.

`python -m devtools.landing_release compare` meldete für die Datenschutzseiten (Deutsch und Englisch,
Empfängerangaben bei der KI-Übermittlung) LANDING_VEROEFFENTLICHEN. Das Release `20261219T165512Z-d1ae72c`
wurde mit `landing_install.py` installiert (Mailhelp-Container unverändert, Formulardienst aktiv); `/`,
`/en/`, `/datenschutz/`, `/en/privacy/` und der Formulardienst lieferten 200, beide Datenschutzseiten zeigen
den neuen Text. `retention_remote.py` behielt je Ziel die Sätze 9.11.7, 9.10.10 und 9.9.9 und entfernte die
drei Sätze zu 9.8.13; danach 2,4 GB frei (88 %). Prüfprotokolle in `/opt/mailhelp/uploads/stage9117/`.

Hinweis: Die Produktion liest weiterhin ihre eigene `runtime/prompts.yaml` (unveränderter Repository-Stand
`8e512ec2` vom November) und `runtime/decisions_prompts.yaml`. Die in 9.11.7 freigegebenen Vorlagen
(persönliche KI-Anweisungen, Archivfragen, Empfängerabgleich) wirken deshalb nur auf `kunde` und der Demo;
die Produktion erhält sie erst nach bewusstem Ersetzen dieser Dateien. Die An- und Cc-Zeile geht mit dem
Image auf allen Instanzen an die KI.

Rückkehr: zuerst den aktuellen Stand sichern und offene Schreibvorgänge abgleichen. Aus den Sätzen
`upgrade-9.11.7-20261219T165059Z` und `kunde-upgrade-9.11.7-20261219T165059Z` die Compose-Dateien
wiederherstellen, je Projekt `config --quiet` prüfen und mit `up -d --no-build --no-deps` auf das
vorhandene Image 9.10.10 wechseln; der Anmeldedienst bleibt. 9.11 legt neue Zustandsdateien an
(`ai-instructions-*`, `learned-sender-rules`, `archive-question-sources`), die 9.10.10 ungenutzt liegen lässt;
Mails mit gespeicherten Anweisungsfassungen (`instructions`) vorher abschließen lassen. Landingpage:
`/opt/inboxstride/current` auf `20261202T082959Z-42162fe` zurückstellen und `systemctl restart inboxstride`.
HTTPS-Prüfungen wiederholen.

## Version 9.10.10 mit Anmeldedienst und Host-Update (19.12.2026)

Am 19.12. um 06:03 UTC liefen Produktion, Demo und `kunde` auf `mailhelp-production:9.10.10`
(Image-ID `sha256:9b69f7660fc15cbb9c5a9ec61fe537dd7817307442cd7d4771ba57c2151788b7`) aus Commit
`2649cabb` auf `origin/main`, alle Commits der Reihe 9.10 vorher gepusht. Der Anmeldedienst wechselte von
`inboxstride-auth:9.9.9-0d0bf0e` auf `inboxstride-auth:9.10.10-2649cab`
(`sha256:ee036b4c01e9fe608676f400a942f243c3e1800e0663e495600eb4f8429ebf25`); das Zustandsformat blieb gleich.

1. Lokal bestanden 7.776 Python-Tests und fünf Lasttests bei 100 % Zeilen- und Branch-Abdeckung sowie
   1.129 Browsertests (Einzelheiten im [Releasebericht 9.10](Release-9.10.md)). Das Quellarchiv aus
   `git -c core.autocrlf=false archive 2649cabb` mit den Pfaden von 9.9.9 enthielt 1.188 Dateien,
   SHA-256 `736cdfc53c12f99a945d618c4cf8af41bf94c68d88141fe1433990e34d45b71a`
   (`/opt/mailhelp/uploads/candidate-91010.json`). `stage91010/build_remote.py` prüfte Archiv und Dateien,
   baute mit `docker build --pull` den Kandidaten `mailhelp-production:9.10.10-candidate-736cdfc53c12` und
   aus demselben Verzeichnis mit `ops/auth/Dockerfile` das Auth-Image. Ohne Netzwerk bestanden Version
   und Hilfeindex beider Sprachen, `--check` mit schreibgeschützter Produktionskonfiguration und die
   Rauchtests von 9.9.9 (Einladung, PDF, OpenRouter-Schema, Problemhinweise, Stillstandserkennung,
   Selbsttest-Hinweis). `states_probe.py` las alle Bestände schreibgeschützt: Produktion 8.842 Dateien,
   Demo 3, `kunde` 6, alle lesbar.
2. `backup_remote.py` sicherte bei gestoppten Containern die Archive unter `/opt/mailhelp/backups/` mit
   den Präfixen `upgrade-`, `kunde-upgrade-` und `auth-upgrade-` und der Endung `9.10.10-20261219T060040Z`
   (Hashes in `/opt/mailhelp/uploads/backup-91010.json`) und startete die Dienste wieder.
3. `host_update_remote.py` prüfte die Hashes und führte `apt-get update` und `apt-get upgrade -y` aus:
   sieben Pakete aktualisiert (`curl`, `libcurl4t64` und `libcurl3t64-gnutls` auf 8.18.0-1ubuntu2.9,
   `perl`, `perl-base`, `perl-modules-5.40` und `libperl5.40` auf 5.40.1-7ubuntu0.7), keine Holds.
   `nginx -t` bestand, Binary `/usr/sbin/nginx` (1.28.3), Docker 29.1.3, Certbot v5.10.0,
   Kernel 7.0.0-48-generic, kein `/var/run/reboot-required`.
4. `rollout_remote.py` setzte in `/opt/inboxstride-auth/.env` nur `AUTH_IMAGE_TAG=9.10.10-2649cab` und
   erneuerte den Dienst `auth`. Danach kopierte es die Quelle nach `/opt/mailhelp/releases/9.10.10`,
   markierte `mailhelp-production:9.10.10`, ersetzte in den drei Compose-Dateien Image (Produktion auch den
   Buildpfad), prüfte je Projekt `config --quiet` und wechselte mit `up -d --no-build --no-deps`.
   Alle zehn HTTPS-Prüfungen lieferten 200. Nach 150 Sekunden: alle Container 9.10.10, kein Neustart.
   `mailhelp-trial set-image` meldete IMAGE_UPDATED 0.

Der Selbsttest der Produktion bestand alle fünf Prüfungen (Konfiguration, Zustände, Hilfeindex,
Statusseite, Hintergrundprozesse; `runtime/data/production/update-check.json`). Der Anmeldedienst meldete
kurz nach dem Wechsel `healthy`. Seit dem Wechsel protokollierte die Produktion weder `worker_stalled`
noch `watchdog_failed`.

`python -m devtools.landing_release compare` meldete für `2649cabb` LANDING_AKTUELL; Release
`20261202T082959Z-42162fe` blieb aktiv. `retention_remote.py` behielt je Ziel die Sätze 9.10.10, 9.9.9 und
9.8.13 und entfernte die drei Sätze zu 9.8.12. Danach 2,7 GB frei (86 %). Prüfprotokolle in
`/opt/mailhelp/uploads/stage91010/`, Ergebnisse in `backup-91010.json`, `apt-91010.log`,
`deployment-91010-result.json` und `retention-91010.json`.

Rückkehr: zuerst den aktuellen Stand sichern und offene Schreibvorgänge abgleichen. Aus den Sätzen
`upgrade-9.10.10-20261219T060040Z` und `kunde-upgrade-9.10.10-20261219T060040Z` die Compose-Dateien
wiederherstellen, je Projekt `config --quiet` prüfen und mit `up -d --no-build --no-deps` auf das
vorhandene Image 9.9.9 wechseln. Für den Anmeldedienst `AUTH_IMAGE_TAG=9.9.9-0d0bf0e` in `.env` setzen
und `auth` neu erstellen; sein Zustand ist unverändert. Laufzeitdaten bleiben erhalten; Vorschläge, die
9.10 in der Liste bearbeitet hat, sind gewöhnliche neue Versionen und für 9.9.9 lesbar.
HTTPS-Prüfungen wiederholen.

## Version 9.9.9 mit Anmeldedienst und Host-Update (18.12.2026)

Am 18.12. um 19:01 UTC liefen Produktion, Demo und `kunde` auf `mailhelp-production:9.9.9`
(Image-ID `sha256:d14cf77e34e0dc36c4c5c3ba26c0e9e7cb75cf297c7b9a631c89931daa0746b2`) aus Commit
`0d0bf0e9` auf `origin/main`, alle Commits der Reihe 9.9 vorher gepusht. Der Anmeldedienst wechselte von
`inboxstride-auth:9.3.8-42162fe` auf `inboxstride-auth:9.9.9-0d0bf0e`
(`sha256:907c9105fc734adce7304537be58314c698306bb43be9cb074e7972b2d01f428`). Er meldet seither das von
Google genannte Ende einer zeitlich begrenzten Freigabe (AP 01); das Zustandsformat blieb gleich.

1. Lokal bestanden 7.578 Python-Tests und fünf Lasttests bei 100 % Zeilen- und Branch-Abdeckung sowie
   1.065 Browsertests (Einzelheiten im [Releasebericht 9.9](Release-9.9.md)). Das Quellarchiv aus
   `git -c core.autocrlf=false archive 0d0bf0e9` mit den Pfaden von 9.8.13 enthielt 1.180 Dateien,
   SHA-256 `898124626decc698fac2996c92c679891591745fb3d3acf0db22f29daa4159ea`
   (`/opt/mailhelp/uploads/candidate-999.json`). `stage999/build_remote.py` prüfte Archiv und Dateien,
   baute mit `docker build --pull` den Kandidaten `mailhelp-production:9.9.9-candidate-898124626dec` und
   aus demselben Verzeichnis mit `ops/auth/Dockerfile` das Auth-Image. Ohne Netzwerk bestanden Version
   und Hilfeindex beider Sprachen, `--check` mit schreibgeschützter Produktionskonfiguration, die
   Rauchtests von 9.8.13 (Einladung, PDF, OpenRouter-Schema, Problemhinweise) sowie neu Stillstandserkennung
   und Selbsttest-Hinweis. `states_probe.py` las mit der Zustandsprüfung des Selbsttests alle Bestände
   schreibgeschützt: Produktion 8.835 Dateien, Demo 3, `kunde` 6, alle lesbar.
2. `backup_remote.py` sicherte bei gestoppten Containern fünf Archive unter `/opt/mailhelp/backups/` mit
   den Präfixen `upgrade-`, `kunde-upgrade-` und `auth-upgrade-` und der Endung `9.9.9-20261218T185912Z`
   (Hashes in `deployment.json` und `/opt/mailhelp/uploads/backup-999.json`) und startete die Dienste wieder.
3. `host_update_remote.py` prüfte die Hashes und führte `apt-get update` und `apt-get upgrade -y` aus:
   keine ausstehenden Pakete, keine Holds. `nginx -t` bestand, Binary `/usr/sbin/nginx` (1.28.3),
   Docker 29.1.3, Certbot v5.10.0, Kernel 7.0.0-48-generic, kein `/var/run/reboot-required`.
4. `rollout_remote.py` setzte in `/opt/inboxstride-auth/.env` nur `AUTH_IMAGE_TAG=9.9.9-0d0bf0e` und
   erneuerte den Dienst `auth`. Danach kopierte es die Quelle nach `/opt/mailhelp/releases/9.9.9`,
   markierte `mailhelp-production:9.9.9`, ersetzte in den drei Compose-Dateien Image (Produktion auch den
   Buildpfad), prüfte je Projekt `config --quiet` und wechselte mit `up -d --no-build --no-deps`.
   Alle zehn HTTPS-Prüfungen lieferten 200; Einladung mit `no-store`, PDF-Route mit Anmeldung.
   Nach 150 Sekunden: alle Container 9.9.9, kein Neustart, kein Speichermangel.
   `mailhelp-trial set-image` meldete IMAGE_UPDATED 0.

Der Selbsttest der Produktion bestand alle fünf Prüfungen (Konfiguration, Zustände, Hilfeindex,
Statusseite, Hintergrundprozesse; `runtime/data/production/update-check.json`). Demo (Demo-Modus) und
`kunde` (Ersteinrichtung) starten ohne den normalen Ablauf und schreiben keinen Selbsttest. Seit dem
Wechsel protokollierte die Produktion weder `worker_stalled` noch `watchdog_failed`. Die
Fehlerprotokolle vor dem Wechsel (15:12–15:52 UTC) betreffen eine Mail, deren Zusammenfassung am
Tokenlimit scheiterte.

`python -m devtools.landing_release compare` meldete für `0d0bf0e9` LANDING_AKTUELL; Release
`20261202T082959Z-42162fe` blieb aktiv. `retention_remote.py` behielt je Ziel die Sätze 9.9.9, 9.8.13 und
9.8.12, prüfte ihre 15 Archive und entfernte die drei Sätze zu 9.8.11. Prüfprotokolle in
`/opt/mailhelp/uploads/stage999/`, Ergebnisse in `backup-999.json`, `apt-999.log`,
`deployment-999-result.json` und `retention-999.json`.

Rückkehr: zuerst den aktuellen Stand sichern und offene Schreibvorgänge abgleichen. Aus den Sätzen
`upgrade-9.9.9-20261218T185912Z` und `kunde-upgrade-9.9.9-20261218T185912Z` die Compose-Dateien
wiederherstellen, je Projekt `config --quiet` prüfen und mit `up -d --no-build --no-deps` auf das
vorhandene Image 9.8.13 wechseln. Für den Anmeldedienst `AUTH_IMAGE_TAG=9.3.8-42162fe` in `.env` setzen
und `auth` neu erstellen; sein Zustand ist unverändert. Laufzeitdaten bleiben erhalten:
`update-check.json` und `worker-health.json` liest 9.8.13 nicht. HTTPS-Prüfungen wiederholen.

## Sammelwiederholung in 9.8.13 (18.12.2026)

Am 18.12. um 06:34 UTC wechselten Produktion, Demo und `kunde` auf 9.8.13.
Unter 9.8.12 schloss die Auswahl Mails mit abgelaufenen Zwischenergebnissen aus.
Der Regressionstest mit 27 synthetischen Mails scheiterte auf 9.8.12 und bestand
auf 9.8.13 mit und ohne bereits angeforderten Einzelversuch. Im laufenden
Produktionscontainer lieferte die Bestätigungsseite mit synthetischer Sitzung
HTTP 200 und erfasste alle 27 Mails. Kein POST zur Wiederholung.

Ablauf wie bei 9.8.11 mit `stage9813` und `candidate-9813.json` unter
`/opt/mailhelp/uploads`. Lokaler Arbeitsstand auf 951b8e5f, kein neuer Commit.
Image-ID `sha256:2c443173c622b1856ea1aaf0d661fc64ccd804d0fa5260f007d8ee22205472d4`.
Paketbau, Offline-Prüfungen, 7.407 Python-Tests und fünf Lasttests bestanden bei
vollständiger Zeilen- und Branch-Abdeckung. 1.062 Browsertests bestanden.
Der zusätzliche Test mit beiden Varianten lief anschließend separat.
Landingpage laut `devtools.landing_release compare` aktuell. Nach Sicherung und
Prüfung der fünf Archive aktualisierten `apt-get update` und `apt-get upgrade -y`
libgstreamer1.0-0 auf 1.28.2-1ubuntu0.2. nginx aktiv, Konfiguration gültig,
Binary `/usr/sbin/nginx`, kein Neustart erforderlich. Certbot v5.10.0 aktuell.
Alle zehn HTTPS-Prüfungen und der Formulardienst lieferten 200. IMAGE_UPDATED 0.
Die drei jüngsten Sicherungen je Ziel wurden geprüft und behalten, 9.8.9 entfernt.
Rückkehr auf 9.8.12 mit den Compose-Sicherungen mit Endung
`9.8.13-20261218T063309Z` wie unten beschrieben. Vor einer Datenrücksicherung
neu eingereihte Befehle und bereits ausgeführte Aktionen abgleichen.

## Google-Anmeldung bei der Kalenderwahl (17.12.2026)

Am 17.12. um 10:03 UTC wechselten Produktion, Demo und `kunde` auf 9.8.12.
Der Anmeldedienst meldete beim Laden der Kalenderliste `reconnect_required`.
Die Seite bietet jetzt „Weiter zu Google“ für dasselbe Profil an. Mit produktiver
Verbindung und synthetischer Sitzung lieferte der Seitenrenderer im Kandidaten
und im laufenden Container HTTP 200 mit Anmeldung. Die Kalenderliste bleibt bis
zur erneuten Freigabe durch den Nutzer leer. Keine Kalenderänderung.

Ablauf wie bei 9.8.11 mit `stage9812` und `candidate-9812.json` unter
`/opt/mailhelp/uploads`. Lokaler Arbeitsstand auf 951b8e5f, kein neuer Commit.
Image-ID `sha256:3d7e4d15356752963e43b666dc252b9a615e947c8e94ef85f0d69c4f8624baaa`.
7.403 Python-Tests und fünf Lasttests bestanden bei vollständiger Zeilen- und
Branch-Abdeckung, außerdem 1.062 Browsertests. Landingpage aktuell. Nach der
Sicherung liefen `apt-get update` und `apt-get upgrade -y` ohne ausstehende Updates.
nginx aktiv, Test erfolgreich, Binary `/usr/sbin/nginx`, kein Neustart erforderlich.
Certbot v5.10.0 aktuell. Alle zehn HTTPS-Prüfungen bestanden. IMAGE_UPDATED 0.
Die drei jüngsten Sicherungen je Ziel wurden geprüft und behalten, 9.8.7 entfernt.
Für die Rückkehr auf 9.8.11 wie unten beschrieben die geprüften Sicherungen mit
Endung `9.8.12-20261217T100207Z` verwenden. Eine inzwischen erneuerte Google-Freigabe
vor jeder Wiederherstellung abgleichen.

## Version 9.8.11 und Host-Update (17.12.2026)

Um 09:36:44 UTC liefen alle drei Instanzen mit `mailhelp-production:9.8.11`
(`sha256:fac719aba5709d094d72e85269217646a0b0a70952ab8535d8fb4114cb238eb3`).
Grundlage war der lokal geprüfte Arbeitsstand auf `951b8e5f`, ohne neuen Commit.
7.402 Python-Tests und fünf Lasttests bestanden bei vollständiger Zeilen- und
Branch-Abdeckung. 1.062 Browsertests bestanden einschließlich zwölf separat
wiederholter WebKit-Tests. Der erste Upload hing und wurde vor dem Build wiederholt.

1. Pfade aus `candidate-989.json` aus Git mit den geänderten Arbeitsdateien
   paketieren. SHA-256 des Archivs
   `f84f6aeacd19ad2ffd15952b7e862629aaf0217f44599adbbd185ab2d7b20eb0`.
   Unter `/opt/mailhelp/uploads/stage9811` mit `python3 build_remote.py`
   Prüfsummen kontrollieren und mit `docker build --pull` bauen. Offline bestanden
   Konfigurationstest, Hilfe, Bannerlink, Einladung, PDF und Ereignisschema.
2. `python3 backup_remote.py` sicherte bei gestoppten Containern fünf Archive
   und startete die Dienste wieder. Unter `/opt/mailhelp/backups` liegen die
   Sätze mit den Präfixen `upgrade-`, `kunde-upgrade-` und `auth-host-maintenance-`
   und der Endung `9.8.11-20261217T093437Z`. Hashes in `deployment.json` geprüft.
3. `python3 host_update_remote.py` führte `apt-get update` und `apt-get upgrade -y`
   aus. 14 Pakete aktualisiert, darunter Perl, Vim, wget und setuptools.
   Details in `/opt/mailhelp/uploads/apt-9811.log`. nginx aktiv, `nginx -t`
   erfolgreich, Binary `/usr/sbin/nginx`. Certbot v5.10.0 aktuell. Kernel
   7.0.0-48-generic, keine Neustartanforderung. `devtools.landing_release compare`
   meldete LANDING_AKTUELL.
4. `python3 rollout_remote.py` prüfte alle drei Compose-Dateien und wechselte mit
   `up -d --no-build --no-deps` auf 9.8.11. Auth blieb auf 9.3.8.
   Zehn HTTPS-Prüfungen und der Formulardienst lieferten 200, die Kalenderwahl
   ohne Sitzung 303. Kein Containerneustart nach dem Wechsel. Testkonten meldeten
   IMAGE_UPDATED 0. Kalenderwahl offen, IServ-DNS-Fehler schon vor dem Wechsel.
   `python3 retention_remote.py` prüfte die drei jüngsten Sätze je Ziel und
   entfernte die Sätze zu 9.8.5.

Rückkehr nach Prüfung zwischenzeitlicher Änderungen gemäß Serverhandbuch.
Gesicherte Compose-Dateien für 9.8.9 wiederherstellen, je Projekt mit
`config --quiet` prüfen und den Dienst neu erstellen. Laufzeitdaten nur bei
Bedarf nach separater Sicherung und Abgleich externer Aktionen zurückspielen.
Anschließend Versionen, Zugänge und HTTPS erneut prüfen.

## Kalenderentwurf in Produktion (17.12.2026)

Zwei GETs auf `/einstellungen/zielprofile` um 06:58 Uhr MEZ lieferten HTTP 500.
`SetupService.draft_settings()` meldete `ConfigurationConflict`. Der Entwurf vom
30.11. basierte auf dem Stand vor der Änderung der Berichtslimits am 03.12.

1. Unter `/opt/mailhelp/runtime` die SHA-256-Summe von
   `config.yaml.before-report-5000-20261203T193314Z` mit `base_hash` aus
   `data/production/setup-state.json` vergleichen. Der YAML-Vergleich ergab nur
   Änderungen an `activity_report.max_mails` und `activity_report.max_llm_calls`.
   Der Entwurf betraf ausschließlich Google-Kalender, Anbieter und Verbindung.
2. Im Container `mailhelp-update-mailhelp-1` mit aktualisierter Basis im Speicher
   den Entwurf validieren. Original unter
   `/opt/mailhelp/backups/profile-repair-20261217T060442Z/setup-state.json`
   sichern und byteweise prüfen. In einer temporären Datei mit gleichem Eigentümer
   nur `base_hash` auf SHA-256 der aktuellen Konfiguration und `version` von 7 auf 8
   setzen. Container kurz mit `docker pause` anhalten, beide Originaldateien erneut
   auf unveränderten Inhalt prüfen, Entwurf atomar ersetzen und mit `docker unpause`
   fortsetzen. Keine Aktivierung, kein externer Schreibzugriff, kein Deployment.
3. Nachprüfung erfolgreich. Die Konfiguration und der vorgemerkte Inhalt blieben
   identisch. Der Seitenrenderer lieferte im Container HTTP 200 mit synthetischer
   Sitzung und simulierten Diagnose- und Mailzählfunktionen. HTTPS ohne Anmeldung
   lieferte 303. Der Container lief weiter.

Rückkehr nur bei unverändertem Reparaturstand. Unter derselben Schreibsperre die
gesicherte Datei mit ursprünglichem Eigentümer atomar zurückspielen und den
Container fortsetzen. Damit tritt der alte Konflikt erneut auf. Bei neueren
Entwürfen keine alte Sicherung darüber kopieren.

## Version 9.8.9 und Host-Update (16.12.2026)

Am 16.12.2026 um 11:53 UTC lief auf Produktion, Demo und `kunde` die geprüfte
Version 9.8.9 aus Commit `de06eee1` auf `origin/main`. Die drei Instanzen wechselten
von 9.8.7 auf `mailhelp-production:9.8.9` mit der Image-ID
`sha256:98c9a706147d4dceb0e82356977b9ed84f013fbcfb39e25f0cf3bcfda8c7b1d9`.
Auth blieb auf `inboxstride-auth:9.3.8-42162fe`. Neu zeigt jede angemeldete Seite oben
die Probleme, die Handeln erfordern, darunter den Google Kalender ohne gewähltes Ziel.

1. Lokal bestanden 7.400 Python-Tests einschließlich der getrennten Lasttests
   bei 100 % Zeilen- und Branch-Abdeckung sowie 1.062 Browsertests.
   Das Quellarchiv aus `git archive` verwendete die Pfade von 9.8.7 und enthielt
   1.095 Dateien. Sein SHA-256 ist
   `eee3529ae4762754c193807e2566cad6feaac41c29880af4439bf38b0e9d7b65`.
   Nach Prüfung des Archivs und aller Dateien gegen `candidate-989.json` baute
   `docker build --pull` den Kandidaten `mailhelp-production:9.8.9-candidate-eee3529ae476`.
   Ohne Netzwerk bestanden Versions- und Hilfeprüfung, `--check` mit schreibgeschützter
   Produktionskonfiguration sowie die synthetischen Tests für Problemhinweise,
   OpenRouter-Schema, Einladung, CSRF, Kundenrolle, PDF und Sitzungsentzug.
2. Für die Sicherung um 11:51:00 UTC wurden alle vier Container angehalten und
   anschließend wieder gestartet. Unter `/opt/mailhelp/backups/` liegen die Sätze
   `upgrade-9.8.9-20261216T115100Z`, `kunde-upgrade-9.8.9-20261216T115100Z` und
   `auth-host-maintenance-9.8.9-20261216T115100Z`. Die fünf Archive einschließlich
   der getrennten Auth-Geheimnisse bestanden den SHA-256-Abgleich mit `deployment.json`.
3. `apt-get update` und `apt-get upgrade -y` einschließlich phasenweiser Updates
   aktualisierten drei Pakete: dpkg 1.23.7ubuntu1.1, sudo 1.9.17p2-1ubuntu3.3 und
   patch 2.8-2ubuntu0.26.04.2. Es gab keine Holds. `nginx -t` bestand. Der Master
   läuft mit `/usr/sbin/nginx` (1.28.3-2ubuntu1.16, unverändert).
   Docker 29.1.3, Compose 2.40.3 und Certbot v5.10.0 blieben unverändert.
   Kernel 7.0.0-48-generic lief ohne Neustartanforderung in `/var/run/reboot-required`.
4. Die geprüfte Quelle wurde nach `/opt/mailhelp/releases/9.8.9` kopiert und das
   Image als `mailhelp-production:9.8.9` markiert. In den drei Compose-Dateien
   änderten sich das Image und in der Produktion zusätzlich der Buildpfad.
   Je Projekt folgten `config --quiet` und `up -d --no-build --no-deps` für den
   jeweiligen Mailhelp-Dienst. `mailhelp-trial set-image mailhelp-production:9.8.9`
   meldete IMAGE_UPDATED 0.

Alle zehn HTTPS-Prüfungen lieferten 200. Geprüft wurden die vier Health-Endpunkte,
beide Anmeldeseiten sowie Startseite und Datenschutz auf Deutsch und Englisch.
Die Einladungsseite verwendet `no-store`, die PDF-Route verlangt eine Anmeldung.
Der Formulardienst antwortete lokal unter `http://127.0.0.1:8877/health` mit 200.
Kein Container meldete einen Neustart oder Speichermangel; Demo und `kunde`
protokollierten in den ersten Minuten keine Fehler. Die Produktion listete drei
IMAP-Ordnerbestände. KI, Telegram, Todoist und IServ bestätigten den Zugang.
Google Kalender meldete weiterhin `target_pending`, weil kein Zielkalender gewählt ist;
diesen Zustand zeigt 9.8.9 jetzt oben auf jeder Seite mit Verweis auf die Zielprofile.
Bei `kunde` bestätigte `mailhelp --check-instance --online --config-directory /config`
KI und zentrale Anmeldung über mTLS. Wie unter 9.8.7 blieb die Gesamtprüfung wegen der
ausstehenden Ersteinrichtung und des offenen Betreiberzugangs unvollständig.

`python -m devtools.landing_release compare` meldete für `de06eee1` den Stand
LANDING_AKTUELL. Release `20261202T082959Z-42162fe` blieb aktiv.

Nach den Prüfungen blieben für Produktion/Demo, `kunde` und Auth jeweils die Sätze
`9.8.9-20261216T115100Z`, `9.8.7-20261215T103329Z` und `9.8.5-20261215T061026Z`.
Nach dem Entfernen von `upgrade-9.7.1-20261213T060006Z`,
`kunde-upgrade-9.7.1-20261213T060006Z` und `auth-host-maintenance-9.7.1-20261213T060006Z`
waren alle 15 verbleibenden Archive lesbar. Tägliche und gesonderte Sicherungen blieben
unangetastet. Prüfprotokolle liegen in `/opt/mailhelp/uploads/stage989/`, die
Ergebnisdateien `backup-989.json`, `apt-989.log`, `deployment-989-result.json` und
`retention-989.json` im Elternverzeichnis.

Für eine Rückkehr zuerst den aktuellen Zustand sichern und offene Schreibvorgänge
abgleichen. Aus dem Satz `upgrade-9.8.9-20261216T115100Z` die Produktions- und
Demo-Compose-Dateien und aus dem zugehörigen Kundensatz `compose.yaml` an den
[dokumentierten Orten](../ops/server/README.md) wiederherstellen. Mit `config --quiet`
prüfen, mit `up -d --no-build --no-deps` auf das vorhandene Image 9.8.7 wechseln
und die HTTPS-Prüfungen wiederholen. Laufzeitdaten erhalten; 9.8.9 ändert keine
Zustandsformate. Auf 9.8.7 steht ein fehlendes Ziel wieder nur auf der Statusseite.

## Version 9.8.7 und Host-Update (15.12.2026)

Am 15.12.2026 um 10:35 UTC lief auf Produktion, Demo und `kunde` die geprüfte
Version 9.8.7 aus Commit `e8a85760` auf `origin/main`. Die drei Instanzen wechselten
von 9.8.5 auf `mailhelp-production:9.8.7` mit der Image-ID
`sha256:0a91ab02bf0ff5bc40f6237cdb1f66721bbfba59fde3246ebbc7c48a96f4d2a2`.
Auth blieb auf `inboxstride-auth:9.3.8-42162fe`. Der Fix entfernt die abgelehnte
URI-Formatangabe aus dem OpenRouter-Antwortschema. Die lokale URL-Prüfung bleibt
aktiv. Die 25 früher fehlgeschlagenen Analysen wurden beim Rollout nicht erneut ausgelöst.

1. Lokal bestanden 7.366 Python-Tests einschließlich der getrennten Lasttests
   bei 100 % Zeilen- und Branch-Abdeckung sowie 1.059 Browsertests.
   Das Quellarchiv aus `git archive` verwendete die Pfade von 9.8.5 und enthielt
   1.094 Dateien. Sein SHA-256 ist
   `19c6dcec7909ed4bd556eae5a08826a44f97b8291866e4f9ce7b7287b88ad6b4`.
   Nach Prüfung des Archivs und aller Dateien gegen `candidate-987.json` baute
   `docker build --pull` den Kandidaten `mailhelp-production:9.8.7-candidate-19c6dcec7909`.
   Ohne Netzwerk bestanden Versions- und Hilfeprüfung, `--check` mit schreibgeschützter
   Produktionskonfiguration sowie die synthetischen Tests für das OpenRouter-Schema,
   Einladung, CSRF, Kundenrolle, PDF und Sitzungsentzug.
2. Für die Sicherung um 10:33:29 UTC wurden alle vier Container angehalten und
   anschließend wieder gestartet. Unter `/opt/mailhelp/backups/` liegen die Sätze
   `upgrade-9.8.7-20261215T103329Z`, `kunde-upgrade-9.8.7-20261215T103329Z` und
   `auth-host-maintenance-9.8.7-20261215T103329Z`. Die fünf Archive einschließlich
   der getrennten Auth-Geheimnisse bestanden den SHA-256-Abgleich mit `deployment.json`.
3. `apt-get update` und `apt-get upgrade -y` einschließlich phasenweiser Updates
   ergaben keine neuen oder ausstehenden Upgrades und keine Holds.
   `nginx -t` bestand. Der Master läuft mit `/usr/sbin/nginx` (1.28.3-2ubuntu1.16).
   Docker 29.1.3, Compose 2.40.3 und Certbot v5.10.0 blieben unverändert.
   Kernel 7.0.0-48-generic lief ohne Neustartanforderung in `/var/run/reboot-required`.
4. Die geprüfte Quelle wurde nach `/opt/mailhelp/releases/9.8.7` kopiert und das
   Image als `mailhelp-production:9.8.7` markiert. In den drei Compose-Dateien
   änderten sich das Image und in der Produktion zusätzlich der Buildpfad.
   Je Projekt folgten `config --quiet` und `up -d --no-build --no-deps` für den
   jeweiligen Mailhelp-Dienst. `mailhelp-trial set-image mailhelp-production:9.8.7`
   meldete IMAGE_UPDATED 0.

Alle zehn HTTPS-Prüfungen lieferten 200. Geprüft wurden die vier Health-Endpunkte,
beide Anmeldeseiten sowie Startseite und Datenschutz auf Deutsch und Englisch.
Die Einladungsseite verwendet `no-store`, die PDF-Route verlangt eine Anmeldung.
Der Formulardienst antwortete lokal auf Port 8877 mit 200. Kein Container meldete
einen Neustart oder Speichermangel. Die Produktion listete drei IMAP-Ordnerbestände
und erkannte 53 Nachrichten. KI, Telegram, Todoist und IServ bestätigten den Zugang.
Google Kalender meldete weiterhin `target_pending` wegen des fehlenden Zielkalenders.
Bei `kunde` bestätigte `mailhelp --check-instance --online --config-directory /config`
KI und zentrale Anmeldung über mTLS. Die Gesamtprüfung blieb wegen der ausstehenden
Ersteinrichtung und des offenen Betreiberzugangs unvollständig.

`python -m devtools.landing_release compare` meldete für `e8a85760` den Stand
LANDING_AKTUELL. Release `20261202T082959Z-42162fe` blieb aktiv. Beim separaten
GitHub-Pages-Lauf 49518756146 fand der Veröffentlichungsschritt das hochgeladene
Archiv nicht. Dieser Lauf veröffentlicht die Seiten aus `website/`.

Nach den Prüfungen blieben für Produktion/Demo, `kunde` und Auth jeweils die Sätze
`9.8.7-20261215T103329Z`, `9.8.5-20261215T061026Z` und `9.7.1-20261213T060006Z`.
Alle 15 Archivprüfsummen stimmten. Nach dem Entfernen von
`upgrade-9.6.1-20261210T061412Z`, `kunde-upgrade-9.6.1-20261210T061412Z` und
`auth-host-maintenance-9.6.1-20261210T061412Z` waren alle 15 Archive lesbar.
Tägliche und gesonderte Sicherungen blieben unangetastet. Prüfprotokolle liegen in
`/opt/mailhelp/uploads/stage987/`, die Ergebnisdateien `backup-987.json`,
`apt-987.log`, `deployment-987-result.json` und `retention-987.json` im Elternverzeichnis.

Für eine Rückkehr zuerst den aktuellen Zustand sichern und offene Schreibvorgänge
abgleichen. Aus dem Satz `upgrade-9.8.7-20261215T103329Z` die Produktions- und
Demo-Compose-Dateien und aus dem zugehörigen Kundensatz `compose.yaml` an den
[dokumentierten Orten](../ops/server/README.md) wiederherstellen. Mit `config --quiet`
prüfen, mit `up -d --no-build --no-deps` auf das vorhandene Image 9.8.5 wechseln
und die HTTPS-Prüfungen wiederholen. Laufzeitdaten erhalten. Auf 9.8.5 kann die
Terminerkennung erneut am URI-Format scheitern.

## Version 9.8.5 und Host-Update (15.12.2026)

Auf ausdrücklichen Nutzerauftrag wurde 9.8.5 (Commit `f1294b51`) nach `origin/main`
gepusht. Produktion, Demo und `kunde` wechselten danach von `mailhelp-production:9.7.1`
auf `mailhelp-production:9.8.5`. Image-ID `sha256:f562e7074e69…`; die vollständige ID steht
in `deployment-985-result.json`. Auth blieb auf `inboxstride-auth:9.3.8-42162fe`.
Der Anmeldedienst änderte sich in 9.8 nur beim Ersetzen von Dateien unter Windows,
dem Wiederholen bei `PermissionError`. Unter Linux wirkt das nicht. Zugangsdaten,
Anbieterauswahl und gespeicherte Zustandsformate blieben unverändert. Eine Rückkehr
auf 9.7.1 braucht deshalb keinen Kompatibilitätsabgleich. Die [lokale Abnahme](Release-9.8.md)
gilt für 9.8.5. CI lief zum Zeitpunkt des Deployments noch nicht auf diesem Stand.

Das Archiv entstand mit `git archive` aus `f1294b51` über dieselben Pfade wie bei 9.7.1.
Es umfasst 1094 Dateien ohne private Konfiguration. SHA-256 des Archivs:
`2c07721bfc2b91d263d2fe1cb825cbbc1d5160531aa6fa65ef07691b61a59996`. Archiv und alle Dateiprüfsummen
wurden auf dem Host geprüft. Das Image wurde mit `docker build --pull` als Kandidat
`mailhelp-production:9.8.5-candidate-2c07721bfc2b` gebaut. Ohne Netzwerk bestanden
die Prüfungen von Version und Hilfe sowie `--check` mit schreibgeschützter Produktionskonfiguration.
Ebenfalls ohne Netzwerk bestand der synthetische Smoke-Test `smoke_image.py`. Er prüft
Einladung, CSRF, Kundenrolle und PDF mit eingebettetem Original sowie den Entzug der Sitzung.
Der Rollout kopierte die Quelle nach `/opt/mailhelp/releases/9.8.5` und setzte den
Kandidaten als `mailhelp-production:9.8.5`. In den drei Compose-Dateien änderten sich nur
das Image und der Produktions-Buildpfad. Danach folgten `config --quiet` und
`up -d --no-build --no-deps`. Skripte und Protokolle liegen unter
`/opt/mailhelp/uploads/stage985/`, Ergebnisse in `backup-985.json`,
`deployment-985-result.json` und `retention-985.json`.

`apt-get update` und `apt-get upgrade -y` (einschließlich phasenweiser Updates)
aktualisierten am 15.12.2026 11 Pakete:

- nginx und nginx-common auf 1.28.3-2ubuntu1.16;
- binutils mit seinen Bibliotheken auf 2.46-3ubuntu2.2;
- rust-coreutils auf 0.10.0-1ubuntu2~26.04.2.

Danach gab es keine offenen Upgrades und keine Holds. Der Kernel ist 7.0.0-48-generic.
`/var/run/reboot-required` existierte nicht, ein Neustart war nicht nötig.
`nginx -t` war erfolgreich. Der Master verwendet `/usr/sbin/nginx`, kein gelöschtes Binary.
Docker 29.1.3, Compose 2.40.3. Certbot v5.10.0 ist aktuell (Digest unverändert
`sha256:c5698da8…e06d`). Protokolle: `apt-985.log` und `host-update-985.log`.

Nach dem Wechsel lieferten alle zehn geprüften HTTPS-Adressen 200: Health von Produktion,
Demo, `kunde` und Auth, die Anmeldeseiten sowie Landingpage und Datenschutz (deutsch und
englisch). Die Einladungsseite ist ohne Cache abrufbar, die PDF-Route verlangt Anmeldung.
Alle drei Container laufen mit 9.8.5, ohne OOM und ohne Neustart. Die Produktion meldete
drei IMAP-Ordnerlisten und 53 erkannte Nachrichten. KI, Telegram, Todoist und IServ
bestätigten den Zugang. Google Kalender meldet wie seit 10.12.2026 `target_pending`, weil
der Zielkalender noch nicht gewählt ist. Bei `kunde` bestätigte `--check-instance --online`
KI und zentrale Anmeldung über mTLS. Ersteinrichtung und Betreiberzugang bleiben offen.
`mailhelp-trial set-image mailhelp-production:9.8.5` meldete IMAGE_UPDATED 0.
Der Landing-Abgleich meldete LANDING_AKTUELL. Release `20261202T082959Z-42162fe`
blieb aktiv, nichts wurde veröffentlicht.

Für die konsistente Sicherung wurden alle vier Container gestoppt und danach wieder
gestartet. Satzkennung 20261215T061026Z unter `/opt/mailhelp/backups/`:

| Satz | Archiv | SHA-256 |
| --- | --- | --- |
| `upgrade-9.8.5-20261215T061026Z` | `production-runtime.tar.gz` | `577c14ae5cc29bbd69d6190293d13c5f2af44379b969e852ea8b41a46d511da9` |
| gleicher Satz | `demo-runtime.tar.gz` | `c15de2a4b83dc77add1a9ef6e8d4b2b346d88a627457230b98a3e81fa331134b` |
| `kunde-upgrade-9.8.5-20261215T061026Z` | `mailhelp-kunde.tar.gz` | `a045129e51d4641c67fd0620b36698d9150e5418d268b1c953973e1c2b60b066` |
| `auth-host-maintenance-9.8.5-20261215T061026Z` | `auth-state-and-compose.tar.gz` | `ef0bf0b70264a91250763a3053db93489615b620c9c51cc7a44dbc0501642c69` |
| gleicher Satz, Geheimnisse getrennt | `auth-secrets-separate.tar.gz` | `61ae60b3d8955227dd755cfc495131aad7d7c3de1af99d715cbb6004f8b4e0eb` |

Rückkehr auf 9.7.1:

1. Aktuelle Zustände und Quittungen sichern und die Verarbeitung anhalten.
2. Die Compose-Dateien aus `upgrade-9.8.5-20261215T061026Z` und
   `kunde-upgrade-9.8.5-20261215T061026Z` wiederherstellen.
3. Nach `config --quiet` mit `up -d --no-build --no-deps` starten. Das Image
   `mailhelp-production:9.7.1` ist noch vorhanden.
4. Offene Schreibvorgänge abgleichen. Laufzeitdaten nicht pauschal zurücksetzen.

Eine Anwendungsrückkehr setzt die Betriebssystempakete nicht zurück.

Aufbewahrung nach erfolgreicher Prüfung: Alle 15 verbleibenden Archive sind lesbar.
Produktion/Demo und `kunde` behalten je 9.8.5, 9.7.1 und 9.6.1. Auth behält die
Hostwartungssätze 9.8.5, 9.7.1 und 9.6.1; alle drei enthalten den laufenden Stand 9.3.8.
Entfernt wurden ausschließlich:

- `upgrade-9.5.0-20261203T072938Z`;
- `kunde-upgrade-9.5.0-20261203T073049Z` mit `compose.yaml.before-9.5.0`;
- `auth-upgrade-9.3.8-20261202T082825Z`.

Die Sondersicherung `auth-orphan-disconnect-20261130T093443Z`, die täglichen Backups und die
Landing-Sicherungen blieben erhalten. Belegung danach 77 %, 4,3 GB frei.

## Version 9.7.1 und Host-Update (13.12.2026)

Produktion, Demo und `kunde` wechselten von `mailhelp-production:9.6.1` auf
`mailhelp-production:9.7.1`. Auth blieb auf `inboxstride-auth:9.3.8-42162fe`.
Keine Änderung an Zugangsdaten, Anbieterauswahl oder gespeicherten Zustandsformaten.
Die [lokale Abnahme](Release-9.7.md) gilt für 9.7.0. Für 9.7.1 wurden Paketbau,
Hilfe, Dokumentations- und Strukturprüfungen wiederholt (149 Tests bestanden).

Für das Deployment Dateien aus dem Git-Index per Positivliste ohne private Konfiguration
archivieren, Archiv und Dateiprüfsummen auf dem Host prüfen. Quellpfad
`/opt/mailhelp/releases/9.7.1`. Image mit `docker build --pull` unter separatem
Kandidatentag bauen. Version, Hilfe und `--check` mit schreibgeschützter
Produktionskonfiguration ohne Netzwerk prüfen. Der isolierte Test mit synthetischen
Daten prüfte Einladungen, CSRF, Kundensicht, PDF-Originale und Sitzungsentzug.
Nach konsistenter Sicherung und Hostpflege in den drei Compose-Dateien nur
Image und Produktions-Buildpfad umstellen, jeweils `config --quiet` und anschließend
`up -d --no-build --no-deps` für Demo, `kunde` und Produktion ausführen.
Der Kandidat wurde um 06:02 UTC geprüft. Für den abschließenden Git-Stand
mit Betriebsnachweis und aktualisierter Hilfe dieselben Imageprüfungen und
den Versionsvergleich wiederholen. Nachweise unter `/opt/mailhelp/uploads/`
in `deployment-971-preflight.json` und `deployment-971-result.json`, Git-Revision
und Prüfsummen in `/opt/mailhelp/server-docs/MANIFEST.txt`.

Am 13.12.2026 aktualisierten `apt-get update` und `apt-get upgrade -y`
13 Pakete. GnuPG-Pakete einschließlich gpgv und dirmngr auf 2.4.8-4ubuntu3.2,
libldap2 und libldap-common auf 2.6.13+dfsg-0ubuntu0.26.04.1, tmux auf
3.6a-2ubuntu0.3. Keine offenen Upgrades oder Holds. Kernel 7.0.0-48-generic,
kein `/var/run/reboot-required`, kein Neustart. Docker 29.1.3, Compose 2.40.3,
nginx 1.28.3 aktiv. `nginx -t` erfolgreich, Master verwendet `/usr/sbin/nginx`.
Certbot v5.10.0 erneut abgerufen, Digest
`sha256:c5698da859429ccee0fcc299a8000368198222d1f9e789ab6e388b491e8ce06d`.
Hostprotokolle unter `/opt/mailhelp/uploads/` in `apt-971.log` und `host-update-971.log`.

Alle vier HTTPS-Healthchecks und beide Anmeldeseiten
lieferten 200. Die Einladung ist ohne Cache abrufbar, die PDF-Route verlangt
Anmeldung. Keine OOM-Ereignisse oder Containerneustarts nach dem Wechsel.
Produktion meldete drei IMAP-Ordnerlisten und bestätigte KI, Telegram, Todoist
und IServ. Google Kalender meldete schon vor dem Wechsel `target_pending`
(Zielkalender noch nicht gewählt). Bei `kunde` bestätigte `--check-instance --online`
KI und zentrale Anmeldung über mTLS. Ersteinrichtung und Betreiberzugang bleiben
offen. `mailhelp-trial set-image mailhelp-production:9.7.1` meldete IMAGE_UPDATED 0.
Der Landing-Abgleich mit `python -m devtools.landing_release compare` meldete
LANDING_AKTUELL. Release `20261202T082959Z-42162fe` blieb aktiv. Start-, Sprach-,
Datenschutz-, Impressums- und Nutzungsseiten sowie Formulardienst lieferten 200.

Für die konsistente Sicherung wurden alle vier Container gestoppt und
anschließend gestartet. Satzkennung 20261213T060006Z unter `/opt/mailhelp/backups/`.
Die jeweilige `deployment.json` enthält die vorherigen Image-IDs und SHA-256-Werte.
Für die Rückkehr aktuelle Zustände und Quittungen sichern, Verarbeitung anhalten,
Compose-Dateien aus `upgrade-9.7.1-20261213T060006Z` und
`kunde-upgrade-9.7.1-20261213T060006Z` wiederherstellen und nach Compose-Prüfung
9.6.1 starten. Offene Schreibvorgänge abgleichen. Keine pauschale Rücksetzung
der Laufzeitdaten. Auth-Zustand und Geheimnisse liegen in getrennten Archiven
unter `auth-host-maintenance-9.7.1-20261213T060006Z`. Betriebssystempakete
werden durch eine Anwendungsrückkehr nicht zurückgesetzt.

Alle 15 verbleibenden Archive waren vor und nach der Bereinigung lesbar.
Produktion/Demo und `kunde` behalten je 9.7.1, 9.6.1 und 9.5.0, Auth die beiden
Hostwartungssätze und 9.3.8. Entfernt wurden ausschließlich
`upgrade-9.4.0-20261203T055624Z`, `kunde-upgrade-9.4.0-20261203T055709Z` mit
`compose.yaml.before-9.4.0` und `auth-upgrade-9.3.1-20261130T162334Z`.
Die Einzelkennungen stehen in `/opt/mailhelp/uploads/retention-971.json`.
Tägliche Backups, Spezial- und Landing-Sicherungen blieben erhalten.

## Version 9.6.1 und Host-Update (10.12.2026)

Auf ausdrücklichen Nutzerauftrag gepusht und bereitgestellt: Produktion, Demo
und Kundeninstanz `kunde` verwenden `mailhelp-production:9.6.1`, Quelle
`/opt/mailhelp/releases/9.6.1`. Die Git-Revision und Prüfsummen der endgültigen
Quelldateien stehen in `/opt/mailhelp/server-docs/MANIFEST.txt`; die konkrete
Image-ID und HTTPS-Ergebnisse in `/opt/mailhelp/uploads/deployment-961-result.json`.
Auth bleibt unverändert auf `inboxstride-auth:9.3.8-42162fe`.

Vorherige Images: Produktion `mailhelp-production:9.5.3-worktree-1198d94d`,
Demo und `kunde` `mailhelp-production:9.5.0-ddaf5a1`. Kein Fremdstand überschrieben;
private Konfiguration, Volumes, Zertifikate und Rollen blieben erhalten.

Die vollständige lokale Python-Prüfung mit zwölf Workern bestand mit 7255 Tests,
einem Skip und 100 % Zeilen-/Branch-Abdeckung; anschließend fünf getrennte
Lasttests bestanden. Die danach getrennt ausgeführte Browsersuite mit sechs
Workern: 1045 bestanden, 234 vorgesehene Skips, vollständige Abdeckung aller elf
überwachten JavaScript-Dateien. Ruff und mypy fehlerfrei. Paketbau und Hilfeindex
mit Versionsstand 9.6.1 geprüft.

Konsistente Rückkehrsicherungen vor dem Wechsel: alle vier Container kontrolliert
angehalten und anschließend wieder gestartet; Verzeichnisse root/0700, Archive
0600. Satzkennung `20261210T061412Z`, jeweils mit `deployment.json`:

| Ziel / Verzeichnis unter `/opt/mailhelp/backups/` | Archiv | SHA-256 |
| --- | --- | --- |
| `upgrade-9.6.1-20261210T061412Z` | `production-runtime.tar.gz` | `01dd6cf7b58eddcfc8df9bbe81f610f1fdfe5ce8b3507b57b3dcb83286b009dd` |
| gleicher Satz | `demo-runtime.tar.gz` | `5a47b6f1d4ded25f1ffeb445cdee44416043353e414a1dcc97fea1b5b67e352b` |
| `kunde-upgrade-9.6.1-20261210T061412Z` | `mailhelp-kunde.tar.gz` | `9a13450c1a9fe39b5bb53c73eb92c758787bb8da87af1b280fc0872d00a13214` |
| `auth-host-maintenance-9.6.1-20261210T061412Z` | `auth-state-and-compose.tar.gz` | `39178df7bac310c00515a7f84f7c6eafc34aa619b78667c1885475109f23cf3c` |
| gleicher Satz, Geheimnisse getrennt | `auth-secrets-separate.tar.gz` | `bfb52ccf75b408f158560a6a8906a4dc504c008037ac140fdc5095173cc554ed` |

Hostpflege: `apt-get update` und `apt-get upgrade -y` erfolgreich ausgeführt,
inklusive phasenweise angebotener Updates. Sieben Pakete aktualisiert, danach
keine ausstehenden Upgrades oder Holds: `apt`/`libapt-pkg7.0` auf 3.2.2ubuntu0.1,
`tar` auf 1.35+dfsg-4ubuntu0.5, `libdrm-common`/`libdrm2`/`libdrm-amdgpu1` auf
2.4.134-3~ubuntu0.26.04.1 und `libpopt0` auf 1.19+dfsg-2ubuntu0.26.04.1.
Die schon vor Beginn vorhandene Neustartanforderung betraf unter anderem libc6,
Kernel und dbus. Backup-Timer für das Wartungsfenster angehalten, Container
kontrolliert gestoppt und Host neu gestartet. Danach Kernel `7.0.0-48-generic`
statt 7.0.0-44, `/var/run/reboot-required` nicht vorhanden, Swap aktiv.
Docker 29.1.3, Compose 2.40.3 und nginx 1.28.3 bestätigt; `nginx -t` erfolgreich
und laufender Master verwendet `/usr/sbin/nginx` ohne gelöschtes Binary.
`certbot/certbot:v5.10.0` erneut abgerufen, Digest
`sha256:c5698da859429ccee0fcc299a8000368198222d1f9e789ab6e388b491e8ce06d`.
Hostprotokolle: `/opt/mailhelp/uploads/apt-961.log` und `host-update-961.log`.

Bereitstellung reproduzierbar: Dateien des geprüften Git-Stands über eine
Positivliste ohne private `.env`, Schlüssel oder Laufzeitdaten archivieren,
SHA-256 von Archiv und jeder Datei auf dem Host prüfen; Image mit
`docker build --pull -t mailhelp-production:9.6.1 /opt/mailhelp/releases/9.6.1`
bauen. Vor Umschalten im isolierten Container Version/Hilfe und die vorhandene
Produktionseinstellung mit schreibgeschütztem Config-Mount und `--check` prüfen.
In den drei vorhandenen Compose-Dateien nur Image und den Produktions-Buildpfad
aktualisieren, `docker compose ... config --quiet` ausführen und die Dienste mit
`up -d --no-build --no-deps` neu anlegen. Projekte und Dienstnamen stehen im
Serverhandbuch. Testaccount-Vorlage mit `mailhelp-trial set-image
mailhelp-production:9.6.1` aktualisiert; weiterhin keine bestehenden Testaccounts.

Der Docker-Smoke ohne Netzwerk verwendete ausschließlich temporäre synthetische
Daten: Einladung in der Ersteinrichtung erstellen/einlösen, Einmaligkeit, CSRF,
Kundenrolle und verweigerte Betreiberverwaltung; PDF im separaten Prozess mit
bytegenau eingebettetem Originalanhang, Laden nach Service-Neustart und Sperre
für fremde/entzogene Sitzungen. Keine echten Kundeneinladungen erzeugt oder
verschickt, keine Kalender-/AufgabenÄnderung ausgelöst.

Live-Prüfung: HTTPS-Health von Produktion, Demo, `kunde` und Auth jeweils 200;
Anmeldeseiten und neue öffentliche Einladungsseite erreichbar, Einladungs-JavaScript
ausgeliefert und `Cache-Control: no-store` geprüft. Der PDF-Bereich der Produktion
verlangt Anmeldung. `kunde` befindet sich weiterhin in der offenen Ersteinrichtung;
PDF-Berichte sind dort erst im Normalbetrieb verfügbar. Container laufen mit
9.6.1 ohne OOM oder neue Docker-Restarts. nginx, Formulardienst und Swap aktiv.

Landing-Abgleich mit `python -m devtools.landing_release compare` gegen den
veröffentlichten Hashbestand: LANDING_AKTUELL. Keine Änderung an `landing/`;
Release `/opt/inboxstride/releases/20261202T082959Z-42162fe` bleibt aktiv.
Start-, Sprach- und Rechtsseiten über HTTPS geprüft.

Aufbewahrung nach erfolgreicher Prüfung: für Produktion/Demo die Sätze 9.4.0,
9.5.0 und 9.6.1 behalten; 9.2.3, 9.3.1 und 9.3.8 entfernt. Für `kunde` 9.4.0,
9.5.0 und 9.6.1 behalten; 9.3.4, 9.3.5 und 9.3.8 einschließlich ausschließlich
zugehöriger `compose.yaml.before-<version>` entfernt. Für Auth 9.3.1, 9.3.8 und
den neuen vollständigen Hostwartungssatz behalten; 9.2.3 entfernt. Die Archive
der behaltenen Sätze wurden vollständig geöffnet und gelesen; aufgelöste Pfade
vor dem Löschen gegen `/opt/mailhelp/backups` geprüft, keine Symlinks verfolgt.
Einzelkennungen: `/opt/mailhelp/uploads/retention-961.json`. Spezialsicherungen,
aktive Releases, benötigte Images, tägliche Backups und Landing-Sicherungen
blieben erhalten.

Rückkehr: zunächst Dienste kontrolliert stoppen. Compose-Dateien aus dem oben
genannten 9.6.1-Vorab-Sicherungssatz wiederherstellen und mit den dokumentierten
vorherigen Images starten; die Images sind erhalten. Anwendung ignoriert beim
Rückwechsel neue Einladungs-/PDF-Zustandsdateien. Laufzeitdaten nicht pauschal
zurücksetzen: bereits erfolgte Aktionen und aktuelle Idempotenzdaten erhalten.
Nur bei nachgewiesenem Datenfehler die getrennte, konsistente Wiederherstellung
nach Serverhandbuch anwenden. Hostpakete separat behandeln; ein Anwendungsrollback
setzt den Kernel nicht zurück. Anmeldedienst musste nicht zurückgesetzt werden.

Serverhandbuch, Betriebsnachweis und Vorlagen in Git erfasst und die geheimnisfreie
Serverkopie unter `/opt/mailhelp/server-docs` mit Dateiprüfsummen synchronisiert.
Backup-Timer anschließend wieder aktiv; die Serverkopie ist weiterhin Bestandteil
des täglichen Dropbox-Backups. Private Archive und Zugangsdaten sind getrennt
vom Dokumentationsbestand gesichert.

Getrennte fehlgeschlagene Vorprüfungen: Ein früher Quelltransfer hatte zunächst
nicht zum neu erzeugten Manifest gepasst; die SHA-Prüfung brach vor Imagebau und
LaufzeitÄnderung ab. Der erste 9.6.1-Rollout bestand die allgemeinen Health-Checks,
zeigte aber in der noch offenen Kunden-Ersteinrichtung einen Einladungslink auf
eine nicht registrierte Route (404). Dies war kein gültiger Abschlusszustand.
Ein Regressionstest reproduzierte den Fehler vor dem Fix; anschließend wurden
Routen für die Ersteinrichtung ergänzt, Betreiberrechte explizit geprüft und die
vollständigen Prüfungen sowie der korrigierte Rollout erfolgreich wiederholt.

Erster erneuter Browserlauf: 1044 bestanden, 234 übersprungen, ein Fehler beim
Hover auf den vorhandenen Diagramm-Tooltip (Hinweistext fing den Mauszeiger ab).
Der gezielte Wiederholungslauf desselben Desktop-Falls bestand unverändert.
Der zweite Gesamtlauf hatte einen anderen Fehler beim Laden einer Hilfschat-Datei
in Chromium (ERR_NO_BUFFER_SPACE); auch dieser mobile Einzelfall bestand
unverändert im gezielten Wiederholungslauf. Rund 14 GiB freier Host-RAM und
keine liegen gebliebenen Firefox-/WebKit-Prozesse festgestellt; fremde Browser
wurden nicht geschlossen. Abschließend bestand die vollständig wiederholte
Browsersuite mit 1045 Fällen und 100 % JavaScript-Abdeckung. Keine Abschwächung
oder Ausschaltung der Prüfung, keine Anwendungsänderung wegen dieser Einzelfehler.

## Swap-Puffer eingerichtet und Bericht fortgesetzt (04.12.2026)

Der Nutzer hat den zuvor vorbereiteten 1-GiB-Swap-Puffer ausdrücklich
freigegeben. Vorprüfung um 04:39 UTC: 1805 MiB RAM, kein Swap, 5,3 GiB frei
auf `/`; der Bericht war weiterhin bei 1923 gelesenen Mails und 1812 Aufrufen
nach Neustart pausiert. Produktion lief unverändert auf
`mailhelp-production:9.5.3-worktree-1198d94d`; letzter Containerstart 02:31:03 UTC,
RestartCount 0. Keine neue Anwendungsversion und kein Deployment.

Umsetzung um 04:40 UTC: Original-fstab unter
`/opt/mailhelp/backups/swap-20261204T044020Z/fstab.before` mit bisherigen Rechten
gesichert; `setup.json` hält Pfade, Größe, Freigabe und Vorher-/Nachher-Prüfsummen
fest. Reguläre Datei `/swapfile-mailhelp` mit exakt 1073741824 Bytes angelegt,
root/0600 gesetzt, `mkswap` und `swapon` erfolgreich ausgeführt. Genau ein Eintrag
`/swapfile-mailhelp none swap sw 0 0` wurde der vorhandenen fstab atomar hinzugefügt.
Vorheriger Inhalt war bis zur Übernahme unverändert. `findmnt --verify` vor und
nach der Übernahme: keine Parse-/Validierungsfehler; der Hinweis auf die reguläre
Swapdatei ist erwartbar. `systemctl daemon-reload` ausgeführt; die generierte
Swap-Unit ist geladen und aktiv. `swapon --show` und `free -m` bestätigen
1023 MiB nutzbaren Swap (Dateigröße 1 GiB); danach 4,3 GiB frei auf `/`.

Bericht um 04:41 UTC mit gültiger HTTPS-Sitzung, CSRF, aktueller Version und
neuem Idempotenzschlüssel bei unverändertem Fortschritt fortgesetzt: Status
`running`, Version 6. HTTPS-Health bestätigt. Erste Nachkontrolle um 04:41:52 UTC:
Status weiterhin `running`, 1813 Aufrufe; 765 MiB Swap genutzt, rund 859 MiB RAM
verfügbar, kein zusätzlicher Containerstart. Der Puffer wird tatsächlich genutzt.
Weitere Kontrolle um 04:44:48 UTC: 1957 gelesene Mails, 1845 KI-Aufrufe, Status
`running`; rund 501 MiB Swap genutzt und 520 MiB RAM verfügbar. Seit Einrichtung
kein Docker-OOM-Ereignis, RestartCount unverändert 0. Die bisherigen Ergebnisse
und der Aufrufverbrauch blieben erhalten.
Die Behebung des hohen Anwendungsspeicherverbrauchs wird damit nicht behauptet.
Eine Bootprobe wurde nicht durchgeführt; die dauerhafte Aktivierung ist durch
den geprüften fstab-Eintrag und die geladene aktive systemd-Unit vorbereitet.

Rückkehr: aktuellen Swapverbrauch und verfügbaren RAM vergleichen; bei zu wenig
RAM zuvor Verbraucher kontrolliert anhalten. Swap nicht unter Speicherdruck
abschalten. Danach `swapoff /swapfile-mailhelp`, Inaktivität prüfen, ausschließlich
den eigenen fstab-Eintrag entfernen oder die Sicherung ohne Überschreiben späterer
Änderungen übernehmen, validieren und systemd neu laden. Erst dann die verifizierte
reguläre Swapdatei entfernen. Dienste, HTTPS und gegebenenfalls authentifiziert
fortgesetzten Bericht prüfen. Serverhandbuch und geheimnisfreie Vorlage sind
aktualisiert; die Kopie unter `/opt/mailhelp/server-docs` bleibt im täglichen
Backup. Der Arbeitsstand ist ohne Commit-/Push-Auftrag noch nicht in Git gesichert.
Die Dokumentations-/Hilfebestandsprüfungen sind bestanden. Ein zusätzlich
ausgeführter Lokalisierungsinventartest fand separat einen veralteten
Inventarschlüssel der gleichzeitig vorhandenen Berichtstabellenänderung;
dieser Befund betrifft nicht die Swap-Einrichtung und bleibt gesondert offen.

## Speichermangel nach dem Budgetupdate (03.12.2026)

Die spätere Schlusskontrolle fand den Bericht pausiert mit der regulären
Neustartmeldung, 1923 gelesenen Mails und 1812 KI-Aufrufen. Die Budgetgrenze
5472 war nicht erreicht. Docker-Ereignisse belegen um 21:11:03 UTC einen OOM,
danach Exit 137 und automatischen Neustart um 21:11:04 UTC (RestartCount 1).
Kernelmeldungen im ausdrücklich auf UTC eingegrenzten Zeitfenster bestätigen
globalen Speichermangel und die Beendigung von Mailhelp mit rund 1 GiB RSS.
Keine Anwendungsfehlermeldung wurde vor dem Prozessabbruch protokolliert.

Lesender Ressourcenbefund: rund 1805 MiB RAM, kein Swap, 4,8 GiB freier
Root-Dateisystemplatz. Nach Neustart belegte Produktion rund 371 MiB, Demo
87 MiB, `kunde` 82 MiB und Auth 39 MiB. Bericht und Aufrufzähler bleiben
erhalten; die neue Version und die wirksame Budgetregel sind weiterhin aktiv.
HTTPS-Health ist erreichbar, der Bericht bleibt bis zur Abhilfe pausiert.
Der frühere Laufnachweis bei 1904 Mails beschreibt die erfolgreiche erste
Nachkontrolle vor diesem OOM und ist kein Nachweis einer stabilen Wiederaufnahme.

Vorbereitet ist ein zusätzlicher 1-GiB-Swap-Puffer mit root/0600 und einem
fstab-Eintrag, einschließlich Sicherungs-, Prüf- und Rückkehrschritten in
`ops/server/swap.example.txt`. Die automatische Freigabeprüfung lehnte die
Ausführung ab, weil diese zusätzliche dauerhafte Hoständerung nicht ausdrücklich
vom Nutzer autorisiert war. Der abgelehnte Befehl wurde nicht ausgeführt:
keine Swapdatei angelegt und keine fstab geändert. Die damals ausstehende
Nutzerfreigabe und Umsetzung vom 04.12.2026 sind im späteren aktuellen
Betriebsstand oben dokumentiert.
Es wird kein behobener Speicherfehler behauptet und der Bericht nicht wiederholt
ohne Abhilfe gestartet. Der Vorschlag puffert Speicherspitzen; eine Untersuchung
des hohen Anwendungsspeicherverbrauchs bleibt davon getrennt.

## KI-Aufrufbudget für Tätigkeitsberichte (03.12.2026)

Seit 21:08 UTC läuft Produktion auf `mailhelp-production:9.5.3-worktree-1198d94d`.
Bereitgestellt wurde ein geprüfter Arbeitsstand auf Basis `0c5d4205`, ohne neuen
Commit oder Push. Quellarchiv auf dem Server:
`/opt/mailhelp/uploads/mailhelp-9.5.3-worktree-1198d94d.tar.gz`, SHA-256
`1198d94df6589c75b6835b7989b066c439aceb93338acb38592ccbccadd35481`.
Das benachbarte `source-9.5.3-worktree-1198d94d.json` enthält die Prüfsummen
aller 765 Quelldateien. Archiv und jede extrahierte Datei wurden abgeglichen.
Das erste Vorabimage `9.5.3-worktree-d57fbbf5` wurde nur offline geprüft und
nach Dokumentationskorrekturen durch den genannten Stand ersetzt, nie aktiviert.

Die Produktionskonfiguration enthält weiterhin `max_mails: 5000`; geändert wurde
nur `activity_report.max_llm_calls` von 3000 auf 7500. Tatsächlich gelten je
Bericht höchstens 1,5 Aufrufe pro gezählter Mail innerhalb der Mailgrenze,
abgerundet, maximal 7500. Kleinere konfigurierte Aufrufgrenzen gelten weiterhin.
Neustart und Fortsetzen setzen den Verbrauch nicht zurück. Relevanzprüfung,
Terminsuche, Reparaturen und nachgeforderte Extraktionen nutzen dasselbe Budget.

Prüfungen vor Aktivierung:

- Regression vor Umsetzung reproduziert: vier neue Grenzfälle schlugen mit dem
  alten Programm fehl. Danach 121 gezielte Berichts-/Webtests bestanden.
- Vollständige Python-Prüfung mit `python -m devtools.check full --workers 12`:
  7216 Tests bestanden, ein plattformbedingter Skip, 100 % Zeilen und Branches
  (46466 Anweisungen, 12998 Branches). Der erste Lauf fand fünf korrigierte
  Dokumentations-/Inventarfehler. Beim abschließenden getrennten Lastlauf lag
  eine Messung bei 511 ms statt unter 500 ms; isolierte Wiederholung aller
  vier Lasttestdateien: fünf Tests bestanden, betreffender Median 448 ms.
- Browsersuite mit sechs Workern getrennt von Python ausgeführt: 1022 bestanden,
  234 vorgesehene Skips; zwölf Fälle scheiterten zunächst am fehlenden WebKit,
  zwei an einem Ressourcen-/Hoverfehler. Nach WebKit-Installation alle 14
  betroffenen Fälle mit derselben Suite und `--lf` bestanden. Die echten
  Abdeckungsdaten aller sechs Worker des vollständigen Laufs wurden mit dem
  unveränderten Harness zusammengeführt: 100 % aller Blöcke der zehn Skripte.
  Kein Test und kein Abdeckungsbereich ausgeschlossen. Eigene Temp-/Cachepfade
  umgingen ausschließlich einen Zugriffsfehler des vorhandenen Windows-Temppfads.
- Ruff ohne Befund; Mypy für alle 464 Quelldateien ohne Befund. Neues Image
  ohne Netz gegen schreibgeschützte Runtime geprüft: Konfiguration gültig,
  Version 9.5.3, errechnete Berichtsgrenze 5472 für 3648 Mails.

Hostprüfung: `apt-get update` und `apt-get upgrade -y` erfolgreich; keine Pakete
aktualisiert. `libdrm-amdgpu1`, `libdrm-common` und `libdrm2` bleiben durch die
Ubuntu-Phasenverteilung zurückgestellt, keine manuellen Holds. Log:
`/opt/mailhelp/uploads/host-update-9.5.3-20261203T202728Z.log`.
Docker 29.1.3, Compose 2.40.3, nginx 1.28.3; Konfiguration gültig, Dienst aktiv,
laufendes nginx-Binary `/usr/sbin/nginx`, kein `/var/run/reboot-required`.
Basisimage `python:3.12.16-slim` und `certbot/certbot:v5.10.0` geprüft/geholt.
Landing-Abgleich gegen das veröffentlichte Release mit
`python -m devtools.landing_release compare` erfolgreich: keine Abweichung,
kein neues Landingpage- oder Rechtstextrelease erforderlich.

Aktivierung: ausschließlich Produktionsdienst gestoppt, Compose sowie vollständige
Runtime konsistent unter
`/opt/mailhelp/backups/production-report-budget-9.5.3-20261203T210811Z`
gesichert; `gzip -t` und lesbare Tar-Struktur bestätigt. Konfiguration atomar mit
bisherigen Eigentümer-/Dateirechten geändert, mit neuem Image validiert,
Compose-Image und Buildkontext angepasst, `config --quiet` bestanden und Dienst
mit `up -d --no-build --no-deps mailhelp` gestartet. HTTPS-Health meldet `ok`;
Version 9.5.3 und wirksame Grenze 5472 im laufenden Image bestätigt.
Der bisher laufende Bericht wurde mit gültiger Sitzung, CSRF, aktueller Version
und Idempotenzschlüssel bei 1899 gelesenen Mails fortgesetzt. Nachkontrolle:
1904 gelesene Mails, 1795 Aufrufe, Status `running`; Fortschritt erhalten.
Demo, Kundeninstanz und Auth wurden nicht umgestellt.

Rückkehr: Produktionsdienst stoppen, `production-compose.yaml` aus diesem
Sicherungssatz übernehmen, Aufrufgrenze auf 3000 zurücksetzen, validieren und
9.5.0 starten. `production-config.yaml` nur vollständig zurückspielen, wenn keine
späteren Konfigurationsänderungen überschrieben werden. Der JSON-Zustand bleibt
kompatibel; keine Laufzeitdaten über neuere Bearbeitungen zurückspielen.
Nach Neustart gegebenenfalls über die authentifizierte Berichtsaktion fortsetzen.

Serverhandbuch, Betriebsnachweis DE/EN und betroffene Vorlagen unter
`/opt/mailhelp/server-docs` synchronisiert: 31 Dateien übertragen, alle 40
Dateiprüfsummen im Manifest verifiziert. Produktions-Compose-Vorlage mit
`config --quiet` gültig; Aufnahme des Dokumentationspfads in die aktive
Backup-Konfiguration bestätigt. Der lokale Stand
einschließlich dieser Nachweise ist noch nicht committed/gepusht; das Quellarchiv
und die Serverkopie ersetzen die ausstehende Git-Sicherung nicht.

## Produktionsgrenze für Tätigkeitsberichte auf 5000 Mails erhöht (03.12.2026)

Auf ausdrücklichen Nutzerauftrag `activity_report.max_mails` in
`/opt/mailhelp/runtime/config.yaml` von 2000 auf 5000 erhöht. Der semantische
YAML-Vergleich bestätigt ausschließlich diese Änderung; `max_llm_calls` bleibt
3000. Produktion weiterhin Mailhelp 9.5.0, Image `mailhelp-production:9.5.0-ddaf5a1`.
Keine neue Version und kein Deployment; Demo und Kundeninstanz unverändert.

- Private Sicherung mit erhaltenen Rechten:
  `/opt/mailhelp/runtime/config.yaml.before-report-5000-20261203T193314Z`.
- Den einzelnen Wert ersetzt, atomar mit bisherigen Eigentümer-/Dateirechten
  gespeichert und im laufenden Produktionscontainer mit dem Settings-Modell
  validiert (geprüfter Wert: `max_mails=5000`). Danach ausschließlich
  `docker restart --timeout 45 mailhelp-update-mailhelp-1`.
- Der laufende Bericht pausierte regulär beim Neustart mit 688 bereits
  gelesenen Mails. Über lokale Hostkopplung, reguläre HTTPS-Anmeldung und die
  Berichtsaktion `resume` mit gültiger Sitzung, CSRF, aktueller Version und
  Idempotenzschlüssel fortgesetzt: Status `running`, Version 3, 688 gelesene
  Mails beim Fortsetzen; HTTPS `/health` meldet `ok`.
- Separater fehlgeschlagener Versuch: Die Anmeldung per Loopback-URL mit
  abweichendem Hostheader scheiterte mit HTTP 403; dabei wurde der Bericht
  nicht fortgesetzt. Anschließend über den regulären HTTPS-Host erfolgreich
  angemeldet und fortgesetzt. Keine Sicherheitsprüfung abgeschaltet.

Rückkehr: nur `activity_report.max_mails` auf 2000 zurücksetzen, Modellvalidierung
wiederholen und Produktionscontainer neu starten. Alternativ die private
Sicherung nur dann vollständig zurückspielen, wenn seitdem keine weiteren
Konfigurationsänderungen erfolgt sind. Berichtsfortschritt nicht zurücksetzen;
nach Neustart gegebenenfalls authentifiziert fortsetzen. Die KI-Aufrufgrenze
bleibt unabhängig von der erhöhten Mailgrenze bestehen.

Nachkontrolle: Der Bericht lief über den gespeicherten Stand hinaus weiter
(712 gelesene Mails, 663 KI-Aufrufe). Anleitungen und neue geheimnisfreie Vorlage
unter `/opt/mailhelp/server-docs` synchronisiert; alle 37 Dateiprüfsummen im
Manifest verifiziert. Die aktive Backup-Konfiguration enthält diesen Pfad
weiterhin ausdrücklich. Dieser Dokumentationsstand wird ohne
Commit-/Push-Auftrag lokal vorbereitet und ist noch nicht in Git gesichert.

Für Serveränderungen gilt zusätzlich die Dokumentationspflicht aus [AGENTS.md](../AGENTS.md):
Nach nachgewiesen erfolgreicher Einrichtung, Änderung oder Reparatur den bestätigten
Istzustand, reproduzierbare Schritte, betroffene Versionen, Prüfungen und das
Rückkehrverfahren vor Abschluss der Arbeit nachführen. Das gilt auch für DNS, nginx,
TLS, Container, systemd, Firewall, Dateirechte, Sicherung und OAuth-Konfiguration.
Fehlversuche und zurückgenommene Änderungen als solche kennzeichnen, nicht als
gültige Einrichtung übernehmen. Geheimnisse bleiben außerhalb von Git.

[Serverhandbuch](Serverhandbuch.md) und geheimnisfreie Vorlagen unter `ops/server/`
führen den bestätigten Bestand und die Neuaufbau-/Wiederherstellungsanleitung zusammen.
Der dokumentierte Ablauf ersetzt keine durchgeführte Wiederherstellungsprobe;
hier bleiben die historischen Betriebsnachweise erhalten. Lokale Notizen oder nur
auf dem Server gespeicherte Konfigurationen ersetzen keine Git-Sicherung.

## Wiederkehrende Verarbeitungsfehler

Für die gezielte Wiederaufnahme einer durch den Datum-/Uhrzeitfehler pausierten
Terminantwort ab 8.1 gilt folgender Betreiberablauf:

1. Anwendung geordnet beenden und den Datenbestand konsistent privat sichern.
   Mail-ID, Vorschlags-ID, aktuelle Version, beantwortete Frage und gespeicherte
   normalisierte Antwort abgleichen. Kein allgemeines Zurücksetzen pausierter Vorgänge.
2. Mit geprüfter neuer Anwendung schreibfrei vorprüfen:
   `python -m devtools.recover_revision --data data/production --mail <Mail-ID> --proposal <Vorschlags-ID> --version <Version> --timezone Europe/Berlin`.
   Den tatsächlichen Datenpfad und die konfigurierte Zeitzone verwenden. Die Antwort
   muss ein eindeutig normalisiertes Datum mit vierstelligem Jahr enthalten.
3. Nur nach erfolgreicher Vorprüfung denselben Befehl mit `--apply` ausführen. Das
   Werkzeug prüft Version und Zustand erneut unter Sperre und setzt nur diese Antwort
   auf `retry_required`; Antwort und Herkunft bleiben erhalten. Kein LLM-Aufruf und
   keine Kalender-/Todoist-Anlage werden dabei ausgeführt.
4. Anwendung starten. Genau eine Nachfolgeversion, richtige lokale Beginnzeit,
   verarbeitete Antwort und verbleibende Endfrage prüfen. Wiederholen darf keine
   zweite Version erzeugen. Bei erneutem Fehler begrenzt pausiert lassen; der
   Vertragscode allein ist kein hinreichendes Auswahlkriterium.
5. Rückkehr vor dem erneuten Start: bei weiterhin gestoppter Anwendung den
   konsistenten gesicherten Datenbestand wiederherstellen. Nach Verarbeitung keine
   ältere Sicherung über neuere Schreibnachweise legen. Ein fehlendes Terminende
   weiter vom Nutzer klären lassen; es wird nicht geraten.

Mailhelp versucht dasselbe Fehlerbild je Mail höchstens fünfmal. Die Pausen zwischen
den Versuchen betragen 1 Minute, 5 Minuten, 30 Minuten und 2 Stunden. Danach bleibt die
Mail gespeichert und wird nicht weiter automatisch aufgenommen. Dauerhafte Fehler
werden sofort aufgegeben. Anbieterlimits setzen nur ihre eigene Wartezeit.
Der Status nennt Schritt, Beginn, Versuchszahl und nächsten Versuch. Telegram meldet
das Aufgeben einmal, mit dem Link zur Mail bei aktivierter Weboberfläche.

`logging.verbose: false` reduziert Routinezeilen: unveränderte Ordnerzahlen stündlich,
ein Abschluss je Telegram-Abfrage, Webanfragen nur bei Fehler oder über einer Sekunde.
Der erste Stacktrace bleibt vollständig, Wiederholungen erscheinen alle 15 Minuten
mit Zähler. „Ausführliches Protokoll“ aktiviert Einzelmeldungen nach dem Neustart;
vollständige LLM-Inhalte benötigen weiterhin ihre eigenen Schalter.
Das synthetische Tageslimit beträgt 2 MB bei unveränderten Rotationsgrenzen.

Neue Zustände enthalten optionale Wiederholungsfelder. Beim Rückwechsel auf eine
ältere Version müssen diese im aktuellen Zustand kompatibel entfernt werden.
Eine alte Sicherung ersetzt niemals unbesehen später bestätigte Schreibresultate.

## Starten, prüfen, beenden

| Befehl oder Seite | Wirkung |
| --- | --- |
| `mailhelp --check --config-directory .` | prüft die Konfiguration ohne Netzwerkzugriff |
| `mailhelp --check-access --config-directory .` | prüft alle Zugänge lesend |
| `mailhelp --config-directory .` | startet den Dienst |
| **Einstellungen → Mailhelp neu starten** | kontrollierter Neustart; gespeicherte Änderungen werden wirksam |
| **Einstellungen → Mailhelp beenden** | Dienst anhalten |

Pro Datenverzeichnis läuft nur eine Instanz. **Konfiguration neu laden** wechselt Verbindungen
ohne Prozessneustart.

## Speichern, Aktivieren, Neuladen und Neustart

| Schritt | Was geschieht | Wann wirkt es |
| --- | --- | --- |
| Speichern | Geänderte Einstellungen eines Abschnitts werden nach der Prüfseite („Änderungen prüfen“) gemeinsam in `config.yaml` geschrieben. Die Seite zeigt „gespeichert, noch nicht aktiv“, bis sie wirken. | – |
| Im laufenden Betrieb übernehmen | Einstellungen wie Abrufintervall, Aufbewahrung, Messung, persönliche Angaben, Benachrichtigungen, Termindauern, Vorschlagsabgleich, Entwürfe und Briefings übernimmt Mailhelp selbst. | an der nächsten sicheren Stelle, ohne Neustart |
| Aktivieren | Postfächer, IServ-Konten und Zielprofile werden auf ihren Seiten als Entwurf gespeichert und erst nach erneuter ausdrücklicher Bestätigung aktiviert (**Entwurf übernehmen**, **Verbindung prüfen und Postfach aktivieren**). | zwischen zwei Mailzyklen |
| Konfiguration neu laden | **Konfiguration ausdrücklich neu laden** übernimmt Themen, Prompts, Postfächer, Zugangsdaten und Zielprofile, nachdem unfertige Analysen abgeschlossen sind. | am nächsten sicheren Zeitpunkt, ohne Prozessneustart |
| Neustart | **Mailhelp neu starten** beendet den Dienst kontrolliert und startet ihn neu; alle übrigen gespeicherten Einstellungen sowie Web-Zugang und Datenverzeichnis werden wirksam. | sofort nach dem Neustart |

Speichern oder Aktivieren legt nie Aufgaben oder Termine an; dafür ist immer die ausdrückliche
Bestätigung eines Vorschlags nötig.

## Demo-Instanz

`mailhelp --demo --config-directory <leeres Verzeichnis>` startet eine Demo mit 30 vorbereiteten
Beispielmails, ohne Postfach, Telegram, KI oder echte Ziele. Jede Besucherin und jeder Besucher
erhält über „Demo starten“ eine eigene Kopie für zwei Stunden; Bestätigungen werden nur simuliert.
Port und Hostnamen: `MAILHELP_DEMO_PORT`, `MAILHELP_DEMO_HOST`, `MAILHELP_DEMO_ALLOWED_HOSTS`.
Ein Verzeichnis einer normalen Installation lehnt die Demo ab und umgekehrt.

Starts sind auf 5 je Client und 60 insgesamt pro Stunde begrenzt. Hinter dem eigenen Reverse Proxy
`MAILHELP_DEMO_TRUST_PROXY=1` setzen, damit der Client aus `X-Forwarded-For` stammt (letzter Eintrag;
der Proxy muss seine Gegenstelle anhängen, wie nginx, Caddy und Traefik es tun); ohne Proxy die
Variable nicht setzen, sonst kann ein Besucher die Grenze mit einem erfundenen Kopf umgehen.
Besucher beantworten Rückfragen nur mit den vorbereiteten Beispielantworten und setzen über
„Demo neu starten“ ihre eigene Kopie zurück. Abgelaufene Kopien entfernt die Demo selbst.

Seit 8.8.5 zeigt die Demo die Kundenoberfläche (Kundennavigation, Einstellungsübersicht mit Infokarten für
Bereiche, die nur eine eigene Instanz bietet). Erreichbar sind nur Kundenrouten ohne Konten-, Einstellungs-,
Nachrichten- und KI-Funktionen; alles andere antwortet einheitlich mit 403 „In der Demo nicht verfügbar“, auch
`/status`, `/abgleich` und `/auswertung`. Rauchprüfungen nach einer Auslieferung prüfen deshalb `/`, `/offen`,
`/verbrauch` und `/einstellungen` einer gestarteten Demo. Beim ersten Start von 8.8.5 enden bestehende
Besuchersitzungen einmalig (sie hatten noch keine Rolle); Besucher starten die Demo neu.

### Demo im Docker-Container

```sh
MAILHELP_DEMO_ALLOWED_HOSTS=demo.example.org docker compose -f compose.demo.yaml up -d --build
```

`compose.demo.yaml` startet denselben Image-Einstiegspunkt mit `--demo` und dem eigenen Volume
`demo-daten`; `.env`, `config.yaml`, Daten und Logs der normalen Instanz werden nicht eingebunden.
Beide Instanzen laufen unabhängig, auch gleichzeitig. Das Netz `mailhelp-demo` ist intern, der
Container erreicht also kein Internet. Das ist die zweite Schutzschicht: Die Demo erzeugt ohnehin
keine Clients für Postfach, Telegram, KI oder Ziele.

Der HTTPS-Proxy für die Demo-Subdomain tritt dem Netz `mailhelp-demo` bei und leitet an
`mailhelp-demo:8765` weiter. Ein internes Netz kann keinen Port auf dem Host veröffentlichen. Läuft
der Proxy auf dem Host (etwa Tailscale Serve), braucht der Dienst ein normales Netz mit
`127.0.0.1:<Port>:8765`; die Sperre des ausgehenden Verkehrs übernimmt dann eine Firewallregel für
das Demo-Netz (unter Linux in der Kette `DOCKER-USER`). `MAILHELP_DEMO_TRUST_PROXY` bleibt nur
gesetzt, solange ausschließlich der Proxy den Container erreicht.

Zurücksetzen der ganzen Demo: Container stoppen und das Volume `demo-daten` löschen; beim nächsten
Start ist das Verzeichnis leer und wird neu markiert.

### Sprach-Einstiege hinter dem Proxy (verifiziert am 18.11.2026 mit 7.8.1)

Seit 7.8.1 bedient Mailhelp `/de/`, `/en/` und `/sprache?wert=de|en` selbst. Die Antwort ist eine
Weiterleitung (303) zur Startseite mit dem Cookie `mailhelp_lang` (`Secure`, `SameSite=Lax`,
ein Jahr); ein ungültiger Wert ergibt 400. Der Proxy leitet diese Pfade deshalb unverändert weiter
und setzt weder Sprachcookie noch eigene Weiterleitung.

Umstellung einer bestehenden Proxy-Konfiguration:

1. Am Container ohne Proxy prüfen, dass `/en/` mit 303 und `Set-Cookie: mailhelp_lang=en` antwortet.
2. Die Konfigurationsdatei der Demo-Subdomain sichern.
3. Daraus die Zuordnungen für Sprachcookie und Cache-Header, die beiden `add_header`-Zeilen dafür
   und die Blöcke `location = /de/` und `location = /en/` entfernen.
4. `nginx -t` ausführen und nur bei Erfolg `systemctl reload nginx`; sonst die Sicherung zurückspielen.
5. Über HTTPS prüfen: `/en/` mit deutschem Browser zeigt die englische Startseite, `/de/` mit
   englischem Browser die deutsche; ein Demo-Start zeigt den passenden Beispielbestand.

Rückweg: die gesicherte Datei zurückkopieren, `nginx -t`, `systemctl reload nginx`. Ältere Versionen
vor 7.8.1 brauchen die Proxy-Weiterleitung, weil sie `/de/` und `/en/` nicht kennen.

### Server-Update mit Image (verifiziert am 18.11.2026, 7.7.6 → 7.8.1)

Produktive Instanz und Demo laufen als Compose-Projekte desselben Images. Das Update lief so:

1. Quellarchiv eines Commits erzeugen: `git archive <commit> Dockerfile README.md pyproject.toml
   requirements.lock src`; auf dem Server in ein eigenes Release-Verzeichnis `<version>-<commit>`
   entpacken und daraus das Image `mailhelp-production:<version>-<commit>` bauen.
2. Version im Image ohne Netz prüfen: `docker run --rm --network none --entrypoint python <image>
   -c "import mailhelp; print(mailhelp.__version__)"`.
3. Beide Compose-Dateien sichern, Image und Build-Pfad darin ersetzen und mit
   `docker compose config --quiet` prüfen.
4. Beide Container stoppen (Produktion mit 45 s Wartezeit), erst dann die Laufzeitverzeichnisse
   beider Instanzen als Archiv sichern; das ergibt einen konsistenten Stand.
5. Beide Container ohne Neubau starten, die Healthchecks abwarten und die Version im laufenden
   Container prüfen. Schlägt ein Schritt fehl, werden die gesicherten Compose-Dateien
   zurückgeschrieben und die vorherigen Container wieder gestartet.

Ergebnis am 18.11.2026: beide Healthchecks bestanden, Version 7.8.1 in beiden Containern, bestehende
Demo-Besucher wurden ohne Fehler übernommen. Rückweg: gesicherte Compose-Dateien zurückkopieren, die
gesicherten Laufzeitarchive bei gestoppten Containern zurückspielen und die Container mit dem
vorherigen, weiter vorhandenen Image starten. Zugangsdaten bleiben in der `.env` der Instanz und
werden weder ins Archiv des Quellstands noch ins Image übernommen.

Beobachtung nach dem Neustart: Google lehnte die Erneuerung des Kalenderzugangs ab (HTTP 400), weil
der Refresh-Token einer OAuth-App im Google-Status `Testing` nach sieben Tagen verfällt. Abhilfe ist
eine erneute Google-Anmeldung über die Weboberfläche; dauerhaft hilft die Umstellung der App auf den
Google-Status `In production`.

## Sicherung

Für eine konsistente Sicherung zuerst den Dienst kontrolliert beenden. Erst nach dem
vollständigen Ende die Dateien kopieren; anschließend Mailhelp wieder starten.

Zu sichern sind `config.yaml`, `.env`, `prompts.yaml`, die Themen-Dateien, das Datenverzeichnis
(`data_directory`, Zustände als lesbare JSON-Dateien) und bei Bedarf das Protokollverzeichnis.
`.env` enthält Zugangsdaten und gehört nicht in fremde Hände.

## Update

Nach dem Installieren einer neuen Version den Dienst neu starten. Stylesheet und Skripte werden
beim Start eingelesen. Jede Seite verweist mit einem Inhaltskürzel auf den passenden Stand jeder
Datei, auch wenn ein älterer Service Worker den ersten Aufruf übernimmt.

1. Mailhelp beenden. Unter Windows ist das Pflicht, sonst sperrt Windows die Programmdatei.
2. Konfiguration, `.env`, Prompts, Themen und Datenverzeichnis sichern (siehe Sicherung).
3. Neuen Stand holen und in derselben virtuellen Umgebung installieren:
   `python -m pip install -r requirements.lock` und `python -m pip install --no-deps -e .`.
4. `mailhelp --check --config-directory .` und danach starten.

Neue Einstellungen gelten mit ihrem Standard, ohne die eigene `config.yaml` umzuschreiben. Neue
Prompt-Schritte werden nicht still in eine eigene `prompts.yaml` eingefügt; der jeweilige
Release-Bericht beschreibt die Übernahme.

## Aufbewahrung

Mailinhalte, Verlauf, Diagnosedaten, Prüfnachweise und Lernprotokolle folgen den Fristen unter
`retention`; offene Vorgänge bleiben geschützt. Die Originalmails im Postfach werden nie gelöscht.

## Rückkehr zur Vorversion

Vor der Rückkehr zu einer Version vor 5.2.0 bei beendetem Dienst
`mailhelp --prepare-rollback --config-directory .` ausführen. Einzelheiten stehen im
Release-Bericht der jeweiligen Version.


## Web-Push ab 6.8.1

Die Einstellungen zeigen neun Prüfstufen für das angemeldete Gerät. Unter iOS
Mailhelp vom Home-Bildschirm als installierte Web-App über HTTPS öffnen.
Server-Push unter Einrichtung einschalten, gültigen VAPID-Kontakt eintragen und
neu starten. Anschließend das Gerät aktivieren. Fehlende Postfachkanäle lassen
sich nach einer ausdrücklichen, versionsgeprüften Vorschau ergänzen.

Ein Test-Push überträgt ausschließlich einen festen neutralen Typ. Anbieterannahme
und Geräterückmeldung sind getrennte Zustände; die sichtbare Systemmeldung muss
am Gerät geprüft werden. Nach Schlüsselwechsel oder 401/403 neu aktivieren.
429, 5xx und Netzwerkfehler bleiben wiederholbar. Eigene Änderungen und vor der
Aktivierung offene Vorschläge erzeugen keinen neuen Push. Abonnements, VAPID,
Aktivierungszeiten und Versionsherkunft im dauerhaften Datenverzeichnis sichern.
Einzelheiten: [Release 6.8](archiv/Release-6.8.md).

## Verifizierter Inboxstride-Serverstand vom 19. November 2026

Produktion und öffentliche Demo wurden um etwa 07:00 Uhr MEZ von 7.8.1 auf 7.9.3
aktualisiert. Quelle ist ausschließlich der committed Stand
`70f671b04b84b91c2ddaab4b2a63b4a567aabbb7`; Image
`mailhelp-production:7.9.3-70f671b`, Buildkontext
`/opt/mailhelp/releases/7.9.3-70f671b`. Das Image wurde auf dem Server gebaut und
vor Nutzung isoliert ohne Netzwerk auf die installierte Version geprüft.
Die vollständigen Python-/Browserprüfungen dieses Quellstands sind im
[Releasebericht 8.0, Zwischenstand 7.9.3](Release-8.0.md) nachgewiesen.

| Komponente | Aktiver Stand |
| --- | --- |
| Produktion | `mailhelp-update-mailhelp-1`, Compose-Projekt `mailhelp-update`, Datei `/opt/mailhelp/compose.setup.yaml`, nur Hostport `127.0.0.1:8765` |
| Produktionsdaten | `/opt/mailhelp/runtime` als Bind-Mount nach `/config`; eigene Konfiguration/Secrets bleiben erhalten |
| Demo | `mailhelp-demo-mailhelp-demo-1`, Projekt `mailhelp-demo`, Datei `/opt/mailhelp-demo/compose.yaml` |
| Demo-Daten | Eigenes Volume `mailhelp-demo-runtime`, keine Produktionsdateien oder Zugangsdaten |
| Demo-Netz | Internes `mailhelp-demo-isolated`, `172.30.86.0/28`, Container `172.30.86.2`; keine veröffentlichten Ports |
| Demo-Schutz | Schreibgeschütztes Root-Dateisystem, temporäres `/tmp`, keine Capabilities, `no-new-privileges`; 384 MiB RAM, 0,5 CPU, 128 Prozesse |
| Öffentlich | `https://stefan.inboxstride.de/` und `https://demo.inboxstride.de/` über bestehenden Host-nginx |

Geheimnisfreie, mit der tatsächlichen Compose-Konfiguration abgeglichene Vorlagen:
[Produktion](../ops/server/production.compose.example.yaml),
[Demo](../ops/server/demo.compose.example.yaml),
[Hinweise](../ops/server/README.md). Der zentrale OAuth-Dienst aus 8.0 ist weiterhin
nicht in Betrieb; 7.9.3 enthält nur dessen noch nicht angebundene Grundlage.

### Sicherung und Updateablauf dieses Releases

Die erfolgreiche Übernahme ist unter
`/opt/mailhelp/backups/upgrade-7.9.3-20261119T055857Z` gesichert und dokumentiert:

- `production-compose.yaml` und `demo-compose.yaml`: vorherige Compose-Dateien.
- `production-runtime.tar.gz`: konsistente Sicherung des angehaltenen Produktionsdienstes,
  Archivwurzel `production-runtime` einschließlich privater Konfiguration, Daten und Logs.
- `demo-runtime.tar.gz`: konsistente Sicherung des angehaltenen Demo-Volumes,
  Archivwurzel `demo-runtime`.
- `deployment.json` und `verification.json`: Übernahme- und Prüfnachweis ohne Tokenwerte.
  Der private Sicherungsordner hat Modus 0700 und liegt nicht im Webverzeichnis.

Reihenfolge: neues Image bauen; Demo anhalten und sichern; Konfiguration im neuen
Image ohne Netzwerk validieren; Demo umstellen und prüfen; Produktion anhalten und
sichern; Produktions-Compose auf das neue Image und den neuen Buildkontext umstellen;
Start, Version, Datenbindung und HTTPS prüfen. Die bestehenden Images bleiben erhalten.
Sicherung auf demselben VPS ersetzt keine verschlüsselte externe Katastrophensicherung.

Für die isolierte Konfigurationsprüfung benötigt auch `--check` einen beschreibbaren
Logpfad. Das Runtime-Verzeichnis bleibt schreibgeschützt; temporäres `/tmp` bereitstellen:

```sh
docker run --rm --network none --read-only \
  --tmpfs /tmp:size=16777216,mode=1777 \
  --mount type=bind,src=/opt/mailhelp/runtime,dst=/config,readonly \
  mailhelp-production:7.9.3-70f671b \
  --check --config-directory /config --log-directory /tmp/check-logs
```

Aufrufe auf internen IPs brauchen den richtigen Host-Kopf; eine Anfrage ohne ihn
kann korrekt mit HTTP 421 abgewiesen werden und ist kein Beleg eines Dienstfehlers:

```sh
curl --fail -H 'Host: demo.inboxstride.de' http://172.30.86.2:8765/health
curl --fail -H 'Host: stefan.inboxstride.de' http://127.0.0.1:8765/health
```

Zwei Vorversuche wurden vor der Produktionsumstellung kontrolliert zurückgenommen:
zunächst scheiterte die Prüfung am schreibgeschützten Logpfad, dann am fehlenden
Host-Kopf der Demo-Anfrage. Die vorherigen Container wurden jeweils wieder gestartet;
Runtime-Sicherungen wurden nicht über neuere Daten zurückgespielt. Diese Versuche
sind unter `upgrade-7.9.3-20261119T055527Z` und `upgrade-7.9.3-20261119T055636Z`
als zurückgenommen dokumentiert, nicht als aktiver Stand.

### Abnahme und Rückkehrgrenzen

Nachgewiesen: beide Container liefern 7.9.3, keine automatischen Neustarts; Demo-Health
ist `healthy`; öffentliche Health-/Anmeldeseiten liefern HTTPS 200. Die Demo-Einstiege
`/de/` und `/en/` liefern die richtige Sprache. Ein Socketversuch aus der Demo zu
einer externen Adresse scheitert; internes Netz und getrenntes Volume sind erhalten.
Produktionskonfiguration und Zugangsdaten stimmen per Prüfsumme mit dem Stand vor
dem Wechsel überein, bestehende Sitzungen und Ledger-Schreibnachweise sind erhalten.
Google Kalender, Todoist, Telegram, LLM und IServ meldeten beim Start bestätigten
Zugriff; bis zur Abnahme trat kein Anwendungsfehler auf. Landingpage, Datenschutz
und Nutzungsbedingungen blieben über HTTPS erreichbar. Keine Testtermine oder
Testaufgaben wurden angelegt; Produktiv-Neubewertungen wurden nicht ausgelöst.

Vor Umschaltung der Produktion kann auf die gesicherten Compose-Dateien und das
vorherige Image `mailhelp-production:7.8.1-ae4dcb9` zurückgekehrt werden. Nach Start
der neuen Produktion zuerst kontrolliert stoppen und Schema-/Schreibnachweise prüfen:
neue Felder oder inzwischen bestätigte Aktionen können eine blinde Rückkehr unsicher
machen. Eine alte Runtime-Sicherung niemals ungeprüft über den aktuellen Bestand
spielen; unklare externe Resultate vor jeder Wiederholung abgleichen. Eine eventuelle
Datenrückmigration gesondert prüfen. Der Stand 7.9.3 ist bei erfolgreicher Abnahme
die aktive Installation; die Altversion ist nur eine Rückkehrmöglichkeit.

## Tägliches Dropbox-Backup seit 19. November 2026

Erfolgreich eingerichtet: `mailhelp-dropbox-backup.timer` startet täglich um 03:30
Uhr in `Europe/Berlin` den zugehörigen systemd-Dienst. Nächster Termin bei Abnahme:
20.11.2026, 03:30 Uhr MEZ. Ziel ist der vom Betreiber freigegebene Dropbox-Ordner
`Backup/Mailhelpserver`; die Archive enthalten ausdrücklich auch Zugangsdaten und
haben auf Wunsch des Betreibers keine zusätzliche Backup-Verschlüsselung. Die
Übertragung erfolgt per HTTPS. Dropbox wurde einmalig vom Betreiber autorisiert.

Werkzeug: Rclone aus den Ubuntu-Paketquellen (installiert `1.60.1+dfsg-4ubuntu3.2`)
und das eigenständige Python-Werkzeug `devtools/server_backup.py`. Konfiguration und
private Dropbox-Verbindung liegen unter `/etc/mailhelp-backup/`, nur für root lesbar.
Einzelheiten, Umfang, Vorlagen, Kontrolle und Wiederherstellungsgrenzen stehen in
der [Dropbox-Backup-Anleitung](../ops/server/Dropbox-Backup.md).

Erste Sicherung: `mailhelpserver-20261119T130646Z.tar.gz`, 298.662.689 Bytes, mit
separater SHA-256-Datei. Dropbox-Upload und Inhaltsvergleich erfolgreich. Anschließend
wurde das Archiv aus Dropbox in ein privates Testverzeichnis zurückgeladen; Prüfsumme,
17.731 Archiveinträge und die testweise Dateiwiederherstellung von Konfiguration und
Zugangsdaten wurden geprüft. Das ist keine bereits durchgeführte vollständige
VPS-Wiederherstellung. Die Dienste wurden nur zur lokalen Archivierung angehalten
und vor dem Upload wieder gestartet. Produktion und Demo laufen weiterhin auf 7.9.3;
die Demo ist gesund, der Website-Formulardienst ist aktiv.

Eigene aktive Backupdateien im Dropbox-Ziel werden nach 14 Tagen, lokale nach zwei
Tagen beim nächsten erfolgreichen Lauf bereinigt. Dropbox-Versionshistorie und
wiederherstellbare gelöschte Dateien werden damit nicht endgültig gelöscht; die
vertragliche Kundendatenlöschung muss diese zusätzliche Ebene gesondert berücksichtigen.
Die Sicherung selbst schreibt keine Kalendertermine oder Aufgaben und versendet
keine Telegram-/E-Mail-Nachrichten.

Der neue Python-Code wurde mit synthetischen Diensten geprüft: neun Tests, 100 %
Zeilen- und Branch-Abdeckung; Ruff besteht. Die allgemeine Anwendungsversion und
die sonstigen laufenden 8.0-Arbeiten wurden für diese Servereinrichtung nicht deployed.
Vorlagen, Werkzeug und dieses Protokoll sind lokal zur Git-Erfassung vorbereitet;
Commit und Push erfordern einen eigenen Auftrag. Die private Rclone-Datei bleibt außerhalb von Git.

### Anleitungen zusätzlich auf dem Server

Seit 19.11.2026 liegt eine geheimnisfreie Kopie der aktuellen Dokumentation und
Servervorlagen unter `/opt/mailhelp/server-docs/`. Einstieg ist `INDEX.md`, gefolgt
von `docs/Betrieb.md` und `ops/server/Dropbox-Backup.md`. `manifest.json` enthält
Snapshot-Zeitpunkt, Quellcommit und SHA-256 der einzelnen Dateien; der Snapshot
kann noch nicht committeden Arbeitsstand enthalten und weist dies ausdrücklich aus.
Die erste Übertragung wurde mit 188 Dateiprüfsummen verifiziert.

Der Ordner ist eine verpflichtende Quelle in `/etc/mailhelp-backup/config.yaml`
und wird im TAR-Archiv unter `opt/mailhelp/server-docs/` gespeichert. Fehlt die
Dokumentkopie, scheitert der Backup-Vorlauf vor dem Anhalten der Dienste.
Nach erfolgreich geprüften Serveränderungen sind Git-Arbeitsstand und Serverkopie
gemeinsam zu aktualisieren; siehe `AGENTS.md`. Das vollständige Serverhandbuch ist
weiterhin ein Lieferumfang von 8.0; geplante Komponenten bleiben als geplant markiert.
Private Konfiguration, Tokens und Schlüssel liegen außerhalb der Dokumentkopie und
werden über die jeweiligen privaten Backupquellen gesichert.

### Präzisierung der 14-Tage-Backupbereinigung am 19.11.2026

Die aktive Regel zählt jetzt 14 Kalendertage in `Europe/Berlin`, einschließlich
des heutigen Tages. Beim erfolgreichen Lauf am 15. Tag werden alle eigenen Archive
und Prüfsummen des ersten Tages entfernt, auch wenn sie nachmittags statt zur
regulären Sicherungszeit entstanden sind. Beispiel: Am 03.12. entfallen Sicherungen
vom 19.11.; der 20.11. bis 03.12. bleibt erhalten. Sommerzeitwechsel werden korrekt
berücksichtigt. Es bleiben damit die Backups der letzten 14 Kalendertage, nicht
zwangsläufig exakt 14 Dateien bei zusätzlichen manuellen Sicherungen.

Die frühere Berechnung nach verstrichenen 24-Stunden-Perioden konnte die Löschung
eines späten Backups bis zum folgenden Lauf verzögern. Drei neue Regressionstests
reproduzierten dies vor der Korrektur (3 fehlgeschlagen); danach bestehen alle
13 Backup-Tests mit 100 % Zeilen- und Branch-Abdeckung. Die korrigierte Datei wurde
auf dem Server übernommen, der Tag-15-Fall dort ohne echten Löschzugriff geprüft.
Der vorherige Skriptstand bleibt unter `/opt/mailhelp-backup/server_backup-before-calendar-*.py`
erhalten. Zeitplan und Zugangsdaten wurden nicht verändert.

Die Bereinigung betrifft weiterhin nur den aktiven Dropbox-Zielordner nach einem
erfolgreichen Backup. Dropbox-Papierkorb/Versionshistorie und ein aufgrund von
Verbindungsfehlern ausgefallener Bereinigungslauf sind davon zu unterscheiden.

### Speicherbereinigung und IP-Zertifikat (19.11.2026)

Lesende Inventur vorab: Ubuntu 26.04.1 LTS, Kernel 7.0.0-34, Docker 29.1.3, Compose 2.40.3,
nginx 1.28.3, ufw installiert, aber inaktiv. Zertifikate stellt der Container
`certbot/certbot:v5.10.0` per Webroot `/var/www/mailhelp-acme` aus; je Domain erneuert ein
Skript unter `/usr/local/sbin/` aus `/etc/cron.d/` alle sechs Stunden und lädt nginx neu.

Speicher (mit Freigabe): Das Wurzeldateisystem war zu 92 % belegt (1,6 GB frei). Entfernt
wurden die Images `mailhelp-release:*` und `mailhelp-rollback:*`, `mailhelp-update-mailhelp:latest`,
`mailhelp-production` 7.0.16, 7.1.5 und 7.5.5, der gesamte Build-Cache (3,3 GB) sowie die
Sicherung `pre-6.2.5-20261114T080227Z` (4,5 GB). Danach 44 % belegt, 11 GB frei. Erhalten blieben
`mailhelp-production` 7.7.6, 7.8.1 und 7.9.3, das Image des gestoppten Altprojekts `mailhelp` mit
Volume, certbot und alle übrigen Sicherungen. Produktion und Demo liefen unverändert weiter.
Gelöschte Images lassen sich nur aus den Releasequellen neu bauen.

Das IP-Zertifikat für den direkten HTTPS-Zugang über die Serveradresse: Es war mit dem
Standalone-Verfahren und dem Kurzzeitprofil (sechs Tage) ausgestellt worden, hatte keine Erneuerung
und wäre am 20.11.2026 abgelaufen. Nach einem erfolgreichen Probelauf wurde es per Webroot neu
ausgestellt (gültig bis 26.11.2026); die Renewal-Konfiguration nutzt jetzt Webroot. Neu:
`/usr/local/sbin/renew-mailhelp-ip` und `/etc/cron.d/mailhelp-ip-cert-renew` (alle sechs
Stunden, Log `/var/log/mailhelp-ip-cert-renew.log`). Geprüft: `nginx -t`, ausgeliefertes
Zertifikat, Erneuerungs-Probelauf und HTTPS aller vier Sites. Rückkehr: die alte
Renewal-Datei liegt als Sicherung unter `/root/`; Skript und Cron-Datei lassen sich entfernen.

## Update auf 7.9.5 und zentraler Anmeldedienst (19.11.2026)

Quelle ist ausschließlich Commit `2073ef0` (`git archive` mit `ops/`), Release-Verzeichnis
`/opt/mailhelp/releases/7.9.5-2073ef0`. Auf dem Server gebaut: `mailhelp-production:7.9.5-2073ef0`
und aus `ops/auth/Dockerfile` `inboxstride-auth:7.9.5-2073ef0`. Prüfungen des Quellstands:
[Releasebericht 8.0, Abschnitt 7.9.5](Release-8.0.md).

### Anmeldedienst und auth.inboxstride.de

| Komponente | Stand |
| --- | --- |
| Container | `inboxstride-auth-auth-1`, Projekt `inboxstride-auth`, Datei `/opt/inboxstride-auth/compose.yaml`, Image-Tag in `/opt/inboxstride-auth/.env` |
| Schutz | Benutzer 65532, schreibgeschütztes Root-Dateisystem, keine Capabilities, `no-new-privileges`, Healthcheck `healthy` |
| Öffentlich | nur `127.0.0.1:8780`; nginx-Site `/etc/nginx/sites-available/auth.inboxstride.de` leitet ausschließlich `/auth/google/callback` und `/health` weiter |
| Intern | mTLS-Port 8443 nur im Docker-Netz `inboxstride-auth` (Alias `auth-intern`), nicht am Host veröffentlicht |
| Zustand | `/opt/inboxstride-auth/state` (Fernet-verschlüsselte Geheimnisse), Log `/opt/inboxstride-auth/logs/events.jsonl` |
| Geheimnisse | Schlüsseldatei und TLS-Material unter `/opt/inboxstride-auth/secrets` (65532, 0600); private CA in `/opt/inboxstride-auth/ca` (root, 0700), nicht im Container |
| TLS | Let's-Encrypt-Zertifikat `auth.inboxstride.de` per Webroot; `/usr/local/sbin/renew-inboxstride-auth` aus `/etc/cron.d/inboxstride-auth-cert-renew` |

Schritte: Verzeichnisse mit Eigentümer und Modus angelegt; `create-key`, `ca-init`,
`issue auth-intern --server` und `issue stefan` jeweils in einem Container ohne Netz; Instanz
`stefan` mit Host `stefan.inboxstride.de` registriert. Die Google-Clientdatei (Webanwendung,
Weiterleitung nur `https://auth.inboxstride.de/auth/google/callback`) wurde einmalig mit
`set-client` eingelesen und danach mit `shred` entfernt; im Zustand stehen Client-ID und Secret
nur verschlüsselt. Danach Compose-Start, Zertifikat, nginx-Site und Erneuerung.

Geprüft: `/health` liefert 200 über HTTPS mit passendem Zertifikat; `/intern/token` und `/`
liefern 404, ein POST auf den Callback 403, ein Callback ohne gültigen State 400 (Log:
`callback_refused` mit sicherem Grund, keine Parameterwerte). Erneuerungs-Probelauf erfolgreich.

### Update von Produktion und Demo, Anbindung der Produktion

Update mit Freigabe nach isolierter Konfigurationsprüfung ohne Netz: beide Container
angehalten, Laufzeitdaten konsistent gesichert unter
`/opt/mailhelp/backups/upgrade-7.9.5-20261119T141834Z`, umgestellt, Health und Version 7.9.5
beider Container geprüft.

Anbindung: `config.yaml` der Produktion erhielt `hosted_auth` (Dienst `https://auth-intern:8443`,
Instanz `stefan`, Zertifikat, Schlüssel und CA unter `/config/hosted-auth/`), die Compose-Datei
das externe Netz `inboxstride-auth`. Vorher gesichert unter
`/opt/mailhelp/backups/hosted-auth-20261119T141908Z`. Eine Probe aus dem Produktionscontainer
erhält über mTLS `unknown_connection` für eine nicht existierende Verbindung; damit sind
Zertifikat, CA und Instanzregister bestätigt. Die Demo ist nicht im Netz des Dienstes.

Der bisherige eigene Google-Zugang der Produktion ist unverändert aktiv
(`token_credentials_accepted`, Kalender, Todoist, Telegram, LLM und IServ mit
`access_confirmed`). Erst „Mit Google verbinden“ mit ausdrücklicher Übernahme stellt ein
Zielprofil auf den zentralen Dienst um; diese Pilotanmeldung ist noch nicht erfolgt.

Update auf 7.9.8 (19.11.2026, mit Freigabe): Bugfix für „Weiter zu Google“ (die
Sicherheitsrichtlinie verwarf die Weiterleitung zu Google). Commit `51adae6`, Image
`mailhelp-production:7.9.8-51adae6` nach Offline-Konfigurationsprüfung; Sicherung
`/opt/mailhelp/backups/upgrade-7.9.8-20261119T202944Z`; Health und Version 7.9.8 beider
Container geprüft. Netz `inboxstride-auth` und `hosted_auth` blieben erhalten; der Anmeldedienst
wurde nicht verändert. Rückkehr auf `mailhelp-production:7.9.5-2073ef0` mit den Compose-Dateien
dieser Sicherung.

Update auf 7.9.10 (20.11.2026, mit Freigabe): enthält die Bugfixes aus 7.9.9 („Verbindung
übernehmen“) und 7.9.10 (angenommenes Terminende). Commit `fd4d1e7`, Image
`mailhelp-production:7.9.10-fd4d1e7` nach Offline-Konfigurationsprüfung; Sicherung
`/opt/mailhelp/backups/upgrade-7.9.10-20261120T165909Z`; Health und Version 7.9.10 beider
Container geprüft; Netz `inboxstride-auth` und `hosted_auth` erhalten. Rückkehr auf
`mailhelp-production:7.9.8-51adae6` mit den Compose-Dateien dieser Sicherung.

Update auf 8.2.1 (21.11.2026, mit Freigabe): umfasst Abschluss 8.0, vereinfachte Postfacheinrichtung
8.1 und Self-Service-Onboarding / zentrale Ziel-OAuths 8.2. Quelle ist Commit `183649f`
(`git archive` nach `/opt/mailhelp/uploads/mailhelp-8.2.1-183649f.tar.gz`, entpackt unter
`/opt/mailhelp/releases/8.2.1-183649f`), Image `mailhelp-production:8.2.1-183649f`. Vorab
erfolgreiche Offline-Konfigurationsprüfung (`--check` ohne Netzwerk, schreibgeschützter
Konfigurationsmount, „Konfiguration ist gültig.“). Beide Container kontrolliert gestoppt,
konsistente Laufzeitsicherung unter `/opt/mailhelp/backups/upgrade-8.2.1-20261121T065501Z`
angelegt, anschließend umgestellt und geprüft: Healthcheck für `stefan.inboxstride.de`
und `demo.inboxstride.de` erfolgreich, Version 8.2.1 für `mailhelp-update-mailhelp-1`
und `mailhelp-demo-mailhelp-demo-1` bestätigt. Netz `inboxstride-auth`,
`hosted_auth` und `inboxstride-auth:7.9.5-2073ef0` blieben unverändert erhalten.
Rückkehr auf `mailhelp-production:7.9.10-fd4d1e7` über die Compose-Dateien dieser Sicherung
nach vorheriger Prüfung von Schema- und Schreibnachweisen.

Update auf 8.3.1 (22.11.2026, mit Freigabe): vollständige Bereinigung der Sprachausgabe
(DE/EN) gemäß [Planung 8.3](Planung-8.3.md). Quelle ist Commit `48543e5` (`git archive` nach
`/opt/mailhelp/uploads/mailhelp-8.3.1-48543e5.tar.gz`, entpackt unter
`/opt/mailhelp/releases/8.3.1-48543e5`), Image `mailhelp-production:8.3.1-48543e5`. Vorab
erfolgreiche Offline-Konfigurationsprüfung (`--check` ohne Netzwerk, schreibgeschützter
Konfigurationsmount, „Konfiguration ist gültig.“). Beide Container kontrolliert gestoppt,
konsistente Laufzeitsicherung unter `/opt/mailhelp/backups/upgrade-8.3.1-20261122T105024Z`
angelegt, anschließend umgestellt und geprüft: Healthcheck für `stefan.inboxstride.de`
und `demo.inboxstride.de` erfolgreich, Version 8.3.1 für `mailhelp-update-mailhelp-1`
und `mailhelp-demo-mailhelp-demo-1` bestätigt. Live-Sprachprüfung (101 DE- und 107 EN-Seiten
der Demo sowie Produktiv-Anmeldung DE/EN) ohne verbleibende Sprachfehler bestanden.
Netz `inboxstride-auth`, `hosted_auth` und `inboxstride-auth:7.9.5-2073ef0` blieben
unverändert erhalten. Rückkehr auf `mailhelp-production:8.2.1-183649f` über die
Compose-Dateien dieser Sicherung nach vorheriger Prüfung von Schema- und Schreibnachweisen.

### Update 8.3.2 und Host-Paketupdates

Update auf 8.3.2 (22.11.2026, mit Freigabe): Vorrang der konfigurierten Sprache (`config.yaml`)
vor Browser-`Accept-Language` in konfigurierten Instanzen sowie Synchronisierung des
Sprach-Cookies (`mailhelp_lang`) beim Speichern der Sprache in den Web-Einstellungen.
Quelle ist Commit `86dcfc5` (`git archive` nach `/opt/mailhelp/uploads/mailhelp-8.3.2-86dcfc5.tar.gz`,
entpackt unter `/opt/mailhelp/releases/8.3.2-86dcfc5`), Image `mailhelp-production:8.3.2-86dcfc5`.
Vorab erfolgreiche Offline-Konfigurationsprüfung (`--check` mit schreibgeschütztem
Konfigurationsmount und `--log-directory /tmp/check-logs`, „Konfiguration ist gültig.“).
Vorab-Sicherung von Compose-Dateien und Laufzeit unter
`/opt/mailhelp/backups/pre-8.3.2-20261122T154610Z`, anschließend Umstellung von
`mailhelp-update-mailhelp-1` und `mailhelp-demo-mailhelp-demo-1` und Live-Prüfung:
`stefan.inboxstride.de/anmelden` liefert mit `Accept-Language: en-US` ohne Cookie `<html lang="de">`
(`Anmelden · Mailhelp`) und mit `Cookie: mailhelp_lang=en` `<html lang="en">` (`Sign in · Mailhelp`);
`demo.inboxstride.de` behält die `Accept-Language`-Erkennung für DE und EN bei.
Netz `inboxstride-auth`, `hosted_auth` und `inboxstride-auth:7.9.5-2073ef0` blieben
unverändert erhalten. Rückkehr auf `mailhelp-production:8.3.1-48543e5` über die
Compose-Dateien aus `/opt/mailhelp/backups/pre-8.3.2-20261122T154610Z`.

Verbindlicher Ablauf ab 22.11.2026 (siehe auch [Serverhandbuch](Serverhandbuch.md)):
Bei jedem Deployment einer neuen Mailhelp-Version auf dem Server werden zugleich alle
installierten Systempakete und Programme aktualisiert (`apt-get update && apt-get upgrade -y`),
laufende Dienste (insbesondere `nginx`) auf das aktuelle Binary geprüft und ein eventuell
erforderlicher Neustart (`/var/run/reboot-required`) kontrolliert durchgeführt und verifiziert.

Host-Paketupdate & Neustart (22.11.2026, mit Freigabe): Prüfung ergab, dass `nginx`
(`1.28.3-2ubuntu1.14`, inkl. Patches gegen `CVE-2026-123007`, `CVE-2026-123633` und
`CVE-2026-125283`) bereits über `unattended-upgrades` eingespielt und neu gestartet war.
Zusätzlich wurden alle 40 offenen `resolute-updates`-Pakete (`apt-get upgrade` +
`apt-get full-upgrade`, u. a. `systemd 259.9` und Kernel `7.0.0-44-generic`) installiert,
`nginx -t` geprüft und ein kontrollierter Server-Neustart durchgeführt. Nach dem Neustart
verifiziert: Kernel `7.0.0-44-generic` aktiv, `/var/run/reboot-required` nicht vorhanden,
0 offene Paketupdates, `docker`, `nginx`, `inboxstride`, `unattended-upgrades` und
`mailhelp-dropbox-backup.timer` aktiv, alle drei Container laufen (`mailhelp-production:8.3.2-86dcfc5`
und `inboxstride-auth:7.9.5-2073ef0`), `stefan.inboxstride.de/anmelden` (200, `<html lang="de">`),
`demo.inboxstride.de/` (200) und `inboxstride.de/` (200) erreichbar.

Update auf 8.4.2 (23.11.2026, mit Freigabe): enthält automatische Kalendererinnerungen
(8.4.1) sowie den Vision-OCR-Bugfix für Smartphone-JPEGs im MPO-Format (8.4.2).
Host-Paketupdate geprüft (`apt-get update && apt-get upgrade -y`: 0 offene Updates,
`nginx -t` erfolgreich, `/proc/1096/exe -> /usr/sbin/nginx`, `/var/run/reboot-required`
nicht vorhanden). Quelle ist Commit `8286062` (`/opt/mailhelp/releases/8.4.2-8286062`),
Image `mailhelp-production:8.4.2-8286062`; vorab Offline-`--check` bestanden.
Beide Container kontrolliert gestoppt, konsistente Sicherung unter
`/opt/mailhelp/backups/pre-8.4.2-20261123T072014Z` angelegt, anschließend umgestellt
und verifiziert: `mailhelp-update-mailhelp-1`, `mailhelp-demo-mailhelp-demo-1` (`healthy`)
und `inboxstride-auth-auth-1` (`healthy`) aktiv; `stefan.inboxstride.de/anmelden`,
`demo.inboxstride.de/` und `inboxstride.de/` liefern HTTP 200; `vision.open_image()`
dekodiert den gespeicherten MPO-Anhang (`1134x2016`) fehlerfrei. Rückkehr auf
`mailhelp-production:8.3.2-86dcfc5` über `/opt/mailhelp/backups/pre-8.4.2-20261123T072014Z`.

Update auf 8.5.1 (23.11.2026, mit Freigabe): enthält die Abschlusskorrektur 8.4.3 (die Einrichtung
nennt eine fehlende Verbindungsprüfung) und die überarbeiteten Einstellungen 8.5.1. Quelle ist Commit
`6eefc1d` (`/opt/mailhelp/releases/8.5.1-6eefc1d`), Image `mailhelp-production:8.5.1-6eefc1d`;
vorab Offline-`--check` bestanden. Host-Pakete: Laut den beim Update auf 8.4.2 am selben Tag
aktualisierten Paketlisten standen keine Updates aus, `/var/run/reboot-required` war nicht vorhanden;
ein erneutes `apt-get update && apt-get upgrade -y` wurde in diesem Arbeitsgang nicht ausgeführt.
Beide Container kontrolliert gestoppt, konsistente Sicherung unter
`/opt/mailhelp/backups/upgrade-8.5.1-20261123T160044Z`, umgestellt und geprüft: Health und Version 8.5.1
beider Container, Buildkontext der Produktion jetzt `/opt/mailhelp/releases/8.5.1-6eefc1d`, Netz
`inboxstride-auth` und `hosted_auth` erhalten; `stefan.inboxstride.de` und `demo.inboxstride.de`
antworten (303 zur Anmeldung), `inboxstride.de/` und `auth.inboxstride.de/health` mit 200; LLM,
Telegram, Todoist, Google Kalender und IServ melden `access_confirmed`. Bekannt und unabhängig vom
Update: Eine Mail scheitert seit dem 21.11.2026 wiederholt mit `mime_limit_exceeded`. Rückkehr auf
`mailhelp-production:8.4.2-8286062` mit den Compose-Dateien dieser Sicherung.

### Update 8.5.3 und Abrufschleife

Update auf 8.5.3 (24.11.2026, mit Freigabe): Bugfix für die Abrufschleife der aufgegebenen Mail.
Quelle ist Commit `241e23e` (`/opt/mailhelp/releases/8.5.3-241e23e`), Image
`mailhelp-production:8.5.3-241e23e`; vorab Offline-`--check` bestanden. Host-Pakete:
`apt list --upgradable` meldete keine ausstehenden Updates, `/var/run/reboot-required` war nicht
vorhanden; `apt-get update && apt-get upgrade -y` selbst wurde nicht ausgeführt. Beide Container
kontrolliert gestoppt, konsistente Sicherung unter
`/opt/mailhelp/backups/upgrade-8.5.3-20261124T064706Z`, umgestellt und geprüft: Health und Version
8.5.3 beider Container; `stefan.inboxstride.de` und `demo.inboxstride.de` antworten mit 303,
`inboxstride.de/` und `auth.inboxstride.de/health` mit 200; Google Kalender und IServ melden
`access_confirmed`. Befund danach: Die Mail wird weiter über die Wiederaufnahme geholt
(`resume_failed`); die Ursache ist in 8.5.4 behoben. Rückkehr auf
`mailhelp-production:8.5.1-6eefc1d` mit den Compose-Dateien dieser Sicherung.

Update auf 8.5.4 (24.11.2026, mit Freigabe): Commit `1ea1c98` (`/opt/mailhelp/releases/8.5.4-1ea1c98`),
Image `mailhelp-production:8.5.4-1ea1c98`; vorab Offline-`--check` bestanden, keine ausstehenden
Host-Pakete (`apt list --upgradable`), kein Neustart nötig. Sicherung unter
`/opt/mailhelp/backups/upgrade-8.5.4-20261124T094338Z`; Health und Version 8.5.4 beider Container
geprüft. Wirkung: Die aufgegebene Mail wurde um 09:44 einmal neu vorbereitet, scheiterte erneut an
`max_llm_payload_bytes` und wurde gespeichert; in den folgenden Abrufzyklen (mehrere neue Mails
regulär verarbeitet) wurde sie nicht mehr gestartet. Rückkehr auf `mailhelp-production:8.5.3-241e23e`
mit den Compose-Dateien dieser Sicherung.

Rückkehr: Anbindung durch Zurückspielen von `config.yaml` und Compose-Datei aus der Sicherung
`hosted-auth-…` und Neuerstellen des Containers; Update mit den Compose-Dateien aus
`upgrade-7.9.5-…` und Image `mailhelp-production:7.9.3-70f671b`. Der Dienst lässt sich mit
`docker compose -p inboxstride-auth down` anhalten und die nginx-Site entfernen; Zustand,
Schlüssel und CA dann nicht löschen, solange Verbindungen bestehen könnten.

## Kundeninstanz `kunde` (25.11.2026)

Eingerichtet auf Anweisung des Betreibers für Planung 8.7 AP5–AP7
([Planung](Planung-8.7-Lernen.md) §6). Betreiber-Testinstanz, keine Kundenfreischaltung.
Produktion, Demo und Auth wurden dabei nicht verändert.

| Bestandteil | Istzustand (geprüft 25.11.2026) |
| --- | --- |
| Quelle / Image | Seit 29.11.2026 Commit `85352be`, `/opt/mailhelp/releases/9.0.1-85352be`, `mailhelp-production:9.0.1-85352be`; Rückkehrpunkte `8.9.5-c0635c4`, `8.8.7-9d00f43`, `8.7.15-e63cb15`, `8.7.9-d15df13`, `8.7.4-4e86ee4` und `8.7.2-e00a136` |
| Compose | `/opt/mailhelp-kunde/compose.yaml` (root, 0600), Projekt `mailhelp-kunde`, Netz `mailhelp-kunde`, Port `127.0.0.1:8766`; Vorlage `ops/server/kunde.compose.example.yaml` |
| Laufzeitdaten | `/opt/mailhelp-kunde/runtime` (65532, 0700) |
| Kundenmodus | `/opt/mailhelp-kunde/operator.yaml` (root, 0644; `customer_mode: true`, `instance: kunde`, seit 26.11.2026 `learning_usd_per_million_tokens: "1.2"`), schreibgeschützt nach `/config/operator.yaml` eingebunden |
| Bewertung | Stand 1, gültig ab 2026-11-25T10:49:25Z: 1 USD je EUR, Aufschlag 900 % (0,01 USD = 100 Punkte), `runtime/data/production/usage/valuations.json` |
| nginx | `mailhelp-kunde-http` (ACME/Umleitung), `mailhelp-kunde-https` → `127.0.0.1:8766`; Vorlage `ops/server/nginx-kunde.example.conf` |
| TLS | Let's Encrypt `kunde.inboxstride.de`, gültig bis 23.02.2027; `/usr/local/sbin/renew-mailhelp-kunde`, Cron `/etc/cron.d/mailhelp-kunde-cert-renew` (Minute 47, alle 6 h) |
| Sicherung | `/etc/mailhelp-backup/config.yaml`: Container `mailhelp-kunde-mailhelp-1`, Pfad `/opt/mailhelp-kunde` (Vorzustand `config.yaml.before-kunde-20261125`) |
| Anmeldedienst | Nicht angebunden (kein `inboxstride-auth`-Netz, kein Instanzzertifikat) |

Schritte: Release extrahiert und gebaut; `apt-get update && apt-get upgrade -y` (nichts eingespielt,
`libsqlite3-0` wegen Phasing zurückgestellt), kein `/var/run/reboot-required`, nginx 1.28.3 mit
laufendem Binary `/usr/sbin/nginx`, `certbot/certbot:v5.10.0` aktuell. Verzeichnisse angelegt,
`docker compose … config --quiet`; Bewertungsstand mit
`echo BEWERTUNG | docker compose -p mailhelp-kunde -f compose.yaml run --rm -T mailhelp --config-directory /config --set-valuation 1 900`;
Zertifikat nach erfolgreichem `--dry-run` per Webroot ausgestellt; Container gestartet.

Prüfungen: Container läuft im Ersteinrichtungsmodus; `https://kunde.inboxstride.de/anmelden` 200,
HTTP 308 auf HTTPS, fremder Host am Loopbackport 421; `stefan.` und `demo.inboxstride.de` weiterhin 200.

Fehlversuch: Ein erster `--set-valuation` mit 8.7.1 brach ohne `config.yaml` ab (behoben in 8.7.2);
das 8.7.1-Image wurde danach entfernt.

Offen beim Betreiber: Ersteinrichtung mit dem Code aus `docker logs mailhelp-kunde-mailhelp-1`
(neuer Code: `docker restart mailhelp-kunde-mailhelp-1`), dabei eigenen OpenRouter-Schlüssel eintragen;
nach dem Neustart Kundenmodus im Log (`customer_mode_active`) prüfen; Betreiberzugang
`docker exec mailhelp-kunde-mailhelp-1 mailhelp --pair --operator --config-directory /config`.

Rückkehr: `docker compose -p mailhelp-kunde -f /opt/mailhelp-kunde/compose.yaml down`, Links
`sites-enabled/mailhelp-kunde-https` und `-http` entfernen, `nginx -t`, reload; Cron-Datei entfernen;
Backup-Konfiguration aus `config.yaml.before-kunde-20261125` zurückspielen. Daten unter
`/opt/mailhelp-kunde` erst nach Entscheidung des Betreibers löschen.

### Update `kunde` auf 8.7.4 (26.11.2026)

Auf Anweisung des Betreibers; nur `kunde`, Produktion, Demo und Auth unverändert.

Schritte: `git archive 4e86ee4 Dockerfile README.md pyproject.toml requirements.lock src ops` nach
`/opt/mailhelp/uploads/mailhelp-8.7.4-4e86ee4.tar.gz` (SHA-256 `72381550…454181885`), entpackt nach
`/opt/mailhelp/releases/8.7.4-4e86ee4`, `docker build -t mailhelp-production:8.7.4-4e86ee4` (Version im
Image 8.7.4). `apt-get update && apt-get upgrade -y`: `libexpat1` 2.7.4-1ubuntu0.2 → 0.3 eingespielt,
`libsqlite3-0` wegen Phasing zurückgestellt; kein `/var/run/reboot-required`; nginx 1.28.3
(`1.28.3-2ubuntu1.14`) mit laufendem Binary `/usr/sbin/nginx`; `needrestart` meldet aufgeschobene
Neustarts von `dbus`, `networkd-dispatcher` und `unattended-upgrades` (nicht ausgeführt, kein
Mailhelp-Dienst betroffen). Container gestoppt, Sicherung
`/opt/mailhelp/backups/kunde-upgrade-8.7.4-20261126T061151Z/mailhelp-kunde.tar.gz` (ganzes
`/opt/mailhelp-kunde`), Vorzustände `compose.yaml.before-8.7.4` und `operator.yaml.before-8.7.4`.
`operator.yaml` um `learning_usd_per_million_tokens: "1.2"` ergänzt (Herleitung:
[Planung](Planung-8.7-Lernen.md) §4.5), vorab mit dem neuen Image gegen das Schema geprüft; Image in
`compose.yaml` umgestellt, `docker compose … config --quiet`, `up -d`.

Prüfungen: Container `mailhelp-production:8.7.4-4e86ee4`, Version 8.7.4, weiterhin im
Ersteinrichtungsmodus (Code im Log); `https://kunde.inboxstride.de/anmelden` 200, HTTP 308, fremder Host
am Loopbackport 421; `stefan.` und `demo.inboxstride.de` weiterhin 200, Demo und Auth `healthy`.
Lernen in Punkten selbst ist erst nach der Ersteinrichtung durch den Betreiber prüfbar (AP5/AP6).

Rückkehr: Container stoppen, `compose.yaml.before-8.7.4` und `operator.yaml.before-8.7.4` zurückkopieren
(8.7.2 kennt `learning_usd_per_million_tokens` nicht und startet sonst nicht), `up -d`; Laufzeitdaten
sind mit 8.7.2 kompatibel (`web-learning-points.json` wird ignoriert).

### Update `kunde` auf 8.7.9 (26.11.2026)

Auf Anweisung des Betreibers, 8.7.9 und die weiteren Schritte umzusetzen; nur `kunde`, Produktion, Demo
und Auth unverändert.

Schritte: `git archive d15df13 Dockerfile README.md pyproject.toml requirements.lock src ops` nach
`/opt/mailhelp/uploads/mailhelp-8.7.9-d15df13.tar.gz` (SHA-256 `9febeeba…c6a118234`), entpackt nach
`/opt/mailhelp/releases/8.7.9-d15df13`, `docker build -t mailhelp-production:8.7.9-d15df13` (Version 8.7.9).
`apt-get update && apt-get upgrade -y`: nichts eingespielt (`libsqlite3-0` weiter wegen Phasing
zurückgestellt), kein `/var/run/reboot-required`, nginx 1.28.3 mit laufendem Binary `/usr/sbin/nginx`.
Container gestoppt, Sicherung `/opt/mailhelp/backups/kunde-upgrade-8.7.9-20261126T102954Z/mailhelp-kunde.tar.gz`,
Vorzustand `compose.yaml.before-8.7.9`; Image umgestellt, `docker compose … config --quiet`, `up -d`.
`operator.yaml` unverändert.

Prüfungen: Container `mailhelp-production:8.7.9-d15df13`, Version 8.7.9, Ersteinrichtungsmodus;
`https://kunde.inboxstride.de/anmelden` 200, HTTP 308, fremder Host 421; `stefan.` und `demo.` 200.
`docker exec mailhelp-kunde-mailhelp-1 mailhelp --check-instance --config-directory /config` (Exitcode 1):
OK Kundenmodus (Instanz `kunde`), OK Bewertungsstand 1 (1 USD je EUR, 900 %), OK Preisannahme 1.2;
FEHLT Ersteinrichtung, FEHLT Betreiberzugang; 0 Kundensitzungen. Trennung: Container nur im Netz
`mailhelp-kunde` (einziges Mitglied), Mounts nur `/opt/mailhelp-kunde/runtime` und schreibgeschützt
`operator.yaml`, Port nur `127.0.0.1:8766`, Benutzer 65532, `cap_drop ALL`, 512 MB; Produktion und Demo
binden nichts aus `/opt/mailhelp-kunde` ein.

Rückkehr: Container stoppen, `compose.yaml.before-8.7.9` zurückkopieren (Image `8.7.4-4e86ee4`), `up -d`;
Laufzeitdaten und `operator.yaml` sind mit 8.7.4 kompatibel.

### Update `kunde` auf 8.7.15 (27.11.2026)

Auf Anweisung des Betreibers vom 27.11.2026 (Commit, Push und Auslieferung); nur `kunde`, Produktion, Demo und Auth
unverändert (weiter `8.5.4-1ea1c98` bzw. `inboxstride-auth:7.9.5-2073ef0`).

Schritte: `git archive e63cb15 Dockerfile README.md pyproject.toml requirements.lock src ops` nach
`/opt/mailhelp/uploads/mailhelp-8.7.15-e63cb15.tar.gz` (SHA-256 `791e3fcc…1d7362743b`, auf dem Server
nachgeprüft), entpackt nach `/opt/mailhelp/releases/8.7.15-e63cb15`,
`docker build -t mailhelp-production:8.7.15-e63cb15` (Version 8.7.15).
`apt-get update && apt-get upgrade -y`: 15 Pakete eingespielt (Kerberos `1.22.1-2ubuntu4.3`, binutils
`2.46-3ubuntu2.1`, `libpcap0.8t64 1.10.6-1ubuntu1.2`, `python3-jwt 2.10.1-4ubuntu1.5`), ein Paket wegen Phasing
zurückgestellt; kein `/var/run/reboot-required`; nginx 1.28.3, laufendes Binary `/usr/sbin/nginx`. Von
needrestart gemeldet: `networkd-dispatcher` und `unattended-upgrades` neu gestartet (aktiv); `dbus.service`
bewusst nicht neu gestartet (beim nächsten geplanten Neustart).
Container gestoppt, Sicherung `/opt/mailhelp/backups/kunde-upgrade-8.7.15-20261127T172930Z/mailhelp-kunde.tar.gz`,
Vorzustand `compose.yaml.before-8.7.15`; Image umgestellt, `docker compose … config --quiet`, `up -d`.
`operator.yaml` unverändert. Freier Plattenplatz danach 1,5 GB (93 % belegt).

Prüfungen: Container `mailhelp-production:8.7.15-e63cb15`, Version 8.7.15, weiter Ersteinrichtungsmodus;
`--check-instance` wie bei 8.7.9 (OK Kundenmodus, Bewertungsstand 1, Preisannahme 1.2; FEHLT Ersteinrichtung und
Betreiberzugang – entfallen laut Betreiberentscheidung, siehe unten); `https://kunde.inboxstride.de/anmelden` 200,
HTTP 308, fremder Host 421; `stefan.` und `demo.` `/anmelden` 200.

Rückkehr: Container stoppen, `compose.yaml.before-8.7.15` zurückkopieren (Image `8.7.9-d15df13`), `up -d`;
8.7.15 ändert keine Laufzeitdateiformate.

### Abnahme auf `kunde` nach der Ersteinrichtung (AP6, entfallen) <!-- mailhelp-id:betrieb/abnahme-auf-kunde-nach-der-ersteinrichtung-ap6-offen -->

Auf Entscheidung des Betreibers vom 27.11.2026 entfallen diese Schritte für den Abschluss von 8.7; Abnahme 3 ist
automatisiert geprüft (8.7.15, [Release 8.7](Release-8.7.md)). `kunde` bleibt unverändert im Ersteinrichtungsmodus
mit 8.7.9. Die Checkliste bleibt als Ablauf für eine spätere Freischaltung erhalten:

1. Code mit `docker logs --tail 5 mailhelp-kunde-mailhelp-1` lesen (abgelaufen:
   `docker restart mailhelp-kunde-mailhelp-1`), unter `https://kunde.inboxstride.de/anmelden` eingeben und die
   Ersteinrichtung mit eigenem OpenRouter-Schlüssel und einem synthetischen Testpostfach abschließen.
2. Nach dem automatischen Neustart im Protokoll `customer_mode_active` prüfen; Betreiberzugang mit
   `docker exec mailhelp-kunde-mailhelp-1 mailhelp --pair --operator --config-directory /config`,
   Kundenzugang mit `… mailhelp --pair --config-directory /config` auf einem zweiten Gerät.
3. `… mailhelp --check-instance --config-directory /config` muss „Bereit für die Abnahme.“ melden.
4. Abnahme 3 in der Kundensitzung: Postfach, Zielprofil, Themen und Benachrichtigungen ändern – jeweils
   Vorschau und ausdrückliche Bestätigung; Navigation, Einstellungen und Hilfe zeigen nur Kundenbereiche.
5. Lernlauf in Punkten mit 10 Mails: Schätzung, Start, Istverbrauch unter „Verbrauch“ gegen die gemeldeten
   OpenRouter-Kosten (`runtime/logs/llm`) und die Preisannahme 1.2 abgleichen (Plan §4.5).
6. Ergebnis hier und in [Release 8.7](Release-8.7.md) eintragen; danach Serverkopie aktualisieren.

## Update aller Instanzen auf 8.8.7 (28.11.2026)

Auf Anweisung des Betreibers vom 28.11.2026, alles auszuliefern: Produktion, Demo und `kunde` auf
Planung 8.8; der Anmeldedienst bleibt `inboxstride-auth:7.9.5-2073ef0`.

Schritte: `git archive 9d00f43 Dockerfile README.md pyproject.toml requirements.lock src ops` nach
`/opt/mailhelp/uploads/mailhelp-8.8.7-9d00f43.tar.gz` (SHA-256 `780fcb47…ea18d35b0`, auf dem Server
nachgeprüft), entpackt nach `/opt/mailhelp/releases/8.8.7-9d00f43`, `docker build -t mailhelp-production:8.8.7-9d00f43`
(Version 8.8.7). Offline-`--check` gegen `/opt/mailhelp/runtime` (ohne Netz, schreibgeschützt): „Konfiguration ist
gültig.“ `apt-get update && apt-get upgrade -y`: `libsqlite3-0` 3.46.1-9ubuntu0.4 eingespielt (bisher wegen Phasing
zurückgestellt); kein `/var/run/reboot-required`; nginx 1.28.3 (`1.28.3-2ubuntu1.14`), laufendes Binary
`/usr/sbin/nginx`, `nginx -t` erfolgreich. Von needrestart gemeldet `fwupd` und `packagekit` danach neu gestartet
(aktiv), `dbus.service` weiter aufgeschoben.

Produktion und Demo mit `uploads/deploy_mailhelp_887.py` (Ablauf wie 8.5.4): Compose-Dateien gesichert, Image und
Buildkontext umgestellt, beide Container gestoppt, konsistente Sicherung
`/opt/mailhelp/backups/upgrade-8.8.7-20261128T055331Z`, gestartet; Health beider Instanzen und Version 8.8.7 in
`mailhelp-update-mailhelp-1` und `mailhelp-demo-mailhelp-demo-1` geprüft. `kunde`: Container gestoppt, Sicherung
`/opt/mailhelp/backups/kunde-upgrade-8.8.7-20261128T055414Z/mailhelp-kunde.tar.gz`, Vorzustand
`compose.yaml.before-8.8.7`, Image umgestellt, `config --quiet`, `up -d`; `operator.yaml` unverändert.

Prüfungen: `stefan.inboxstride.de/anmelden`, `kunde.inboxstride.de/anmelden`, `inboxstride.de/` und
`auth.inboxstride.de/health` 200; `kunde` HTTP 308, fremder Host am Loopbackport 421. Demo: neue Besuchersitzung über
`/demo/starten`, Kundenseiten `/`, `/mails`, `/lernen`, `/verbrauch`, `/einstellungen` 200 ohne USD, Wechselkurs oder
`.env`; `/status`, `/abgleich`, `/auswertung`, `/diagnose`, `/hilfe` und `/einstellungen/allgemein` 403 (Deny-by-Default).
`kunde`: Version 8.8.7, `--check-instance` wie bei 8.7.15. Produktion: IServ, Todoist und Zielprofil melden
`access_confirmed`. Freier Plattenplatz danach 868 MB (96 % belegt).

Befund unabhängig vom Update: Google lehnt seit 25.11.2026 20:33 UTC die Erneuerung des Kalenderzugangs der Produktion
ab (`token_refresh_denied`, HTTP 400; letzte Bestätigung 20:18 UTC). Der Betreiber muss Google neu verbinden; bis dahin
legt die Produktion keine Kalendertermine an.

Rückkehr: Produktion und Demo mit den Compose-Dateien aus `upgrade-8.8.7-20261128T055331Z` und Image
`mailhelp-production:8.5.4-1ea1c98` (Laufzeitarchive derselben Sicherung bei gestoppten Containern zurückspielen, falls
8.8.7 Daten geschrieben hat, die 8.5.4 nicht liest); `kunde` mit `compose.yaml.before-8.8.7` (Image
`8.7.15-e63cb15`) und `up -d`. Demo-Besuchersitzungen von vor dem Update haben keine Rolle und enden einmalig.

## Update aller Instanzen auf 8.9.5 (28.11.2026)

Auf Anweisung des Betreibers vom 28.11.2026: Produktion, Demo und `kunde` auf Planung 8.9; Anmeldedienst unverändert
`inboxstride-auth:7.9.5-2073ef0`.

Schritte: `git archive c0635c4 Dockerfile README.md pyproject.toml requirements.lock src ops` nach
`/opt/mailhelp/uploads/mailhelp-8.9.5-c0635c4.tar.gz` (SHA-256 `a9dc620e…c3a9afaf`, auf dem Server nachgeprüft),
entpackt nach `/opt/mailhelp/releases/8.9.5-c0635c4`, `docker build -t mailhelp-production:8.9.5-c0635c4`
(Version 8.9.5). Offline-`--check` gegen `/opt/mailhelp/runtime`: „Konfiguration ist gültig.“
`apt-get update && apt-get upgrade -y`: nichts ausstehend; kein `/var/run/reboot-required`; laufendes Binary
`/usr/sbin/nginx`, `nginx -t` erfolgreich. Wegen nur 540 MB freien Platzes ungenutzten Build-Cache mit
`docker builder prune -f` entfernt (1,49 GB; Images und Rückkehrpunkte unverändert), danach 1,8 GB frei.

Produktion und Demo mit `uploads/deploy_mailhelp_895.py`: Sicherung `/opt/mailhelp/backups/upgrade-8.9.5-20261128T100804Z`
(Container gestoppt), Health und Version 8.9.5 beider Container geprüft. `kunde`: Sicherung
`/opt/mailhelp/backups/kunde-upgrade-8.9.5-20261128T100852Z/mailhelp-kunde.tar.gz`, Vorzustand `compose.yaml.before-8.9.5`,
`config --quiet`, `up -d`; `--check-instance` wie bisher.

Prüfungen: `stefan.`/`kunde.inboxstride.de/anmelden`, `inboxstride.de/`, `auth.inboxstride.de/health` 200; `kunde` 308 und
fremder Host 421; neue Demo-Besuchersitzung: `/`, `/mails`, `/verbrauch`, `/einstellungen` 200 ohne Betreiberangaben,
`/status` und `/hilfe` 403. Produktion: LLM, Telegram, Todoist und IServ `access_confirmed`, keine weiteren Fehler.
Weiter offen: Google lehnt die Erneuerung des Kalenderzugangs ab (`token_refresh_denied`, seit 25.11.2026).

Hinweis: Die Produktion verwendet eigene `runtime/prompts.yaml` (Stand 13.11.2026) und `runtime/decisions_prompts.yaml`
(Stand 11.10.2026). Das Update ändert sie nicht; die Promptregeln von 8.9.5 wirken dort erst nach einem bewussten
Ersetzen dieser Dateien. `kunde` und Demo nutzen die Vorlagen des Images.

Rückkehr: Produktion und Demo mit den Compose-Dateien aus `upgrade-8.9.5-20261128T100804Z` (Image `8.8.7-9d00f43`);
`kunde` mit `compose.yaml.before-8.9.5` und `up -d`. 8.9.5 ändert keine Laufzeitdateiformate.

## Update aller Instanzen und des Anmeldedienstes auf 9.0.1 (29.11.2026)

Auf Anweisung des Betreibers vom 29.11.2026 (Commit, Push und Auslieferung): Planung 9.0 auf Produktion, Demo
und `kunde`, dazu erstmals seit 7.9.5 der zentrale Anmeldedienst (Aktivierungsprotokoll 2).

Schritte: `git archive 85352be Dockerfile README.md pyproject.toml requirements.lock src ops` nach
`/opt/mailhelp/uploads/mailhelp-9.0.1-85352be.tar.gz` (SHA-256 `1a96d71f…bf95eed`-Prüfung lokal und auf dem
Server identisch), entpackt nach `/opt/mailhelp/releases/9.0.1-85352be`, gebaut
`mailhelp-production:9.0.1-85352be` (Version 9.0.1) und aus `ops/auth/Dockerfile` `inboxstride-auth:9.0.1-85352be`;
ungenutzter Build-Cache danach entfernt (243 MB). Offline-`--check` gegen `/opt/mailhelp/runtime`: „Konfiguration ist
gültig.“ `apt-get update && apt-get upgrade -y`: nichts ausstehend; kein `/var/run/reboot-required`; laufendes Binary
`/usr/sbin/nginx`, `nginx -t` erfolgreich.

Anmeldedienst zuerst (er bedient Protokoll 1 der laufenden 8.9.5-Instanzen weiter): Probelauf des neuen Images
gegen eine Kopie von `state/` ohne Netz und schreibgeschützt – Zustand von Schema 1 nach Schema 3 lesbar, drei
Verbindungen (eine aktiv, zwei getrennt), fünf Aufträge, keine Aktivierung, Client und Geheimnis der aktiven
Verbindung lesbar. Dann Container gestoppt, Sicherung
`/opt/mailhelp/backups/auth-upgrade-9.0.1-20261129T060404Z/auth-state-and-compose.tar.gz` (Zustand, Compose,
`.env`, Logs) und getrennt `auth-secrets-separate.tar.gz` (Schlüssel und TLS, beide 0600),
`AUTH_IMAGE_TAG=9.0.1-85352be` in `/opt/inboxstride-auth/.env`, `config --quiet`, `up -d`: `healthy`,
`https://auth.inboxstride.de/health` 200. Der Dienst schreibt Schema 3 erst beim nächsten Schreibzugriff.

Produktion und Demo mit `uploads/deploy_mailhelp_901.py`: Sicherung
`/opt/mailhelp/backups/upgrade-9.0.1-20261129T060453Z` (Container gestoppt), Health und Version 9.0.1 beider
Container geprüft. `kunde`: Sicherung `/opt/mailhelp/backups/kunde-upgrade-9.0.1-20261129T060530Z/mailhelp-kunde.tar.gz`,
Vorzustand `compose.yaml.before-9.0.1`, `config --quiet`, `up -d`; `--check-instance` wie bisher (zwei offene
Schritte: Ersteinrichtung, Betreiberzugang).

Prüfungen: `stefan.`/`kunde.inboxstride.de/anmelden`, `inboxstride.de/`, `auth.inboxstride.de/health` 200; `kunde` 308
und fremder Host 421; neue Demo-Besuchersitzung: `/`, `/mails`, `/verbrauch`, `/einstellungen` 200 ohne
Betreiberangaben, `/status` und `/hilfe` 403. Produktion seit dem Neustart: LLM, Telegram, Todoist und IServ
`access_confirmed`; einzige Fehler sind weiterhin `google_oauth token_refresh_denied` und
`google_calendar access_check_failed` (Google lehnt den Kalenderzugang seit 25.11.2026 ab). Abhilfe ab 9.0.1: in der
Produktion **Google erneut verbinden**; der neue Zugang wird nach der Anmeldung sofort verwendet.

Offen nach dem Update: Die Datenschutzseiten der Landingpage (`landing/`, Bereich `openid`) sind im Repository
aktualisiert, aber noch nicht neu veröffentlicht. Die Produktion nutzt weiter ihre eigenen Promptdateien in `runtime/`.

Rückkehr: Instanzen mit den Compose-Dateien aus `upgrade-9.0.1-20261129T060453Z` (Image `8.9.5-c0635c4`), `kunde`
mit `compose.yaml.before-9.0.1`. Anmeldedienst nur zusammen mit dem gesicherten Zustand: Container stoppen,
`state/` und `.env` aus `auth-state-and-compose.tar.gz` zurückspielen (der alte Dienst liest Schema 3 nicht),
`AUTH_IMAGE_TAG=7.9.5-2073ef0`, `up -d`; danach seit dem Update neu angelegte Verbindungen mit der lokalen
Konfiguration abgleichen. Widerrufene Provider-Tokens werden durch eine Rückkehr nicht wieder gültig.

## Landingpage: Datenschutzseiten veröffentlicht (29.11.2026)

Auf Anweisung des Betreibers vom 29.11.2026. Abgleich des aktiven Releases `brand-legal-20261118T210536Z` mit
`landing/` in Git (Commit `c52a983`): abweichend waren die Datenschutzseiten (`content/service-privacy-de.html`,
`-en.html`, `public/datenschutz/index.html`, `public/en/privacy/index.html`, Bereich `openid` aus 9.0.1) sowie
`README.md`, `ASSETS.md`, `build_site.py` und `lead_service.py` (nur Zeilenumbrüche, kein geändertes Verhalten);
alle übrigen ausgelieferten Seiten identisch. Release `20261129T063031Z-privacy-c52a983` aus den committeten
Dateien (68 Dateien) gebaut und mit `devtools/landing_install.py` installiert: Sicherung
`/opt/inboxstride/backups/pre-20261129T063049Z`, `current` umgeschaltet, Formulardienst aktiv (`NRestarts=0`,
Health 200), Zertifikat unverändert gültig, `nginx -t` erfolgreich, Mailhelp-Container unverändert.

Prüfungen: `https://inboxstride.de/`, `/en/`, `/datenschutz/`, `/en/privacy/`, `/nutzungsbedingungen/` 200,
`www.` 308; beide Datenschutzseiten nennen `openid`. Rückkehr: `/opt/inboxstride/current` auf
`releases/brand-legal-20261118T210536Z` zurückstellen und `systemctl restart inboxstride`.

Seit 9.0.4 gehört dieser Abgleich zu jedem Deployment (AGENTS.md, Serverhandbuch); Werkzeug
`devtools/landing_release.py`.

## Update aller Instanzen, des Anmeldedienstes und der Landingpage auf 9.1.32 (29.11.2026)

Auf Anweisung des Betreibers vom 29.11.2026 (Push und Auslieferung nach Abschluss von Planung 9.1):
Produktion, Demo, Kundeninstanz `kunde` und zentraler Anmeldedienst `inboxstride-auth` auf `9.1.32-9ffee69`
(Commit `9ffee699`) sowie Landingpage-Abgleich.

Host-Pakete und Grundprüfung:
- `apt-get update && apt-get upgrade -y`: `0 upgraded, 0 newly installed, 0 to remove and 0 not upgraded`.
- `nginx`: Version `1.28.3 (Ubuntu)`, `nginx -t` erfolgreich, `systemctl is-active nginx` = `active`, laufendes Binary `/usr/sbin/nginx` (kein `(deleted)`).
- `/var/run/reboot-required`: nicht vorhanden.

Landingpage:
- Abgleich gegen `/opt/inboxstride/current` (`20261129T063031Z-privacy-c52a983`) per `python -m devtools.landing_release compare` meldete Abweichung (geänderte `README.md`, Veröffentlichung erforderlich).
- Neues Release `20261129T130410Z-9ffee69` per `devtools.landing_release build` gebaut und mit `devtools/landing_install.py` installiert: HTTPS installiert (`20261129T130410Z-9ffee69`), Mailhelp-Container unverändert, `inboxstride`-Dienst `active` (`NRestarts=0`), `http://127.0.0.1:8877/health` 200.

Mailhelp und Anmeldedienst:
- Quellarchiv `git archive 9ffee699 Dockerfile README.md pyproject.toml requirements.lock src ops` nach `/opt/mailhelp/uploads/mailhelp-9.1.32-9ffee69.tar.gz` übertragen; SHA-256 `7cafddf6a7bd76b5fcdb8ddae841d59f0e6beeab832d0f591fa4373c7f1d82d2` lokal und auf dem Server identisch.
- Entpackt nach `/opt/mailhelp/releases/9.1.32-9ffee69`, gebaut `mailhelp-production:9.1.32-9ffee69` (`mailhelp.__version__ == 9.1.32`) und `inboxstride-auth:9.1.32-9ffee69` (Module `service`, `activation`, `tokens` geprüft); ungenutzter Build-Cache danach entfernt (`243,6 MB`).
- Offline-Vorprüfungen ohne Netz: `--check` gegen Kopie von `/opt/mailhelp/runtime` („Konfiguration ist gültig.“) sowie Auth-Zustandsleseprobe gegen Kopie von `/opt/inboxstride-auth/state` (`instances=1`, `connections=3`, Schema 3 unverändert).
- Anmeldedienst (`inboxstride-auth`): Container gestoppt, Sicherung `/opt/mailhelp/backups/auth-upgrade-9.1.32-20261129T130825Z` (`auth-state-and-compose.tar.gz` und getrennt `auth-secrets-separate.tar.gz`, beide `0600`), `AUTH_IMAGE_TAG=9.1.32-9ffee69` in `/opt/inboxstride-auth/.env`, `config --quiet`, `up -d`: `healthy`, `https://auth.inboxstride.de/health` 200 (`{"status": "ok"}`).
- Produktion und Demo: via `/opt/mailhelp/uploads/deploy_mailhelp_9132.py 9.1.32-9ffee69` mit konsistenter Sicherung `/opt/mailhelp/backups/upgrade-9.1.32-20261129T130847Z` (gestoppte Container); beide Container gesund und Version `9.1.32` bestätigt.
- Kundeninstanz `kunde`: Container gestoppt, Sicherung `/opt/mailhelp/backups/kunde-upgrade-9.1.32-20261129T130915Z/mailhelp-kunde.tar.gz`, Vorzustand `compose.yaml.before-9.1.32`, `config --quiet`, `up -d`: gesund und Version `9.1.32` bestätigt.

Prüfungen nach dem Wechsel:
- Alle vier Container laufen auf `9.1.32-9ffee69`.
- HTTPS 200: `stefan.inboxstride.de/anmelden`, `kunde.inboxstride.de/anmelden`, `auth.inboxstride.de/health`, `inboxstride.de/`, `/en/`, `/datenschutz/`, `/en/privacy/`, `/nutzungsbedingungen/`; fremder Host an Demo ergibt `421`.
- Neue Demo-Besuchersitzung: Start `200`, `/`, `/mails`, `/verbrauch` (`has_usd=False`), `/einstellungen` `200`; `/status` und `/hilfe` `403`.
- Produktion seit Neustart: `llm`, `telegram`, `todoist` und `iserv` jeweils `access_confirmed`; einzige Fehler bleiben die seit 25.11.2026 bekannte Google-Ablehnung (`google_oauth token_refresh_denied`).
- Hinweis Speicherplatz: Root-Dateisystem nach Deployment bei `97 %` (`582 MB` frei) durch über 20 historische Docker-Images ab `7.7.6`; unbenutzte Alt-Images wurden nicht ohne Rücksprache gelöscht.

Rückkehrverfahren:
- Produktion und Demo: Compose-Dateien aus `/opt/mailhelp/backups/upgrade-9.1.32-20261129T130847Z` (Image `mailhelp-production:9.0.1-85352be`) und `up -d --no-build --no-deps`.
- `kunde`: `/opt/mailhelp-kunde/compose.yaml.before-9.1.32` (Image `mailhelp-production:9.0.1-85352be`) und `up -d --no-build --no-deps`.
- `inboxstride-auth`: `AUTH_IMAGE_TAG=9.0.1-85352be` in `/opt/inboxstride-auth/.env` (Schema 3 unverändert; volle Sicherung liegt zusätzlich in `/opt/mailhelp/backups/auth-upgrade-9.1.32-20261129T130825Z`) und `up -d --no-build --no-deps auth`.
- Landingpage: `/opt/inboxstride/current` auf `/opt/inboxstride/releases/20261129T063031Z-privacy-c52a983` zurückstellen und `systemctl restart inboxstride`.

## Kostenlose Testaccounts: Bereitstellung und Löschablauf (9.1.34, geplant)

Stand 29.11.2026: `mailhelp-trial` und `mailhelp-trial-expire.timer` sind installiert und geprüft
(siehe den Abschnitt zum Update auf 9.2.1 unten). Der DNS-Platzhalter fehlt noch, und es gibt noch keinen Testaccount. Grundlage sind die Testvereinbarung (`/testvereinbarung/`) und die
Datenschutzhinweise der Landingpage mit den Abschnitten zur Drittlandübermittlung (`#drittland`) und zur Löschung (`#loeschung`). Jeder Tester
bekommt eine eigene Kundeninstanz wie `kunde`, aber mit zufälligem Namen (`t` und sechs Zeichen, z. B. `t4k9x2q`),
ohne personenbezogene Daten in Hostnamen, Zertifikaten oder nginx-Dateien und ohne Serverbackup. Werkzeug ist
`devtools/trial_instance.py`, ein Python-Skript nur mit Standardbibliothek.

| Bestandteil | Ort |
| --- | --- |
| Skript | `/usr/local/sbin/mailhelp-trial` (Kopie von `devtools/trial_instance.py`, root, 0755) |
| Instanzen | `/opt/mailhelp-trials/<name>/` mit `trial.json` (0600, enthält die E-Mail-Adresse), `compose.yaml` (0600), `operator.yaml` (0644, `customer_mode: true`), `operator.env` (0600, OpenRouter-Schlüssel und zentrale Anmeldung, nur als `env_file`, ab 9.3), `hosted-auth/` (65532, Instanzzertifikat, ab 9.3) und `runtime/` (65532, 0700) |
| Container, Netz, Port | Projekt `mailhelp-<name>`, Netz `mailhelp-<name>` und `inboxstride-auth` (ab 9.3), `127.0.0.1:8800–8899`, 512 MB, 0,5 CPU |
| Zentrale Anmeldung (ab 9.3) | Instanz `<name>` mit Host `<name>.inboxstride.de` im Anmeldedienst registriert; Zustandssicherung davor `/opt/mailhelp/backups/<name>-auth-state-<zeit>.tar.gz` (0600) |
| nginx | `mailhelp-<name>-http` (ACME/Umleitung) und `mailhelp-<name>-https`, wie `ops/server/nginx-kunde.example.conf` |
| TLS | Let's Encrypt `<name>.inboxstride.de`, Erneuerung über `mailhelp-cert-renew@<domain>.timer` |
| Bewertung | wie `kunde`: 1 USD je EUR, Aufschlag 900 %, Preisannahme Lernläufe `1.2` |
| Ablauf | `mailhelp-trial-expire.timer` täglich 03:15 Europe/Berlin, vor dem Serverbackup um 03:30 |
| Löschnachweis | `/opt/mailhelp-trials/deletions.jsonl`: Name, Testende, Löschzeitpunkt; keine Adresse |

### Einmalige Einrichtung (vor dem ersten Testaccount)

1. DNS: Platzhalter-A-Eintrag `*.inboxstride.de` auf die Server-IP. Das Skript bricht ab, solange
   `<name>.inboxstride.de` nicht auf dieselbe Adresse wie `inboxstride.de` zeigt. Ohne Platzhalter
   muss der Betreiber für jeden Tester einen eigenen A-Eintrag anlegen, dann ist die 24-Stunden-Frist schwer zu halten.
2. `install -m 0755 devtools/trial_instance.py /usr/local/sbin/mailhelp-trial`, danach
   `ops/server/mailhelp-trial-expire.{service,timer}` nach `/etc/systemd/system`, `systemctl daemon-reload`,
   `systemctl enable --now mailhelp-trial-expire.timer`. Die Zertifikatsvorlagen `mailhelp-cert-renew@.{service,timer}`
   legt das Skript selbst an, falls sie fehlen.
3. `/opt/mailhelp-trials` nicht in `/etc/mailhelp-backup/config.yaml` aufnehmen. Testaccounts sind laut
   Testvereinbarung von der Sicherung ausgenommen. Nur so ist die Löschung mit dem Abbau abgeschlossen; sonst lägen
   Kopien noch bis zu 14 Tage unverschlüsselt bei Dropbox.
4. OpenRouter: Für jeden Tester einen eigenen API-Schlüssel mit Kreditlimit anlegen (Key limit in USD, z. B. 5 USD
   ohne Rücksetzung). Das ist die Verbrauchsgrenze aus der Testvereinbarung Nr. 4. In den OpenRouter-Datenschutzeinstellungen
   prüfen, dass Prompt-Protokollierung und die Nutzung von Ein- und Ausgaben durch OpenRouter ausgeschaltet sind. Davon gehen die Datenschutzhinweise aus.
   Ab 9.3 übergibt der Betreiber den Schlüssel dem Skript aus einer Datei (root, 0600) oder über die Standardeingabe,
   nie als Kommandozeilenwert. Die Entscheidung zwischen einem Schlüssel je Testaccount (empfohlen) und einem
   gemeinsamen Schlüssel trifft der Betreiber (Planung 9.3, Abschnitt 3); das Skript unterscheidet beide nicht.
5. Speicherplatz: Vor dem ersten Testaccount Platz schaffen (zuletzt 97 % belegt). Jede Instanz teilt das Image,
   braucht aber Laufzeitdaten und Containerprotokolle (höchstens 15 MB).
6. Zentrale Anmeldung (ab 9.3): Das Skript braucht den Anmeldedienst unter `/opt/inboxstride-auth` (Compose-Datei,
   private CA unter `ca/`) und den laufenden Container `inboxstride-auth-auth-1`. Für `register` und `disable` hält
   es den Dienst wenige Sekunden an (genau ein zustandsschreibender Prozess, siehe Serverhandbuch) und startet ihn in
   jedem Fall wieder. In dieser Zeit melden laufende Instanzen Google-Aktionen kurz als nicht erreichbar.

### Bereitstellung innerhalb von 24 Stunden

Mindestens einmal täglich offene Anträge prüfen; `overdue: true` heißt, die zugesagte Frist ist überschritten:

```sh
sudo -u inboxstride /usr/bin/python3 /opt/inboxstride/current/lead_service.py pending --data-dir /var/lib/inboxstride/leads
```

Für jeden Antrag:

1. `mailhelp-trial create --email <adresse> --openrouter-key-file <datei>` (oder `--openrouter-key-file -` mit dem
   Schlüssel auf der Standardeingabe) legt Verzeichnis, `operator.env`, Instanzzertifikat, Registrierung im
   Anmeldedienst, Bewertungsstand, nginx, Zertifikat und Container an und wartet, bis
   `https://<name>.inboxstride.de/anmelden` antwortet. Bei einem Fehler baut das Skript alles bereits Angelegte wieder
   ab (`ROLLBACK <name>`), einschließlich der Sperre im Anmeldedienst. Meldet es einen unvollständigen Rückbau, den
   angegebenen `remove`-Befehl ausführen.
2. Betreiberprüfung: `docker exec mailhelp-<name>-mailhelp-1 mailhelp --pair --operator --config-directory /config`,
   danach `mailhelp --check-instance --online --config-directory /config`. Vor der Einrichtung des Testers ist nur
   „Ersteinrichtung offen“ erlaubt; KI-Zugang, zentrale Anmeldung und beide Online-Zeilen müssen `OK` sein.
3. Die Ersteinrichtung führt ab 9.3 der Tester selbst durch (vier Schritte, ohne KI-Schlüssel; Google über
   **Mit Google verbinden**). Kundencode mit `docker exec mailhelp-<name>-mailhelp-1 mailhelp --pair --config-directory /config`
   erzeugen. Der Code ist zehn Minuten gültig; bei späterem Versand dem Tester stattdessen den Zeitpunkt nennen und
   den Code dann frisch erzeugen.
4. Dem Tester per E-Mail schicken: Adresse, Kundencode und dessen Gültigkeit, Hinweis auf App-Passwort/IMAP, Testende
   (`ends_at` aus `mailhelp-trial list`), verfügbare Anbindungen und den Link zur Testvereinbarung.
5. `… lead_service.py provisioned --data-dir /var/lib/inboxstride/leads --email <adresse> --instance <name>`;
   damit verschwindet der Antrag aus `pending`.

Kann ein Antrag nicht angenommen werden (alle Plätze belegt), dem Antragsteller innerhalb der 24 Stunden absagen und
den Antrag mit `lead_service.py delete … --email <adresse>` löschen.

### Löschablauf

Ein Testaccount endet nach 30 Tagen (`--days`, höchstens 90), auf Wunsch des Testers oder mit dem Widerruf seiner
Einwilligung in die Drittlandübermittlung. Am Testende löscht der Timer die Instanz in der folgenden Nacht
(`remove-expired --yes`). Bei vorzeitigem Ende oder Widerruf löscht der Betreiber sie sofort:

```sh
mailhelp-trial remove <name> --confirm <name>
```

Das Skript entfernt in dieser Reihenfolge: Container, Netz und Containerprotokolle (`compose down --volumes`), die
Registrierung im Anmeldedienst (`disable`: Instanz gesperrt, ihre Verbindungen getrennt und deren Refresh-Tokens
gelöscht; ab 9.3), den Erneuerungs-Timer, beide nginx-Sites (danach `nginx -t` und reload), das Zertifikat (`certbot delete`), den Testantrag
im Formularspeicher, lokale Update- und Anmeldedienst-Sicherungen `/opt/mailhelp/backups/<name>-*` und das
Instanzverzeichnis mit Laufzeitdaten, Inhaltsprotokollen, Lernbestand, `.env`, `operator.env` und Instanzzertifikat. Zum Schluss prüft es, dass weder Container noch Verzeichnis
übrig sind, und schreibt den Löschnachweis. Bleibt etwas übrig, endet der Befehl mit `FEHLER` und Exitcode 1; dann
die Ursache beheben und denselben Befehl wiederholen. Jeder Schritt verträgt bereits entfernte Teile.

Danach von Hand (das Skript nennt den Schritt): den eigenen OpenRouter-Schlüssel des Testers im OpenRouter-Konto
löschen und den Tester per E-Mail über die Löschung informieren.
Seine Mails im Postfach und bestätigte Einträge bei Kalender- und Aufgabenanbietern bleiben bestehen. Er sollte das
App-Passwort widerrufen. Nicht mehr benötigte DNS-Einträge (nur ohne Platzhalter) entfernen.

### Deployment

Testaccounts laufen mit demselben Image wie Produktion, Demo und `kunde`. Nach deren Update
`mailhelp-trial set-image mailhelp-production:<version>` ausführen: Compose-Datei umstellen, `up -d`, Bereitschaft prüfen.
Laufzeitdaten bleiben erhalten. Rückkehr: denselben Befehl mit dem vorherigen Image.

## Update aller Instanzen und der Landingpage auf 9.2.1 (29.11.2026)

Auf Anweisung des Betreibers vom 29.11.2026 (Commit, Push und Deployment): Produktion, Demo und `kunde` auf
`mailhelp-production:9.2.1-988f55b` (Commit `988f55b8`), Landingpage mit Testaccount-Angebot und Planung 9.2,
Installation des Testaccount-Werkzeugs. Der Anmeldedienst bleibt `inboxstride-auth:9.1.32-9ffee69`, weil
`src/inboxstride_auth` und `ops/auth` seit 9.1.32 unverändert sind.

Host-Pakete und Grundprüfung:
- `apt-get update && apt-get upgrade -y`: `0 upgraded, 0 newly installed, 0 to remove and 0 not upgraded`.
- nginx 1.28.3, `nginx -t` erfolgreich, aktiv, laufendes Binary `/usr/sbin/nginx`; `/var/run/reboot-required` nicht vorhanden.

Speicherplatz:
- Vor dem Deployment 584 MB frei, nach dem Image-Build 236 MB. Die Update-Sicherung der Produktion braucht rund 220 MB.
  Ungenutzter Build-Cache entfernt (9 MB).
- Mit Freigabe des Betreibers gelöscht: die Update-Sicherungen `upgrade-7.5.5` bis `upgrade-8.5.4` (14 Sätze) sowie
  `pre-8.4.2-*` (2) und `pre-recover-450553d4-*` unter `/opt/mailhelp/backups`. Erhalten bleiben alle Images und
  die Sicherungen ab `upgrade-8.8.7`, alle `kunde-upgrade-*`, `auth-upgrade-*` und `pre-6.x`/`pre-7.x`. Danach
  3,5 GB frei (81 %), nach dem Deployment 3,3 GB (83 %).

Landingpage:
- `devtools.landing_release compare` gegen `20261129T130410Z-9ffee69` meldete Abweichungen (neue Startseite,
  Testvereinbarung, Datenschutz, Formulardienst).
- Release `20261129T193535Z-988f55b` gebaut und mit `landing_install.py` installiert: HTTPS installiert,
  Mailhelp-Container unverändert, `inboxstride` aktiv (`NRestarts=0`), `/health` 200.
- HTTPS 200: `/`, `/en/`, `/testvereinbarung/`, `/en/trial-agreement/`, `/datenschutz/`, `/en/privacy/`,
  `/nutzungsbedingungen/`, `/impressum/`, `/danke/`. Live enthalten sind der Hinweis auf kostenlose Testaccounts mit 24-Stunden-Bereitstellung,
  das Pflichtfeld `transfer`, der Anker `#drittland` und der Abschnitt zur Statistik in der Demo. Ein POST ohne Drittland-Einwilligung
  ergibt 400 und speichert nichts.

Mailhelp:
- `git archive 988f55b8 Dockerfile README.md pyproject.toml requirements.lock src ops devtools/trial_instance.py` nach
  `/opt/mailhelp/uploads/mailhelp-9.2.1-988f55b.tar.gz` (SHA-256 `908d9c45…5cef2e454`, lokal und auf dem Server
  gleich), entpackt nach `/opt/mailhelp/releases/9.2.1-988f55b`, Image `mailhelp-production:9.2.1-988f55b`
  (Version 9.2.1).
- Offline-`--check` ohne Netz gegen eine Kopie von `/opt/mailhelp/runtime`: „Konfiguration ist gültig.“
- Produktion und Demo mit `/opt/mailhelp/uploads/deploy_mailhelp_921.py 9.2.1-988f55b` (aus `deploy_mailhelp_9132.py`
  abgeleitet: alte Version `9.1.32-9ffee69`, Sicherungsname und Versionsprüfung `9.2.1`): konsistente Sicherung
  `/opt/mailhelp/backups/upgrade-9.2.1-20261129T193943Z`, beide Hosts gesund, Version 9.2.1 in beiden Containern.
- `kunde`: Container gestoppt, Sicherung `/opt/mailhelp/backups/kunde-upgrade-9.2.1-20261129T194038Z/mailhelp-kunde.tar.gz`,
  Vorzustand `compose.yaml.before-9.2.1`, Image umgestellt, `config --quiet`, `up -d`. `/anmelden` 200, Version 9.2.1,
  `--check-instance` unverändert (Ersteinrichtung und Betreiberzugang offen, Betreiberentscheidung 27.11.2026).

Testaccount-Werkzeug:
- `install -m 0755 … /usr/local/sbin/mailhelp-trial`, `mailhelp-trial-expire.{service,timer}` nach `/etc/systemd/system`,
  `daemon-reload`, `enable --now mailhelp-trial-expire.timer` (nächster Lauf 30.11.2026 03:15 CET).
- **Fehlgeschlagener erster Versuch:** Die Fassung aus 9.2.1 hatte keine Shebang-Zeile und CRLF-Zeilenenden; der
  Aufruf `mailhelp-trial list` scheiterte mit `$'\r': command not found`. Behoben in 9.2.2 (siehe CHANGELOG). Die
  LF-Fassung aus dem Index von 9.2.2 ist installiert: `mailhelp-trial list` Exitcode 0, manueller Start des Dienstes
  meldet null entfernte Testaccounts.
- `/opt/mailhelp-trials` existiert noch nicht und ist nicht in der Backup-Konfiguration. `*.inboxstride.de` löst nicht
  auf: Vor dem ersten Testaccount muss der Betreiber den DNS-Platzhalter anlegen.

Prüfungen nach dem Wechsel:
- HTTPS 200: `stefan.inboxstride.de/anmelden`, `kunde.inboxstride.de/anmelden`, `auth.inboxstride.de/health`,
  `inboxstride.de/`. Die Demo leitet wie bisher weiter (303) und zeigt danach im Seitentitel und im Kopf
  die Marke inboxstride Demo sowie den Rücklink zur Landingpage. Die CSP der Demo bleibt `script-src 'self'` ohne Google (Statistik aus).
- Produktion seit Neustart: `iserv`, `llm`, `telegram`, `todoist` `access_confirmed`. Einziger Fehler ist die seit
  25.11.2026 bekannte Google-Ablehnung (`token_refresh_denied`); der Betreiber muss Google neu verbinden.

Rückkehrverfahren:
- Produktion und Demo: Compose-Dateien aus `/opt/mailhelp/backups/upgrade-9.2.1-20261129T193943Z` (Image
  `mailhelp-production:9.1.32-9ffee69`) zurückkopieren und `up -d --no-build --no-deps`.
- `kunde`: `/opt/mailhelp-kunde/compose.yaml.before-9.2.1` zurückkopieren und `up -d`.
- Landingpage: `/opt/inboxstride/current` auf `/opt/inboxstride/releases/20261129T130410Z-9ffee69` zurückstellen und
  `systemctl restart inboxstride`. Seit 9.2.1 gespeicherte Testanträge bleiben erhalten; die ältere Fassung liest
  sie (nur `email` und `created_at` sind erforderlich).
- Testaccount-Werkzeug: `systemctl disable --now mailhelp-trial-expire.timer` und Skript entfernen.

## Google-Zugang der Produktion wiederhergestellt (30.11.2026)

Befund: Seit 25.11.2026 lehnte Google die Erneuerung des lokalen Kalenderzugangs der Produktion ab
(`token_refresh_denied`, HTTP 400). Die Google-App steht im Status `Testing`; dort verfallen Refresh-Tokens nach
sieben Tagen. Der Neuverbindungsversuch des Betreibers am 30.11.2026 um 09:30 UTC kam bis zur Prüfung des neuen
Kandidaten `4008b84a…`. Der Anmeldedienst lehnte die Aktivierung dann ab (`/intern/activation/prepare`,
`connection_changed`). Ursache: Für `profile:1`/`calendar` war dort noch die Verbindung `785bb2f8…` (Generation 3,
Google-Pilot vom 20.11.2026) aktiv. Die Produktion kannte sie nicht und meldete deshalb keine bisherige Verbindung.
Die Abweichung stand schon im Serverhandbuch; jede Wiederholung wäre gescheitert.

Sofortmaßnahme (auf Anweisung des Betreibers):
- Sicherung `/opt/mailhelp/backups/auth-orphan-disconnect-20261130T093443Z` (`auth-state.tar.gz` und getrennt
  `auth-secrets-separate.tar.gz`, beide 0600).
- Prüfung: Die Kennung kommt in `/opt/mailhelp/runtime/config.yaml` nicht vor.
- Trennung über die reguläre mTLS-Schnittstelle aus dem Produktionscontainer (`HostedAuthClient`,
  `/intern/disconnect`), nicht durch Bearbeiten der Zustandsdatei: Antwort `disconnected`, Ereignis
  `internal_completed /intern/disconnect`.

Ergebnis: Der nächste automatische Versuch der Produktion (09:35 UTC) aktivierte den Kandidaten vollständig
(`prepared` → `committing` → `installing`, zentral `prepare`, `commit`, `finalize`). `4008b84a…` ist aktiv
(Generation 1) und in `config.yaml` als `google_connection` eingetragen. Google nahm die Zugangsdaten an
(`token_credentials_accepted`); seitdem gab es keine Ablehnung mehr. Der Vorgang steht auf `needs_target`: Der
Betreiber bestätigt den Zielkalender einmal unter `/google/kalender`.

Rückkehr: nicht vorgesehen, weil die getrennte Verbindung abgelaufen war. Die Sicherung erlaubt bei gestopptem
Anmeldedienst die Wiederherstellung des vorherigen Zustands.

Dauerhafte Behebung im Code: 9.2.3 (verwaiste Verbindungen werden bei der nächsten Anmeldung ersetzt). Solange die
Google-App im Status `Testing` bleibt, verfällt auch der neue Zugang nach sieben Tagen; dann „Mit Google verbinden“
erneut ausführen. Endgültig hilft nur die Umstellung auf `In production` mit Verifizierung.

## Update aller Instanzen und des Anmeldedienstes auf 9.2.3 (30.11.2026)

Auf Anweisung des Betreibers vom 30.11.2026 (Commit, Push und Deployment): Anmeldedienst, Produktion, Demo und
`kunde` auf `9.2.3-8c7222e` (Commit `8c7222e5`, Behebung verwaister zentraler Verbindungen).

Host-Pakete und Grundprüfung:
- `apt-get update && apt-get upgrade -y`: ein Paket aktualisiert (`rsyslog` 8.2512.0-1ubuntu4.2 → 4.3).
- nginx 1.28.3, `nginx -t` erfolgreich, aktiv, laufendes Binary `/usr/sbin/nginx`; `/var/run/reboot-required` nicht vorhanden.
- Speicher vor dem Deployment 3,2 GB frei (83 %), danach 2,8 GB (86 %); ungenutzter Build-Cache entfernt (243,7 MB).

Landingpage: `devtools.landing_release compare` gegen `20261129T193535Z-988f55b` meldete keine Abweichung; kein
neues Release.

Mailhelp und Anmeldedienst:
- `git archive 8c7222e5 Dockerfile README.md pyproject.toml requirements.lock src ops devtools/trial_instance.py` nach
  `/opt/mailhelp/uploads/mailhelp-9.2.3-8c7222e.tar.gz` (SHA-256 `155f49a0…a7f0ca7`, lokal und auf dem Server gleich),
  entpackt nach `/opt/mailhelp/releases/9.2.3-8c7222e`. Images `mailhelp-production:9.2.3-8c7222e` (Version 9.2.3) und
  `inboxstride-auth:9.2.3-8c7222e` (Route `/intern/slot` vorhanden).
- Offline-`--check` ohne Netz gegen eine Kopie von `/opt/mailhelp/runtime`: „Konfiguration ist gültig.“ Der erste
  Aufruf mit `python -m mailhelp` scheiterte, weil das Paket keinen `__main__` hat; richtig ist der Einstiegspunkt des
  Images (`mailhelp --check`). Die Prüfung wurde damit nachgeholt.
- Anmeldedienst: Container gestoppt, Sicherung `/opt/mailhelp/backups/auth-upgrade-9.2.3-20261130T132224Z`
  (`auth-state-and-compose.tar.gz` und getrennt `auth-secrets-separate.tar.gz`, beide 0600),
  `AUTH_IMAGE_TAG=9.2.3-8c7222e`, `config --quiet`, `up -d --no-build auth`: `healthy`, `/health` 200.
- Produktion und Demo mit `/opt/mailhelp/uploads/deploy_mailhelp_923.py 9.2.3-8c7222e` (aus `deploy_mailhelp_921.py`
  abgeleitet: alte Version `9.2.1-988f55b`, Sicherungsname und Versionsprüfung `9.2.3`): konsistente Sicherung
  `/opt/mailhelp/backups/upgrade-9.2.3-20261130T132353Z`, beide Hosts gesund, Version 9.2.3 in beiden Containern.
- `kunde`: Container gestoppt, Sicherung `/opt/mailhelp/backups/kunde-upgrade-9.2.3-20261130T132446Z/mailhelp-kunde.tar.gz`,
  Vorzustand `compose.yaml.before-9.2.3`, Image umgestellt, `config --quiet`, `up -d`: `/anmelden` 200, Version 9.2.3.

Prüfungen nach dem Wechsel:
- Alle vier Container auf `9.2.3-8c7222e`. HTTPS 200: `stefan.inboxstride.de/anmelden`, `kunde.inboxstride.de/anmelden`,
  `auth.inboxstride.de/health`, `inboxstride.de/`, `/en/`, `/testvereinbarung/`; die Demo leitet wie bisher weiter (303).
- Aus dem Produktionscontainer über mTLS: `/intern/providers` meldet `features: ["slot"]` und Protokolle 1 und 2;
  `/intern/slot` für `profile:1`/`calendar` liefert genau `4008b84a…`, dieselbe Kennung wie `google_connection` in
  `config.yaml`. Zentrale und lokale Sicht stimmen überein.
- Produktion seit Neustart: `iserv`, `llm`, `telegram`, `todoist` `access_confirmed`. Google meldet keine Ablehnung mehr,
  nur noch „Angemeldet – Ziel auswählen“: Der Betreiber bestätigt den Zielkalender unter `/google/kalender`.
- Die neue Aufbewahrungsregel für Update-Sicherungen (drei je Ziel) war bei diesem Deployment noch nicht in Git
  festgeschrieben und wurde nicht angewendet; es wurden keine Sicherungen gelöscht.

Rückkehrverfahren:
- Anmeldedienst: `AUTH_IMAGE_TAG=9.1.32-9ffee69` in `/opt/inboxstride-auth/.env` und `up -d --no-build --no-deps auth`
  (Zustand Schema 3 unverändert; ältere Instanzen nutzen `/intern/slot` nicht).
- Produktion und Demo: Compose-Dateien aus `/opt/mailhelp/backups/upgrade-9.2.3-20261130T132353Z` (Image
  `mailhelp-production:9.2.1-988f55b`) zurückkopieren und `up -d --no-build --no-deps`.
- `kunde`: `/opt/mailhelp-kunde/compose.yaml.before-9.2.3` zurückkopieren und `up -d`.

## Update aller Instanzen und des Anmeldedienstes auf 9.3.1 (30.11.2026)

Auf Anweisung des Betreibers vom 30.11.2026 (nach bestandener Prüfung Commit, Push und Deployment): Anmeldedienst,
Produktion, Demo und `kunde` auf `9.3.1-bba6803` (Commit `bba68036`, Planung 9.3; enthält auch 9.2.5). Die Umstellung
von `kunde` auf Betreiber-KI-Zugang und zentrale Anmeldung (Planung 9.3, AP6) war **nicht** Teil dieses Deployments.

Host-Pakete und Grundprüfung:
- `apt-get update && apt-get upgrade -y`: keine Pakete offen.
- nginx 1.28.3, `nginx -t` erfolgreich, aktiv, laufendes Binary `/usr/sbin/nginx`; `/var/run/reboot-required` nicht vorhanden.
- Speicher vor dem Deployment 2,8 GB frei (86 %), danach 2,1 GB (89 %). Es wurden keine Images oder Sicherungen gelöscht.

Landingpage: `devtools.landing_release compare` gegen `20261129T193535Z-988f55b` meldete keine Abweichung; kein
neues Release.

Mailhelp und Anmeldedienst:
- `git archive bba68036 Dockerfile README.md pyproject.toml requirements.lock src ops devtools/trial_instance.py` nach
  `/opt/mailhelp/uploads/mailhelp-9.3.1-bba6803.tar.gz` (SHA-256 `10ac3d35…6719ac17`, lokal und auf dem Server gleich),
  entpackt nach `/opt/mailhelp/releases/9.3.1-bba6803`. Images `mailhelp-production:9.3.1-bba6803` (Version 9.3.1) und
  `inboxstride-auth:9.3.1-bba6803` (`disable` trennt Verbindungen).
- Offline-`mailhelp --check` ohne Netz gegen eine Kopie von `/opt/mailhelp/runtime`: „Konfiguration ist gültig.“
- Anmeldedienst: Container gestoppt, Sicherung `/opt/mailhelp/backups/auth-upgrade-9.3.1-20261130T162334Z`
  (`auth-state-and-compose.tar.gz` und getrennt `auth-secrets-separate.tar.gz`, beide 0600, dazu `env.before`),
  `AUTH_IMAGE_TAG=9.3.1-bba6803`, `config --quiet`, `up -d --no-build auth`: `healthy`, `/health` 200.
- Produktion und Demo mit `/opt/mailhelp/uploads/deploy_mailhelp_931.py 9.3.1-bba6803` (aus `deploy_mailhelp_923.py`
  abgeleitet: alte Version `9.2.3-8c7222e`, Sicherungsname und Versionsprüfung `9.3.1`): konsistente Sicherung
  `/opt/mailhelp/backups/upgrade-9.3.1-20261130T162413Z`, beide Hosts gesund, Version 9.3.1 in beiden Containern.
- `kunde`: Container gestoppt, Sicherung `/opt/mailhelp/backups/kunde-upgrade-9.3.1-20261130T162453Z/mailhelp-kunde.tar.gz`,
  Vorzustand `compose.yaml.before-9.3.1`, Image umgestellt, `config --quiet`, `up -d`: `/anmelden` 200, Version 9.3.1.
  Das Prüfskript brach nach dem Start ab, weil `curl` während des Hochfahrens eine leere Antwort erhielt und `set -e`
  aktiv war; die Prüfungen wurden ohne `set -e` nachgeholt und bestanden.
- Testaccount-Werkzeug: vorherige Fassung gesichert als `/opt/mailhelp/backups/mailhelp-trial.before-9.3.1`, neue Fassung
  aus dem Release mit `install -m 0755` (ohne CR), `mailhelp-trial list` fehlerfrei, `create` verlangt
  `--openrouter-key-file`. Es gibt weiterhin keinen Testaccount; `mailhelp-trial-expire.timer` aktiv.

Prüfungen nach dem Wechsel:
- Alle vier Container auf `9.3.1-bba6803`. HTTPS 200: `stefan.inboxstride.de/anmelden`, `kunde.inboxstride.de/anmelden`,
  `auth.inboxstride.de/health`, `inboxstride.de/`, `/en/`, `/testvereinbarung/`; die Demo leitet wie bisher weiter (303).
- Aus dem Produktionscontainer über mTLS: `/intern/providers` meldet `features: ["slot"]`.
- Produktion seit Neustart: `iserv`, `llm`, `telegram`, `todoist` `access_confirmed`. Ein `mail_failed` für eine Mail im
  Ordner „Entwurf“ trat bereits vor dem Deployment auf (15:42 UTC) und ist davon unabhängig.
- `kunde`: `mailhelp --check-instance` meldet Kundenmodus, Bewertungsstand und Preisannahme `OK`; `FEHLT` sind
  KI-Zugang, zentrale Anmeldung (beides AP6), Ersteinrichtung und Betreiberzugang. Der Einrichtungsentwurf
  (`completed_step: 2`) blieb erhalten und führt jetzt direkt zu Kalender und Aufgaben. Sitzungen aus der bisherigen
  Einrichtung trugen keine Rolle und gelten im Kundenmodus nicht mehr: Für `kunde` ist ein neuer Code nötig
  (`docker logs --tail 3 mailhelp-kunde-mailhelp-1` oder `mailhelp --pair`).
- Die Aufbewahrungsregel für Update-Sicherungen (drei je Ziel) ist weiterhin nicht in Git festgeschrieben und wurde
  nicht angewendet; es wurden keine Sicherungen gelöscht.

Rückkehrverfahren:
- Anmeldedienst: `AUTH_IMAGE_TAG=9.2.3-8c7222e` in `/opt/inboxstride-auth/.env` (oder `env.before` aus der Sicherung)
  und `up -d --no-build --no-deps auth`; Zustand unverändert.
- Produktion und Demo: Compose-Dateien aus `/opt/mailhelp/backups/upgrade-9.3.1-20261130T162413Z` (Image
  `mailhelp-production:9.2.3-8c7222e`) zurückkopieren und `up -d --no-build --no-deps`.
- `kunde`: `/opt/mailhelp-kunde/compose.yaml.before-9.3.1` zurückkopieren und `up -d`.
- Testaccount-Werkzeug: `/opt/mailhelp/backups/mailhelp-trial.before-9.3.1` nach `/usr/local/sbin/mailhelp-trial`.

## KI-Zugang des Betreibers für `kunde` (01.12.2026)

Auf Anweisung des Betreibers vom 01.12.2026 („Trage auf dem Server diesen OpenRouter-Schlüssel für Kunden ein“):
Teil von Planung 9.3, AP6. Zentrale Anmeldung (Instanzzertifikat, `register`) ist **nicht** Teil dieses Schritts.

- Vorzustand gesichert: `/opt/mailhelp-kunde/compose.yaml.before-operator-env`. Laufzeitdaten unverändert.
- `/opt/mailhelp-kunde/operator.env` neu angelegt (root, 0600), Inhalt nur `OPENROUTER_API_KEY`; der Wert wurde über
  die Standardeingabe der SSH-Sitzung geschrieben, nicht als Befehlsargument auf dem Server. Der Schlüssel liegt nicht
  in Git und nicht in der Serverdokumentation; seine Sicherung folgt der getrennten Sicherung der Zugangsdaten.
- `compose.yaml`: unter `services.mailhelp` `env_file: ./operator.env` ergänzt, `config --quiet`, `up -d`
  (Image unverändert `mailhelp-production:9.3.1-bba6803`).
- Prüfung: `https://kunde.inboxstride.de/anmelden` 200. `mailhelp --check-instance --online` meldet `OK` für
  Kundenmodus, Bewertungsstand, Preisannahme, „KI-Zugang des Betreibers gesetzt“ und „OpenRouter nimmt den Schlüssel
  an, Modelle verfügbar“. `FEHLT` bleiben zentrale Anmeldung (AP6, Rest), Ersteinrichtung und Betreiberzugang
  (Exitcode 1, erwartet). Container-Protokoll und Laufzeitdaten enthalten den Schlüssel nicht (`grep` ohne Treffer).
- Offen: zentrale Anmeldung für `kunde` (Zertifikat, Registrierung, Netz `inboxstride-auth`); neuer Kopplungscode für
  die Einrichtung.

Rückkehrverfahren: `compose.yaml.before-operator-env` nach `compose.yaml` kopieren, `up -d`, danach `operator.env`
löschen und den Schlüssel bei Bedarf im OpenRouter-Konto widerrufen.

## Zentrale Anmeldung für `kunde` (01.12.2026, Planung 9.3, AP6)

Auf Freigabe des Betreibers vom 01.12.2026 („du hast die Freigabe … der Schlüssel ist auch für zukünftige
Testaccounts“). Schlüsselmodell damit entschieden: ein gemeinsamer OpenRouter-Schlüssel für Kundeninstanzen und
Testaccounts. Eine Kopie liegt für `mailhelp-trial create --openrouter-key-file` unter
`/root/mailhelp-secrets/openrouter-customers.key` (Verzeichnis 0700, Datei 0600, root).

- Sicherung vorher: `/opt/mailhelp/backups/kunde-ap6-20261201T063811Z` (0700) mit `compose.yaml`, `operator.env`
  (0600) und `auth-state.tar.gz` (Zustand des Anmeldedienstes bei angehaltenem Dienst, 0600).
- Instanzzertifikat mit `inboxstride-auth:9.3.1-bba6803 issue /ca /out kunde` in einem Container ohne Netz,
  `ca.pem` dazu, `/opt/mailhelp-kunde/hosted-auth` an 65532 (0700/0600).
- `register kunde kunde.inboxstride.de /register/kunde.pem` bei angehaltenem Anmeldedienst: Instanz und Host stehen im
  Zustand. **Störung:** Das Prüfskript lief per SSH auf der Standardeingabe; `docker compose run -T` las den Rest des
  Skripts, sodass der Neustart des Dienstes nicht mehr ausgeführt wurde. Sofort bemerkt und von Hand gestartet
  (`up -d --no-deps auth`), Ausfall rund 15 Sekunden (06:38 UTC), danach `healthy`, `/health` 200. Die Produktion
  meldete in dieser Zeit keinen Fehler. Folgerung im Serverhandbuch: solche Aufrufe nur mit `</dev/null`.
- `operator.env` um `MAILHELP_HOSTED_AUTH_URL/INSTANCE/CERT/KEY/CA` ergänzt; `compose.yaml` um
  `./hosted-auth:/hosted-auth:ro` und das externe Netz `inboxstride-auth`; `config --quiet`, `up -d`.
- Prüfung: `mailhelp --check-instance --online` meldet `OK` für Kundenmodus, Bewertungsstand, Preisannahme, KI-Zugang,
  zentrale Anmeldung, OpenRouter online und „zentrale Anmeldung über mTLS erreichbar“; `FEHLT` nur Ersteinrichtung und
  Betreiberzugang (erwartet).
- Befund danach: Der bestehende Entwurf bot in Schritt 3 weiter eigene `GOOGLE_OAUTH_*`-Felder an, weil `hosted_auth`
  nur beim Anlegen eines Entwurfs übernommen wurde. Behoben in 9.3.4 (Regressionstest); der Entwurf wurde auf dem
  Server nicht von Hand geändert.

Rückkehrverfahren: `compose.yaml` und `operator.env` aus der Sicherung zurückkopieren, `up -d`; Instanz mit
`disable kunde` sperren (bei angehaltenem Dienst, `</dev/null`) oder Zustand aus `auth-state.tar.gz` zurückspielen;
`hosted-auth/` löschen.

## `kunde` auf 9.3.4 und 9.3.5, Demovideo für die Google-Verifizierung (01.12.2026)

Im Rahmen der Freigabe für AP6 und des Auftrags, das Demovideo für Google direkt zu erstellen; Produktion, Demo und
Anmeldedienst blieben auf `9.3.1-bba6803`.

- Host vor jedem Wechsel: `apt-get update`/`upgrade` ohne offene Pakete, `nginx -t` erfolgreich, kein
  `/var/run/reboot-required`; Landingpage seit `13f55ab8` unverändert (kein neues Release).
- 9.3.4 (`fad50ac3`, Image `mailhelp-production:9.3.4-fad50ac`, Archiv-SHA-256 `5438f632…4fdacd`): Sicherung
  `/opt/mailhelp/backups/kunde-upgrade-9.3.4-20261201T065942Z`, Rückkehrdatei `compose.yaml.before-9.3.4`. Danach bot
  der Einrichtungsentwurf „Mit Google verbinden“ über Inboxstride an.
- 9.3.5 (`a2c2e27e`, Image `mailhelp-production:9.3.5-a2c2e27`, Archiv-SHA-256 `40e69bf2…c33776`): Sicherung
  `/opt/mailhelp/backups/kunde-upgrade-9.3.5-20261201T110717Z`, Rückkehrdatei `compose.yaml.before-9.3.5`. Anlass:
  Nach „Verbindung trennen“ scheiterte jedes erneute Verbinden mit `connection_changed` (Anmeldedienst-Ereignis
  `internal_refused` an `/intern/activation/prepare`).
- Prüfung jeweils: `/anmelden` 200, Version im Container, `--check-instance --online` mit allen Betreiberzeilen `OK`.
- Google: Die Verbindung des Betreiberkontos wurde in `kunde` getrennt; `kunde` ist jetzt mit einem gesonderten
  Testkonto verbunden (Kalender dieses Kontos, Verbindung aktiv, Ziel ausgewählt). Die Ersteinrichtung steht weiter bei
  Schritt 3 von 4; für den Abschluss fehlt die Wahl des Aufgabendienstes.
- Demovideo (1:39 min, Englisch): Landingpage, Datenschutzerklärung, Mailhelp-Einrichtung, „Connect with Google“,
  Hinweis zur nicht überprüften App, Zustimmung mit den drei Kalender-Scopes und Client-ID in der Adressleiste,
  Rückkehr, Kalenderauswahl. Die Datei liegt außerhalb von Git beim Betreiber. Aufgenommen mit einem Chrome ohne
  Automatisierungsschalter und einem Wegwerfprofil, das danach gelöscht wurde; verworfene Aufnahmen mit privaten
  Bildschirminhalten wurden gelöscht.

Rückkehrverfahren: `compose.yaml.before-9.3.5` (Image `9.3.4-fad50ac`) oder `compose.yaml.before-9.3.4` (Image
`9.3.1-bba6803`) nach `compose.yaml` kopieren und `up -d`; bei Bedarf Laufzeitdaten aus der jeweiligen Sicherung.

## Anmeldedienst und `kunde` auf 9.3.8, Landingpage, Aufbewahrung (02.12.2026)

Auf Anweisung des Betreibers vom 01.12.2026 (offene Punkte beheben, `kunde` nutzt Google Tasks; Auswahl „Tasks-Scope
einbauen“ mit Auslieferung an Anmeldedienst und `kunde`): Anmeldedienst und `kunde` auf `9.3.8-42162fe` (Commit
`42162fe7`, enthält 9.3.7). Produktion und Demo blieben ohne gesonderte Freigabe auf `9.3.1-bba6803`.

Host-Pakete und Grundprüfung:
- `apt-get update && apt-get upgrade -y`: aktualisiert git/git-man 2.53.0-1ubuntu1.2, jq/libjq1 1.8.1-4ubuntu2.1,
  libexpat1 2.7.4-1ubuntu0.4, libsasl2 2.1.28+dfsg1-9ubuntu3.1, libslang2 2.3.3-5ubuntu0.1; needrestart startete
  `inboxstride.service` (Formulardienst) und weitere Systemdienste neu, keine Container betroffen.
- nginx 1.28.3, `nginx -t` erfolgreich, aktiv, laufendes Binary `/usr/sbin/nginx`; kein `/var/run/reboot-required`.
- Speicher vor dem Deployment 975 MB frei (95 %), nach den Images 647 MB, am Ende 632 MB (97 %). Keine Images gelöscht.

Mailhelp und Anmeldedienst:
- `git archive 42162fe7 Dockerfile README.md pyproject.toml requirements.lock src ops devtools/trial_instance.py` nach
  `/opt/mailhelp/uploads/mailhelp-9.3.8-42162fe.tar.gz` (SHA-256 `098acbf0…5297ae04b4c134`, lokal und auf dem Server
  gleich), entpackt nach `/opt/mailhelp/releases/9.3.8-42162fe`. Images `mailhelp-production:9.3.8-42162fe` (Version
  9.3.8) und `inboxstride-auth:9.3.8-42162fe` (enthält `TASKS_SCOPE`).
- Anmeldedienst: Container gestoppt, Sicherung `/opt/mailhelp/backups/auth-upgrade-9.3.8-20261202T082825Z`
  (`auth-state-and-compose.tar.gz`, getrennt `auth-secrets-separate.tar.gz`, `env.before`, alles 0600),
  `AUTH_IMAGE_TAG=9.3.8-42162fe`, `config --quiet`, `up -d --no-build auth`: `healthy`, `https://auth.inboxstride.de/health`
  200. Der Zustand des Dienstes ist unverändert (kein neues Schema). Die Produktion meldete danach keine Fehler.
- `kunde`: Container gestoppt, Sicherung `/opt/mailhelp/backups/kunde-upgrade-9.3.8-20261202T082910Z/mailhelp-kunde.tar.gz`,
  Rückkehrdatei `compose.yaml.before-9.3.8`, Image umgestellt, `config --quiet`, `up -d`: `/anmelden` 200, Version 9.3.8,
  `--config-directory /config --check-instance --online` mit allen Betreiberzeilen `OK` (offen nur Ersteinrichtung
  und Betreiberzugang). Über mTLS meldet `/intern/providers` jetzt `features: ["google_tasks", "slot"]`.
- Keine Testaccounts vorhanden (`mailhelp-trial list` leer); `set-image` entfällt.

Landingpage: `devtools.landing_release compare` gegen `20261129T193535Z-988f55b` meldete die geänderte
Datenschutzerklärung (DE/EN, Scope `tasks`, Stand 2. Dezember 2026). Neues Release `20261202T082959Z-42162fe` mit
`landing_install.py` installiert (laut Werkzeug blieb der Mailhelp-Container unverändert; Sicherung
`/opt/inboxstride/backups/pre-20261202T083017Z`). `inboxstride.de/`, `/en/`, `/datenschutz/`, `/en/privacy/` 200, beide
Datenschutzseiten zeigen den neuen Stand und `tasks`; Formulardienst `http://127.0.0.1:8877/health` antwortet.

Aufbewahrung der Update-Sicherungen (erste Anwendung der Regel, nur für die aktualisierten Ziele):
- Anmeldedienst (`/opt/mailhelp/backups/auth-upgrade-*`): behalten `9.2.3-20261130T132224Z`, `9.3.1-20261130T162334Z`,
  `9.3.8-20261202T082825Z`; gelöscht `9.0.1-20261129T060404Z`, `9.1.32-20261129T130825Z`.
- `kunde` (`/opt/mailhelp/backups/kunde-upgrade-*` mit den zugehörigen `/opt/mailhelp-kunde/compose.yaml.before-<version>`):
  behalten 9.3.4, 9.3.5, 9.3.8; gelöscht 8.7.4, 8.7.9, 8.7.15, 8.8.7, 8.9.5, 9.0.1, 9.1.32, 9.2.1, 9.2.3, 9.3.1.
  `compose.yaml.before-operator-env`, `operator.yaml.before-8.7.4` und `kunde-ap6-20261201T063811Z` sind keine
  Update-Sicherungssätze und blieben erhalten.
- Landingpage (`/opt/inboxstride/backups/pre-*`): behalten `20261129T130435Z`, `20261129T193551Z`, `20261202T083017Z`;
  gelöscht `20261115T221658Z`, `20261115T221935Z`, `20261129T063049Z`.
- Die behaltenen Archive wurden vor dem Löschen mit `tar -tzf` gelesen; Pfade gegen das jeweilige Verzeichnis geprüft,
  keine Verknüpfungen. Produktion und Demo (`pre-*`, `upgrade-*`, zusammen rund 3,7 GB) wurden nicht aktualisiert und
  daher nicht bereinigt.

Google Tasks auf `kunde` setzt voraus, dass der Betreiber im Google-Cloud-Projekt die Google Tasks API aktiviert und den
Scope `https://www.googleapis.com/auth/tasks` einträgt (Serverhandbuch). Danach in der Einrichtung Google Tasks wählen,
speichern und „Google erneut verbinden“; die bisherige Verbindung des Testkontos hat den Scope nicht.

Rückkehrverfahren:
- Anmeldedienst: `AUTH_IMAGE_TAG=9.3.1-bba6803` in `/opt/inboxstride-auth/.env` und `up -d --no-build --no-deps auth`;
  Zustand unverändert. Verbindungen, die bereits den Tasks-Scope tragen, bleiben als Kalenderverbindungen gültig.
- `kunde`: `/opt/mailhelp-kunde/compose.yaml.before-9.3.8` (Image `9.3.5-a2c2e27`) zurückkopieren und `up -d`.
- Landingpage: `/opt/inboxstride/current` auf `/opt/inboxstride/releases/20261129T193535Z-988f55b` und
  `systemctl restart inboxstride`.

## Produktion und Demo auf 9.3.8, alte Images entfernt (02.12.2026)

Auf Anweisung des Betreibers vom 02.12.2026 (alte Images löschen, pushen und ausliefern): Commits 9.3.4–9.3.9 nach
`origin/main` gepusht (`0213245f..039bb545`), Produktion und Demo auf `mailhelp-production:9.3.8-42162fe`. Damit laufen
alle vier Container auf 9.3.8.

- Host: `apt-get` ohne offene Pakete (Update am selben Morgen), `nginx -t` erfolgreich, kein `/var/run/reboot-required`.
- Alte Images: 24 versionierte Images 7.7.6 bis 9.1.32 (`mailhelp-production` und `inboxstride-auth`) mit `docker rmi`
  ohne `-f` entfernt; frei vorher 630 MB (97 %), danach 4,0 GB (79 %). Behalten: `mailhelp-production` 9.2.1, 9.2.3,
  9.3.1, 9.3.4, 9.3.5, 9.3.8; `inboxstride-auth` 9.2.3, 9.3.1, 9.3.8; `python:3.12-slim`, `certbot/certbot:v5.10.0`.
  `mailhelp-mailhelp:latest` (Version 6.0.6) gehört zum angehaltenen Altcontainer `mailhelp-mailhelp-1` und blieb.
  Die Rückkehr des Auth-Sicherungssatzes `auth-upgrade-9.2.3-…` auf `9.1.32` braucht nun einen Neubau aus
  `/opt/mailhelp/releases/9.1.32-9ffee69`.
- Produktion und Demo mit `/opt/mailhelp/uploads/deploy_mailhelp_938.py 9.3.8-42162fe` (aus `deploy_mailhelp_931.py`:
  alte Version `9.3.1-bba6803`, Sicherungsname und Versionsprüfung `9.3.8`): konsistente Sicherung
  `/opt/mailhelp/backups/upgrade-9.3.8-20261202T091732Z`, beide Hosts gesund, Version 9.3.8 in beiden Containern.
- Nach dem Wechsel HTTPS 200 für `stefan.inboxstride.de/anmelden`, `kunde.inboxstride.de/anmelden`,
  `auth.inboxstride.de/health`, `inboxstride.de/`; die Demo leitet wie bisher weiter (303). Produktion: `llm`, `telegram`,
  `todoist`, `iserv` `access_confirmed`. Unverändert gegenüber vor dem Deployment: ein Zugang ohne Verbindung meldet
  `unavailable`/`access_check_failed`, und eine Mail im Ordner „Entwurf“ schlägt mit `mail_failed` fehl.
- Landingpage: seit `20261202T082959Z-42162fe` unverändert. Keine Testaccounts.
- Aufbewahrung Produktion/Demo (`/opt/mailhelp/backups/pre-*`, `upgrade-*`, 18 Sätze): Die Rechteprüfung der
  Arbeitsumgebung hielt das Löschen zunächst an; nach ausdrücklicher Bestätigung des Betreibers ausgeführt. Behalten
  (vorher mit `tar -tzf` gelesen): `upgrade-9.2.3-20261130T132353Z`, `upgrade-9.3.1-20261130T162413Z`,
  `upgrade-9.3.8-20261202T091732Z`. Gelöscht: `pre-6.2.11`, `pre-6.3.1`, `pre-6.3.2`, `pre-6.7.5`, `pre-6.8.2`,
  `pre-6.9.2`, `pre-6.9.3`, `pre-7.0.16`, `pre-7.1.5`, `pre-8.3.2`, `upgrade-8.8.7`, `upgrade-8.9.5`, `upgrade-9.0.1`,
  `upgrade-9.1.32`, `upgrade-9.2.1` (jeweils mit Zeitstempel). Freier Speicher danach 6,8 GB (64 %).

Rückkehrverfahren: Compose-Dateien aus `/opt/mailhelp/backups/upgrade-9.3.8-20261202T091732Z` (Image
`mailhelp-production:9.3.1-bba6803`) zurückkopieren und `up -d --no-build --no-deps`.

## kunde mit Google Tasks, Video für die Google-Verifizierung (02.12.2026)

Auf Anweisung des Betreibers vom 02.12.2026 wurde `kunde` (Image `9.3.8-42162fe`, unverändert) auf Google Tasks
umgestellt und das Video für die Google-Verifizierung mit dem Tasks-Scope neu aufgenommen. Kein Deployment, keine
Änderung an Host, nginx, Compose oder Anmeldedienst.

- Google Cloud Console (Projekt der zentralen Anmeldung): Der Betreiber hat den Tasks-Scope eingetragen und die
  Google Tasks API aktiviert.
- Erster Versuch, fehlgeschlagen: Nach der Zustimmung meldete `kunde` nur `activation_failed`. Eine reine
  Lesediagnose im Container ergab, dass das Token den Scope `https://www.googleapis.com/auth/tasks` trug und der
  Anmeldedienst es für `google_tasks` herausgab, Google den Abruf der Aufgabenlisten aber mit `403 accessNotConfigured`
  ablehnte: Die API war noch nicht aktiviert. Die Konfiguration blieb unverändert. Die fehlende Ursache in der Meldung
  ist Anlass für [Planung 9.4](Planung-9.4.md).
- Nach Aktivierung der API lieferte dieselbe Diagnose HTTP 200 für die Aufgabenlisten.
- Vor der Aufnahme: Entwurf von `kunde` auf Todoist zurückgesetzt, die Freigabe für `inboxstride` im Google-Testkonto
  entfernt (vor beiden Versuchen).
- Zweiter Versuch, erfolgreich: Im Entwurf von `kunde` ist jetzt `task_provider: google_tasks` mit
  übernommener Aufgabenliste gespeichert, Google ist über Inboxstride verbunden. Die Ersteinrichtung von `kunde` ist
  weiterhin nicht abgeschlossen (Schritt 4 offen).
- Video: 2:10 Minuten, beim Betreiber lokal abgelegt (nicht in Git) und als `https://youtu.be/TuHxOVhc8bM` bei Google
  eingereicht. Eingereichte Texte im Serverhandbuch, Abschnitt Google-Verifizierung des zentralen OAuth-Clients.

Rückkehrverfahren: In der Ersteinrichtung von `kunde` den Aufgabendienst wieder auf Todoist stellen und speichern; die
Freigabe im Google-Konto unter Drittanbieter-Verbindungen entfernen.

## Produktion, Demo und `kunde` auf 9.4.0 (03.12.2026)

Auf Anweisung des Betreibers vom 03.12.2026 (9.4.0 pushen und ausliefern): Commit `32182ca9` nach `origin/main`
gepusht (`23aa5147..32182ca9`), Produktion, Demo und `kunde` auf `mailhelp-production:9.4.0-32182ca`. Der Anmeldedienst
blieb auf `inboxstride-auth:9.3.8-42162fe`, weil 9.4 weder `src/inboxstride_auth` noch `ops/auth` ändert.

Host-Pakete und Grundprüfung:
- `apt-get update && apt-get upgrade -y`: 17 Pakete aktualisiert, darunter util-linux und Verwandte (`mount`, `login`,
  `fdisk`, `libblkid1`, `libmount1`, `libuuid1` usw.) 2.41.3-3ubuntu2.4, libnghttp2-14 1.68.0-2ubuntu0.3, libgpgme45
  2.0.1-2ubuntu0.1; 3 Pakete zurückgehalten (libdrm, Phasen-Update). needrestart startete Systemdienste neu, keine Container.
- nginx 1.28.3, `nginx -t` erfolgreich, aktiv, laufendes Binary `/usr/sbin/nginx`; kein `/var/run/reboot-required`.
- Freier Speicher vor dem Deployment 6,8 GB (64 %), nach dem Image 6,4 GB (65 %).

Mailhelp:
- `git archive 32182ca9 Dockerfile README.md pyproject.toml requirements.lock src ops devtools/trial_instance.py` nach
  `/opt/mailhelp/uploads/mailhelp-9.4.0-32182ca.tar.gz` (SHA-256 `9217989b…ecd04c67e1ce`, lokal und auf dem Server
  gleich), entpackt nach `/opt/mailhelp/releases/9.4.0-32182ca`. Image `mailhelp-production:9.4.0-32182ca` (Version 9.4.0).
- Produktion und Demo mit `/opt/mailhelp/uploads/deploy_mailhelp_940.py 9.4.0-32182ca` (aus `deploy_mailhelp_938.py`:
  alte Version `9.3.8-42162fe`, Sicherungsname und Versionsprüfung `9.4.0`): konsistente Sicherung
  `/opt/mailhelp/backups/upgrade-9.4.0-20261203T055624Z`, beide Hosts gesund, Version 9.4.0 in beiden Containern.
- `kunde`: Container gestoppt, Sicherung `/opt/mailhelp/backups/kunde-upgrade-9.4.0-20261203T055709Z/mailhelp-kunde.tar.gz`,
  Rückkehrdatei `compose.yaml.before-9.4.0`, Image umgestellt, `config --quiet`, `up -d`: `/anmelden` 200, Version 9.4.0,
  `--check-instance --online` mit allen Betreiberzeilen `OK` (offen wie zuvor nur Ersteinrichtung und Betreiberzugang).
- HTTPS 200 für `stefan.inboxstride.de/anmelden`, `kunde.inboxstride.de/anmelden`, `auth.inboxstride.de/health`,
  `inboxstride.de/`; die Demo leitet wie bisher weiter (303). Die Logs von Demo und `kunde` sind ohne Fehler. Die
  Produktion meldet die bekannte fehlende Kalenderverbindung jetzt mit Ursache:
  `google_calendar access_check_failed`, `TargetPending`, `cause: target_pending`, Profil 1 (angemeldet, Zielkalender
  noch nicht gewählt). Bisher erschien das nur als `unavailable`.
- Landingpage: `devtools.landing_release compare` gegen das aktive Release `20261202T082959Z-42162fe` meldete
  keine Abweichung vom Git-Stand; nichts veröffentlicht. Keine Testaccounts.
- Die neue Datei `oauth-activation-reasons` legt 9.4 erst beim nächsten Aktivierungsschritt an; 9.3.8 ignoriert sie.
- Aufbewahrung: Es liegen jetzt je vier Update-Sicherungssätze vor (Produktion/Demo `upgrade-9.2.3` bis `upgrade-9.4.0`,
  `kunde` 9.3.4 bis 9.4.0). Nichts gelöscht; das Entfernen des jeweils ältesten Satzes steht zur Freigabe aus.

Rückkehrverfahren:
- Produktion und Demo: Compose-Dateien aus `/opt/mailhelp/backups/upgrade-9.4.0-20261203T055624Z` (Image
  `mailhelp-production:9.3.8-42162fe`) zurückkopieren und `up -d --no-build --no-deps`.
- `kunde`: `/opt/mailhelp-kunde/compose.yaml.before-9.4.0` (Image `9.3.8-42162fe`) zurückkopieren und `up -d`.

## Produktion, Demo und `kunde` auf 9.5.0 (03.12.2026)

Auf ausdrückliche Anweisung des Betreibers wurden Planung 9.5 umgesetzt, Commit `ddaf5a12` nach
`origin/main` gepusht und Produktion, Demo sowie `kunde` auf `mailhelp-production:9.5.0-ddaf5a1`
umgestellt. Auth bleibt auf `inboxstride-auth:9.3.8-42162fe`; sein Code wurde nicht geändert.

### Prüfungen vor dem Wechsel

- Die beiden Produktionsregressionen schlugen vor dem Fix fehl und bestehen danach. Abschließende
  Python-Vollprüfung mit zwölf Workern: 7.207 bestanden, ein Test übersprungen; 46.463 Zeilen und
  12.998 Branches zu 100 % abgedeckt. Anschließend fünf Lasttests bestanden. Browsersuite getrennt
  mit sechs Workern: 1.036 bestanden, 234 parameterbedingt übersprungen, alle JavaScript-Blöcke abgedeckt.
  Ruff und Mypy bestanden. Der erste Vollprüfungslauf mit drei Befunden ist im Versionsplan getrennt dokumentiert.
- `apt-get update && apt-get upgrade -y`: 0 aktualisiert, keine Holds; dieselben drei libdrm-Pakete
  durch Ubuntu-Phasing zurückgestellt (2.4.131-1 → 2.4.134-3~ubuntu0.26.04.1). Log
  `/opt/mailhelp/uploads/host-update-9.5.0-20261203T070444Z.log`.
- Ubuntu 26.04.1 LTS, Docker 29.1.3, Compose 2.40.3; nginx 1.28.3, `nginx -t` erfolgreich,
  aktiv, laufendes Binary `/usr/sbin/nginx`, kein `/var/run/reboot-required`.
- Hilfsimages: `certbot/certbot:v5.10.0` aktuell (Digest `c5698da8…e06d`);
  gepinntes Basisimage `python:3.12.16-slim` geprüft/geholt (Digest `5b5fe805…5016`).
- Landing-Abgleich mit `python -m devtools.landing_release compare` gegen
  `20261202T082959Z-42162fe`: Landingpage aktuell. Keine Änderungen an Landingpage/Rechtstexten veröffentlicht.

### Bereitstellung und konsistente Sicherung

1. `git archive ddaf5a12 Dockerfile README.md pyproject.toml requirements.lock src ops
   devtools/trial_instance.py` als `/opt/mailhelp/uploads/mailhelp-9.5.0-ddaf5a1.tar.gz`
   übertragen. SHA-256 lokal und auf dem Server:
   `8d400e4632db78d764d8b66463f7f05a6fea406fd25b0020cdbc553eb70b7975`.
2. Nach `/opt/mailhelp/releases/9.5.0-ddaf5a1` entpackt, mit `docker build -t
   mailhelp-production:9.5.0-ddaf5a1` gebaut. Image-Version ohne Netz geprüft: 9.5.0.
   Offline-Konfiguration mit schreibgeschütztem Runtime-Mount und
   `--log-directory /tmp/mailhelp-95-check --check`: gültig. **Fehlgeschlagener Vorversuch:**
   Ohne das separate Logverzeichnis scheiterte ausschließlich das Logschreiben am Read-only-Mount;
   keine Produktionsdaten verändert und kein Containerwechsel in diesem Vorversuch.
3. Produktion/Demo: ursprüngliche Compose-Dateien separat gesichert; Image und Produktions-Buildkontext
   auf das neue Release gesetzt, beide `config --quiet` erfolgreich. Projekte `mailhelp-update`
   (`/opt/mailhelp/compose.setup.yaml`) und `mailhelp-demo` (`/opt/mailhelp-demo/compose.yaml`)
   angehalten, Runtime-Archive bei gestoppten Containern erstellt. Sicherungssatz:
   `/opt/mailhelp/backups/upgrade-9.5.0-20261203T072938Z`, darin `production-compose.yaml`,
   `demo-compose.yaml`, `production-runtime.tar.gz`, `demo-runtime.tar.gz`, `deployment.json`.
   Anschließend `up -d --no-build --no-deps` für die jeweiligen Dienste.
   Ausgeführt mit `deploy_mailhelp_950.py` (aus 940: bisheriges Image 9.4.0, Zielversion/Sicherungsname
   9.5.0; vor Rückwechsel Dienste stoppen und neue Fehlercodes in JSON-MailStates prüfen).
4. `kunde`: Projekt `mailhelp-kunde` mit `/opt/mailhelp-kunde/compose.yaml` gestoppt, vollständiges
   Verzeichnis archiviert unter
   `/opt/mailhelp/backups/kunde-upgrade-9.5.0-20261203T073049Z/mailhelp-kunde.tar.gz`;
   ursprüngliche Compose-Datei daneben und als `compose.yaml.before-9.5.0` gesichert.
   Image ersetzt, `config --quiet`, `up -d --no-build --no-deps`; Version 9.5.0 bestätigt.
   Archive enthalten private Laufzeitdaten und bleiben in der geschützten Serversicherung, niemals in Git.

### Ergebnis nach dem Wechsel

- Version 9.5.0 in allen drei Mailhelp-Containern; Health von Produktion und Demo erfolgreich;
  HTTPS 200 für `stefan.inboxstride.de/anmelden`, `kunde.inboxstride.de/anmelden`,
  `auth.inboxstride.de/health` und `inboxstride.de/`.
- Der seit 30.11. hängende Queue-Eintrag im Ordner „Entwurf“ wurde am 03.12. um 07:31:09 UTC
  regulär als `mail_skipped`, `reason: message_not_found` dauerhaft abgeschlossen. Keine Queue manuell gelöscht.
- Nächster Abruf: 53 konfigurierte Ordner über alle drei IMAP-Konten durchsucht; 25 neue Queue-Einträge
  (10/7/8 je Konto), mindestens 20 davon erfolgreich verarbeitet, kein neues `mail_failed` im
  anfänglichen Beobachtungszeitraum bis 07:33 UTC. Damit ist die Wiederaufnahme des echten Mailabrufs bestätigt.
- Erweiterte Beobachtung: mindestens 58 erfolgreiche Verarbeitungen. Um 07:39:17 UTC scheitert eine
  Zusammenfassung mit `provider_response_invalid`, Grund `output_token_limit`, wiederholbar.
  Bereits um 07:39:23 beginnt die nächste Verarbeitung; weitere Abschlüsse und neue Abrufzyklen
  folgen. Der Anbieterfehler betrifft eine Mail und setzt die globale Abrufsperre nicht erneut.
  Keine Änderung von Prompts oder Tokenlimits im Rahmen dieses Deployments.
- Unverändert separat: Google Calendar `target_pending` (Zielkalender noch nicht gewählt).
  `kunde --check-instance --online`: sämtliche Betreiberzeilen `OK`; offen wie zuvor nur
  Ersteinrichtungsabschluss und Betreiberzugang. Keine Kalender-/Aufgabenanlage durch die Prüfung.
- Alle je fünf Update-Sicherungssätze von Produktion/Demo und `kunde` mit `gzip -t` und lesbarer
  Tar-Struktur geprüft. Die vier alten Sätze (Produktion/Demo 9.2.3/9.3.1, `kunde` 9.3.4/9.3.5)
  bleiben bis zur ausdrücklich angefragten Löschfreigabe erhalten; Aufbewahrungsbereinigung offen.
  Speicher nach Deployment vor Bereinigung: 5,7 GB frei (69 % belegt).
- Geheimnisfreie Serverkopie unter `/opt/mailhelp/server-docs`: 26 Anleitungs-/Vorlagendateien
  aus der expliziten Dokumentationsliste und den Git-erfassten `ops/server`-Dateien übertragen;
  Archiv-SHA und SHA-256 jeder extrahierten Datei erfolgreich geprüft. `MANIFEST.txt` nennt
  Dokumentationsversion, Git-Stand und tatsächlich laufende Images. Der endgültige Git-Stand wird
  nach dem Dokumentationscommit erneut aus `git archive` abgeglichen. Die aktive Backup-Konfiguration
  `/etc/mailhelp-backup/config.yaml` enthält `/opt/mailhelp/server-docs` weiterhin ausdrücklich.

Rückkehr: zunächst Dienste stoppen und den aktuellen Zustand auf `error.code: message_not_found`
prüfen. Bei Treffern oder unlesbaren Zuständen kein automatischer Wechsel auf 9.4. Nach erfolgreicher
Kompatibilitätsprüfung die genannten gesicherten Compose-Dateien (Image `9.4.0-32182ca`) wiederherstellen,
`config --quiet`, `up -d --no-build --no-deps`, Health/Version/HTTPS prüfen. Keine alte Gesamtdatenkopie
über inzwischen verarbeitete Mails zurückspielen. Einzelheiten im Serverhandbuch, „Besonderheit bei
Rückkehr von 9.5 auf 9.4“. Eine Rückkehr kann den ursprünglichen Abrufstillstand wiederherstellen.
