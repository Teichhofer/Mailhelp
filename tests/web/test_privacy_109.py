"""Cross-surface privacy checks with artificial mail, interrupted requests and expiring permissions."""
import hashlib
import io
import json
from datetime import date, timedelta
from types import SimpleNamespace
from zipfile import ZipFile

import pytest

from mailhelp.config import OriginalAttachmentSettings
from mailhelp.config.configuration import ConfigurationService
from mailhelp.config.loader import load_all
from mailhelp.domain.context import Known
from mailhelp.llm.openrouter import _correlation
from mailhelp.processing.attachments import AttachmentCache
from mailhelp.review import learning_log, sender_check
from mailhelp.support.disclosure import kinds
from mailhelp.support.metrics import MetricsRecorder, MetricsSettings
from mailhelp.web import personal_export
from tests.fakes.customer_mode import session_of, signed_in
from tests.fakes.shared_core import shipped_configuration
from tests.fakes.shared_vision import mail
from tests.fakes.shared_web_actions import MAIL1  # noqa: F401
from tests.fakes.shared_web_actions import web as web
from tests.scenarios.web_scenario import ACCOUNT, NOW, mail_id, proposal, save_mail

PATH = personal_export.PATH
OTHER = "b" * 24


def get(web, path="/datenschutz"):
    response = web.browser.request("GET", path)
    assert response.status == 200
    return response.body.decode()


def context(web):
    key = "a" * 32
    web.store.save("context", {"entries": {key: {"id": key, "kind": "institution", "name": "Schulbüro",
        "aliases": ["Schule", "post@schule.example", "vertretung@schule.example"], "released": True,
        "created_at": NOW.isoformat(), "updated_at": NOW.isoformat()}}})


def test_check_before_cancellation(web):
    context(web)
    sender = "Schulbüro <sekretariat@fremd.example>"
    item = proposal(60, "cancel", kind="event", title="Ausflug", target="Kalender",
                    start=NOW, end=NOW + timedelta(hours=1), evidence="Entfällt", classification="cancellation", is_cancellation=True,
                    original_date=date(2026, 12, 4), target_event_id="trip")
    save_mail(web.store, 60, sender, "Ausflug", [item])
    web.site.refresh_overview(force=True)
    for text in (get(web, "/"), get(web, "/vorschlag/" + mail_id(60) + "/cancel"),
                 "".join(web.dialog.presenter.present(item, sender, "Ausflug").parts)):
        for expected in ("Schulbüro", "sekretariat@fremd.example", "weicht von", "keine Identität"):
            assert expected in text
    assert "weicht von" in get(web, "/mail/" + mail_id(60))
    assert "fremd" not in str(web.store.load("context"))
    assert not web.writer.created


def test_known_alias_similar_name_and_unknown_sender():
    known = tuple(Known("1", "person", "Schulbüro", aliases, project) for aliases, project in (
        (("unknown",), ""), (("x@example.org",), "p"), (("Schule", "alias@example.org"), "")))
    assert not sender_check.describe("Schule <alias@example.org>", known)
    assert not sender_check.describe("Unbekannt <a@example.org>", known)
    assert "ähnelt" in sender_check.describe("Schulburo <a@example.org>", known)
    assert "andere Adresse" in sender_check.describe('"a@example.org" <b@example.org>', known)
    assert "nicht eindeutig" in sender_check.describe("—", known, always=True)
    assert not sender_check.describe("—", known)
    assert "alias@example.org" in sender_check.describe("Schule <alias@example.org>", known, always=True)


def recorder(web):
    metrics = MetricsRecorder(web.store.directory / "metrics.jsonl", MetricsSettings())
    web.site.archive.metrics = metrics
    for call, backend, event, mid in (("local", "Ollama", "response_received", MAIL1),
                                      ("external", "OpenRouter", "response_received", MAIL1),
                                      ("interrupted", "OpenRouter", "request_failed", MAIL1),
                                      ("hidden", "OpenRouter", "response_received", mail_id(999)),
                                      ("pending", "OpenRouter", "", None)):
        payload = {"mail": {"internal_id": mid, "extracted_attachments": [{"filename": "private.pdf"}]}}
        metrics.observe("request_started", {"call_id": call, "backend": backend, "model": "model-" + call,
                                            "stage": "summary", **_correlation(payload), "data_types": kinds(payload, "summary")})
        if event:
            metrics.observe(event, {"call_id": call})
    web.store.save("history-" + MAIL1, {"attempts": [{"analysis_round": 1, "reason": "new", "stages": [{
        "stage": "summary", "started_wall": NOW.timestamp(), "outcome": "ok", "duration_ms": 3,
        "calls": ["summary · reuse · mail", "summary · OpenRouter · mail"]}]}]})
    return metrics


