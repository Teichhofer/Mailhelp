"""9.3.8: a profile that writes to Google Tasks asks the central sign-in for the additional Tasks scope."""
from urllib.parse import parse_qs, urlsplit

import yaml

from inboxstride_auth.models import TASKS_SCOPE
from tests.fakes.google_tasks_paths import sign_in, use_google_tasks, with_task_lists
from tests.fakes.hosted_web import central, fields  # noqa: F401
from tests.fakes.oauth_paths import activated, start, tamper  # noqa: F401


def scopes(location):
    return parse_qs(urlsplit(location).query)["scope"][0].split()


def test_only_a_profile_with_google_tasks_asks_for_the_tasks_scope(activated):
    c = activated
    _form, calendar_only = start(c)
    assert TASKS_SCOPE not in scopes(calendar_only)
    use_google_tasks(c)
    _form, with_tasks = start(c)
    assert TASKS_SCOPE in scopes(with_tasks) and "https://www.googleapis.com/auth/calendar.events" in scopes(with_tasks)


def test_an_old_sign_in_service_without_the_tasks_scope_is_refused_before_google(activated):
    c = activated
    use_google_tasks(c)
    tamper(c, "/intern/providers", lambda answer: {**answer, "features": ["slot"]})
    page = c.context.web.browser.request("GET", "/google/verbinden?profile=1")
    answer = c.context.web.browser.request("POST", "/google/verbinden", fields(page.body.decode(), "/google/verbinden"))
    assert answer.status != 303 and "accounts.google.com" not in answer.headers.get("Location", "")


def test_a_granted_tasks_scope_activates_calendar_and_task_list_through_one_sign_in(activated):
    c = activated
    use_google_tasks(c)
    seen = with_task_lists(c)
    operation = sign_in(c, "tasks-granted")
    assert operation.status == "active", operation
    targets = c.runtime.settings().targets
    assert (targets.task_provider, targets.google_tasks_list) == ("google_tasks", "L-7")
    assert targets.google_connection == operation.candidate and seen


def test_a_declined_tasks_scope_keeps_the_previous_configuration(activated):
    c = activated
    use_google_tasks(c)
    with_task_lists(c)
    before = c.runtime.settings().targets
    operation = sign_in(c, "good")  # Google's granular consent: calendar allowed, Tasks not
    assert operation.status != "active" and operation.error == "activation_failed"
    assert c.runtime.settings().targets == before
