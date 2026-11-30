"""9.1.34: trial accounts (devtools/trial_instance.py) against a temporary tree.

System commands are recorded, never executed; DNS, ports, the readiness probe and docker are simulated.
Addresses use reserved example domains.
"""
import json
import runpy
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import patch

import pytest

from devtools import trial_instance as app
from devtools.trial_instance import System, TrialError

NOW = datetime(2026, 11, 29, 12, 0, tzinfo=UTC)
IMAGE = "mailhelp-production:9.1.34-abc1234"
AUTH_IMAGE = "inboxstride-auth:9.3.0-abc1234"
KEY = "sk-or-v1-synthetic-trial-key-0123456789"


class Host:
    """A simulated VPS: records commands and fails the ones listed in ``fail``."""

    def __init__(self, tmp_path: Path):
        self.commands: list[tuple[list[str], str | None]] = []
        self.fail: set[str] = set()
        self.leftovers = ""
        self.ready = True
        self.names = iter(["tabc123", "tdef456", "tghi789", "tjkl012"])
        self.clock = NOW
        self.output: list[str] = []
        self.owners: list[tuple[Path, int]] = []
        self.dns = {"inboxstride.de": {"203.0.113.7"}}
        self.busy_ports: set[int] = set()
        self.auth = tmp_path / "auth"
        (self.auth / "ca").mkdir(parents=True)
        (self.auth / "ca" / "ca.pem").write_text("synthetic ca", encoding="utf-8")
        self.key_file = tmp_path / "trial-openrouter.key"
        self.key_file.write_text(KEY + "\n", encoding="utf-8")
        self.system = System(
            base=tmp_path / "trials", etc=tmp_path / "etc", backups=tmp_path / "backups", auth=self.auth,
            run_command=self.run, resolve=lambda host: self.dns.get(host, {"203.0.113.7"}),
            port_free=lambda port: port not in self.busy_ports, probe=lambda port, domain: self.ready,
            token=lambda: next(self.names), chown=lambda path, uid, gid: self.owners.append((path, uid)),
            sleep=lambda seconds: None, now=lambda: self.clock, say=self.output.append)

    def run(self, command, stdin, check, cwd):
        self.commands.append((command, stdin))
        text = " ".join(command)
        # "…$" matches the end of a command only (the trial's "up -d", not the sign-in's "up -d --no-deps auth").
        if any(text.endswith(part[:-1]) if part.endswith("$") else part in text for part in self.fail):
            if check:
                raise TrialError("simuliert")
            return ""
        if command[:2] == ["docker", "inspect"]:
            return AUTH_IMAGE if command[-1] == app.AUTH_CONTAINER else IMAGE
        if command[:2] == ["docker", "ps"]:
            return self.leftovers
        return ""

    def ran(self, fragment: str) -> bool:
        return any(fragment in " ".join(command) for command, _stdin in self.commands)


@pytest.fixture
def host(tmp_path):
    return Host(tmp_path)