def test_data_types_and_receipts(web):
    assert "Nicht erfasst" not in get(web)
    assert kinds({"history": ["xyz"], "questions": ["abc"]}, "decision_learning", ["img"]) == [
        "context", "decision", "images", "learning"]
    assert kinds({}, "archive_question") == ["archive"]
    assert kinds({}, "unknown") == ["other"]
    metrics = recorder(web)
    html = get(web)
    for value in ("Lokal verarbeitet", "Antwort bestätigt", "Empfang unklar", "Ergebnis übernommen",
                  "Extern angefragt", "Anhangsdaten", "model-external"):
        assert value in html
    assert "model-hidden" not in html and "private.pdf" not in metrics.path.read_text("utf8")
    restarted = MetricsRecorder(metrics.path, MetricsSettings())
    web.site.archive.metrics = restarted
    assert "model-pending" not in get(web) and "model-external" in get(web)


def form(web, operation="download"):
    return web.form("/datenschutz", action=PATH, operation=operation)


def post(web, fields, **changes):
    return web.browser.request("POST", PATH, {**fields, **changes})


def test_zip_and_checksums(web, tmp_path, monkeypatch):
    configure_personal_data(web, tmp_path, monkeypatch)
    case, project = "c" * 32, "d" * 32
    stamp = {"created_at": NOW.isoformat(), "updated_at": NOW.isoformat(), "account": ACCOUNT}
    web.store.save("cases", {"cases": {case: {**stamp, "id": case, "title": "Trip",
        "members": [{"kind": "mail", "mail_id": MAIL1, "added_at": NOW.isoformat()}]}}})
    web.store.save("projects", {"projects": {project: {**stamp, "id": project, "name": "School", "case_ids": [case]}}})
    web.store.save("web-personal-views", {"profiles": {"owner": {"searches": [
        {"id": "e" * 32, "name": "School", "account": ACCOUNT},
        {"id": "f" * 32, "name": "forbidden", "account": OTHER}]}}})
    context(web)
    recorder(web)
    history = web.store.load("history-" + MAIL1)
    history["events"] = [{"id": "a" * 32, "version": 1, "kind": "review", "status": "relevant",
                          "source": "web", "at": NOW.isoformat(), "actor": "forbidden"}]
    web.store.save("history-" + MAIL1, history)
    state = web.store.load("mail-" + MAIL1)
    state["relevance"] = {"decision": "unclear", "topic_ids": [], "reason": "Maybe"}
    state["mail"] = {"text": "Personal mail", "extracted_attachments": [{"filename": "file.pdf"}, {"filename": "absent"}]}
    web.store.save("mail-" + MAIL1, state)
    web.store.save("draft-" + MAIL1, {"text": "My draft", "key": "hidden-key"})
    raw = mail(("file.pdf", "application", "pdf", b"%PDF-1.7 synthetic"))
    AttachmentCache(web.store).prepare(MAIL1, raw, [{}], OriginalAttachmentSettings())
    web.store.save("web-secret", {"password": "forbidden"})
    web.store.save("follow-ups", {"stages": {"mail:" + mail_id(999): []}, "mails": {MAIL1: {"mail_id": MAIL1, "title": "Call", "due": "2027-01-01",
                                                    "created_at": NOW.isoformat()}}})
    learning_log.learning_path(web.store.directory).parent.mkdir(exist_ok=True)
    learning_log.learning_path(web.store.directory).write_text(json.dumps({"mail_id": MAIL1, "answer": "my decision",
        "llm_content": "forbidden"}), encoding="utf8")
    ticket = form(web)
    result = post(web, ticket)
    assert result.status == 200 and result.cache == "no-store"
    with ZipFile(io.BytesIO(result.body)) as archive:
        manifest = json.loads(archive.read("manifest.json"))
        assert set(manifest["counts"]) == {
            "mails", "documents", "originals", "proposals", "decisions", "cases", "projects", "follow_ups",
            "context", "rules", "settings", "searches", "transfers", "drafts", "sent", "learning", "analysis",
            "instructions", "help_chat", "topics"}
        assert manifest["empty"] == []
        assert set(manifest["sha256"]) == set(archive.namelist()) - {"manifest.json"}
        for category, count in manifest["counts"].items():
            assert len(json.loads(archive.read(category + ".json"))) == count > 0
        assert json.loads(archive.read("projects.json"))[0]["case_ids"] == [case]
        assert json.loads(archive.read("cases.json"))[0]["members"][0]["mail_id"] == MAIL1
        assert MAIL1 in manifest["mailboxes"][ACCOUNT]["mail_ids"]
        for path, digest in manifest["sha256"].items():
            data = archive.read(path)
            assert hashlib.sha256(data).hexdigest() == digest
            assert b"forbidden" not in data and b"hidden-key" not in data
        assert archive.read(f"originals/{MAIL1}/0.bin") == b"%PDF-1.7 synthetic"
        assert "originals/" + MAIL1 + "-1" in manifest["missing"]
        assert manifest["counts"]["documents"] == 2
        assert b"my decision" in archive.read("learning.json")
        assert b"My draft" in archive.read("drafts.json")
        assert b"Personal mail" in archive.read("mails.json")
    assert post(web, ticket).status == 409


