"""November workload with a metered synthetic provider. Run with pytest -s for timings."""
from datetime import UTC, datetime
from decimal import Decimal
from time import perf_counter

from mailhelp.domain.relevance import HeaderPrefilter
from mailhelp.mailbox.imap import FetchedMail
from mailhelp.persistence.storage import JsonStore
from mailhelp.processing.analysis import Analyzer
from mailhelp.processing.orchestrator import Orchestrator
from mailhelp.usage.valuations import UsageMeter
from tests.fakes.prefilter import TOPICS, raw, rules
from tests.fakes.shared_core import prompt_config
from tests.fakes.shared_services import Notify


def test_two_month_passes_then_restart(tmp_path):
    now = datetime(2026, 11, 1, tzinfo=UTC)
    meter = UsageMeter(tmp_path / "usage", lambda: now)
    meter.valuations.add(Decimal(1), Decimal(0), "test", now)

    class Provider:
        calls = 0

        def complete(self, *args, stage, **kwargs):
            self.calls += 1
            call = f"synthetic-{self.calls}"
            meter.begin(call, stage)
            meter.settle(call, 0.001)
            return call, {
                "relevance": dict(decision="relevant", topic_ids=["schule"], reason="Schule"),
                "summary": dict(sentences=["Schulinfo."], deadlines=[]),
                "action_router": dict(action_state="none", task_count=0, event_count=0, reason="Info"),
            }[stage]

    provider = Provider()

    def worker():
        return Orchestrator(Analyzer(provider, prompt_config()), store, Notify(), 1, TOPICS, 10000)

    def fetch(day, offset):
        bulk = b"List-Id: News <news.test>\nList-Unsubscribe: <mailto:off@example.test>\nPrecedence: bulk\n"
        message = raw("news@example.test", f"Tag {day}", extra=bulk if day % 3 == 0 else b"", uid=day)
        return FetchedMail("INBOX", 1, day + offset, message.replace(b"Message-ID:", b"X-Test:"))

    with JsonStore(tmp_path / "state") as store:
        rules(store, headers=HeaderPrefilter(newsletter="on"))
        service = worker()
        original = {}
        for offset in (0, 30):
            started = perf_counter()
            before = provider.calls
            hits = 0
            for day in range(1, 31):
                now = now.replace(day=day)
                state = service.process(fetch(day, offset)).state
                assert state["steps"]["completion"] == "completed"
                assert (state["prefilter_rule"] == "header-newsletter") == (day % 3 == 0)
                if offset:
                    assert original[day] == state["llm_call_ids"]
                    hits += len(original[day])
                original[day] = state["llm_call_ids"]
            print("calls, hits, seconds", provider.calls - before, hits, round(perf_counter() - started, 3))
            assert hits == (60 if offset else 0)
            assert provider.calls == 60
        # Simulate interruption after the first half of a replay, before checkpointing.
        for day in range(1, 16):
            assert service.process(fetch(day, 30)).state["llm_call_ids"] == original[day]
    with JsonStore(tmp_path / "state") as store:
        service = worker()
        for day in range(1, 31):
            assert service.process(fetch(day, 30)).state["llm_call_ids"] == original[day]
        assert provider.calls == 60
        ledger = UsageMeter(tmp_path / "usage", lambda: now).ledger
        assert sum(item.points for item in ledger.attempts()) == Decimal(60)
