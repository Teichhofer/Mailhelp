# Verifizierte Servervorlagen

Seit 04.12.2026 nach ausdrücklicher Nutzerfreigabe eingerichtet:
[`swap.example.txt`](swap.example.txt) für den reversiblen 1-GiB-Swap-Puffer
nach dem nachgewiesenen OOM vom 03.12.2026. Aktive Swapdatei root/0600,
fstab geprüft, generierte systemd-Unit geladen und aktiv; Einzelheiten und
Rückkehr im Serverhandbuch. Der hohe Anwendungsspeicherverbrauch ist damit
nicht als behoben nachgewiesen.

Stand vom 30. Dezember 2026. Produktion, Demo und `kunde` nutzen
`mailhelp-production:11.0.7` aus `/opt/mailhelp/releases/11.0.7`.
Beim Wechsel auf 11.0.7 wurden sechs Host-Pakete aktualisiert (Betriebsnachweis). Die Produktion liest eigene Promptdateien (Serverhandbuch).
nginx läuft mit der installierten Binärdatei. Kein Neustart offen. Kernel 7.0.0-56 und
Swap aktiv. Der zentrale Anmeldedienst verwendet
`inboxstride-auth:9.10.10-2649cab` (`AUTH_IMAGE_TAG` in `/opt/inboxstride-auth/.env`). Ältere Vorlagen nennen ihren eigenen Prüfstand;
vor Übernahme mit dem aktuellen Bestand im Serverhandbuch abgleichen.

| Vorlage | Installationsort | Compose-Projekt |
| --- | --- | --- |
| `production.compose.example.yaml` | `/opt/mailhelp/compose.setup.yaml` | `mailhelp-update` |
| `demo.compose.example.yaml` | `/opt/mailhelp-demo/compose.yaml` | `mailhelp-demo` |
| `kunde.compose.example.yaml` | `/opt/mailhelp-kunde/compose.yaml` (9.3.5 seit 01.12.2026, `env_file` seit 01.12.2026, eingerichtet 25.11.2026, [Planung](../../docs/Planung-8.7-Lernen.md)) | `mailhelp-kunde` |

Vorlagen beschreiben den erfolgreich geprüften aktuellen Stand, kein vollständiges
Serverhandbuch. DNS, nginx/TLS, Host-Firewall und Secret-/Backupbereitstellung werden
im [Serverhandbuch](../../docs/Serverhandbuch.md) zusammengeführt. Ergänzende
Neuaufbauvorlagen sind noch keine automatisch übernommenen Serveränderungen:

| Vorlage | Ziel / Parameter | Validierung und Übernahme | Rückkehr |
| --- | --- | --- | --- |
| `nginx-mailhelp.example.conf` | Nutzer-Site; `DOMAIN` ersetzen, Zertifikat bereitstellen | `nginx -t`, danach reload; Site vorher sichern | Gesicherte Site prüfen/reload |
| `nginx-kunde.example.conf` | Kundeninstanz `kunde.inboxstride.de` → `127.0.0.1:8766` | `nginx -t`, danach reload | Links in `sites-enabled` entfernen |
| `kunde.operator.env.example` | 9.3, seit 01.12.2026 eingerichtet: `/opt/mailhelp-kunde/operator.env` (root, 0600), nur Variablennamen; dazu `env_file`, `hosted-auth` und Netz `inboxstride-auth` aus `kunde.compose.example.yaml` | `--check-instance --online` im Container, Serverhandbuch „Kundeninstanzen: KI-Zugang und zentrale Anmeldung“ | `operator.env` entfernen, Instanz mit `disable` sperren, `compose.yaml` von vor dem Update |
| `nginx-demo.example.conf` | Demo-Site; `DOMAIN`, Compose-IP abgleichen | `nginx -t`, danach reload, Host/Limits prüfen | Gesicherte Demo-Site |
| `nginx-auth-mailboxes.location.example.conf` | 8.1-Location im Auth-HTTPS-Server | Erst Anbieterregistrierung, dann prüfen/reload | Zusätzliche Location entfernen |
| `mailhelp-cert-renew@.service`, `@.timer` | `/etc/systemd/system/`; Instanz = Zertifikatname | `systemd-analyze verify`, daemon-reload, Timer aktivieren | Timer aus, bisherigen Cron wiederherstellen |
| `firewall.example.txt` | Geprüfter SSH-Port statt `SSH_PORT` | Zuerst `--dry-run` und zweiter SSH-Zugang | Nur geänderte Regeln zurücknehmen |
| `permissions.example.txt` | Konkrete Pfade, UID/GID des Images | `stat`, einzelne Installationsschritte | Vorher notierte Eigentümer/Modi |
| `journald-mailhelp-size.example.conf` | Seit 21.12.2026: `/etc/systemd/journald.conf.d/mailhelp-size.conf` (Protokoll höchstens 200 MB) | `systemctl restart systemd-journald`, `journalctl --disk-usage` | Datei entfernen, journald neu starten |

TLS-Units sind eine Alternative zum vorhandenen Cron, niemals parallel aktivieren.
Landingpage-/Formulardienstvorlagen liegen unter `landing/ops/`. Private Werte folgen
`.env.example` und `config.example.yaml` und werden getrennt bereitgestellt.
Postfach-OAuth: [Einrichtung und Freigaben](OAuth-Postfaecher.md).
Produktions-Konfiguration und Kundendaten sind nicht enthalten.

