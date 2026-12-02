"""9.4: a failed Google activation names its cause instead of only "Aktivierung fehlgeschlagen".

Regression (kunde, 02.12.2026): the Google Tasks API was not enabled in the Cloud project. Google
answered the task-list request with 403 ``accessNotConfigured``; the page only said that the
activation had failed, and the cause could only be found with a diagnosis inside the container.
"""
import httpx

from tests.fakes.google_tasks_paths import sign_in, use_google_tasks, with_task_lists
from tests.fakes.hosted_web import central, fields  # noqa: F401
from tests.fakes.oauth_paths import activated  # noqa: F401

DISABLED = {"error": {"code": 403, "message": "Google Tasks API has not been used in project 1 before or it is "
                                              "disabled. secret-provider-text",
                      "errors": [{"reason": "accessNotConfigured"}],
                      "details": [{"reason": "SERVICE_DISABLED"}]}}


def tasks_api_disabled(c):
    original = c.runtime.transport

    def handle(request):
        if request.url.host == "tasks.googleapis.com":
            return httpx.Response(403, json=DISABLED)
        return original.handle_request(request)
    c.runtime.transport = httpx.MockTransport(handle)


def progress(c, operation):
    return c.context.web.browser.request("GET", "/google/kalender?auftrag=" + operation.id).body.decode()


def test_regression_a_disabled_tasks_api_is_named_and_the_configuration_stays(activated):
    c = activated
    use_google_tasks(c)
    tasks_api_disabled(c)
    before = c.runtime.settings().targets
    operation = sign_in(c, "tasks-granted")
    assert operation.status != "active" and operation.error == "activation_failed"
    assert c.runtime.engine.reason(operation.id) == "api_disabled.google_tasks"
    assert c.runtime.settings().targets == before
    page = progress(c, operation)
    assert "Google Tasks ist für diese Anmeldung noch nicht freigeschaltet." in page
    # A self-operated instance is its own operator: the place of the fix is shown, never Google's text.
    assert "Google Tasks API aktivieren" in page and "api_disabled.google_tasks" in page
    assert "secret-provider-text" not in page and "has not been used" not in page


def test_a_declined_tasks_scope_asks_to_grant_every_permission(activated):
    c = activated
    use_google_tasks(c)
    with_task_lists(c)
    operation = sign_in(c, "good")  # granular consent: calendar allowed, Tasks not
    assert c.runtime.engine.reason(operation.id) == "auth_reconnect"
    assert "Erneut verbinden und alle angefragten Berechtigungen erteilen." in progress(c, operation)


def test_a_later_success_clears_the_cause(activated):
    c = activated
    use_google_tasks(c)
    tasks_api_disabled(c)
    failed = sign_in(c, "tasks-granted")
    assert c.runtime.engine.reason(failed.id)
    with_task_lists(c)
    operation = c.runtime.resume(c.actor, "google", failed.id)
    c.runtime.advance()
    operation = c.runtime.engine.operation(operation.id)
    assert operation.status == "active", operation
    assert c.runtime.engine.reason(operation.id) == ""
    assert "notice-error" not in progress(c, operation)
