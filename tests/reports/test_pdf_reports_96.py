"""9.6 sender dossiers: exact selection, byte-exact originals and defensive conversion."""
from __future__ import annotations

import base64
import io
import runpy
import subprocess
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from email import policy
from email.message import EmailMessage
from threading import Event
from types import SimpleNamespace

import pytest
from PIL import Image
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, DictionaryObject, NameObject, TextStringObject

from mailhelp.logging import NullLogger
from mailhelp.mailbox.imap import FetchedMail, ImapReader, ListedMailbox, MessageNotFound, UIDValidityChanged
from mailhelp.reports.models import PdfReportSettings, PdfSnapshot, SnapshotMail
from mailhelp.reports.render import Pages, _attachment, _body, _payload, render
from mailhelp.reports.service import PREFIX, PdfReports
from mailhelp.reports.source import attachments, collect
from mailhelp.web.pdf_report_site import BASE
from tests.fakes.shared_web_auth import Browser

NOW = datetime(2026, 12, 9, tzinfo=UTC)


def message(sender='Test <sender@example.test>', subject='Vollständiger Text äöü'):
    mail = EmailMessage()
    mail['From'], mail['To'], mail['Subject'] = sender, 'recipient@example.test', subject
    mail.set_content('Erste Zeile\nZweite Zeile\n' + 'Longword' * 150)
    return mail


def fetched(mail=None, at=NOW, uid=1, **kwargs):
    return SimpleNamespace(raw=(mail or message()).as_bytes(), received_at=at, uid=uid, **kwargs)


def snapshot(**kwargs):
    return PdfSnapshot(id='a' * 32, owner='owner', instance=None, expires_at=NOW + timedelta(minutes=30),
                       sender='sender@example.test', since='2026-12-09', **kwargs)


class Reader:
    def __init__(self, mails=(), *, folder_error=False, discovery_error=False, fetch_error=False):
        self.mails, self.folder_error = list(mails), folder_error
        self.discovery_error, self.fetch_error = discovery_error, fetch_error
        self.calls = []

    def list_folders(self):
        if self.folder_error:
            raise OSError('synthetic folders failure')
        return [SimpleNamespace(name='INBOX'), SimpleNamespace(name='Archive')]

    def discover_since(self, folder, **kwargs):
        self.calls.append((folder, kwargs))
        if self.discovery_error:
            raise OSError('synthetic search failure')
        return [SimpleNamespace(folder=folder, uid=i, uidvalidity=42) for i in range(len(self.mails))]

    def fetch_uid(self, folder, uid, validity):
        assert validity == 42
        if self.fetch_error:
            raise OSError('synthetic read failure')
        return self.mails[uid]


def sources(reader):
    @contextmanager
    def open_reader():
        yield reader
    return [('Postfach', open_reader)]


def stored_mail(mail=None, at=NOW):
    return SnapshotMail(received_at=at, source='Postfach / Archive',
                        raw=base64.b64encode((mail or message()).as_bytes()).decode())


def test_search_uses_received_date_exact_sender_all_folders_and_keeps_originals():
    mail = message()
    mail.add_attachment(b'original\x00', maintype='application', subtype='octet-stream', filename='data.bin')
    reader = Reader([
        fetched(mail, at=NOW, oversized_attachments=()),
        fetched(message('sender@example.test.evil'), oversized_attachments=()),
        fetched(message('Display <other@example.test>'), oversized_attachments=()),
        fetched(message('sender@example.test, second@example.test'), oversized_attachments=()),
        fetched(message(), at=NOW - timedelta(seconds=1), oversized_attachments=()),
        fetched(message(), at=NOW + timedelta(hours=2), oversized_attachments=(('missing', 'application/pdf', 100),)),
    ])
    state = snapshot()
    collect(state, NOW, PdfReportSettings(), sources(reader))
    assert len(state.mails) == 4 and state.attachments == 2
    assert state.mails[0].received_at == NOW and state.mails[-1].received_at.hour == 2
    assert base64.b64decode(state.mails[0].raw) == mail.as_bytes()
    assert state.sources == ['Postfach', 'Postfach / INBOX', 'Postfach / Archive']
    assert len(state.warnings) == 2
    assert [folder for folder, _ in reader.calls] == ['INBOX', 'Archive']
    assert all(call['historical_start'] == NOW and 'after_uid' not in call for _, call in reader.calls)


