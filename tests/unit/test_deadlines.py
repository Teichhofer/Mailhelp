"""11.0.7: which date texts of a summary are still a deadline on a given day."""
from __future__ import annotations

from datetime import date

import pytest

from mailhelp.domain.prepared import PreparedMail
from mailhelp.text.deadlines import open_deadlines

DAY = date(2026, 12, 29)


@pytest.mark.parametrize("entry", [
    "08.04.1951", "5.2.26", "2026-12-28", "bis 28. Dezember 2026", "1. März 2026 oder 02.03.2026",
    "2026-12-28 UTC 15:15:29", "2026-12-29 UTC 04:04:03", "23:01:32"])
def test_birth_dates_send_times_and_past_dates_are_no_deadline(entry):
    """Regression: the day overview showed "Frist: 08.04.1951" and "Frist: 2026-12-29 UTC 04:04:03"."""
    assert open_deadlines([entry], DAY) == []


@pytest.mark.parametrize("entry", [
    "29.12.2026", "bis 5.1.27", "2027-01-15T10:00:00", "vom 28.12.2026 bis 05.01.2027", "31. Dezember 2026",
    "Freitag", "09.11. 10:00 Uhr", "within 24 hours", "99.99.2027", "", "31.02.2026"])
def test_open_and_unresolvable_dates_stay(entry):
    assert open_deadlines([entry], DAY) == [entry]


def test_without_a_known_day_nothing_is_dropped():
    assert open_deadlines(("08.04.1951", "Freitag"), None) == ["08.04.1951", "Freitag"]


@pytest.mark.parametrize(("received", "day"), [
    ("2026-12-29T23:30:00+01:00", DAY), (None, None), ("unlesbar", None)])
def test_the_day_of_a_mail_is_unknown_instead_of_failing(received, day):
    assert PreparedMail.model_validate({"imap_received_at": received}).received_day == day
