"""10.7.0 (Planung 10.7, AP 47): light, dark and automatic display, kept per profile."""
from __future__ import annotations

import re
from html import unescape
from pathlib import Path

import pytest

from mailhelp.domain.personal_view import MAX_HANDLED, ProfileView
from mailhelp.persistence.storage import JsonStore
from mailhelp.web import personal_view
from tests.fakes.customer_mode import session_of, signed_in
from tests.fakes.personal_page import form, html, post
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.fakes.shared_web_auth import Browser
from tests.scenarios.web_scenario import mail_id, save_mail

CSS = (Path(personal_view.__file__).parent / "static/app.css").read_text(encoding="utf-8")


def choose(browser, theme):
    return post(browser, form(browser, "theme"), darstellung=theme)


def shown(browser, path="/"):
    """The fixed display a page names, or "auto"."""
    page = html(browser, path)
    fixed = re.search(r'<html lang="de" data-theme="([a-z]+)">', page)
    scheme = re.search(r'<meta name="color-scheme" content="([^"]+)">', page).group(1)
    assert scheme == (fixed.group(1) if fixed else "light dark")
    return fixed.group(1) if fixed else "auto"


def test_the_choice_applies_to_every_page_and_survives_a_restart(web):
    assert shown(web.browser) == "auto"
    for theme in ("dark", "light"):
        response = choose(web.browser, theme)
        assert response.status == 303 and response.headers["Location"] == "/ansicht?gespeichert=1"
        assert [shown(web.browser, path) for path in ("/", "/mails", "/ansicht")] == [theme] * 3
    page = html(web.browser, "/ansicht?gespeichert=1")
    assert "Gespeichert." in page and 'value="light" checked' in page and page.count(" checked") == 1
    # A new process reads the same file.
    with_restart = JsonStore(web.store.directory)
    assert personal_view.read(with_restart, "owner").theme == "light"
    assert choose(web.browser, "auto").status == 303 and shown(web.browser) == "auto"


def test_every_device_of_a_profile_shares_the_view_and_other_profiles_keep_theirs(web):
    choose(web.browser, "dark")
    web.auth.enter_customer_mode("kunde-a")
    customer, operator = signed_in(web), signed_in(web, "operator")
    assert shown(customer) == shown(operator) == "auto"  # neither inherits the view of the time before
    choose(customer, "light")
    choose(operator, "dark")
    assert (shown(customer), shown(operator), shown(signed_in(web, device="Tablet"))) == ("light", "dark", "light")
    names = [personal_view.profile(web.auth, session_of(web, item)) for item in (customer, operator)]
    assert names == ["customer", "operator"]


def test_a_repeated_a_stale_and_an_unknown_change_do_not_save(web):
    first = form(web.browser, "theme")
    assert post(web.browser, first, darstellung="dark").status == 303
    # The same submission again: accepted, but nothing happens (the light choice would otherwise win).
    assert post(web.browser, first, darstellung="light").status == 303 and shown(web.browser) == "dark"
    stale = post(web.browser, {**first, "key": "f" * 32}, darstellung="light")
    assert stale.status == 409 and "inzwischen geändert" in unescape(stale.body.decode())
    assert choose(web.browser, "pink").status == 409
    assert post(web.browser, form(web.browser, "theme"), action="rechte").status == 409
    assert shown(web.browser) == "dark" and personal_view.read(web.store, "owner").revision == 1


def test_without_session_or_token_nothing_changes(web):
    values = form(web.browser, "theme")
    assert post(web.browser, values, darstellung="dark", csrf="falsch").status == 403
    guest = Browser(web.app)
    assert guest.request("GET", "/ansicht").headers["Location"] == "/anmelden"
    assert post(guest, values, darstellung="dark").status == 403
    assert web.auth.revoke(session_of(web, web.browser).id)
    assert post(web.browser, values, darstellung="dark").status == 403
    assert personal_view.read(web.store, "owner") == ProfileView()
    # Before signing in the page follows the system: nobody is known yet.
    login = guest.request("GET", "/anmelden").body.decode()
    assert "data-theme" not in login and 'href="/ansicht"' not in login


@pytest.mark.parametrize("damage", ["{", '{"profiles": {"owner": {"theme": "pink"}}}'])
def test_a_damaged_file_shows_the_standard_view_and_is_kept_aside(web, damage):
    path = web.store.directory / f"{personal_view.STATE}.json"
    path.write_text(damage, encoding="utf-8")
    assert shown(web.browser) == "auto"
    assert choose(web.browser, "dark").status == 303 and shown(web.browser) == "dark"
    assert path.with_suffix(".corrupt").exists() or path.with_suffix(".invalid").exists()


def test_an_older_version_keeps_what_a_later_one_stored(web):
    web.store.save(personal_view.STATE, {"later": 1, "profiles": {"owner": {"future": ["x"], "theme": "dark"}}})
    choose(web.browser, "light")
    stored = web.store.load(personal_view.STATE)
    assert stored["later"] == 1 and stored["profiles"]["owner"]["future"] == ["x"]


def test_changes_keep_a_bounded_list_of_keys_and_reach_no_review_state(web):
    before = web.store.revision
    view = ProfileView(handled=[f"{number}" for number in range(MAX_HANDLED)])
    web.store.save(personal_view.STATE, {"profiles": {"owner": view.model_dump(mode="json")}})
    values = form(web.browser, "theme")
    assert post(web.browser, values, darstellung="dark").status == 303
    assert post(web.browser, form(web.browser, "theme"), darstellung="auto", key="").status == 303
    handled = personal_view.read(web.store, "owner").handled
    assert len(handled) == MAX_HANDLED and handled[-1] == values["key"]
    assert web.store.revision == before


def test_a_mail_cannot_change_the_display(web):
    evil = '</p><style>:root{--bg:#f00}</style><html data-theme="light"><script>document.documentElement</script>'
    save_mail(web.store, 60, evil, evil, text=evil)
    choose(web.browser, "dark")
    page = html(web.browser, f"/mail/{mail_id(60)}")
    assert page.count("data-theme=") - page.count("data-theme=&quot;") == 1 and "<style" not in page
    assert shown(web.browser, f"/mail/{mail_id(60)}") == "dark"


def test_the_page_speaks_english_and_is_linked_from_navigation_settings_and_search(web):
    web.browser.cookies["mailhelp_lang"] = "en"
    page = html(web.browser)
    assert "<h1>View</h1>" in page and "Automatic – follows the setting of your device" in page
    assert '<a href="/ansicht">View</a>' in html(web.browser, "/")
    assert 'href="/ansicht"><strong>View' in html(web.browser, "/einstellungen")
    assert 'href="/ansicht"' in html(web.browser, "/einstellungen?suche=dark")
    web.auth.enter_customer_mode("kunde-a")
    assert '<h3><a href="/ansicht">' in html(signed_in(web), "/einstellungen")


def test_both_copies_of_the_dark_colours_are_equal_and_paper_stays_light():
    system = re.search(r'\(prefers-color-scheme: dark\) \{\s*:root:not\(\[data-theme="light"\]\) \{(.*?)\}', CSS, re.S)
    fixed = re.search(r'@media not print \{\s*:root\[data-theme="dark"\] \{\s*color-scheme: dark;(.*?)\}', CSS, re.S)
    assert system.group(1).split() == fixed.group(1).split() and len(system.group(1).split()) > 40
