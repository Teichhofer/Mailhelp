"""9.9.6 (AP 03): open pages follow their notices; late results of a replaced connection are discarded.

Synthetic events and simulated services only; nothing is written to a calendar or task list.
"""
from __future__ import annotations

import html
import json
import re
from threading import Event

import pytest

from mailhelp.app.application import Application
from mailhelp.external.connection_logger import ConnectionLogger
from mailhelp.external.contracts import TargetAccessError
from mailhelp.support.access_problems import AccessProblems
from mailhelp.support.metrics import MetricsRecorder, MetricsSettings
from mailhelp.web.banners import PAGE_BANNERS, SystemBanner, digest, notice_digest, page_notices
from mailhelp.web.pages import layout
from tests.fakes.customer_mode import signed_in
from tests.fakes.shared_application import Orch
from tests.fakes.shared_application import settings as app_settings
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.fakes.shared_web_auth import Browser
from tests.fakes.shared_web_v12 import configure

MISSING = {"service": "google_calendar", "cause": "target_missing", "profile": 1}
BANNER = 'data-banner="access:google_calendar:1:target_missing"'


def binding(event, generation, service="google_calendar", profile=1):
    return event, {"service": service, "profile": profile, "binding_generation": generation}


# --- late results of an older connection version -------------------------------------------------------


def test_regression_a_late_failure_of_the_replaced_connection_does_not_bring_the_notice_back():
    """Before 9.9.6 the access problems in memory knew no connection version: a check of the old calendar
    that ended after the new target was chosen showed "Ziel nicht gefunden" again."""
    problems = AccessProblems()
    problems.observe(*binding("binding_selected", "g1"))
    assert problems.observe("access_check_failed", {**MISSING, "binding_generation": "g1"}) is True
    assert problems.observe(*binding("binding_activated", "g2")) is True  # the chosen target clears it
    assert problems.current() == ()
    assert problems.observe("access_check_failed", {**MISSING, "binding_generation": "g1"}) is False
    assert problems.current() == ()
    # The new connection's own finding counts; a late success of the old one does not clear it.
    assert problems.observe("access_check_failed", {**MISSING, "binding_generation": "g2"}) is True
    assert problems.observe("access_confirmed", {**MISSING, "binding_generation": "g1"}) is False
    assert [item.cause for item in problems.current()] == ["target_missing"]
    assert problems.observe("access_confirmed", {**MISSING, "binding_generation": "g2"}) is True


def test_results_without_a_version_and_connections_without_a_binding_still_count():
    problems = AccessProblems()
    problems.observe(*binding("binding_activated", "g2"))
    assert problems.observe("access_check_failed", MISSING) is True  # no version: e.g. a CalDAV check
    assert problems.observe("access_check_failed", {**MISSING, "profile": 2, "binding_generation": "g1"}) is True
    # A binding without a usable version records nothing, so every later result of that service counts.
    problems.observe(*binding("binding_selected", "", "todoist"))
    problems.observe(*binding("binding_selected", 7, "todoist"))
    assert problems.observe("access_check_failed", {"service": "todoist", "cause": "login_rejected",
                                                    "binding_generation": "x"}) is True
    assert len(problems.current()) == 3


class Recorder:
    """Forwards events to the metrics like JsonlLogger.event and keeps their context."""

    def __init__(self, metrics: MetricsRecorder):
        self.metrics, self.events = metrics, []

    def event(self, level, module, event, **context):
        self.events.append((module, event, context))
        self.metrics.observe(event, {"service": module, **context})


class Calendar:
    """A simulated Google calendar writer of one connection version whose target is gone."""

    service = "google_calendar"

    def __init__(self, logger, settings, generation, during=None):
        targets = settings.targets.model_copy(update={"calendar_provider": "google", "task_provider": "todoist",
                                                      "google_connection": generation})
        self.logger, self.during = ConnectionLogger(logger, targets, 1), during

    def check_access(self):
        if self.during is not None:
            self.during()  # the new target is installed while this check still runs
        raise TargetAccessError("Kalender nicht gefunden")


class Service:
    """A simulated service whose read-only check succeeds."""

    def __init__(self, service=""):
        self.service = service

    def check_access(self):
        pass


@pytest.fixture
def setup(tmp_path):
    return Recorder(MetricsRecorder(tmp_path / "access.jsonl", MetricsSettings(), "standard")), app_settings(tmp_path)


def application(setup, calendar, todoist=None):
    recorder, settings = setup
    return Application(settings, object(), recorder, object(), Service(), object(), Service(),
                       todoist or Service("todoist"), calendar, Orch(), Event())


def test_the_access_check_tags_a_writer_result_with_its_connection_version(setup):
    """The race of the acceptance: the old calendar's check ends after the new target was chosen."""
    recorder, settings = setup

    def choose():
        recorder.event("INFO", "google_calendar", "binding_activated", profile=1, binding_generation="g2")

    app = application(setup, Calendar(recorder, settings, "g1", during=choose))
    app.confirm_access()
    failure = next(context for _, event, context in recorder.events if event == "access_check_failed")
    assert failure["binding_generation"] == "g1" and failure["cause"] == "target_missing"
    assert recorder.metrics.access_problems() == ()
    # The new writer's own result still counts.
    app.calendar = Calendar(recorder, settings, "g2")
    app.confirm_access()
    assert [item.cause for item in recorder.metrics.access_problems()] == ["target_missing"]


