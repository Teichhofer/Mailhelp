"""Remaining real user flows: IME search, fallback forms, source races and logout privacy."""
import re

from playwright.sync_api import expect

from conftest import navigate_collected, sign_in, wait_until
from mailhelp.helpdocs import HelpAnswer
from tests.fakes.help_window54 import Analyzer, chat_service


def test_window54_logout_erases_the_local_draft_before_the_response(page, mailhelp):
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/einstellungen")
    page.get_by_label("Hilfschat öffnen", exact=True).click()
    page.get_by_label("Deine Frage zu Einstellungen und Bedienung").fill("Privater Entwurf vor Abmeldung")
    # Deliver the real synthetic status response only after logout was submitted.
    page.add_init_script("""
        const originalFetch = window.fetch.bind(window);
        const held = new Promise(resolve => { window.releaseHelp = resolve; });
        window.fetch = async (...args) => {
            const response = await originalFetch(...args);
            if (String(args[0]).startsWith("/api/hilfe/fenster?")) {
                const data = await response.json();
                window.helpReady = true;
                response.json = async () => { await held; return data; };
            }
            return response;
        };
    """)
    page.goto(mailhelp.url + "/geraete")
    page.wait_for_function("() => window.helpReady === true")
    assert "Privater Entwurf" in page.evaluate("sessionStorage.getItem('mailhelp.help-window.v1')")

    logout = re.compile(r".*/geraete/[a-f0-9]+/abmelden$")
    page.route(logout, lambda route: route.abort("aborted"))
    with page.expect_request(logout) as request:
        page.get_by_role("button", name="Abmelden", exact=True).focus()
        page.keyboard.press("Enter")
    assert request.value.method == "POST"
    key = "sessionStorage.getItem('mailhelp.help-window.v1')"
    assert page.evaluate(key) is None
    page.evaluate("""async () => {
        window.releaseHelp();
        await new Promise(resolve => setTimeout(resolve, 0));
    }""")
    assert page.evaluate(key) is None
    expect(page.locator("#help-window")).to_be_hidden()
    assert page.locator("#help-window-content").text_content() == ""
    # Even a cached document cannot overwrite a draft created by the next login.
    page.evaluate("""() => {
        sessionStorage.setItem('mailhelp.help-window.v1', 'new-session');
        window.dispatchEvent(new PageTransitionEvent('pagehide', {persisted:true}));
        window.dispatchEvent(new PageTransitionEvent('pageshow', {persisted:true}));
    }""")
    page.get_by_label("Hilfschat öffnen", exact=True).click()
    expect(page.locator("#help-window")).to_be_hidden()
    assert page.evaluate(key) == "new-session"


def test_window54_logout_all_cancels_pending_fallback_and_scroll(page, mailhelp):
    page.add_init_script("Object.defineProperty(window, 'sessionStorage', {get() {throw Error('blocked')}});")
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/geraete")
    page.get_by_label("Hilfschat öffnen", exact=True).click()
    question = page.get_by_label("Deine Frage zu Einstellungen und Bedienung")
    expect(question).to_be_visible()
    wait_until(page, """async () => (await (await fetch('/api/hilfe/fenster')).json()).ui.opened""")
    page.clock.install()
    page.clock.pause_at(page.evaluate("Date.now() + 1000"))
    page.evaluate("""() => {
        const original = window.fetch;
        window.savedAfterLogout = [];
        window.fetch = (...args) => { window.savedAfterLogout.push(String(args[0])); return original(...args); };
    }""")
    question.fill("Nicht nachträglich speichern")
    page.locator("#help-window-content").dispatch_event("scroll")
    page.route("**/geraete/alle-abmelden", lambda route: route.abort("aborted"))
    with page.expect_request("**/geraete/alle-abmelden") as request:
        page.get_by_role("button", name="Alle Geräte abmelden").focus()
        page.keyboard.press("Enter")
    assert request.value.method == "POST"
    page.clock.run_for(2500)
    assert page.evaluate("window.savedAfterLogout.filter(url => url.includes('/hilfe/fenster'))") == []
    expect(page.locator("#help-window")).to_be_hidden()


def test_window54_ime_and_public_page_results_use_the_same_live_search(page, mailhelp):
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/einstellungen")
    field = page.get_by_role("searchbox", name="Einstellung suchen")
    requests = []
    page.on("request", lambda request: requests.append(request.url)
            if "/api/einstellungen/suche" in request.url else None)
    page.clock.install()
    field.dispatch_event("compositionstart")
    field.fill("Postfächer")
    page.clock.run_for(300)
    assert requests == []
    expect(page.locator("#settings-live-results")).to_be_hidden()
    field.dispatch_event("compositionend")
    page.clock.run_for(200)
    expect(page.locator("#settings-live-results li a").first).to_have_text("Postfächer")
    assert len(requests) == 1
    field.fill("web.port")
    page.clock.run_for(200)
    expect(page.locator("#settings-live-results")).to_contain_text("Datei")
    expect(page.locator("#settings-live-results li a").first).to_have_text("web.port")


