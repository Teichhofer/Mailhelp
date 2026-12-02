"""9.3.8/9.4: shared steps for Google Tasks sign-ins through the central sign-in service."""
from urllib.parse import parse_qs, urlsplit

import httpx
import yaml

from tests.fakes.oauth_paths import start


def use_google_tasks(c):
    path = c.context.tmp_path / "config.yaml"
    cfg = yaml.safe_load(path.read_text(encoding="utf-8"))
    cfg["targets"]["task_provider"] = "google_tasks"
    path.write_text(yaml.safe_dump(cfg), encoding="utf-8")


def with_task_lists(c):
    """Google Tasks answers the list choice and the access check; everything else goes on as before."""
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