@pytest.mark.parametrize('reader', [Reader(folder_error=True), Reader(discovery_error=True), Reader(fetch_error=True,
                        mails=[fetched(oversized_attachments=())])])
def test_source_failures_are_reported_without_mail_or_exception_text(reader):
    state = snapshot()
    collect(state, NOW, PdfReportSettings(), sources(reader))
    assert state.warnings and 'synthetic' not in str(state.warnings)


def test_imported_old_messages_with_new_uids_cannot_hide_matching_mail():
    # Regression: IMAP SINCE has day precision. A bounded UID window before the
    # exact INTERNALDATE filter hid both eligible messages behind recent imports.
    class ImportedReader(ImapReader):
        def __init__(self):
            self.account_id, self.logger = '0' * 24, NullLogger()
            self.fetched = []
            self.dates = {1: NOW, 2: NOW + timedelta(hours=1),
                          3: NOW - timedelta(hours=1), 4: NOW - timedelta(hours=1)}

        def _operation(self, _name, operation): return operation()
        def _select_generation(self, *_): return 42
        def _search_uids(self, *_): return [b'1', b'2', b'3', b'4']
        def _internal_dates(self, selected): return [(int(uid), self.dates[int(uid)]) for uid in selected]
        def list_folders(self): return [ListedMailbox('INBOX', frozenset())]
        def fetch_uid(self, folder, uid, validity):
            self.fetched.append(uid)
            return FetchedMail(folder, validity, uid, message().as_bytes(), received_at=self.dates[uid])

    reader = ImportedReader()
    state = snapshot()
    collect(state, NOW, PdfReportSettings(max_messages=2), sources(reader))
    assert reader.fetched == [1, 2]
    assert len(state.mails) == 2 and not state.warnings


@pytest.mark.parametrize('limits,times', [({'max_messages': 1}, [0, 0, 0]),
                                         ({'max_bytes': 1000}, [0, 0]),
                                         ({'timeout_seconds': 1}, [0, 2])])
def test_scan_limits_fail_explicitly(limits, times):
    reader = Reader([fetched(oversized_attachments=()), fetched(uid=2, oversized_attachments=())])
    clock = iter(times)
    with pytest.raises(OverflowError):
        collect(snapshot(), NOW, PdfReportSettings(**limits), sources(reader), lambda: next(clock, times[-1]))


def test_search_deadline_also_limits_empty_folders():
    reader = Reader()
    clock = iter([0, 0, 2])
    with pytest.raises(OverflowError):
        collect(snapshot(), NOW, PdfReportSettings(timeout_seconds=1), sources(reader), lambda: next(clock, 2))


def test_web_search_limit_returns_actionable_error_without_partial_snapshot(site):
    browser = Browser(site)
    token = site.auth._new_session('browser')
    browser.cookies['mh_session'] = token
    actor = site.auth.authenticate(token)
    service = site.site.pdf_reports.service
    service.settings = PdfReportSettings(max_bytes=1000)
    service.sources = lambda: sources(Reader([fetched(oversized_attachments=())]))
    response = browser.request('POST', BASE, {'csrf': site.auth.csrf_token(actor.id), 'key': 'a' * 32,
                                             'sender': 'sender@example.test', 'since': '2026-12-09'})
    assert response.status == 409 and b'Grenzen' in response.body
    assert not site.auth.store.names(PREFIX)


