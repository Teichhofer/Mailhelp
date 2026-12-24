"""10.3.0 (Planung 10.3, AP 24): own sent messages in the conversation.

Acceptance: incoming mail, own reply and a further reply show three messages in order. A copy in a second
folder adds no second entry. Without the release sent mail stays out; after a revocation it is blocked at
once and deleted at the next poll. Synthetic mail; the IMAP server is a read-only double.
"""
from __future__ import annotations

from datetime import UTC, datetime, timedelta
from email.message import EmailMessage
from email.utils import format_datetime
from html import unescape
from types import SimpleNamespace as NS

import pytest
from pydantic import ValidationError

from mailhelp.config import Settings
from mailhelp.mailbox import sent_messages
from mailhelp.mailbox.imap import MailCandidate, UIDValidityChanged
from mailhelp.mailbox.sent_messages import SentArchive, SentSync, read, readable, released, state_name
from mailhelp.persistence.storage import JsonStore
from mailhelp.web.mail_threads import MailThreads
from tests.fakes.shared_profiles import ACCOUNT_ONE, profiled  # noqa: F401 - the fixture
from tests.fakes.shared_profiles import settings as profile_settings

OWN = frozenset({"ich@example.test", "alias@example.test"})
NOW = datetime(2026, 10, 20, 12, 0, tzinfo=UTC)


def raw(subject, body, *, sender="Ich <ich@example.test>", message_id="<s1@example.test>", reply_to=None,
        references=None, headers=None) -> bytes:
    message = EmailMessage()
    message["From"], message["To"], message["Subject"] = sender, "Schule <info@schule.test>", subject
    message["Cc"] = "Elternbeirat <beirat@schule.test>"
    message["Date"] = format_datetime(NOW)
    if message_id:
        message["Message-ID"] = message_id
    if reply_to:
        message["In-Reply-To"] = reply_to
    if references:
        message["References"] = references
    for name, value in (headers or {}).items():
        message[name] = value
    message.set_content(body)
    return message.as_bytes()


class Reader:
    """A read-only sent folder: metadata, UID filtering and body fetches; it records every call."""

    def __init__(self, messages, folder="Sent", account_id=ACCOUNT_ONE):
        self.folder, self.account_id = folder, account_id
        self.messages = messages  # uid -> (received, raw)
        self.uidvalidity, self.last_uidvalidity = 7, None
        self.calls: list[tuple] = []
        self.changed = False
        self.fail: Exception | None = None

    def discover_since(self, folder, after_uid, expected, *, max_count, historical_start):
        self.calls.append(("discover", folder, after_uid, expected))
        if self.fail is not None:
            raise self.fail
        if self.changed and expected is not None:
            raise UIDValidityChanged(folder, expected, self.uidvalidity)
        self.last_uidvalidity = self.uidvalidity
        found = [MailCandidate(folder, self.uidvalidity, uid, self.account_id, received)
                 for uid, (received, _raw) in sorted(self.messages.items())
                 if uid > after_uid and received >= historical_start]
        return found[:max_count]

    def fetch_uid(self, folder, uid, uidvalidity):
        from mailhelp.mailbox.imap import FetchedMail

        self.calls.append(("fetch", folder, uid))
        received, body = self.messages[uid]
        return FetchedMail(folder, uidvalidity, uid, body, self.account_id, received)


class Logger:
    def __init__(self):
        self.events = []

    def event(self, level, component, name, **fields):
        self.events.append((level, name, fields))


def config(tmp_path, **sent) -> Settings:
    cfg = profile_settings(tmp_path)
    boxes = [box.model_dump(mode="json") for box in cfg.imap.configured_mailboxes()]
    boxes[0].update(sent)
    return Settings.model_validate({**cfg.model_dump(mode="json"), "imap": {"batch_size": 25, "mailboxes": boxes}})


def service(tmp_path, reader, **sent):
    cfg = config(tmp_path, **sent)
    store = JsonStore(tmp_path / "state")
    source = NS(mailbox=cfg.imap.mailbox(1), reader=reader, account_id=reader.account_id)
    return NS(settings=cfg, store=store, logger=Logger(), sources=[source],
              orchestrator=NS(own_addresses=lambda account: OWN))


RELEASED = {"sent_folder": "Sent", "sent_enabled": True}


# --- reading --------------------------------------------------------------------------------------


