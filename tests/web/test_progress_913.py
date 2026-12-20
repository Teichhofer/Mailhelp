"""Per-mailbox durable progress, including incomplete runs across a restart."""
from datetime import UTC, datetime
from uuid import uuid4

from mailhelp.domain.run import MailRunEntry, MailRunState
from mailhelp.mailbox.mailbox_run import MailboxRunService
from mailhelp.review.views import ReviewViews
from tests.fakes.shared_web_actions import web  # noqa: F401


def test_status_counts_once_per_run_after_restart(web):
    def save(account, *states):
        entries = [MailRunEntry(account_id=account, uid=i, uidvalidity=1, folder="INBOX", status=status,
                                user_action_open=status == "waiting_for_user",
                                analysis_terminal={"completed": "completed", "failed": "failed",
                                                   "waiting_for_user": "completed"}.get(status))
                   for i, status in enumerate(states, 1)]
        run = MailRunState(run_id=uuid4(), created_at=datetime.now(UTC), entries=entries,
                           counters=MailboxRunService.run_counters(entries))
        web.store.save("mail-run-" + account, run.model_dump(mode="json"))
        return run.run_id.hex[:8]

    for name in web.store.names("mail-run-"):
        web.store.delete(name)
    first = save("aaa", "completed", "processing")
    second = save("bbb", "queued")
    page = web.browser.request("GET", "/status").body.decode()
    assert first in page and second in page and "Verarbeitung offen" in page
    assert "Wartet auf den nächsten Verarbeitungsschritt" in page
    assert "Abruf beendet" not in page and "%" not in page.split(first)[1].split("</section>")[0]
    progress = ReviewViews(web.store, "Europe/Berlin").overview().run
    assert len(progress.mailboxes) == 2 and sum(progress.counters.values()) == 3 and not progress.run_complete
    save("aaa", "waiting_for_user")
    save("bbb", "failed")
    save("ccc", "completed")
    page = web.browser.request("GET", "/status").body.decode()
    assert "<strong>1</strong><span>Warten auf dich</span>" in page
    assert "Mit Fehlern beendet" in page and "Wartet auf deine Entscheidung" in page and "Abruf beendet" in page
