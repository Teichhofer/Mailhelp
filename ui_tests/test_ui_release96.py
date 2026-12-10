"""9.6 real browser flow on desktop and phones, with synthetic mail and no external services."""
import base64
from datetime import UTC, datetime
from email.message import EmailMessage

from playwright.sync_api import expect

from checks import audit
from mailhelp.reports.models import PdfSnapshot, SnapshotMail
from mailhelp.reports.service import PREFIX
from mailhelp.web.invitation_site import MANAGE, REDEEM
from mailhelp.web.pdf_report_site import BASE


def operator_session(page, mailhelp):
    mailhelp.auth.enter_customer_mode('sample')
    token = mailhelp.auth._new_session('operator', 'operator')
    page.context.add_cookies([{'name': 'mh_session', 'value': token, 'url': mailhelp.url}])
    mailhelp.site.link_base = lambda: mailhelp.url
    mailhelp.site.refresh_overview()


def test_invitation_explicit_confirmation_fragment_and_revocation(page, mailhelp):
    operator_session(page, mailhelp)
    page.goto(mailhelp.url + MANAGE)
    page.get_by_role('button', name='Kundeneinladung erstellen').click()
    link = page.locator('main a[href*="#token="]').get_attribute('href')
    assert audit(page, 'invitation-created-' + page.device, page.mobile) == []
    page.goto(mailhelp.url + MANAGE)
    page.get_by_role('button', name='Einladung widerrufen').click()
    page.wait_for_url(mailhelp.url + MANAGE)
    page.get_by_role('button', name='Kundeneinladung erstellen').click()
    link = page.locator('main a[href*="#token="]').get_attribute('href')
    page.context.clear_cookies()
    page.goto(link)
    page.wait_for_url(mailhelp.url + REDEEM)
    expect(page.get_by_label('Einladungscode aus dem Link')).not_to_have_value('')
    assert len(mailhelp.auth.sessions()) == 1  # Opening the link does not sign in.
    assert audit(page, 'invitation-confirm-' + page.device, page.mobile) == []
    page.get_by_role('button', name='Einladung bestätigen und anmelden').click()
    page.wait_for_url(mailhelp.url + '/')
    assert len(mailhelp.auth.sessions()) == 2
    assert page.errors == []
    forbidden = page.goto(mailhelp.url + MANAGE)
    assert forbidden.status == 403
    expect(page.get_by_role('heading', name='Nur für den Betreiber')).to_be_visible()
    page.goto(mailhelp.url + REDEEM)
    expect(page.get_by_label('Einladungscode aus dem Link')).to_have_value('')
    assert page.errors == ['Failed to load resource: the server responded with a status of 403 (Forbidden)']


def test_sender_pdf_preview_creation_and_download(page, mailhelp):
    operator_session(page, mailhelp)
    page.goto(mailhelp.url + BASE)
    assert audit(page, 'pdf-new-' + page.device, page.mobile) == []
    page.get_by_label('Absenderadresse').fill('sender@example.test')
    page.get_by_label('Stichtag').fill('2026-12-09')
    page.get_by_role('button', name='E-Mails suchen').click()
    expect(page.get_by_text('Keine passenden E-Mails gefunden.')).to_be_visible()
    report_id = page.url.rsplit('/', 1)[1]
    service = mailhelp.site.pdf_reports.service
    state = mailhelp.store.load_model(PREFIX + report_id, PdfSnapshot)
    mail = EmailMessage()
    mail['From'], mail['To'], mail['Subject'] = 'sender@example.test', 'recipient@example.test', 'Synthetischer Bericht'
    mail.set_content('Vollständiger synthetischer Mailtext.')
    mail.add_attachment(b'original attachment', maintype='application', subtype='octet-stream', filename='original.bin')
    state.mails = [SnapshotMail(received_at=datetime(2026, 12, 9, tzinfo=UTC), source='Synthetisches Postfach',
                                raw=base64.b64encode(mail.as_bytes()).decode())]
    state.attachments = 1
    state.sources = ['Synthetisches Postfach']
    state.warnings = []
    mailhelp.store.save(PREFIX + report_id, state.model_dump(mode='json'))
    page.reload()
    expect(page.get_by_text('1 E-Mails und 1 Anhänge gefunden.')).to_be_visible()
    assert audit(page, 'pdf-preview-' + page.device, page.mobile) == []
    page.get_by_role('button', name='PDF-Bericht erstellen').click()
    expect(page.get_by_role('link', name='PDF herunterladen')).to_be_visible()
    with page.expect_download() as downloaded:
        page.get_by_role('link', name='PDF herunterladen').click()
    assert downloaded.value.suggested_filename == 'mailhelp-report.pdf'
    assert service.load(report_id, state.owner).pdf
    assert page.errors == []
