"""One-use, session-bound personal exports. No credentials, raw stores or persistent download files."""
from __future__ import annotations

import hashlib
import io
import json
import secrets
import time
from threading import RLock
from typing import TYPE_CHECKING, Any
from zipfile import ZIP_DEFLATED, ZipFile

import yaml

from .. import state_names
from ..config import IrrelevantTopicsConfig, TopicsConfig, read_yaml
from ..domain.mail import MailState
from ..domain.proposal import Proposal
from ..helpdocs.chat import KEEP, ChatState, chat_name
from ..i18n import Locale, tr
from ..mailbox import sent_messages
from ..notifications import follow_ups
from ..persistence.archive import HistorySnapshot
from ..persistence.storage import CorruptState
from ..processing.attachments import AttachmentCache
from ..processing.instructions import Instructions
from ..review import cases, context, documents, learning_log, projects, sent_release
from . import personal_view, transfers
from .auth import WebSession
from .forms import post_form
from .http import Request, Response
from .pages import e

if TYPE_CHECKING:
    from .site import MailhelpSite

PATH = "/datenschutz/export"
CATEGORIES = ("mails", "documents", "originals", "proposals", "decisions", "cases", "projects", "follow_ups",
              "context", "rules", "settings", "searches", "transfers", "drafts", "sent", "learning", "analysis",
              "instructions", "help_chat", "topics")
PROPOSAL = {"id", "version", "kind", "classification", "source_mail_id", "title", "description", "evidence",
            "start", "end", "due", "location", "created_at", "status", "resolution", "reject_reason", "open_questions"}
SETTINGS = {"language", "timezone", "personal_info", "smart_reply", "auto_draft", "follow_ups", "daily_briefing",
            "briefings", "event_defaults"}


def encode(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True).encode()


