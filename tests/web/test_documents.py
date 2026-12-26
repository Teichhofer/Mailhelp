"""10.8 archive acceptance with synthetic mail states."""
from hashlib import sha256

from tests.fakes.shared_web_actions import MAIL1  # noqa: F401
from tests.fakes.shared_web_actions import web as web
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


def test_archive_and_expiry(web):
    put(web, "Wandertag <script>")
    put(web, "", 2, filename="Scan.png")
    put(web, "hidden", 3, extraction_status="error")
    put(web, "", 4, extraction_status="skipped_oversized")
    assert "Info.pdf" in page(web, PATH + "?q=wandertag+pdf")
    assert "Scan.png" in page(web, PATH + "?q=scan")
    assert "Fehler beim Lesen" in page(web) and "zu groß" in page(web)
    assert "Keine passenden" in page(web, PATH + "?q=hidden")
    assert "&lt;script&gt;" in page(web, OPEN)
    state = web.store.load("mail-" + MAIL1)
    state["mail"] = None
    web.store.save("mail-" + MAIL1, state)
    assert web.browser.request("GET", OPEN).status == 404
    assert "Keine passenden" in page(web, PATH + "?q=wandertag")


def test_links_use_existing_protected_routes(web):
    from mailhelp.config import OriginalAttachmentSettings
    from mailhelp.processing.attachments import AttachmentCache
    from tests.fakes.shared_vision import mail

    put(web, "Text", preview={"index": 0})
    raw = mail(("Info.pdf", "application", "pdf", b"%PDF-1.7 data"))
    AttachmentCache(web.store).prepare(MAIL1, raw, [{}], OriginalAttachmentSettings())
    html = page(web, OPEN)
    assert f"/mail/{MAIL1}/original/0" in html and f"/mail/{MAIL1}/anhang/0" in html


def action(web, name, path=OPEN, **match):
    return web.form(path, action=PATH, **{"operation": name}, **match)


def send(web, form, **changes):
    return web.browser.request("POST", PATH, {**form, **changes}).status


def test_corrections_and_access(web, tmp_path):
    from mailhelp.config.topics import topics_document
    from mailhelp.web.documents import categories

    put(web, "Liebe Eltern")
    put(web, "Vertrag", 2)
    put(web, "Vertrag Formular", 3)
    assert "Elternbrief · Liebe Eltern" in page(web, OPEN)
    assert page(web, PATH + "?category=").count("Dokument öffnen") == 1
    assert page(web, PATH + "?category=Vertrag").count("Dokument öffnen") == 1
    values = action(web, "category")
    assert send(web, values, category="unknown") == 409
    assert send(web, values, csrf="invalid") == 403
    assert send(web, values, identity="invalid") == 409
    assert send(web, values, key="") == 409
    assert send(web, values, category="Formular") == 303
    assert send(web, values, category="Vertrag") == 303
    assert send(web, values, key="f"*32, category="Vertrag") == 409
    put(web, "Liebe Eltern")
    assert "Formular · Manuell bestätigt" in page(web, OPEN)
    assert not categories(tmp_path)
    path = tmp_path / "topics.yaml"
    path.write_text("topics: [{id: test, name: Test, enabled: true, description: Test}]", encoding="utf8")
    assert "Vertrag" in categories(tmp_path)
    path.write_text("document_categories: {Test: [abc]}", encoding="utf8")
    assert "abc" in topics_document([], path)


def original(web, number, text):
    from mailhelp.config import OriginalAttachmentSettings
    from mailhelp.processing.attachments import AttachmentCache
    from tests.fakes.shared_vision import mail

    put(web, text, number)
    raw = mail(("Info.pdf", "application", "pdf", b"%PDF-1.7 " + text.encode()))
    AttachmentCache(web.store).prepare(mail_id(number), raw, [{}], OriginalAttachmentSettings())


def test_versions_and_late_mail(web):
    original(web, 1, "Referenz: A7\nVersion 2")
    original(web, 2, "Referenz: A7\nVersion 2")
    original(web, 3, "Referenz: A7\nVersion 3")
    original(web, 4, "Referenz: B7\nVersion 1")
    html = page(web, OPEN)
    assert page(web).count("Dokument öffnen") == 3
    assert html.count("Weitere Quelle") == 1 and html.count("Mögliche Fassung") == 1
    assert "B7" not in html
    assert send(web, action(web, "join")) == 303
    assert "Bestätigte Fassung" in page(web, OPEN)
    assert send(web, action(web, "current")) == 303
    stale = action(web, "split")
    original(web, 4, "Referenz: A7\nVersion 1")
    assert send(web, stale) == 409
    assert "Gültige Fassung" in page(web, OPEN)
    assert send(web, action(web, "split", other=stale["other"])) == 303
    assert "Getrennte Fassung" in page(web, OPEN)
    assert send(web, action(web, "current")) == 303
    assert "Fassung verknüpfen" not in page(web, OPEN + "&target=missing")


