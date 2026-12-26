"""One invitation, a personal search, an outstanding download and a second customer."""
import io
import re
from zipfile import ZipFile

from mailhelp.persistence.storage import JsonStore
from mailhelp.web.invitation_site import MANAGE, REDEEM
from tests.fakes.customer_mode import session_of, signed_in
from tests.fakes.shared_web_actions import Web
from tests.fakes.shared_web_actions import web as web
from tests.fakes.shared_web_auth import Browser
from tests.scenarios.web_scenario import save_mail
from tests.web.test_privacy_109 import form, post
from tests.web.test_saved_searches_107 import save


def test_invitation_search_and_revocation(web, tmp_path):
    web.auth.enter_customer_mode("first")
    admin = signed_in(web, "operator")
    fields = dict(csrf=web.auth.csrf_token(session_of(web, admin).id), version="0", key="a" * 32)
    invitation = re.search(rb'#token=([^"<]+)', admin.request("POST", MANAGE, fields).body).group(1).decode()
    customer = web.browser = Browser(web.app)
    assert customer.request("GET", REDEEM).status == 200
    pair = web.auth.csrf_token("pair:" + customer.cookies["mh_pair"])
    assert customer.request("POST", REDEEM, dict(token=invitation, csrf=pair)).status == 303
    save_mail(web.store, 70, "Mailbox", "PrivateA", text="ContractA")
    url = save(customer, "q=PrivateA", "OnlyA")
    assert b"PrivateA" in customer.request("GET", url).body
    assert customer.request("GET", MANAGE).status == 403
    ticket = form(web)
    with JsonStore(tmp_path / "second") as store:
        second = Web(store)
        second.auth.enter_customer_mode("second")
        second.browser = signed_in(second, "customer")
        save_mail(store, 70, "Mailbox", "PrivateB", text="ContractB")
        assert post(second, ticket).status != 200
        with ZipFile(io.BytesIO(post(second, form(second)).body)) as archive:
            data = b"".join(archive.read(k) for k in archive.namelist())
            assert b"ContractB" in data and b"ContractA" not in data and b"OnlyA" not in data
    web.auth.revoke_all(customers_only=True)
    assert admin.request("GET", MANAGE).status == 200
    assert post(web, ticket).status != 200
    assert b"PrivateA" not in customer.request("GET", url).body
    assert not session_of(web, customer)
