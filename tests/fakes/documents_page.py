"""Stored documents and the form of the document archive (synthetic data only)."""
from __future__ import annotations

from hashlib import sha256

from mailhelp.config import OriginalAttachmentSettings
from mailhelp.processing.attachments import AttachmentCache
from tests.fakes.shared_vision import mail
from tests.fakes.shared_web_actions import MAIL1
from tests.scenarios.web_scenario import mail_id

PATH = "/dokumente"
OPEN = PATH + "?id=" + MAIL1 + "-0"


def put(web, text, number=1, **fields):
    name = "mail-" + mail_id(number)
    state = web.store.load(name)
    state["mail"] = {"text": "source", "extracted_attachments": [
        {"filename": "Info.pdf", "content_type": "application/pdf", "text": text,
         "sha256": sha256(text.encode()).hexdigest(), **fields}]}
    web.store.save(name, state)


def page(web, path=PATH):
    response = web.browser.request("GET", path)
    assert response.status == 200
    return response.body.decode()


def action(web, name, path=OPEN, **match):
    return web.form(path, action=PATH, **{"operation": name}, **match)


def send(web, form, **changes):
    return web.browser.request("POST", PATH, {**form, **changes}).status


def original(web, number, text):
    put(web, text, number)
    raw = mail(("Info.pdf", "application", "pdf", b"%PDF-1.7 " + text.encode()))
    AttachmentCache(web.store).prepare(mail_id(number), raw, [{}], OriginalAttachmentSettings())