class Package:
    def __init__(self, site: MailhelpSite, session: WebSession) -> None:
        self.site, self.store, self.session = site, site.views.store, session
        self.accounts = site.privacy.accounts() or site.archive.queries.mailboxes
        self.allowed = site.documents.permitted()
        self.rows: dict[str, list[Any]] = {key: [] for key in CATEGORIES}
        self.missing: dict[str, str] = {}
        self.files: dict[str, bytes] = {}
        self.boxes: dict[str, list[str]] = {account: [] for account in self.accounts}
        self.targets: set[str] = set()

    def proposals(self) -> None:
        for name in self.store.names(state_names.PROPOSAL_PREFIX):
            if state_names.is_proposal_snapshot(name):
                continue
            proposal = self.store.peek_model(name, Proposal)
            if proposal is None or proposal.source_mail_id not in self.allowed:
                continue
            if any(ref.mail_id not in self.allowed for ref in proposal.sources):
                self.missing["proposals"] = tr("Nicht verfügbar")
                continue
            shown = sent_release.visible(proposal, self.site.views.sent_available)
            self.rows["proposals"].append(shown.model_dump(mode="json", include=PROPOSAL))
            self.targets.add(f"/vorschlag/{proposal.source_mail_id}/{proposal.id}")

    def mail(self, mid: str, account: str) -> None:
        state = self.store.peek_model(state_names.mail(mid), MailState)
        if state is None or state.imap.account_id != account or state.id != mid:
            raise ValueError(mid)
        self.boxes.setdefault(account, []).append(mid)
        content = state.prepared
        item = state.model_dump(mode="json", include={"id", "display_headers", "created_at", "updated_at", "user_note"})
        item.update(account=account, text=content.text if content else None)
        self.rows["mails"].append(item)
        history = self.store.peek_model("history-" + mid, HistorySnapshot, HistorySnapshot())
        self.rows["decisions"].extend({"mail_id": mid, **event.model_dump(mode="json", exclude={"actor"})}
                                      for event in history.events)
        analysis = state.model_dump(mode="json", include={"summary", "relevance", "action_route"}, exclude_none=True)
        if analysis:
            self.rows["analysis"].append({"mail_id": mid, **analysis})
        draft = self.store.peek(state_names.draft(mid), {})
        if content and content.text is not None and isinstance(draft.get("text"), str):
            self.rows["drafts"].append({"mail_id": mid, "text": draft["text"]})

    def attachments(self) -> None:
        cache = AttachmentCache(self.store)
        decisions = self.store.peek_model(documents.STATE, documents.Decisions, documents.Decisions())
        sources = self.site.documents.sources()
        live = {s.identity for s in sources}
        for source in sources:
            mid, index, identity = source.mail.mail_id, source.index, source.identity
            if mid not in self.allowed:
                raise ValueError(mid)
            file = source.file
            self.rows["documents"].append({
                "mail_id": mid, "index": index, "identity": identity, "filename": file.filename,
                "content_type": file.content_type, "text": file.usable_text, "status": file.extraction_status,
                "category": decisions.categories.get(identity), "current": decisions.current.get(identity) == identity,
                "links": [k for k, v in decisions.links.items() if k in self.targets and identity in v],
                "relations": {k: v for k, v in decisions.relations.items()
                              if identity in k.split(":") and set(k.split(":")) <= live}})
            found = cache.original(mid, index)
            if found is None:
                self.missing["originals/" + source.key] = tr("Original nicht verfügbar")
                continue
            name = f"originals/{mid}/{index}.bin"
            self.files[name] = found[1]
            self.rows["originals"].append({"path": name, "filename": found[0].filename, "identity": identity})

    def organisation(self) -> None:
        own = {key: case for key, case in cases.load(self.store).cases.items()
               if case.members and all(m.mail_id in self.allowed for m in case.members)}
        self.rows["cases"] = [c.model_dump(mode="json") for c in own.values()]
        groups = {key: p for key, p in projects.load(self.store).projects.items()
                  if p.case_ids and set(p.case_ids) <= own.keys()}
        self.rows["projects"] = [p.model_dump(mode="json", exclude={"rejected"}) for p in groups.values()]
        self.rows["context"] = [entry.model_dump(mode="json") for entry in context.load(self.store).entries.values()
                                if not entry.project_id or entry.project_id in groups]
        follow = follow_ups.load(self.store)
        for key in sorted(set(follow.stages) | set(follow.done) | {"mail:" + mid for mid in follow.mails}):
            mid = key.split(":")[1]
            if mid in self.allowed:
                self.rows["follow_ups"].append({"key": key, "stages": follow.stages.get(key),
                    "done": str(follow.done.get(key, "")),
                    "mail": follow.mails[mid].model_dump(mode="json") if mid in follow.mails else None})
        fields = {"id", "recorded_at", "mail_id", "proposal_id", "kind", "source", "version", "answer",
                  "decision", "reject_reason"}
        self.rows["learning"] = [{k: v for k, v in row.items() if k in fields}
                                 for row in learning_log.records(self.store) if row.get("mail_id") in self.allowed]

    def preferences(self) -> None:
        owner = personal_view.profile(self.site.auth, self.session)
        view = personal_view.read(self.store, owner)
        self.rows["settings"].append(view.model_dump(mode="json", include={"theme", "navigation", "cards", "simple"}))
        self.rows["searches"] = [s.model_dump(mode="json", include=set(type(s).model_fields)) for s in view.searches
                                 if not s.account or s.account in self.accounts]
        boxes = {number for number, label in self.accounts.values()}
        for number in sorted(boxes | {0}):
            instructions = Instructions(self.store).load(number)
            if instructions.versions:
                self.rows["instructions"].append(instructions.model_dump(mode="json", exclude={"keys"}))
        for locale in Locale:
            chat = self.store.peek_model(chat_name(self.session.id, locale), ChatState)
            if chat and chat.updated_at >= self.site.clock() - KEEP:
                self.rows["help_chat"].extend({"locale": locale.value, "question": t.question, "answer": t.answer}
                                              for t in chat.turns)
        config = self.site.archive.configuration
        if config is None:
            self.missing["rules"] = self.missing["configuration"] = tr("Nicht verfügbar")
            return
        self.rows["settings"].append(config.active.model_dump(mode="json", include=SETTINGS))
        self.rows["settings"].append({"document_categories": self.site.documents.rules()})
        for name, cls in (("topics.yaml", TopicsConfig), ("irrelevant_topics.yaml", IrrelevantTopicsConfig)):
            data = cls.model_validate(read_yaml(config.directory / name))
            self.rows["topics"].extend({"file": name, **topic.model_dump(mode="json")} for topic in data.topics
                                       if not topic.mailboxes or set(topic.mailboxes) <= boxes)
        rules = config.blocked_senders()
        self.rows["rules"].append(rules.model_dump(mode="json", include={"headers", "addresses", "domains"}))
        self.rows["rules"].extend(r.model_dump(mode="json") for r in rules.rules if not r.mailbox or r.mailbox in boxes)
        self.rows["rules"].extend({"mailbox": k, **v.model_dump(mode="json")} for k, v in rules.mailboxes.items()
                                  if k in {str(n) for n in boxes})
        for archive in sent_messages.readable(self.store, config.active):
            if archive.account_id in self.accounts:
                self.rows["sent"].extend({"account": archive.account_id,
                                          **m.model_dump(mode="json", exclude={"digest"})}
                                         for m in archive.messages.values())

    def build(self) -> bytes:
        for mid, item in self.allowed.items():
            self.mail(mid, item["account"])
        if self.site.archive.queries.damaged:
            self.missing["mails"] = tr("Nicht verfügbar")
        self.proposals()
        self.attachments()
        self.organisation()
        self.preferences()
        self.rows["transfers"], missing = transfers.evidence(self.site, set(self.allowed))
        if missing:
            self.missing["transfers"] = tr("Nicht verfügbar")
        counts = {key: len(rows) for key, rows in self.rows.items()}
        for key, rows in self.rows.items():
            self.files[key + ".json"] = encode(rows)
        summary = [tr("Persönliche Daten exportieren"), tr("Fehlende Teile stehen im Verzeichnis manifest.json.")]
        summary.extend(f"{key}: {count}" for key, count in counts.items())
        self.files["README.txt"] = "\n".join(summary).encode()
        inventory = {account: {"mail_ids": ids, "number": self.accounts.get(account, (1, ""))[0],
                               "label": self.accounts.get(account, (1, ""))[1]}
                     for account, ids in self.boxes.items()}
        manifest = {"schema_version": 1, "counts": counts, "mailboxes": inventory, "missing": self.missing,
                    "empty": [k for k, n in counts.items() if not n],
                    "sha256": {k: hashlib.sha256(v).hexdigest() for k, v in self.files.items()}}
        self.files["manifest.json"] = encode(manifest)
        with io.BytesIO() as data:
            with ZipFile(data, "w", ZIP_DEFLATED) as archive:
                for path, content in self.files.items():
                    archive.writestr(path, content)
            return data.getvalue()


