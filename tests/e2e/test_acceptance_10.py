"""R2: same version across channels, in both languages and both instance roles."""
import pytest

from mailhelp.telegram.dialog import STALE_BUTTON
from tests.fakes.customer_mode import signed_in
from tests.fakes.shared_telegram_dialog import callback
from tests.fakes.shared_web_actions import web  # noqa: F401
from tests.fakes.web_routes import action_id
from tests.scenarios.web_scenario import mail_id

pytestmark = pytest.mark.e2e


@pytest.mark.parametrize("role", ["operator", "customer"])
@pytest.mark.parametrize("language", ["de", "en"])
def test_cross_channel_revocation_and_untrusted_subject(web, role, language):
    web.auth.enter_customer_mode("demo-10")
    web.browser = signed_in(web, role)
    web.browser.cookies["mailhelp_lang"] = language
    page = web.browser.request("GET", "/").body.decode()
    assert "alert(" in page and "<script>alert(" not in page
    assert web.writer.created == 0
    pid = "elternabend"
    original = web.dialog.repository.load_current(mail_id(1), pid)
    stale = web.dialog.presenter.present(original).reply_markup["inline_keyboard"][0][0]["callback_data"]
    path = f"/vorschlag/{mail_id(1)}/{pid}/schnell?version=1"
    values = {**web.form("/", action=path), "title": "Treffen", "datum": "2026-10-22", "uhrzeit": "18:30"}
    assert web.browser.request("POST", path, values).status == 303
    web.run()
    revised = web.dialog.repository.load_current(mail_id(1), pid)
    assert revised.version == 2 and revised.status == "pending_confirmation"
    web.telegram.updates = [callback(1, stale)]
    web.run()
    assert web.telegram.sent[-1][1] == STALE_BUTTON
    confirm = web.form("/", kind="confirm", proposal_id=pid)
    entry = action_id(web.submit(confirm).headers["Location"])
    web.auth.revoke_all()
    web.run()
    assert web.commands.get(entry).result.status == "unauthorized"
    assert web.writer.created == web.writer.removed == 0
    assert web.dialog.repository.load_current(mail_id(1), pid) == revised
    fresh = web.dialog.presenter.present(revised).reply_markup["inline_keyboard"][0][0]["callback_data"]
    for update in (2, 3):
        web.telegram.updates = [callback(update, fresh)]
        web.run()
    assert web.writer.created == 1 and web.writer.removed == 0
    assert web.dialog.repository.load_current(mail_id(1), pid).version == 2
