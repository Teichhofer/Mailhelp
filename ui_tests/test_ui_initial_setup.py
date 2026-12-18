"""Real-browser first-run and device-code flows; all external services are synthetic."""
from types import SimpleNamespace

import httpx
import pytest
from playwright.sync_api import expect

from checks import audit
from mailhelp.config.env_file import file_hash, set_values
from mailhelp.web.server import WebServer
from tests.fakes.initial_harness import InitialHarness


@pytest.fixture
def initial_server(tmp_path):
    h=InitialHarness(tmp_path)
    server=WebServer('127.0.0.1',0,h.app,SimpleNamespace(event=lambda *a,**kw:None))
    server.start()
    host,port=server.address
    h.app.allowed_hosts=frozenset({f'{host}:{port}'})
    h.url=f'http://{host}:{port}'
    h.code=h.auth.issue_code()
    try:
        yield h
    finally:
        server.stop()
        h.close()


def login(page,h):
    page.goto(h.url+'/einrichtung/start')
    page.get_by_label('Code aus der Mailhelp-Konsole').fill(h.code)
    page.get_by_role('button',name='Gerät koppeln',exact=True).click()
    expect(page.get_by_role('heading',name='Mailhelp einrichten: Web-Zugang und Zeitzone')).to_be_visible()


def test_initial_wizard_from_empty_directory_to_saved_configuration(page,initial_server):
    h=initial_server
    login(page,h)
    expect(page.locator('input[name="timezone"]')).to_have_value('Europe/Berlin')
    page.get_by_label('Web-Passwort (mindestens 12 Zeichen)').fill('synthetic-browser-password')
    page.get_by_role('button',name='Speichern und weiter',exact=True).click()
    page.get_by_label('E-Mail-Adresse des Postfachs', exact=True).fill('synthetic@web.de')
    page.get_by_role('button', name='Anbietereinstellungen laden', exact=True).click()
    expect(page.get_by_label('IMAP-Server', exact=True)).to_have_value('imap.web.de')
    assert h.checks.calls == []
    page.get_by_label('IMAP-Server',exact=True).fill('imap.example.test')
    page.get_by_label('IMAP_USERNAME',exact=True).fill('synthetic@example.test')
    page.get_by_label('IMAP_PASSWORD',exact=True).fill('synthetic-imap-password')
    page.get_by_role('button',name='Prüfen',exact=True).click()
    expect(page.get_by_role('combobox',name='Entwurfsordner',exact=True)).to_have_value('Entwürfe')
    page.get_by_role('button',name='Speichern und weiter',exact=True).click()
    page.get_by_label('OPENROUTER_API_KEY',exact=True).fill('synthetic-router-key')
    page.get_by_role('button',name='Prüfen',exact=True).click()
    page.get_by_role('button',name='Speichern und weiter',exact=True).click()
    for name,value in {'GOOGLE_OAUTH_CLIENT_ID':'synthetic-client','GOOGLE_OAUTH_CLIENT_SECRET':'private-secret',
                       'GOOGLE_OAUTH_REFRESH_TOKEN':'private-refresh','TODOIST_TOKEN':'private-todoist'}.items():
        page.get_by_label(name,exact=True).fill(value)
    page.get_by_role('button',name='Speichern und weiter',exact=True).click()
    expect(page.get_by_role('heading',name='Mailhelp einrichten: Abschluss')).to_be_visible()
    assert audit(page,'initial-complete-'+page.device,page.mobile)==[]
    page.get_by_role('checkbox',name='Konfiguration speichern und Normalbetrieb starten').check()
    page.get_by_role('button',name='Speichern und starten',exact=True).click()
    expect(page.get_by_role('heading',name='Einrichtung abgeschlossen')).to_be_visible()
    assert (h.directory/'config.yaml').is_file() and h.stopped.is_set()
    assert h.setup.state().status=='done' and h.checks.calls[-3:]==['imap','llm','targets']


def test_initial_wizard_manual_timezone_survives_back_navigation(page,initial_server):
    h=initial_server
    login(page,h)
    page.get_by_label('Zeitzone',exact=True).fill('UTC')
    page.get_by_label('Web-Passwort (mindestens 12 Zeichen)').fill('synthetic-browser-password')
    page.get_by_role('button',name='Speichern und weiter',exact=True).click()
    page.goto(h.url+'/einrichtung/schritt/1')
    expect(page.get_by_label('Zeitzone',exact=True)).to_have_value('UTC')
    page.get_by_role('button',name='Speichern und weiter',exact=True).click()
    expect(page.get_by_role('heading',name='Mailhelp einrichten: Postfach')).to_be_visible()


@pytest.mark.smoke
def test_initial_wizard_without_javascript(browser,initial_server):
    h=initial_server
    context=browser.new_context(java_script_enabled=False,service_workers='block')
    page=context.new_page()
    try:
        login(page,h)
        page.get_by_label('Zeitzone',exact=True).fill('UTC')
        page.get_by_label('Web-Passwort (mindestens 12 Zeichen)').fill('synthetic-password-no-js')
        page.get_by_role('button',name='Speichern und weiter',exact=True).click()
        expect(page.get_by_role('heading',name='Mailhelp einrichten: Postfach')).to_be_visible()
    finally:
        context.close()