def test_pdf_content_unicode_passive_pages_and_exact_attachment_bytes():
    pdf = PdfWriter()
    page = pdf.add_blank_page(100, 100)
    page[NameObject('/AA')] = DictionaryObject({NameObject('/O'): DictionaryObject({
        NameObject('/S'): NameObject('/JavaScript'), NameObject('/JS'): TextStringObject('alert(1)')})})
    page[NameObject('/Annots')] = ArrayObject([DictionaryObject({NameObject('/Subtype'): NameObject('/Link')})])
    original_pdf = io.BytesIO()
    pdf.write(original_pdf)
    image = io.BytesIO()
    Image.new('RGB', (40, 30), 'red').save(image, format='PNG')
    mail = message()
    originals = {'../p.pdf': ('application', 'pdf', original_pdf.getvalue()),
                 'image.png': ('image', 'png', image.getvalue()),
                 'notes.txt': ('text', 'plain', b'attachment text'),
                 'original.bin': ('application', 'octet-stream', b'\x00\x01original'),
                 'broken.pdf': ('application', 'pdf', b'broken-pdf')}
    for name, (main, sub, data) in originals.items():
        mail.add_attachment(data, maintype=main, subtype=sub, filename=name)
    result = render(snapshot(mails=[stored_mail(mail)], warnings=['unreachable source']), 100)
    reader = PdfReader(io.BytesIO(result))
    text = '\n'.join(page.extract_text() for page in reader.pages)
    for expected in ['Inhaltsverzeichnis', 'Vollständiger Text äöü', 'Erste Zeile', 'Zweite Zeile', 'attachment text',
                     'Unvollständiger Bericht', 'Nur als Originaldatei', 'Seitendarstellung fehlgeschlagen']:
        assert expected in text
    assert reader.attachments['mail-1.eml'][0] == mail.as_bytes()
    for number, (name, (_, _, data)) in enumerate(originals.items(), 1):
        safe = name.replace('/', '_')
        assert reader.attachments[f'1-{number}-{safe}'][0] == data
    assert reader.outline and '/OpenAction' not in reader.trailer['/Root']
    assert all('/AA' not in page and '/Annots' not in page for page in reader.pages)


def test_pdf_html_never_fetches_resources_and_original_covers_missing_glyphs():
    mail = message(subject='漢字')
    mail.set_content('<p>HTML content</p><script>hidden secret</script><img src="https://example.test/x">',
                     subtype='html')
    result = PdfReader(io.BytesIO(render(snapshot(mails=[stored_mail(mail)]), 50)))
    text = '\n'.join(page.extract_text() for page in result.pages)
    assert 'HTML content' in text and 'hidden secret' not in text and 'Einige Schriftzeichen' in text
    assert result.attachments['mail-1.eml'][0] == mail.as_bytes()


def test_html_without_final_newline_keeps_text_before_an_incomplete_entity():
    # Regression: HTMLParser buffers an incomplete final entity, including preceding text,
    # until close(). Missing close() silently produced an empty message body here.
    mail = EmailMessage()
    mail.set_type('text/html')
    mail.set_payload('complete ending &amp')
    assert _body(mail) == 'complete ending &'


def test_unnamed_inline_calendar_is_kept_as_an_original_attachment():
    # Non-body MIME data may omit both a filename and Content-Disposition.
    part = EmailMessage()
    part.set_type('text/calendar')
    part.set_payload('BEGIN:VCALENDAR\nEND:VCALENDAR')
    assert attachments(part) == [part]


def test_forwarded_email_without_attachment_headers_is_preserved_as_a_file():
    part = EmailMessage()
    part.set_type('message/rfc822')
    part.set_payload([message()])
    assert attachments(part) == [part]
    assert b'From: Test' in _payload(part)


def test_unknown_charset_missing_body_and_attached_message_are_preserved():
    mail = EmailMessage()
    mail.set_payload(b'unknown charset text', charset='utf-8')
    mail.set_param('charset', 'unknown-charset')
    assert 'unknown charset text' in _body(mail)
    mail.set_type('application/octet-stream')
    assert 'Kein darstellbarer' in _body(mail)
    outer = message()
    outer.add_attachment(message(), filename='forward.eml')
    parts = attachments(outer)
    assert len(parts) == 1 and b'From: Test' in _payload(parts[0])
    result = PdfReader(io.BytesIO(render(snapshot(mails=[stored_mail(outer)]), 50)))
    assert b'From: Test' in result.attachments['1-1-forward.eml'][0]
    plain = EmailMessage()
    plain.set_payload('not encoded')
    assert _payload(plain) == b'not encoded'
    assert _payload(EmailMessage()) == b''
    inline = EmailMessage()
    inline.set_content(b'inline binary', maintype='image', subtype='png')
    assert attachments(inline) == [inline]


