"""9.0 regression: a successful provider sign-in becomes the running profile's access."""
from urllib.parse import urlsplit

import pytest
import yaml

from mailhelp.external.pending_target import PendingTarget
from tests.fakes.hosted_web import central, fields  # noqa: F401
from tests.fakes.oauth_90 import profile_runtime


@pytest.fixture
def activated(configured, central):
    context = profile_runtime(configured, central)
    yield context
    context.runtime.close()


def sign_in(c):
    browser = c.context.web.browser
    page = browser.request("GET", "/google/verbinden?profile=1")
    start = browser.request("POST", "/google/verbinden", fields(page.body.decode(), "/google/verbinden"))
    assert start.status == 303
    returned = urlsplit(c.central.google_return(start.headers["Location"]))
    before = c.runtime.revision()
    callback = browser.request("GET", returned.path + "?" + returned.query)
    assert callback.status == 200 and c.runtime.revision() == before
    receipt = returned.query.split("beleg=")[1]
    continuation = browser.request("GET", "/google/kalender?beleg=" + receipt)
    assert c.runtime.revision() == before  # neither public nor authenticated GET activates anything
    form = fields(continuation.body.decode(), "/einrichtung/google/abschluss")
    completed = browser.request("POST", "/einrichtung/google/abschluss", form)
    return completed, form


def test_regression_centrally_active_access_is_installed_without_adopting_a_draft_or_restarting(activated):
    c = activated
    before = c.context.app.calendar
    completed, form = sign_in(c)
    assert completed.status == 303
    c.runtime.advance()
    operation = c.runtime.pending(c.actor, "google")
    assert operation.status == "active", operation
    saved = c.runtime.settings()
    assert saved.targets.google_connection == operation.candidate
    assert saved.targets.oauth_accounts["google"] == c.identity_hash
    assert c.context.runtime.setup.state().patch == {}
    assert c.context.app.calendar is not before
    assert c.context.app.calendar.binding == saved.targets.calendar_binding
    assert c.context.app.calendar._token_provider.connection == operation.candidate
    assert c.central.service.state.read().connections[operation.candidate].status == "active"
    assert c.context.web.browser.request("GET", completed.headers["Location"]).status == 200
    assert "Verbunden" in c.context.web.browser.request("GET", completed.headers["Location"]).body.decode()
    # A lost POST response or browser-back never creates another activation.
    repeated = c.context.web.browser.request("POST", "/einrichtung/google/abschluss", form)
    assert repeated.status == 303
    c.runtime.advance()
    assert len(c.runtime.engine.journal().operations) == 1
    assert c.context.app.calendar is not before


def test_multiple_targets_activate_the_access_but_block_the_unselected_function(activated):
    c = activated
    c.central.calendars.append({"id": "second", "summary": "Zweiter", "accessRole": "owner"})
    completed, _form = sign_in(c)
    c.runtime.advance()
    operation = c.runtime.pending(c.actor, "google")
    assert operation.status == "needs_target"
    assert isinstance(c.context.app.calendar, PendingTarget)
    page = c.context.web.browser.request("GET", completed.headers["Location"]).body.decode()
    form = {**fields(page, "/google/kalender"), "google_calendar": "second"}
    chosen = c.context.web.browser.request("POST", "/google/kalender", form)
    assert chosen.status == 303
    c.runtime.advance()
    assert c.runtime.settings().targets.google_calendar == "second"
    assert not c.runtime.settings().targets.oauth_pending
    assert not isinstance(c.context.app.calendar, PendingTarget)
    assert c.context.app.calendar.target == "second"
    assert "csrf" not in str(c.runtime.engine.journal().model_dump())


def test_stale_start_and_missing_csrf_cannot_start_a_provider_order(activated):
    c = activated
    browser = c.context.web.browser
    form = fields(browser.request("GET", "/google/verbinden").body.decode(), "/google/verbinden")
    assert browser.request("POST", "/google/verbinden", {**form, "csrf": "wrong"}).status == 403
    assert browser.request("POST", "/google/verbinden", {**form, "version": "999"}).status == 409
    assert c.central.service.state.read().jobs == {}


def test_an_unrelated_draft_is_not_adopted_or_allowed_to_restore_an_old_connection(activated):
    c = activated
    setup = c.context.runtime.setup
    before = c.runtime.settings().timezone
    setup.save(c.actor, setup.state().version, "unrelated-draft", 1, {"timezone": "Pacific/Honolulu"})
    sign_in(c)
    c.runtime.advance()
    assert c.runtime.pending(c.actor, "google").status == "active"
    assert c.runtime.settings().timezone == before
    assert setup.state().patch == {"timezone": "Pacific/Honolulu"}
    assert setup.state().base_hash == c.runtime.revision()


def test_a_configuration_change_before_callback_cannot_be_overwritten(activated):
    c = activated
    _completed, _form = sign_in(c)
    cfg = c.runtime.settings().model_dump(mode="json")
    cfg["personal_info"] = "Changed concurrently"
    (c.context.tmp_path / "config.yaml").write_text(yaml.safe_dump(cfg), encoding="utf-8")
    c.runtime.advance()
    operation = c.runtime.pending(c.actor, "google")
    assert operation.status == "validated" and operation.error == "activation_failed"
    assert c.runtime.settings().personal_info == "Changed concurrently"
    assert c.runtime.settings().targets.google_connection == ""
