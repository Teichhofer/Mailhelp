"""9.9.1 (AP 09): stored calendar and task-list targets are checked by id and right, with reads only.

Regression: until 9.9.0 a deleted Google calendar (HTTP 404) was stored as "access refused" in the sign-in
status. That notice hid the access check's "target not found" and led to "Verbindung prüfen" or a new
sign-in instead of choosing a calendar. A read-only target passed the check and only failed when writing.
Synthetic data and simulated services only.
"""
from __future__ import annotations

from datetime import UTC, datetime
from threading import Event

import httpx
import pytest

from mailhelp.app.application import Application
from mailhelp.external.caldav import AppleReminders, CalDavCalendar, CalDavTasks
from mailhelp.external.contracts import CalendarAccessError, TargetAccessError
from mailhelp.external.google_tasks import GoogleTasks
from mailhelp.external.http_writer import HttpWriter
from mailhelp.external.microsoft_calendar import OutlookCalendar
from mailhelp.external.microsoft_todo import MicrosoftTodo
from mailhelp.external.pending_target import PendingTarget
from mailhelp.i18n import Locale, use_locale
from mailhelp.persistence.storage import JsonStore
from mailhelp.runtime.failure_reasons import access_cause
from mailhelp.support.access_problems import AccessProblem, AccessProblems
from mailhelp.support.connection_health import ConnectionHealthRecorder, classify, current
from mailhelp.support.metrics import MetricsRecorder, MetricsSettings
from mailhelp.web.banners import render_banners
from mailhelp.web.connection_state import ConnectionStates
from mailhelp.web.problem_banners import ProblemFacts, problem_banners
from mailhelp.web.status_accounts import AccountInfo, account_rows
from tests.fakes.shared_application import Orch
from tests.fakes.shared_application import settings as app_settings

T0 = datetime(2026, 12, 18, 9, 0, tzinfo=UTC)
WRITES = {"POST", "PUT", "PATCH", "DELETE"}


class Token:
    def access_token(self):
        return "short"

    def invalidate(self):
        pass


class Api:
    """A provider that answers GET and PROPFIND from a table and records every request."""

    def __init__(self, answers):
        self.answers, self.requests = answers, []

    def __call__(self, request):
        self.requests.append(request)
        for (method, path), answer in self.answers.items():
            if request.method == method and request.url.path.endswith(path):
                status, body = answer
                if isinstance(body, bytes):
                    return httpx.Response(status, content=body, request=request)
                return httpx.Response(status, json=body, request=request)
        return httpx.Response(404, json={}, request=request)

    @property
    def transport(self):
        return httpx.MockTransport(self)

    def no_writes(self):
        return not any(request.method in WRITES for request in self.requests)


def google_calendar(api, target="cal-1"):
    return HttpWriter("google_calendar", Token(), target, transport=api.transport, calendar_timezone="UTC")


def calendar_api(role, summary="Familie"):
    return Api({("GET", "/calendars/cal-1"): (200, {"id": "cal-1", "summary": summary}),
                ("GET", "/users/me/calendarList/cal-1"): role})


# --- Google Calendar ------------------------------------------------------------------------------


@pytest.mark.parametrize(("role", "rights"), [
    ((200, {"id": "cal-1", "accessRole": "owner"}), "writable"),
    ((200, {"id": "cal-1", "accessRole": "writer"}), "writable"),
    ((403, {"error": {"errors": [{"reason": "insufficientPermissions"}]}}), "unchecked"),  # no list right
    ((404, {}), "unchecked"),  # a calendar shared by link, not in the list
    ((200, {"id": "cal-1", "accessRole": 5}), "unchecked"),
    ((200, b"kein json"), "unchecked"),
    ((200, b"[1]"), "unchecked"),
])
def test_google_calendar_names_the_right_only_when_the_list_proves_it(role, rights):
    api = calendar_api(role)
    writer = google_calendar(api)
    assert writer.check_target() == rights
    assert api.no_writes() and {request.method for request in api.requests} == {"GET"}
    writer.close()


@pytest.mark.parametrize("role", ["reader", "freeBusyReader"])
def test_a_read_only_google_calendar_is_refused_with_its_own_reason(role):
    api = calendar_api((200, {"id": "cal-1", "accessRole": role}))
    writer = google_calendar(api)
    with pytest.raises(TargetAccessError) as raised:
        writer.check_target()
    assert raised.value.reason == "read_only" and access_cause(raised.value) == "read_only"
    assert api.no_writes()
    writer.close()