def test_create_sets_up_a_complete_trial_in_first_setup_mode(host):
    trial = app.create(host.system, " Person@Example.ORG ", key=KEY)
    directory = host.system.base / "tabc123"
    record = json.loads((directory / "trial.json").read_text("utf-8"))
    assert record == {"name": "tabc123", "email": "person@example.org", "domain": "tabc123.inboxstride.de",
                      "port": 8800, "image": IMAGE, "created_at": "2026-11-29T12:00:00+00:00",
                      "ends_at": "2026-12-29T12:00:00+00:00", "status": "ready", "auth": "registered"}
    assert trial.record == record
    compose = (directory / "compose.yaml").read_text("utf-8")
    assert f"image: {IMAGE}" in compose and '"127.0.0.1:8800:8765"' in compose
    assert "MAILHELP_SETUP_ALLOWED_HOSTS: tabc123.inboxstride.de" in compose and "name: mailhelp-tabc123" in compose
    assert "customer_mode: true" in (directory / "operator.yaml").read_text("utf-8")
    assert "instance: tabc123" in (directory / "operator.yaml").read_text("utf-8")
    hosted = directory / "hosted-auth"
    assert host.owners == [(directory / "runtime", 65532), (hosted, 65532), (hosted / "tabc123.pem", 65532),
                           (hosted / "tabc123.key", 65532), (hosted / "ca.pem", 65532)]
    https = host.system.etc / "nginx/sites-available/mailhelp-tabc123-https"
    assert "proxy_pass http://127.0.0.1:8800;" in https.read_text("utf-8")
    assert (host.system.etc / "nginx/sites-enabled/mailhelp-tabc123-http").is_symlink()
    assert (host.system.etc / "systemd/system/mailhelp-cert-renew@.timer").is_file()
    valuation = [stdin for command, stdin in host.commands if "--set-valuation" in command]
    assert valuation == ["BEWERTUNG\n"]
    assert host.ran("certonly --webroot -w /webroot --cert-name tabc123.inboxstride.de")
    assert host.ran("enable --now mailhelp-cert-renew@tabc123.inboxstride.de.timer")
    assert host.ran("up -d")
    assert "person@example.org" not in " ".join(" ".join(command) for command, _stdin in host.commands)
    # 9.3: AI key and central sign-in come from operator.env, never from a command or the output.
    assert "env_file:\n      - ./operator.env" in compose and "./hosted-auth:/hosted-auth:ro" in compose
    assert "inboxstride-auth:\n    external: true" in compose
    secrets = directory / "operator.env"
    assert f"OPENROUTER_API_KEY={KEY}\n" in secrets.read_text("utf-8")
    assert "MAILHELP_HOSTED_AUTH_URL=https://auth-intern:8443" in secrets.read_text("utf-8")
    assert "MAILHELP_HOSTED_AUTH_CERT=/hosted-auth/tabc123.pem" in secrets.read_text("utf-8")
    assert oct(secrets.stat().st_mode & 0o777) in {"0o600", "0o666"}  # Windows knows no owner-only bits
    assert (hosted / "ca.pem").read_text("utf-8") == "synthetic ca"
    every = " ".join(" ".join(command) + (stdin or "") for command, stdin in host.commands) + " ".join(host.output)
    assert KEY not in every and KEY not in (directory / "trial.json").read_text("utf-8")
    assert host.ran(f"docker run --rm --network none --user 0:0 -v {host.auth / 'ca'}:/ca:ro -v {hosted}:/out "
                    f"{AUTH_IMAGE} issue /ca /out tabc123")
    auth = [" ".join(command) for command, _stdin in host.commands if "inboxstride-auth" in command]
    assert [line.split("compose.yaml ")[1].split(" -v")[0] for line in auth] == [
        "stop auth", "run --rm --no-deps -T", "up -d --no-deps auth"]
    assert "auth register tabc123 tabc123.inboxstride.de /register/tabc123.pem" in auth[1]
    assert host.ran("tar -C") and host.ran("chmod 600")
    assert host.output[-2].startswith("TRIAL_READY tabc123 https://tabc123.inboxstride.de/")


def test_a_second_trial_gets_another_name_and_port_and_existing_units_stay(host):
    app.create(host.system, "a@example.org", key=KEY)
    units = host.system.etc / "systemd/system/mailhelp-cert-renew@.service"
    units.write_text("eigene Fassung", encoding="utf-8")
    host.busy_ports = {8801}
    host.names = iter(["tabc123", "tdef456"])  # the first name is taken: the next one is used
    second = app.create(host.system, "b@example.org", key=KEY, days=7, image="mailhelp-production:9.1.33-def5678")
    assert (second.name, second.port, second.record["ends_at"]) == ("tdef456", 8802, "2026-12-06T12:00:00+00:00")
    assert units.read_text("utf-8") == "eigene Fassung"
    with pytest.raises(TrialError, match="bereits ein Testaccount"):
        app.create(host.system, "A@example.org", key=KEY)


@pytest.mark.parametrize(("email", "days", "image", "message"), [
    ("keine-adresse", 30, None, "E-Mail"), ("a@example.org", 0, None, "Laufzeit"),
    ("a@example.org", 91, None, "Laufzeit"), ("a@example.org", 30, "kein image", "Image")])
def test_invalid_requests_change_nothing(host, email, days, image, message):
    with pytest.raises(TrialError, match=message):
        app.create(host.system, email, key=KEY, days=days, image=image)
    assert not host.system.base.exists()


def test_missing_dns_stops_before_anything_is_written(host):
    host.dns["tabc123.inboxstride.de"] = set()
    with pytest.raises(TrialError, match=r"\*\.inboxstride\.de"):
        app.create(host.system, "a@example.org", key=KEY)
    assert list(host.system.base.iterdir()) == []
    host.dns["tdef456.inboxstride.de"] = {"198.51.100.1"}
    with pytest.raises(TrialError, match="DNS"):
        app.create(host.system, "a@example.org", key=KEY)


