"""9.10.4 (Planung 9.10, AP 20): the first setup shows its progress and continues where it stopped.

Before 9.10.4 the setup could not be finished without a task service (the final check needed one), the step
list showed only links, and nothing told a saved but unchecked step from a checked one. Synthetic checks and
simulated providers only; nothing is written to a calendar or task list.
"""
from __future__ import annotations

import re

import pytest
import yaml

from mailhelp.config import Secrets, TargetSettings
from mailhelp.external.no_tasks import REFUSAL, NoTasks, NoTaskService
from mailhelp.external.providers import TASK_LABELS, build_writers, provider_services
from mailhelp.runtime.initial_setup import CHECKS_NAME, InitialDraft
from mailhelp.web.initial_pages import progress, step_status
from tests.fakes.factories import build_proposal
from tests.fakes.hosted_web import fields
from tests.fakes.initial_harness import InitialHarness, initial, request  # noqa: F401 - initial is a fixture
from tests.fakes.oauth_providers_90 import ProviderApi
from tests.fakes.shared_application import settings

GOOGLE = {"GOOGLE_OAUTH_CLIENT_ID": "synthetic-client", "GOOGLE_OAUTH_CLIENT_SECRET": "synthetic-client-secret",
          "GOOGLE_OAUTH_REFRESH_TOKEN": "synthetic-refresh"}
SECRETS = Secrets(imap={1: {"username": "u", "password": "p"}}, openrouter_api_key="o", google_oauth_client_id="gi", google_oauth_client_secret="gs", google_oauth_refresh_token="gr")


def configured(tmp_path, **targets):
    cfg = settings(tmp_path)
    cfg.targets = TargetSettings.model_validate({**cfg.targets.model_dump(), **targets})
    return cfg


def first_three(h):
    h.setup.save(h.actor, h.form(1, timezone="Europe/Berlin", password="synthetic-password"))
    h.setup.save(h.actor, h.form(2, **{"imap.host": "imap.example.test", "imap.drafts_folder": "Entwürfe",
                                       "IMAP_USERNAME": "user@example.test", "IMAP_PASSWORD": "synthetic-imap"}))
    h.setup.save(h.actor, h.form(3, **{"llm.provider": "openrouter", "OPENROUTER_API_KEY": "synthetic-router"}))


def without_tasks(h):
    first_three(h)
    h.setup.save(h.actor, h.form(4, **{"targets.task_provider": "none", **GOOGLE}))


def page(h, path="/einrichtung/start"):
    response = request(h, "GET", path)
    assert response.status == 200, response.status
    return response.body.decode()


def share(body):
    return int(re.search(r"(\d+) % erledigt", body).group(1))


def statuses(body):
    return re.findall(r'<li data-status="(\w+)"', body)


def check(h, step):
    response = request(h, "POST", "/einrichtung/pruefen", h.form(step))
    assert response.status == 200, response.status
    return response.body.decode()


def test_acceptance_a_user_without_a_task_service_finishes_the_setup(initial):
    h = initial
    without_tasks(h)
    assert "Aufgaben übersprungen: kein Aufgabendienst" in page(h)
    body = check(h, 4)
    assert "Der Kalender ist erreichbar. Ohne Aufgabendienst werden keine Aufgaben übernommen" in body
    done = request(h, "POST", "/einrichtung/speichern", h.form(5, confirm="yes"))
    assert done.status == 200 and "Einrichtung abgeschlossen" in done.body.decode()
    saved = yaml.safe_load((h.directory / "config.yaml").read_text(encoding="utf-8"))
    assert saved["targets"]["task_provider"] == "none"
    assert h.setup.state().status == "done"


def test_the_task_choice_offers_no_task_service(initial):
    h = initial
    first_three(h)
    body = page(h, "/einrichtung/schritt/4")
    assert '<option value="none">Kein Aufgabendienst</option>' in body
    assert '<option value="todoist" selected>todoist</option>' in body


def test_acceptance_the_progress_reaches_100_only_after_every_required_check(initial):
    h = initial
    assert share(page(h)) == 0 and statuses(page(h)) == ["open"] * 5
    without_tasks(h)
    body = page(h)
    assert statuses(body) == ["done", "unchecked", "unchecked", "unchecked", "open"]
    assert share(body) == 57  # four saved steps of seven units; no check yet
    for step, expected in ((2, 71), (3, 85)):
        check(h, step)
        assert share(page(h)) == expected
    check(h, 4)
    body = page(h)
    assert share(body) == 100 and statuses(body) == ["done", "done", "done", "done", "open"]
    # A changed step voids its check; the share drops again until it is checked with the new values.
    h.setup.save(h.actor, h.form(2, **{"imap.host": "imap.other.test"}))
    assert share(page(h)) == 85 and statuses(page(h))[1] == "unchecked"


def test_a_failed_or_unsaved_check_counts_nothing(initial):
    h = initial
    first_three(h)
    h.checks.imap = lambda settings, env: (_ for _ in ()).throw(OSError("synthetic"))
    check(h, 2)
    assert h.setup.store.load(CHECKS_NAME, {}) == {}
    h.checks = h.setup.checks = type(h.checks)()
    check(h, 4)  # a check of a step not saved yet records the values, but the step is still open
    assert step_status(h.setup.state(), 4, h.setup.passed(h.setup.state())) == "open"


