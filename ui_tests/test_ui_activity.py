"""2.2 activity reports in the browser: create, review, correct, no horizontal scrolling."""
from datetime import UTC, date, datetime

from playwright.sync_api import expect

from checks import audit
from conftest import sign_in
from mailhelp.activity.models import (
    ActivityReport,
    FolderProgress,
    ReportDefinition,
    ReportEvent,
    ReportMail,
    ReportStatus,
)
from mailhelp.activity.service import ActivityService
from mailhelp.activity.store import ActivityReportStore


def _report(mailhelp):
    service = ActivityService(ActivityReportStore(mailhelp.store))
    mailhelp.site.activity.service = service
    mailhelp.site.activity.suggest_folders = lambda mailbox: ["INBOX"]
    return service


def test_report_create_review_and_correct(page, mailhelp):
    service = _report(mailhelp)
    sign_in(page, mailhelp)
    page.goto(f"{mailhelp.url}/berichte")
    assert audit(page, f"v22-list-empty-{page.device}", page.mobile) == []
    page.get_by_role("link", name="Neuer Bericht").click()
    assert audit(page, f"v22-new-{page.device}", page.mobile) == []
    page.get_by_label("Titel", exact=True).fill("VLF-Vorsitz")
    page.get_by_label("Thema – worum es geht, was dazugehört, was nicht").fill(
        "Tätigkeiten als Vorsitzender des Vereins: Sitzungen, Versammlungen, Termine")
    page.get_by_label("Von", exact=True).fill("2026-01-01")
    page.get_by_label("Bis", exact=True).fill("2026-01-31")
    page.get_by_role("button", name="Mails zählen").click()
    expect(page.locator("main")).to_contain_text("Zählt die Mails")
    report = service.store.reports()[0]
    assert report.definition.folders == ["INBOX"]
    report.status = ReportStatus.READY
    report.folders = [FolderProgress(folder="INBOX", uids=[1, 2, 3])]
    service.store.save(report)
    page.goto(f"{mailhelp.url}/berichte/{report.id}")
    expect(page.locator("main")).to_contain_text("höchstens 1,5 KI-Aufrufen")
    expect(page.locator("main")).to_contain_text("insgesamt maximal 7500")
    assert audit(page, f"v953-report-budget-{page.device}", page.mobile) == []
    # The background run is simulated: a finished report with one date.
    report.status = ReportStatus.DONE
    service.store.save(report)
    service.store.save_mail(report.id, ReportMail(
        key="INBOX:7:1", folder="INBOX", uid=1, received_at=datetime(2026, 1, 10, 8, 0, tzinfo=UTC),
        sender="Vorstand <vorstand@verein.test>", subject="Einladung Vorstandssitzung",
        text="Die Vorstandssitzung findet am 20.01.2026 um 19 Uhr statt. " * 20, relevant=True,
        confidence="high", reason="Sitzung des Vorstands", events_extracted=True,
        events=[ReportEvent(id="e1", title="Vorstandssitzung", day=date(2026, 1, 20), start_time="19:00",
                            evidence="am 20.01.2026 um 19 Uhr")]))
    page.goto(f"{mailhelp.url}/berichte/{report.id}")
    expect(page.locator("tbody")).to_contain_text("Vorstandssitzung")
    assert audit(page, f"v22-report-{page.device}", page.mobile) == []
    page.get_by_role("link", name="Einladung Vorstandssitzung").click()
    assert audit(page, f"v22-mail-{page.device}", page.mobile) == []
    page.get_by_role("button", name="Ausschließen").click()
    expect(page.get_by_role("button", name="Wieder aufnehmen")).to_be_visible()
    page.get_by_role("link", name="← Zum Bericht").click()
    expect(page.locator("main")).to_contain_text("Noch keine Termine erkannt.")
    assert page.errors == []


# Every visual line box of a cell's text; a short cell that breaks shows more than one line.
REPORT = "a" * 32
LINES = """cell => { const range = document.createRange(); range.selectNodeContents(cell);
  return new Set([...range.getClientRects()].map(rect => Math.round(rect.top))).size; }"""


def test_regression_short_report_columns_stay_on_one_line(page, mailhelp):
    """Regression (production, 03.12.2026): long titles, places and senders squeezed the date, time, number and
    note columns of the dates table to a few characters per line ("08.0 / 1.20 / 26", "Hi / nw / eis")."""
    service = _report(mailhelp)
    sign_in(page, mailhelp)
    report = ActivityReport(id=REPORT, status=ReportStatus.DONE, definition=ReportDefinition(
        title="Verbandsarbeit", topic="Termine der Verbandsarbeit im Landesverband", since=date(2026, 1, 1),
        until=date(2026, 1, 31), folders=["INBOX"]))
    service.store.save(report)
    service.store.save_mail(report.id, ReportMail(
        key="INBOX:7:1", folder="INBOX", uid=1, received_at=datetime(2026, 1, 5, 8, 0, tzinfo=UTC),
        sender="Geschäftsstelle Beispielverband <geschaeftsstelle.landesverband@beispielverband.test>",
        subject="WG: Austausch Bundesverband und Landesverbände der Beispielverbände - 4. März 2026",
        text="Austausch am 08.01.2026 von 11:45 bis 12:15 Uhr in Microsoft Teams.", relevant=True,
        confidence="low", reason="Verbandstermin", events_extracted=True,
        events=[ReportEvent(id="e1", title="Austausch Bundesverband und Landesverbände der Beispielverbände",
                            day=date(2026, 1, 8), start_time="11:45", end_time="12:15",
                            location="Microsoft Teams, Zugangsdaten in der Einladung der Geschäftsstelle")]))
    page.goto(f"{mailhelp.url}/berichte/{report.id}")
    table = page.locator(".table-scroll table")
    expect(table.locator("tbody")).to_contain_text("08.01.2026")
    for column in (1, 2, 3, 7):
        for cell in (table.locator(f"thead th:nth-child({column})"), table.locator(f"tbody td:nth-child({column})")):
            assert cell.evaluate(LINES) == 1, (page.device, column, cell.inner_text())
    assert audit(page, f"report-columns-{page.device}", page.mobile) == []
    assert page.errors == []
