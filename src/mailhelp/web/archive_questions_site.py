"""9.11.5 (Planung 9.11, AP 33): questions about the own mail archive, separate from the product help.

``/archivfragen`` answers a question from the allowed mailboxes and time window only: the events recognised in
mails (with their latest move or cancellation) and matching mails, each with a link to its mail, its date and
what makes it uncertain. Without evidence the question stays open and no model is asked. If the operator
released the model template ``archive_question``, only these excerpts go to the configured model, and its
answer is shown with the evidence it cites. The page writes nothing but its own source settings: no calendar,
no task list, no proposal. Answers live in memory for the session and disappear as soon as one of their
sources is no longer allowed or the session has ended.
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from datetime import date, datetime
from typing import TYPE_CHECKING, Any
from zoneinfo import ZoneInfo

from ..domain.archive_questions import ArchiveSources
from ..formatting import format_datetime_local
from ..i18n import msg, tr
from ..i18n.formatting import day
from ..persistence import archive_sources
from ..review import archive_answers as answers
from ..review import context, meaning
from ..review.sent_release import visible
from .actions import new_key
from .auth import WebSession
from .http import Request, Response
from .pages import e, layout, notice, page_head

if TYPE_CHECKING:
    from ..processing.analysis import Analyzer
    from .site import MailhelpSite

PATH = "/archivfragen"
STEP = "archive_question"
STATES = {"valid": msg("gilt"), "moved": msg("verschoben"), "cancelled": msg("abgesagt")}
DOUBTS = {"open": msg("noch nicht entschieden"), "ambiguous": msg("nicht eindeutig erkannt")}
NOT_YET = msg("Antworten bestehen aus den gefundenen Belegen. Eine zusammenfassende KI-Antwort gibt es erst, wenn "
              "der Betreiber die Promptvorlage dafür nach einem geprüften Modelllauf freigegeben hat.")


class ArchiveQuestionsSite:
    def __init__(self, site: MailhelpSite) -> None:
        self.site = site
        self.cache = answers.AnswerCache()
        # 10.5.3: the concepts of the stored mails, kept only as long as their text.
        self.meaning = meaning.Index()
        # The runtime's analyzer (set by the composition); None without a configured model.
        self.analyzer: Callable[[], Analyzer | None] = lambda: None
        self.today: Callable[[ZoneInfo], date] = lambda zone: datetime.now(zone).date()
        site.app.route("GET", PATH, site.signed_in(self.page))
        site.app.route("POST", PATH + "/(?P<step>fragen|quellen)", site.signed_in(self.change))

    @property
    def zone(self) -> ZoneInfo:
        return ZoneInfo(self.site.configured_timezone)

    def model(self) -> Analyzer | None:
        analyzer = self.analyzer()
        return analyzer if analyzer is not None and STEP in analyzer.prompts.prompts else None

    def mailboxes(self) -> list[tuple[int, str]]:
        """Every configured mailbox; an instance without numbered mailboxes has mailbox 1."""
        return sorted(set(self.site.archive.queries.mailboxes.values())) or [(1, tr("Postfach"))]

    def number(self, account: str) -> int | None:
        """The mailbox of an account; a mailbox no longer configured has none and is never allowed."""
        boxes = self.site.archive.queries.mailboxes
        if not boxes:
            return 1
        return boxes[account][0] if account in boxes else None

    def allowed(self, sources: ArchiveSources) -> dict[str, dict[str, Any]]:
        """The stored mails of allowed mailboxes."""
        return {item["id"]: item for item in self.site.archive.queries.items()
                if sources.allows(self.number(item["account"]))}

    def scope(self) -> str:
        """What a stored answer is bound to: the releases of sent messages and the released context (10.5.2)."""
        return self.site.views.sent_scope() + "|" + context.scope(self.site.views.store)

    def ask(self, session_id: str, question: str) -> answers.Answer:
        sources = archive_sources.load(self.site.views.store)
        span = answers.period(question, self.today(self.zone), sources)
        mails = self.allowed(sources)
        # 10.3.3: an excerpt never quotes a sent message whose release was revoked.
        proposals = [visible(item, self.site.views.sent_available) for item in self.site.global_search.proposals()]
        found: list[answers.Evidence] = []
        # 10.5.2: an alias of released context asks once more with the name it stands for.
        variants = context.variants(question, context.index(self.site.views.store).known)
        for text in (question, *(text for _name, text in variants)):
            wanted, seen = answers.words(text), {mail for item in found for mail in item.mails}
            more = [item for item in answers.events(proposals, mails, wanted, span, self.zone)
                    if not seen & set(item.mails)]
            if not ((found or more) and answers.asks_for_events(question)):
                more += answers.mail_hits(mails, wanted, span, seen | {mail for item in more for mail in item.mails},
                                          self.zone)
            found += more
        failed = False
        if not (found and answers.asks_for_events(question)):
            try:
                found += self.by_meaning(question, mails, span, {mail for item in found for mail in item.mails})
            except Exception as exc:  # the word search stands on its own; the page says the extension failed
                failed = True
                self.site.logger.event("WARNING", "web", "archive_meaning_failed", error=type(exc).__name__)
        result = answers.Answer(question, span, answers.numbered(found),
                                context=tuple(name for name, _text in variants), meaning_failed=failed)
        model = self.model()
        if model is not None and not result.open:
            def before_call() -> None:
                if not self.site.auth.active(session_id):
                    raise PermissionError("session ended")
            result = answers.with_model(result, model, before_call)
        result = replace(result, source_digest=self.cache.digest(result, mails, self.scope()))
        self.cache.add(session_id, result)
        return result

    def by_meaning(self, question: str, mails: dict[str, dict[str, Any]], span: answers.Period, skip: set[str]
                   ) -> list[answers.Evidence]:
        """10.5.3: mails that say the same in other words – only allowed mails received in the period."""
        within = {key: item for key, item in mails.items() if item["received"] and span.start <= datetime
                  .fromisoformat(item["received"]).astimezone(self.zone).date() <= span.end}
        return [answers.Evidence(id="", mail_id=hit.mail_id, kind="mail", title=within[hit.mail_id]["subject"],
                                 when=None, received=datetime.fromisoformat(within[hit.mail_id]["received"]),
                                 excerpt=hit.statement, mails=(hit.mail_id,), by_meaning=True)
                for hit in self.meaning.search(question, within, skip)]

    def page(self, request: Request, session: WebSession, message: str = "", status: int = 200) -> Response:
        sources = archive_sources.load(self.site.views.store)
        mails = self.allowed(sources)
        self.cache.forget(self.site.auth.active)
        shown = self.cache.visible(session.id, mails.__contains__, mails, self.scope())
        hidden = (f'<input type="hidden" name="csrf" value="{e(self.site.auth.csrf_token(session.id))}">'
                  f'<input type="hidden" name="key" value="{new_key()}">')
        head = page_head(tr("Fragen zum Mailarchiv"), tr("Arbeitsbereich"),
                         tr("Fragen zu deinen eigenen Mails – beantwortet nur aus den erlaubten Postfächern und "
                            "Zeiträumen, mit Mailbelegen. Fragen zur Bedienung beantwortet die Hilfe."))
        form = (f'<section class="card"><form method="post" action="{PATH}/fragen">{hidden}'
                f'<label for="archivfrage">{e(tr("Deine Frage"))}</label>'
                f'<input id="archivfrage" type="text" name="frage" maxlength="{answers.MAX_QUESTION}" required>'
                f'<p class="meta">{e(tr("Zum Beispiel: Welche Schultermine gibt es nächsten Monat?"))}</p>'
                f'<div class="actions"><button type="submit" class="button primary">{e(tr("Fragen"))}</button>'
                "</div></form></section>")
        body = (head + (notice(message) if message else "")
                + ("" if self.model() is not None else f'<p class="meta">{e(tr(NOT_YET))}</p>')
                + form + "".join(self._answer(item) for item in shown) + self._sources(sources, hidden))
        return Response.html(status, layout(tr("Fragen zum Mailarchiv"), body, active="/suche"))

    def _when(self, value: date | datetime | None) -> str:
        if isinstance(value, datetime):
            return format_datetime_local(value, self.site.configured_timezone)
        return day(value) if value is not None else ""

    def _evidence(self, item: answers.Evidence) -> str:
        state = (tr("verschoben, vorher {p0}", p0=self._when(item.previous)) if item.state == "moved"
                 else tr(STATES[item.state]))
        what = f" · {e(self._when(item.when))} · {e(state)}" if item.kind == "event" else ""
        doubts = "".join(f' <span class="badge">{e(tr(DOUBTS[code]))}</span>' for code in item.uncertain)
        if item.by_meaning:
            doubts += f' <span class="badge">{e(tr("nach Bedeutung gefunden"))}</span>'
        source = tr("Mail vom {p0}", p0=self._when(item.received))
        return (f'<li id="beleg-{e(item.id)}"><strong>{e(item.title)}</strong>{what}{doubts}'
                f'<p class="meta"><a href="{e(item.href)}">{e(source)}</a> – {e(item.excerpt)}</p></li>')

    def _answer(self, answer: answers.Answer) -> str:
        span = tr("Zeitraum {p0} bis {p1}", p0=day(answer.span.start), p1=day(answer.span.end))
        head = f'<section class="card archive-answer"><h2>{e(answer.question)}</h2><p class="meta">{e(span)}</p>'
        if answer.context:
            also = tr("Auch gesucht nach: {names} (aus deinem Kontextwissen)", names=", ".join(answer.context))
            head += f'<p class="meta">{e(also)}</p>'
        if answer.meaning_failed:
            head += (f'<p class="meta">{e(tr("Die Suche nach Bedeutung ist gerade nicht verfügbar; gezeigt sind die "
                                              "Treffer der Wortsuche."))}</p>')
        if answer.open:
            return head + f'<p role="status">{e(tr("Keine Belege gefunden – die Frage bleibt offen."))}</p></section>'
        if answer.text:
            cited = ", ".join(f'<a href="#beleg-{e(code)}">{e(code)}</a>' for code in answer.cited)
            doubts = "".join(f"<li>{e(item)}</li>" for item in answer.uncertain)
            text = (f'<p>{e(answer.text)}</p><p class="meta">{e(tr("KI-Antwort, gestützt auf"))} {cited}. '
                    f'{e(tr("Maßgeblich sind die Belege."))}</p>'
                    + (f'<p>{e(tr("Unsicher:"))}</p><ul>{doubts}</ul>' if doubts else ""))
        else:
            text = f'<p role="status">{e(tr("{p0} Belege gefunden.", p0=len(answer.evidence)))}</p>' + (
                f'<p class="meta">{e(tr("Die KI-Antwort ist gerade nicht verfügbar."))}</p>' if answer.failed else "")
        items = "".join(self._evidence(item) for item in answer.evidence)
        return head + text + f'<h3>{e(tr("Belege"))}</h3><ul class="archive-evidence">{items}</ul></section>'

    def _sources(self, sources: ArchiveSources, hidden: str) -> str:
        boxes = "".join(
            f'<label><input type="checkbox" name="postfach-{number}" value="1"'
            + (" checked" if sources.allows(number) else "") + f"> {e(label)}</label>"
            for number, label in self.mailboxes())
        return (f'<section class="card archive-sources"><h2>{e(tr("Erlaubte Quellen"))}</h2>'
                f'<form method="post" action="{PATH}/quellen">{hidden}'
                f'<input type="hidden" name="revision" value="{sources.revision}">'
                f'<fieldset><legend>{e(tr("Postfächer"))}</legend>{boxes}</fieldset>'
                f'<label>{e(tr("Monate zurück"))} <input type="number" name="zurueck" min="1" max="60" '
                f'value="{sources.months_back}"></label>'
                f'<label>{e(tr("Monate voraus"))} <input type="number" name="voraus" min="0" max="24" '
                f'value="{sources.months_ahead}"></label>'
                f'<div class="actions"><button type="submit" class="button">{e(tr("Quellen speichern"))}</button>'
                "</div></form></section>")

    def change(self, request: Request, session: WebSession, form: dict[str, str], step: str) -> Response:
        if not self.site.auth.active(session.id):
            return self.site._forbidden()
        if step == "fragen":
            question = " ".join(form.get("frage", "").split())
            if not question or len(question) > answers.MAX_QUESTION:
                return self.page(request, session, msg("Bitte eine Frage mit höchstens 300 Zeichen eingeben."), 422)
            if not self.cache.seen(session.id, form.get("key", "")):
                self.ask(session.id, question)
            return Response.redirect(PATH)
        chosen = [number for number, _label in self.mailboxes() if form.get(f"postfach-{number}") == "1"]
        try:
            archive_sources.change(self.site.views.store, revision=int(form.get("revision", "")),
                                   key=form.get("key", ""), mailboxes=chosen,
                                   every=len(chosen) == len(self.mailboxes()),
                                   back=int(form.get("zurueck", "")), ahead=int(form.get("voraus", "")))
        except archive_sources.Stale:
            return self.page(request, session, msg("Die Quellen wurden inzwischen geändert. Bitte prüfe den Stand."),
                             409)
        except ValueError:
            return self.page(request, session, msg("Die Angaben zu den Quellen sind ungültig."), 422)
        return Response.redirect(PATH)


__all__ = ["PATH", "STEP", "ArchiveQuestionsSite"]