def test_cancel_expiry_and_failure(web, monkeypatch):
    ticket = form(web)
    assert post(web, ticket, csrf="bad").status == 403
    assert post(web, ticket, operation="other").status == 409
    assert post(web, ticket, operation="cancel").status == 303
    assert post(web, ticket).status == 409
    ticket = form(web)
    with monkeypatch.context() as change:
        change.setattr(personal_export, "time", SimpleNamespace(monotonic=lambda: 1e15))
        assert post(web, ticket).status == 409
    monkeypatch.setattr(personal_export.Package, "build", lambda self: 1 / int("invalid"))
    assert post(web, ticket).status == 409
    assert not list(web.store.directory.rglob("*.zip"))


def test_revocation_during_build(web, monkeypatch):
    other = signed_in(web, device="Other")
    ticket = form(web)
    assert other.request("POST", PATH, {**ticket, "csrf": web.auth.csrf_token(session_of(web, other).id)}).status == 409
    build = personal_export.Package.build
    def revoked(package):
        data = build(package)
        web.site.privacy.accounts = lambda: {OTHER: (2, "Other")}
        return data
    monkeypatch.setattr(personal_export.Package, "build", revoked)
    assert post(web, ticket).status == 409


def test_configured_export_filters_accounts(web, tmp_path):
    settings = load_all(tmp_path, shipped_configuration(tmp_path))[0]
    web.site.archive.configuration = ConfigurationService(tmp_path, web.store, settings, lambda _: True,
                                                          lambda _: None, senders=web.store)
    web.site.privacy.accounts = lambda: {ACCOUNT: (1, "A")}
    name = "mail-" + mail_id(2)
    state = web.store.load(name)
    state["imap"]["account_id"] = OTHER
    state["mail"] = {"text": "Foreign content"}
    web.store.save(name, state)
    response = post(web, form(web))
    assert response.status == 200
    with ZipFile(io.BytesIO(response.body)) as archive:
        assert b"Foreign content" not in archive.read("mails.json")
        assert b"Zahnarzt" not in archive.read("proposals.json")
        assert b"timezone" in archive.read("settings.json")


def test_mixed_sources_and_damaged_mail(web):
    item = web.store.load(f"proposal-{MAIL1}-formular")
    item["sources"] = [{"mail_id": mail_id(999), "proposal_id": "foreign"}]
    web.store.save(f"proposal-{MAIL1}-formular", item)
    (web.store.directory / ("mail-" + mail_id(989) + ".json")).write_text("{broken", encoding="utf8")
    response = post(web, form(web))
    assert response.status == 200
    with ZipFile(io.BytesIO(response.body)) as archive:
        manifest = json.loads(archive.read("manifest.json"))
        assert "proposals" in manifest["missing"] and "mails" in manifest["missing"]
        assert b"foreign" not in archive.read("proposals.json")