def test_a_renamed_calendar_with_the_same_id_stays_valid():
    for summary in ("Familie", "Familie (alt) – umbenannt"):
        api = calendar_api((200, {"id": "cal-1", "summary": summary, "accessRole": "owner"}), summary)
        writer = google_calendar(api)
        assert writer.check_target() == "writable"
        writer.close()


def test_a_deleted_google_calendar_is_a_missing_target():
    api = Api({})
    writer = google_calendar(api)
    with pytest.raises(CalendarAccessError) as raised:
        writer.check_target()
    assert access_cause(raised.value) == "target_missing"
    writer.close()


def test_todoist_names_no_right():
    api = Api({("GET", "/projects/p1"): (200, {"id": "p1"})})
    writer = HttpWriter("todoist", "token", "p1", transport=api.transport)
    assert writer.check_target() == "unchecked"
    writer.close()


# --- Outlook, Microsoft To Do, Google Tasks -----------------------------------------------------------


@pytest.mark.parametrize(("body", "rights"), [({"canEdit": True}, "writable"), ({}, "unchecked"),
                                              (b"kaputt", "unchecked")])
def test_outlook_reads_can_edit(body, rights):
    api = Api({("GET", "/me/calendars/c1"): (200, body)})
    writer = OutlookCalendar(Token(), "c1", transport=api.transport)
    assert writer.check_target() == rights and api.no_writes()
    writer.close()


def test_a_read_only_outlook_calendar_and_a_missing_one():
    writer = OutlookCalendar(Token(), "c1", transport=Api({("GET", "/me/calendars/c1"): (200, {"canEdit": False})})
                             .transport)
    with pytest.raises(TargetAccessError, match="schreibgeschützt"):
        writer.check_target()
    writer.close()
    for status, cause in ((404, "target_missing"), (403, "permission")):
        writer = OutlookCalendar(Token(), "c1", transport=Api({("GET", "/me/calendars/c1"): (status, {})}).transport)
        with pytest.raises(CalendarAccessError) as raised:
            writer.check_target()
        assert access_cause(raised.value) == cause
        writer.close()


@pytest.mark.parametrize(("body", "rights"), [({"isOwner": True}, "writable"), ({"isOwner": False}, "unchecked"),
                                              (b"kaputt", "unchecked")])
def test_microsoft_todo_proves_only_own_lists(body, rights):
    api = Api({("GET", "/me/todo/lists/l1"): (200, body)})
    writer = MicrosoftTodo(Token(), "l1", transport=api.transport)
    assert writer.check_target() == rights and api.no_writes()
    writer.close()


def test_google_tasks_lists_are_writable_once_found():
    api = Api({("GET", "/users/@me/lists/l1"): (200, {"id": "l1", "title": "Neu benannt"})})
    writer = GoogleTasks(Token(), "l1", transport=api.transport)
    assert writer.check_target() == "writable" and api.no_writes()
    writer.close()


# --- CalDAV ------------------------------------------------------------------------------------------


def multistatus(privileges=None, component="VTODO"):
    rights = ("" if privileges is None else "<d:current-user-privilege-set>" + "".join(
        f"<d:privilege><d:{name}/></d:privilege>" for name in privileges) + "</d:current-user-privilege-set>")
    return (f'<?xml version="1.0"?><d:multistatus xmlns:d="DAV:" xmlns:c="urn:ietf:params:xml:ns:caldav">'
            f'<d:response><d:href>/tasks/</d:href><d:propstat><d:prop><d:resourcetype><d:collection/>'
            f'<c:calendar/></d:resourcetype><c:supported-calendar-component-set><c:comp name="{component}"/>'
            f'</c:supported-calendar-component-set>{rights}</d:prop></d:propstat></d:response>'
            f'</d:multistatus>').encode()


URL = "https://dav.example.test/tasks/"


@pytest.mark.parametrize(("privileges", "rights"), [
    (["read", "write"], "writable"), (["read", "bind"], "writable"), (["all"], "writable"),
    (["read", "write-content"], "writable"), (None, "unchecked")])
def test_caldav_reads_the_privileges_of_the_account(privileges, rights):
    api = Api({("PROPFIND", "/tasks/"): (207, multistatus(privileges))})
    writer = CalDavTasks(URL, "anna", "app-password", transport=api.transport)
    assert writer.check_target() == rights
    assert {request.method for request in api.requests} == {"PROPFIND"}
    assert b"current-user-privilege-set" in api.requests[0].content
    writer.close()


