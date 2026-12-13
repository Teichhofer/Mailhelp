"""Activate one profile's checked access, then install its adapters at a safe mail-cycle boundary."""
from __future__ import annotations

import hashlib
import json
import time
from collections.abc import Callable
from pathlib import Path
from threading import Event
from typing import Any

import httpx
import yaml

from ..config import Settings, read_yaml
from ..config.configuration import ConfigurationConflict, file_hash
from ..config.loader import _dotenv
from ..external.connection_logger import ActivationLogger
from ..external.hosted_oauth import cached_client
from ..external.microsoft import MicrosoftTokenProvider, TokenFile
from ..external.notion_oauth import NotionGrant, NotionTokenFile
from ..external.oauth import GoogleOAuthTokenProvider
from ..external.oauth_grants import grant_path, load_grant, save_grant
from ..external.providers import Writers, build_writers
from ..external.roles import profile_slot
from ..mailbox.mailbox_settings import target_profiles
from ..persistence.storage import atomic_replace
from ..proposals.target_profiles import ProfileWriters
from ..runtime.google_calendars import google_calendars, listed_targets
from ..runtime.oauth_activation import ActivationOperation, OAuthActivations
from ..runtime.oauth_cli import authorized_request, has_requests, import_requests
from ..runtime.oauth_targets import inspect_targets
from ..runtime.oauth_web import oauth_config
from .oauth_proposals import invalidate

PURPOSES = {"google": "calendar", "microsoft": "microsoft_targets", "notion": "notion", "gmail": "gmail",
            "microsoft_mail": "microsoft"}
FIELDS = {"google": "google_connection", "microsoft": "microsoft_connection", "notion": "notion_connection"}


