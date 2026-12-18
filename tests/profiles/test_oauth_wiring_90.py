"""9.0: wiring of the activation into first run, running app, providers and the CLI; synthetic data only."""
import sys
from pathlib import Path
from types import SimpleNamespace as NS

import httpx
import pytest

from mailhelp import cli
from mailhelp.config import TargetSettings
from mailhelp.external import providers
from mailhelp.external.contracts import OAuthTokenError
from mailhelp.external.pending_target import PendingTarget
from mailhelp.runtime import oauth_cli
from mailhelp.runtime.google_login import login
from tests.fakes.hosted_web import fields
from tests.fakes.initial_harness import initial, request  # noqa: F401
from tests.fakes.oauth_providers_90 import ProviderApi
from tests.fakes.shared_core import prompt_config
from tests.fakes.shared_decision_test import secrets
from tests.fakes.shared_profiles import TOPICS, settings

ACCOUNT = "a" * 64
BINDING = "b" * 64


def test_bindings_name_the_checked_binding_then_the_account_then_the_provider():
    base = TargetSettings(google_calendar="primary", todoist_project="inbox", task_provider="google_tasks",
                          google_tasks_list="list")
    assert base.calendar_binding == "google" and base.task_binding == "google_tasks"
    accounts = base.model_copy(update={"oauth_accounts": {"google": ACCOUNT}})
    assert accounts.calendar_binding == "google-" + "a" * 16 and accounts.task_binding == "google_tasks-" + "a" * 16
    bound = accounts.model_copy(update={"oauth_bindings": {"google": BINDING}})
    assert bound.calendar_binding == "google-" + "b" * 16 and bound.task_binding == "google_tasks-" + "b" * 16


def test_providers_use_private_grants_and_keep_pending_roles_blocked(tmp_path):
    from mailhelp.external.oauth_grants import save_grant

    cfg = settings(tmp_path)
    target = cfg.targets.model_copy(update={"calendar_provider": "google", "google_calendar": "primary",
                                            "oauth_grants": {"google": "c" * 32}})
    with pytest.raises(ValueError, match="Zugangsspeicher"):
        providers.build_writers(cfg.model_copy(update={"targets": target}), secrets(), None)
    save_grant(tmp_path, "c" * 32, {"refresh_token": "private-grant"})
    pending = target.model_copy(update={"oauth_pending": ["tasks"], "task_provider": "todoist"})
    writers = providers.build_writers(cfg.model_copy(update={"targets": pending}), secrets(), tmp_path)
    try:
        assert isinstance(writers.tasks, PendingTarget)
        assert writers.calendar._token_provider._refresh_token == "private-grant"
    finally:
        writers.close()
    notion = cfg.targets.model_copy(update={"task_provider": "notion", "notion_data_source_id": "0" * 32,
                                            "oauth_grants": {"notion": "d" * 32}})
    token = providers.notion_tokens(cfg.model_copy(update={"targets": notion}), secrets(), tmp_path, 15,
                                            None, None, 1)
    try:
        assert token._tokens.path == tmp_path / ".oauth-grants" / ("d" * 32 + ".json")
    finally:
        token.close()


def test_the_cli_google_login_requires_the_rights_and_hands_the_grant_to_the_activation(tmp_path):
    seen = []

    def receiver(builder):
        builder("http://127.0.0.1:1234/oauth/callback", "state", "challenge")
        return "synthetic-code", "http://127.0.0.1:1234/oauth/callback", "verifier"

    def answer(scope):
        return httpx.MockTransport(lambda request: httpx.Response(200, json={"refresh_token": "private-refresh",
                                                                             "scope": scope}))

    with pytest.raises(OAuthTokenError):
        login(secrets(), tmp_path, receiver=receiver, transport=answer("openid"), scopes="openid tasks",
              activate=seen.append)
    login(secrets(), tmp_path, receiver=receiver, transport=answer("openid tasks"), scopes="openid tasks",
          activate=seen.append)
    assert seen == ["private-refresh"] and not (tmp_path / ".env").exists()


@pytest.mark.parametrize("result,code,text", [(oauth_cli.CliActivationResult("active", True), 0, "Zugang aktiviert"),
    (oauth_cli.CliActivationResult("needs_target", False), 0, "bitte Ziel"),
    (oauth_cli.CliActivationResult("installing", True), 1, "noch nicht bestätigt")])