def test_only_own_complete_messages_are_kept_without_quotes():
    body = "Ich liefere Freitag.\n\nAm 19.10. schrieb Schule:\n> Bitte bis Freitag."
    message = read(raw("Re: Material", body, reply_to="<a@schule.test>", references="<a@schule.test>"),
                   NOW, OWN, 10_000_000, "Europe/Berlin")
    assert message is not None and message.text == "Ich liefere Freitag."
    assert message.in_reply_to == ["<a@schule.test>"] and message.references == ["<a@schule.test>"]
    assert "Elternbeirat" in message.recipients and message.key == sent_messages.key_of("<s1@example.test>")
    assert read(raw("x", "y", sender="Alias <alias@example.test>"), NOW, OWN, 10_000_000, "UTC") is not None
    for refused in (raw("x", "y", sender="Fremd <fremd@example.test>"), raw("x", "y", message_id=None),
                    raw("x", "y", headers={"X-Mozilla-Draft-Info": "internal/draft; vcard=0"}),
                    raw("x", "y", headers={"X-Unsent": "1"}),
                    raw("x", "y", sender="Ich <ich@example.test>, Fremd <fremd@example.test>")):
        assert read(refused, NOW, OWN, 10_000_000, "UTC") is None
    assert read(raw("x", "y" * 5000), NOW, OWN, 100, "UTC") is None  # over the size limit

    class Broken:
        def get(self, name, default=None):
            raise ValueError("undecodable")

    assert sent_messages._header(Broken(), "From") == ""


def test_settings_keep_sent_mail_apart_from_sources_and_drafts(tmp_path):
    assert released(config(tmp_path, **RELEASED).imap.mailbox(1))
    assert not released(config(tmp_path, sent_folder="Sent").imap.mailbox(1)) and not released(None)
    for wrong in ({"sent_enabled": True}, {"sent_folder": "INBOX"}, {"sent_folder": "Drafts"}):
        with pytest.raises(ValidationError):
            config(tmp_path, **wrong)


# --- reading the folder ---------------------------------------------------------------------------


def test_without_release_nothing_is_read(tmp_path):
    reader = Reader({1: (NOW, raw("Re: A", "Antwort"))})
    SentSync(service(tmp_path, reader, sent_folder="Sent")).run()
    assert reader.calls == []


def test_released_messages_are_read_once_and_a_copy_adds_nothing(tmp_path):
    copy = raw("Re: A", "Antwort")
    reader = Reader({1: (NOW - timedelta(days=1), copy), 2: (NOW, copy),
                     3: (NOW, raw("Fremd", "x", sender="fremd@example.test", message_id="<f@x.test>"))})
    svc = service(tmp_path, reader, **RELEASED)
    SentSync(svc, clock=lambda: NOW).run()
    archive = sent_messages.load(svc.store, 1)
    assert list(archive.messages) == [sent_messages.key_of("<s1@example.test>")]
    assert (archive.last_uid, archive.skipped, archive.uidvalidity) == (3, 1, 7)
    assert ("fetch", "Sent", 3) in reader.calls
    # The next poll asks only for newer messages and fetches nothing again.
    reader.calls.clear()
    reader.messages[4] = (NOW, raw("Re: B", "Zweite", message_id="<s2@example.test>"))
    SentSync(svc, clock=lambda: NOW).run()
    assert reader.calls == [("discover", "Sent", 3, 7), ("fetch", "Sent", 4)]
    assert len(sent_messages.load(svc.store, 1).messages) == 2


def test_a_new_generation_or_folder_starts_over_and_failures_never_stop_mail(tmp_path):
    reader = Reader({1: (NOW, raw("Re: A", "Antwort"))})
    svc = service(tmp_path, reader, **RELEASED)
    SentSync(svc, clock=lambda: NOW).run()
    reader.changed = True
    SentSync(svc, clock=lambda: NOW).run()
    assert reader.calls[-2:] == [("discover", "Sent", 0, None), ("fetch", "Sent", 1)]
    archive = sent_messages.load(svc.store, 1)
    svc.store.save(state_name(1), archive.model_copy(update={"folder": "Alt"}).model_dump(mode="json"))
    reader.changed = False
    SentSync(svc, clock=lambda: NOW).run()
    assert sent_messages.load(svc.store, 1).folder == "Sent"
    reader.fail = OSError("Verbindung weg")
    SentSync(svc, clock=lambda: NOW).run()
    assert svc.logger.events[-1][1] == "sent_sync_failed"
    # A reader without fetching (a legacy double) is left alone.
    svc.sources = [NS(mailbox=svc.sources[0].mailbox, reader=object(), account_id=ACCOUNT_ONE)]
    SentSync(svc, clock=lambda: NOW).run()


