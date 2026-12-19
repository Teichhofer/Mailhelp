"""9.11.0 (Planung 9.11, AP 24): the mail page shows the conversation a mail belongs to.

Each entry links its stored mail, says why it belongs to the thread and shows only what that mail wrote
itself. A deleted mail leaves the thread, and text quoted from it does not come back through a reply.
No AI service is involved; synthetic data only.
"""
from __future__ import annotations

import re
from datetime import timedelta

from mailhelp.domain.mail import DisplayHeaders, MailState
from tests.fakes.shared_web_actions import web as web  # noqa: F401 - the fixture
from tests.scenarios.web_scenario import ACCOUNT, NOW, mail_id


def save(web, number, subject, text, *, sender="Schule <info@schule.test>", own="", reply_to="", references="",
         account=ACCOUNT, hours=0):
    headers = {"from": sender, "subject": subject, "message_id": own, "in_reply_to": reply_to,
               "references": references}
    state = MailState(
        id=mail_id(number), config_fingerprint="f" * 64,
        imap={"account_id": account, "folder": "INBOX", "uidvalidity": 1, "uid": number},
        display_headers=DisplayHeaders(sender=sender, subject=subject), created_at=NOW, updated_at=NOW,
        mail={"headers": headers, "text": text, "message_ids": [own] if own else [],
              "date_header_parsed": (NOW + timedelta(hours=hours)).isoformat(),
              "metadata": {"attachments_omitted": 0, "text_shortened": False}})
    web.store.save(f"mail-{mail_id(number)}", state.model_dump(mode="json"))


def page(web, number):
    response = web.browser.request("GET", f"/mail/{mail_id(number)}")
    assert response.status == 200, response.status
    return response.body.decode()


def card(body):
    found = re.findall(r'<section class="card mail-thread".*?</section>', body, re.S)
    return found[0] if found else ""


def conversation(web):
    save(web, 60, "Elternabend", "Der Elternabend ist am 9.1. um 19 Uhr.\n\nBitte bis Freitag anmelden.",
         own="<60@schule.test>")
    save(web, 61, "Re: Elternabend", "Wir kommen zu zweit.\n> Bitte bis Freitag anmelden.",
         sender="Eltern <eltern@familie.test>", own="<61@familie.test>", reply_to="<60@schule.test>", hours=2)
    save(web, 62, "Re: Elternabend", "Neue Uhrzeit: 19:30 Uhr.\n\nAm 01.12. schrieb Eltern:\nWir kommen zu zweit.",
         own="<62@schule.test>", references="<60@schule.test> <61@familie.test>", hours=5)


def test_the_mail_page_lists_the_conversation_with_sources_and_reasons(web):
    conversation(web)
    budget = web.store.peek("llm-budget")
    shown = card(page(web, 61))
    assert '<span class="count">3</span>' in shown and shown.count('class="thread-entry') == 3
    assert f'<a href="/mail/{mail_id(60)}">Elternabend</a>' in shown
    assert '<strong aria-current="page">Re: Elternabend</strong>' in shown
    assert f'Antwort auf <a href="/mail/{mail_id(60)}#verlauf-titel">Elternabend</a>' in shown
    assert f'Verweist auf <a href="/mail/{mail_id(61)}#verlauf-titel">Re: Elternabend</a>' in shown
    # Each passage is shown once, with the mail that wrote it; quotes are not repeated.
    assert shown.count("Bitte bis Freitag anmelden.") == 1 and shown.count("Wir kommen zu zweit.") == 1
    assert "Neue Uhrzeit: 19:30 Uhr." in shown and "Eltern · " in shown
    assert web.store.peek("llm-budget") == budget


def test_a_mail_without_a_conversation_has_no_thread_card(web):
    save(web, 70, "Rechnung", "Bitte zahlen.", own="<70@firma.test>")
    save(web, 71, "Rechnung", "Andere Firma.", sender="Firma <x@anders.test>", own="<71@anders.test>", hours=1)
    assert card(page(web, 70)) == ""


def test_a_deleted_mail_leaves_the_thread_and_its_quoted_text_does_not_return(web):
    conversation(web)
    assert "Der Elternabend ist am 9.1." in card(page(web, 62))
    (web.store.directory / f"mail-{mail_id(60)}.json").unlink()
    web.store.archive_revision += 1  # as a deletion through the store does
    shown = card(page(web, 62))
    assert mail_id(60) not in shown and "Der Elternabend ist am 9.1." not in shown
    assert "Bitte bis Freitag anmelden." not in shown and '<span class="count">2</span>' in shown
    # A mail whose text was removed stays listed without any text.
    state = web.store.peek(f"mail-{mail_id(61)}")
    state["mail"]["text"] = None
    web.store.save(f"mail-{mail_id(61)}", state)
    shown = card(page(web, 62))
    assert "Wir kommen zu zweit." not in shown and "Kein eigener Text gespeichert." in shown


def test_a_damaged_mail_of_the_thread_shows_no_text(web):
    conversation(web)
    web.site.mail_threads.threads()
    (web.store.directory / f"mail-{mail_id(60)}.json").write_text("{", encoding="utf-8")
    texts = web.site.mail_threads.statements(web.site.mail_threads.thread_of(mail_id(61)))
    assert {statement.mail_id for statement in texts} == {mail_id(61), mail_id(62)}


def test_threads_stay_in_their_mailbox_and_notes_explain_limits(web, monkeypatch):
    from mailhelp.review import threads

    conversation(web)
    save(web, 63, "Re: Elternabend", "Anderes Postfach.", own="<63@x.test>", reply_to="<60@schule.test>",
         account="1" * 24, hours=6)
    assert "Anderes Postfach." not in card(page(web, 60)) and card(page(web, 63)) == ""
    monkeypatch.setattr(threads, "MAX_MESSAGES", 2)
    save(web, 64, "A", "Erste.", own="<a@x.test>", reply_to="<b@x.test>", hours=7)
    save(web, 65, "B", "Zweite.", own="<b@x.test>", reply_to="<a@x.test>", hours=8)
    web.store.archive_revision += 1
    shown = card(page(web, 60))
    assert "1 weitere Mails dieses Verlaufs" in shown
    assert "Die Verweise der Mails widersprechen sich" in card(page(web, 64))


def test_the_thread_card_in_english(web):
    from mailhelp.i18n import Locale, use_locale

    conversation(web)
    with use_locale(Locale.EN):
        shown = web.site.mail_threads.section(mail_id(61))
    assert "Conversation" in shown and "Reply to" in shown and "Refers to" in shown
    assert "Linked by the mail headers" in shown
