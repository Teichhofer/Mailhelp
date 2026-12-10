"""9.6: one-use invitation capabilities, authorization, replays and interrupted writes."""
from __future__ import annotations

import re
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

import pytest

from mailhelp.runtime.web_password import WebPassword
from mailhelp.web.auth import FAILURE_LIMIT, PairingLimited, PairingRefused, WebAuth
from mailhelp.web.invitation_site import MANAGE, REDEEM
from mailhelp.web.invitations import STATE, CustomerInvitations
from tests.fakes.initial_harness import initial  # noqa: F401
from tests.fakes.shared_web_auth import Browser


def operator(auth):
    auth.enter_customer_mode("sample")
    token = auth._new_session("operator", "operator")
    return auth.authenticate(token)


def test_link_is_one_use_bound_to_customer_role_and_contains_no_persisted_secret(auth):
    actor = operator(auth)
    service = CustomerInvitations(auth)
    token = service.change(actor.id, 0, 'a' * 32)
    state = service.state()
    assert token not in state.model_dump_json()
    assert state.version == 1 and state.items[0].instance == "sample"
    assert service.change(actor.id, 0, 'a' * 32) is None
    with pytest.raises(ValueError, match="key conflict"):
        service.change(actor.id, 1, 'a' * 32, state.items[0].id)
    with pytest.raises(ValueError, match="version"):
        service.change(actor.id, 0, 'b' * 32)
    with pytest.raises(ValueError, match="key"):
        service.change(actor.id, 1, 'invalid')
    restarted = WebAuth(auth.store, "s" * 40, 30, lambda _: None, auth.clock)
    restarted.enter_customer_mode("sample")
    login = CustomerInvitations(restarted).redeem(token, "customer")
    session = restarted.authenticate(login)
    assert session.role == "customer" and session.instance == "sample"
    assert not restarted.is_operator(session)
    with pytest.raises(PairingRefused):
        service.redeem(token, "again")
    with pytest.raises(PermissionError):
        service.change(session.id, 2, 'c' * 32)
    auth.revoke(actor.id)
    with pytest.raises(PermissionError):
        service.change(actor.id, 2, 'c' * 32)


def test_customer_mode_required_expiry_and_revocation(auth):
    token = auth._new_session("selfhost")
    service = CustomerInvitations(auth)
    with pytest.raises(PermissionError):
        service.change(auth.authenticate(token).id, 0, 'a' * 32)
    actor = operator(auth)
    invitation = service.change(actor.id, 0, 'a' * 32)
    with pytest.raises(ValueError, match="invitation"):
        service.change(actor.id, 1, 'b' * 32, 'f' * 32)
    service.change(actor.id, 1, 'b' * 32, service.state().items[0].id)
    assert service.state().items[0].status == "revoked"
    with pytest.raises(PairingRefused):
        service.redeem(invitation, "bad")
    with pytest.raises(ValueError):
        service.change(actor.id, 2, 'c' * 32, service.state().items[0].id)
    invitation = service.change(actor.id, 2, 'c' * 32)
    auth.clock_.now += timedelta(minutes=10)
    with pytest.raises(PairingRefused):
        service.redeem(invitation, "expired")
    service.change(actor.id, 3, 'd' * 32)
    assert len(service.state().items) == 1
    assert len(service.state().receipts) == 1
    auth.instance = "other"
    with pytest.raises(PairingRefused):
        service.redeem(invitation, "foreign")


def test_limits_do_not_leak_valid_tokens(auth):
    actor = operator(auth)
    service = CustomerInvitations(auth)
    tokens = [service.change(actor.id, index, f'{index:032x}') for index in range(20)]
    with pytest.raises(PairingLimited):
        service.change(actor.id, 20, 'f' * 32)
    for _ in range(FAILURE_LIMIT):
        with pytest.raises(PairingRefused):
            service.redeem("wrong", "bad")
    with pytest.raises(PairingLimited):
        service.redeem(tokens[0], "valid but locked")
    auth.clock_.now += timedelta(hours=1)
    assert service.change(actor.id, 20, 'e' * 32)


def test_receipt_capacity_is_bounded(auth):
    actor = operator(auth)
    service = CustomerInvitations(auth)
    state = service.state()
    state.receipts = {str(n): "create" for n in range(1000)}
    state.receipt_expiry = {str(n): auth.clock() + timedelta(minutes=1) for n in range(1000)}
    auth.store.save(STATE, state.model_dump(mode="json"))
    with pytest.raises(PairingLimited):
        service.change(actor.id, 0, 'a' * 32)


def test_parallel_redemption_and_crash_before_session_write_fail_closed(auth, monkeypatch):
    actor = operator(auth)
    service = CustomerInvitations(auth)
    invitation = service.change(actor.id, 0, 'a' * 32)

    def redeem():
        try:
            return service.redeem(invitation, "one")
        except PairingRefused:
            return None

    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(lambda _: redeem(), range(2)))
    assert sum(value is not None for value in results) == 1
    invitation = service.change(actor.id, 2, 'b' * 32)
    def fail(*_args):
        raise OSError("synthetic disk error")
    monkeypatch.setattr(auth, "_new_session", fail)
    with pytest.raises(OSError):
        service.redeem(invitation, "interrupted")
    with pytest.raises(PairingRefused):
        service.redeem(invitation, "retry")