def test_no_free_port_or_name(host):
    host.busy_ports = set(app.PORTS)
    with pytest.raises(TrialError, match="Kein freier Port"):
        app.create(host.system, "a@example.org", key=KEY)
    host.names = iter(["ungültig"] * 20)
    with pytest.raises(TrialError, match="eindeutiger Name"):
        app.create(host.system, "a@example.org", key=KEY)


@pytest.mark.parametrize("step", ["--set-valuation", "certonly", "up -d$", "probe", "issue /ca", "auth register",
                                  "tar -C"])
def test_a_failed_step_removes_everything_again(host, step):
    if step == "probe":
        host.ready = False
    else:
        host.fail.add(step)
    with pytest.raises(TrialError):
        app.create(host.system, "a@example.org", key=KEY)
    assert not (host.system.base / "tabc123").exists()
    assert not list((host.system.etc / "nginx/sites-enabled").glob("*"))
    assert "ROLLBACK tabc123" in host.output
    assert not host.ran("lead_service.py")  # the trial request stays until the trial is provisioned or removed
    # 9.3: once a registration started, the rollback blocks the instance; the sign-in always runs again.
    started = step not in {"issue /ca"}
    assert host.ran("auth disable tabc123") == started
    assert not started or host.commands[-1][0][:2] == ["docker", "ps"] and host.ran("up -d --no-deps auth")


def test_an_incomplete_rollback_names_the_manual_removal(host):
    host.fail.update({"certonly", "docker ps"})
    with pytest.raises(TrialError, match="simuliert"):
        app.create(host.system, "a@example.org", key=KEY)
    assert host.output[-1] == "ROLLBACK_INCOMPLETE tabc123: mailhelp-trial remove tabc123 --confirm tabc123"


def test_remove_deletes_every_copy_and_records_no_personal_data(host):
    app.create(host.system, "person@example.org", key=KEY)
    backups = host.system.backups
    (backups / "tabc123-upgrade-20261201T000000Z").mkdir(parents=True)
    (backups / "tabc123-upgrade-20261201T000000Z" / "runtime.tar.gz").write_bytes(b"synthetic")
    (backups / "tabc123-note.txt").write_text("synthetic", encoding="utf-8")
    (backups / "kunde-upgrade-20261201T000000Z").mkdir()
    host.commands.clear()
    host.clock = NOW + timedelta(days=31)
    assert app.main(["remove", "tabc123", "--confirm", "tabc123"], host.system) == 0
    assert not (host.system.base / "tabc123").exists()
    assert sorted(path.name for path in backups.iterdir()) == ["kunde-upgrade-20261201T000000Z"]
    assert not list((host.system.etc / "nginx/sites-available").glob("*tabc123*"))
    assert not list((host.system.etc / "nginx/sites-enabled").glob("*tabc123*"))
    assert host.ran("down --volumes") and host.ran("delete --cert-name tabc123.inboxstride.de")
    assert host.ran("disable --now mailhelp-cert-renew@tabc123.inboxstride.de.timer")
    assert host.ran("lead_service.py delete --data-dir /var/lib/inboxstride/leads --email person@example.org")
    log = (host.system.base / "deletions.jsonl").read_text("utf-8")
    assert json.loads(log) == {"name": "tabc123", "removed_at": "2026-12-30T12:00:00+00:00",
                               "ended_at": "2026-12-29T12:00:00+00:00"}
    assert "example.org" not in log
    assert host.output[-2] == "TRIAL_DELETED tabc123"


def test_remove_is_safe_for_partial_trials_and_reports_leftovers(host):
    directory = host.system.base / "tabc123"
    directory.mkdir(parents=True)
    (directory / "trial.json").write_text(json.dumps({"email": "a@example.org", "port": 8800,
                                                      "ends_at": NOW.isoformat()}), encoding="utf-8")
    app.remove(host.system, "tabc123")  # no compose file, no sites, no backups directory
    assert not host.ran("down --volumes") and not host.ran("reload nginx")
    app.teardown(host.system, app.Trial("tzzz999", {"email": "c@example.org"}), delete_lead=False)
    second = app.create(host.system, "b@example.org", key=KEY)
    host.leftovers = "0123456789ab"
    with pytest.raises(TrialError, match="nicht vollständig entfernt"):
        app.remove(host.system, second.name)


def test_remove_requires_an_existing_valid_name_and_confirmation(host):
    assert app.main(["remove", "tabc123", "--confirm", "tabc999"], host.system) == 1
    assert host.output[-1] == "FEHLER: --confirm muss dem Namen entsprechen"
    with pytest.raises(TrialError, match="existiert nicht"):
        app.remove(host.system, "tabc123")
    with pytest.raises(TrialError, match="Ungültiger"):
        app.remove(host.system, "../kunde")