def test_encrypted_pdf_and_image_limits_keep_original_and_warn(monkeypatch):
    pages = Pages(100)
    part = EmailMessage()
    part.set_type('application/pdf')
    assert 'fehlgeschlagen' in _attachment(pages, part, b'')
    encrypted = PdfWriter()
    encrypted.add_blank_page(10, 10)
    encrypted.encrypt('synthetic')
    output = io.BytesIO()
    encrypted.write(output)
    assert 'fehlgeschlagen' in _attachment(pages, part, output.getvalue())
    part.set_type('image/gif')
    image = io.BytesIO()
    frames = [Image.new('RGB', (10, 10), color) for color in ('red', 'blue')]
    frames[0].save(image, 'GIF', save_all=True, append_images=frames[1:])
    assert 'fehlgeschlagen' in _attachment(pages, part, image.getvalue())
    class Huge:
        width, height = 5000, 5000
        def __enter__(self): return self
        def __exit__(self, *_): pass
    monkeypatch.setattr('mailhelp.reports.render.Image.open', lambda _: Huge())
    assert 'fehlgeschlagen' in _attachment(pages, part, b'image')
    with pytest.raises(ValueError):
        Pages(1).text(['x\n' * 100])
    assert Pages(10).wrap('') == ['']


def test_service_lifecycle_snapshot_restart_download_and_expiry(auth):
    service = PdfReports(auth, 'Europe/Berlin')
    token = auth._new_session('browser')
    actor = auth.authenticate(token).id
    reader = Reader([fetched(at=NOW - timedelta(hours=1), oversized_attachments=())])
    service.sources = lambda: sources(reader)
    snap = service.search(actor, 'sender@example.test', '2026-12-09', 'b' * 32)
    assert reader.calls[0][1]['historical_start'].utcoffset() == timedelta(hours=1)
    assert len(snap.mails) == 2  # both folders, received exactly at local midnight
    assert service.search(actor, snap.sender, snap.since, 'b' * 32) == snap
    with pytest.raises(ValueError, match='key conflict'):
        service.search(actor, 'other@example.test', snap.since, 'b' * 32)
    built = service.build(actor, snap.id, 1)
    assert base64.b64decode(built.pdf).startswith(b'%PDF-')
    assert service.build(actor, snap.id, 1).pdf == built.pdf
    restarted = PdfReports(auth, 'Europe/Berlin')
    assert restarted.load(snap.id, actor).pdf == built.pdf
    with pytest.raises(PermissionError):
        service.load(snap.id, 'other')
    auth.instance = 'foreign'
    with pytest.raises(PermissionError):
        service.load(snap.id, actor)
    auth.instance = None
    auth.clock_.now += timedelta(minutes=30)
    service.cleanup()
    with pytest.raises(PermissionError):
        service.load(snap.id, actor)
    assert not auth.store.names(PREFIX)


@pytest.mark.parametrize('sender,since,key', [('Display <sender@example.test>', '2026-12-09', 'a' * 32),
                                           ('x' * 255 + '@host', '2026-12-09', 'a' * 32),
                                           ('sender@example.test', 'invalid', 'a' * 32),
                                           ('sender@example.test', '2026-12-09', 'bad')])
def test_service_rejects_bad_inputs(auth, sender, since, key):
    with pytest.raises(ValueError):
        PdfReports(auth, 'UTC').search('actor', sender, since, key)


def test_service_failures_empty_limits_and_authorization(auth, monkeypatch):
    service = PdfReports(auth, 'UTC')
    token = auth._new_session('browser')
    actor = auth.authenticate(token).id
    with pytest.raises(ValueError, match='id'):
        service.load('../outside', actor)
    with pytest.raises(PermissionError):
        service.search('revoked', 'sender@example.test', '2026-12-09', 'a' * 32)
    service._work.acquire()
    with pytest.raises(RuntimeError):
        service.search(actor, 'sender@example.test', '2026-12-09', 'a' * 32)
    with pytest.raises(RuntimeError):
        service.build(actor, 'a' * 32, 1)
    service._work.release()
    snap = service.search(actor, 'sender@example.test', '2026-12-09', 'a' * 32)
    assert snap.warnings == ['IMAP'] and not snap.mails
    with pytest.raises(ValueError, match='version'):
        service.build(actor, snap.id, 2)
    with pytest.raises(ValueError, match='empty'):
        service.build(actor, snap.id, 1)
    # Revocation during mailbox I/O must prevent the later local commit.
    def revoke(*_):
        auth.revoke(actor)
    monkeypatch.setattr('mailhelp.reports.service.collect', revoke)
    with pytest.raises(PermissionError):
        service.search(actor, 'sender@example.test', '2026-12-09', 'b' * 32)
    assert len(auth.store.names(PREFIX)) == 1


