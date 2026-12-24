"""10.4.1 (Planung 10.4, AP 31): a project in real browsers (desktop and phones).

Two cases with the same project number are offered as a project, confirmed under a name of the user's choice and
shown with deadline, sources and cases; a case is taken out again. A case of the same sender with another number
stays apart. In English for a customer. Synthetic mails only; the calendar and task service are simulated and must
never be written to.
"""
from __future__ import annotations

from datetime import timedelta

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from mailhelp.domain.cases import Case, CaseMember
from mailhelp.domain.mail import DisplayHeaders, MailState
from mailhelp.review import cases
from tests.scenarios.web_scenario import ACCOUNT, NOW, mail_id, proposal

BUILDER = "Bauleitung Holzbau Nord <bau@holzbau.test>"
DELIVERY = "Lieferung absprechen"


def save(store, number, subject, text, proposals=()):
    state = MailState(
        id=mail_id(number), config_fingerprint="f" * 64,
        imap={"account_id": ACCOUNT, "folder": "INBOX", "uidvalidity": 1, "uid": number},
        display_headers=DisplayHeaders(sender=BUILDER, subject=subject), created_at=NOW, updated_at=NOW,
        proposals=list(proposals),
        mail={"headers": {"from": BUILDER, "subject": subject}, "text": text,
              "date_header_parsed": NOW.isoformat(), "metadata": {"attachments_omitted": 0, "text_shortened": False}})
    store.save(f"mail-{mail_id(number)}", state.model_dump(mode="json"))
    for item in proposals:
        for name in (f"proposal-{item.source_mail_id}-{item.id}", f"proposal-{item.source_mail_id}-{item.id}-v1"):
            store.save(name, item.model_dump(mode="json"))


def building(mailhelp):
    delivery = proposal(93, "lieferung", title=DELIVERY, due=(NOW + timedelta(days=3)).date().isoformat())
    save(mailhelp.store, 92, "Gartenhaus – Projekt-Nr. 2026-117", "Anbei der Zeitplan.")
    save(mailhelp.store, 93, "Lieferung der Fenster", "Bitte die Projektnummer 2026-117 angeben.", [delivery])
    save(mailhelp.store, 94, "Angebot Carport", "Unser Angebot zu Projekt-Nr. 2026-204.")
    state = cases.load(mailhelp.store)
    for index, (title, number, items) in enumerate((("Gartenhaus", 92, ()),
                                                    ("Fensterlieferung", 93, (("task", "lieferung"),)),
                                                    ("Carport", 94, ()))):
        members = [CaseMember(kind="mail", mail_id=mail_id(number), added_at=NOW)]
        members += [CaseMember(kind=kind, mail_id=mail_id(number), proposal_id=pid, added_at=NOW)
                    for kind, pid in items]
        created = NOW + timedelta(minutes=index)
        case = Case(id=cases.new_id(), title=title, account=ACCOUNT, members=members, created_at=created,
                    updated_at=created)
        state.cases[case.id] = case
    cases.save(mailhelp.store, state)
    mailhelp.site.refresh_overview()


def test_a_suggested_project_is_confirmed_named_and_corrected(page, mailhelp):
    building(mailhelp)
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/vorgaenge")
    page.get_by_role("link", name="Projekte", exact=True).click()
    page.wait_for_url(f"{mailhelp.url}/projekte")
    offered = page.locator("#vorschlaege")
    expect(offered).to_contain_text("Referenz 2026-117")
    expect(offered).to_contain_text("Fensterlieferung")
    expect(offered).not_to_contain_text("Carport")
    assert audit(page, "projects-" + page.device, page.mobile) == []
    offered.get_by_label("Name des Projekts").fill("Gartenhaus Lindenweg")
    offered.get_by_role("button", name="Als Projekt bestätigen").click()
    expect(page.get_by_role("heading", name="Gartenhaus Lindenweg", exact=True)).to_be_visible()
    facts = page.locator("dl.facts")
    expect(facts).to_contain_text(DELIVERY)
    expect(facts).to_contain_text("2026-117")
    expect(page.locator("section", has_text="Quellen")).to_contain_text("Lieferung der Fenster")
    assert audit(page, "project-" + page.device, page.mobile) == []
    page.locator("#projektvorgang-1").get_by_role("button", name="Aus Projekt lösen").click()
    expect(page.locator("dl.facts")).not_to_contain_text(DELIVERY)
    page.goto(mailhelp.url + "/projekte")
    expect(page.locator("#vorschlaege")).to_have_count(0)
    assert page.errors == [] and mailhelp.writer.created == []


def test_projects_in_english_for_a_customer(page, mailhelp):
    building(mailhelp)
    mailhelp.auth.enter_customer_mode("sample")
    token = mailhelp.auth._new_session("sample", "customer")
    page.context.add_cookies([{"name": "mh_session", "value": token, "url": mailhelp.url},
                              {"name": "mailhelp_lang", "value": "en", "url": mailhelp.url}])
    page.goto(mailhelp.url + "/projekte")
    expect(page.get_by_role("heading", name="Projects", exact=True)).to_be_visible()
    page.get_by_role("button", name="Confirm as project").click()
    expect(page.locator("dl.facts")).to_contain_text("Next deadline")
    assert audit(page, "project-customer-en-" + page.device, page.mobile, language="en") == []
    assert page.errors == [] and mailhelp.writer.created == []