def test_the_store_is_bounded_by_count_and_age(tmp_path, monkeypatch):
    monkeypatch.setattr(sent_messages, "MAX_MESSAGES", 2)
    reader = Reader({uid: (NOW - timedelta(days=uid), raw("Re", f"T{uid}", message_id=f"<m{uid}@example.test>"))
                     for uid in range(1, 4)})
    svc = service(tmp_path, reader, **RELEASED, historical_start=(NOW - timedelta(days=30)).isoformat())
    SentSync(svc, clock=lambda: NOW).run()
    kept = sent_messages.load(svc.store, 1).messages.values()
    assert sorted(message.text for message in kept) == ["T1", "T2"]
    SentSync(svc, clock=lambda: NOW + sent_messages.MAX_AGE + timedelta(days=2)).run()
    assert sent_messages.load(svc.store, 1).messages == {}


def test_a_revocation_deletes_and_blocks_at_once(tmp_path):
    reader = Reader({1: (NOW, raw("Re: A", "Antwort"))})
    svc = service(tmp_path, reader, **RELEASED)
    SentSync(svc, clock=lambda: NOW).run()
    assert len(readable(svc.store, svc.settings)) == 1
    revoked = config(tmp_path, sent_folder="Sent")
    # Blocked before the next poll: every reader checks the release itself.
    assert readable(svc.store, revoked) == [] and readable(svc.store, None) == []
    svc.store.save("sent-x", {"stray": True})
    svc.store.save(state_name(9), SentArchive(mailbox_id=9, account_id="9", folder="Sent").model_dump(mode="json"))
    svc.settings = revoked
    reader.calls.clear()
    SentSync(svc, clock=lambda: NOW).run()
    assert svc.store.names(sent_messages.PREFIX) == [] and reader.calls == []
    assert [event[1] for event in svc.logger.events].count("sent_revoked") == 3


def test_an_archive_of_another_folder_is_not_readable(tmp_path):
    svc = service(tmp_path, Reader({}), **RELEASED)
    svc.store.save(state_name(1), SentArchive(mailbox_id=1, account_id=ACCOUNT_ONE, folder="Alt")
                   .model_dump(mode="json"))
    assert readable(svc.store, svc.settings) == []


def test_the_poll_reads_the_sent_folder_before_new_mail(tmp_path, monkeypatch):
    from mailhelp.mailbox import mailbox_run, run_polling

    ran = []
    monkeypatch.setattr(sent_messages.SentSync, "run", lambda self: ran.append("sent"))
    service_ = NS(record_folder_lists=lambda: ran.append("folders"), sync_sent=lambda: SentSync(None).run(),
                  _mail_processing_halted=True, resume_pending=lambda budget: [])
    run_polling.poll(service_)
    assert ran == ["folders", "sent"]
    real = mailbox_run.MailboxRunService.__new__(mailbox_run.MailboxRunService)
    real.sync_sent()
    assert ran[-1] == "sent"


# --- the conversation -----------------------------------------------------------------------------


def item(mail_id, received, subject, own, reply_to=(), references=(), sender="Schule <info@schule.test>"):
    return {"id": mail_id, "account": ACCOUNT_ONE, "received": received.isoformat(), "updated": received.isoformat(),
            "sender": sender, "subject": subject,
            "thread_ids": {"own": (own,), "reply_to": tuple(reply_to), "references": tuple(references)}}


@pytest.fixture
def conversation(tmp_path):
    store = JsonStore(tmp_path / "state")
    cfg = config(tmp_path, **RELEASED)
    first = item("a" * 24, NOW - timedelta(hours=5), "Material", "<a@schule.test>")
    later = item("b" * 24, NOW + timedelta(hours=1), "Re: Material", "<b@schule.test>",
                 reply_to=("<s1@example.test>",), references=("<a@schule.test>", "<s1@example.test>"))
    items = [first, later]
    site = NS(archive=NS(queries=NS(items=lambda: items), configuration=NS(active=cfg)),
              views=NS(store=store), configured_timezone="Europe/Berlin")
    reply = read(raw("Re: Material", "Ich liefere Freitag.\n\n> Bitte bis Freitag.", reply_to="<a@schule.test>",
                     references="<a@schule.test>"), NOW, OWN, 10_000_000, "UTC")
    archive = SentArchive(mailbox_id=1, account_id=ACCOUNT_ONE, folder="Sent", messages={reply.key: reply},
                          synced_at=NOW)
    store.save(state_name(1), archive.model_dump(mode="json"))
    return NS(site=site, items=items, store=store, threads=MailThreads(site), cfg=cfg, tmp_path=tmp_path)


def entries(html: str) -> list[str]:
    return [part.split("</div>")[0] for part in unescape(html).split('<li class="thread-entry')[1:]]


