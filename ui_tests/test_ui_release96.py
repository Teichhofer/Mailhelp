"""9.6 real browser flow on desktop and phones, with synthetic mail and no external services."""

import base64
from datetime import UTC, datetime
from email.message import EmailMessage

import pytest
from playwright.sync_api import expect
from pypdf import PdfReader

from checks import audit
from mailhelp.reports.models import PdfSnapshot, SnapshotMail
from mailhelp.reports.service import PREFIX
from mailhelp.web.invitation_site import MANAGE, REDEEM
from mailhelp.web.pdf_report_site import BASE


@pytest.fixture(params=["de", "en"])
def language(page, mailhelp, request):
    page.context.add_cookies([{"name": "mailhelp_lang", "value": request.param, "url": mailhelp.url}])
    return request.param


def operator_session(page, mailhelp):
    mailhelp.auth.enter_customer_mode("sample")
    token = mailhelp.auth._new_session("operator", "operator")
    page.context.add_cookies([{"name": "mh_session", "value": token, "url": mailhelp.url}])
    mailhelp.site.link_base = lambda: mailhelp.url
    mailhelp.site.refresh_overview()


def test_invitation_explicit_confirmation_fragment_and_revocation(page, mailhelp, language):
    operator_session(page, mailhelp)
    en = language == "en"
    page.goto(mailhelp.url + MANAGE)
    page.get_by_role("button", name="Create customer invitation" if en else "Kundeneinladung erstellen").click()
    link = page.locator('main a[href*="#token="]').get_attribute("href")
    assert audit(page, f"invitation-created-{language}-{page.device}", page.mobile, language=language) == []
    page.goto(mailhelp.url + MANAGE)
    page.get_by_role("button", name="Revoke invitation" if en else "Einladung widerrufen").click()
    page.wait_for_url(mailhelp.url + MANAGE)
    page.get_by_role("button", name="Create customer invitation" if en else "Kundeneinladung erstellen").click()
    link = page.locator('main a[href*="#token="]').get_attribute("href")
    page.context.clear_cookies(name="mh_session")
    page.goto(link)
    page.wait_for_url(mailhelp.url + REDEEM)
    expect(
        page.get_by_label("Invitation code from the link" if en else "Einladungscode aus dem Link")
    ).not_to_have_value("")
    assert len(mailhelp.auth.sessions()) == 1  # Opening the link does not sign in.
    assert audit(page, f"invitation-confirm-{language}-{page.device}", page.mobile, language=language) == []
    page.get_by_role(
        "button", name="Confirm invitation and sign in" if en else "Einladung bestätigen und anmelden"
    ).click()
    page.wait_for_url(mailhelp.url + "/")
    assert len(mailhelp.auth.sessions()) == 2
    assert page.errors == []
    forbidden = page.goto(mailhelp.url + MANAGE)
    assert forbidden.status == 403
    expect(page.get_by_role("heading", name="Operator only" if en else "Nur für den Betreiber")).to_be_visible()
    page.goto(mailhelp.url + REDEEM)
    expect(
        page.get_by_label("Invitation code from the link" if en else "Einladungscode aus dem Link")
    ).to_have_value("")
    assert page.errors == ["Failed to load resource: the server responded with a status of 403 (Forbidden)"]


def test_sender_pdf_preview_creation_and_download(page, mailhelp, language):
    operator_session(page, mailhelp)
    en = language == "en"
    page.goto(mailhelp.url + BASE)
    assert audit(page, f"pdf-new-{language}-{page.device}", page.mobile, language=language) == []
    page.get_by_label("Sender address" if en else "Absenderadresse").fill("sender@example.test")
    page.get_by_label("Start date" if en else "Stichtag").fill("2026-12-09")
    page.get_by_role("button", name="Search emails" if en else "E-Mails suchen").click()
    expect(
        page.get_by_text("No matching emails found." if en else "Keine passenden E-Mails gefunden.")
    ).to_be_visible()
    report_id = page.url.rsplit("/", 1)[1]
    service = mailhelp.site.pdf_reports.service
    state = mailhelp.store.load_model(PREFIX + report_id, PdfSnapshot)
    mail = EmailMessage()
    mail["From"], mail["To"], mail["Subject"] = (
        "sender@example.test",
        "recipient@example.test",
        "Synthetischer Bericht",
    )
    mail.set_content("Vollständiger synthetischer Mailtext.")
    mail.add_attachment(
        b"original attachment", maintype="application", subtype="octet-stream", filename="original.bin"
    )
    state.mails = [
        SnapshotMail(
            received_at=datetime(2026, 12, 9, tzinfo=UTC),
            source="Synthetisches Postfach",
            raw=base64.b64encode(mail.as_bytes()).decode(),
        )
    ]
    state.attachments = 1
    state.sources = ["Synthetisches Postfach"]
    state.warnings = []
    mailhelp.store.save(PREFIX + report_id, state.model_dump(mode="json"))
    page.reload()
    expect(
        page.get_by_text("Found 1 emails and 1 attachments." if en else "1 E-Mails und 1 Anhänge gefunden.")
    ).to_be_visible()
    assert audit(page, f"pdf-preview-{language}-{page.device}", page.mobile, language=language) == []
    page.get_by_role("button", name="Create PDF report" if en else "PDF-Bericht erstellen").click()
    expect(page.get_by_role("link", name="Download PDF" if en else "PDF herunterladen")).to_be_visible()
    with page.expect_download() as downloaded:
        page.get_by_role("link", name="Download PDF" if en else "PDF herunterladen").click()
    assert downloaded.value.suggested_filename == "mailhelp-report.pdf"
    path = downloaded.value.path()
    assert path.read_bytes() == base64.b64decode(service.load(report_id, state.owner).pdf)
    pdf = PdfReader(path)
    assert pdf.attachments["1-1-original.bin"] == [b"original attachment"]
    assert pdf.attachments["mail-1.eml"] == [mail.as_bytes()]
    assert page.errors == []
