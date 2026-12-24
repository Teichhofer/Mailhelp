"""Controlled counter-change through a synthetic Google calendar."""
import json
from datetime import UTC, datetime, timedelta

import httpx
import pytest

from mailhelp.config import RetentionSettings
from mailhelp.domain.proposal import ProposalStatus
from mailhelp.domain.verification import VerificationState
from mailhelp.external.http_writer import HttpWriter
from mailhelp.processing.write_verification import WriteVerifications, idempotency_key
from mailhelp.review.commands import ReviewCommand
from mailhelp.review.correction import execute, offer
from mailhelp.review.errors import StaleCommand
from mailhelp.review.results import ResultStatus
from mailhelp.runtime.retention import RetentionService
from tests.scenarios.web_scenario import mail_id

MID = mail_id(1)
DETAIL = f"/vorschlag/{MID}/elternabend"


@pytest.fixture
def changed(web, monkeypatch):
    state = dict(id="ev", summary="Termin", start={"dateTime": "2026-12-01T09:00:00+01:00"},
                 end={"dateTime": "2026-12-01T10:00:00+01:00"}, etag='"old"')
    calls = []
    options = {"account": "calendar"}

    def handle(request):
        if not request.url.path.endswith("/events/ev"):
            return httpx.Response(200, json={"id": options["account"]})
        if request.method == "PATCH":
            assert request.headers["If-Match"] == state["etag"]
            calls.append(json.loads(request.content))
            if not options.get("ignored"):
                state.update(calls[-1], etag=f'"tag-{len(calls)}"')
            if options.get("lost"):
                raise httpx.ReadTimeout("lost")
        if options.get("broken"):
            return httpx.Response(200, json={})
        if options.get("no_tag"):
            return httpx.Response(200, json={"id": "ev"})
        return httpx.Response(200, json=state)

    p = web.dialog.repository.load_current(MID, "elternabend").model_copy(update={
        "status": ProposalStatus.CONFIRMED, "target_event_id": "ev", "time_changes": ["9 auf 11 Uhr"],
        "start": datetime.fromisoformat("2026-12-01T11:00:00+01:00"),
        "end": datetime.fromisoformat("2026-12-01T12:00:00+01:00")})
    writer = HttpWriter("google_calendar", "synthetic", p.target, transport=httpx.MockTransport(handle),
                        calendar_timezone="Europe/Berlin")
    service = web.dialog.review
    monkeypatch.setattr(service, "_writer_for", lambda proposal: writer)
    checks = WriteVerifications(web.store)
    prepared = writer._prepare_target(p, idempotency_key(p), "ev")
    checks.intent(p, writer, prepared.expected, "update")
    verifying = checks.begin(p, prepared.operation(), "updated", writer)
    web.dialog.persist(verifying)
    created, record = checks.check(verifying, writer, web.dialog.persist)
    assert record.state == VerificationState.VERIFIED
    web.dialog.persist(created)
    data = offer(web.store, created, 10)
    command = ReviewCommand(kind="undo_change", source="web", actor="web:test", mail_id=MID,
                            proposal_id=created.id, version=created.version, idempotency_key="test_undo",
                            proposal_hash=data["digest"])
    return service, command, created, state, calls, options


@pytest.mark.parametrize("lost", [False, True])
def test_confirm_exact_correction(web, changed, lost):
    service, cmd, created, state, calls, options = changed
    options["lost"] = lost
    page = web.browser.request("GET", DETAIL).body.decode()
    assert "09:00" in page and "11:00" in page and "Eintrag wieder entfernen" not in page
    assert len(calls) == 1 and not service._took_effect(cmd)
    assert web.submit(web.form(DETAIL, kind="undo_change")).status == 303
    web.run()
    assert len(calls) == 2 and "09:00" in state["start"]["dateTime"]
    if lost:
        assert "Rücknahme prüfen" in web.browser.request("GET", DETAIL).body.decode()
        assert web.submit(web.form(DETAIL, kind="undo_change")).status == 303
        web.run()
    assert service._took_effect(cmd) and len(calls) == 2
    assert not offer(web.store, created, 10)
    assert "Keine sichere Rücknahme" in web.browser.request("GET", DETAIL).body.decode()