class Exports:
    """Only tickets live across requests. Build and consume an archive in one authenticated POST."""

    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        self.lock = RLock()
        self.tickets: dict[str, tuple[str, float, object]] = {}
        site.app.route("POST", PATH, site.signed_in(self.action))

    def scope(self) -> object:
        store = self.site.views.store
        accounts = self.site.privacy.accounts() or self.site.archive.queries.mailboxes
        prefixes = ("mail-", "proposal-", "sent-", "draft-", "ai-instructions-")
        state = (dict(accounts), self.site.views.sent_scope(), store.settings_revision,
                {k: v for k, v in store.scan().items() if k.startswith(prefixes)
                 or k in {documents.STATE, context.STATE, cases.STATE, projects.STATE, follow_ups.STATE,
                          personal_view.STATE}})
        return hashlib.sha256(encode(state)).digest()

    def form(self, session: WebSession) -> str:
        ticket = secrets.token_hex(24)
        now = time.monotonic()
        scope = self.scope()
        with self.lock:
            self.tickets = {k: v for k, v in list(self.tickets.items())[-127:] if v[1] > now}
            self.tickets[ticket] = (session.id, now + 300, scope)
        csrf = self.site.auth.csrf_token(session.id)
        return (f'<section class="card"><h2>{e(tr("Persönliche Daten exportieren"))}</h2>'
                f'<p>{e(tr("Der Export ist fünf Minuten gültig. Die ZIP-Datei enthält private Daten."))}</p>'
                + post_form(PATH, csrf, "", tr("Export herunterladen"), ticket=ticket, operation="download")
                + post_form(PATH, csrf, "", tr("Export abbrechen"), ticket=ticket, operation="cancel") + "</section>")

    def valid(self, key: str, session: WebSession) -> bool:
        with self.lock:
            ticket = self.tickets.get(key)
        return (ticket is not None and ticket[0] == session.id and ticket[1] > time.monotonic()
                and self.site.auth.active(session.id) and ticket[2] == self.scope())

    def action(self, request: Request, session: WebSession, form: dict[str, str]) -> Response:
        key = form.get("ticket", "")
        stale = Response.text(409, tr("Export abgelaufen oder Bestand geändert. Bitte erneut anfordern."))
        if not self.valid(key, session):
            return stale
        if form.get("operation") == "cancel":
            with self.lock:
                self.tickets.pop(key, None)
            return Response.redirect("/datenschutz")
        if form.get("operation") != "download":
            return stale
        try:
            data = Package(self.site, session).build()
            with self.lock:
                if not self.valid(key, session):
                    return stale
                del self.tickets[key]
        except (OSError, yaml.YAMLError, CorruptState, ValueError, TypeError, IndexError, KeyError, AttributeError):
            return Response.text(409, tr("Export konnte nicht sicher erstellt werden."))
        return Response(200, data, "application/zip", headers={
            "Content-Disposition": 'attachment; filename="mailhelp.zip"',
            "Content-Security-Policy": "default-src 'none'; sandbox", "X-Content-Type-Options": "nosniff"})
