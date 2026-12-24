"""Setup forms, safe diagnostics and profiles on desktop, narrow phones and without JS."""
from types import SimpleNamespace as NS

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in


def test_mailbox_tabs_show_inheritance_and_preserve_a_local_draft(page, setup_server):
    sign_in(page, setup_server)
    for tab in ("targets", "filters", "topics", "replies", "notifications", "history"):
        page.goto(setup_server.url + "/einstellungen/postfaecher/1?tab=" + tab)
        expect(page.get_by_role("heading", name="Postfach", exact=True)).to_be_visible()
        assert audit(page, "mailbox-" + tab + "-" + page.device, page.mobile) == []
    page.goto(setup_server.url + "/einstellungen/postfaecher/1?tab=replies")
    value = page.get_by_label("Signatur, Rolle und Anrede", exact=True)
    value.fill("Synthetische Signatur")
    value.locator("..").get_by_role("button", name="Im Entwurf speichern", exact=True).click()
    expect(page.get_by_role("heading", name="Entwurf prüfen", exact=True)).to_be_visible()
    assert setup_server.site.archive.configuration.active.personal_info == ""
    page.get_by_role("button", name="Entwurf verwerfen", exact=True).click()
    expect(page.get_by_role("heading", name="Entwurf prüfen", exact=True)).to_have_count(0)


def test_the_sent_folder_is_released_only_through_the_reviewed_draft(page, setup_server):
    # 10.3.0 (AP 24): saving the history tab only stages the release; nothing is read before applying it.
    sign_in(page, setup_server)
    page.goto(setup_server.url + "/einstellungen/postfaecher/1?tab=history")
    expect(page.get_by_role("heading", name="Gesendete Nachrichten im Verlauf", exact=True)).to_be_visible()
    expect(page.get_by_text("Nicht freigegeben; gesendete Nachrichten werden nicht gelesen.")).to_be_visible()
    folder = page.get_by_label("Gesendet-Ordner", exact=True)
    folder.fill("Gesendet")
    folder.locator("..").get_by_role("button", name="Im Entwurf speichern", exact=True).click()
    expect(page.get_by_role("heading", name="Entwurf prüfen", exact=True)).to_be_visible()
    active = setup_server.site.archive.configuration.active
    assert not any(box.sent_folder for box in active.imap.configured_mailboxes())
    page.get_by_role("button", name="Entwurf verwerfen", exact=True).click()
    page.context.add_cookies([{"name": "mailhelp_lang", "value": "en", "url": setup_server.url}])
    page.goto(setup_server.url + "/einstellungen/postfaecher/1?tab=history")
    expect(page.get_by_role("heading", name="Sent messages in the conversation", exact=True)).to_be_visible()
    assert audit(page, "mailbox-history-en-" + page.device, page.mobile, language="en") == []
    assert page.errors == []


def test_target_profile_controls_are_labelled_and_accessible(page, setup_server):
    import yaml

    from mailhelp.config import TargetProfileSettings
    runtime = setup_server.site.setup_page.runtime
    cfg = runtime.app.settings
    cfg.target_profiles = [TargetProfileSettings(
        id=2, label="Arbeit", google_calendar="primary", todoist_project="inbox")]
    path = runtime.app.configuration.directory / "config.yaml"
    path.write_text(yaml.safe_dump(cfg.model_dump(mode="json")), encoding="utf-8")
    sign_in(page, setup_server)
    page.goto(setup_server.url + "/einstellungen/zielprofile")
    expect(page.get_by_role("heading", name="Zielprofile", exact=True)).to_be_visible()
    expect(page.get_by_role("heading", name="Arbeit · 2", exact=True)).to_be_visible()
    assert audit(page, "target-profiles-" + page.device, page.mobile) == []
    assert page.locator("[id]").evaluate_all("items => new Set(items.map(item => item.id)).size === items.length")


