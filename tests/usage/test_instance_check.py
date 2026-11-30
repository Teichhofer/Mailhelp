"""8.7.9 (AP5): the operator's setup check of a customer instance – read-only and without secrets."""
from __future__ import annotations

import sys
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path

import httpx
import pytest
import yaml

import mailhelp
from mailhelp import cli
from mailhelp.app.instance_check import Online, check_hosted, check_instance, check_llm
from mailhelp.config.target_settings import HostedAuthSettings
from mailhelp.external.hosted_oauth import HostedRefused, HostedUnavailable
from mailhelp.persistence.storage import JsonStore
from mailhelp.runtime.setup_messages import SetupProblem
from mailhelp.usage.valuations import USAGE_DIRECTORY, Valuations
from mailhelp.web.auth import SESSIONS

NOW = datetime(2026, 11, 26, 12, tzinfo=UTC)


def session(number: int, role: str | None, *, instance: str | None = "kunde", expires=NOW + timedelta(days=1)):
    return {"id": f"{number:016x}", "token_hash": "a" * 64, "device": "Gerät", "created_at": NOW.isoformat(),
            "last_used_at": NOW.isoformat(), "expires_at": expires.isoformat(), "role": role, "instance": instance}


KEY = "sk-or-synthetic-operator-key-0123456789"


def hosted_env(directory, *, files=True):
    """9.3: the operator's central sign-in as operator.env provides it; synthetic certificate files."""
    paths = {}
    for name in ("cert", "key", "ca"):
        paths[name] = directory / "hosted-auth" / f"kunde.{name}"
        if files:
            paths[name].parent.mkdir(exist_ok=True)
            paths[name].write_text("synthetic", encoding="utf-8")
    return {"MAILHELP_HOSTED_AUTH_URL": "https://auth-intern:8443", "MAILHELP_HOSTED_AUTH_INSTANCE": "kunde",
            "MAILHELP_HOSTED_AUTH_CERT": str(paths["cert"]), "MAILHELP_HOSTED_AUTH_KEY": str(paths["key"]),
            "MAILHELP_HOSTED_AUTH_CA": str(paths["ca"])}


def run(directory, state, env=None, online=None):
    lines: list[str] = []
    code = check_instance(directory, state, out=lines.append, clock=lambda: NOW,
                          env={} if env is None else env, online=online)
    return code, "\n".join(lines)


@pytest.fixture
def instance(tmp_path):
    state = tmp_path / "data" / "production"
    (tmp_path / "operator.yaml").write_text(yaml.safe_dump(
        {"schema_version": 1, "customer_mode": True, "instance": "kunde", "learning_usd_per_million_tokens": "1.2"}))
    return tmp_path, state


def test_a_fresh_customer_instance_names_every_missing_step_without_secrets(instance):
    directory, state = instance
    (directory / "operator.yaml").write_text(yaml.safe_dump({"schema_version": 1, "customer_mode": True,
                                                             "instance": "kunde"}))
    code, text = run(directory, state)
    assert code == 1 and "OK: Kundenmodus aktiv, Instanz kunde" in text
    for missing in ("FEHLT: Bewertungsstand fehlt", "FEHLT: Preisannahme für Lernläufe fehlt",
                    "FEHLT: KI-Zugang fehlt: OPENROUTER_API_KEY in operator.env bereitstellen",
                    "FEHLT: Zentrale Anmeldung fehlt: MAILHELP_HOSTED_AUTH_*",
                    "FEHLT: Ersteinrichtung offen", "FEHLT: Kein Betreiberzugang: mailhelp --pair --operator"):
        assert missing in text, missing
    assert "6 Schritt(e) offen." in text and not state.exists()  # reading creates nothing


def test_a_ready_instance_counts_only_valid_sessions_of_its_own_instance(instance):
    directory, state = instance
    Valuations(state / USAGE_DIRECTORY).add(Decimal(1), Decimal(900), "operator-cli", NOW - timedelta(days=1))
    (directory / "config.yaml").write_text("{}")
    with JsonStore(state) as store:
        store.save(SESSIONS, {"schema_version": 1, "sessions": [
            session(1, "operator"), session(2, "customer"), session(3, "customer"),
            session(4, "operator", instance="andere"), session(5, "operator", expires=NOW - timedelta(seconds=1)),
            session(6, None)]})
    code, text = run(directory, state, {"OPENROUTER_API_KEY": KEY, **hosted_env(directory)})
    assert code == 0 and "Bereit für die Abnahme." in text
    assert "OK: KI-Zugang des Betreibers gesetzt (OPENROUTER_API_KEY)" in text
    assert "OK: Zentrale Anmeldung konfiguriert, Instanz kunde" in text and KEY not in text
    assert "OK: Bewertungsstand 1: 1 USD je EUR, Aufschlag 900 %" in text
    assert "OK: Preisannahme für Lernläufe: 1.2 USD je Million Tokens" in text
    assert "OK: 1 gültige Betreibersitzung(en)" in text and "HINWEIS: 2 gültige Kundensitzung(en)" in text
    assert "a" * 64 not in text and f"{1:016x}" not in text