def test_a_read_only_caldav_task_list_is_refused_and_a_missing_one_named():
    api = Api({("PROPFIND", "/tasks/"): (207, multistatus(["read", "read-acl"]))})
    for kind in (CalDavTasks, AppleReminders):
        writer = kind(URL, "anna", "app-password", transport=api.transport)
        with pytest.raises(TargetAccessError) as raised:
            writer.check_target()
        assert access_cause(raised.value) == "read_only"
        writer.close()
    for status, cause in ((404, "target_missing"), (403, "permission")):
        writer = CalDavCalendar(URL, "anna", "app-password", calendar_timezone="UTC",
                                transport=Api({("PROPFIND", "/tasks/"): (status, b"")}).transport)
        with pytest.raises(CalendarAccessError) as raised:
            writer.check_target()
        assert access_cause(raised.value) == cause
        writer.close()


# --- the access check and what the user sees ---------------------------------------------------------


class MetricsLogger:
    def __init__(self, metrics):
        self.metrics, self.events = metrics, []

    def event(self, level, module, event, **context):
        self.events.append((module, event, context))
        self.metrics.observe(event, {"service": module, **context})


class Service:
    def check_access(self):
        pass


def application(tmp_path, calendar, todoist):
    logger = MetricsLogger(MetricsRecorder(tmp_path / "access.jsonl", MetricsSettings(), "standard"))
    return Application(app_settings(tmp_path), object(), logger, object(), Service(), object(), Service(),
                       todoist, calendar, Orch(), Event())


def test_the_access_check_reports_rights_and_the_matching_dialog_for_each_case(tmp_path):
    deleted = google_calendar(Api({}))
    read_only = CalDavTasks(URL, "anna", "app-password",
                            transport=Api({("PROPFIND", "/tasks/"): (207, multistatus(["read"]))}).transport)
    app = application(tmp_path, deleted, read_only)
    app.confirm_access()
    problems = {(item.service, item.cause) for item in app.logger.metrics.access_problems()}
    assert problems == {("google_calendar", "target_missing"), ("caldav_tasks", "read_only")}
    text = render_banners(problem_banners(ProblemFacts(access=app.logger.metrics.access_problems()), "UTC",
                                          operator=True))
    assert "<strong>Google Kalender: Das gewählte Ziel wurde nicht gefunden.</strong>" in text
    assert 'href="/google/kalender/wechseln?profile=1">Ziel auswählen</a>' in text
    assert "<strong>CalDAV-Aufgaben: Das gewählte Ziel ist schreibgeschützt.</strong>" in text
    assert 'href="/einstellungen/zielprofile">Ziel auswählen</a>' in text
    missing = application(tmp_path, PendingTarget("calendar", "google", 1, "google"), read_only)
    missing.confirm_access()
    assert ("google_calendar", "target_pending") in {(item.service, item.cause)
                                                     for item in missing.logger.metrics.access_problems()}
    writable = application(tmp_path, google_calendar(calendar_api((200, {"accessRole": "owner"}))),
                           CalDavTasks(URL, "anna", "app-password", transport=Api(
                               {("PROPFIND", "/tasks/"): (207, multistatus())}).transport))
    writable.confirm_access()
    confirmed = {module: context.get("rights") for module, event, context in writable.logger.events
                 if event == "access_confirmed"}
    assert confirmed["google_calendar"] == "writable" and confirmed["caldav_tasks"] == "unchecked"
    assert writable.logger.metrics.access_problems() == ()


def test_the_status_page_names_an_unproven_right_as_unchecked():
    accounts = (AccountInfo("google_calendar:1", "Google Kalender", True),
                AccountInfo("caldav_tasks:1", "CalDAV-Aufgaben", True),
                AccountInfo("todoist:1", "Todoist", True))
    runtime = {"accounts": {
        "google_calendar:1": {"status": "ready", "checked_at": T0.isoformat(), "rights": "writable"},
        "caldav_tasks:1": {"status": "ready", "checked_at": T0.isoformat(), "rights": "unchecked"},
        "todoist:1": {"status": "ready", "checked_at": T0.isoformat()}}}
    states = ConnectionStates(observed=runtime["accounts"])  # 9.10.0: the state every page shows
    rows = dict(account_rows(accounts, states, __import__("zoneinfo").ZoneInfo("UTC")))
    assert '<span class="meta">Schreibrecht geprüft</span>' in rows["Google Kalender"]
    assert '<span class="meta">Schreibrecht ungeprüft</span>' in rows["CalDAV-Aufgaben"]
    assert "Schreibrecht" not in rows["Todoist"]
    with use_locale(Locale.EN):
        assert "write access not verified" in dict(account_rows(accounts, states, __import__("zoneinfo").ZoneInfo(
            "UTC")))["CalDAV-Aufgaben"]