def test_the_cli_reports_only_an_acknowledged_activation_as_success(tmp_path, monkeypatch, capsys, result, code,
                                                                   text):
    monkeypatch.setattr(sys, "argv", ["mailhelp", "--google-auth"])
    cfg = settings(tmp_path)
    cfg.targets = cfg.targets.model_copy(update={"calendar_provider": "google", "google_calendar": "primary"})
    monkeypatch.setattr(cli, "load_all", lambda *args, **kwargs: (cfg, secrets(), TOPICS, [], prompt_config(),
                                                                   "f" * 64))
    monkeypatch.setattr(cli, "submit_oauth", lambda *args, **kwargs: result)
    monkeypatch.setattr("mailhelp.runtime.google_login.login",
                        lambda credentials, directory, number, *, scopes, activate: activate("private"))
    assert cli.main() == code
    output = capsys.readouterr().out
    assert text in output and "private" not in output
    assert ("Keine Mailhelp-Instanz" in output) is (not result.running and code == 0)


def test_a_microsoft_cli_login_without_a_saved_grant_is_not_activated(tmp_path, monkeypatch, capsys):
    cfg = settings(tmp_path)
    keys = secrets().model_copy(update={"microsoft_client_id": secrets().google_oauth_client_id})

    class Tokens:
        def device_login(self, show):
            show("Code: SYNTHETIC")

        def close(self):
            pass

    monkeypatch.setattr(providers, "microsoft_tokens", lambda *args, **kwargs: Tokens())
    monkeypatch.setattr(cli, "submit_oauth", lambda *args, **kwargs: pytest.fail("activated without a grant"))
    assert cli._microsoft_login(cfg, keys, tmp_path) == 1
    assert "dauerhaft gespeicherten Zugang" in capsys.readouterr().err


def test_a_running_instance_that_does_not_answer_in_time_is_reported_as_unconfirmed(tmp_path, monkeypatch):
    cfg = settings(tmp_path)
    signed = oauth_cli.order(tmp_path, cfg, "google", 1, "e" * 32)

    def busy(directory, store):
        raise oauth_cli.AlreadyRunning("running")

    sleeps = []
    monkeypatch.setattr(oauth_cli.time, "sleep", sleeps.append)
    clock = iter([0.0, 0.0, 0.2, 5.0])
    monkeypatch.setattr(oauth_cli.time, "monotonic", lambda: next(clock))
    monkeypatch.setattr(oauth_cli, "JsonStore", lambda directory: (_ for _ in ()).throw(oauth_cli.AlreadyRunning("x")))
    result = oauth_cli.submit(tmp_path, cfg, signed, runtime_factory=busy, wait_seconds=1)
    assert result == oauth_cli.CliActivationResult("installing", True) and sleeps == [0.1, 0.1]


def test_first_run_choices_and_notion_selection_use_the_activation(initial, monkeypatch):
    from mailhelp.web import notion_site

    h = initial
    h.advance()
    runtime = h.oauth.activation
    api = ProviderApi()
    runtime.transport = h.oauth.transport = api.transport
    page = request(h, "GET", "/auth/google/start?profile=1").body.decode()
    assert "sofort verwendet" in page
    chosen = []
    monkeypatch.setattr(runtime, "save_choice", lambda *args: chosen.append(args[2]) or NS(id="a" * 32))
    monkeypatch.setattr(runtime, "google_choices", lambda profile, tasks: [("calendar-a", "A")])
    choice = request(h, "GET", "/auth/google/kalender?profile=1").body.decode()
    form = {**fields(choice, "/auth/google/kalender"), "calendar": "calendar-a"}
    assert request(h, "POST", "/auth/google/kalender", form).status == 303
    assert chosen == [{"google_calendar": "calendar-a"}]
    # Notion: a selection needs a signed-in Notion access; the hosted token comes from the central service.
    state = h.setup.state()
    from tests.fakes.hosted_google import settings as hosted_settings

    state.config["targets"]["notion_connection"] = "f" * 32
    state.config["hosted_auth"] = hosted_settings().model_dump()
    h.setup._save(state)
    tokens = []
    runtime.hub = lambda: NS(post=lambda path, data: tokens.append((path, data)) or {"access_token": "hosted"})
    monkeypatch.setattr(notion_site, "data_sources", lambda token, transport: [("0" * 32, "Aufgaben")])
    page = request(h, "GET", "/notion/datenquelle?profile=1")
    assert page.status == 200 and tokens == [("/intern/token", {"connection": "f" * 32, "purpose": "notion"})]
    notion_form = fields(page.body.decode(), "/notion/datenquelle")
    assert request(h, "POST", "/notion/datenquelle", {**notion_form, "source": "0" * 32}).status == 303
    monkeypatch.setattr(runtime, "save_choice", lambda *args: None)
    assert request(h, "POST", "/notion/datenquelle", {**notion_form, "source": "0" * 32}).status == 409


