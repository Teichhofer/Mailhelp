"""10.5.1 (Planung 10.5, AP 26): steps from running text in real browsers (desktop and phones).

A letter strings three actions together; the proposal shows them as steps with the way Todoist takes them,
and the step page drops them all. Synthetic mail only; Todoist is simulated and never written.
"""
from __future__ import annotations

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from mailhelp.domain.mail import DisplayHeaders, MailState
from mailhelp.proposals.task_steps import subtasks
from tests.scenarios.web_scenario import ACCOUNT, NOW, mail_id, proposal

SCHOOL = "Sekretariat <sekretariat@schule.test>"
SENTENCE = "Bitte das Formular ausfüllen, unterschreiben lassen und bis Freitag abgeben."


def letter(mailhelp, provider="todoist"):
    item = proposal(96, "formular", title="Anmeldeformular", target="projekt", target_provider=provider,
                    due="2026-10-16", description=SENTENCE, evidence=SENTENCE,
                    subtasks=[step.model_dump() for step in subtasks(SENTENCE)])
    state = MailState(
        id=mail_id(96), config_fingerprint="f" * 64,
        imap={"account_id": ACCOUNT, "folder": "INBOX", "uidvalidity": 1, "uid": 96},
        display_headers=DisplayHeaders(sender=SCHOOL, subject="Anmeldung"), created_at=NOW, updated_at=NOW,
        proposals=[item], mail={"headers": {"from": SCHOOL, "subject": "Anmeldung"}, "text": SENTENCE,
                                "metadata": {"attachments_omitted": 0, "text_shortened": False}})
    mailhelp.store.save(f"mail-{mail_id(96)}", state.model_dump(mode="json"))
    for name in (f"proposal-{mail_id(96)}-formular", f"proposal-{mail_id(96)}-formular-v1"):
        mailhelp.store.save(name, item.model_dump(mode="json"))
    mailhelp.site.refresh_overview()


def test_the_steps_show_how_todoist_takes_them_and_can_all_be_discarded(page, mailhelp):
    letter(mailhelp)
    sign_in(page, mailhelp)
    page.goto(f"{mailhelp.url}/vorschlag/{mail_id(96)}/formular")
    steps = page.locator("ol.task-steps li")
    expect(steps).to_have_count(3)
    expect(steps.nth(2)).to_have_text("Bis Freitag abgeben")
    expect(page.get_by_text("Wird als Aufgabe mit 3 Unteraufgaben angelegt.").first).to_be_visible()
    assert audit(page, "task-steps-" + page.device, page.mobile) == []
    page.goto(f"{mailhelp.url}/vorschlag/{mail_id(96)}/formular/teilschritte")
    page.get_by_role("button", name="Alle Teilschritte verwerfen").click()
    page.goto(f"{mailhelp.url}/vorschlag/{mail_id(96)}/formular")
    expect(page.locator("ol.task-steps")).to_have_count(0)
    assert page.errors == [] and mailhelp.writer.created == []


def test_a_flat_service_in_english(page, mailhelp):
    letter(mailhelp, provider="microsoft_todo")
    mailhelp.auth.enter_customer_mode("sample")
    token = mailhelp.auth._new_session("sample", "customer")
    page.context.add_cookies([{"name": "mh_session", "value": token, "url": mailhelp.url},
                              {"name": "mailhelp_lang", "value": "en", "url": mailhelp.url}])
    page.goto(f"{mailhelp.url}/vorschlag/{mail_id(96)}/formular")
    expect(page.get_by_text("This service has no subtasks: the steps appear as a list in the text of the task.")
           .first).to_be_visible()
    expect(page.locator("ol.task-steps li").first).to_have_text("Das Formular ausfüllen")
    assert page.errors == []
