"""Versioned first-run drafts; config.yaml is the final atomic activation marker."""
from __future__ import annotations

import json
import os
import re
from collections.abc import Callable
from datetime import datetime
from importlib.resources import files
from pathlib import Path
from typing import Any, Literal
from zoneinfo import ZoneInfo

import yaml
from pydantic import BaseModel, ConfigDict, Field

from ..config import PromptConfig, Settings
from ..config.env_file import file_hash, set_values
from ..config.loader import _dotenv
from ..persistence.storage import JsonStore, atomic_replace
from .instance_mode import InstanceMode
from .setup_checks import SetupChecks
from .setup_messages import SetupProblem
from .web_password import WebPassword

FIELDS = {
    1: ("timezone",),
    2: ("imap.host", "imap.port", "imap.connection_mode", "imap.primary_folder", "imap.drafts_folder",
        "imap.auth_method", "imap.oauth_connection"),
    3: ("llm.provider", "llm.ollama_address"),
    4: ("targets.calendar_provider", "targets.task_provider", "targets.google_calendar", "targets.todoist_project",
        "targets.caldav_calendar_url", "targets.caldav_task_url", "targets.outlook_calendar",
        "targets.microsoft_todo_list", "targets.microsoft_tenant", "targets.google_tasks_list",
        "targets.google_connection", "targets.microsoft_connection", "targets.notion_connection",
        "web.google_redirect_uri"),
}
# 8.0 / 8.2: set only by the hosted sign-in, never typed into a form; a saved step keeps the value.
HIDDEN_FIELDS = frozenset({"targets.google_connection", "targets.microsoft_connection", "targets.notion_connection",
                           "imap.auth_method", "imap.oauth_connection"})
SECRET_FIELDS = {
    1: (), 2: ("IMAP_USERNAME", "IMAP_PASSWORD"), 3: ("OPENROUTER_API_KEY",),
    4: ("GOOGLE_OAUTH_CLIENT_ID", "GOOGLE_OAUTH_CLIENT_SECRET", "GOOGLE_OAUTH_REFRESH_TOKEN", "TODOIST_TOKEN",
        "CALDAV_USERNAME", "CALDAV_PASSWORD", "MICROSOFT_CLIENT_ID", "MICROSOFT_CLIENT_SECRET",
        "MICROSOFT_REFRESH_TOKEN", "NOTION_TOKEN"),
}


# 9.10.4 (AP 20): the steps with a read-only check; a step counts as done once saved and checked as saved.
CHECKED_STEPS = (2, 3, 4)
CHECKS_NAME = "initial-checks"


# 9.3: in customer mode the operator provides the AI access; no form, check or draft may carry these.
LLM_FIELDS = frozenset({*FIELDS[3], *SECRET_FIELDS[3], "model"})
LLM_DEFAULT = {"provider": "openrouter", "ollama_address": "localhost:11434"}


class OperatorOnly(PermissionError):
    """9.3: a customer of a customer instance asked for something only the operator provides."""


HOSTED_ENV = {"service_url": "MAILHELP_HOSTED_AUTH_URL", "instance_id": "MAILHELP_HOSTED_AUTH_INSTANCE",
              "certificate": "MAILHELP_HOSTED_AUTH_CERT", "key": "MAILHELP_HOSTED_AUTH_KEY",
              "ca": "MAILHELP_HOSTED_AUTH_CA"}


def hosted_auth_from_env(env: dict[str, str]) -> dict[str, Any] | None:
    """8.0: ``hosted_auth`` from the operator's environment, or None outside the hosted offer."""
    if not env.get(HOSTED_ENV["service_url"]):
        return None
    return {"enabled": True, **{field: env.get(name, "") for field, name in HOSTED_ENV.items()}}


def default_file(name: str) -> str:
    return files("mailhelp").joinpath("defaults", name).read_text(encoding="utf-8")