def test_links_are_independent_and_offer_newer_version(web):
    original(web, 1, "Referenz: A7\nVersion 1")
    original(web, 2, "Referenz: A7\nVersion 2")
    task = f"/vorschlag/{MAIL1}/formular"
    event = f"/vorschlag/{MAIL1}/elternabend"
    assert send(web, action(web, "link"), target="bad") == 409
    for target in (task, event):
        assert send(web, action(web, "link"), target=target + ":1") == 303
        assert "Neuere Fassung verfügbar" in page(web, target)
    assert send(web, action(web, "unlink", target=task + ":1")) == 303
    assert "Neuere Fassung verfügbar" not in page(web, task)
    assert "Neuere Fassung verfügbar" in page(web, event)
    from mailhelp.web.documents import STATE
    old = web.store.load(STATE)["links"][event][0]
    newer = PATH + "?id=" + mail_id(2) + "-0&target=" + event + ":1&replace=" + old
    assert send(web, action(web, "link", newer), target=event + ":1", replace="missing") == 409
    assert send(web, action(web, "link", newer), target=event + ":1") == 303
    assert old not in web.store.load(STATE)["links"][event]
    assert "Neuere Fassung verfügbar" not in page(web, event)


def test_contract_and_addendum(web):
    original(web, 1, "Vertragsnummer: X1\nKündigung bis: 31.12.2027")
    assert "Fester Stichtag → 2027-12-31" in page(web, OPEN)
    original(web, 2, "Vertragsnummer: X1\nKündigung bis: 30.11.2027")
    assert "gültige Fassung klären" in page(web, OPEN)
    assert send(web, action(web, "current")) == 303
    assert "Fester Stichtag" in page(web, OPEN)
    original(web, 3, "Vertragsnummer: X1\nKündigung bis: 31.10.2027")
    assert "Fester Stichtag" not in page(web, OPEN)
    assert "gültige Fassung klären" in page(web, OPEN)


def test_contract_calculation():
    from mailhelp.web.document_terms import terms

    start = "Vertragsbeginn: 01.01.2027\nLaufzeit: 12 Monate\nVerlängerung: 1 Jahr\n"
    assert "2027-09-30" in terms(start + "Kündigungsfrist: 3 Monate zum Laufzeitende", True)
    fixed = "Vertragsende: 2028-03-01\nKündigungsfrist: "
    assert "2028-02-16" in terms(fixed + "2 Wochen vor Vertragsende", True)
    assert "2028-02-29" in terms(fixed + "1 Tag vor Vertragsende", True)
    for conflict in ("Kündigung bis: 31.02.2027", "Kündigung bis: morgen", "Kündigung bis: 01.01.2027\nNachtrag",
                     "Kündigungsfrist: 1 Tag vor Vertragsende", "Kündigung bis: 01.01.2027\n" + fixed + "1 Tag vor Vertragsende",
                     "Kündigung bis: 01.01.2027\nKündigung bis: 31.12.2026"):
        assert "gültige Fassung klären" in terms(conflict, True)


def test_last_copy_and_cleanup(web):
    from mailhelp.review.documents import STATE, prune_documents

    text = "Vertragsnummer: X1\nKündigung bis: 31.12.2027"
    original(web, 1, text)
    original(web, 2, text)
    original(web, 3, "Vertragsnummer: X1\nKündigung bis: 31.10.2027")
    task = f"/vorschlag/{MAIL1}/formular"
    assert send(web, action(web, "join")) == 303
    assert send(web, action(web, "current")) == 303
    assert "2027-12-31" in page(web, OPEN)
    assert send(web, action(web, "link"), target=task + ":1") == 303
    assert "Info.pdf" in page(web, task)
    prune_documents(web.store)
    for n in (2, 1):
        name = "mail-" + mail_id(n)
        state = web.store.load(name)
        state["mail"] = None
        web.store.save(name, state)
        prune_documents(web.store)
        assert web.browser.request("GET", f"/mail/{mail_id(n)}/original/0").status == 404
        assert web.browser.request("GET", PATH + "?id=" + mail_id(n) + "-0").status == 404
        assert bool(web.store.load(STATE)["links"]) == (n == 2)
    assert "Info.pdf" not in page(web, task)


def test_revoking_one_account_blocks_even_direct_downloads(web):
    from tests.scenarios.web_scenario import ACCOUNT

    original(web, 1, "secret text")
    original(web, 2, "secret text")
    name = "mail-" + mail_id(2)
    copy = web.store.load(name)
    copy["imap"]["account_id"] = "a" * 24
    web.store.save(name, copy)
    web.site.privacy.accounts = lambda: {ACCOUNT: (1, "A"), "a" * 24: (2, "B")}
    values = action(web, "current")
    url = f"/mail/{MAIL1}/original/0"
    assert web.browser.request("GET", url).status == 200
    web.site.privacy.accounts = lambda: {"a" * 24: (2, "B")}
    assert web.browser.request("GET", url).status == 404
    assert "Info.pdf" not in page(web, f"/mail/{MAIL1}")
    assert web.browser.request("GET", OPEN).status == 404
    assert send(web, values) == 409
    assert page(web, PATH + "?q=secret").count("Dokument öffnen") == 1
    assert "secret text" in page(web, PATH + "?id=" + mail_id(2) + "-0")


def test_real_pdf_and_broken_sibling(web):
    from mailhelp.text.attachment_extractor import extract_attachment_text
    from tests.fakes.pdf_document import RAW_PDF_BYTES

    put(web, "")
    state = web.store.load("mail-" + MAIL1)
    state["mail"]["extracted_attachments"] = [
        extract_attachment_text(name, "application/pdf", raw).model_dump(mode="json")
        for name, raw in (("bad.pdf", b"broken"), ("letter.pdf", RAW_PDF_BYTES))]
    web.store.save("mail-" + MAIL1, state)
    assert "letter.pdf" in page(web, PATH + "?q=Hallo+Welt")
    assert "Fehler beim Lesen" in page(web)