def test_the_running_app_hands_target_choices_to_the_activation(configured, monkeypatch):
    from mailhelp.app.browser_accounts import attach_accounts

    c = configured
    c.app.services = NS()
    attach_accounts(c.app, c.web.site, c.tmp_path)
    operation = NS(id="a" * 32)
    monkeypatch.setattr(c.app.oauth_activation, "save_choice", lambda *args: operation)
    monkeypatch.setattr(c.app.oauth_activation, "google_choices", lambda profile, tasks: [("calendar-a", "A")])
    page = c.web.browser.request("GET", "/auth/google/kalender?profile=1").body.decode()
    form = {**fields(page, "/auth/google/kalender"), "calendar": "calendar-a"}
    assert c.web.browser.request("POST", "/auth/google/kalender", form).status == 303
    assert c.web.site.setup_page.runtime.setup.state().patch == {}  # no draft: the activation owns the choice


def test_the_main_loop_wait_repeats_until_its_deadline(initial):
    h = initial
    runtime = h.oauth.activation
    from threading import Event

    runtime.app = NS(stop_event=Event())
    runtime.wait(0.6)
    assert not runtime.wake.is_set()


def test_a_returned_callback_cannot_be_taken_over_by_an_expired_session(initial):
    h = initial
    h.advance()
    h.oauth.transport = h.oauth.activation.transport = ProviderApi().transport
    job = h.oauth.start("google", h.actor, 1, "a" * 32, h.oauth.revision(1, "google"))
    receipt = h.oauth.defer_callback(job.id, "google", "private-code")
    token = h.auth._new_session("second device")
    other = "web:" + h.auth.authenticate(token).id
    h.oauth.authorize = lambda actor: actor != other
    with pytest.raises(PermissionError, match="Sitzung"):
        h.oauth.finish_callback(job.id, other, "google", receipt)
    assert h.oauth.activation.engine.operation(job.id).actor == h.actor
    assert Path(h.directory / ".oauth-callbacks" / (job.id + ".json")).exists()


def test_the_main_loop_waits_through_the_activation_runtime():
    from mailhelp.app import run_loop
    from mailhelp.support.worker_watch import WorkerWatch

    waited = []
    app = NS(logger=NS(event=lambda *args, **kwargs: None), oauth_activation=NS(wait=waited.append),
             workers=WorkerWatch())
    run_loop._idle(app, 3)
    assert waited == [3]


def test_a_mailbox_with_open_folder_choice_gets_a_reader_that_never_fetches(tmp_path):
    from contextlib import ExitStack

    from mailhelp.app.composition import _build_imap
    from mailhelp.config import ImapCredentials, MailboxSettings
    from mailhelp.mailbox.pending_reader import PendingMailboxReader

    cfg = settings(tmp_path)
    box = MailboxSettings(id=1, host="imap.gmail.com", port=993, folders=["INBOX"], auth_method="gmail",
                          oauth_connection="a" * 32, oauth_username="user@example.test", oauth_pending=True)
    keys = secrets().model_copy(update={"imap": {1: ImapCredentials(username="user@example.test", password="")}})
    with ExitStack() as stack:
        reader = _build_imap(box, cfg, keys, lambda name: None, NS(), False, stack)
    assert isinstance(reader, PendingMailboxReader)


def test_the_cli_keeps_waiting_while_the_running_instance_has_not_finished(tmp_path, monkeypatch):
    from mailhelp.runtime.oauth_activation import ActivationJournal, ActivationOperation

    cfg = settings(tmp_path)
    signed = oauth_cli.order(tmp_path, cfg, "google", 1, "f" * 32)
    state = oauth_cli.state_directory(tmp_path, cfg)
    state.mkdir(parents=True, exist_ok=True)
    journal = ActivationJournal(operations={signed.id: ActivationOperation(
        id=signed.id, actor="cli:" + signed.id, provider="google", target="profile:1", key=signed.id,
        revision=signed.revision, version=signed.version, status="installing")})
    (state / "oauth-activations.json").write_text(journal.model_dump_json(), encoding="utf-8")
    monkeypatch.setattr(oauth_cli, "JsonStore", lambda directory: (_ for _ in ()).throw(oauth_cli.AlreadyRunning("x")))
    monkeypatch.setattr(oauth_cli.time, "sleep", lambda seconds: None)
    clock = iter([0.0, 0.0, 5.0])
    monkeypatch.setattr(oauth_cli.time, "monotonic", lambda: next(clock))
    result = oauth_cli.submit(tmp_path, cfg, signed, runtime_factory=lambda *args: None, wait_seconds=1)
    assert result == oauth_cli.CliActivationResult("installing", True)
