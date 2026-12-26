"""Local decisions contain references only. Reconcile with all surviving copies at cleanup."""
from __future__ import annotations

from hashlib import sha256
from typing import Literal

from pydantic import BaseModel

from ..domain.mail import MailState
from ..domain.prepared import PreparedAttachment
from ..persistence.storage import JsonStore
from ..processing.attachments import AttachmentCache, OriginalFile
from ..state_names import mail_state_names

STATE = "web-documents"


class Decisions(BaseModel, extra="forbid"):
    schema_version: Literal[1] = 1
    revision: int = 0
    handled: list[str] = []
    categories: dict[str, str] = {}
    relations: dict[str, bool] = {}
    current: dict[str, str] = {}
    reviewed: dict[str, str] = {}
    links: dict[str, list[str]] = {}


def identity(key: str, file: PreparedAttachment, original: OriginalFile | None) -> str:
    return original.sha256 if original else sha256((key + ":" + file.model_dump_json()).encode()).hexdigest()


def prune_documents(store: JsonStore) -> None:
    if not store.names(STATE):
        return
    with store.locked():
        decisions = store.load_model(STATE, Decisions, Decisions())
        live: set[str] = set()
        cache = AttachmentCache(store)
        for name in mail_state_names(store):
            mail = store.load_model(name, MailState)
            content = mail.prepared if mail else None
            if mail and content and content.text is not None:
                originals = cache.originals(mail.id)
                live.update(identity(f"{mail.id}-{i}", file, originals.get(i))
                            for i, file in enumerate(content.extracted_attachments))
        before = decisions.model_dump()
        decisions.categories = {k: v for k, v in decisions.categories.items() if k in live}
        decisions.current = {k: v for k, v in decisions.current.items() if k in live and v in live}
        decisions.reviewed = {k: v for k, v in decisions.reviewed.items() if k in live}
        decisions.relations = {k: v for k, v in decisions.relations.items() if set(k.split(":")) <= live}
        decisions.links = {k: sorted(set(v) & live) for k, v in decisions.links.items() if live.intersection(v)}
        if before != decisions.model_dump():
            decisions.revision += 1
            store.save(STATE, decisions.model_dump(mode="json"))