def test_initial_microsoft_code_copy_and_playground_help(page,initial_server):
    h=initial_server
    login(page,h)
    h.advance()
    set_values(h.directory/'.env',{'MICROSOFT_CLIENT_ID':'synthetic-ms-client'},file_hash(h.directory/'.env'))
    h.oauth.transport=httpx.MockTransport(lambda r:httpx.Response(200,json={
        'device_code':'private-device','user_code':'ABCD-EFGH','verification_uri':'https://microsoft.com/devicelogin',
        'expires_in':300,'interval':5}))
    page.goto(h.url+'/auth/microsoft')
    page.get_by_role('button',name='Anmeldung starten',exact=True).click()
    identity=page.url.rsplit('/',1)[1]
    h.oauth.tick(identity)
    page.reload()
    expect(page.get_by_role('dialog',name='Microsoft-Anmeldung')).to_be_visible()
    page.context.grant_permissions(['clipboard-read','clipboard-write'])
    page.get_by_role('button',name='Code kopieren',exact=True).click()
    assert page.evaluate('navigator.clipboard.readText()')=='ABCD-EFGH'
    assert 'private-device' not in page.content()
    page.goto(h.url+'/hilfe/google-playground')
    expect(page.get_by_role('heading',name='Google OAuth 2.0 Playground',exact=True)).to_be_visible()
    expect(page.get_by_text('Use your own OAuth credentials',exact=False)).to_be_visible()
    page.collect()
    # The session gate checks complete script coverage after merging all workers.


def test_google_task_list_selection_saves_only_a_draft(page, initial_server):
    h = initial_server
    login(page, h)
    h.advance()
    calls = []

    def provider(request):
        calls.append(request)
        if request.url.host == "oauth2.googleapis.com":
            return httpx.Response(200, json={"access_token": "synthetic-access", "expires_in": 3600,
                                            "token_type": "Bearer"})
        assert request.method == "GET" and request.url.path == "/tasks/v1/users/@me/lists"
        if not request.url.params["pageToken"]:
            return httpx.Response(200, json={"items": [{"id": "first", "title": "Erste Liste"}],
                                            "nextPageToken": "second"})
        return httpx.Response(200, json={"items": [{"id": "selected", "title": "Familienaufgaben"}]})

    h.oauth.transport = httpx.MockTransport(provider)
    page.goto(h.url + "/einrichtung/schritt/4")
    page.get_by_role("link", name="Google-Tasks-Liste auswählen", exact=True).click()
    expect(page.get_by_role("heading", name="Google-Tasks-Liste auswählen", exact=True)).to_be_visible()
    page.get_by_role("combobox", name="Google-Tasks-Liste", exact=True).select_option("selected")
    assert audit(page, "google-task-lists-" + page.device, page.mobile) == []
    page.get_by_role("button", name="Als Entwurf speichern", exact=True).click()
    expect(page.get_by_role("heading", name="Mailhelp einrichten: Abschluss", exact=True)).to_be_visible()
    assert h.setup.state().config["targets"]["google_tasks_list"] == "selected"
    assert not (h.directory / "config.yaml").exists()
    assert len([r for r in calls if r.url.host == "tasks.googleapis.com"]) == 4


# 9.10.4 (Planung 9.10, AP 20): the setup shows its progress; 100 % only after every required check.
def save_step(page):
    page.get_by_role('button', name='Speichern und weiter', exact=True).click()


def test_setup_without_a_task_service_reaches_100_percent_only_after_its_checks(page, initial_server):
    h = initial_server
    login(page, h)
    progress = page.locator('#einrichtung-fortschritt')
    expect(progress).to_have_text('0 % erledigt')
    page.get_by_label('Web-Passwort (mindestens 12 Zeichen)').fill('synthetic-browser-password')
    save_step(page)
    page.get_by_label('IMAP-Server', exact=True).fill('imap.example.test')
    page.get_by_label('IMAP_USERNAME', exact=True).fill('synthetic@example.test')
    page.get_by_label('IMAP_PASSWORD', exact=True).fill('synthetic-imap-password')
    page.get_by_role('button', name='Prüfen', exact=True).click()
    expect(page.get_by_role('combobox', name='Entwurfsordner', exact=True)).to_have_value('Entwürfe')
    save_step(page)
    page.get_by_label('OPENROUTER_API_KEY', exact=True).fill('synthetic-router-key')
    save_step(page)
    page.locator('select[name="targets.task_provider"]').select_option('none')
    for name, value in {'GOOGLE_OAUTH_CLIENT_ID': 'synthetic-client', 'GOOGLE_OAUTH_CLIENT_SECRET': 'private-secret',
                        'GOOGLE_OAUTH_REFRESH_TOKEN': 'private-refresh'}.items():
        page.get_by_label(name, exact=True).fill(value)
    save_step(page)
    expect(page.get_by_role('heading', name='Mailhelp einrichten: Abschluss')).to_be_visible()
    steps = page.get_by_role('navigation', name='Einrichtungsschritte')
    expect(progress).to_have_text('57 % erledigt')  # a check before the drafts folder was chosen does not count
    expect(steps.locator('li[data-status="unchecked"]')).to_have_count(3)
    expect(steps.locator('li[aria-current="step"]')).to_contain_text('5. Abschluss')
    expect(steps).to_contain_text('Aufgaben übersprungen: kein Aufgabendienst')
    assert audit(page, 'setup-progress-' + page.device, page.mobile) == []
    page.get_by_role('button', name='Alles prüfen', exact=True).click()
    expect(progress).to_have_text('100 % erledigt')
    expect(steps.locator('li[data-status="done"]')).to_have_count(4)
    expect(page.get_by_text('Ohne Aufgabendienst werden keine Aufgaben übernommen')).to_be_visible()