class ProfileOAuthRuntime:
    target_kind = "profile"
    def __init__(self, site: Any, setup: Any, directory: Path, store: Any, app: Any = None,
                 transport: httpx.BaseTransport | None = None) -> None:
        self.site, self.setup, self.directory, self.store, self.app = site, setup, directory, store, app
        self.transport, self.wake = transport, Event()
        self.initial = not (directory / "config.yaml").exists()
        self.hub = cached_client(lambda: self.settings().hosted_auth, transport)
        self.engine = OAuthActivations(store, self, lambda event, context:
                                      site.logger.event("INFO", "oauth", event, **context))
        self.installed: set[str] = set()
        self.resources: list[Writers] = []
        self.direct: Any = None
        self.children: list[Any] = []
        self.credentials: Callable[[Settings], Any] = lambda cfg: self.site.setup_page.runtime.credentials(cfg)
        self.cli_seen: set[str] = set()

    def settings(self) -> Settings:
        raw = self.setup.state().config if self.initial else read_yaml(self.directory / "config.yaml")
        return Settings.model_validate(raw)

    def revision(self) -> str:
        if not self.initial:
            return file_hash(self.directory / "config.yaml")
        return hashlib.sha256(json.dumps(self.setup.state().config, sort_keys=True).encode()).hexdigest()

    def snapshot(self, profile: int, provider: str) -> tuple[str, int, str]:
        target = target_profiles(self.settings())[profile]
        return getattr(target, FIELDS[provider]), self.setup.state().version, self.revision()

    def authorize(self, operation: ActivationOperation) -> bool:
        if operation.actor.startswith("cli:"):
            return authorized_request(self.directory, self.store.directory, operation)
        return (operation.actor.startswith("web:") and self.site.auth.active(operation.actor.removeprefix("web:"))
                and (not operation.owner or operation.owner == self.owner(operation.actor)))

    def owner(self, actor: str) -> str:
        role = "operator" if self.site.auth.is_operator(actor.removeprefix("web:")) else "customer"
        return role + ":" + str(self.site.auth.instance or "self")

    def _client(self) -> Any:
        client = self.hub()
        if client is None:
            raise ValueError("Anmeldedienst nicht eingerichtet")
        return client

    def notion_token(self, profile: int) -> str:
        connection = target_profiles(self.settings())[profile].notion_connection
        result = self._client().post("/intern/token", {"connection": connection, "purpose": "notion"})
        return str(result["access_token"])

    def _remote_target(self, operation: ActivationOperation) -> str:
        return self._remote(operation.target)

    def _remote(self, target: str) -> str:
        if self.initial:
            return "draft:" + hashlib.sha256(str(self.directory.resolve()).encode()).hexdigest()[:32]
        return target

    def _extras(self, features: list[str], provider: str, profile: int) -> list[str]:
        """9.3.8: a profile writing to Google Tasks asks for the additional Tasks scope; never asked otherwise."""
        if provider != "google" or target_profiles(self.settings())[profile].task_provider != "google_tasks":
            return []
        if "google_tasks" not in features:
            raise ValueError("Anmeldedienst muss aktualisiert werden")
        return ["tasks"]

    def _orphan(self, client: Any, features: list[str], provider: str, profile: int, previous: str = "") -> str:
        """9.2.3: a central access that no local setting references, to be replaced by the new sign-in.

        9.3.5: the local reference itself counts only while the service still holds it as active. After
        "Verbindung trennen" the profile keeps its reference by design; naming that disconnected access as
        previous made the service refuse every new sign-in with ``connection_changed`` (kunde, 01.12.2026).

        Without it the sign-in service refuses every activation of the slot with ``connection_changed``,
        because the instance names no previous access while the service still holds an active one (found on
        the VPS on 30.11.2026 after the Google pilot). Only a single access that appears nowhere in the local
        configuration is taken over; an in-flight activation of the slot already blocks the new operation.
        The normal activation then replaces and disconnects it.
        """
        if "slot" not in features:
            return previous
        target = self._remote(f"{self.target_kind}:{profile}")
        found = client.post("/intern/slot", {"target": target, "purpose": PURPOSES[provider]})["connections"]
        if previous in found:
            return previous
        if len(found) != 1 or found[0] in json.dumps(self.settings().model_dump(mode="json")):
            return ""
        self.site.logger.event("WARNING", "oauth", "orphaned_connection_replaced", provider=provider, target=target)
        return str(found[0])

    def start(self, actor: str, provider: str, profile: int, version: int, revision: str, key: str) -> str:
        previous, current, actual = self.snapshot(profile, provider)
        if (version, revision) != (current, actual):
            raise ConfigurationConflict("Konfiguration inzwischen geändert")
        client = self._client()
        offered = client.post("/intern/providers", {})
        if 2 not in offered.get("activation_protocols", []):
            raise ValueError("Anmeldedienst muss aktualisiert werden")
        previous = self._orphan(client, offered.get("features", []), provider, profile, previous)
        extras = self._extras(offered.get("features", []), provider, profile)
        identity = hashlib.sha256((self.settings().hosted_auth.instance_id + "\n" + key).encode()).hexdigest()[:32]
        session = hashlib.sha256(("mailhelp-session:" + actor.removeprefix("web:")).encode()).hexdigest()
        operation = self.engine.begin(ActivationOperation(id=identity, actor=actor, provider=provider,
            target=f"{self.target_kind}:{profile}", key=key, revision=revision, version=version, previous=previous,
            session=session, owner=self.owner(actor)))
        if operation.status != "pending":
            page = "kalender" if provider == "google" else "ziele"
            return f"/{provider}/{page}?auftrag={identity}"
        answer = client.post("/intern/start", {"session": operation.session, "target": self._remote_target(operation),
            "purpose": PURPOSES[provider], "operation": "reauthorize" if previous else "connect", "key": key,
            "activation_protocol": 2, **({"extras": extras} if extras else {})})
        if answer["job"] != identity:
            raise ValueError("Falscher Anmeldeauftrag")
        return str(answer["url"])

    def pending(self, actor: str, provider: str, identity: str = "") -> ActivationOperation:
        candidates = [item for item in self.engine.journal().operations.values()
                      if item.owner == self.owner(actor) and item.provider == provider
                      and (not identity or item.id == identity)]
        if not candidates:
            raise ValueError("Kein passender Anmeldeauftrag")
        operation = max(candidates, key=lambda item: (item.order, item.id))
        if not self.site.auth.active(actor.removeprefix("web:")):
            raise PermissionError("Sitzung abgelaufen")
        return operation

    def complete(self, actor: str, provider: str, receipt: str) -> ActivationOperation:
        session = hashlib.sha256(("mailhelp-session:" + actor.removeprefix("web:")).encode()).hexdigest()
        result = self._client().post("/intern/redeem", {"session": session, "receipt": receipt})
        return self._adopt_reply(actor, provider, result)

    def disconnect_connection(self, connection: str) -> None:
        self._client().post("/intern/disconnect", {"connection": connection})

    def _adopt_reply(self, actor: str, provider: str, result: dict[str, Any]) -> ActivationOperation:
        operation = self.pending(actor, provider, result["job"])
        if (result["job"], result["target"], result["purpose"]) != (
                operation.id, self._remote_target(operation), PURPOSES[provider]):
            raise ValueError("Falsche Anmeldebindung")
        operation = self.engine.validated(operation.id, actor, result["connection"], result["version"])
        self.wake.set()
        return self.engine.advance(operation.id) if self.app is None else operation

    def resume(self, actor: str, provider: str, identity: str) -> ActivationOperation:
        operation = self.pending(actor, provider, identity)
        if operation.actor != actor:
            operation = self.engine._save(operation, actor=actor, error="")
        if operation.mode == "direct" and operation.status == "pending":
            job = next(item for item in self.direct.state().jobs if item.id == identity)
            if job.status != "committing" or not job.token:
                raise ValueError("Anmeldung beim Anbieter erneut starten")
            job.actor = actor
            self.direct._update(job)
            self.finish_direct(job)
            operation = self.engine.operation(identity)
        if operation.status == "pending":
            result = self._client().post("/intern/job", {"session": operation.session, "job": operation.id})
            if result["state"] == "candidate_ready":
                result = self._client().post("/intern/recover", {"session": operation.session, "job": operation.id,
                                                               "version": result["version"]})
            if (result["target"], result["purpose"]) != (self._remote_target(operation), PURPOSES[provider]):
                raise ValueError("Falsche Anmeldebindung")
            operation = self.engine.validated(operation.id, actor, result["connection"], result["version"])
        operation = self.engine._save(operation, error="", attempts=0)
        self.wake.set()
        return self.engine.advance(operation.id) if self.app is None else operation

    def _arguments(self, operation: ActivationOperation) -> dict[str, Any]:
        return {"session": operation.session, "job": operation.id, "version": operation.job_version}

    def _token(self, operation: ActivationOperation) -> str:
        if operation.mode == "direct":
            return self._direct_token(operation)
        return str(self._client().post("/intern/token", {"connection": operation.candidate,
                                                        "purpose": PURPOSES[operation.provider]})["access_token"])

    def prepare(self, operation: ActivationOperation) -> dict[str, Any]:
        number = int(operation.target.split(":")[1])
        if (self.revision(), self.setup.state().version) != (operation.revision, operation.version):
            raise ConfigurationConflict("Konfiguration inzwischen geändert")
        cfg = self.settings()
        target = target_profiles(cfg)[number]
        checked = inspect_targets(operation.provider, self._token(operation), target, self.transport,
                                  selected=operation.prepared.get("selected"),
                                  calendar_access=operation.mode == "hosted" or target.calendar_provider == "google")
        if operation.provider == "google" and operation.mode == "hosted" and target.task_provider == "google_tasks":
            # 9.3.8: before anything is saved – the new access must also carry the Tasks scope (granular consent).
            self._client().post("/intern/token", {"connection": operation.candidate, "purpose": "google_tasks"})
        patch = {**checked["patch"], FIELDS[operation.provider]:
                 operation.candidate if operation.mode == "hosted" else ""}
        if operation.mode == "direct":
            patch["oauth_grants"] = {**target.oauth_grants, operation.provider: operation.candidate}
        raw = cfg.model_dump(mode="json")
        if number == 1:
            raw["targets"].update(patch)
        else:
            raw["target_profiles"] = [{**entry, **patch} if entry["id"] == number else entry
                                      for entry in raw["target_profiles"]]
        Settings.model_validate(raw)
        answer = {"generation": operation.prepared.get("generation", 0)}
        if operation.kind == "sign_in" and operation.mode == "hosted":
            answer = self._client().post("/intern/activation/prepare", {**self._arguments(operation),
                                                                     "previous": operation.previous})
            if answer["connection"] != operation.candidate or answer["status"] != "prepared":
                raise ValueError("Falsche vorbereitete Generation")
        elif operation.kind == "selection" and self._connection(target, operation) != operation.candidate:
            raise ValueError("Zugang inzwischen geändert")
        return {**checked, "patch": patch, "config": raw, "generation": answer["generation"],
                "after": self._after_revision(raw)}

    def _after_revision(self, raw: dict[str, Any]) -> str:
        content = (yaml.safe_dump(raw, allow_unicode=True, sort_keys=False) if not self.initial
                   else json.dumps(raw, sort_keys=True))
        return hashlib.sha256(content.encode()).hexdigest()

    def persist(self, operation: ActivationOperation) -> None:
        with self.store.locked():
            if not self.authorize(operation):
                raise PermissionError("Sitzung abgelaufen")
            current = self.revision()
            if current != operation.prepared["after"]:
                if current != operation.revision or self.setup.state().version != operation.version:
                    raise ConfigurationConflict("Konfiguration inzwischen geändert")
                if self.initial:
                    state = self.setup.state()
                    state.config = operation.prepared["config"]
                    state.version += 1
                    self.setup._save(state)
                else:
                    atomic_replace(self.directory / "config.yaml", yaml.safe_dump(operation.prepared["config"],
                                                                                 allow_unicode=True, sort_keys=False))
            self._rebase(operation)
        if operation.kind == "sign_in" and operation.mode == "hosted":
            answer = self._client().post("/intern/activation/commit", self._arguments(operation))
            if (answer["connection"], answer["generation"]) != (operation.candidate, operation.prepared["generation"]):
                raise ValueError("Falsche aktive Generation")

    def _rebase(self, operation: ActivationOperation) -> None:
        if self.initial:
            return
        state = self.setup.state()
        marker = "oauth:" + operation.id
        if marker in state.operations:
            return
        if state.kind == "settings":
            number = int(operation.target.split(":")[1])
            patch = operation.prepared["patch"]
            if number == 1:
                state.patch = {**state.patch, **{"targets." + key: value for key, value in patch.items()
                                                if "targets." + key in state.patch}}
            elif "target_profiles" in state.patch:
                state.patch["target_profiles"] = [{**entry, **patch} if entry["id"] == number else entry
                                                   for entry in state.patch["target_profiles"]]
            state.base_hash = self.revision() if state.patch else ""
        state.operations[marker] = operation.id
        state.version += 1
        self.setup._save(state)

    def install(self, operation: ActivationOperation) -> bool:
        if self.revision() != operation.prepared["after"]:
            raise ValueError("Gespeicherte Generation inzwischen geändert")
        if self.app is None or operation.id in self.installed:
            return True
        cfg = self.settings()
        number = int(operation.target.split(":")[1])
        target = target_profiles(cfg)[number]
        keys = self.credentials(cfg)
        if keys is None:
            raise ValueError("Zugangsdaten fehlen")
        logger = ActivationLogger(self.app.logger)
        pair = build_writers(cfg.model_copy(update={"targets": target}), keys.for_profile(number), self.directory,
                             profile_id=number, logger=logger, transport=self.transport)
        try:
            for role, writer in (("calendar", pair.calendar), ("tasks", pair.tasks)):
                if role in operation.prepared["choices"] and role not in target.oauth_pending:
                    writer.check_access()
            self._install_pair(number, pair, cfg, operation)
        except BaseException:
            pair.close()
            raise
        self.installed.add(operation.id)
        self.resources.append(pair)
        logger.active = True
        service = {"google": "google_oauth", "microsoft": "microsoft_oauth", "notion": "notion_oauth"}[
            operation.provider]
        self.app.logger.event("INFO", service, "binding_activated", profile=number,
                              binding_generation=operation.candidate)
        services = {"google": {"calendar": "google_calendar", "tasks": "google_tasks"},
                    "microsoft": {"calendar": "outlook_calendar", "tasks": "microsoft_todo"},
                    "notion": {"tasks": "notion"}}[operation.provider]
        for role in operation.prepared["choices"]:
            self.app.logger.event("INFO", services[role],
                "binding_selected" if role in target.oauth_pending else "binding_activated",
                profile=number, binding_generation=operation.candidate)
        if number == 1 and len(target_profiles(cfg)) == 1 and not any(
                box.auth_method != "password" for box in cfg.imap.configured_mailboxes()):
            self.app.logger.event("INFO", service, "token_credentials_accepted")
        return True

    def _install_pair(self, number: int, pair: Writers, cfg: Settings, operation: ActivationOperation) -> None:
        app = self.app
        with app.dialog.lock, self.store.locked():
            if not self.authorize(operation):
                raise PermissionError("Sitzung vor Laufzeitübernahme abgelaufen")
            slots = {profile_slot(role, number): writer for role, writer in pair.slots.items()}
            app.dialog.writers.update(slots)
            app.orchestrator.precheck.writers.update(slots)
            if isinstance(app.profile_writers, ProfileWriters):
                app.profile_writers.profiles[number] = pair
            else:
                app.profile_writers = pair
            if number == 1:
                app.calendar, app.todoist = pair.calendar, pair.tasks
            raw = app.settings.model_dump(mode="json")
            if number == 1:
                raw["targets"] = cfg.targets.model_dump(mode="json")
            else:
                target = target_profiles(cfg)[number].model_dump(mode="json")
                raw["target_profiles"] = [target if item["id"] == number else item for item in raw["target_profiles"]]
            live = Settings.model_validate(raw)
            app.settings = app.mailbox.settings = app.configuration.active = live
            app.orchestrator.targets = live.targets
            app.orchestrator.mailbox_settings = live
            invalidate(self.store, live, number, set(operation.prepared["choices"]))
            self.store.touch()

    def finalize(self, operation: ActivationOperation) -> None:
        if operation.mode == "direct" and operation.previous:
            self._client().post("/intern/disconnect", {"connection": operation.previous})
        if operation.kind == "selection" or operation.mode == "direct":
            return
        answer = self._client().post("/intern/activation/finalize", {**self._arguments(operation),
                                                                  "generation": operation.prepared["generation"]})
        if answer["status"] != "active":
            raise ValueError("Aktivierung nicht bestätigt")

    def choose(self, actor: str, provider: str, profile: int, version: int, key: str,
               selected: dict[str, Any]) -> ActivationOperation:
        connection, actual, revision = self.snapshot(profile, provider)
        target = target_profiles(self.settings())[profile]
        mode = "hosted" if connection else "direct"
        connection = connection or target.oauth_grants.get(provider, "")
        if version != actual or not connection:
            raise ValueError("Verbindung inzwischen geändert")
        identity = hashlib.sha256((actor + ":selection:" + key).encode()).hexdigest()[:32]
        allowed = {"google_calendar", "google_tasks_list", "outlook_calendar", "microsoft_todo_list",
                   "notion_data_source_id", "notion_properties", "notion_open_status", "notion_done_statuses"}
        selected = {name: value for name, value in selected.items() if name in allowed}
        operation = self.engine.begin(ActivationOperation(id=identity, actor=actor, provider=provider,
            target=f"profile:{profile}", version=version, revision=revision, key=key, candidate=connection,
            kind="selection", status="validated", prepared={"selected": selected}, mode=mode,
            owner=self.owner(actor)))
        self.wake.set()
        return self.engine.advance(operation.id) if self.app is None else operation

    def save_choice(self, actor: str, profile: int, values: dict[str, Any], version: int,
                    key: str) -> ActivationOperation | None:
        providers = {"google_calendar": "google", "google_tasks_list": "google", "outlook_calendar": "microsoft",
                     "microsoft_todo_list": "microsoft", "notion_data_source_id": "notion",
                     "notion_properties": "notion"}
        provider = next((providers[name] for name in values if name in providers), "")
        if provider and provider in target_profiles(self.settings())[profile].oauth_accounts:
            return self.choose(actor, provider, profile, version, key, values)
        return None

    def google_choices(self, profile: int, tasks: bool) -> list[tuple[str, str]]:
        target = target_profiles(self.settings())[profile]
        candidate = target.google_connection or target.oauth_grants.get("google", "")
        if not candidate:
            # No new access: the lists are read with the direct sign-in's saved token and connection.
            return google_calendars(self.directory, profile, self.direct.config(profile, "google"),
                                    self.direct.transport, tasks=tasks)
        operation = ActivationOperation(id="0" * 32, actor="read-only", provider="google", target=f"profile:{profile}",
            key="read-only", revision=self.revision(), version=self.setup.state().version, candidate=candidate,
            mode="hosted" if target.google_connection else "direct")
        return listed_targets(self._token(operation), self.transport, tasks=tasks)

    def advance(self) -> None:
        self.wake.clear()
        import_requests(self)
        for operation in self.engine.journal().operations.values():
            if operation.target.startswith("profile:") and operation.status in {
                    "validated", "prepared", "committing", "installing"}:
                self.engine.advance(operation.id)
        for child in self.children:
            child.advance()

    def wait(self, seconds: float) -> None:
        deadline = time.monotonic() + seconds
        while not self.app.stop_event.is_set():
            remaining = deadline - time.monotonic()
            if remaining <= 0 or self.wake.wait(min(remaining, 0.5)) or has_requests(self):
                return

    def close(self) -> None:
        for pair in self.resources:
            pair.close()
        for child in self.children:
            child.close()

    @staticmethod
    def _connection(target: Any, operation: ActivationOperation) -> str:
        return (target.oauth_grants.get(operation.provider, "") if operation.mode == "direct"
                else getattr(target, FIELDS[operation.provider]))

    def start_direct(self, job: Any) -> None:
        previous, version, revision = self.snapshot(job.profile, job.provider)
        self.engine.begin(ActivationOperation(id=job.id, actor=job.actor, provider=job.provider,
            target=f"profile:{job.profile}", key=job.key, revision=revision, version=version, previous=previous,
            mode="direct", owner=self.owner(job.actor)))

    def finish_direct(self, job: Any) -> bool:
        operation = self.engine.operation(job.id)
        if operation.status == "pending":
            self.direct._authorized(job)
            if (self.revision(), self.setup.state().version) != (operation.revision, operation.version):
                raise ValueError("Anmeldebindung inzwischen geändert")
            path = grant_path(self.directory, job.id)
            if not path.exists():
                if job.provider == "notion":
                    NotionTokenFile(path).save(NotionGrant.model_validate_json(job.token))
                elif job.provider == "microsoft":
                    TokenFile(path).save(job.token)
                else:
                    save_grant(self.directory, job.id, {"refresh_token": job.token})
            operation = self.engine.validated(job.id, job.actor, job.id, 0)
        if self.app is None:
            operation = self.engine.advance(operation.id)
        if not operation.error:
            self.wake.set()
        return operation.status in {"active", "needs_target"}

    def _direct_token(self, operation: ActivationOperation) -> str:
        number = int(operation.target.split(":")[1])
        if self.direct is None:
            cfg = oauth_config(self.settings(), _dotenv(self.directory / ".env"), number, operation.provider)
        else:
            cfg = self.direct.config(number, operation.provider)
        path = grant_path(self.directory, operation.candidate)
        if operation.provider == "notion":
            grant = NotionTokenFile(path).load()
            if grant is None:
                raise ValueError("Vorbereiteter Zugang fehlt")
            return grant.access_token
        if operation.provider == "google":
            token: Any = GoogleOAuthTokenProvider(cfg.client_id, cfg.client_secret,
                load_grant(self.directory, operation.candidate)["refresh_token"], transport=self.transport)
        else:
            token = MicrosoftTokenProvider(cfg.client_id, cfg.client_secret, "", cfg.tenant,
                                           TokenFile(path), transport=self.transport)
            token.scope += " User.Read"
        try:
            return str(token.access_token())
        finally:
            token.close()
