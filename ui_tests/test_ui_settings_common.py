"""9.10.3 (Planung 9.10, AP 12): the four common areas first; leaving with unsaved changes asks first."""
from playwright.sync_api import expect

from checks import audit
from conftest import sign_in

COMMON = {"/einstellungen/postfaecher": "Postfächer", "/einstellungen/verbindungen": "Verbindungen",
          "/einstellungen?bereich=benachrichtigungen": "Benachrichtigungen", "/themen": "Themen"}


def test_the_common_areas_are_one_click_away(page, setup_server):
    sign_in(page, setup_server)
    for href, heading in COMMON.items():
        page.goto(setup_server.url + "/einstellungen")
        common = page.locator("#haeufig")
        expect(common.get_by_role("heading", name="Häufig genutzt", exact=True)).to_be_visible()
        common.locator(f'a.settings-tile[href="{href}"]').click()
        expect(page.get_by_role("heading", level=1)).to_contain_text(heading)
    page.goto(setup_server.url + "/einstellungen")
    for scheme in ("light", "dark"):
        page.emulate_media(color_scheme=scheme)
        assert audit(page, f"settings-common-{scheme}-" + page.device, page.mobile) == []
    assert page.errors == [] and setup_server.writer.created == []


def test_switching_areas_with_unsaved_changes_asks_before_they_are_lost(page, setup_server):
    sign_in(page, setup_server)
    page.goto(setup_server.url + "/einstellungen?bereich=allgemein")
    interval = page.locator("form[data-settings-form]").first.get_by_label("Abrufintervall (Sekunden)", exact=True)
    interval.fill("47")
    asked = []

    def stay(dialog):
        asked.append(dialog.type)
        dialog.dismiss()

    page.on("dialog", stay)
    page.locator('a[href="/einstellungen"]').filter(has_text="Alle Einstellungen").first.click()
    page.wait_for_timeout(300)
    assert asked == ["beforeunload"]
    expect(interval).to_have_value("47")  # nothing was lost silently
    assert page.url.endswith("/einstellungen?bereich=allgemein")
    assert setup_server.writer.created == []