def test_incoming_own_reply_and_further_reply_are_three_messages_in_order(conversation):
    html = conversation.threads.section("b" * 24)
    shown = entries(html)
    assert len(shown) == 3 and 'count">3<' in html
    assert "Material" in shown[0] and "Eigene Antwort" in shown[1] and "aria-current" in shown[2]
    assert "Ich liefere Freitag." in unescape(html) and "Bitte bis Freitag." not in unescape(html)
    # The reply names the sent message without a link: it has no mail page.
    assert 'href="/mail/sent-' not in html and "Antwort auf Re: Material" in unescape(html)
    assert conversation.threads.sent("sent-" + sent_messages.key_of("<s1@example.test>")) is not None


def test_a_copy_already_stored_as_mail_is_shown_once(conversation):
    conversation.items.append(item("c" * 24, NOW, "Re: Material", "<s1@example.test>", reply_to=("<a@schule.test>",),
                                   sender="Ich <ich@example.test>"))
    conversation.store.save("mail-touch", {})  # any archive change rebuilds the threads
    conversation.store.archive_revision += 1
    shown = entries(conversation.threads.section("b" * 24))
    assert len(shown) == 3 and not any("Eigene Antwort" in entry for entry in shown)


def test_after_a_revocation_the_reply_is_gone_from_the_conversation(conversation):
    assert "Eigene Antwort" in conversation.threads.section("b" * 24)
    conversation.site.archive.configuration = NS(active=config(conversation.tmp_path, sent_folder="Sent"))
    html = unescape(conversation.threads.section("b" * 24))
    assert "Eigene Antwort" not in html and "Ich liefere Freitag." not in html
    conversation.site.archive.configuration = None
    assert "Ich liefere Freitag." not in unescape(conversation.threads.section("b" * 24))


# --- settings and privacy -------------------------------------------------------------------------


def test_the_mailbox_page_explains_and_saves_the_release(profiled):
    web, setup = profiled.web, profiled.runtime.setup
    page = unescape(web.browser.request("GET", "/einstellungen/postfaecher/1?tab=history").body.decode())
    assert "Gesendete Nachrichten im Verlauf" in page and "Nicht freigegeben" in page
    assert "nichts wird gesendet oder markiert" in page
    web.store.save("mailbox-folders", {"schema_version": 1, "mailboxes": {"1": {"folders": [
        {"name": "Gesendet", "role": "sent"}, {"name": "INBOX", "role": "inbox"}]}}})
    assert "Der Server nennt als Gesendet-Ordner: Gesendet" in unescape(
        web.browser.request("GET", "/einstellungen/postfaecher/1?tab=history").body.decode())
    for field, value in (("sent_folder", " Gesendet "), ("sent_enabled", "true")):
        form = web.form("/einstellungen/postfaecher/1?tab=history", action="/einstellungen/postfaecher/speichern",
                        field=field)
        assert web.browser.request("POST", "/einstellungen/postfaecher/speichern",
                                   {**form, "value": value}).status == 303
    box = setup.draft_settings().imap.mailbox(1)
    assert (box.sent_folder, box.sent_enabled) == ("Gesendet", True)
    page = unescape(web.browser.request("GET", "/einstellungen/postfaecher/1?tab=history").body.decode())
    assert "Freigegeben; wird beim nächsten Abruf gelesen." in page
    form = web.form("/einstellungen/postfaecher/1?tab=history", action="/einstellungen/postfaecher/speichern",
                    field="sent_enabled", index=1)
    assert form.get("action") == "reset"
    assert web.browser.request("POST", "/einstellungen/postfaecher/speichern", form).status == 303
    form = web.form("/einstellungen/postfaecher/1?tab=history", action="/einstellungen/postfaecher/speichern",
                    field="sent_folder")
    assert web.browser.request("POST", "/einstellungen/postfaecher/speichern", {**form, "value": " "}).status == 303
    box = setup.draft_settings().imap.mailbox(1)
    assert (box.sent_folder, box.sent_enabled) == (None, False)


def test_released_and_read_messages_are_named_on_the_mailbox_and_privacy_pages(profiled):
    web = profiled.web
    active = config(profiled.tmp_path, **RELEASED)
    profiled.app.configuration.active = web.site.archive.configuration.active = active
    reply = read(raw("Re: A", "Antwort"), NOW, OWN, 10_000_000, "UTC")
    web.store.save(state_name(1), SentArchive(mailbox_id=1, account_id=ACCOUNT_ONE, folder="Sent",
                                              messages={reply.key: reply}).model_dump(mode="json"))
    html = unescape(web.browser.request("GET", "/datenschutz").body.decode())
    assert "Gesendete Nachrichten · Privat" in html and "Bis zum Widerruf" in html
    profiled.app.configuration.active = web.site.archive.configuration.active = config(profiled.tmp_path)
    assert "Gesendete Nachrichten · Privat" not in unescape(web.browser.request("GET", "/datenschutz").body.decode())