def test_window54_blocked_storage_autosaves_then_preserves_a_search_form_submission(page, mailhelp):
    page.add_init_script("Object.defineProperty(window, 'sessionStorage', {get() {throw Error('blocked')}});")
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/einstellungen")
    page.get_by_label("Hilfschat öffnen", exact=True).click()
    question = page.get_by_label("Deine Frage zu Einstellungen und Bedienung")
    question.fill("Entwurf vor Formularnavigation")
    # 8.7.13: wait_until, because wait_for_function counted these async conditions as true at once; the
    # reload then sometimes came before the closing reached the server (Linux browser suite).
    wait_until(page, """async () => {
      const r = await fetch('/api/hilfe/fenster'); const s = await r.json();
      return s.ui.draft === 'Entwurf vor Formularnavigation';
    }""")
    page.get_by_role("searchbox", name="Einstellung suchen").fill("Zeitzone")
    navigate_collected(page, mailhelp, page.get_by_role("button", name="Suchen", exact=True))
    page.wait_for_url(mailhelp.url + "/einstellungen?suche=Zeitzone")
    expect(question).to_have_value("Entwurf vor Formularnavigation")
    page.get_by_role("button", name="Hilfschat schließen", exact=True).click()
    wait_until(page, "async () => !(await (await fetch('/api/hilfe/fenster')).json()).ui.opened")
    expect(page.locator("#help-window")).to_be_hidden()
    page.reload()
    expect(page.locator("#help-window")).to_be_hidden()


def test_window54_a_late_source_never_replaces_the_newer_document(page, mailhelp):
    class TwoSources(Analyzer):
        def settings_help(self, question, sources, history, settings, *, before_call):
            before_call()
            return "synthetic", HelpAnswer(answer="Synthetische Antwort mit zwei Quellen.",
                                           source_ids=[source.id for source in sources[:2]],
                                           setting_ids=["setting:poll_interval_seconds"])

    service = chat_service(mailhelp)
    service.analyzer = TwoSources
    # 9.8.9: a page-wide notice is on every page, also on the opened documentation page.
    mailhelp.site.archive.metrics.observe("access_check_failed", {"service": "google_calendar",
                                                                  "cause": "target_pending", "profile": 1})
    sign_in(page, mailhelp)
    # Starting on the area keeps the final settings link a same-document jump, so the
    # coverage of everything before it survives until the teardown takes it.
    page.goto(mailhelp.url + "/einstellungen?bereich=allgemein")
    page.get_by_label("Hilfschat öffnen", exact=True).click()
    page.get_by_label("Deine Frage zu Einstellungen und Bedienung").fill("Was bewirkt das Abrufintervall?")
    page.get_by_role("button", name="Frage senden", exact=True).click()
    expect(page.get_by_text("Antwort wird vorbereitet", exact=False)).to_be_visible()
    service.run_once()
    links = page.locator('.help-sources a[href^="/hilfe/dokumentation/"]')
    expect(links).to_have_count(2)
    # Signal when the late body and its promise continuations have been processed.
    page.evaluate("""() => {
        const text = Response.prototype.text;
        Response.prototype.text = async function () {
            const body = await text.call(this);
            if (this.url.includes('/hilfe/dokumentation/')) {
                setTimeout(() => { window.renderedSources = (window.renderedSources || 0) + 1; }, 0);
            }
            return body;
        };
    }""")
    held = []

    def delay_first(route):
        if not held:
            # Claimed before the answer is read: the second request may arrive while the first is fetched.
            held.append(route)
            held.append(route.fetch())
        else:
            route.continue_()

    page.route("**/hilfe/dokumentation/**", delay_first)
    links.first.click()
    links.nth(1).click()
    expect(page.locator("#help-document")).to_be_visible()
    current = page.locator(".help-document-text").text_content()
    held[0].fulfill(response=held[1])
    page.wait_for_function("() => window.renderedSources === 2")
    expect(page.locator(".help-document-text")).to_have_text(current)
    assert "noch kein Ziel gewählt" not in current  # the document, not the notice above it
    page.get_by_role("button", name="Zurück zum Gespräch", exact=True).click()
    page.locator('.help-sources a[href^="/einstellungen"]').click()
    page.wait_for_url(re.compile(r".*/einstellungen\?bereich=allgemein#einstellung-poll-interval-seconds$"))
    expect(page.locator("#help-window")).to_be_visible()


def test_window54_a_jump_to_a_setting_of_the_same_page_keeps_unsaved_values(page, mailhelp):
    # 5.4.1 regression: the anchor jump fired popstate, which reloaded the whole page and
    # discarded the value typed into the open setting.
    sign_in(page, mailhelp)
    page.goto(mailhelp.url + "/einstellungen?bereich=allgemein")
    page.get_by_label("Hilfschat öffnen", exact=True).click()
    row = page.locator("#einstellung-poll-interval-seconds")
    row.get_by_label("Abrufintervall (Sekunden)", exact=True).fill("75")
    page.evaluate("window.sameDocument = true")
    page.get_by_role("searchbox", name="Einstellung suchen").fill("Zeitzone")
    result = page.locator('#settings-live-results a[href="/einstellungen?bereich=allgemein#einstellung-timezone"]')
    result.click()
    page.wait_for_url(mailhelp.url + "/einstellungen?bereich=allgemein#einstellung-timezone")
    expect(page.locator("#einstellung-timezone select, #einstellung-timezone input")).to_be_focused()
    assert page.evaluate("window.sameDocument") is True
    expect(row.get_by_label("Abrufintervall (Sekunden)", exact=True)).to_have_value("75")
    expect(page.locator("#help-window")).to_be_visible()
    assert page.errors == []
