"""AP 60: read-only inventory and end-to-end expiry on synthetic data."""
import json
import os
import re
from datetime import datetime, timedelta
from decimal import Decimal

import pytest

from mailhelp.config import RetentionSettings
from mailhelp.config.configuration import ConfigurationService
from mailhelp.config.loader import load_all
from mailhelp.config.mail_settings import ImapSettings
from mailhelp.config.runtime_settings import MailboxRetention
from mailhelp.helpdocs.chat import ChatState, Turn, chat_name
from mailhelp.logging import JsonlLogger, NullLogger
from mailhelp.mailbox.imap import FetchedMail
from mailhelp.processing.analysis import Analyzer
from mailhelp.processing.orchestrator import Orchestrator
from mailhelp.review.learning_log import learning_path
from mailhelp.review.queries import ArchiveQuery
from mailhelp.runtime.privacy import inventory
from mailhelp.runtime.retention import RetentionService
from mailhelp.usage.valuations import UsageMeter, operator_purpose
from tests.fakes.customer_mode import session_of, signed_in
from tests.fakes.personal_page import form as view_form
from tests.fakes.prefilter import TOPICS, rule, rules
from tests.fakes.shared_core import prompt_config, shipped_configuration
from tests.fakes.shared_services import FakeCompleter, Notify
from tests.fakes.shared_web_actions import web  # noqa: F401
from tests.scenarios.web_scenario import ACCOUNT, NOW, mail_id, save_mail


def test_expiry_blocks_search_cached_chat_and_reuse(web):
    client = FakeCompleter([dict(decision="irrelevant", topic_ids=[], reason="Info")] * 2)
    worker = Orchestrator(Analyzer(client, prompt_config()), web.store, Notify(), 1, TOPICS, 10000)
    message = b"From: mail@example.test\nSubject: Newsletter\n\nZimtplanet"

    def process(uid):
        return worker.process(FetchedMail("INBOX", 1, uid, message, ACCOUNT, NOW)).state

    first = process(701)
    assert process(702)["llm_call_ids"] == ["1"]
    questions = web.site.archive_questions
    questions.today = lambda zone: NOW.date()
    session = session_of(web, web.browser)
    assert not questions.ask(session.id, "Zimtplanet").open
    query = ArchiveQuery(q="Zimtplanet")
    assert web.site.archive.queries.search(query)[1] == 2
    assert "Zimtplanet" in web.browser.request("GET", "/archivfragen").body.decode()
    boundary = datetime.fromisoformat(first["updated_at"]) + timedelta(days=2)
    RetentionService(web.store, RetentionSettings(full_mail_days=1), NullLogger(), lambda: boundary).run()
    assert web.site.archive.queries.search(query)[1] == 0
    assert "Zimtplanet" not in web.browser.request("GET", "/archivfragen").body.decode()
    assert questions.ask(session.id, "Zimtplanet").open
    assert process(703)["llm_call_ids"] == ["2"]



@pytest.fixture
def configured(web, tmp_path):
    settings = load_all(tmp_path, shipped_configuration(tmp_path))[0]
    box = settings.imap.enabled_mailboxes()[0]
    box.retention = MailboxRetention(full_mail_days=2)
    settings.imap = ImapSettings(mailboxes=[box])
    settings.retention = RetentionSettings(debug_llm_days="disabled", history_days="unlimited",
                                           decision_learning_days=1)
    web.site.archive.configuration = ConfigurationService(tmp_path, web.store, settings, lambda _: True,
                                                          lambda _: None, senders=web.store)
    web.site.clock = lambda: NOW + timedelta(days=5)
    web.site.privacy.accounts = lambda: {ACCOUNT: (1, "<Schule>")}
    web.site.privacy.last_cleanup = lambda: NOW
    save_mail(web.store, 98, "sender", "private", text="Privattext", steps={"completion": "completed"})
    mid = mail_id(98)
    web.store.save("analysis-" + mid, {"mail_id": mid})
    path = web.store.directory / "attachments" / mid
    path.mkdir(parents=True)
    (path / "1.jpg").write_bytes(b"preview")
    (path / "originals.json").write_text("{}")
    web.store.save("mail-" + mail_id(99), {**web.store.peek("mail-" + mid), "id": mail_id(99),
                                            "imap": dict(account_id="b" * 24, folder="INBOX", uid=99, uidvalidity=1)})
    learning_path(web.store.directory).parent.mkdir(exist_ok=True)
    learning_path(web.store.directory).write_text("".join(
        json.dumps({"mail_id": key, "recorded_at": NOW.isoformat()}) + "\n" for key in [mid, mail_id(999)]))
    rules(web.store, rule("address", "secret@example.test", origin="learned"))
    return settings


