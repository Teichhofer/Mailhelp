"""9.3.8: a profile that writes to Google Tasks asks the central sign-in for the additional Tasks scope."""
from urllib.parse import parse_qs, urlsplit

import yaml

from inboxstride_auth.models import TASKS_SCOPE
from tests.fakes.hosted_web import central, fields  # noqa: F401
from tests.fakes.oauth_paths import activated, start, tamper  # noqa: F401


def scopes(location):
    return parse_qs(urlsplit(location).query)["scope"][0].split()


def use_google_tasks(c):
    path = c.context.tmp_path / "config.yaml"
    cfg = yaml.safe_load(path.read_text(encoding="utf-8"))
    cfg["targets"]["task_provider"] = "google_tasks"
    path.write_text(yaml.safe_dump(cfg), encoding="utf-8")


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


def with_task_lists(c):
    """Google Tasks answers the list choice and the access check; everything else goes on as before."""
    import httpx
    original, seen = c.runtime.transport, []

    def handle(request):
        if request.url.host == "tasks.googleapis.com":
            seen.append(request.url.path)
            assert request.method == "GET", "an OAuth sign-in must never write a task"
            if request.url.path.endswith("/lists"):
                return httpx.Response(200, json={"items": [{"id": "L-7", "title": "Familie"}]})
            return httpx.Response(200, json={"id": "L-7", "title": "Familie"})
        return original.handle_request(request)
    c.runtime.transport = httpx.MockTransport(handle)
    return seen


def sign_in(c, code):
    _form, location = start(c)
    receipt = parse_qs(urlsplit(c.central.google_return(location, code=code)).query)["beleg"][0]
    operation = c.runtime.complete(c.actor, "google", receipt)
    c.runtime.advance()
    return c.runtime.engine.operation(operation.id)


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
