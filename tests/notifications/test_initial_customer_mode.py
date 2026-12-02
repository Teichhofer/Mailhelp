"""9.3: first setup of a customer instance – the operator provides the AI access, the customer never sees it.

Every service is synthetic; the operator's key comes from the process environment as in operator.env.
"""
import json
from urllib.parse import urlencode

import pytest
import yaml

from mailhelp.config import load_all
from mailhelp.runtime.initial_setup import OperatorOnly
from mailhelp.runtime.instance_mode import InstanceModeError
from mailhelp.runtime.setup_messages import SetupProblem
from mailhelp.web.auth import WebAuth
from mailhelp.web.http import Request
from tests.fakes.initial_harness import InitialHarness, SyntheticChecks, initial, request  # noqa: F401

OPERATOR_KEY = "sk-or-synthetic-operator-key-0123456789"
OPERATOR_YAML = "schema_version: 1\ncustomer_mode: true\ninstance: kunde\n"


class Recorder:
    def __init__(self):
        self.events = []

    def event(self, level, module, event, **context):
        self.events.append((level, module, event, context))


class OperatorChecks(SyntheticChecks):
    """The AI check reads the operator's key from the environment, like SetupChecks._openrouter."""

    def __init__(self):
        super().__init__()
        self.refuse = None

    def llm(self, settings, env, prompts):
        self.calls.append("llm")
        assert settings.llm.provider == "openrouter"
        if self.refuse is not None:
            raise self.refuse
        if not env.get("OPENROUTER_API_KEY"):
            raise SetupProblem("llm.key_missing")
        return {"models": ["synthetic/model"], "balance": 42.5, "key_remaining": 7}


@pytest.fixture
def customer(tmp_path, monkeypatch, initial):  # noqa: F811 – the plain fixture clears the environment
    initial.close()
    directory = tmp_path / "kunde"
    directory.mkdir()
    (directory / "operator.yaml").write_text(OPERATOR_YAML, encoding="utf-8")
    harness = InitialHarness(directory, Recorder())
    harness.checks = harness.setup.checks = OperatorChecks()
    yield harness
    harness.close()


def as_token(h, token, method, path, form=None):
    path, _, query = path.partition("?")
    return h.app(Request(method, path, {"host": "127.0.0.1:8765", "content-type": "application/x-www-form-urlencoded",
                                        "cookie": "mh_session=" + token}, query, urlencode(form or {}).encode()))


def operator_session(h):
    token = h.auth.redeem("operator-browser", h.auth.issue_code("operator"), "Betreiber")
    return token, h.auth.authenticate(token)


def mailbox(h):
    return h.form(2, **{"imap.host": "imap.example.test", "imap.drafts_folder": "Entwürfe",
                        "IMAP_USERNAME": "kunde@example.test", "IMAP_PASSWORD": "synthetic-imap-password"})


def first_two_steps(h):
    assert request(h, "POST", "/einrichtung/speichern",
                   h.form(1, timezone="Europe/Berlin", password="synthetic-password")).status == 303
    assert request(h, "POST", "/einrichtung/speichern", mailbox(h)).status == 303


def targets(h):
    assert request(h, "POST", "/einrichtung/speichern",
                   h.form(4, **{"TODOIST_TOKEN": "synthetic-todoist-token", "GOOGLE_OAUTH_CLIENT_ID": "c",
                                "GOOGLE_OAUTH_CLIENT_SECRET": "s", "GOOGLE_OAUTH_REFRESH_TOKEN": "r"})).status == 303


def unchanged(h):
    """The draft and .env as they are now, to show that a refused request changed nothing."""
    env = h.directory / ".env"
    return (h.store.directory / "initial-setup.json").read_text(encoding="utf-8"), env.read_text(encoding="utf-8")


def test_regression_customer_instance_goes_from_mailbox_to_targets_without_an_ai_step(customer):
    """A1 – 30.11.2026 on kunde: after the mailbox the setup asked the customer for OPENROUTER_API_KEY."""
    h = customer
    first_two_steps(h)
    page = request(h, "GET", "/einrichtung/start")
    assert page.status == 200
    body = page.body.decode()
    assert "Kalender und Aufgaben" in body and "Schritt 3 von 4" in body
    for hidden in ("OPENROUTER_API_KEY", "ollama", "Ollama", 'name="llm.', "KI-Anbieter"):
        assert hidden not in body
    assert h.setup.state().step == 4 and h.setup.state().completed_step == 2