def test_dashboard_role_scope_periods_and_read_only(web, configured, tmp_path):
    web.auth.enter_customer_mode("test-a")
    customer = signed_in(web)
    session = session_of(web, customer)
    for sid in (session.id, "foreign"):
        web.store.save(chat_name(sid), ChatState(updated_at=NOW, turns=[
            Turn(question="secretquestion", answer="secretanswer", revision="1")]).model_dump(mode="json"))
    meter = UsageMeter(tmp_path / "usage", lambda: NOW)
    web.site.usage.meter = meter
    meter.valuations.add(Decimal(1), Decimal(0), "test", NOW)
    meter.begin("customer", "summary")
    with operator_purpose():
        meter.begin("other", "maintenance")
    logger = JsonlLogger(tmp_path / "internal-only")
    web.site.privacy.logger = logger
    logger.app.parent.mkdir(exist_ok=True)
    logger.app.write_text("hiddenlog")
    (logger.app.parent / "other.jsonl").write_text("unrelated")
    os.utime(logger.app, (0, 0))
    assert "/datenschutz" in customer.request("GET", "/einstellungen").body.decode()
    revision = web.store.archive_revision
    page = customer.request("GET", "/datenschutz").body.decode()
    assert web.store.archive_revision == revision
    for value in ("&lt;Schule&gt;", "2 Tage", "Löschung fällig:", "Geschützt trotz Fristablauf:",
                  "Keine automatische Löschung", "Beim nächsten Löschlauf", "Analysen · 1", "Anhangsdateien · 1",
                  "Lernbeispiele · 1", "Lernregeln · 1", "Hilfschat · 1", "Nutzungsjournal · 1",
                  "Backupfrist unbekannt", "Anwendung · Unbekannt", "11.10.2026"):
        assert value in page, value
    for value in ("Ohne aktives Postfach", "secret", "Privattext", "hiddenlog", "internal-only", "b" * 24):
        assert value not in page
    assert customer.request("POST", "/datenschutz", {}).status != 200
    operator = signed_in(web, "operator", "Support")
    dashboard = operator.request("GET", "/datenschutz").body.decode()
    assert "Ohne aktives Postfach" in dashboard and "Nutzungsjournal · 2" in dashboard
    assert "Anwendung · 1" in dashboard and "Hilfschat · 0" in dashboard
    assert "/datenschutz" in operator.request("GET", "/einstellungen?bereich=daten").body.decode()
    customer.cookies["mailhelp_lang"] = "en"
    assert "Stored data and retention" in customer.request("GET", "/datenschutz").body.decode()


def test_the_own_view_is_named_without_the_view_of_others(web, configured):
    """10.7.0: a profile learns whether it changed its view; other profiles are not mentioned."""
    def count(browser):
        return re.search(r"Eigene Ansicht · (\d)", browser.request("GET", "/datenschutz").body.decode()).group(1)

    web.auth.enter_customer_mode("sample")
    customer, operator = signed_in(web), signed_in(web, "operator", "Support")
    assert count(customer) == count(operator) == "0"
    values = view_form(customer, "theme")
    assert customer.request("POST", "/ansicht/aktion", {**values, "darstellung": "dark"}).status == 303
    assert (count(customer), count(operator)) == ("1", "0")


def test_unknown_damaged_and_concurrent_removal(web, configured, monkeypatch):
    site = web.site.privacy
    site.last_cleanup = lambda: None
    configured.retention.decision_learning_days = "disabled"
    assert "Unbekannt" in web.browser.request("GET", "/datenschutz").body.decode()
    with monkeypatch.context() as patch:
        patch.setattr("mailhelp.runtime.privacy.mail_state_names", lambda store: ["mail-missing"])
        assert inventory(web.store, configured, site.accounts(), NOW, False)[0].texts.total == 0
    web.store.save("mail-" + mail_id(98), {"bad": "secret"})
    assert "nicht zuverlässig lesbar" in web.browser.request("GET", "/datenschutz").body.decode()
    assert web.store.peek("mail-" + mail_id(98)) == {"bad": "secret"}
    web.site.archive.configuration = None
    assert "Aufbewahrung unbekannt" in web.browser.request("GET", "/datenschutz").body.decode()



def test_removed_archive_analysis_is_not_replayed_from_longer_debug_storage(web):
    client = FakeCompleter([dict(decision="irrelevant", topic_ids=[], reason="Info")] * 2)
    worker = Orchestrator(Analyzer(client, prompt_config()), web.store, Notify(), 1, TOPICS, 10000)
    message = b"Subject: Info\n\nZimtplanet"
    source = worker.process(FetchedMail("INBOX", 1, 850, message)).state
    policy = RetentionSettings(full_mail_days="unlimited", analysis_days="disabled", debug_llm_days="unlimited")
    RetentionService(web.store, policy, NullLogger()).run()
    assert web.store.peek("analysis-" + source["id"])["removed"]
    assert web.store.peek("mail-" + source["id"])["mail"]
    assert worker.process(FetchedMail("INBOX", 1, 851, message)).state["llm_call_ids"] == ["2"]
