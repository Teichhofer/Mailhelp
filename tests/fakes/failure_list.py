"""Synthetic failed mails and their list per cause (9.9.3)."""
from __future__ import annotations

from datetime import UTC, datetime, timedelta

from mailhelp.domain.mail import MailState
from mailhelp.domain.processing import ProcessingError
from mailhelp.review.queries import ArchiveQuery
from tests.scenarios.web_scenario import ACCOUNT, mail_id, save_mail

T0 = datetime(2026, 12, 18, 8, 0, tzinfo=UTC)
FIRST = 300  # synthetic mails beyond the scenario's own


def failing(web, number, *, code="schema_validation_failed", stage="event_extraction", minutes=0,
            account=ACCOUNT, issues=()):
    """A synthetic mail that failed at *stage* with *code*, *minutes* after T0."""
    save_mail(web.store, number, "absender@example.test", f"Synthetische Mail {number}")
    state = web.store.load_model("mail-" + mail_id(number), MailState)
    state.imap = state.imap.model_copy(update={"account_id": account})
    state.error = ProcessingError(code=code, stage=stage, occurred_at=T0 + timedelta(minutes=minutes),
                                  retryable=True)
    state.validation_errors = list(issues)
    web.store.save("mail-" + mail_id(number), state.model_dump(mode="json"))


def queries(web):
    return web.site.archive.queries


def listed(web, group):
    """The single list of one group: (total, ids on the page)."""
    items, total = queries(web).search(ArchiveQuery(state="failed", gruppe=group, size=100))
    return total, {item["id"] for item in items}