def test_correction_refuses_stale_or_unauthorized_requests(web, changed, monkeypatch):
    service, cmd, created, state, calls, options = changed
    assert not offer(web.store, created, 0)
    with pytest.raises(StaleCommand):
        execute(service, cmd.model_copy(update={"version": 2}))
    with pytest.raises(StaleCommand):
        execute(service, cmd.model_copy(update={"proposal_hash": "0"*64}))
    options["account"] = "different"
    with pytest.raises(StaleCommand):
        execute(service, cmd)
    options["account"] = "calendar"
    state["etag"] = '"different"'
    with pytest.raises(StaleCommand):
        execute(service, cmd)
    state["etag"] = '"tag-1"'
    state["status"] = "cancelled"
    assert execute(service, cmd).status == ResultStatus.WRITE_UNCERTAIN
    del state["status"]
    monkeypatch.setattr(service, "_authorized", lambda c: False)
    assert execute(service, cmd).status == ResultStatus.UNAUTHORIZED
    monkeypatch.setattr(service, "_writer_for", lambda p: None)
    with pytest.raises(StaleCommand):
        execute(service, cmd)
    assert len(calls) == 1
    cleanup = RetentionService(web.store, RetentionSettings(), service.controller.logger)
    cleanup._corrections(datetime.now(UTC))
    assert offer(web.store, created, 10)
    cleanup._corrections(datetime.now(UTC) + timedelta(days=2))
    assert not offer(web.store, created, 10)


def test_missing_marker_blocks_second_change(changed, monkeypatch):
    service, cmd, _, state, calls, options = changed
    options["ignored"] = True
    monkeypatch.setattr(service, "_authorized", lambda c: True)
    for _ in range(2):
        assert execute(service, cmd).status == ResultStatus.WRITE_UNCERTAIN
    assert len(calls) == 2 and "11:00" in state["start"]["dateTime"]


def test_revalidate_at_write_boundary(web, changed, monkeypatch):
    service, cmd, created, _, calls, options = changed

    def revoke(c):
        web.dialog.persist(created.model_copy(update={"version": 2}))
        return True

    monkeypatch.setattr(service, "_authorized", revoke)
    with pytest.raises(StaleCommand):
        execute(service, cmd)
    assert len(calls) == 1


def test_no_revision_in_response_disables_offer(changed):
    service, cmd, created, state, calls, options = changed
    writer = service._writer_for(created)
    event = writer.existing_event("ev")
    options["ignored"] = True
    options["no_tag"] = True
    assert "_correction" not in writer._tracked_change(event, {}, "safe")


def test_missing_or_unusable_revision_never_authorizes_a_blind_patch(web, changed):
    from mailhelp.llm.adapter import PermanentError, UncertainWriteError
    service, cmd, created, state, calls, options = changed
    writer = service._writer_for(created)
    with pytest.raises(PermanentError):
        writer.conditional_change("ev", "*", {}, "test")
    assert len(calls) == 1
    event = writer.existing_event("ev")
    options["broken"] = True
    with pytest.raises(UncertainWriteError):
        writer._tracked_change(event, {}, "safe")
    assert len(calls) == 2


def test_cancellation_has_provider_guidance_without_confirmation(web, changed):
    from mailhelp.web.correction import panel
    service, cmd, created, state, calls, options = changed
    cancelled = created.model_copy(update={"version": 2, "is_cancellation": True, "target_provider": "caldav"})
    html = panel(web.site.views, cancelled, "test")
    assert "caldav" in html and "nicht wiederherstellbar" in html and "<form" not in html


def test_changed_event_cannot_be_deleted_as_new(changed):
    from mailhelp.review.errors import ReviewError
    service, cmd, created, state, calls, options = changed
    with pytest.raises(ReviewError, match="Geänderte Termine"):
        service._remove_created(cmd.model_copy(update={"kind": "remove_created"}))
    assert len(calls) == 1


def test_reconcile_requires_unchanged_counter_change_even_when_marker_survives(changed, monkeypatch):
    service, cmd, created, state, calls, options = changed
    monkeypatch.setattr(service, "_authorized", lambda c: True)
    options["lost"] = True
    assert execute(service, cmd).status == ResultStatus.WRITE_UNCERTAIN
    state.update(location="Extern geändert", etag='"foreign"')
    assert execute(service, cmd).status == ResultStatus.WRITE_UNCERTAIN
    assert not service._took_effect(cmd) and len(calls) == 2


def test_non_creation_receipt_blocks_removal_even_without_target_field(web, changed):
    service, cmd, created, state, calls, options = changed
    web.dialog.persist(created.model_copy(update={"target_event_id": None}))
    assert "Eintrag wieder entfernen" not in web.browser.request("GET", DETAIL).body.decode()
    with pytest.raises(StaleCommand):
        service._remove_created(cmd)
    assert len(calls) == 1
