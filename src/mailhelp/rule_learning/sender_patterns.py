"""9.11.4 (Planung 9.11, AP 32): sender rules from repeated user decisions, checked on a separate period.

The decisions of the learning log are reduced to one verdict per mail:

* **important** – a proposal was confirmed, edited, answered or marked as already done, or the mail was
  marked relevant;
* **unwanted** – a proposal was rejected as "not for me", "advertising" or "information only", or the
  mail was marked irrelevant, and nothing of it was important.

Mails are ordered by their first decision; the newest 30 % form the test period, the rest the learning
period. A sender address (or a domain with several such addresses) becomes a candidate rule if, in the
learning period, at least five mails show the same wrong decision of the analysis and counterexamples are
rare. It is offered only if, in the test period, it would have corrected at least one such decision and
not sorted out a single important mail. A single outlier never yields a candidate, and nothing is
activated here: activation is a sender-rule change confirmed by the user, like every other rule.

* ``ignore``: unwanted mails are the wrong decisions, important mails the counterexamples.
* ``vip``: mails the user marked relevant although the analysis said irrelevant are the wrong decisions,
  unwanted mails the counterexamples.
"""
from __future__ import annotations

from collections.abc import Iterable
from collections.abc import Set as AbstractSet
from dataclasses import dataclass
from typing import Any, Literal

from ..domain.relevance import SenderRule
from ..mailbox.sender_filter import FREEMAIL, sender_addresses

MIN_SUPPORT = 5
MAX_COUNTER_SHARE = 0.1
TEST_SHARE = 0.3
SENDER_REASONS = frozenset({"not_for_me", "advertising", "info_only"})
IMPORTANT_KINDS = frozenset({"confirm", "confirm_duplicate", "already_done", "answer", "edit_fields"})
MAX_EXAMPLES = 3

Action = Literal["ignore", "vip"]
Kind = Literal["address", "domain"]


@dataclass(frozen=True)
class MailVerdict:
    mail_id: str
    at: str
    address: str
    subject: str
    important: bool
    unwanted: bool
    # The user marked the mail relevant although the analysis said irrelevant.
    missed: bool

    @property
    def domain(self) -> str:
        return self.address.rpartition("@")[2]


@dataclass(frozen=True)
class Candidate:
    """A proposed rule with its evidence; ``id`` stays the same while the evidence grows."""

    kind: Kind
    value: str
    action: Action
    support: int
    counter: int
    fixed: int
    missed: int
    tested: int
    examples: tuple[str, ...]
    counterexamples: tuple[str, ...]

    @property
    def id(self) -> str:
        return f"{self.action}-{SenderRule.identity(self.kind, self.value, None)}"

    @property
    def rule_id(self) -> str:
        return SenderRule.identity(self.kind, self.value, None)


def verdicts(records: Iterable[dict[str, Any]]) -> list[MailVerdict]:
    """One verdict per mail with a known sender, ordered by the mail's first decision."""
    grouped: dict[str, list[dict[str, Any]]] = {}
    for record in records:
        mail_id = record.get("mail_id")
        if isinstance(mail_id, str):
            grouped.setdefault(mail_id, []).append(record)
    result = []
    for mail_id, items in grouped.items():
        headers = ((items[0].get("mail") or {}).get("headers") or {})
        addresses = sorted(sender_addresses(str(headers.get("sender") or "")))
        if len(addresses) != 1:
            continue
        important = any(item.get("kind") in IMPORTANT_KINDS
                        or (item.get("kind") == "relevance" and item.get("decision") == "relevant") for item in items)
        unwanted = not important and any(
            (item.get("kind") == "reject" and item.get("reject_reason") in SENDER_REASONS)
            or (item.get("kind") == "relevance" and item.get("decision") == "irrelevant") for item in items)
        missed = any(item.get("kind") == "relevance" and item.get("decision") == "relevant"
                     and ((item.get("analysis") or {}).get("relevance") or {}).get("decision") == "irrelevant"
                     for item in items)
        first = min(str(item.get("recorded_at") or "") for item in items)
        result.append(MailVerdict(mail_id, first, addresses[0], str(headers.get("subject") or "")[:120],
                                  important, unwanted, missed))
    return sorted(result, key=lambda verdict: (verdict.at, verdict.mail_id))


def split(mails: list[MailVerdict]) -> tuple[list[MailVerdict], list[MailVerdict]]:
    """The learning period and the later, separate test period."""
    cut = len(mails) - int(len(mails) * TEST_SHARE)
    return mails[:cut], mails[cut:]


def _wrong(action: Action, mail: MailVerdict) -> bool:
    return mail.unwanted if action == "ignore" else mail.missed


def _counter(action: Action, mail: MailVerdict) -> bool:
    return mail.important if action == "ignore" else mail.unwanted


def _matches(kind: Kind, value: str, mail: MailVerdict) -> bool:
    return (mail.address if kind == "address" else mail.domain) == value


def _candidate(kind: Kind, value: str, action: Action, learning: list[MailVerdict],
               test: list[MailVerdict]) -> Candidate | None:
    mine = [mail for mail in learning if _matches(kind, value, mail)]
    wrong = [mail for mail in mine if _wrong(action, mail)]
    counter = [mail for mail in mine if _counter(action, mail)]
    if len(wrong) < MIN_SUPPORT or len(counter) > MAX_COUNTER_SHARE * len(wrong):
        return None
    checked = [mail for mail in test if _matches(kind, value, mail)]
    fixed = sum(_wrong(action, mail) for mail in checked)
    missed = sum(_counter(action, mail) for mail in checked)
    if fixed == 0 or missed > 0:
        return None
    return Candidate(kind, value, action, len(wrong), len(counter), fixed, missed, len(checked),
                     tuple(mail.subject for mail in wrong[-MAX_EXAMPLES:]),
                     tuple(mail.subject for mail in counter[-MAX_EXAMPLES:]))


def candidates(records: Iterable[dict[str, Any]], *, existing: AbstractSet[str] = frozenset(),
               dismissed: AbstractSet[str] = frozenset()) -> list[Candidate]:
    """Every rule worth proposing, strongest first; known rules and rejected candidates are left out.

    A domain is proposed only for several addresses and never for a freemail provider; its addresses
    are then not proposed on their own.
    """
    learning, test = split(verdicts(records))
    found: list[Candidate] = []
    for action in ("ignore", "vip"):
        wrong = [mail for mail in learning if _wrong(action, mail)]
        domains = {mail.domain for mail in wrong if mail.domain not in FREEMAIL
                   and len({other.address for other in wrong if other.domain == mail.domain}) > 1}
        covered: set[str] = set()
        for domain in sorted(domains):
            candidate = _candidate("domain", domain, action, learning, test)
            if candidate is not None:
                found.append(candidate)
                covered.add(domain)
        for address in sorted({mail.address for mail in wrong if mail.domain not in covered}):
            candidate = _candidate("address", address, action, learning, test)
            if candidate is not None:
                found.append(candidate)
    return sorted((item for item in found if item.rule_id not in existing and item.id not in dismissed),
                  key=lambda item: (-item.fixed, -item.support, item.value))


__all__ = ["MAX_COUNTER_SHARE", "MIN_SUPPORT", "TEST_SHARE", "Candidate", "MailVerdict", "candidates", "split",
           "verdicts"]
