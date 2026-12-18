"""9.9 joint acceptance: a Google outage beside 25 OpenRouter errors and one size error.

After signing in to Google again only the Google notices disappear; the failed mails keep their notice and
no other job is restarted. Synthetic mails, a simulated analyzer and simulated sign-in events only; nothing
goes to an AI provider, to Telegram or to a calendar or task list.
"""
from __future__ import annotations

import json
import re
from datetime import UTC, datetime, timedelta
from threading import Thread

import pytest

from mailhelp import state_names
from mailhelp.domain.mail import MailState
from mailhelp.mailbox.imap import FetchedMail
from mailhelp.processing.analysis_validation import LlmProviderResponseInvalid
from mailhelp.processing.orchestrator import Orchestrator, ProcessingOutcome
from mailhelp.processing.recovery import RecoveryService, load_outcomes
from mailhelp.support.connection_health import ConnectionHealthRecorder, load_recoveries
from tests.fakes.log_fakes import RecordingLogger
from tests.fakes.shared_services import AnalyzerStub, Notify
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.fakes.shared_web_v12 import configure

pytestmark = pytest.mark.e2e

T0 = datetime(2026, 12, 18, 10, 0, tzinfo=UTC)
GOOGLE = {"service": "google_oauth", "profile": 1}
LIMIT = 4000


class OpenRouterDown(AnalyzerStub):
    """Every relevance call ends like an OpenRouter answer without usable content."""

    def __init__(self):
        super().__init__("relevant")
        self.calls = 0

    def relevance(self, mail, topics):
        self.calls += 1
        raise LlmProviderResponseInvalid("relevance", "synthetic 503")


def raw(uid: int, body: str = "Samstag 15 Uhr.") -> bytes:
    return (f"Message-ID: <termin-{uid}@verein.example.test>\nFrom: verein@example.test\nSubject: Termin {uid}\n\n"
            f"{body}").encode()


def banners(web) -> set[str]:
    page = web.browser.request("GET", "/status").body.decode()
    return set(re.findall(r'data-banner="([^"]+)"', page))


def mails(directory) -> dict[str, bytes]:
    return {path.name: path.read_bytes() for path in sorted(directory.glob("mail-*.json"))}


def notices(web) -> str:
    return json.loads(web.browser.request("GET", "/api/stand?seite=hinweise", accept="application/json").body)[
        "notices"]


def test_after_signing_in_again_only_the_google_notices_disappear_and_no_other_job_restarts(web, tmp_path):
    configure(web, tmp_path)
    clock = [T0]
    metrics = web.site.archive.metrics
    metrics.health = ConnectionHealthRecorder(web.store, lambda: clock[0])
    metrics.observe("binding_activated", {**GOOGLE, "binding_generation": "g1"})
    analyzer = OpenRouterDown()
    existing = mails(tmp_path)  # the mails of the synthetic web fixture
    notify = Notify()
    worker = Orchestrator(analyzer, web.store, notify, 1, [], LIMIT)
    fetched = [FetchedMail("INBOX", 7, uid, raw(uid)) for uid in range(1, 26)]
    fetched.append(FetchedMail("INBOX", 7, 26, raw(26, "x" * (LIMIT * 2))))

    def outage():
        for _ in range(25):  # every refresh is refused while the mails fail
            metrics.observe("token_refresh_denied", {**GOOGLE, "binding_generation": "g1"})

    google = Thread(target=outage)
    google.start()
    results = [worker.process(mail) for mail in fetched]
    google.join(10)
    assert [result.outcome for result in results].count(ProcessingOutcome.FAILED) == 26
    errors = [(result["error"]["code"], result["error"]["stage"]) for result in results]
    assert errors.count(("provider_response_invalid", "relevance")) == 25
    assert errors.count(("mime_limit_exceeded", "preparation")) == 1
    assert analyzer.calls == 25  # the oversized mail never reached the AI
    web.site.refresh_overview(force=True)
    before, shown = banners(web), notices(web)
    google_notices = {item for item in before if item.startswith("connection:google_oauth")}
    assert google_notices and "failed-mails:26" in before
    stored, sent = mails(tmp_path), len(notify.messages)
    assert len(stored) == len(existing) + 26

    clock[0] += timedelta(minutes=5)
    metrics.observe("binding_activated", {**GOOGLE, "binding_generation": "g2"})  # signed in again
    assert [item.service for item in load_recoveries(web.store).pending] == ["google_oauth"]
    assert RecoveryService(web.store, RecordingLogger(), lambda: clock[0]).run() == 0
    web.site.refresh_overview(force=True)
    after = banners(web)

    assert after == before - google_notices and "failed-mails:26" in after  # only the Google notices disappear
    assert notices(web) != shown  # every open page reloads at its next state request
    assert mails(tmp_path) == stored  # no mail was queued, restarted or changed
    assert analyzer.calls == 25 and len(notify.messages) == sent  # no AI call and no message after the sign-in
    states = [web.store.load_model(name, MailState) for name in (item.removesuffix(".json") for item in stored)
              if state_names.is_mail_state(name)]
    known = sum(1 for item in existing if state_names.is_mail_state(item.removesuffix(".json")))
    assert len(states) == known + 26 and not any(state.retry_requested for state in states)
    (outcome,) = load_outcomes(web.store).items
    assert (outcome.service, outcome.queued, outcome.review) == ("google_oauth", [], {})
