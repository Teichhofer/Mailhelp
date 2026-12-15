import base64, io, re, tempfile
from pathlib import Path
from threading import Event
from urllib.parse import urlencode
from datetime import UTC, datetime
from email.message import EmailMessage
from pypdf import PdfReader
from mailhelp.app.bootstrap import create_initial
from mailhelp.config import WebSettings
from mailhelp.logging import NullLogger
from mailhelp.persistence.storage import JsonStore
from mailhelp.web.http import Request
from mailhelp.reports.models import PdfSnapshot, SnapshotMail
from mailhelp.reports.service import PdfReports, PREFIX

with tempfile.TemporaryDirectory() as directory:
    with JsonStore(Path(directory) / 'data') as store:
        server, auth, _, _ = create_initial(Path(directory), store, WebSettings(enabled=True), Event(), NullLogger())
        app = server.handler
        auth.enter_customer_mode('synthetic-instance')
        admin_token = auth._new_session('synthetic-operator', 'operator')
        actor = auth.authenticate(admin_token)
        def request(method, path, values=None, session='', pair=''):
            return app(Request(method, path, {'host':'127.0.0.1:8765',
                'content-type':'application/x-www-form-urlencoded',
                'cookie':'mh_session='+session+'; mh_pair='+pair},
                body=urlencode(values or {}).encode()))
        manage='/einstellungen/kundeneinladungen'
        redeem='/anmelden/einladung'
        assert request('GET',redeem).status == 200
        assert request('GET',manage).status == 303
        assert request('GET',manage,session=admin_token).status == 200
        values={'csrf':auth.csrf_token(actor.id),'version':'0','key':'a'*32}
        result=request('POST',manage,values,admin_token)
        invitation=re.search(rb'#token=([^"<]+)',result.body).group(1).decode()
        pair=auth.new_browser_nonce()
        assert request('POST',redeem,{'csrf':'bad','token':invitation},pair=pair).status == 403
        result=request('POST',redeem,{'csrf':auth.csrf_token('pair:'+pair),'token':invitation},pair=pair)
        customer_token=result.cookies[0].split(';')[0].split('=',1)[1]
        customer=auth.authenticate(customer_token)
        assert customer.role=='customer'
        assert request('GET',manage,session=customer_token).status == 403
        assert request('GET','/einrichtung/start',session=customer_token).status == 200
        assert request('POST',redeem,{'csrf':auth.csrf_token('pair:'+pair),'token':invitation},pair=pair).status == 429
        mail=EmailMessage()
        mail['From']='sender@example.test'; mail['To']='recipient@example.test'; mail['Subject']='Synthetic smoke'
        mail.set_content('Synthetic message body')
        original=b'Synthetic attachment content'
        mail.add_attachment(original,maintype='application',subtype='octet-stream',filename='original.bin')
        service=PdfReports(auth,'Europe/Berlin')
        state=service.search(customer.id,'sender@example.test','2026-12-10','b'*32)
        state.mails=[SnapshotMail(received_at=datetime.now(UTC),source='Synthetic mailbox',raw=base64.b64encode(mail.as_bytes()).decode())]
        state.attachments=1
        store.save(PREFIX+state.id,state.model_dump(mode='json'))
        built=service.build(customer.id,state.id,state.version)
        pdf=PdfReader(io.BytesIO(base64.b64decode(built.pdf)))
        assert pdf.pages and any(original in values for values in pdf.attachments.values())
        assert PdfReports(auth,'Europe/Berlin').load(state.id,customer.id).pdf==built.pdf
        try:
            service.load(state.id,actor.id)
        except PermissionError:
            pass
        else:
            raise AssertionError('foreign session')
        auth.revoke(customer.id)
        try:
            service.load(state.id,customer.id)
        except PermissionError:
            pass
        else:
            raise AssertionError('revoked session')
print('SYNTHETIC_INVITATION_PDF_SMOKE_OK')
