"""Per-worker references to validated mail steps. Never cache content or authorizations."""
from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from hashlib import sha256
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel

from ..domain.mail import MailState
from ..persistence.archive import AnalysisSnapshot, Attempt
from ..persistence.storage import CorruptState, JsonStore

if TYPE_CHECKING:
    from ..mailbox.imap import FetchedMail
    from .analysis_validation import ClassifiedRun
    from .mail_pipeline import ProcessingRun
    from .orchestrator import Orchestrator

FIELDS = {"relevance": "relevance", "summary": "summary", "action_router": "action_route",
          "task_extraction": "task_extraction", "event_extraction": "event_extraction"}
Index = dict[bytes, tuple[str, str, bytes]]
_current: ContextVar[Scope | None] = ContextVar("analysis_scope", default=None)


_attempt: ContextVar[Attempt | None] = ContextVar("attempt", default=None)


def track(step: ClassifiedRun, provider: str) -> None:
    attempt = _attempt.get()
    if attempt is not None:
        kinds = sorted(set(step.payload) & {"mail", "summary", "relevance", "attachments", "instructions"})
        if step.images:
            kinds.append("images")
        attempt.pending.append(f"{step.step} · {provider} · {', '.join(kinds)}")


def digest(value: Any) -> bytes:
    return sha256(repr(value).encode("utf-8", "surrogatepass")).digest()


class Scope:
    def __init__(self, owner: Orchestrator, run: ProcessingRun, fetched: FetchedMail) -> None:
        self.index = owner.analysis_index
        self.store: JsonStore = owner.store
        self.name = run.name
        self.owner, self.state = owner, run.state
        self.raw = sha256(fetched.raw).digest()

    def key(self, step: ClassifiedRun) -> bytes:
        owner, state = self.owner, self.state
        account = state.imap.account_id
        mail = dict(step.payload["mail"])
        mail.pop("internal_id", None)
        return digest((self.raw, account, state.imap.folder, owner.chat_id, owner.mailbox_number(account),
                       owner.targets.model_dump(), owner.mailbox_settings, state.config_fingerprint,
                       owner.fingerprint_for(account), owner.blocked_senders().model_dump(), state.instructions,
                       step.step, {**step.payload, "mail": mail}, step.prompt, step.routes, step.schema,
                       owner.user_timezone, owner.mailbox_usernames))

    def lookup(self, key: bytes, field: str) -> tuple[str, Any] | None:
        ref = self.index.get(key)
        if ref is None:
            return None
        name, call, checksum = ref
        try:
            with self.store.locked():
                source = self.store.peek_model(name, MailState)
                snapshot = self.store.peek_model("analysis-" + name.removeprefix("mail-"), AnalysisSnapshot)
        except CorruptState:
            return None
        if (snapshot is None or snapshot.removed or source is None or source.mail is None or source.analysis_round != 1
                or call not in source.llm_call_ids):
            return None
        result = getattr(source, field)
        if not isinstance(result, BaseModel) or digest(result.model_dump()) != checksum:
            return None
        return call, result


@contextmanager
def scope(owner: Orchestrator, run: ProcessingRun, fetched: FetchedMail) -> Iterator[None]:
    enabled = fetched.raw and not fetched.oversized_attachments and run.state.analysis_round == 1
    tracking = _attempt.set(run.attempt)
    token = _current.set(Scope(owner, run, fetched) if enabled else None)
    try:
        yield
    finally:
        _current.reset(token)
        _attempt.reset(tracking)


def reuse(step: ClassifiedRun) -> tuple[str, Any]:
    active = _current.get()
    if active is None or step.step not in FIELDS:
        return step.execute()
    key = active.key(step)
    previous = active.lookup(key, FIELDS[step.step])
    if previous is not None:
        track(step, "reuse")
        return previous
    call, result = step.execute()
    if step.repair is None:
        if len(active.index) >= 4096:
            active.index.pop(next(iter(active.index)))
        active.index[key] = active.name, call, digest(result.model_dump())
    return call, result
