"""Forms of the personal view (10.7), read from the page like a browser does."""
from __future__ import annotations

import re
from html import unescape

PATH = "/ansicht"


def html(browser, path=PATH):
    response = browser.request("GET", path)
    assert response.status == 200, (path, response.status)
    return response.body.decode()


def form(browser, action, path=PATH, **match):
    """The hidden and default values of the form that carries *action* (and every value of *match*)."""
    for body in re.findall(r'<form method="post" action="/ansicht/aktion"[^>]*>(.*?)</form>', html(browser, path), re.S):
        values = {name: unescape(value) for name, value in
                  re.findall(r'<input type="hidden" name="([^"]+)" value="([^"]*)"', body)}
        if values.get("action") == action and all(values.get(key) == value for key, value in match.items()):
            return values
    raise AssertionError(f"no form {action} {match}")


def post(browser, values, **changes):
    return browser.request("POST", "/ansicht/aktion", {**values, **changes})


__all__ = ["PATH", "form", "html", "post"]
