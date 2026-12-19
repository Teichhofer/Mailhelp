"""9.11.4 (Planung 9.11, AP 32): better sender rules from repeated user decisions.

Corrections and rejection reasons of the learning log become rule candidates with sample size,
counterexamples and the effect in a separate test period. A single outlier yields no active rule; on a
separate test set the number of similar wrong decisions falls without an additional missed important
mail; rejecting leaves the rules unchanged. Activation and withdrawal are recorded once the rule file is
saved. Synthetic data only.
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import UTC, datetime

import pytest

from mailhelp.config.configuration import RuleChange
from mailhelp.domain.learned_rules import LearnedRuleEvent
from mailhelp.domain.review_types import ResultStatus
from mailhelp.persistence import learned_rules
from mailhelp.persistence.storage import JsonStore
from mailhelp.review.learning_log import learning_path, records
from mailhelp.rule_learning.sender_patterns import (
    MIN_SUPPORT,
    Candidate,
    MailVerdict,
    candidates,
    split,
    verdicts,
)
from mailhelp.web.learned_rules_site import PATH, note
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.fakes.shared_web_v12 import configure

SHOP = "news@shop.test"
SCHOOL = "sekretariat@schule.test"


class History:
    """Synthetic learning-log records, one mail after another."""

    def __init__(self) -> None:
        self.items: list[dict] = []

    def mail(self, sender: str, kind: str, *, analysed: str = "relevant", **extra: str) -> dict:
        number = len(self.items) + 1
        record = {"mail_id": f"{number:024x}", "recorded_at": f"2026-12-{1 + number // 24:02d}T{number % 24:02d}:00",
                  "kind": kind, "mail": {"headers": {"sender": f"Absender <{sender}>", "subject": f"Mail {number}"}},
                  "analysis": {"relevance": {"decision": analysed}}, **extra}
        self.items.append(record)
        return record

    def advertising(self, sender: str = SHOP, count: int = 1) -> None:
        for _ in range(count):
            self.mail(sender, "reject", reject_reason="advertising")

    def important(self, sender: str = SHOP, count: int = 1) -> None:
        for _ in range(count):
            self.mail(sender, "confirm")

    def missed(self, sender: str = SCHOOL, count: int = 1) -> None:
        for _ in range(count):
            self.mail(sender, "relevance", analysed="irrelevant", decision="relevant")


def found(history: History, **known) -> list[Candidate]:
    return candidates(history.items, **known)


# --- the analysis -------------------------------------------------------------------------------------------

def test_acceptance_a_single_outlier_yields_no_rule():
    history = History()
    history.advertising()
    history.important(SCHOOL, 9)
    assert found(history) == []
    # Below the sample size, also with a clean test period.
    history = History()
    history.advertising(count=MIN_SUPPORT - 1)
    history.important(SCHOOL, 3)
    history.advertising()
    assert found(history) == []


def test_frequent_counterexamples_in_the_learning_period_stop_a_rule():
    history = History()
    history.advertising(count=5)
    history.important(count=1)
    history.advertising(count=3)
    assert found(history) == []


def test_an_important_mail_in_the_test_period_stops_a_rule():
    history = History()
    history.advertising(count=7)
    history.important()
    history.advertising(count=2)
    assert split(verdicts(history.items))[1][0].important
    assert found(history) == []


def test_a_rule_must_correct_something_in_the_test_period():
    history = History()
    history.advertising(count=7)
    history.important(SCHOOL, 3)
    assert found(history) == []


def test_a_repeated_rejection_becomes_a_candidate_with_its_evidence():
    history = History()
    history.advertising(count=7)
    history.advertising(count=3)
    [candidate] = found(history)
    assert (candidate.kind, candidate.value, candidate.action) == ("address", SHOP, "ignore")
    assert (candidate.support, candidate.counter, candidate.fixed, candidate.missed, candidate.tested) == (7, 0, 3, 0, 3)
    assert candidate.examples == ("Mail 5", "Mail 6", "Mail 7") and candidate.counterexamples == ()
    assert candidate.id == f"ignore-{candidate.rule_id}"
    assert note(candidate) == "Gelernt aus 7 Entscheidungen, 0 Gegenbeispiele"


def test_acceptance_on_a_separate_test_set_wrong_decisions_fall_without_missing_important_mail():
    """Learned on one history, judged on another the rule never saw."""
    learning = History()
    for _ in range(4):
        learning.advertising(count=3)
        learning.important(SCHOOL)
    [rule] = found(learning)
    separate = History()
    for _ in range(5):
        separate.advertising()
        separate.important(SCHOOL)
        separate.mail("info@verein.test", "reject", reject_reason="advertising")
    mails = verdicts(separate.items)

    def wrong(applied: bool) -> int:
        return sum(mail.unwanted and not (applied and mail.address == rule.value) for mail in mails)

    def missed_important(applied: bool) -> int:
        return sum(mail.important and applied and mail.address == rule.value for mail in mails)

    assert wrong(applied=True) < wrong(applied=False) == 10
    assert missed_important(applied=True) == missed_important(applied=False) == 0


def test_a_domain_needs_several_addresses_and_is_never_a_freemail_provider():
    history = History()
    for _ in range(4):
        history.advertising("a@shop.test")
        history.advertising("b@shop.test")
        history.advertising("eins@gmail.com")
        history.advertising("zwei@gmail.com")
    [domain] = found(history)
    assert (domain.kind, domain.value, domain.support) == ("domain", "shop.test", 6)
    history = History()
    history.advertising("solo@club.test", 10)
    assert [item.kind for item in found(history)] == ["address"]
    # Several addresses, but too few decisions: neither the domain nor an address.
    history = History()
    history.advertising("a@verein.test", 2)
    history.advertising("b@verein.test", 2)
    assert found(history) == []


def test_a_mail_the_analysis_missed_leads_to_a_vip_rule():
    history = History()
    history.missed(count=7)
    history.missed(count=3)
    [candidate] = found(history)
    assert (candidate.value, candidate.action) == (SCHOOL, "vip")
    history.mail(SCHOOL, "relevance", analysed="relevant", decision="irrelevant")
    assert found(history) == []


def test_known_rules_and_rejected_candidates_are_left_out():
    history = History()
    history.advertising(count=10)
    [candidate] = found(history)
    assert found(history, existing={candidate.rule_id}) == []
    assert found(history, dismissed={candidate.id}) == []


def test_records_without_a_single_known_sender_are_ignored():
    history = History()
    history.mail(SHOP, "reject", reject_reason="advertising")
    history.items.append({"mail_id": "c" * 24, "kind": "reject", "mail": {"headers": {"sender": "a@x.test, b@x.test"}}})
    history.items.append({"mail_id": "d" * 24, "kind": "reject"})
    history.items.append({"kind": "reject", "reject_reason": "advertising"})
    history.mail(SHOP, "reject", reject_reason="wrong_date")
    assert [(mail.address, mail.unwanted) for mail in verdicts(history.items)] == [(SHOP, True), (SHOP, False)]
    assert MailVerdict("x", "", "a@b.test", "", False, False, False).domain == "b.test"


def test_the_learning_log_reader_returns_every_intact_record(tmp_path):
    with JsonStore(tmp_path) as store:
        assert records(store) == []
        path = learning_path(store.directory)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('{"mail_id": "a"}\nkaputt\n[1]\n', encoding="utf-8")
        assert records(store) == [{"mail_id": "a"}]


def test_a_rejection_is_remembered_once_and_the_journal_is_bounded(tmp_path):
    event = LearnedRuleEvent(at=datetime(2026, 12, 19, tzinfo=UTC), event="dismissed", kind="address", value=SHOP,
                             action="ignore")
    with JsonStore(tmp_path) as store:
        learned_rules.record(store, event, dismiss="ignore-1")
        learned_rules.record(store, event, dismiss="ignore-1")
        for _ in range(205):
            state = learned_rules.record(store, event)
        assert state.dismissed == ["ignore-1"] and len(state.journal) == 200
        assert learned_rules.load(store) == state


# --- configuration journal ----------------------------------------------------------------------------------

@pytest.fixture
def configured(web, tmp_path):
    service = configure(web, tmp_path)[0]
    with JsonStore(tmp_path / "config") as senders:
        service.senders = senders
        yield service


ACTOR = "web:" + "a" * 16


def test_only_learned_address_and_domain_rules_are_journaled(configured):
    configured.authorize = lambda actor: True
    added = configured.change_rules(ACTOR, RuleChange(rule_action="add", kind="subject", value="Rabatt",
                                                      origin="learned"))
    manual = configured.change_rules(ACTOR, RuleChange(rule_action="add", kind="address", value="x@y.test"))
    assert added.status == manual.status == ResultStatus.DONE
    rule = next(rule for rule in configured.blocked_senders().rules if rule.kind == "subject")
    assert configured.change_rules(ACTOR, RuleChange(rule_action="remove", rule_id=rule.id)).status == \
        ResultStatus.DONE
    assert learned_rules.load(configured.store).journal == []


def test_a_refused_change_journals_nothing(configured):
    configured.authorize = lambda actor: False
    refused = configured.change_rules(ACTOR, RuleChange(rule_action="add", kind="address", value=SHOP,
                                                        origin="learned"))
    assert refused.status != ResultStatus.DONE and learned_rules.load(configured.store).journal == []


# --- the page -----------------------------------------------------------------------------------------------

def remember(web, history: History) -> None:
    path = learning_path(web.store.directory)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(item) + "\n" for item in history.items), encoding="utf-8")


def shop_history(web) -> None:
    history = History()
    history.advertising(count=7)
    history.important(SCHOOL)
    history.advertising(count=3)
    remember(web, history)


def page(web) -> str:
    response = web.browser.request("GET", PATH)
    assert response.status == 200, response.status
    return response.body.decode()


def post(web, step: str, **values):
    return web.browser.request("POST", f"{PATH}/{step}", {**web.form(PATH, action=f"{PATH}/{step}"), **values})


def rule_file(configured) -> bytes:
    path = configured.senders.directory / "irrelevant-senders.json"
    return hashlib.sha256(path.read_bytes()).digest() if path.exists() else b""


def test_acceptance_activating_creates_the_rule_and_withdrawing_removes_it_both_journaled(web, configured):
    shop_history(web)
    shown = page(web)
    assert "Stichprobe" in shown and "7 gleichartige Entscheidungen" in shown
    assert "hätte die Regel 3 von 3 Mails" in shown and "Mail 7" in shown
    assert "1 Vorschläge" in web.browser.request("GET", "/lernen").body.decode()
    response = post(web, "aktivieren")
    assert response.status in {200, 303}
    web.run()
    [rule] = configured.blocked_senders().rules
    assert (rule.value, rule.action, rule.origin) == (SHOP, "ignore", "learned")
    assert rule.note == "Gelernt aus 7 Entscheidungen, 0 Gegenbeispiele"
    shown = page(web)
    assert "Keine Vorschläge" in shown and "Aktive gelernte Regeln" in shown
    assert "1 gelernte Regeln aktiv." in web.browser.request("GET", "/lernen").body.decode()
    assert post(web, "zuruecknehmen").status in {200, 303}
    web.run()
    assert configured.blocked_senders().rules == []
    journal = learned_rules.load(web.store).journal
    assert [(item.event, item.value, item.actor.startswith("web:")) for item in journal] == [
        ("activated", SHOP, True), ("withdrawn", SHOP, True)]
    rows = re.findall(r"<tr><td>.*?</tr>", page(web))
    assert "zurückgenommen" in rows[0] and "aktiviert" in rows[1]


def test_acceptance_rejecting_leaves_the_rules_unchanged(web, configured):
    shop_history(web)
    configured.authorize = lambda actor: True
    configured.change_rules(ACTOR, RuleChange(rule_action="add", kind="address", value="alt@x.test"))
    before = rule_file(configured)
    assert post(web, "ablehnen").status == 303
    assert rule_file(configured) == before != b""
    state = learned_rules.load(web.store)
    assert [item.event for item in state.journal] == ["dismissed"] and len(state.dismissed) == 1
    shown = page(web)
    assert "Keine Vorschläge" in shown and "abgelehnt" in shown and "Aktive gelernte Regeln" not in shown


def test_stale_unknown_and_invalid_changes_are_refused(web, configured):
    shop_history(web)
    fields = web.form(PATH, action=f"{PATH}/aktivieren")
    remember(web, History())
    stale = web.browser.request("POST", f"{PATH}/aktivieren", fields)
    assert stale.status == 409 and "nicht mehr aktuell" in stale.body.decode()
    unknown = web.browser.request("POST", f"{PATH}/zuruecknehmen", {**fields, "regel": "0" * 16})
    assert unknown.status == 409 and "gibt es nicht mehr" in unknown.body.decode()
    shop_history(web)
    invalid = web.browser.request("POST", f"{PATH}/aktivieren", {**fields, "key": "x"})
    assert invalid.status == 422
    assert configured.blocked_senders().rules == []


def test_the_session_is_checked_again_before_rejecting(web, configured, monkeypatch):
    shop_history(web)
    fields = web.form(PATH, action=f"{PATH}/ablehnen")
    monkeypatch.setattr(web.auth, "active", lambda *args, **kwargs: False)
    assert web.browser.request("POST", f"{PATH}/ablehnen", fields).status == 403
    assert learned_rules.load(web.store).journal == []


def test_without_sender_management_the_page_and_changes_are_unavailable(web):
    shop_history(web)
    unavailable = web.browser.request("GET", PATH)
    assert unavailable.status == 200 and "Absenderverwaltung nicht verfügbar." in unavailable.body.decode()
    fields = {"csrf": web.form("/einstellungen/ki-anweisungen", action="/einstellungen/ki-anweisungen/speichern")[
        "csrf"], "key": "k" * 16, "vorschlag": "x"}
    assert web.browser.request("POST", f"{PATH}/ablehnen", fields).status == 503
    assert "0 Vorschläge" in web.browser.request("GET", "/lernen").body.decode()


def test_the_page_is_translated(web, configured):
    shop_history(web)
    web.browser.request("GET", "/sprache?wert=en")
    shown = page(web)
    assert "Sender rules from decisions" in shown and "Activate rule" in shown
    assert "sort out in future without an AI call" in shown