def test_customer_navigation_counts_four_visible_steps(customer):
    h = customer
    body = request(h, "GET", "/einrichtung/schritt/1").body.decode()
    assert "Schritt 1 von 4" in body and "4. Abschluss" in body and "3. Kalender und Aufgaben" in body
    assert "KI-Anbieter" not in body
    assert h.setup.steps == (1, 2, 4, 5)


def test_customer_session_cannot_reach_the_ai_step_on_any_way(customer, monkeypatch):
    """A2: GET, save and check of step 3 are refused for a customer session; nothing changes."""
    h = customer
    first_two_steps(h)
    before = unchanged(h)
    response = request(h, "GET", "/einrichtung/schritt/3")
    assert response.status == 303 and response.headers["Location"] == "/einrichtung/start"
    form = h.form(3, **{"llm.provider": "openrouter"})
    for path in ("/einrichtung/speichern", "/einrichtung/pruefen"):
        response = request(h, "POST", path, form)
        assert response.status == 403 and b"OPENROUTER" not in response.body
    # Even a bare step 3 without AI fields: customers never save or check it.
    for path in ("/einrichtung/speichern", "/einrichtung/pruefen"):
        assert request(h, "POST", path, h.form(3)).status == 403
    with pytest.raises(OperatorOnly):
        h.setup.save(h.actor, h.form(3))
    assert unchanged(h) == before
    assert "llm" not in h.checks.calls


@pytest.mark.parametrize(("step", "smuggled"), [
    (2, {"OPENROUTER_API_KEY": "sk-or-smuggled"}), (2, {"model": "x"}),
    (4, {"llm.provider": "ollama"}), (4, {"llm.ollama_address": "attacker.example:11434"}),
    (1, {"OPENROUTER_API_KEY": ""}),
])
def test_a_form_with_any_ai_field_is_refused_as_a_whole(customer, step, smuggled):
    """A3: no partial take-over – the mailbox or targets of the same form are not saved either."""
    h = customer
    if step == 4:
        first_two_steps(h)
    elif step == 2:
        assert request(h, "POST", "/einrichtung/speichern",
                       h.form(1, timezone="Europe/Berlin", password="synthetic-password")).status == 303
    before = unchanged(h)
    form = mailbox(h) if step == 2 else h.form(step, **{"TODOIST_TOKEN": "synthetic-todoist"})
    response = request(h, "POST", "/einrichtung/speichern", {**form, **smuggled})
    assert response.status == 403
    assert unchanged(h) == before
    assert request(h, "POST", "/einrichtung/pruefen", {**form, **smuggled}).status == 403


def test_operator_session_may_check_the_ai_access_but_never_enter_a_key(customer, monkeypatch):
    h = customer
    monkeypatch.setenv("OPENROUTER_API_KEY", OPERATOR_KEY)
    first_two_steps(h)
    token, _session = operator_session(h)
    page = as_token(h, token, "GET", "/einrichtung/schritt/3")
    assert page.status == 200
    body = page.body.decode()
    assert 'action="/einrichtung/pruefen"' in body and 'name="OPENROUTER_API_KEY"' not in body
    assert 'name="llm.' not in body and "/einrichtung/speichern" not in body
    csrf = h.auth.csrf_token(h.auth.authenticate(token).id)
    checked = as_token(h, token, "POST", "/einrichtung/pruefen",
                       {"step": "3", "csrf": csrf, "version": str(h.setup.state().version), "key": "a" * 32})
    assert checked.status == 200 and "Der KI-Anbieter ist erreichbar." in checked.body.decode()
    assert OPERATOR_KEY.encode() not in checked.body
    before = unchanged(h)
    for path, extra in (("/einrichtung/pruefen", {"OPENROUTER_API_KEY": "sk-or-typed"}),
                        ("/einrichtung/speichern", {}), ("/einrichtung/speichern", {"OPENROUTER_API_KEY": "x"})):
        response = as_token(h, token, "POST", path, {"step": "3", "csrf": csrf, "key": "b" * 32,
                                                     "version": str(h.setup.state().version), **extra})
        assert response.status == 403
    assert unchanged(h) == before