@pytest.mark.parametrize('output', [b'not a PDF', b'%PDF-' + b'x' * 6001])
def test_converter_output_is_bounded_and_revalidated(auth, monkeypatch, output):
    service = PdfReports(auth, 'UTC')
    service.settings = PdfReportSettings(max_bytes=1000)
    token = auth._new_session('browser')
    actor = auth.authenticate(token).id
    snap = snapshot(mails=[stored_mail()])
    snap.owner, snap.expires_at = actor, auth.clock() + timedelta(minutes=30)
    auth.store.save(PREFIX + snap.id, snap.model_dump(mode='json'))
    monkeypatch.setattr('mailhelp.reports.service.subprocess.run', lambda *_args, **_kw: SimpleNamespace(stdout=output))
    with pytest.raises(ValueError, match='output limit'):
        service.build(actor, snap.id, 1)
    assert not service.load(snap.id, actor).pdf
    def revoke(*_args, **_kw):
        auth.revoke(actor)
        return SimpleNamespace(stdout=b'%PDF-good')
    monkeypatch.setattr('mailhelp.reports.service.subprocess.run', revoke)
    with pytest.raises(PermissionError):
        service.build(actor, snap.id, 1)
    assert not auth.store.load(PREFIX + snap.id)['pdf']


def test_worker_entrypoint_uses_json_stdin_pdf_stdout_and_locale(monkeypatch):
    runpy.run_module('mailhelp.reports.worker', run_name='worker-import')
    stdin = SimpleNamespace(buffer=io.BytesIO(snapshot(mails=[stored_mail()]).model_dump_json().encode()))
    stdout = SimpleNamespace(buffer=io.BytesIO())
    monkeypatch.setattr('sys.stdin', stdin)
    monkeypatch.setattr('sys.stdout', stdout)
    monkeypatch.setattr('sys.argv', ['worker', '100', 'en'])
    runpy.run_module('mailhelp.reports', run_name='__main__')
    reader = PdfReader(io.BytesIO(stdout.buffer.getvalue()))
    assert 'Email report' in reader.pages[0].extract_text()


def test_conversion_failure_can_be_retried_without_changing_snapshot(auth, monkeypatch):
    service = PdfReports(auth, 'UTC')
    actor = auth.authenticate(auth._new_session('browser')).id
    snap = snapshot(mails=[stored_mail()])
    snap.owner, snap.expires_at = actor, auth.clock() + timedelta(minutes=30)
    auth.store.save(PREFIX + snap.id, snap.model_dump(mode='json'))
    real_run = subprocess.run
    def timeout(*_args, **kwargs):
        assert kwargs['timeout'] == 120 and kwargs['stderr'] == subprocess.DEVNULL
        assert snap.id.encode() in kwargs['input']
        raise subprocess.TimeoutExpired('synthetic converter', 120)
    monkeypatch.setattr('mailhelp.reports.service.subprocess.run', timeout)
    with pytest.raises(subprocess.TimeoutExpired):
        service.build(actor, snap.id, 1)
    assert not service.load(snap.id, actor).pdf
    monkeypatch.setattr('mailhelp.reports.service.subprocess.run', real_run)
    assert service.build(actor, snap.id, 1).pdf


