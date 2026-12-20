"""Only unchanged, retained results within the same authorization scope can be reused."""
from mailhelp import state_names
from mailhelp.mailbox.imap import FetchedMail
from mailhelp.persistence.storage import CorruptState, JsonStore
from mailhelp.processing.analysis import Analyzer
from mailhelp.processing.orchestrator import Orchestrator
from tests.fakes.shared_core import prompt_config
from tests.fakes.shared_services import FakeCompleter, Notify
from tests.services.test_prefilter_pipeline import TOPICS, raw, rule, rules


def test_reuse_identity_retention_and_permissions(tmp_path, monkeypatch):
    client = FakeCompleter([dict(decision="irrelevant", topic_ids=[], reason="News")] * 15)
    message = raw("user@example.test").replace(b"Message-ID:", b"X-Test:")
    with JsonStore(tmp_path) as store:
        worker = Orchestrator(Analyzer(client, prompt_config()), store, Notify(), 1, TOPICS, 10000)

        def process(uid, content=message):
            return worker.process(FetchedMail("INBOX", 1, uid, content)).state

        first = process(1)
        assert first["relevance"]["reason"] == "News"
        assert process(2)["llm_call_ids"] == ["1"] and client.calls == 1
        name = state_names.mail(first["id"])
        store.save(name, {**first, "relevance": {**first["relevance"], "reason": "edited"}})
        third = process(3)
        assert third["llm_call_ids"] == ["2"]
        with monkeypatch.context() as patch:
            peek = store.peek_model

            def corrupt(*args):
                if args[0] == state_names.mail(third["id"]):
                    raise CorruptState("invalid")
                return peek(*args)

            patch.setattr(store, "peek_model", corrupt)
            fourth = process(4)
            assert fourth["llm_call_ids"] == ["3"]
        store.delete(state_names.mail(fourth["id"]))
        assert process(5)["llm_call_ids"] == ["4"]
        worker.chat_id = 2
        assert process(6)["llm_call_ids"] == ["5"]
        rules(store, rule("address", "other@example.test"))
        assert process(7)["llm_call_ids"] == ["6"]
        worker.analysis_index.update({str(i).encode(): ("unused", "", b"") for i in range(4096)})
        assert process(8, message + b"changed")["llm_call_ids"] == ["7"]



def test_repair_explicit_round_and_changed_attachment(tmp_path):
    answer = dict(decision="irrelevant", topic_ids=[], reason="News")
    client = FakeCompleter([{}, answer, answer, answer, answer])
    message = (b"Subject: attachment\nContent-Type: multipart/mixed; boundary=X\n\n--X\n"
               b"Content-Type: text/plain\n\nHello\n--X\nContent-Type: application/octet-stream\n"
               b"Content-Disposition: attachment; filename=a.bin\n\nabc\n--X--\n")
    with JsonStore(tmp_path) as store:
        worker = Orchestrator(Analyzer(client, prompt_config()), store, Notify(), 1, TOPICS, 10000)
        for uid, expected in enumerate([2, 3, 3, 4, 5], 1):
            fetched = FetchedMail("INBOX", 1, uid, message.replace(b"abc", b"xyz") if uid == 5 else message)
            if uid == 4:
                run = worker._begin(fetched)
                run.state.analysis_round = 2
                worker.save(run.name, run.state)
            assert worker.process(fetched).state["llm_call_ids"] == [str(expected)]
            assert client.calls == expected
