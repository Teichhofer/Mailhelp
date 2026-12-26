"""The form for saved searches."""
from __future__ import annotations

import re
from html import unescape

ACTION = "/suche/gespeichert"


def html(browser, address, status=200):
    response = browser.request("GET", address if address.startswith("/") else "/suche?" + address)
    assert response.status == status
    return unescape(response.body.decode())


def form(page, action, **match):
    for body in re.findall(rf'<form method="post" action="{ACTION}"[^>]*>(.*?)</form>', page, re.S):
        values = dict(re.findall(r'<input type="(?:hidden|text)" name="([^"]+)" value="([^"]*)"', body))
        if values["action"] == action and all(values.get(key) == value for key, value in match.items()):
            return values
    raise AssertionError((action, match))


def save(browser, address, name):
    """Save the search of an address; the address of the saved one."""
    response = browser.request("POST", ACTION, {**form(html(browser, address), "save"), "name": name})
    assert response.status == 303, response.body.decode()
    return response.headers["Location"]