def test_profile_switch_card_stays_unconfirmed_and_visible_on_small_phones(page, setup_server):
    from mailhelp.config import TargetProfileSettings
    from mailhelp.proposals import profile_binding
    from tests.scenarios.web_scenario import proposal, save_mail
    runtime = setup_server.site.setup_page.runtime
    cfg = runtime.app.settings
    cfg.target_profiles = [TargetProfileSettings(id=2, label="Arbeit", calendar_provider="outlook",
                                                 task_provider="microsoft_todo")]
    item = proposal(88, "profile-switch", kind="event", title="Synthetischer Profilwechsel",
        start="2030-11-20T14:00:00+01:00", end="2030-11-20T15:00:00+01:00",
        target=cfg.targets.calendar_target, target_provider="google")
    save_mail(setup_server.store, 88, "synthetic@example.test", "Profilwechsel", [item])
    setup_server.dialog.relevance_handler = runtime.app.orchestrator
    setup_server.site.views.profile_label = lambda p: profile_binding.label(cfg, p)
    sign_in(page, setup_server)
    page.goto(setup_server.url + f"/vorschlag/{item.source_mail_id}/{item.id}")
    page.get_by_role("button", name="Auf Zielprofil Arbeit umstellen", exact=True).click()
    card = page.get_by_label("Ausgewählter Vorgang", exact=True) if page.device == "desktop" else page
    expect(card.get_by_role("status").filter(has_text="neue Version separat bestätigen")).to_be_visible(timeout=10000)
    current = setup_server.dialog.repository.load_current(item.source_mail_id, item.id)
    assert current.target_profile == 2 and current.version == 2 and current.status == "pending_confirmation"
    assert setup_server.writer.created == []
    expect(card.locator(".badge").filter(has_text="Outlook-Kalender · Arbeit")).to_be_visible()
    assert audit(page, "profile-switch-" + page.device, page.mobile) == []


def test_setup_pages_are_accessible_and_touch_controls_have_48_pixels(page, setup_server):
    sign_in(page, setup_server)
    for path, title in (("/einrichtung", "Einrichtung"), ("/diagnose", "Verbindungen prüfen"),
                        ("/einstellungen/benachrichtigungen", "Benachrichtigungsprofil"),
                        ("/benachrichtigungen", "Zustellhistorie")):
        page.goto(setup_server.url + path)
        expect(page.get_by_role("heading", name=title, exact=True)).to_be_visible()
        assert audit(page, "setup-" + title + "-" + page.device, page.mobile) == [], page.locator("a").evaluate_all(
            """elements => elements.filter(a=>a.getBoundingClientRect().height>0 &&
              a.getBoundingClientRect().height<44 && !a.matches('p a,li a,.meta a,code a')).map(a=>a.outerHTML)""")
        assert page.locator(".setup-page .button").evaluate_all(
            "elements => elements.every(element => element.getBoundingClientRect().height >= 48)")


def test_profile_requires_explicit_review_before_becoming_active(page, setup_server):
    sign_in(page, setup_server)
    page.goto(setup_server.url + "/einstellungen/benachrichtigungen")
    control = page.get_by_label("Ruhezeiten aktivieren", exact=True)
    control.select_option("true")
    control.locator("..").get_by_role("button", name="Entwurf speichern").click()
    expect(page.get_by_role("heading", name="Einrichtung", exact=True)).to_be_visible()
    assert setup_server.site.archive.configuration.active.notifications is None
    page.get_by_label("Gezeigte Änderungen ausdrücklich übernehmen").check()
    page.get_by_role("button", name="Einstellungen übernehmen", exact=True).click()
    # 8.8.3: the restart notice ("Gespeicherte Änderungen …") is a status as well; this is the result notice.
    expect(page.locator(".notice-ok").filter(has_text="Gespeichert.")).to_be_visible(timeout=10000)
    assert setup_server.site.archive.configuration.active.notifications.quiet_hours.enabled


def test_no_javascript_setup_and_diagnosis_remain_operable(browser, setup_server):
    context = browser.new_context(java_script_enabled=False)
    page = context.new_page()
    try:
        sign_in(page, setup_server)
        page.goto(setup_server.url + "/diagnose")
        page.get_by_role("button", name="llm prüfen", exact=True).click()
        expect(page.get_by_role("heading", name="Verbindungen prüfen", exact=True)).to_be_visible()
        result = page.locator("section").filter(has=page.get_by_role("heading", name="llm", exact=True))
        expect(result).to_contain_text("Funktionsfähig")  # 9.10.0: the four-state badge
        page.goto(setup_server.url + "/einrichtung")
        control = page.get_by_label("Zeitzone (IANA)")
        control.fill("Europe/Berlin")
        control.locator("..").get_by_role("button", name="Entwurf speichern").click()
        expect(page.get_by_role("heading", name="Einrichtung", exact=True)).to_be_visible()
        expect(page.get_by_label("Zeitzone (IANA)")).to_have_value("Europe/Berlin")
    finally:
        context.close()