def test_services_without_a_connection_logger_keep_the_service_logger(setup):
    todoist = Service("todoist")
    todoist.logger = object()  # not a connection logger: the result goes to the service logger
    app = application(setup, Service("google_calendar"), todoist)
    app.confirm_access()
    assert ("todoist", "access_confirmed", {"profile": 1}) in setup[0].events


# --- open pages follow their notices ---------------------------------------------------------------------


def frame(browser, path):
    text = browser.request("GET", path).body.decode()
    url = re.search(r'data-state-url="([^"]+)"', text)
    notices = re.search(r'data-notices="([0-9a-f]{16})"', text)
    return text, html.unescape(url.group(1)) if url else "/api/stand", notices.group(1)


def state(browser, url):
    return json.loads(browser.request("GET", url, accept="application/json").body)


def test_two_open_windows_lose_the_notice_with_their_next_state_request(web, tmp_path):
    """Acceptance: after the target was chosen, every open window reloads at its next state request; a late
    failure of the old connection does not bring the notice back."""
    configure(web, tmp_path)
    metrics = web.site.archive.metrics
    metrics.observe(*binding("binding_selected", "g1"))
    metrics.observe("access_check_failed", {**MISSING, "binding_generation": "g1"})
    windows = [(web.browser, "/status"), (signed_in(web), "/einstellungen"), (web.browser, "/mails"),
               (web.browser, "/")]
    shown = []
    for browser, path in windows:
        text, url, notices = frame(browser, path)
        assert BANNER in text and state(browser, url)["notices"] == notices
        shown.append((browser, path, url, notices))
    assert [item[2] for item in shown] == ["/api/stand?seite=status", "/api/stand?seite=hinweise",
                                           "/api/stand?seite=verbindungen", "/api/stand"]
    metrics.observe(*binding("binding_activated", "g2"))
    for browser, path, url, notices in shown:
        assert state(browser, url)["notices"] != notices  # the page reloads
        text, _, fresh = frame(browser, path)
        assert BANNER not in text and state(browser, url)["notices"] == fresh
    metrics.observe("access_check_failed", {**MISSING, "binding_generation": "g1"})
    for browser, path, url, _ in shown:
        assert BANNER not in frame(browser, path)[0] and state(browser, url)["notices"] == fresh


def test_regression_the_status_page_reloads_when_a_notice_disappears(web, tmp_path):
    """Before 9.9.6 the status page's state answer left the notices out: after the target was chosen, the
    open status page kept the notice until it was reloaded by hand."""
    configure(web, tmp_path)
    metrics = web.site.archive.metrics
    metrics.observe("access_check_failed", MISSING)
    before = state(web.browser, "/api/stand?seite=status")
    metrics.observe(*binding("binding_activated", "g2"))  # the target was chosen
    after = state(web.browser, "/api/stand?seite=status")
    assert after != before  # the open status page reloads
    text, url, notices = frame(web.browser, "/status")
    assert url == "/api/stand?seite=status" and after["notices"] == notices and BANNER not in text


@pytest.mark.parametrize("query", ["", "?seite=verbindungen", "?seite=status", "?seite=hinweise"])
def test_every_state_answer_names_the_notices_of_its_session(web, tmp_path, query):
    configure(web, tmp_path)
    empty = state(web.browser, "/api/stand" + query)["notices"]
    web.site.archive.metrics.observe("access_check_failed", MISSING)
    assert state(web.browser, "/api/stand" + query)["notices"] not in {empty, None}


def test_the_notice_state_needs_the_web_sign_in(web):
    assert Browser(web.app).request("GET", "/api/stand?seite=hinweise", accept="application/json").status == 401


def test_the_page_frame_names_its_notices_and_where_to_ask_for_them():
    banners = (SystemBanner("restart", "warn", "Neustart nötig"),)
    outside = layout("Fehler", "<p>Inhalt</p>")  # a guest's error page: no session, nothing to ask
    assert page_notices() is None and notice_digest() == digest(())
    token = PAGE_BANNERS.set(lambda: banners)
    try:
        plain = layout("Seite", "<p>Inhalt</p>")
        own = layout("Status", "<p>Inhalt</p>", fingerprint="abc", state_url="/api/stand?seite=status")
        overview = layout("Offen", "<p>Inhalt</p>", fingerprint="abc")
        guest = layout("Anmelden", "<p>Inhalt</p>", signed_in=False)
        assert notice_digest() == digest(banners) and page_notices() == banners
    finally:
        PAGE_BANNERS.reset(token)
    assert page_notices() is None
    assert f'data-notices="{digest(banners)}"' in plain and 'data-state-url="/api/stand?seite=hinweise"' in plain
    assert "data-fingerprint" not in plain and 'data-banner="restart"' in plain
    assert 'data-state-url="/api/stand?seite=status"' in own and f'data-notices="{digest(banners)}"' in own
    assert "data-state-url" not in overview  # the overview asks /api/stand, which names the notices too
    for text in (guest, outside):
        assert "data-notices" not in text and "data-state-url" not in text and "data-banner" not in text
