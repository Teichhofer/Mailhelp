"""9.11.0 (Planung 9.11, AP 24): which stored mails form one conversation, from untrusted headers.

Message-ID, In-Reply-To and References decide; subject, sender and time only help a reply without any of
these headers, and only when exactly one earlier conversation fits. Threads stay within one mailbox, are
bounded and keep the arrival order even for contradictory references. Quotes are never repeated.
"""
from __future__ import annotations

from datetime import UTC, datetime, timedelta

from mailhelp.review import threads
from mailhelp.review.threads import Link, Statement, Thread, ThreadMail, build, own_text, statements

START = datetime(2026, 12, 1, 8, tzinfo=UTC)


def mail(number, subject="Elternabend", sender="Schule <info@schule.test>", *, account="a", own=None,
         reply_to=(), references=(), hours=None):
    return ThreadMail(mail_id=f"m{number:02d}", account=account,
                      received=START + timedelta(hours=number if hours is None else hours),
                      sender=sender, subject=subject,
                      own_ids=(f"<{number}@schule.test>",) if own is None else own,
                      reply_to=tuple(reply_to), references=tuple(references))


def ids(thread):
    return list(thread.mail_ids)


def test_message_ids_are_normalised_deduplicated_and_bounded():
    # Folded header lines may split an identifier; whitespace is removed as for the duplicate index.
    raw = "<A@x.test> junk <a@x.test>\n <b@y.test> <no-at> <c\n @z.test>"
    assert threads.message_ids(raw) == ("<a@x.test>", "<b@y.test>", "<c@z.test>")
    assert threads.message_ids(["<a@x.test>", "<B@x.test>"]) == ("<a@x.test>", "<b@x.test>")
    many = " ".join(f"<{n}@x.test>" for n in range(80))
    assert len(threads.message_ids(many)) == threads.MAX_REFERENCES
    assert threads.message_ids(f"<{'a' * 1000}@x.test>") == ()


def test_subject_helpers():
    assert threads.subject_key("AW: Re[2]: WG:  Elternabend ") == threads.subject_key("elternabend")
    assert threads.is_reply_subject("Re: Elternabend") and threads.is_reply_subject("AW(3): x")
    assert not threads.is_reply_subject("Fwd: Elternabend") and not threads.is_reply_subject("Elternabend")
    assert threads.address("Schule <INFO@Schule.test>") == "info@schule.test"


def test_headers_link_replies_and_references_in_arrival_order():
    first = mail(1)
    answer = mail(2, "Re: Elternabend", "Eltern <eltern@familie.test>", reply_to=["<1@schule.test>"])
    later = mail(3, "Re: Elternabend", references=["<1@schule.test>", "<2@schule.test>"])
    found = build([later, first, answer])
    assert ids(found["m01"]) == ["m01", "m02", "m03"] and found["m01"] == found["m03"]
    assert found["m02"].links["m02"] == Link("reply", "m01")
    # References name the closest ancestor last; it is the one the link points to.
    assert found["m03"].links["m03"] == Link("reference", "m02")
    assert "m01" not in found["m01"].links and not found["m01"].cyclic and found["m01"].left_out == 0


def test_acceptance_two_conversations_with_the_same_subject_stay_apart():
    school = mail(1)
    school_reply = mail(2, "Re: Elternabend", reply_to=["<1@schule.test>"])
    club = mail(3, sender="Verein <info@verein.test>")
    club_reply = mail(4, "Re: Elternabend", "Verein <info@verein.test>", reply_to=["<3@schule.test>"])
    found = build([school, school_reply, club, club_reply])
    assert ids(found["m01"]) == ["m01", "m02"] and ids(found["m03"]) == ["m03", "m04"]


def test_acceptance_a_reply_without_headers_joins_only_one_fitting_conversation():
    school = mail(1)
    club = mail(2, sender="Verein <info@verein.test>")
    reply = mail(3, "AW: Elternabend", "Lehrerin <lehrerin@schule.test>")
    found = build([school, club, reply])
    assert ids(found["m03"]) == ["m01", "m03"] and found["m03"].links["m03"] == Link("subject", "m01")
    assert "m02" not in found
    # Without a reply prefix, from a stranger, too late or before the original nothing is joined.
    assert build([school, mail(3, "Elternabend", "Lehrerin <l@schule.test>")]) == {}
    assert build([school, mail(3, "Re: Elternabend", "Fremd <x@anders.test>")]) == {}
    assert build([school, mail(3, "Re: Elternabend", hours=24 * 31 + 1)]) == {}
    assert build([mail(5), mail(3, "Re: Elternabend")]) == {}
    assert build([school, mail(3, "Re: Elternabend", "")]) == {}
    # Two conversations that both fit leave the reply on its own.
    other = mail(2, sender="Sekretariat <sek@schule.test>")
    assert "m03" not in build([school, other, mail(3, "Re: Elternabend")])