def test_the_final_check_records_every_passed_step(initial):
    h = initial
    without_tasks(h)
    body = check(h, 5)
    assert "Geprüft" in body and h.setup.passed(h.setup.state()) == frozenset({2, 3, 4})


def test_a_typed_password_different_from_the_saved_one_does_not_count(initial):
    h = initial
    without_tasks(h)
    request(h, "POST", "/einrichtung/pruefen", h.form(2, IMAP_PASSWORD="another-password"))
    assert 2 not in h.setup.passed(h.setup.state())
    stored = (h.setup.store.directory / f"{CHECKS_NAME}.json").read_text(encoding="utf-8")
    assert "another-password" not in stored and "synthetic-imap" not in stored


def test_acceptance_after_a_restart_the_setup_continues_at_its_step(initial, tmp_path):
    h = initial
    first_three(h)
    check(h, 2)
    before = page(h)
    assert 'aria-current="step"><a href="/einrichtung/schritt/4">4. Kalender und Aufgaben</a>' in before
    h.close()
    restarted = InitialHarness(tmp_path)
    try:
        restarted.checks = restarted.setup.checks = type(h.checks)()
        body = page(restarted)
        assert share(body) == share(before) and statuses(body) == statuses(before)
        assert 'aria-current="step"><a href="/einrichtung/schritt/4">' in body
    finally:
        restarted.close()
        h.store.__enter__()  # the fixture closes the first harness again


def test_acceptance_an_aborted_google_sign_in_can_be_continued(initial, monkeypatch):
    h = initial
    first_three(h)
    for name, value in GOOGLE.items():
        monkeypatch.setenv(name, value)
    api = ProviderApi()
    h.oauth.transport = h.oauth.activation.transport = api.transport
    aborted = h.oauth.start("google", h.actor, 1, "a" * 32, h.oauth.revision(1, "google"))
    assert request(h, "GET", f"/auth/google/callback?state={aborted.id}&error=access_denied").status == 409
    body = page(h)  # back in the setup: the same step, nothing activated, the sign-in offered again
    assert 'aria-current="step"><a href="/einrichtung/schritt/4">' in body and 'href="/auth/google/start"' in body
    assert h.oauth.activation.settings().targets.oauth_grants == {}
    again = h.oauth.start("google", h.actor, 1, "b" * 32, h.oauth.revision(1, "google"))
    receipt = h.oauth.defer_callback(again.id, "google", "private-code")
    form = fields(page(h, f"/auth/google/callback?state={again.id}&beleg={receipt}"), "/auth/google/callback")
    assert request(h, "POST", "/auth/google/callback", form).status == 303
    assert h.oauth.activation.settings().targets.oauth_grants == {"google": again.id}
    assert 'aria-current="step"><a href="/einrichtung/schritt/4">' in page(h)


def test_a_customer_sees_neither_the_ai_step_nor_its_share(tmp_path, monkeypatch, initial):  # noqa: F811
    initial.close()
    directory = tmp_path / "kunde"
    directory.mkdir()
    (directory / "operator.yaml").write_text("schema_version: 1\ncustomer_mode: true\ninstance: kunde\n",
                                             encoding="utf-8")
    h = InitialHarness(directory)
    try:
        body = page(h)
        assert "KI-Anbieter" not in body and len(statuses(body)) == 4
        state = InitialDraft.model_validate({**h.setup.state().model_dump(), "completed_step": 4})
        assert progress(state, h.setup.steps, frozenset({2, 4})) == 100
        assert progress(state, h.setup.steps, frozenset({2})) == 80
    finally:
        h.close()
        initial.store.__enter__()


def test_the_finished_step_is_done():
    state = InitialDraft(config={}, env_revision="", status="done", completed_step=4)
    assert step_status(state, 5, frozenset()) == "done"


def test_without_a_task_service_nothing_is_written_or_checked(tmp_path):
    writer = NoTasks(2)
    writer.check_access()
    assert writer.target_profile == 2 and writer.reconcile("key") is None and not writer.supports_remove
    with pytest.raises(NoTaskService, match=REFUSAL):
        writer.prepare(build_proposal(), "key")
    writer.close()
    targets = configured(tmp_path, task_provider="none").targets
    assert targets.task_target == "" and not targets.has_tasks and configured(tmp_path).targets.has_tasks
    assert provider_services(targets) == ["Google Kalender", "Google-Anmeldung"]
    assert TASK_LABELS["none"] == "Kein Aufgabendienst"


def test_the_writers_of_a_profile_without_tasks(tmp_path):
    built = build_writers(configured(tmp_path, task_provider="none"), SECRETS, tmp_path, profile_id=3)
    try:
        assert isinstance(built.tasks, NoTasks) and built.tasks.target_profile == 3
        assert built.calendar.service == "google_calendar"
    finally:
        built.close()