def test_metrics_keep_the_right_only_from_a_confirmed_check(tmp_path):
    metrics = MetricsRecorder(tmp_path / "m.jsonl", MetricsSettings(), "standard")
    metrics.observe("access_confirmed", {"service": "google_calendar", "profile": 2, "rights": "writable"})
    metrics.observe("access_confirmed", {"service": "todoist", "profile": 1, "rights": "erfunden"})
    accounts = metrics.runtime()["accounts"]
    assert accounts["google_calendar:2"]["rights"] == "writable" and "rights" not in accounts["todoist:1"]


# --- sign-in and target kept apart --------------------------------------------------------------------


def failed(problems, cause, service="google_calendar", number=1):
    return problems.observe("access_check_failed", {"service": service, "profile": number, "cause": cause})


def test_a_refused_sign_in_hides_but_keeps_the_target_finding():
    problems = AccessProblems(lambda: T0)
    assert failed(problems, "target_missing")
    assert failed(problems, "login_rejected")  # the sign-in fails: the target cannot be checked now
    assert [item.cause for item in problems.current()] == ["login_rejected"]
    assert not failed(problems, "network")  # an outage changes nothing
    assert failed(problems, "target_missing")  # the provider answered: the sign-in works again
    assert [item.cause for item in problems.current()] == ["target_missing"]
    assert not failed(problems, "target_missing")  # the same finding again is no change
    assert failed(problems, "scope_missing", "google_tasks", 2)
    assert problems.observe("access_confirmed", {"service": "google_calendar", "profile": 1})
    assert [(item.service, item.cause) for item in problems.current()] == [("google_tasks", "scope_missing")]
    problems.observe("access_round_started", {})
    failed(problems, "scope_missing", "google_tasks", 2)
    assert not problems.observe("access_round_finished", {})  # everything shown was checked again
    failed(problems, "read_only", "todoist")
    problems.observe("access_round_started", {})
    failed(problems, "read_only", "todoist")
    assert problems.observe("access_round_finished", {})  # google_tasks was no longer checked
    assert [item.service for item in problems.current()] == ["todoist"]


def test_regression_a_deleted_calendar_is_no_refused_access_in_the_sign_in_status(tmp_path):
    for context in ({"status": 404}, {"status": 403, "reason": "accessNotConfigured"}):
        assert classify("target_access_failed", {"service": "google_calendar", "profile": 1, **context}) is None
    assert classify("target_access_failed", {"service": "google_calendar", "status": 403})[3] == "permission_denied"
    with JsonStore(tmp_path / "data") as store:
        health = ConnectionHealthRecorder(store, lambda: T0)
        writer = HttpWriter("google_calendar", Token(), "geloescht", transport=Api({}).transport,
                            calendar_timezone="UTC",
                            logger=type("L", (), {"event": lambda _self, _level, module, event, **context:
                                                  health.observe(event, {"service": module, **context})})())
        with pytest.raises(CalendarAccessError):
            writer.check_access()
        writer.close()
        assert current(store) == ()  # until 9.9.0: "Zugriff verweigert" hid "Ziel auswählen"


def test_the_target_notices_lead_to_choosing_a_target_in_english_too():
    with use_locale(Locale.EN):
        text = render_banners(problem_banners(ProblemFacts(access=(
            AccessProblem("outlook_calendar", 1, "read_only", T0),)), "UTC", operator=True))
    assert "The chosen target is read-only." in text


def test_a_provider_without_a_named_right_reports_unchecked_after_a_successful_read():
    """Notion and other providers rely on the default: the read-only check, then "unchecked"."""
    from mailhelp.external.contracts import TargetWriter

    class Reading(TargetWriter):
        service, role, target, label = "notion", "tasks", "db", "Notion"

        def __init__(self, error=None):
            self.error, self.reads = error, 0

        def check_access(self):
            self.reads += 1
            if self.error:
                raise self.error

        def reconcile(self, key):
            raise AssertionError("never during a check")

        def prepare(self, proposal, key):
            raise AssertionError("never during a check")

        def close(self):
            pass

    writer = Reading()
    assert writer.check_target() == "unchecked" and writer.reads == 1
    with pytest.raises(TargetAccessError):
        Reading(TargetAccessError("weg")).check_target()