@pytest.mark.parametrize("problem", ["missing", "refused", "unreachable", "crashed"])
def test_finish_without_a_usable_operator_key_is_blocked_with_an_operator_message(customer, monkeypatch, problem):
    """A4: missing, refused or unreachable access blocks the finish; then the same version succeeds."""
    h = customer
    if problem != "missing":
        monkeypatch.setenv("OPENROUTER_API_KEY", OPERATOR_KEY)
    h.checks.refuse = {"missing": None, "refused": SetupProblem("llm.key_invalid"),
                       "unreachable": SetupProblem("network"), "crashed": RuntimeError(OPERATOR_KEY)}[problem]
    first_two_steps(h)
    targets(h)
    version = h.setup.state().version
    response = request(h, "POST", "/einrichtung/speichern", h.form(5, confirm="yes"))
    assert response.status == 409
    body = response.body.decode()
    code = "operator.llm_missing" if problem == "missing" else "operator.llm_failed"
    cause = ("Der Betreiber muss den KI-Zugang dieser Instanz noch einrichten." if problem == "missing"
             else "Der KI-Zugang des Betreibers ist gerade nicht nutzbar.")
    assert cause in body and "KI-Zugang des Betreibers" in body
    for hidden in (OPERATOR_KEY, OPERATOR_KEY[:6], "OPENROUTER_API_KEY", "/einrichtung/schritt/3", "Guthaben"):
        assert hidden not in body
    assert not (h.directory / "config.yaml").exists()
    assert h.setup.state().version == version and h.setup.state().status == "draft"
    assert ("WARNING", "web", "initial_setup_operator_llm", {"code": code}) in h.server.logger.events
    assert OPERATOR_KEY not in json.dumps(h.server.logger.events)
    # The operator provides or repairs the key; the customer finishes with the same draft version.
    h.checks.refuse = None
    monkeypatch.setenv("OPENROUTER_API_KEY", OPERATOR_KEY)
    response = request(h, "POST", "/einrichtung/speichern", h.form(5, confirm="yes"))
    assert response.status == 200 and h.setup.state().status == "done"


def test_finished_customer_setup_keeps_the_session_and_uses_openrouter(customer, monkeypatch):
    """A5: after the restart into normal operation the customer stays signed in as customer."""
    h = customer
    monkeypatch.setenv("OPENROUTER_API_KEY", OPERATOR_KEY)
    first_two_steps(h)
    targets(h)
    overview = request(h, "POST", "/einrichtung/pruefen", h.form(5))
    assert overview.status == 200
    body = overview.body.decode()
    assert "✓ KI-Zugang des Betreibers" in body and "Der KI-Zugang des Betreibers ist bereit." in body
    assert "Schritt 3: Kalender und Aufgaben" in body and "Guthaben" not in body and "synthetic/model" not in body
    assert request(h, "POST", "/einrichtung/speichern", h.form(5, confirm="yes")).status == 200
    config = yaml.safe_load((h.directory / "config.yaml").read_text(encoding="utf-8"))
    assert config["llm"]["provider"] == "openrouter"
    assert OPERATOR_KEY not in (h.directory / ".env").read_text(encoding="utf-8")
    cfg, *_ = load_all(h.directory, {"OPENROUTER_API_KEY": OPERATOR_KEY})
    assert cfg.llm.provider == "openrouter"
    restarted = WebAuth(h.store, "x" * 48, 30, lambda text: None)
    assert restarted.enter_customer_mode("kunde") == 0
    session = restarted.authenticate(h.token)
    assert session is not None and session.role == "customer" and session.instance == "kunde"
    assert not restarted.is_operator(session)


