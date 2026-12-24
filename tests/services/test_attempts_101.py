from datetime import UTC, datetime

from mailhelp.mailbox.imap import FetchedMail
from mailhelp.persistence.archive import HistoryEvent, HistorySnapshot, append_event
from mailhelp.persistence.storage import JsonStore
from mailhelp.processing.analysis import Analyzer
from mailhelp.processing.orchestrator import Orchestrator
from mailhelp.web.attempts import timeline
from tests.fakes.prefilter import TOPICS, raw
from tests.fakes.shared_core import prompt_config
from tests.fakes.shared_services import FakeCompleter, Notify


def test_reused_attempt_is_identified_after_restart(tmp_path):
    client = FakeCompleter([dict(decision="irrelevant", topic_ids=[], reason="News")])
    message = raw("user@example.test").replace(b"Message-ID:", b"X-Test:")
    with JsonStore(tmp_path) as store:
        worker = Orchestrator(Analyzer(client, prompt_config()), store, Notify(), 1, TOPICS, 10000)
        first, second = [worker.process(FetchedMail("INBOX", 1, uid, message)).state["id"] for uid in (1, 2)]
        append_event(store, second, HistoryEvent(id="b"*32, kind="decision", version=1, status="irrelevant",
                                                 source="web", at=datetime.now(UTC)))
    with JsonStore(tmp_path) as store:
        assert "FakeCompleter" in timeline(store.peek_model("history-" + first, HistorySnapshot))
        page = timeline(store.peek_model("history-" + second, HistorySnapshot))
        assert "Wiederverwendet" in page and "decision" in page and "user@example.test" not in page
        assert "Keine" in timeline(HistorySnapshot(removed=True))


def test_trace_never_copies_payload_or_images():
    from types import SimpleNamespace

    from mailhelp.persistence.archive import Attempt
    from mailhelp.processing import analysis_reuse
    attempt = Attempt(analysis_round=1, reason="fetch")
    token = analysis_reuse._attempt.set(attempt)
    try:
        analysis_reuse.track(SimpleNamespace(step="summary", payload={"mail": "secret", "other": "secret"},
                                             images=[b"secret"]), "test")
        assert attempt.pending == ["summary · test · mail, images"]
    finally:
        analysis_reuse._attempt.reset(token)
