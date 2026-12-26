"""On-demand archive. Every source is resolved again, including on deep links."""
from __future__ import annotations

import re
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, Any, TypedDict
from urllib.parse import parse_qs, quote

import yaml

from .. import state_names
from ..config import TopicsConfig, read_yaml
from ..domain.mail import MailState
from ..domain.prepared import PreparedAttachment
from ..i18n import msg, tr
from ..persistence.storage import CorruptState
from ..review.documents import STATE, Decisions
from ..review.documents import identity as file_identity
from ..review.view_models import MailView
from .auth import WebSession
from .document_terms import terms
from .forms import field, post_form, select
from .http import Request, Response
from .pages import e, layout

if TYPE_CHECKING:
    from .site import MailhelpSite

DEFAULTS = Path(__file__).parents[1] / "defaults"
PATH = "/dokumente"
STATUS = {"skipped_oversized": msg("Übersprungen (zu groß)"), "error": msg("Fehler beim Lesen"),
          "encrypted": msg("Verschlüsselt / Passwortgeschützt"),
          "unsupported_format": msg("Nicht unterstütztes Format")}


def categories(directory: Path) -> dict[str, list[str]]:
    try:
        raw = read_yaml(directory / "topics.yaml")
        if "document_categories" not in raw:
            raw["document_categories"] = read_yaml(DEFAULTS / "topics.yaml")["document_categories"]
        return TopicsConfig.model_validate(raw).document_categories
    except (OSError, ValueError, yaml.YAMLError):
        return {}


