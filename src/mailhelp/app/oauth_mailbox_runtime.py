"""Checked mailbox OAuth uses the same journal and keeps fetch policies and disabled mailboxes intact."""
from __future__ import annotations

import hashlib
from typing import Any

from ..config import MAILBOX_FIELDS, ImapCredentials, MailboxSettings, Settings
from ..config.configuration import ConfigurationConflict
from ..mailbox.imap import mailbox_account_id
from ..mailbox.provider_presets import providers
from ..runtime.oauth_activation import ActivationOperation
from .oauth_profile_runtime import ProfileOAuthRuntime


class MailboxOAuthRuntime(ProfileOAuthRuntime):
    target_kind = "mailbox"

    def __init__(self, parent: ProfileOAuthRuntime, context: Any) -> None:
        super().__init__(parent.site, parent.setup, parent.directory, parent.store, parent.app, parent.transport)
        self.hub, self.context, self.wake = parent.hub, context, parent.wake
        if self.app is not None:
            self.app.mailbox_runtime.authorize_mailbox = self.authorize_runtime

    def authorize_runtime(self, mailbox: MailboxSettings) -> bool:
        return all(self.authorize(operation) for operation in self.engine.journal().operations.values()
                   if operation.target == f"mailbox:{mailbox.id}" and operation.candidate == mailbox.oauth_connection
                   and operation.status in {"committing", "installing"})

    def snapshot(self, profile: int, provider: str) -> tuple[str, int, str]:
        mailbox, version, _revision = self.context.read(profile)
        return mailbox.oauth_connection, version, self.revision()

    def _remote(self, target: str) -> str:
        """A mailbox is bound to itself, also in the first setup; 9.3.7: the slot query uses the same target."""
        return target

    def complete_mailbox(self, actor: str, receipt: str) -> ActivationOperation:
        reference = hashlib.sha256(("mailhelp-session:" + actor.removeprefix("web:")).encode()).hexdigest()
        result = self._client().post("/intern/redeem", {"session": reference, "receipt": receipt})
        operation = self.engine.operation(result["job"])
        return self._adopt_reply(actor, operation.provider, result)

    def start_mailbox(self, actor: str, provider: str, number: int, version: int, revision: str, key: str,
                      username: str, options: dict[str, Any]) -> str:
        if not username or len(username) > 254 or any(ord(char) < 32 for char in username):
            raise ValueError("Postfachname fehlt")
        url = self.start(actor, provider, number, version, revision, key)
        operation = self.pending(actor, provider)
        if operation.status == "pending":
            if operation.prepared and operation.prepared != {"username": username, "options": options}:
                raise ValueError("Anmeldeeinstellungen inzwischen geändert")
            self.engine._save(operation, prepared={"username": username, "options": options})
        return "/postfach/oauth/ordner?auftrag=" + operation.id if url.startswith("/") else url

    def prepare(self, operation: ActivationOperation) -> dict[str, Any]:
        if (self.revision(), self.setup.state().version) != (operation.revision, operation.version):
            raise ConfigurationConflict("Postfachkonfiguration inzwischen geändert")
        cfg = self.settings()
        number = int(operation.target.split(":")[1])
        mailbox, _version, _revision = self.context.read(number)
        before = mailbox.model_dump(mode="json")
        purpose = "gmail" if operation.provider == "gmail" else "microsoft"
        preset = providers()["gmail" if purpose == "gmail" else "outlook"]
        values = {**mailbox.model_dump(mode="json"), "host": preset.host, "port": 993, "connection_mode": "ssl",
                  "auth_method": purpose, "oauth_connection": operation.candidate,
                  "oauth_username": operation.prepared["username"]}
        if cfg.imap.mailbox(number) is None:
            values.update(operation.prepared["options"])
            values["enabled"] = bool(operation.prepared["options"].get("enabled", False))
            if not values.get("historical_start"):
                raise ValueError("Abrufbeginn für ein neues Postfach ausdrücklich wählen")
        selected = operation.prepared.get("selected", {})
        if selected:
            values.update(folders=[selected["inbox"]], primary_folder=selected["inbox"],
                          drafts_folder=selected["drafts"])
        mailbox = MailboxSettings.model_validate(values)
        folders = self.context.probe(mailbox, mailbox.oauth_username)
        names = {name for name, _role in folders}
        if selected and not {selected["inbox"], selected["drafts"]} <= names:
            raise ValueError("Ordner nicht verfügbar")
        pending = not {*mailbox.folders, mailbox.drafts_folder} <= names
        mailbox = mailbox.model_copy(update={"oauth_pending": pending})
        raw = cfg.model_dump(mode="json")
        raw["imap"] = self._imap(cfg, mailbox)
        Settings.model_validate(raw)
        generation = operation.prepared.get("generation", 0)
        if operation.kind == "sign_in":
            answer = self._client().post("/intern/activation/prepare", {**self._arguments(operation),
                                                                     "previous": operation.previous})
            if answer["connection"] != operation.candidate:
                raise ValueError("Falscher Postfachzugang")
            generation = answer["generation"]
        patch = {key: value for key, value in mailbox.model_dump(mode="json").items() if before[key] != value}
        return {"config": raw, "after": self._after_revision(raw), "mailbox": mailbox.model_dump(mode="json"),
                "patch": patch,
                "username": mailbox.oauth_username, "generation": generation, "choices": folders,
                "needs_target": pending}

    @staticmethod
    def _imap(cfg: Settings, mailbox: MailboxSettings) -> dict[str, Any]:
        if cfg.imap.legacy_format and mailbox.id == 1:
            values = mailbox.model_dump(mode="json")
            return {**cfg.imap.model_dump(mode="json"), **{name: values[name] for name in MAILBOX_FIELDS}}
        entries = [mailbox.model_dump(mode="json") if item.id == mailbox.id else item.model_dump(mode="json")
                   for item in cfg.imap.configured_mailboxes()]
        if cfg.imap.mailbox(mailbox.id) is None:
            entries.append(mailbox.model_dump(mode="json"))
        return {"batch_size": cfg.imap.batch_size, "global_newest_first": cfg.imap.global_newest_first,
                "mailboxes": entries}

    def _rebase(self, operation: ActivationOperation) -> None:
        if self.initial:
            return
        state = self.setup.state()
        marker = "oauth:" + operation.id
        if marker in state.operations:
            return
        mailbox = operation.prepared["mailbox"]
        if state.kind == "settings":
            if "imap.mailboxes" in state.patch:
                state.patch["imap.mailboxes"] = [{**item, **operation.prepared["patch"]}
                                                 if item["id"] == mailbox["id"] else item
                                                 for item in state.patch["imap.mailboxes"]]
                if not any(item["id"] == mailbox["id"] for item in state.patch["imap.mailboxes"]):
                    state.patch["imap.mailboxes"].append(mailbox)
            elif mailbox["id"] == 1:
                for field in operation.prepared["patch"]:
                    if "imap." + field in state.patch:
                        state.patch["imap." + field] = mailbox[field]
            state.base_hash = self.revision() if state.patch else ""
        state.operations[marker] = operation.id
        state.version += 1
        self.setup._save(state)

    def install(self, operation: ActivationOperation) -> bool:
        if self.revision() != operation.prepared["after"]:
            raise ValueError("Gespeicherte Postfachgeneration geändert")
        if self.app is None:
            return True
        mailbox = MailboxSettings.model_validate(operation.prepared["mailbox"])
        live = self.app.settings.model_copy(update={"imap": self.app.settings.imap.model_validate(
            self._imap(self.app.settings, mailbox))})
        keys = self.site.setup_page.runtime.credentials(live)
        if keys is None:
            raise ValueError("Postfachzugang fehlt")
        # Credentials exist only for enabled mailboxes; an OAuth mailbox is identified by its checked username.
        credentials = ImapCredentials(username=mailbox.oauth_username, password="")
        if not mailbox.enabled:
            with self.app.dialog.lock, self.store.locked():
                if not self.authorize(operation):
                    raise PermissionError("Sitzung vor Postfachübernahme abgelaufen")
                retired = [source for source in self.app.sources if source.mailbox.id == mailbox.id]
                self.app.sources[:] = [source for source in self.app.sources if source not in retired]
                self.app.settings = self.app.mailbox.settings = live
                self.app.configuration.active = self.app.configuration.active.model_copy(update={"imap": live.imap})
                self.app.mailbox_runtime.secrets.imap[mailbox.id] = credentials
                for source in retired:
                    source.reader.close()
            self._proof(operation, mailbox, credentials)
            return True
        self.app.mailbox_runtime.request(live, keys)
        self.app.mailbox_runtime.apply_pending()
        actual = self.app.settings.imap.mailbox(mailbox.id)
        installed = actual == mailbox and self.app.mailbox_runtime.secrets.imap_credentials(mailbox.id).username == (
            mailbox.oauth_username)
        if installed:
            self._proof(operation, mailbox, credentials)
        return installed

    def _proof(self, operation: ActivationOperation, mailbox: MailboxSettings, credentials: ImapCredentials) -> None:
        context = {"binding_generation": operation.candidate, "mailbox": mailbox.id,
                   "account_id": mailbox_account_id(mailbox, credentials)}
        self.app.logger.event("INFO", "google_oauth" if operation.provider == "gmail" else "microsoft_oauth",
                              "binding_activated", **context)
        self.app.logger.event("INFO", "imap", "binding_selected" if mailbox.oauth_pending else "binding_activated",
                              **context)

    def choose_folders(self, actor: str, identity: str, version: int, key: str, inbox: str, drafts: str) -> Any:
        original = self.engine.operation(identity)
        original = self.pending(actor, original.provider, identity)
        if original.status != "needs_target" or self.setup.state().version != version:
            raise ValueError("Postfachauswahl inzwischen geändert")
        current = self.settings().imap.mailbox(int(original.target.split(":")[1]))
        if current is None or current.oauth_connection != original.candidate:
            raise ValueError("Postfachzugang inzwischen geändert")
        new_id = hashlib.sha256((actor + ":folders:" + key).encode()).hexdigest()[:32]
        operation = self.engine.begin(ActivationOperation(id=new_id, actor=actor, owner=self.owner(actor),
            provider=original.provider, target=original.target, key=key, revision=self.revision(), version=version,
            kind="selection", status="validated", candidate=original.candidate, prepared={
                "selected": {"inbox": inbox, "drafts": drafts}, "username": current.oauth_username, "options": {}}))
        self.wake.set()
        return self.engine.advance(operation.id) if self.app is None else operation

    def advance(self) -> None:
        for operation in self.engine.journal().operations.values():
            if operation.target.startswith("mailbox:") and operation.status in {
                    "validated", "prepared", "committing", "installing"}:
                self.engine.advance(operation.id)
