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