Produktionsgrenze für Tätigkeitsberichte seit 03.12.2026:
[`production.activity-report.example.yaml`](production.activity-report.example.yaml)
enthält den geheimnisfreien Ausschnitt mit 5000 Mails und der Aufrufobergrenze
7500. Seit 9.5.3 gilt zusätzlich das abgerundete 1,5-Fache der gezählten Mails
innerhalb der Mailgrenze. Nur in die bestehende Konfiguration übernehmen. Validierung,
Neustart, authentifiziertes Fortsetzen und Rückkehr sind im
[Serverhandbuch](../../docs/Serverhandbuch.md) beschrieben.

Seit 19.11.2026 ist zusätzlich das [tägliche Dropbox-Backup](Dropbox-Backup.md)
eingerichtet und per Rückdownload/Prüfsumme getestet. Vorlagen:
`backup-config.example.yaml`, `mailhelp-dropbox-backup.service` und
`mailhelp-dropbox-backup.timer`; Python-Werkzeug `devtools/server_backup.py`.
Ziel: `Backup/Mailhelpserver`, täglich 03:30 Uhr Europe/Berlin, ausdrücklich
einschließlich Zugangsdaten und ohne zusätzliche Archivverschlüsselung.
Dropbox-Wiederherstellungsfristen müssen zusätzlich zur Bereinigung aktiver
Backup-Dateien berücksichtigt werden.

Die aktuelle Anleitungs-/Vorlagenkopie liegt zusätzlich auf dem Server unter
`/opt/mailhelp/server-docs/`. Dieser Pfad ist im täglichen Backup verpflichtend.
Einstieg ist `docs/Serverhandbuch.md`; `MANIFEST.txt` enthält Quellcommit,
Arbeitsstand, Aktualisierungszeitpunkt, laufende Images und Dateiprüfsummen.
Bei bestätigten Serveränderungen nachführen. Ein als geändert markierter
Arbeitsstand ist noch keine Git-Sicherung.

Vor jeder Übernahme die tatsächliche Installation und Abweichungen prüfen. Die relative
Produktionsablage `./runtime` ist bezogen auf `/opt/mailhelp/compose.setup.yaml`.
Das Demo-Volume und sein Netz sind eigene Ressourcen und dürfen nicht durch
Produktions-Mounts oder produktive Umgebungsvariablen ersetzt werden.

Vorlagen vor der Übernahme mit `docker compose --env-file /dev/null -p <Projekt>
-f <Vorlagenpfad> config --quiet` prüfen. Danach die konfigurierte Zieldatei mit
demselben Befehl prüfen. Ein `config`-Erfolg ersetzt keine Health-/Funktionsprüfung.
Images zuerst bauen, erst danach Dienste kontrolliert anhalten und konsistent sichern.
Keine Geheimnisse in Buildkontext, Image oder Git aufnehmen.

## Zentraler Anmeldedienst (eingerichtet 19.11.2026)

Eingerichtet und geprüft mit 7.9.5. Der Betreiber meldet einen erfolgreichen Pilot;
am 20.11.2026 ist zentral ein Zugang aktiv, lokal aber noch keine Kalenderreferenz
gespeichert. Der konsistente Abschluss bleibt zu prüfen; keine automatische Zuordnung.
Einzelheiten, Prüfungen und Rückkehr: [Betrieb](../../docs/Betrieb.md).

| Vorlage | Installationsort | Compose-Projekt |
| --- | --- | --- |
| `auth.compose.example.yaml` | `/opt/inboxstride-auth/compose.yaml` | `inboxstride-auth` |
| `nginx-auth.inboxstride.de.example.conf` | `/etc/nginx/sites-available/auth.inboxstride.de` | – |

Das Image entsteht aus dem Release-Verzeichnis mit `ops/auth/Dockerfile`; es enthält nur
das Paket `inboxstride_auth` und die gepinnte Teilmenge `ops/auth/requirements.lock`.
Benötigte private Dateien auf dem Host, jeweils Eigentümer 65532 und Modus 0600
(Verzeichnisse 0700): Fernet-Schlüsseldatei `secrets/key` (`create-key`), TLS-Material
`secrets/tls/` (`ca-init`, `issue auth-intern --server`) und der Google-Client als
JSON-Datei, die nur einmalig mit `set-client` eingelesen und danach entfernt wird. Die
private CA bleibt außerhalb des Containers und wird getrennt gesichert. Nutzerinstanzen
treten dem Netz `inboxstride-auth` bei und erhalten ihr Client-Zertifikat
(`issue <instanz>`) sowie `hosted_auth` in `config.yaml` (bei einer neuen Ersteinrichtung
`MAILHELP_HOSTED_AUTH_URL=https://auth-intern:8443` mit `_INSTANCE`, `_CERT`, `_KEY` und
`_CA`); die Demo nie.

Update, Sicherung, Prüfergebnisse und Rückkehrgrenzen stehen in
[Betrieb und Update](../../docs/Betrieb.md). Änderungen erst nach überprüftem Erfolg
als gültigen Istzustand übernehmen; Betriebsdokumentation und Vorlagen zusammen pflegen.