def test_inconsistent_inventory_fails_closed(web):
    state = web.store.load("mail-" + MAIL1)
    state["mail"] = {"text": "Text", "extracted_attachments": [{"filename": "Info"}]}
    web.store.save("mail-" + MAIL1, state)
    package = personal_export.Package(web.site, session_of(web, web.browser))
    with pytest.raises(ValueError):
        package.mail(MAIL1, OTHER)
    package.allowed.clear()
    with pytest.raises(ValueError):
        package.attachments()


def configure_personal_data(web, tmp_path, monkeypatch):
    from mailhelp.helpdocs.chat import ChatState, Turn, chat_name
    from mailhelp.mailbox.sent_messages import SentArchive, SentMessage
    from mailhelp.processing.instructions import Instructions

    settings = load_all(tmp_path, shipped_configuration(tmp_path))[0]
    web.site.archive.configuration = ConfigurationService(tmp_path, web.store, settings, lambda _: True,
                                                          lambda _: None, senders=web.store)
    web.site.privacy.accounts = lambda: {ACCOUNT: (1, "A")}
    Instructions(web.store).save(1, "Please be brief.", 0, "a" * 32)
    web.store.save(chat_name(session_of(web, web.browser).id), ChatState(updated_at=web.site.clock(), turns=[
        Turn(question="Private question", answer="Answer", revision="1")]).model_dump(mode="json"))
    message = SentMessage(key=MAIL1, message_id="<test>", sent_at=NOW, text="Sent text", digest="a" * 16)
    archives = [SentArchive(mailbox_id=i, account_id=account, folder="Sent", messages={MAIL1: message})
                for i, account in enumerate((ACCOUNT, OTHER), 1)]
    monkeypatch.setattr(personal_export.sent_messages, "readable", lambda *_: archives)


def test_sent_and_session_only(web, tmp_path, monkeypatch):
    configure_personal_data(web, tmp_path, monkeypatch)
    with ZipFile(io.BytesIO(post(web, form(web)).body)) as archive:
        assert len(json.loads(archive.read("sent.json"))) == 1
        assert b"Please be brief" in archive.read("instructions.json")
        assert b"Private question" in archive.read("help_chat.json")


def test_old_metrics_keep_missing_evidence_visible(web):
    metrics = recorder(web)
    lines = [json.loads(line) for line in metrics.path.read_text("utf8").splitlines()]
    for row in lines:
        del row["data_types"], row["transfer"]
    metrics.path.write_text("".join(json.dumps(row) + "\n" for row in lines), "utf8")
    web.site.archive.metrics = MetricsRecorder(metrics.path, MetricsSettings())
    assert "Nicht erfasst" in get(web)


def test_same_display_name_in_independent_instances_and_session_revocation(web, tmp_path, monkeypatch):
    from mailhelp.persistence.storage import JsonStore
    from tests.fakes.shared_web_actions import Web

    context(web)
    sender = "Schulbüro <sekretariat@fremd.example>"
    save_mail(web.store, 70, sender, "First instance", text="First private message")
    recorder(web)
    with JsonStore(tmp_path / "second-instance") as store:
        second = Web(store)
        save_mail(store, 70, sender, "Second instance", text="Second private message")
        assert "weicht von" in get(web, "/mail/" + mail_id(70))
        assert "weicht von" not in get(second, "/mail/" + mail_id(70))
        assert "model-external" not in get(second)
        with ZipFile(io.BytesIO(post(second, form(second)).body)) as archive:
            assert b"Second private" in archive.read("mails.json")
            assert b"First private" not in archive.read("mails.json")
    original = personal_export.Package.build
    def revoked(package):
        data = original(package)
        web.auth.revoke(package.session.id)
        return data
    monkeypatch.setattr(personal_export.Package, "build", revoked)
    assert post(web, form(web)).status == 409


def test_repeated_sender_checked_once_per_overview(web, monkeypatch):
    sender = "Schulbüro <sekretariat@fremd.example>"
    for number in range(80, 85):
        save_mail(web.store, number, sender, "Meeting", [proposal(number, f"p{number}")])
    checked = []
    describe = sender_check.describe

    def track(raw, known, *, always=False):
        checked.append(raw)
        return describe(raw, known, always=always)

    monkeypatch.setattr(sender_check, "describe", track)
    web.site.views.overview()
    assert checked.count(sender) == 1
    context(web)
    refreshed = web.site.views.overview()
    assert checked.count(sender) == 2
    assert any("weicht von" in item.sender_check for item in refreshed.open)
