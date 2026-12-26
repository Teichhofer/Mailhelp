"""Two independent frozen copies, no provider connection, no production data."""
import shutil
from datetime import timedelta

import pytest

from mailhelp.notifications import follow_ups
from mailhelp.persistence.storage import JsonStore
from mailhelp.usage.ledger import Purpose, UsageLedger
from mailhelp.web.auth import PairingRefused
from mailhelp.web.invitations import CustomerInvitations
from tests.fakes.customer_mode import session_of, signed_in
from tests.fakes.privacy_page import form, post
from tests.fakes.safety_harness import seed
from tests.fakes.shared_web_actions import Web
from tests.fakes.usage_valuation import valuation
from tests.scenarios.web_scenario import NOW, mail_id


def test_isolated_recovery(tmp_path):
    frozen = {}
    mid = mail_id(1)
    for i, name in enumerate(("first", "second"), 1):
        active = tmp_path / name
        seed(active)
        with JsonStore(active) as store:
            web = Web(store)
            web.auth.enter_customer_mode(name)
            admin = session_of(web, signed_in(web, "operator"))
            invitation = CustomerInvitations(web.auth).change(admin.id, 0, "e" * 32)
            web.browser = signed_in(web, "customer")
            store.save("follow-ups", {"mails": {mid: {"mail_id": mid, "title": name, "due": "2027-01-02",
                                                        "created_at": NOW.isoformat()}}})
            ledger = UsageLedger(active / "ledger.jsonl")
            ledger.begin("call", "summary", Purpose.CUSTOMER, valuation(), mid)
            ledger.settle("call", i / 100)
            frozen[name] = (form(web), web.browser.cookies.copy(), invitation, web.auth.clock(), web.commands.queued())
        shutil.copytree(active, tmp_path / ("backup-" + name))

    for i, (name, (ticket, cookies, invitation, now, queue)) in enumerate(frozen.items(), 1):
        restored = shutil.copytree(tmp_path / ("backup-" + name), tmp_path / ("restore-" + name))
        with JsonStore(restored) as store:
            web = Web(store)
            web.auth.enter_customer_mode(name)
            web.browser.cookies.update(cookies)
            assert session_of(web, web.browser).instance == name
            assert post(web, ticket).status == 409
            assert web.commands.queued() == queue and len(queue) == 1
            assert follow_ups.load(store).mails[mid].title == name
            assert UsageLedger(restored / "ledger.jsonl").attempts()[0].points == i * 10
            web.auth.clock = lambda now=now: now + timedelta(days=60)
            with pytest.raises(PairingRefused):
                CustomerInvitations(web.auth).redeem(invitation, "late")
            assert not web.writer.created