def test_iserv_accounts_are_added_as_an_accessible_draft(page, setup_server):
    sign_in(page, setup_server)
    page.goto(setup_server.url + "/einstellungen/iserv")
    expect(page.get_by_role("heading", name="IServ-Konten", exact=True)).to_be_visible()
    assert audit(page, "iserv-empty-" + page.device, page.mobile) == []
    page.get_by_text("Stattdessen als Entwurf speichern", exact=True).click()
    draft = page.locator('form[action="/einstellungen/iserv/speichern"]')
    draft.get_by_label("IServ-Adresse der Schule (https://…)", exact=True).fill("https://schule.example")
    draft.get_by_label("Ältere Briefe nicht verarbeiten vor", exact=False).fill("01.09.2026")
    page.get_by_role("button", name="IServ-Konto als Entwurf hinzufügen", exact=True).click()
    expect(page.get_by_role("heading", name="Entwurf prüfen", exact=True)).to_be_visible()
    expect(page.get_by_role("heading", name="Elternbriefe · 1", exact=True)).to_be_visible()
    assert audit(page, "iserv-draft-" + page.device, page.mobile) == []
    assert setup_server.site.archive.configuration.active.iserv.accounts == []
    account = setup_server.site.setup_page.runtime.setup.draft_settings().iserv.accounts[0]
    assert account.historical_start.isoformat() == "2026-09-01T00:00:00+00:00"  # fixture timezone: UTC
    page.get_by_role("button", name="Entwurf verwerfen", exact=True).click()
    expect(page.get_by_role("heading", name="Entwurf prüfen", exact=True)).to_have_count(0)


def test_status_lists_iserv_and_other_configured_accounts(page, setup_server):
    from mailhelp.config import IServAccountSettings
    setup_server.site.archive.configuration.active.iserv.accounts = [
        IServAccountSettings(id=1, label="Grundschule", server="https://schule.example"),
        IServAccountSettings(id=2, label="Pausiert", server="https://pause.example", enabled=False)]
    import yaml
    configuration = setup_server.site.archive.configuration
    (configuration.directory / "config.yaml").write_text(
        yaml.safe_dump(configuration.active.model_dump(mode="json")), encoding="utf-8")
    sign_in(page, setup_server)
    page.goto(setup_server.url + "/status")
    page.get_by_text("Betriebsdetails und Zähler anzeigen", exact=True).click()
    expect(page.get_by_role("heading", name="Konfigurierte Konten", exact=True)).to_be_visible()
    expect(page.get_by_text("IServ 1 · Grundschule", exact=True)).to_be_visible()
    expect(page.get_by_text("IServ 2 · Pausiert", exact=True)).to_be_visible()
    assert audit(page, "status-accounts-" + page.device, page.mobile) == []
    metrics = setup_server.site.archive.metrics
    metrics.observe("poll_failed", {"service": "iserv", "account": 1, "error": "private"})
    page.reload()
    page.get_by_text("Betriebsdetails und Zähler anzeigen", exact=True).click()
    state = page.locator("dt", has_text="IServ 1 · Grundschule").locator("xpath=following-sibling::dd[1]")
    expect(state.locator(".conn-state")).to_have_attribute("data-level", "limited")  # 9.10.0
    metrics.observe("letters_listed", {"service": "iserv", "account": 1})
    page.reload()
    expect(state.locator(".conn-state")).to_have_attribute("data-level", "ok")
    expect(state).not_to_contain_text("private")
    assert setup_server.writer.created == []


