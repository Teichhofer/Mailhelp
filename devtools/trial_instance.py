#!/usr/bin/env python3
"""9.1.34: free Inboxstride trial accounts – create, list, update and remove one instance per tester.

A single stdlib-only file so that it runs as root on the VPS without the Mailhelp package::

    install -m 0755 devtools/trial_instance.py /usr/local/sbin/mailhelp-trial
    mailhelp-trial create --email person@example.org --openrouter-key-file /root/trial-openrouter.key
    mailhelp-trial list
    mailhelp-trial remove t4k9x2q --confirm t4k9x2q
    mailhelp-trial remove-expired --yes          # daily by mailhelp-trial-expire.timer
    mailhelp-trial set-image mailhelp-production:<version>

Every trial gets a random name (no personal data in host names, certificates or nginx files), its own
directory under ``/opt/mailhelp-trials/<name>``, container, loopback port, nginx sites and certificate.
Trials are deliberately not part of the daily server backup (trial agreement: no data backup), so that
removal deletes every copy at once: container, runtime data and logs, nginx sites, certificate, local
upgrade backups and the trial request in the landing page's lead store. Deletions are recorded without
personal data in ``deletions.jsonl``. Paths and system commands are parameters so that tests run
against a temporary tree with simulated commands.

9.3: the operator provides what a customer never manages. ``operator.env`` (root, 0600, passed to the
container as ``env_file`` and never mounted) holds the OpenRouter key from a file or standard input – never
from the command line – and the central sign-in. The instance gets its own mTLS certificate from the
private CA and is registered at the sign-in service; removal blocks it there and ends its accesses.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import secrets
import shutil
import socket
import string
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

DOMAIN = "inboxstride.de"
PORTS = range(8800, 8900)
TRIAL_DAYS = 30
MAX_DAYS = 90
RUNTIME_UID = 65532
VALUATION = ("1", "900")  # 1 USD per EUR, markup 900 % – as on kunde (decision 25.11.2026)
LEARNING_PRICE = "1.2"
PRODUCTION_CONTAINER = "mailhelp-update-mailhelp-1"
CERTBOT = "certbot/certbot:v5.10.0"
ACME_EMAIL = "inboxstride@email.de"
LEADS = ["runuser", "-u", "inboxstride", "--", "/usr/bin/python3", "/opt/inboxstride/current/lead_service.py",
         "delete", "--data-dir", "/var/lib/inboxstride/leads", "--email"]
NAME = re.compile(r"t[a-z0-9]{6}")
EMAIL = re.compile(r"[^@\s]{1,64}@[a-z0-9.-]{1,253}\.[a-z]{2,63}")
IMAGE = re.compile(r"[a-z0-9][a-z0-9._/-]*:[A-Za-z0-9._-]+")
PROBE_ATTEMPTS = 30
AUTH_CONTAINER = "inboxstride-auth-auth-1"
AUTH_URL = "https://auth-intern:8443"
# Printable ASCII without blanks: an API key, never a line of a file with comments.
KEY = re.compile(r"[!-~]{20,4096}")

COMPOSE = """# Inboxstride-Testaccount {name} – erzeugt von devtools/trial_instance.py am {created}.
# Kundenmodus wie kunde (ops/server/kunde.compose.example.yaml), aber ohne Serverbackup:
# Testvereinbarung „keine Datensicherung“, damit beim Abbau keine Kopie zurückbleibt.
services:
  mailhelp:
    image: {image}
    restart: unless-stopped
    init: true
    stop_grace_period: 45s
    ports:
      - "127.0.0.1:{port}:8765"
    environment:
      MAILHELP_SETUP_HOST: 0.0.0.0
      MAILHELP_SETUP_ALLOWED_HOSTS: {domain}
    # 9.3: AI key and central sign-in of the operator; the file itself never enters the container.
    env_file:
      - ./operator.env
    volumes:
      - ./runtime:/config
      - ./operator.yaml:/config/operator.yaml:ro
      - ./hosted-auth:/hosted-auth:ro
    networks:
      - trial
      - inboxstride-auth
    cap_drop:
      - ALL
    security_opt:
      - no-new-privileges:true
    mem_limit: 512m
    cpus: 0.5
    pids_limit: 256
    logging:
      driver: json-file
      options:
        max-size: 5m
        max-file: "3"