def test_runtime_connects_every_enabled_mailbox_to_pdf_reports(web, tmp_path, monkeypatch):
    from pydantic import SecretStr

    from mailhelp.config import ImapCredentials, Secrets
    from mailhelp.runtime.experience import ExperienceRuntime
    from tests.fakes.shared_application import Log, settings
    cfg = settings(tmp_path)
    cfg.web.enabled, cfg.telegram.enabled = True, False
    cfg.daily_briefing.include_calendar = cfg.daily_briefing.include_tasks = False
    app = SimpleNamespace(settings=cfg, store=web.store, logger=Log(), calendar=None, todoist=None,
                          telegram=SimpleNamespace(send=lambda *_: None))
    secrets = Secrets.model_construct(imap={1: ImapCredentials(username='synthetic@example.test',
                                                              password=SecretStr('synthetic'))})
    opened, closed = [], []
    class Connection:
        def __init__(self, *_args, **kwargs): opened.append(kwargs)
        def close(self): closed.append(True)
    monkeypatch.setattr('mailhelp.mailbox.session.ImapReader', Connection)
    runtime = ExperienceRuntime(app, SimpleNamespace(site=web.site, auth=web.auth), secrets)
    configured = web.site.pdf_reports.service.sources()
    assert len(configured) == len(cfg.imap.enabled_mailboxes())
    with configured[0][1]() as reader:
        assert isinstance(reader, Connection)
    assert len(opened) == 1 and closed == [True]
    cfg.web.pdf_reports.retention_minutes = 2
    runtime.tick()
    assert web.site.pdf_reports.service.settings.retention_minutes == 2


def test_web_report_search_preview_build_download_and_permissions(site, monkeypatch):
    auth = site.auth
    auth.enter_customer_mode('sample')
    browser = Browser(site)
    token = auth._new_session('customer', 'customer')
    browser.cookies['mh_session'] = token
    actor = auth.authenticate(token)
    site.site.refresh_overview()
    page = browser.request('GET', BASE)
    assert page.status == 200 and b'type="email"' in page.body and b'type="date"' in page.body
    assert b'absender-pdf' in browser.request('GET', '/berichte').body
    assert browser.request('POST', BASE, {}).status == 403
    csrf = auth.csrf_token(actor.id)
    form = {'sender': 'sender@example.test', 'since': '2026-12-09', 'key': 'a' * 32, 'csrf': csrf}
    assert browser.request('POST', BASE, {**form, 'since': 'bad'}).status == 409
    service = site.site.pdf_reports.service
    assert browser.request('GET', BASE + '/' + 'f' * 32).status == 404
    assert browser.request('GET', BASE + '/' + 'f' * 32 + '/download.pdf').status == 404
    response = browser.request('POST', BASE, form)
    path = response.headers['Location']
    preview = browser.request('GET', path)
    assert b'Keine passenden' in preview.body and b'Unvollst' in preview.body
    assert browser.request('GET', path + '/download.pdf').status == 409
    assert browser.request('POST', path, {'csrf': csrf, 'version': 'bad'}).status == 409
    snap = service.load(path.rsplit('/', 1)[1], actor.id)
    snap.mails = [stored_mail()]
    snap.warnings = []
    auth.store.save(PREFIX + snap.id, snap.model_dump(mode='json'))
    assert b'PDF-Bericht erstellen' in browser.request('GET', path).body
    assert browser.request('POST', path, {'csrf': csrf, 'version': '1'}).status == 303
    assert b'PDF herunterladen' in browser.request('GET', path).body
    download = browser.request('GET', path + '/download.pdf')
    assert download.status == 200 and download.content_type == 'application/pdf'
    assert download.body.startswith(b'%PDF-') and download.cache == 'no-store'
    assert 'attachment' in download.headers['Content-Disposition']
    monkeypatch.setattr(subprocess, "run", lambda *a, **kw: pytest.fail("download repeated conversion"))
    with ThreadPoolExecutor(max_workers=2) as pool:
        downloads = [pool.submit(browser.request, "GET", path + "/download.pdf") for _ in range(2)]
        assert all(result.result(timeout=10).body == download.body for result in downloads)
    other = Browser(site)
    other.cookies['mh_session'] = auth._new_session('other customer', 'customer')
    assert other.request('GET', path).status == 404
    assert other.request('GET', path + '/download.pdf').status == 404
    auth.revoke(actor.id)
    assert browser.request('GET', path + '/download.pdf').status == 303
    assert 'Erste Zeile' not in str(site.logger.events)