def test_credentials_are_write_only_and_accessible(page, setup_server, monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    sign_in(page, setup_server)
    page.goto(setup_server.url + "/einstellungen/zugangsdaten")
    expect(page.get_by_role("heading", name="Zugangsdaten", exact=True)).to_be_visible()
    assert audit(page, "credentials-" + page.device, page.mobile) == []
    field = page.get_by_label("Neuer Wert für OPENROUTER_API_KEY", exact=True)
    expect(field).to_have_attribute("type", "password")
    field.fill("sk-synthetisch")
    form = field.locator("xpath=ancestor::form")
    form.get_by_label("Wert ausdrücklich in .env speichern").check()
    form.get_by_role("button", name="Speichern", exact=True).click()
    expect(page.get_by_text("OPENROUTER_API_KEY gespeichert", exact=False)).to_be_visible()
    assert "sk-synthetisch" not in page.content()


def test_regression_iserv_account_from_a_copied_link_and_german_date(page, setup_server):
    """Regression: adding an IServ account with a link copied from the browser or a date like 01.10.2026
    failed with only "Entwurf nicht gespeichert; Angaben, Version und Sitzung prüfen."."""
    sign_in(page, setup_server)
    page.goto(setup_server.url + "/einstellungen/iserv")
    page.get_by_text("Stattdessen als Entwurf speichern", exact=True).click()
    draft = page.locator('form[action="/einstellungen/iserv/speichern"]')
    address = draft.get_by_label("IServ-Adresse der Schule (https://…)", exact=True)
    # An invalid entry explains itself on the page and keeps the form usable.
    address.fill("http://schule.example")
    page.get_by_role("button", name="IServ-Konto als Entwurf hinzufügen", exact=True).click()
    expect(page.get_by_role("alert")).to_contain_text("IServ-Adresse: Die IServ-Adresse muss mit https://")
    assert audit(page, "iserv-error-" + page.device, page.mobile) == []
    page.get_by_text("Stattdessen als Entwurf speichern", exact=True).click()
    draft = page.locator('form[action="/einstellungen/iserv/speichern"]')
    draft.get_by_label("IServ-Adresse der Schule (https://…)", exact=True).fill(
        "https://schule.example/iserv/parentletter/parent/index")
    draft.get_by_label("Ältere Briefe nicht verarbeiten vor", exact=False).fill("01.10.2026")
    page.get_by_role("button", name="IServ-Konto als Entwurf hinzufügen", exact=True).click()
    expect(page.get_by_role("heading", name="Entwurf prüfen", exact=True)).to_be_visible()
    expect(page.get_by_text("https://schule.example · Postfach 1 · aktiv", exact=True)).to_be_visible()
    expect(page.get_by_role("alert")).to_have_count(0)
    account = setup_server.site.setup_page.runtime.setup.draft_settings().iserv.accounts[0]
    assert account.server == "https://schule.example" and account.historical_start.day == 1
    assert setup_server.site.archive.configuration.active.iserv.accounts == []
    page.get_by_role("button", name="Entwurf verwerfen", exact=True).click()


def test_iserv_connection_is_activated_on_one_page(page, setup_server, monkeypatch):
    """A failed login stays on the form; success persists and requests a live reload."""
    from mailhelp.mailbox.iserv import IServSignInError
    from tests.fakes.shared_decision_test import secrets
    runtime = setup_server.site.setup_page.runtime
    runtime.secrets = secrets()
    activated = []
    runtime.app.iserv_runtime = NS(request=lambda cfg, keys: activated.append((cfg, keys)))
    for name in ("ISERV_1_USERNAME", "ISERV_1_PASSWORD"):
        monkeypatch.delenv(name, raising=False)
    class Reader:
        fail = True
        def __init__(self, *args, **kwargs): pass
        def close(self): pass
        def check_access(self):
            if self.fail:
                raise IServSignInError("private")
    monkeypatch.setattr("mailhelp.mailbox.iserv.IServReader", Reader)
    sign_in(page, setup_server)
    page.goto(setup_server.url + "/einstellungen/iserv")
    def fill():
        form = page.locator('form[action="/einstellungen/iserv/aktivieren"]').last
        form.get_by_label("IServ-Adresse der Schule (https://…)", exact=True).fill("schule.example")
        form.get_by_label("Ältere Briefe nicht verarbeiten vor", exact=False).fill("01.09.2026")
        form.get_by_label("Benutzername (leer: vorhandenen verwenden)", exact=True).fill("synthetic-parent")
        form.get_by_label("Passwort (leer: vorhandenes verwenden)", exact=True).fill("synthetic-password")
        return form
    form = fill()
    assert audit(page, "iserv-activation-" + page.device, page.mobile) == []
    form.get_by_role("button", name="Verbindung prüfen und Konto aktivieren").click()
    expect(page.get_by_role("alert")).to_contain_text("Anmeldung fehlgeschlagen")
    assert "synthetic-password" not in page.content() and not activated
    assert audit(page, "iserv-activation-failed-" + page.device, page.mobile) == []
    Reader.fail = False
    fill().get_by_role("button", name="Verbindung prüfen und Konto aktivieren").click()
    expect(page.get_by_text("Verbindung geprüft und Konto gespeichert.", exact=False)).to_be_visible()
    assert len(activated) == 1 and activated[0][0].iserv.accounts[0].server == "https://schule.example"
    assert setup_server.writer.created == []
    assert audit(page, "iserv-activated-" + page.device, page.mobile) == []