def test_web_invitation_flow_and_operator_only_management(site):
    auth = site.auth
    actor = operator(auth)
    admin = Browser(site)
    admin.cookies['mh_session'] = next_token = auth._new_session("admin", "operator")
    session = auth.authenticate(next_token)
    page = admin.request("GET", MANAGE)
    assert page.status == 200 and b'Kundeneinladung erstellen' in page.body
    assert b'kundeneinladungen' in admin.request("GET", "/geraete").body
    assert admin.request("POST", MANAGE, {}).status == 403
    form = {'csrf': auth.csrf_token(session.id), 'version': '0', 'key': 'a' * 32}
    result = admin.request("POST", MANAGE, form)
    assert result.status == 200
    invitation = re.search(rb'#token=([^"<]+)', result.body).group(1).decode()
    assert result.cache == "no-store"
    assert dict(result.all_headers())["Referrer-Policy"] == "no-referrer"
    assert admin.request("POST", MANAGE, form).status == 303
    assert admin.request("GET", MANAGE).status == 200  # pending revoke form
    assert admin.request("POST", MANAGE, {**form, 'key': 'b' * 32, 'version': 'bad'}).status == 409
    visitor = Browser(site)
    login = visitor.request("GET", "/anmelden").body.decode()
    assert "Mit Einladung anmelden" in login and "Betreiber- und Selbsthosting-Hilfe" in login
    assert visitor.request("POST", REDEEM, {'token': invitation}).status == 403
    page = visitor.request("GET", REDEEM)
    assert b'sample' in page.body and b'/static/invitation.js' in page.body
    csrf = auth.csrf_token('pair:' + visitor.cookies['mh_pair'])
    assert visitor.request("POST", REDEEM, {'token': invitation, 'csrf': 'wrong'}).status == 403
    assert visitor.request("POST", REDEEM, {'token': invitation, 'csrf': csrf}).status == 303
    customer = auth.authenticate(visitor.cookies['mh_session'])
    assert customer.role == "customer" and customer.instance == "sample"
    assert admin.request("GET", MANAGE).status == 200  # used invitation has no revoke form
    assert visitor.request("GET", MANAGE).status == 403
    assert visitor.request("POST", MANAGE, form).status == 403
    assert b'kundeneinladungen' not in visitor.request("GET", "/geraete").body
    assert visitor.request("POST", REDEEM, {'token': invitation, 'csrf': csrf}).status == 303  # no pair cookie
    visitor.request("GET", REDEEM)
    csrf = auth.csrf_token('pair:' + visitor.cookies['mh_pair'])
    assert visitor.request("POST", REDEEM, {'token': invitation, 'csrf': csrf}).status == 429
    assert invitation not in str(site.logger.events)
    assert actor.role == "operator"


def test_selfhost_management_and_bad_query_and_revoked_actor(site, monkeypatch):
    auth = site.auth
    admin = Browser(site)
    token = auth._new_session("selfhost")
    admin.cookies['mh_session'] = token
    assert admin.request("GET", MANAGE).status == 404
    page = admin.request("GET", REDEEM + '?a=1&b=2&c=3')
    assert page.status == 200
    actor = operator(auth)
    with pytest.raises(PairingRefused):
        CustomerInvitations(auth).redeem('not valid', 'device')
    monkeypatch.setattr(site.site.invitations.service, 'change', lambda *_: (_ for _ in ()).throw(PermissionError()))
    response = site.site.invitations.change(None, actor, {'version': '1'})
    assert response.status == 403


def test_customer_login_with_password_and_bad_pair_code(site):
    operator(site.auth)
    WebPassword(site.auth.store).set('synthetic-password-long', 0, lambda: True)
    browser = Browser(site)
    csrf = browser.csrf()
    assert b'/anmelden/passwort' in browser.request('GET', '/anmelden').body
    browser.request('POST', '/anmelden/code', {'csrf': csrf})
    assert browser.request('POST', '/anmelden', {'csrf': csrf, 'code': 'bad'}).status == 200


def test_initial_setup_invitation_routes_and_operator_guard(initial):
    auth = initial.auth
    operator(auth)
    admin = Browser(initial.app)
    admin.cookies['mh_session'] = auth._new_session("admin", "operator")
    session = auth.authenticate(admin.cookies['mh_session'])
    visitor = Browser(initial.app)
    assert b'Mit Einladung anmelden' in visitor.request('GET', '/anmelden').body
    assert visitor.request('GET', REDEEM).status == 200
    assert visitor.request('GET', MANAGE).status == 303
    assert admin.request('GET', MANAGE).status == 200
    form = {'csrf': auth.csrf_token(session.id), 'version': '0', 'key': 'a' * 32}
    assert admin.request('POST', MANAGE, {**form, 'csrf': 'wrong'}).status == 403
    result = admin.request('POST', MANAGE, form)
    assert b'http://127.0.0.1:8765/anmelden/einladung#token=' in result.body
    invitation = re.search(rb'#token=([^"<]+)', result.body).group(1).decode()
    csrf = auth.csrf_token('pair:' + visitor.cookies['mh_pair'])
    assert visitor.request('POST', REDEEM, {'token': invitation, 'csrf': csrf}).status == 303
    assert visitor.request('GET', '/einrichtung/start').status == 200
    assert visitor.request('GET', MANAGE).status == 403
    assert visitor.request('POST', MANAGE, form).status == 403
    form.update(version='2', key='b' * 32)
    assert admin.request('POST', MANAGE, form).status == 200
    form.update(version='3', key='c' * 32, revoke=CustomerInvitations(auth).state().items[-1].id)
    assert admin.request('POST', MANAGE, form).status == 303
    auth.revoke(session.id)
    assert admin.request('GET', MANAGE).status == 303