def test_damaged_session_state_counts_as_no_access(instance):
    directory, state = instance
    state.mkdir(parents=True)
    (state / (SESSIONS + ".json")).write_text("{kaputt", encoding="utf-8")
    code, text = run(directory, state)
    assert code == 1 and "FEHLT: Kein Betreiberzugang" in text


def test_a_self_operated_instance_and_an_invalid_operator_file(tmp_path):
    assert run(tmp_path, tmp_path / "state")[0] == 0
    assert "selbst betriebene Instanz" in run(tmp_path, tmp_path / "state")[1]
    (tmp_path / "operator.yaml").write_text("customer_mode: [")
    code, text = run(tmp_path, tmp_path / "state")
    assert code == 2 and text.startswith("FEHLT: operator.yaml ist ungültig")


def test_the_cli_runs_the_check_before_the_first_setup(instance, monkeypatch, capsys):
    directory, _state = instance
    monkeypatch.setattr(sys, "argv", ["mailhelp", "--check-instance", "--config-directory", str(directory)])
    assert cli.main() == 1 and "FEHLT: Ersteinrichtung offen" in capsys.readouterr().out


def test_a_damaged_valuation_counts_as_missing(instance):
    directory, state = instance
    (state / USAGE_DIRECTORY).mkdir(parents=True)
    (state / USAGE_DIRECTORY / "valuations.json").write_text("{kaputt", encoding="utf-8")
    code, text = run(directory, state)
    assert code == 1 and "FEHLT: Bewertungsstand fehlt" in text


def test_the_cli_offers_the_online_check(instance, monkeypatch, capsys):
    """9.3: --online wires the real network checks; synthetic ones replace them here."""
    directory, _state = instance
    calls = []
    monkeypatch.setattr(cli, "Online", lambda: calls.append("online") or None)
    monkeypatch.setattr(sys, "argv", ["mailhelp", "--check-instance", "--online", "--config-directory", str(directory)])
    assert cli.main() == 1 and calls == ["online"]


def test_central_sign_in_after_the_setup_comes_from_config_yaml(instance):
    """A8: after the setup config.yaml holds hosted_auth; damaged files and an unreadable certificate count."""
    directory, state = instance
    env = hosted_env(directory)
    hosted = {"enabled": True, "service_url": env["MAILHELP_HOSTED_AUTH_URL"], "instance_id": "kunde",
              "certificate": env["MAILHELP_HOSTED_AUTH_CERT"], "key": env["MAILHELP_HOSTED_AUTH_KEY"],
              "ca": env["MAILHELP_HOSTED_AUTH_CA"]}
    (directory / "config.yaml").write_text(yaml.safe_dump({"hosted_auth": hosted}), encoding="utf-8")
    assert "OK: Zentrale Anmeldung konfiguriert, Instanz kunde" in run(directory, state)[1]
    (directory / "hosted-auth" / "kunde.key").unlink()
    assert "FEHLT: Zentrale Anmeldung: Datei nicht lesbar (key)" in run(directory, state)[1]
    for damaged in ("hosted_auth: [", yaml.safe_dump({"hosted_auth": {**hosted, "instance_id": "X"}}), "- liste"):
        (directory / "config.yaml").write_text(damaged, encoding="utf-8")
        assert "FEHLT: Zentrale Anmeldung fehlt" in run(directory, state)[1]
    (directory / "config.yaml").write_text(yaml.safe_dump({"hosted_auth": {"enabled": False}}), encoding="utf-8")
    (directory / "hosted-auth" / "kunde.key").write_text("synthetic", encoding="utf-8")
    assert "OK: Zentrale Anmeldung konfiguriert" in run(directory, state, env)[1]  # env still provides it