def test_remove_expired_and_list(host):
    app.create(host.system, "a@example.org", key=KEY, days=1)
    app.create(host.system, "b@example.org", key=KEY, days=30)
    (host.system.base / "notes").mkdir()
    host.output.clear()
    host.clock = NOW + timedelta(days=2)
    app.main(["list"], host.system)
    assert host.output == [
        "tabc123\ttabc123.inboxstride.de\ta@example.org\tbis 2026-11-30T12:00:00+00:00\tabgelaufen",
        "tdef456\ttdef456.inboxstride.de\tb@example.org\tbis 2026-12-29T12:00:00+00:00\tready"]
    assert app.main(["remove-expired", "--yes"], host.system) == 0
    assert host.output[-1] == "EXPIRED_REMOVED 1"
    assert [trial.name for trial in app.trials(host.system)] == ["tdef456"]


def test_set_image_updates_every_trial_and_keeps_runtime_data(host):
    assert app.set_image(host.system, IMAGE) == []
    app.create(host.system, "a@example.org", key=KEY)
    marker = host.system.base / "tabc123/runtime/config.yaml"
    marker.write_text("bleibt", encoding="utf-8")
    assert app.main(["set-image", "mailhelp-production:9.1.35-fff0000"], host.system) == 0
    assert "image: mailhelp-production:9.1.35-fff0000" in (host.system.base / "tabc123/compose.yaml").read_text()
    assert app.load(host.system, "tabc123").record["image"] == "mailhelp-production:9.1.35-fff0000"
    assert marker.read_text("utf-8") == "bleibt" and host.output[-1] == "IMAGE_UPDATED 1"
    with pytest.raises(TrialError, match="Image"):
        app.set_image(host.system, "latest")


def test_main_create_reports_errors(host, monkeypatch):
    key = ["--openrouter-key-file", str(host.key_file)]
    assert app.main(["create", "--email", "a@example.org", "--days", "3", *key], host.system) == 0
    assert app.main(["create", "--email", "a@example.org", *key], host.system) == 1
    assert host.output[-1] == "FEHLER: Für diese Adresse besteht bereits ein Testaccount"
    monkeypatch.setattr(sys, "stdin", __import__("io").StringIO(KEY + "\n"))
    assert app.main(["create", "--email", "b@example.org", "--openrouter-key-file", "-"], host.system) == 0
    assert f"OPENROUTER_API_KEY={KEY}" in (host.system.base / "tdef456/operator.env").read_text("utf-8")
    assert app.main(["create", "--email", "c@example.org", "--openrouter-key-file", str(host.key_file) + ".fehlt"],
                    host.system) == 1
    assert host.output[-1] == "FEHLER: Schlüsselquelle nicht lesbar"
    host.key_file.write_text("# kein Schlüssel\n", encoding="utf-8")
    assert app.main(["create", "--email", "c@example.org", *key], host.system) == 1
    assert host.output[-1] == "FEHLER: Ungültiger OpenRouter-Schlüssel in der Schlüsselquelle"


def test_an_unexpected_sign_in_image_stops_the_creation(host):
    original = host.run

    def inspect(command, stdin, check, cwd):
        if command[-1] == app.AUTH_CONTAINER:
            return "kein image"
        return original(command, stdin, check, cwd)
    host.system.run_command = inspect
    with pytest.raises(TrialError, match="Anmeldedienstes"):
        app.create(host.system, "a@example.org", key=KEY)
    assert not (host.system.base / "tabc123").exists()


def test_remove_blocks_the_instance_at_the_sign_in_and_names_the_key_revocation(host):
    """9.3 (A9): removal disables the instance (its accesses end) without a state backup of its own."""
    app.create(host.system, "a@example.org", key=KEY)
    host.commands.clear()
    app.remove(host.system, "tabc123")
    auth = [" ".join(command) for command, _stdin in host.commands if "inboxstride-auth" in command]
    assert len(auth) == 3 and auth[1].endswith("run --rm --no-deps -T auth disable tabc123")
    assert not host.ran("tar -C") and not (host.system.base / "tabc123").exists()
    assert host.output[-1].startswith("Betreiberschritt: Einen eigenen OpenRouter-Schlüssel von tabc123")
    assert not list(host.system.backups.glob("tabc123-*"))