class InitialDraft(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: Literal[1] = 1
    version: int = 0
    step: int = Field(default=1, ge=1, le=5)
    completed_step: int = 0
    config: dict[str, Any]
    model: str = ""
    # Probe results of drafts saved before 6.1; checks no longer store anything here.
    result: dict[str, Any] = Field(default_factory=dict)
    operations: dict[str, str] = Field(default_factory=dict)
    env_revision: str
    status: str = "draft"


class InitialSetup:
    def __init__(self, directory: Path, store: JsonStore, authorize: Callable[[str], bool],
                 sign: Callable[[str], str], checks: SetupChecks, web: dict[str, Any],
                 mode: InstanceMode | None = None, operator: Callable[[str], bool] = lambda _actor: True) -> None:
        self.directory, self.store, self.authorize, self.sign, self.checks = directory, store, authorize, sign, checks
        self.web = web
        # 9.3: operator.yaml is read before the first setup; customers never see the AI step.
        self.customer = bool(mode and mode.customer_mode)
        self.operator = operator

    @property
    def steps(self) -> tuple[int, ...]:
        """The visible steps: four for a customer instance (no AI step), five otherwise."""
        return (1, 2, 4, 5) if self.customer else (1, 2, 3, 4, 5)

    def reachable(self, state: InitialDraft) -> int:
        """The furthest step that may be opened or saved; a customer instance skips step 3."""
        following = state.completed_step + 1
        return 4 if self.customer and following == 3 else following

    def refuse_llm(self, actor: str, step: int, form: dict[str, str], *, check: bool = False) -> None:
        """9.3: in customer mode no form sets the AI provider or key; only the operator may check step 3.

        A form with any AI field is refused as a whole, so nothing of it is taken over.
        """
        if not self.customer:
            return
        if any(name in form for name in LLM_FIELDS) or (step == 3 and not (check and self.operator(actor))):
            raise OperatorOnly("Den KI-Zugang stellt der Betreiber bereit.")

    def environment(self) -> dict[str, str]:
        return {**_dotenv(self.directory / ".env"), **os.environ}

    def state(self) -> InitialDraft:
        value = self.store.load_model("initial-setup", InitialDraft)
        if value is not None:
            if value.status == "committing" and not (self.directory / "config.yaml").exists():
                value.status = "draft"
            return self._customer_draft(self._hosted(value))
        raw = yaml.safe_load(default_file("initial-config.yaml"))
        raw["telegram"]["enabled"] = False
        raw["web"] = {**raw.get("web", {}), **self.web, "enabled": True}
        raw["data_directory"], raw["test_mode"] = "data", False
        raw["llm"] = {"provider": "openrouter", "ollama_address": "localhost:11434"}
        raw["logging"]["llm"].update(include_requests=False, include_responses=False)
        for name in raw["notifications"]["categories"]:
            raw["notifications"]["categories"][name] = []
        raw["imap"] = {"host": "imap.example.invalid", "port": 993, "connection_mode": "ssl",
                       "folders": ["INBOX"], "primary_folder": "INBOX", "drafts_folder": "Drafts",
                       "historical_start": datetime.now(ZoneInfo(raw["timezone"])).replace(
                           hour=0, minute=0, second=0, microsecond=0).isoformat()}
        raw["targets"].update(google_calendar="primary", todoist_project="inbox")
        return self._customer_draft(self._hosted(
            InitialDraft(config=raw, env_revision=file_hash(self.directory / ".env"))))

    def _hosted(self, state: InitialDraft) -> InitialDraft:
        """8.0: the operator of a hosted instance provides the central sign-in; users never edit it.

        9.3.4: this also holds for a draft started before the operator provided it (kunde, AP6).
        9.3.7: a draft that already holds one keeps it; the instance id must not change under a running sign-in.
        """
        if state.config.get("hosted_auth", {}).get("enabled"):
            return state
        hosted = hosted_auth_from_env(self.environment())
        if hosted:
            state.config["hosted_auth"] = hosted
        return state

    def _customer_draft(self, state: InitialDraft) -> InitialDraft:
        """9.3: a customer instance always uses OpenRouter with the image's models and prompts.

        A draft of before 9.3 that stopped after the mailbox continues with the targets.
        """
        if self.customer:
            state.config["llm"], state.model = dict(LLM_DEFAULT), ""
            if state.step == 3:
                state.step = 4
        return state

    def _save(self, state: InitialDraft) -> None:
        self.store.save("initial-setup", state.model_dump(mode="json"))

    def credentials_changed(self, actor: str) -> None:
        with self.store.locked():
            self._guard(actor)
            state = self.state()
            state.env_revision = file_hash(self.directory / ".env")
            state.version += 1
            self._save(state)

    def _guard(self, actor: str) -> None:
        if not self.authorize(actor):
            raise PermissionError("Sitzung abgelaufen.")

    def prompts(self, state: InitialDraft) -> PromptConfig:
        path = self.directory / "prompts.yaml"
        raw = yaml.safe_load(path.read_text(encoding="utf-8") if path.exists() else default_file("prompts.yaml"))
        if state.model:
            raw["ollama"] = {**raw.get("ollama", {}), "model": state.model}
        return PromptConfig.model_validate(raw)

    def _candidate(self, state: InitialDraft, step: int, form: dict[str, str]) -> InitialDraft:
        candidate = state.model_copy(deep=True)
        for field in FIELDS[step]:
            if field in form:
                parent, _, name = field.rpartition(".")
                target = candidate.config[parent] if parent else candidate.config
                target[name] = int(form[field]) if field == "imap.port" else form[field]
        if step == 2:
            candidate.config["imap"]["folders"] = [candidate.config["imap"]["primary_folder"]]
        if step == 3 and form.get("model"):
            candidate.model = form["model"]
        Settings.model_validate(candidate.config)
        self.prompts(candidate)
        return candidate

    def save(self, actor: str, form: dict[str, str]) -> InitialDraft:
        """Save one step. 6.1: checking is separate (InitialChecks) and never saves anything."""
        self._guard(actor)
        step, version, key = int(form["step"]), int(form["version"]), form["key"]
        if step not in FIELDS or not re.fullmatch(r"[a-f0-9]{32}", key):
            raise ValueError("Ungültiger Einrichtungsschritt.")
        self.refuse_llm(actor, step, form)
        # The trailing False keeps signatures of drafts saved before 6.1 (former probe flag) valid.
        signature = self.sign(json.dumps([actor, version, form, False], sort_keys=True))
        with self.store.locked():
            before = self.state()
            if key in before.operations:
                if before.operations[key] != signature:
                    raise ValueError("Idempotenzkonflikt.")
                return before
            if (before.version != version or before.status != "draft" or step > self.reachable(before)
                    or before.env_revision != file_hash(self.directory / ".env")):
                raise SetupProblem("conflict")
            candidate = self._candidate(before, step, form)
            secrets = {name: form[name] for name in SECRET_FIELDS[step] if form.get(name)}
        # scrypt does not hold the store lock.
        if step == 1 and (form.get("password") or not WebPassword(self.store).state().digest):
            password = form.get("password", "")
            if not 12 <= len(password) <= 1024 or any(ord(c) < 32 for c in password):
                raise SetupProblem("password.too_short")
        with self.store.locked():
            self._guard(actor)
            if self.state() != before or file_hash(self.directory / ".env") != before.env_revision:
                raise SetupProblem("conflict")
            if step == 1 and form.get("password"):
                WebPassword(self.store).set(form["password"], WebPassword(self.store).state().version)
            if secrets:
                set_values(self.directory / ".env", secrets, before.env_revision)
            candidate.env_revision = file_hash(self.directory / ".env")
            candidate.result = {}
            candidate.completed_step = max(candidate.completed_step, step)
            candidate.step = min(step + 1, 5)
            candidate = self._customer_draft(candidate)
            candidate.operations = dict([*before.operations.items(), (key, signature)][-100:])
            candidate.version += 1
            self._save(candidate)
            return candidate

    def _fingerprint(self, step: int, state: InitialDraft, env: dict[str, str]) -> str:
        """9.10.4: the checked values of one step; a signed digest, so no secret is stored."""
        values = {}
        for name in FIELDS[step]:
            parent, _, key = name.rpartition(".")
            values[name] = (state.config.get(parent, {}) if parent else state.config).get(key)
        secrets = {name: env.get(name, "") for name in SECRET_FIELDS[step]}
        return self.sign(json.dumps([step, values, state.model if step == 3 else "", secrets], sort_keys=True))

    def record_check(self, step: int, state: InitialDraft, env: dict[str, str]) -> None:
        """9.10.4: a successful check of *state* with *env*; a later change of the step's values voids it."""
        with self.store.locked():
            passed = dict(self.store.load(CHECKS_NAME, {}))
            passed[str(step)] = self._fingerprint(step, state, env)
            self.store.save(CHECKS_NAME, passed)

    def passed(self, state: InitialDraft) -> frozenset[int]:
        """9.10.4: the checked steps whose saved values and credentials are the ones that passed."""
        stored = self.store.load(CHECKS_NAME, {})
        env = self.environment()
        return frozenset(step for step in CHECKED_STEPS if step <= state.completed_step
                         and stored.get(str(step)) == self._fingerprint(step, state, env))

    def _probe(self, step: int, state: InitialDraft, env: dict[str, str]) -> dict[str, Any]:
        cfg = Settings.model_validate(state.config)
        if step == 2:
            return self.checks.imap(cfg, env)
        if step == 3:
            return self.checks.llm(cfg, env, self.prompts(state))
        return self.checks.targets(cfg, env)

    def operator_llm(self, state: InitialDraft, env: dict[str, str]) -> dict[str, Any]:
        """9.3: the operator's AI access from the environment; a problem names no key, length or prefix."""
        try:
            return self._probe(3, state, env)
        except SetupProblem as problem:
            raise SetupProblem("operator.llm_missing" if problem.code == "llm.key_missing"
                               else "operator.llm_failed") from None
        except Exception:  # noqa: BLE001 – only the operator code leaves this method
            raise SetupProblem("operator.llm_failed") from None

    def finish(self, actor: str, version: int, key: str) -> None:
        self._guard(actor)
        if not re.fullmatch(r"[a-f0-9]{32}", key):
            raise ValueError("Idempotenzschlüssel fehlt.")
        with self.store.locked():
            before = self.state()
            if before.status == "done" and before.operations.get(key) == actor:
                return
            if before.version != version or before.completed_step != 4 or before.status != "draft":
                raise SetupProblem("conflict")
            env_revision = file_hash(self.directory / ".env")
        env = self.environment()
        for step in (2, 3, 4):
            if step == 3 and self.customer:
                self.operator_llm(before, env)
            else:
                self._probe(step, before, env)
        if before.config.get("llm", {}).get("provider") == "ollama":
            result = self._probe(3, before, env)
            local = self.prompts(before).ollama
            if local is None or local.model not in result["models"]:
                raise SetupProblem("llm.ollama_model_missing")
        with self.store.locked():
            self._guard(actor)
            if self.state() != before or file_hash(self.directory / ".env") != env_revision:
                raise SetupProblem("conflict")
            if not WebPassword(self.store).state().digest:
                raise SetupProblem("password.missing")
            if (self.directory / "config.yaml").exists():
                raise ValueError("Konfiguration existiert bereits.")
            before.status = "committing"
            self._save(before)
            for name in ("topics.yaml", "irrelevant_topics.yaml", "decisions_prompts.yaml"):
                path = self.directory / name
                if not path.exists():
                    atomic_replace(path, default_file(name))
            atomic_replace(self.directory / "prompts.yaml",
                           yaml.safe_dump(self.prompts(before).model_dump(mode="json"),
                                          allow_unicode=True, sort_keys=False))
            # Credentials already exist. Publishing config last makes restart activation atomic.
            atomic_replace(self.directory / "config.yaml",
                           yaml.safe_dump(before.config, allow_unicode=True, sort_keys=False))
            before.status, before.version = "done", before.version + 1
            before.operations[key] = actor
            self._save(before)