def test_a_reply_without_headers_inside_a_linked_thread_needs_no_second_match():
    first = mail(1)
    answer = mail(2, "Re: Elternabend", reply_to=["<1@schule.test>"])
    loose = mail(3, "Re: Elternabend")
    found = build([first, answer, loose])
    assert ids(found["m03"]) == ["m01", "m02", "m03"] and found["m03"].links["m03"].reason == "subject"


def test_acceptance_late_replies_missing_ids_and_cycles_give_a_bounded_traceable_thread():
    # A reply arriving months later still joins through its header.
    first = mail(1)
    late = mail(2, "Re: Elternabend", reply_to=["<1@schule.test>"], hours=24 * 90)
    no_ids = mail(3, own=(), reply_to=["<1@schule.test>"])
    unknown = mail(4, reply_to=["<missing@schule.test>"])
    found = build([first, late, no_ids, unknown])
    assert ids(found["m01"]) == ["m01", "m03", "m02"] and "m04" not in found
    # Two mails naming each other: one thread, arrival order, marked as contradictory.
    a = mail(5, own=("<a@x.test>",), reply_to=["<b@x.test>"])
    b = mail(6, own=("<b@x.test>",), references=["<a@x.test>"])
    selfref = mail(7, own=("<c@x.test>",), reply_to=["<c@x.test>"])
    cycle = build([b, a, selfref])
    assert ids(cycle["m05"]) == ["m05", "m06"] and cycle["m05"].cyclic and "m07" not in cycle
    # A chain without a cycle is not marked; the search runs past finished branches.
    chain = build([mail(8, own=("<d@x.test>",)), mail(9, own=("<e@x.test>",), reply_to=["<d@x.test>"]),
                   mail(10, own=("<f@x.test>",), reply_to=["<e@x.test>"], references=["<d@x.test>"])])
    assert not chain["m08"].cyclic


def test_a_thread_holds_at_most_the_mails_closest_in_time():
    first = mail(0)
    replies = [mail(n, "Re: Elternabend", reply_to=["<0@schule.test>"]) for n in range(1, threads.MAX_MESSAGES + 5)]
    found = build([first, *replies])
    seen_from_first = found["m00"]
    assert len(seen_from_first.mail_ids) == threads.MAX_MESSAGES and seen_from_first.left_out == 5
    assert ids(seen_from_first)[0] == "m00" and "m54" not in seen_from_first.mail_ids
    seen_from_last = found["m54"]
    assert "m54" in seen_from_last.mail_ids and "m00" not in seen_from_last.mail_ids
    # Links to a mail outside the window are left out instead of pointing nowhere.
    assert all(link.target in seen_from_last.mail_ids for link in seen_from_last.links.values())


def test_threads_never_cross_mailboxes_and_a_reused_id_points_to_its_first_mail():
    first = mail(1)
    elsewhere = mail(2, "Re: Elternabend", account="b", reply_to=["<1@schule.test>"])
    assert build([first, elsewhere]) == {}
    copy = mail(3, own=("<1@schule.test>",))
    answer = mail(4, "Re: Elternabend", reply_to=["<1@schule.test>"])
    found = build([first, copy, answer])
    assert found["m04"].links["m04"].target == "m01" and "m03" not in found


def test_own_text_drops_quotes_and_quoted_messages():
    text = ("Danke, wir kommen.\n> Bitte melden Sie sich an.\n\nViele Grüße\n"
            "Am 01.12.2026 um 08:00 schrieb Schule <info@schule.test>:\nAlter Text")
    assert own_text(text) == "Danke, wir kommen.\n\nViele Grüße"
    assert own_text("Neu\n-----Original Message-----\nAlt") == "Neu"
    assert own_text("Neu\n--- Ursprüngliche Nachricht ---\nAlt") == "Neu"
    assert own_text("On Mon, Dec 1, 2026 Anna wrote:\nAlt") == ""


def test_statements_keep_their_source_and_count_a_repeated_passage_once():
    thread = Thread(("m01", "m02", "m03", "m04"))
    texts = {"m01": "Elternabend am 9.1. um 19 Uhr.\n\nBitte anmelden.",
             "m02": "elternabend am 9.1.   um 19 Uhr.\n\n> Bitte anmelden.\n\nWir kommen zu zweit.",
             "m03": None, "m04": ""}
    assert statements(thread, texts) == [Statement("m01", "Elternabend am 9.1. um 19 Uhr."),
                                         Statement("m01", "Bitte anmelden."),
                                         Statement("m02", "Wir kommen zu zweit.")]
    long = Thread(("m01",))
    many = "\n\n".join(f"Absatz {n} " + "x" * (threads.MAX_STATEMENT if n == 0 else 3)
                       for n in range(threads.MAX_STATEMENTS + 3))
    found = statements(long, {"m01": many})
    assert len(found) == threads.MAX_STATEMENTS
    assert len(found[0].text) == threads.MAX_STATEMENT and found[0].text.endswith("…")


def test_groups_shorten_long_chains_while_finding():
    groups = threads._Groups("abc")
    groups.join("b", "c")
    groups.join("a", "b")
    assert groups.parent["c"] == "b" and groups.find("c") == "a" and groups.parent["c"] == "a"