@dataclass(frozen=True)
class Source:
    mail: MailView
    index: int
    file: PreparedAttachment
    received: str

    @property
    def key(self) -> str:
        return f"{self.mail.mail_id}-{self.index}"

    @property
    def meta(self) -> str:
        return " · ".join((self.file.content_type, self.mail.subject, self.mail.sender,
                           self.mail.mailbox, self.mail.received or self.received))

    @property
    def identity(self) -> str:
        return file_identity(self.key, self.file, self.mail.originals.get(self.index))

    @property
    def reference(self) -> str:
        matches = re.findall(r"(?im)^(?:Referenz|Vertragsnummer|Aktenzeichen|Formularnummer) *: *([\w./-]+) *$",
                             self.file.usable_text)
        return matches[0].casefold() if len(set(matches)) == 1 else ""

    @property
    def version(self) -> int:
        values = re.findall(r"(?im)^(?:Version|Fassung) *:? *(\d{1,8}) *$", self.file.usable_text)
        return int(values[0]) if len(set(values)) == 1 else 0

    def classify(self, rules: dict[str, list[str]], state: Decisions) -> tuple[str, str]:
        if self.identity in state.categories:
            return state.categories[self.identity], tr("Manuell bestätigt")
        found = {}
        for name, phrases in rules.items():
            for phrase in phrases:
                match = re.search(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", self.file.usable_text, re.I)
                if match and phrase.strip():
                    found[name] = match.group()
                    break
        return next(iter(found.items())) if len(found) == 1 else ("", "")

    def matches(self, query: str) -> bool:
        words = " ".join((self.file.filename, self.meta, self.received, self.file.usable_text)).casefold()
        return all(term in words for term in query.casefold().split())

    def render(self, opened: bool, target: str) -> str:
        base = f"/mail/{self.mail.mail_id}"
        body = (f'<h2>{e(self.file.filename)}</h2><p>{e(self.meta)}</p>'
                f'<a class="button" href="{base}">{e(tr("Zur Quellmail"))}</a>')
        if not self.file.usable_text:
            body += f'<p>{e(tr(STATUS.get(self.file.extraction_status, msg("Kein Text gefunden"))))}</p>'
        if not opened:
            href = f"{PATH}?id={self.key}&amp;target={quote(target)}"
            return body + f'<a class="button" href="{href}">{e(tr("Dokument öffnen"))}</a>'
        if self.index in self.mail.originals:
            body += (f'<a class="button" download href="{base}/original/{self.index}">'
                     f'{e(tr("Original herunterladen"))}</a>')
        if self.file.preview is not None:
            body += (f'<div class="image-preview"><img src="{base}/anhang/{self.file.preview.index}" '
                     f'alt="{e(self.file.filename)}"></div>')
        return body + f'<p class="mail-text">{e(self.file.usable_text)}</p>'


def pair(left: Source, right: Source) -> str:
    return ":".join(sorted((left.identity, right.identity)))


def family(source: Source, sources: list[Source]) -> dict[str, Source]:
    """A reference suggests a comparison. It is never enough to change a link."""
    ref = source.reference
    return {s.identity: s for s in sources if s.identity == source.identity or (ref and s.reference == ref)}


def snapshot(source: Source, sources: list[Source]) -> str:
    return sha256("".join(sorted(family(source, sources))).encode()).hexdigest()


class Binding(TypedDict):
    source: str
    identity: str
    revision: str
    snapshot: str


def compare(source: Source, sources: list[Source], state: Decisions, csrf: str, hidden: Binding) -> str:
    resolved = all(state.relations.get(pair(source, item)) is False or item.identity == source.identity
                   for item in family(source, sources).values())
    reviewed = state.reviewed.get(source.identity) == hidden["snapshot"]
    valid = reviewed and state.current.get(source.identity) == source.identity
    body = terms(source.file.usable_text, resolved or valid)
    if state.current.get(source.identity) == source.identity:
        body += f'<strong>{e(tr("Gültige Fassung"))}</strong>'
    body += post_form(PATH, csrf, "", tr("Als gültig markieren"), operation="current", **hidden)
    for other in sources:
        if other.identity == source.identity and other.key != source.key:
            label = tr("Weitere Quelle")
            body += f'<p><a class="button" href="{PATH}?id={other.key}">{e(label)} · {e(other.meta)}</a></p>'

    for identity, other in family(source, sources).items():
        if identity == source.identity:
            continue
        relation = state.relations.get(pair(source, other))
        label = {True: tr("Bestätigte Fassung"), False: tr("Getrennte Fassung"), None: tr("Mögliche Fassung")}[relation]
        body += (f'<details><summary>{e(label)} · {e(other.meta)}</summary>'
                 f'<a class="button" href="{PATH}?id={other.key}">{e(other.file.filename)}</a>'
                 f'<p class="mail-text">{e(other.file.usable_text)}</p>')
        if relation is not True:
            body += post_form(PATH, csrf, "", tr("Zusammengehörigkeit bestätigen"),
                              operation="join", other=identity, **hidden)
        if relation is not False:
            body += post_form(PATH, csrf, "", tr("Fassungen trennen"), operation="split", other=identity, **hidden)
        body += "</details>"
    return body


class Documents:
    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        site.app.route("GET", PATH, site.signed_in(self.page))
        site.app.route("POST", PATH, site.signed_in(self.action))
        config = site.archive.configuration
        self.directory = config.directory if config else DEFAULTS

    def action(self, request: Request, session: WebSession, form: dict[str, str]) -> Response:
        store = self.site.views.store
        key = form.get("key", "")
        with store.locked():
            state = store.load_model(STATE, Decisions, Decisions())
            sources = self.sources()
            source = next((s for s in sources if s.key == form.get("source")), None)
            if (source is None or source.identity != form.get("identity") or not self.site.auth.active(session.id)
                    or not re.fullmatch("[a-f0-9]{32}", key)):
                return Response.text(409, tr("Bitte Dokument erneut öffnen."))
            redirect = Response.redirect(f"{PATH}?id={source.key}")
            if key in state.handled:
                return redirect
            if (form.get("revision") != str(state.revision)
                    or form.get("snapshot") != snapshot(source, sources)
                    or not self.apply(state, source, sources, form)):
                return Response.text(409, tr("Bitte Dokument erneut öffnen."))
            state.revision += 1
            state.handled = [*state.handled, key][-100:]
            store.save(STATE, state.model_dump(mode="json"))
            return redirect

    def apply(self, state: Decisions, source: Source, sources: list[Source], form: dict[str, str]) -> bool:
        category = form.get("category")
        if form.get("operation") == "category" and category in ["", *categories(self.directory)]:
            state.categories[source.identity] = str(category)
            return True
        operation = form.get("operation")
        if operation in ("link", "unlink"):
            target = form.get("target", "")
            if target not in self.targets():
                return False
            address = target.rsplit(":", 1)[0]
            linked = state.links.setdefault(address, [])
            if operation == "link":
                replace = form.get("replace", "")
                if replace:
                    if replace not in linked:
                        return False
                    linked.remove(replace)
                state.links[address] = sorted(set(linked) | {source.identity})
            else:
                state.links[address] = [item for item in linked if item != source.identity]
            return True
        related = family(source, sources)
        if operation == "current":
            state.reviewed[source.identity] = snapshot(source, sources)
            for identity, item in related.items():
                if identity == source.identity or state.relations.get(pair(source, item)) is not False:
                    state.current[identity] = source.identity
            return True
        other = related.get(form.get("other", ""))
        if operation in ("join", "split") and other and other.identity != source.identity:
            for member in related:
                state.reviewed.pop(member, None)
            state.relations[pair(source, other)] = operation == "join"
            for identity in (source.identity, other.identity):
                if state.current.get(identity) != identity:
                    state.current.pop(identity, None)
            return True
        return False

    def rules(self) -> dict[str, list[str]]:
        return categories(self.directory)

    def permitted(self) -> dict[str, dict[str, Any]]:
        accounts = self.site.privacy.accounts() or self.site.archive.queries.mailboxes
        return {item["id"]: item for item in self.site.archive.queries.items()
                if not accounts or item["account"] in accounts}

    def withdrawn(self, mail_id: str) -> bool:
        """Whether the source of a stored mail is no longer configured.

        Decided by the mail itself: a damaged analysis is missing in the list, but its page explains the damage.
        """
        accounts = self.site.privacy.accounts() or self.site.archive.queries.mailboxes
        try:
            state = self.site.views.store.peek_model(state_names.mail(mail_id), MailState)
        except CorruptState:
            return False  # nothing readable is left to protect; the page names the damage
        return bool(accounts) and state is not None and state.imap.account_id not in accounts

    def targets(self) -> dict[str, str]:
        known = self.permitted()
        return {f"/vorschlag/{p.source_mail_id}/{p.id}:{p.version}": p.title
                for p in self.site.global_search.proposals() if p.source_mail_id in known}

    def panel(self, mail_id: str, proposal_id: str, version: int) -> str:
        address = f"/vorschlag/{mail_id}/{proposal_id}"
        target = f"{address}:{version}"
        state = self.site.views.store.peek_model(STATE, Decisions, Decisions())
        linked = state.links.get(address, [])
        body = f'<a class="button" href="{PATH}?target={e(target)}">{e(tr("Dokument auswählen"))}</a>'
        if linked and mail_id in self.permitted():
            sources = self.sources()
            for source in {s.identity: s for s in sources if s.identity in linked}.values():
                body += f'<p><a class="button" href="{PATH}?id={source.key}">{e(source.file.filename)}</a></p>'
                for other in family(source, sources).values():
                    if (other.version > source.version and state.relations.get(pair(source, other)) is not False):
                        body += (f'<a class="button" href="{PATH}?id={other.key}&amp;target={e(target)}'
                                 f'&amp;replace={source.identity}">{e(tr("Neuere Fassung verfügbar"))}</a>')
        return f'<section class="card"><h2>{e(tr("Verknüpfte Dokumente"))}</h2>{body}</section>'

    def links(self, source: Source, state: Decisions, csrf: str, hidden: Binding,
              target: str, replace: str) -> str:
        body = ""
        choices = []
        for key, title in self.targets().items():
            address = key.rsplit(":", 1)[0]
            if source.identity in state.links.get(address, []):
                body += f'<a class="button" href="{e(address)}">{e(title)}</a>'
                body += post_form(PATH, csrf, "", tr("Verknüpfung entfernen"), operation="unlink", target=key, **hidden)
            elif not target or target == key:
                choices.append((key, title))
        if choices:
            body += post_form(PATH, csrf, select("target", tr("Aufgabe oder Termin"), target, choices),
                              tr("Fassung verknüpfen"), operation="link", replace=replace, **hidden)
        return body

    def sources(self) -> list[Source]:
        result: list[Source] = []
        for item in self.permitted().values():
            mail = self.site.views.mail(item["id"])
            if mail is not None and mail.text is not None:
                result.extend(Source(mail, index, file, item["received"] or "")
                              for index, file in enumerate(mail.extracted_attachments))
        return result

    def page(self, request: Request, session: WebSession) -> Response:
        params = dict(parse_qs(request.query, keep_blank_values=True, max_num_fields=12))
        query, chosen = params.get("q", [""])[0][:200], params.get("id", [""])[0]
        state = self.site.views.store.load_model(STATE, Decisions, Decisions())
        rules = categories(self.directory)
        options = [("", tr("Ohne Zuordnung")), *((name, name) for name in rules)]
        target = params.get("target", [""])[0]
        replace = params.get("replace", [""])[0]
        selected = params.get("category", ["*"])[0]
        title = tr("Dokumentenarchiv")
        body = (f'<h1>{e(title)}</h1><form class="stack" method="get" action="{PATH}">'
                + field("target", "", target, hidden=True)
                + field("q", tr("Datei, Inhalt, Datum oder Mail"), query)
                + select("category", tr("Dokumentkategorie"), selected, [("*", tr("Alle Kategorien")), *options])
                + f'<button class="button">{e(tr("Suche"))}</button></form>')
        sources = self.sources()
        hits = [s for s in sources if (not chosen or s.key == chosen) and s.matches(query)
                and selected in ("*", s.classify(rules, state)[0])]
        if not hits:
            body += f'<p>{e(tr("Keine passenden Dokumente"))}</p>'
        # One result per binary. Each copy still opens its own source from the detail page.
        for source in {s.identity: s for s in reversed(hits)}.values():
            category, proof = source.classify(rules, state)
            body += '<section class="card">' + source.render(bool(chosen), target)
            body += f'<p>{e(category or tr("Ohne Zuordnung"))} · {e(proof)}</p>'
            if chosen:
                csrf = self.site.auth.csrf_token(session.id)
                hidden = Binding(source=source.key, identity=source.identity, revision=str(state.revision),
                                 snapshot=snapshot(source, sources))
                body += post_form(PATH, csrf, select("category", tr("Dokumentkategorie"), category, options),
                                  tr("Kategorie bestätigen"), operation="category", **hidden)
                body += self.links(source, state, csrf, hidden, target, replace)
                body += compare(source, sources, state, csrf, hidden)
            body += '</section>'
        return Response.html(404 if chosen and not hits else 200, layout(title, body, active="/suche"))
