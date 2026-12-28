"""Every status counter is a usable native link, including without JavaScript."""
import re

import pytest
from playwright.sync_api import expect

from checks import audit
from conftest import sign_in


@pytest.mark.parametrize("javascript", [True, False])
def test_status581_links_open_the_correct_filtered_records(page, mailhelp, javascript):
    if not javascript:
        page.cdp.send("Emulation.setScriptExecutionDisabled", {"value": True})
    sign_in(page, mailhelp)
    for label, path, heading in (
        ("Offene Vorschläge", "/status/vorschlaege", "Offene Vorschläge"),
        ("Relevanzfragen", "/status/relevanzfragen", "Relevanzfragen"),
        ("Mails mit Fehler", "/mails?state=failed", "Mails"),
        ("Wartende Web-Aktionen", "/status/web-aktionen", "Wartende Web-Aktionen"),
    ):
        page.goto(mailhelp.url + "/status")
        tile = page.get_by_role("navigation", name="Statusübersichten").get_by_role(
            "link", name=re.compile(re.escape(label) + "$"))
        expect(tile).to_have_attribute("href", path)
        box = tile.bounding_box()
        assert box["height"] >= 44 and box["width"] >= 44
        if javascript:
            assert audit(page, "status581-tiles-" + page.device, page.mobile) == []
        tile.focus()
        tile.press("Enter")
        expect(page.page).to_have_url(mailhelp.url + path)
        expect(page.get_by_role("heading", level=1)).to_have_text(heading)
        if javascript:
            assert audit(page, "status581-" + path.split("/")[-1].split("?")[0] + "-" + page.device,
                         page.mobile) == []
        else:
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert mailhelp.writer.created == []


def _scans(mailhelp, missing):
    """One complete scan for every configured folder; the first one reports *missing*."""
    mailboxes = mailhelp.site.archive.configuration.active.imap.enabled_mailboxes()
    scans = {str(box.id): {folder: {"generation": 7, "processed": 4, "waiting": 0, "excluded": 0, "missing": [],
                                    "checked": "2026-12-28T10:26:32.192190+00:00"} for folder in box.folders}
             for box in mailboxes}
    first = scans[str(mailboxes[0].id)]
    first[next(iter(first))]["missing"] = missing
    mailhelp.store.save("folder-inventory", scans)


@pytest.mark.parametrize("dark", [False, True])
def test_status1105_folds_the_folders_without_gaps(page, mailhelp, dark):
    if dark:
        page.emulate_media(color_scheme="dark")
    sign_in(page, mailhelp)
    _scans(mailhelp, [])
    page.goto(mailhelp.url + "/status")
    fold = page.locator("#ordnerpruefung")
    summary = fold.locator("summary")
    expect(page.get_by_text(re.compile(r"Keine Lücken in \d+ geprüften Ordner"))).to_be_visible()
    expect(fold.locator("li").first).to_be_hidden()
    assert summary.bounding_box()["height"] >= 44
    summary.focus()
    summary.press("Enter")
    expect(fold.locator("li").first).to_contain_text("28.12.2026, 11:26 Uhr")
    assert audit(page, f"status1105-{'dark' if dark else 'light'}-" + page.device, page.mobile) == []


def test_status1105_shows_a_gap_without_unfolding(page, mailhelp):
    page.cdp.send("Emulation.setScriptExecutionDisabled", {"value": True})
    sign_in(page, mailhelp)
    _scans(mailhelp, [45])
    page.goto(mailhelp.url + "/status")
    expect(page.get_by_text("UIDVALIDITY 7 · UID 45").first).to_be_visible()
    expect(page.get_by_text("Keine Lücken in")).to_have_count(0)