networks:
  trial:
    name: mailhelp-{name}
  inboxstride-auth:
    external: true
"""
OPERATOR = """# Inboxstride-Testaccount {name}: Kundenmodus, vom Betreiber verwaltet (schreibgeschützt eingebunden).
schema_version: 1
customer_mode: true
instance: {name}
learning_usd_per_million_tokens: "{price}"
"""
OPERATOR_ENV = """# Inboxstride-Testaccount {name}: vom Betreiber bereitgestellt (root, 0600, nur env_file).
OPENROUTER_API_KEY={key}
MAILHELP_HOSTED_AUTH_URL={url}
MAILHELP_HOSTED_AUTH_INSTANCE={name}
MAILHELP_HOSTED_AUTH_CERT=/hosted-auth/{name}.pem
MAILHELP_HOSTED_AUTH_KEY=/hosted-auth/{name}.key
MAILHELP_HOSTED_AUTH_CA=/hosted-auth/ca.pem
"""
NGINX_HTTP = """# Inboxstride-Testaccount {name}: nur ACME und Umleitung.
server {{
 listen 80;
 server_name {domain};
 access_log off;
 location ^~ /.well-known/acme-challenge/ {{
  root /var/www/mailhelp-acme;
 }}
 location / {{
  return 308 https://{domain}$request_uri;
 }}
}}
"""
NGINX_HTTPS = """# Inboxstride-Testaccount {name} (Vorlage ops/server/nginx-kunde.example.conf).
# Zugriffslogs aus, damit Anmelde- und OAuth-Querystrings nicht in nginx-Logs landen.
limit_req_zone $binary_remote_addr zone=mailhelp_{name}_requests:1m rate=10r/s;
limit_conn_zone $binary_remote_addr zone=mailhelp_{name}_clients:1m;
server {{
 listen 443 ssl;
 http2 on;
 server_name {domain};
 ssl_certificate /etc/letsencrypt/live/{domain}/fullchain.pem;
 ssl_certificate_key /etc/letsencrypt/live/{domain}/privkey.pem;
 ssl_protocols TLSv1.2 TLSv1.3;
 access_log off;
 error_log /var/log/nginx/mailhelp-{name}-error.log crit;
 client_max_body_size 1m;
 client_body_timeout 15s;
 limit_req_status 429;
 limit_conn_status 429;
 add_header Strict-Transport-Security "max-age=31536000" always;
 add_header X-Content-Type-Options nosniff always;
 add_header Referrer-Policy strict-origin-when-cross-origin always;
 add_header X-Frame-Options DENY always;
 location / {{
  limit_req zone=mailhelp_{name}_requests burst=40 nodelay;
  limit_conn mailhelp_{name}_clients 20;
  proxy_pass http://127.0.0.1:{port};
  proxy_set_header Host $host;
  proxy_set_header X-Forwarded-Proto https;
  proxy_set_header X-Forwarded-For $remote_addr;
  proxy_connect_timeout 3s;
  proxy_read_timeout 60s;
 }}
}}
"""
# Same content as ops/server/mailhelp-cert-renew@.{service,timer}; installed when missing.
RENEW_SERVICE = """[Unit]
Description=Renew Mailhelp TLS certificate %i
After=docker.service network-online.target
Requires=docker.service