def test_a_draft_of_92_that_stopped_after_the_mailbox_continues_with_the_targets(customer):
    """AP6: kunde's draft (completed_step 2, step 3) is kept; the customer continues with step 4."""
    h = customer
    first_two_steps(h)
    path = h.store.directory / "initial-setup.json"
    raw = json.loads(path.read_text(encoding="utf-8"))
    raw.update(step=3, completed_step=2, model="synthetic:latest")
    raw["config"]["llm"] = {"provider": "ollama", "ollama_address": "attacker.example:11434"}
    path.write_text(json.dumps(raw), encoding="utf-8")
    state = h.setup.state()
    assert state.step == 4 and state.model == ""
    assert state.config["llm"] == {"provider": "openrouter", "ollama_address": "localhost:11434"}
    assert "Kalender und Aufgaben" in request(h, "GET", "/").body.decode()
    targets(h)
    assert h.setup.state().completed_step == 4


HOSTED = {"URL": "https://auth-intern:8443", "INSTANCE": "kunde", "CERT": "/hosted-auth/kunde.pem",
          "KEY": "/hosted-auth/kunde.key", "CA": "/hosted-auth/ca.pem"}


def test_regression_a_draft_started_before_the_central_sign_in_offers_google_through_it(customer, monkeypatch):
    """AP6 – 01.12.2026 on kunde: the operator provided MAILHELP_HOSTED_AUTH_* after the draft was started; the
    targets step still asked for the customer's own GOOGLE_OAUTH_* client data instead of the central sign-in."""
    h = customer
    first_two_steps(h)
    assert "hosted_auth" not in h.setup.state().config
    for key, value in HOSTED.items():
        monkeypatch.setenv("MAILHELP_HOSTED_AUTH_" + key, value)
    hosted = h.setup.state().config["hosted_auth"]
    assert hosted == {"enabled": True, "service_url": "https://auth-intern:8443", "instance_id": "kunde",
                      "certificate": "/hosted-auth/kunde.pem", "key": "/hosted-auth/kunde.key",
                      "ca": "/hosted-auth/ca.pem"}
    body = request(h, "GET", "/einrichtung/start").body.decode()
    assert "Mit Google verbinden" in body and "Schritt 3 von 4" in body
    assert 'name="GOOGLE_OAUTH_CLIENT_ID"' not in body
    assert request(h, "POST", "/einrichtung/speichern",
                   h.form(4, **{"TODOIST_TOKEN": "synthetic-todoist-token"})).status == 303
    saved = json.loads((h.store.directory / "initial-setup.json").read_text(encoding="utf-8"))
    assert saved["config"]["hosted_auth"] == hosted and saved["completed_step"] == 4


def test_regression_a_draft_keeps_its_central_sign_in_when_the_environment_changes_later(customer, monkeypatch):
    """9.3.7 – browser suite: 9.3.4 overwrote ``hosted_auth`` on every read; with two instances in one process the
    draft of one took the other's instance id and every Google sign-in failed ("Falscher Anmeldeauftrag")."""
    h = customer
    for key, value in HOSTED.items():
        monkeypatch.setenv("MAILHELP_HOSTED_AUTH_" + key, value)
    first_two_steps(h)  # saved with the central sign-in of this instance
    monkeypatch.setenv("MAILHELP_HOSTED_AUTH_INSTANCE", "andere")
    assert h.setup.state().config["hosted_auth"]["instance_id"] == "kunde"


def test_invalid_operator_yaml_stops_the_first_setup_like_the_normal_start(tmp_path):
    """A7."""
    (tmp_path / "operator.yaml").write_text("customer_mode: vielleicht\n", encoding="utf-8")
    with pytest.raises(InstanceModeError):
        InitialHarness(tmp_path)


def test_self_operated_setup_keeps_five_steps_and_its_ai_step(initial):  # noqa: F811
    """A6: without operator.yaml nothing changes."""
    h = initial
    body = request(h, "GET", "/").body.decode()
    assert "Schritt 1 von 5" in body and "3. KI-Anbieter" in body
    assert h.setup.steps == (1, 2, 3, 4, 5) and not h.setup.customer
    h.setup.refuse_llm(h.actor, 3, {"OPENROUTER_API_KEY": "x"})
