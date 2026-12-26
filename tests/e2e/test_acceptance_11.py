"""11.0 acceptance with synthetic calendars, accounts and model receipts."""
import pytest

from tests.fakes.calendar_page import get
from tests.fakes.event_page import opened
from tests.fakes.event_page import school as school
from tests.fakes.privacy_page import OTHER, form, post
from tests.fakes.saved_search_page import save
from tests.fakes.shared_web_actions import web as web
from tests.scenarios.web_scenario import ACCOUNT

pytestmark = pytest.mark.e2e


@pytest.mark.parametrize("surface", ["search", "event"])
def test_account_removed_after_opening(school, surface):
    web = school
    web.site.privacy.accounts = lambda: {ACCOUNT: (1, "School"), OTHER: (2, "Other")}
    saved = save(web.browser, "q=Betreff", "School")
    event = opened(web)
    address = saved if surface == "search" else event
    assert "Betreff 1" in get(web, address)[1]
    ticket = form(web)
    web.site.privacy.accounts = lambda: {OTHER: (2, "Other")}
    assert post(web, ticket).status == 409
    text = get(web, address)[1]
    assert "Betreff 1" not in text and "Tagesordnung.pdf" not in text and "Formular abgeben" not in text


def test_direct_links_after_mailbox_revocation(school):
    from tests.scenarios.web_scenario import mail_id

    mid = mail_id(1)
    paths = ["/mail/" + mid, f"/vorschlag/{mid}/formular"]
    for path in paths:
        assert school.browser.request("GET", path).status == 200
    school.site.privacy.accounts = lambda: {OTHER: (2, "Other")}
    assert [school.browser.request("GET", path).status for path in paths] == [404, 404]


def test_letters_of_a_configured_iserv_account_stay_visible(school):
    """Regression 10.11.3: mail page, search and proposal of every IServ letter answered 404."""
    from types import SimpleNamespace as Box

    from mailhelp.app.composition_web import configured_accounts
    from tests.scenarios.web_scenario import mail_id

    imap = Box(account_id=OTHER, mailbox=Box(id=1, label="Familie"))
    letters = Box(sources=[Box(reader=Box(account_id=ACCOUNT), account=Box(mailbox=1, label="Schule"))])
    application = Box(sources=[imap], iserv=letters)
    school.site.privacy.accounts = lambda: configured_accounts(application)
    assert configured_accounts(application)[ACCOUNT] == (1, "Familie")
    assert school.browser.request("GET", "/mail/" + mail_id(1)).status == 200
    assert "Betreff 1" in get(school, "/suche?q=Betreff")[1]
    application.iserv = None
    assert school.browser.request("GET", "/mail/" + mail_id(1)).status == 404


def test_a_damaged_mail_is_named_as_damaged_and_not_as_withdrawn(school):
    from tests.scenarios.web_scenario import mail_id

    school.site.privacy.accounts = lambda: {OTHER: (2, "Other")}
    assert school.site.documents.withdrawn(mail_id(1)) and not school.site.documents.withdrawn("f" * 24)
    (school.store.directory / f"mail-{mail_id(1)}.json").write_text("{broken", encoding="utf-8")
    assert not school.site.documents.withdrawn(mail_id(1))


def test_outage_and_other_mailbox(web):
    from tests.fakes.failure_list import FIRST, failing, listed, queries
    from tests.scenarios.web_scenario import mail_id, save_mail

    for n in range(FIRST, FIRST + 27):
        failing(web, n, account=OTHER)
    save_mail(web.store, 70, "School", "Healthy mailbox", text="Still working")
    web.site.refresh_overview()
    assert "27 Mails" in get(web, "/probleme")[1]
    group, = queries(web).failure_groups()
    assert listed(web, group["id"]) == (27, {mail_id(n) for n in range(FIRST, FIRST + 27)})
    assert "Healthy mailbox" in get(web, "/mail/" + mail_id(70))[1]
    assert not web.writer.created


def test_school_versions_and_calendar(school):
    from tests.fakes.documents_page import action, original, send

    original(school, 1, "Referenz: A7\nVersion 1")
    original(school, 2, "Referenz: A7\nVersion 2")
    assert send(school, action(school, "current")) == 303
    weekly = get(school, "/kalender")[1]
    assert "Schulsitzung" in weekly and "KW 53/2026" in weekly
    preparation = get(school, opened(school))[1]
    assert "Formular abgeben" in preparation and "Info.pdf" in preparation
    assert school.writer.created == 0


def test_contract_and_receipts(web):
    from tests.fakes.documents_page import OPEN, action, original, page, send
    from tests.fakes.privacy_page import context, recorder
    from tests.scenarios.web_scenario import mail_id

    context(web)
    recorder(web)
    name = "mail-" + mail_id(1)
    state = web.store.load(name)
    state["display_headers"]["sender"] = "Schulbüro <wrong@foreign.example>"
    web.store.save(name, state)
    original(web, 1, "Vertragsnummer: X1\nKündigung bis: 31.12.2027")
    original(web, 2, "Vertragsnummer: X1\nKündigung bis: 30.11.2027")
    assert "weicht von" in page(web, "/mail/" + mail_id(1))
    assert send(web, action(web, "current")) == 303
    assert "2027-12-31" in page(web, OPEN)
    assert "model-external" in page(web, "/datenschutz")
    ticket = form(web)
    web.site.privacy.accounts = lambda: {OTHER: (2, "Other")}
    assert post(web, ticket).status == 409
    assert "model-external" not in page(web, "/datenschutz")
    assert web.browser.request("GET", OPEN).status == 404