[Service]
Type=oneshot
UMask=0077
ExecStart=/usr/bin/docker run --rm -v /etc/letsencrypt:/etc/letsencrypt -v /var/www/mailhelp-acme:/webroot \
certbot/certbot:v5.10.0 renew --cert-name %i --quiet
ExecStartPost=/usr/sbin/nginx -t
ExecStartPost=/usr/bin/systemctl reload nginx
"""
RENEW_TIMER = """[Unit]
Description=Check Mailhelp TLS certificate %i every six hours

[Timer]
OnCalendar=*-*-* 00,06,12,18:07:00
Persistent=true
Unit=mailhelp-cert-renew@%i.service

[Install]
WantedBy=timers.target
"""


class TrialError(RuntimeError):
    """A step failed; the message names it and never contains credentials."""


def _run(command: list[str], stdin: str | None, check: bool, cwd: Path | None) -> str:
    result = subprocess.run(command, input=stdin, capture_output=True, text=True, cwd=cwd)
    if check and result.returncode:
        raise TrialError(f"Befehl fehlgeschlagen ({result.returncode}): {' '.join(command[:4])} …")
    return result.stdout.strip()


def _resolve(host: str) -> set[str]:
    try:
        return {str(item[4][0]) for item in socket.getaddrinfo(host, 443, socket.AF_INET)}
    except OSError:
        return set()


def _port_free(port: int) -> bool:
    with socket.socket() as probe:
        return probe.connect_ex(("127.0.0.1", port)) != 0


def _probe(port: int, domain: str) -> bool:
    request = urllib.request.Request(f"http://127.0.0.1:{port}/anmelden", headers={"Host": domain})
    try:
        with urllib.request.urlopen(request, timeout=3) as response:
            return bool(response.status == 200)
    except (OSError, urllib.error.URLError):
        return False


def _token() -> str:
    return "t" + "".join(secrets.choice(string.ascii_lowercase + string.digits) for _ in range(6))


@dataclass
class System:
    """Where trials live and how the script calls the system; the defaults are the real VPS."""

    base: Path = Path("/opt/mailhelp-trials")
    etc: Path = Path("/etc")
    backups: Path = Path("/opt/mailhelp/backups")
    auth: Path = Path("/opt/inboxstride-auth")
    run_command: Callable[[list[str], str | None, bool, Path | None], str] = _run
    resolve: Callable[[str], set[str]] = _resolve
    port_free: Callable[[int], bool] = _port_free
    probe: Callable[[int, str], bool] = _probe
    token: Callable[[], str] = _token
    chown: Callable[[Path, int, int], None] = field(default=lambda path, uid, gid: shutil.chown(path, uid, gid))
    sleep: Callable[[float], None] = time.sleep
    now: Callable[[], datetime] = field(default=lambda: datetime.now(UTC))
    say: Callable[[str], None] = field(default=lambda text: print(text, flush=True))

    def run(self, command: list[str], *, stdin: str | None = None, check: bool = True,
            cwd: Path | None = None) -> str:
        return self.run_command(command, stdin, check, cwd)


@dataclass(frozen=True)
class Trial:
    name: str
    record: dict[str, Any]

    @property
    def domain(self) -> str:
        return f"{self.name}.{DOMAIN}"

    @property
    def port(self) -> int:
        return int(self.record["port"])

    def ends_at(self) -> datetime:
        return datetime.fromisoformat(self.record["ends_at"])


def _directory(system: System, name: str) -> Path:
    if not NAME.fullmatch(name):
        raise TrialError(f"Ungültiger Testaccount-Name: {name!r}")
    return system.base / name


def _sites(system: System, name: str) -> list[tuple[Path, Path]]:
    """(available, enabled) for the HTTP and HTTPS site."""
    return [(system.etc / "nginx/sites-available" / site, system.etc / "nginx/sites-enabled" / site)
            for site in (f"mailhelp-{name}-http", f"mailhelp-{name}-https")]


def _compose(system: System, name: str, *arguments: str, stdin: str | None = None, check: bool = True) -> str:
    directory = _directory(system, name)
    return system.run(["docker", "compose", "-p", f"mailhelp-{name}", "-f", str(directory / "compose.yaml"),
                       *arguments], stdin=stdin, check=check, cwd=directory)


def _save(trial_file: Path, record: dict[str, Any]) -> None:
    pending = trial_file.with_suffix(".pending")
    pending.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    pending.chmod(0o600)
    os.replace(pending, trial_file)


def load(system: System, name: str) -> Trial:
    path = _directory(system, name) / "trial.json"
    if not path.is_file():
        raise TrialError(f"Testaccount {name} existiert nicht")
    return Trial(name, json.loads(path.read_text(encoding="utf-8")))


def trials(system: System) -> list[Trial]:
    if not system.base.is_dir():
        return []
    return [load(system, path.name) for path in sorted(system.base.iterdir())
            if NAME.fullmatch(path.name) and (path / "trial.json").is_file()]


def _free_port(system: System) -> int:
    used = {trial.port for trial in trials(system)}
    for port in PORTS:
        if port not in used and system.port_free(port):
            return port
    raise TrialError("Kein freier Port für einen weiteren Testaccount (8800–8899)")


def _new_name(system: System) -> str:
    for _attempt in range(20):
        name = system.token()
        if NAME.fullmatch(name) and not (system.base / name).exists():
            return name
    raise TrialError("Kein eindeutiger Name gefunden")


def _check_dns(system: System, domain: str) -> None:
    expected, actual = system.resolve(DOMAIN), system.resolve(domain)
    if not expected or not actual or not actual <= expected:
        raise TrialError(f"DNS: {domain} zeigt nicht auf diesen Server; Platzhalter-Eintrag *.{DOMAIN} anlegen")


def _enable(system: System, available: Path, enabled: Path, content: str) -> None:
    available.parent.mkdir(parents=True, exist_ok=True)
    enabled.parent.mkdir(parents=True, exist_ok=True)
    available.write_text(content, encoding="utf-8")
    enabled.symlink_to(available)
    system.run(["nginx", "-t"])
    system.run(["systemctl", "reload", "nginx"])


def _renewal(system: System, domain: str) -> None:
    units = system.etc / "systemd/system"
    units.mkdir(parents=True, exist_ok=True)
    for unit, content in (("mailhelp-cert-renew@.service", RENEW_SERVICE), ("mailhelp-cert-renew@.timer", RENEW_TIMER)):
        if not (units / unit).exists():
            (units / unit).write_text(content, encoding="utf-8")
    system.run(["systemctl", "daemon-reload"])
    system.run(["systemctl", "enable", "--now", f"mailhelp-cert-renew@{domain}.timer"])


def _write_instance(system: System, trial: Trial, key: str) -> None:
    directory = _directory(system, trial.name)
    runtime = directory / "runtime"
    runtime.mkdir(mode=0o700)
    system.chown(runtime, RUNTIME_UID, RUNTIME_UID)
    values = {"name": trial.name, "domain": trial.domain, "port": trial.port, "image": trial.record["image"],
              "created": trial.record["created_at"], "price": LEARNING_PRICE}
    compose = directory / "compose.yaml"
    compose.write_text(COMPOSE.format(**values), encoding="utf-8")
    compose.chmod(0o600)
    operator = directory / "operator.yaml"
    operator.write_text(OPERATOR.format(**values), encoding="utf-8")
    operator.chmod(0o644)
    secrets_file = directory / "operator.env"
    secrets_file.touch(mode=0o600)
    secrets_file.write_text(OPERATOR_ENV.format(name=trial.name, key=key, url=AUTH_URL), encoding="utf-8")


def _auth(system: System, *arguments: str, check: bool = True) -> str:
    return system.run(["docker", "compose", "-p", "inboxstride-auth", "-f", str(system.auth / "compose.yaml"),
                       *arguments], check=check, cwd=system.auth)


def _auth_change(system: System, name: str, command: list[str], mounts: list[str], *, backup: bool,
                 check: bool = True) -> None:
    """register/disable while the sign-in service is stopped: one writing process only (Serverhandbuch).

    The service is started again in any case. The state backup is named after the trial, so that removing
    the trial deletes it with every other copy.
    """
    _auth(system, "stop", "auth")
    try:
        if backup:
            system.backups.mkdir(parents=True, exist_ok=True)
            archive = system.backups / f"{name}-auth-state-{system.now().strftime('%Y%m%dT%H%M%SZ')}.tar.gz"
            system.run(["tar", "-C", str(system.auth), "-czf", str(archive), "state"])
            system.run(["chmod", "600", str(archive)])
        _auth(system, "run", "--rm", "--no-deps", "-T", *mounts, "auth", *command, check=check)
    finally:
        _auth(system, "up", "-d", "--no-deps", "auth")


def _register(system: System, trial: Trial) -> None:
    """9.3: own client certificate from the private CA, then register instance and host at the sign-in."""
    name = trial.name
    hosted = _directory(system, name) / "hosted-auth"
    hosted.mkdir(mode=0o700)
    image = system.run(["docker", "inspect", "--format", "{{.Config.Image}}", AUTH_CONTAINER])
    if not IMAGE.fullmatch(image):
        raise TrialError(f"Ungültiges Image des Anmeldedienstes: {image!r}")
    # The CA stays root-only and outside the running service; this container has no network.
    system.run(["docker", "run", "--rm", "--network", "none", "--user", "0:0", "-v", f"{system.auth / 'ca'}:/ca:ro",
                "-v", f"{hosted}:/out", image, "issue", "/ca", "/out", name])
    shutil.copyfile(system.auth / "ca" / "ca.pem", hosted / "ca.pem")
    (hosted / "ca.pem").chmod(0o600)
    for path in (hosted, hosted / f"{name}.pem", hosted / f"{name}.key", hosted / "ca.pem"):
        system.chown(path, RUNTIME_UID, RUNTIME_UID)
    trial.record["auth"] = "registering"
    _save(_directory(system, name) / "trial.json", trial.record)
    _auth_change(system, name, ["register", name, trial.domain, f"/register/{name}.pem"],
                 ["-v", f"{hosted / (name + '.pem')}:/register/{name}.pem:ro"], backup=True)
    trial.record["auth"] = "registered"
    _save(_directory(system, name) / "trial.json", trial.record)


def _start(system: System, trial: Trial) -> None:
    for _attempt in range(PROBE_ATTEMPTS):
        if system.probe(trial.port, trial.domain):
            return
        system.sleep(2)
    raise TrialError(f"{trial.domain} wurde nicht bereit")


def create(system: System, email: str, *, key: str, days: int = TRIAL_DAYS, image: str | None = None) -> Trial:
    """Set up a trial in first-setup mode; on any failure everything created so far is removed again."""
    email = email.strip().lower()
    if not EMAIL.fullmatch(email):
        raise TrialError("Ungültige E-Mail-Adresse")
    if not KEY.fullmatch(key):
        raise TrialError("Ungültiger OpenRouter-Schlüssel in der Schlüsselquelle")
    if not 1 <= days <= MAX_DAYS:
        raise TrialError(f"Laufzeit muss zwischen 1 und {MAX_DAYS} Tagen liegen")
    image = image or system.run(["docker", "inspect", "--format", "{{.Config.Image}}", PRODUCTION_CONTAINER])
    if not IMAGE.fullmatch(image):
        raise TrialError(f"Ungültiges Image: {image!r}")
    if any(trial.record["email"] == email for trial in trials(system)):
        raise TrialError("Für diese Adresse besteht bereits ein Testaccount")
    system.base.mkdir(mode=0o700, parents=True, exist_ok=True)
    name = _new_name(system)
    domain = f"{name}.{DOMAIN}"
    _check_dns(system, domain)
    now = system.now()
    record = {"name": name, "email": email, "domain": domain, "port": _free_port(system), "image": image,
              "created_at": now.isoformat(timespec="seconds"),
              "ends_at": (now + timedelta(days=days)).isoformat(timespec="seconds"), "status": "creating"}
    directory = system.base / name
    directory.mkdir(mode=0o700)
    trial = Trial(name, record)
    _save(directory / "trial.json", record)
    try:
        _write_instance(system, trial, key)
        _register(system, trial)
        _compose(system, name, "config", "--quiet")
        _compose(system, name, "run", "--rm", "-T", "mailhelp", "--config-directory", "/config",
                 "--set-valuation", *VALUATION, stdin="BEWERTUNG\n")
        (http, http_link), (https, https_link) = _sites(system, name)
        _enable(system, http, http_link, NGINX_HTTP.format(name=name, domain=domain))
        system.run(["docker", "run", "--rm", "-v", "/etc/letsencrypt:/etc/letsencrypt", "-v",
                    "/var/www/mailhelp-acme:/webroot", CERTBOT, "certonly", "--webroot", "-w", "/webroot",
                    "--cert-name", domain, "-d", domain, "--non-interactive", "--agree-tos", "--email", ACME_EMAIL,
                    "--keep-until-expiring"])
        _enable(system, https, https_link, NGINX_HTTPS.format(name=name, domain=domain, port=trial.port))
        _renewal(system, domain)
        _compose(system, name, "up", "-d")
        _start(system, trial)
    except Exception:
        system.say(f"ROLLBACK {name}")
        try:
            teardown(system, trial, delete_lead=False)
        except (TrialError, OSError):
            system.say(f"ROLLBACK_INCOMPLETE {name}: mailhelp-trial remove {name} --confirm {name}")
        raise
    record["status"] = "ready"
    _save(directory / "trial.json", record)
    system.say(f"TRIAL_READY {name} https://{domain}/ bis {record['ends_at']}")
    system.say(f"Einrichtungscode: docker logs --tail 5 mailhelp-{name}-mailhelp-1")
    return Trial(name, record)


def teardown(system: System, trial: Trial, *, delete_lead: bool = True) -> None:
    """Remove every part of a trial; tolerates parts that were never created (rollback, retries)."""
    name, domain = trial.name, trial.domain
    directory = _directory(system, name)
    if (directory / "compose.yaml").is_file():
        _compose(system, name, "down", "--volumes", "--remove-orphans", "--timeout", "45")
    if trial.record.get("auth"):
        # 9.3: block the instance at the sign-in and end its accesses before its certificate is deleted.
        # A registration that was interrupted may have left nothing to block.
        _auth_change(system, name, ["disable", name], [], backup=False,
                     check=trial.record["auth"] == "registered")
    system.run(["systemctl", "disable", "--now", f"mailhelp-cert-renew@{domain}.timer"], check=False)
    removed = False
    for available, enabled in _sites(system, name):
        for path in (enabled, available):
            if path.is_symlink() or path.exists():
                path.unlink()
                removed = True
    if removed:
        system.run(["nginx", "-t"])
        system.run(["systemctl", "reload", "nginx"])
    system.run(["docker", "run", "--rm", "-v", "/etc/letsencrypt:/etc/letsencrypt", CERTBOT, "delete",
                "--cert-name", domain, "--non-interactive"], check=False)
    if delete_lead:
        system.run([*LEADS, trial.record["email"]])
    if system.backups.is_dir():
        for path in system.backups.glob(f"{name}-*"):
            if path.is_dir() and not path.is_symlink():
                shutil.rmtree(path)
            else:
                path.unlink()
    if directory.exists():
        shutil.rmtree(directory)
    leftovers = system.run(["docker", "ps", "-aq", "--filter", f"label=com.docker.compose.project=mailhelp-{name}"])
    if leftovers or directory.exists():
        raise TrialError(f"Testaccount {name} wurde nicht vollständig entfernt")


def remove(system: System, name: str) -> None:
    trial = load(system, name)
    teardown(system, trial)
    log = system.base / "deletions.jsonl"
    with log.open("a", encoding="utf-8") as stream:  # no address or other personal data
        stream.write(json.dumps({"name": name, "removed_at": system.now().isoformat(timespec="seconds"),
                                 "ended_at": trial.record["ends_at"]}) + "\n")
    system.say(f"TRIAL_DELETED {name}")
    system.say(f"Betreiberschritt: Einen eigenen OpenRouter-Schlüssel von {name} im OpenRouter-Konto widerrufen; "
               "ein gemeinsamer Schlüssel bleibt.")


def remove_expired(system: System) -> list[str]:
    now = system.now()
    expired = [trial.name for trial in trials(system) if trial.ends_at() <= now]
    for name in expired:
        remove(system, name)
    return expired


def set_image(system: System, image: str) -> list[str]:
    """Deployment: switch every trial to the new image and restart it (runtime data stays)."""
    if not IMAGE.fullmatch(image):
        raise TrialError(f"Ungültiges Image: {image!r}")
    updated = []
    for trial in trials(system):
        compose = _directory(system, trial.name) / "compose.yaml"
        before = compose.read_text(encoding="utf-8")
        compose.write_text(before.replace(f"image: {trial.record['image']}", f"image: {image}"), encoding="utf-8")
        _compose(system, trial.name, "up", "-d")
        _start(system, trial)
        record = {**trial.record, "image": image}
        _save(_directory(system, trial.name) / "trial.json", record)
        updated.append(trial.name)
    return updated


def _table(system: System) -> None:
    now = system.now()
    for trial in trials(system):
        state = "abgelaufen" if trial.ends_at() <= now else trial.record["status"]
        system.say(f"{trial.name}\t{trial.domain}\t{trial.record['email']}\tbis {trial.record['ends_at']}\t{state}")


def _read_key(source: Path) -> str:
    """The key from a private file or standard input; never an argument visible in the process list."""
    try:
        return (sys.stdin.read() if str(source) == "-" else source.read_text(encoding="utf-8")).strip()
    except (OSError, UnicodeDecodeError):
        raise TrialError("Schlüsselquelle nicht lesbar") from None


def main(argv: Sequence[str] | None = None, system: System | None = None) -> int:
    parser = argparse.ArgumentParser(prog="mailhelp-trial", description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("create")
    new.add_argument("--email", required=True)
    new.add_argument("--openrouter-key-file", required=True, type=Path,
                     help="Datei mit dem OpenRouter-Schlüssel (root, 0600) oder - für die Standardeingabe")
    new.add_argument("--days", type=int, default=TRIAL_DAYS)
    new.add_argument("--image")
    commands.add_parser("list")
    drop = commands.add_parser("remove")
    drop.add_argument("name")
    drop.add_argument("--confirm", required=True, help="Name noch einmal angeben")
    expire = commands.add_parser("remove-expired")
    expire.add_argument("--yes", action="store_true", required=True)
    image = commands.add_parser("set-image")
    image.add_argument("image")
    args = parser.parse_args(argv)
    system = system or System()
    try:
        if args.command == "create":
            create(system, args.email, key=_read_key(args.openrouter_key_file), days=args.days, image=args.image)
        elif args.command == "list":
            _table(system)
        elif args.command == "remove":
            if args.confirm != args.name:
                raise TrialError("--confirm muss dem Namen entsprechen")
            remove(system, args.name)
        elif args.command == "remove-expired":
            system.say(f"EXPIRED_REMOVED {len(remove_expired(system))}")
        else:
            system.say(f"IMAGE_UPDATED {len(set_image(system, args.image))}")
    except TrialError as exc:
        system.say(f"FEHLER: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