class VanishingMail(Reader):
    def __init__(self, error):
        super().__init__()
        self.error = error
        self.originals = {uid: fetched(message(subject=f"UID-{uid}"), uid=uid, oversized_attachments=())
                          for uid in (1, 3, 4)}

    def discover_since(self, folder, **kwargs):
        return [SimpleNamespace(folder=folder, uid=i, uidvalidity=42)
                for i in ((1, 2, 3) if folder == "INBOX" else (4,))]

    def fetch_uid(self, folder, uid, validity):
        assert validity == 42
        self.calls.append(uid)
        if uid == 2:
            raise self.error
        return self.originals[uid]


def test_preview_and_pdf_keep_later_originals_after_confirmed_deletion(site):
    reader = VanishingMail(MessageNotFound())
    service = site.site.pdf_reports.service
    service.sources = lambda: sources(reader)
    site.auth.enter_customer_mode("sample")
    browser = Browser(site)
    token = site.auth._new_session("customer", "customer")
    browser.cookies["mh_session"] = token
    actor = site.auth.authenticate(token).id
    snap = service.search(actor, "sender@example.test", "2026-12-09", "e" * 32)
    assert reader.calls == [1, 2, 3, 4]
    assert snap.warnings == ["Postfach / INBOX / 2"]
    expected = [reader.originals[i].raw for i in (4, 1, 3)]  # sorted by source
    assert [base64.b64decode(m.raw) for m in snap.mails] == expected
    preview = browser.request("GET", BASE + "/" + snap.id)
    assert preview.status == 200 and b"3 E-Mails" in preview.body and snap.warnings[0].encode() in preview.body
    pdf = PdfReader(io.BytesIO(render(snap, 100)))
    text = "\n".join(page.extract_text() for page in pdf.pages)
    assert "Unvollständiger Bericht" in text and "UID-1" in text and "UID-3" in text
    assert [pdf.attachments[f"mail-{n}.eml"][0] for n in range(1, 4)] == expected


@pytest.mark.parametrize("error", [UIDValidityChanged("INBOX", 42, 43), OSError(), TimeoutError(), ValueError()])
def test_uncertain_folder_stops_before_next_uid_but_archive_remains_readable(error):
    state, reader = snapshot(), VanishingMail(error)
    collect(state, NOW, PdfReportSettings(), sources(reader))
    assert reader.calls == [1, 2, 4] and state.warnings == ["Postfach / INBOX"]
    assert len(state.mails) == 2


def test_disappeared_uid_still_counts_towards_scan_limit():
    reader = VanishingMail(MessageNotFound())
    with pytest.raises(OverflowError, match="limit"):
        collect(snapshot(), NOW, PdfReportSettings(max_messages=2), sources(reader))
    assert reader.calls == [1, 2]


def test_expired_pdf_cannot_reappear_when_conversion_finishes(auth, monkeypatch):
    service = PdfReports(auth, "UTC")
    owner, other = (auth.authenticate(auth._new_session(name)).id for name in ("owner", "other"))
    service.sources = lambda: sources(Reader([fetched(oversized_attachments=())]))
    snap = service.search(owner, "sender@example.test", "2026-12-09", "a" * 32)
    started, release = Event(), Event()

    def convert(*args, **kwargs):
        started.set()
        assert release.wait(10)
        return SimpleNamespace(stdout=b"%PDF-synthetic")

    monkeypatch.setattr(subprocess, "run", convert)
    with ThreadPoolExecutor(max_workers=4) as pool:
        building = pool.submit(service.build, owner, snap.id, 1)
        try:
            assert started.wait(10)
            assert not service.load(snap.id, owner).pdf
            with pytest.raises(PermissionError):
                service.load(snap.id, other)
            auth.clock_.now = snap.expires_at
            cleanup = pool.submit(service.cleanup)
            loads = [pool.submit(service.load, snap.id, actor) for actor in (owner, other)]
            for load in loads:
                with pytest.raises(PermissionError):
                    load.result(timeout=10)
            cleanup.result(timeout=10)
        finally:
            release.set()
        with pytest.raises(PermissionError):
            building.result(timeout=10)
    assert not auth.store.names(PREFIX)