def test_without_arguments_the_check_reads_dotenv_and_the_process_environment(instance, monkeypatch):
    directory, state = instance
    for name in ("OPENROUTER_API_KEY", "MAILHELP_HOSTED_AUTH_URL"):
        monkeypatch.delenv(name, raising=False)
    (directory / ".env").write_text(f"OPENROUTER_API_KEY={KEY}\n", encoding="utf-8")
    lines: list[str] = []
    check_instance(directory, state, out=lines.append, clock=lambda: NOW)
    assert any(line.startswith("OK: KI-Zugang des Betreibers gesetzt") for line in lines)
    assert all(KEY not in line for line in lines)


class Synthetic:
    def __init__(self, llm=None, hosted=None):
        self.errors, self.calls = {"llm": llm, "hosted": hosted}, []

    def llm(self, directory, env):
        self.calls.append(("llm", env["OPENROUTER_API_KEY"] == KEY))
        if self.errors["llm"]:
            raise self.errors["llm"]

    def hosted(self, settings):
        self.calls.append(("hosted", settings.instance_id))
        if self.errors["hosted"]:
            raise self.errors["hosted"]


@pytest.mark.parametrize(("llm", "hosted", "expected"), [
    (None, None, ["OK: Online: OpenRouter nimmt den Schlüssel an", "OK: Online: zentrale Anmeldung über mTLS"]),
    (SetupProblem("llm.key_invalid"), HostedUnavailable("x"),
     ["FEHLT: Online: KI-Zugang nicht nutzbar (llm.key_invalid)",
      "FEHLT: Online: zentrale Anmeldung nicht erreichbar (HostedUnavailable)"]),
    (SetupProblem("llm.no_credit"), HostedRefused("unknown_instance"),
     ["FEHLT: Online: KI-Zugang nicht nutzbar (llm.no_credit)",
      "FEHLT: Online: zentrale Anmeldung nicht erreichbar (HostedRefused)"]),
])
def test_online_check_reports_both_services_without_secrets(instance, llm, hosted, expected):
    directory, state = instance
    probes = Synthetic(llm, hosted)
    code, text = run(directory, state, {"OPENROUTER_API_KEY": KEY, **hosted_env(directory)},
                     Online(llm=probes.llm, hosted=probes.hosted))
    for line in expected:
        assert line in text
    assert probes.calls == [("llm", True), ("hosted", "kunde")] and KEY not in text and code == 1


def test_online_check_skips_what_is_not_provided(instance):
    directory, state = instance
    probes = Synthetic()
    code, text = run(directory, state, hosted_env(directory, files=False), Online(probes.llm, probes.hosted))
    assert probes.calls == [] and "Online:" not in text and code == 1


def test_real_online_checks_use_openrouter_and_mtls_with_synthetic_transports(tmp_path):
    """The default probes: SetupChecks.openrouter and one POST /intern/providers, all simulated."""
    def openrouter(request):
        if request.url.path.endswith("/key"):
            return httpx.Response(401, json={"error": "invalid"})
        return httpx.Response(500)
    with pytest.raises(SetupProblem) as refused:
        check_llm(tmp_path, {"OPENROUTER_API_KEY": KEY}, httpx.MockTransport(openrouter))
    assert refused.value.code == "llm.key_invalid"
    (tmp_path / "prompts.yaml").write_text((Path(mailhelp.__file__).parent / "defaults/prompts.yaml")
                                           .read_text(encoding="utf-8"), encoding="utf-8")
    with pytest.raises(SetupProblem) as missing:
        check_llm(tmp_path, {}, httpx.MockTransport(openrouter))
    assert missing.value.code == "llm.key_missing"
    settings = HostedAuthSettings(enabled=True, service_url="https://auth-intern:8443", instance_id="kunde",
                                  certificate="c", key="k", ca="a")
    seen = []
    def service(request):
        seen.append(request.url.path)
        return httpx.Response(200, json={"providers": ["google"]})
    check_hosted(settings, httpx.MockTransport(service))
    assert seen == ["/intern/providers"]
    with pytest.raises(HostedRefused):
        check_hosted(settings, httpx.MockTransport(lambda request: httpx.Response(403, json={"error": "disabled"})))
    with pytest.raises(HostedUnavailable):
        check_hosted(HostedAuthSettings(enabled=True, service_url="https://auth-intern:8443", instance_id="kunde",
                                        certificate=str(tmp_path / "fehlt.pem"), key=str(tmp_path / "fehlt.key"),
                                        ca=str(tmp_path / "fehlt-ca.pem")))
