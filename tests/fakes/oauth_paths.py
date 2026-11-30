"""Driving a hosted profile activation step by step (shared by the 9.0 path tests and the 9.2.3 orphan tests)."""
from urllib.parse import parse_qs, urlsplit

import pytest
import yaml

from tests.fakes.hosted_web import fields
from tests.fakes.oauth_90 import profile_runtime


@pytest.fixture
def activated(configured, central):
    context = profile_runtime(configured, central)
    yield context
    context.runtime.close()


class Tampered:
    """The real central client whose answers for one route are changed or fail once."""

    def __init__(self, client, route, change):
        self.client, self.route, self.change = client, route, change

    def post(self, path, data):
        if path == self.route and self.change is not None:
            change, self.change = self.change, None
            return change(self.client.post(path, data))
        return self.client.post(path, data)


def tamper(c, route, change):
    hub = Tampered(c.central.client(), route, change)
    c.runtime.hub = lambda: hub
    return hub


def start(c, profile=1):
    browser = c.context.web.browser
    page = browser.request("GET", f"/google/verbinden?profile={profile}")
    form = fields(page.body.decode(), "/google/verbinden")
    answer = browser.request("POST", "/google/verbinden", form)
    assert answer.status == 303, answer.body
    return form, answer.headers["Location"]


def validated(c, profile=1):
    form, location = start(c, profile)
    receipt = parse_qs(urlsplit(c.central.google_return(location)).query)["beleg"][0]
    operation = c.runtime.complete(c.actor, "google", receipt)
    assert operation.status == "validated"
    return form, operation


def failing(error):
    def change(_answer):
        raise error
    return change


def forget(c, profile=1):
    """The drift found on the VPS on 30.11.2026: the configuration lost its reference to the active access."""
    path = c.context.tmp_path / "config.yaml"
    cfg = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert profile == 1
    cfg["targets"]["google_connection"] = ""
    path.write_text(yaml.safe_dump(cfg), encoding="utf-8")