def test_a_failed_disable_of_a_registered_trial_keeps_it_for_another_attempt(host):
    app.create(host.system, "a@example.org", key=KEY)
    host.fail.add("auth disable")
    with pytest.raises(TrialError):
        app.remove(host.system, "tabc123")
    assert (host.system.base / "tabc123/trial.json").is_file() and host.ran("up -d --no-deps auth")
    host.fail.clear()
    app.remove(host.system, "tabc123")
    assert not (host.system.base / "tabc123").exists()


def test_real_system_helpers(monkeypatch):
    calls = []

    def fake_run(command, **kwargs):
        calls.append((command, kwargs))
        return subprocess.CompletedProcess(command, 3 if command[0] == "false" else 0, " ok \n", "")

    monkeypatch.setattr(app.subprocess, "run", fake_run)
    assert app._run(["true"], "x", True, None) == "ok"
    assert app._run(["false"], None, False, None) == "ok"
    with pytest.raises(TrialError, match=r"\(3\): false"):
        app._run(["false", "secret-value-not-shown", "a", "b", "c"], None, True, None)
    assert calls[0][1] == {"input": "x", "capture_output": True, "text": True, "cwd": None}
    with patch.object(app.socket, "getaddrinfo", return_value=[(2, 1, 6, "", ("203.0.113.7", 443))]):
        assert app._resolve("tabc123.inboxstride.de") == {"203.0.113.7"}
    with patch.object(app.socket, "getaddrinfo", side_effect=OSError):
        assert app._resolve("tabc123.inboxstride.de") == set()
    with patch.object(app.socket, "socket") as factory:
        factory.return_value.__enter__.return_value.connect_ex.return_value = 111
        assert app._port_free(8800)
    response = patch.object(app.urllib.request, "urlopen")
    with response as urlopen:
        urlopen.return_value.__enter__.return_value.status = 200
        assert app._probe(8800, "tabc123.inboxstride.de")
        request = urlopen.call_args.args[0]
        assert (request.full_url, request.get_header("Host")) == ("http://127.0.0.1:8800/anmelden",
                                                                   "tabc123.inboxstride.de")
    with patch.object(app.urllib.request, "urlopen", side_effect=OSError):
        assert not app._probe(8800, "tabc123.inboxstride.de")
    assert app.NAME.fullmatch(app._token())


def test_entry_point_with_the_real_defaults_lists_nothing_without_trials(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["mailhelp-trial", "list"])
    with pytest.raises(SystemExit) as exit_:
        runpy.run_module("devtools.trial_instance", run_name="__main__")
    assert exit_.value.code == 0


def test_embedded_templates_match_the_versioned_server_templates():
    root = Path(__file__).resolve().parents[2] / "ops/server"

    def body(name):
        return "".join(line for line in (root / name).read_text("utf-8").splitlines(keepends=True)
                       if not line.startswith("#"))

    assert app.RENEW_SERVICE == body("mailhelp-cert-renew@.service")
    assert app.RENEW_TIMER == body("mailhelp-cert-renew@.timer")
    assert "ExecStart=/usr/local/sbin/mailhelp-trial remove-expired --yes" in body("mailhelp-trial-expire.service")
    kunde = body("nginx-kunde.example.conf").replace("kunde.inboxstride.de", "{domain}").replace("kunde", "{name}")
    trial = "".join(line for line in app.NGINX_HTTPS.splitlines(keepends=True) if not line.startswith("#"))
    assert trial.replace("{{", "{").replace("}}", "}") == kunde.replace("8766", "{port}")


def test_the_script_runs_directly_on_the_server():
    """9.2.2 regression: installed as /usr/local/sbin/mailhelp-trial and started by systemd, the script needs a
    shebang and LF line endings; Windows checkouts and git archive (core.autocrlf) produce CRLF, so .gitattributes must pin LF for it and the
    systemd templates (9.2.1 failed on the VPS with "$'\r': command not found")."""
    root = Path(__file__).resolve().parents[2]
    assert (root / "devtools/trial_instance.py").read_text("utf-8").splitlines()[0] == "#!/usr/bin/env python3"
    for name in ["devtools/trial_instance.py", "ops/server/mailhelp-trial-expire.service",
                 "ops/server/mailhelp-trial-expire.timer", "ops/server/mailhelp-cert-renew@.service",
                 "ops/server/mailhelp-cert-renew@.timer"]:
        result = subprocess.run(["git", "check-attr", "eol", "--", name], cwd=root, capture_output=True, text=True,
                                check=True)
        assert result.stdout.strip().endswith("eol: lf"), result.stdout
