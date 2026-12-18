"""Processing controls reuse the live session, CSRF and durable command inbox."""
import pytest

from mailhelp.domain.mail import MailState
from mailhelp.processing.retry import failed
from mailhelp.review.commands import CommandKind
from mailhelp.review.results import ResultStatus
from mailhelp.review.views import ReviewViews
from tests.fakes.processing_retry import errored
from tests.fakes.shared_web_actions import web as web


def put(web):
    state=errored()
    for _ in range(5):
        failed(state, state.config_fingerprint, state.created_at)
    web.store.save('mail-'+state.id, state.model_dump(mode='json'))
    return state.id


def load(web, ident):
    return web.store.load_model('mail-'+ident, MailState)


@pytest.mark.parametrize("already_requested", [False, True])
def test_retry_all_includes_26_expired_analyses_and_one_preparation_error(web, already_requested):
    from mailhelp.processing.orchestrator import Orchestrator
    from tests.fakes.shared_services import AnalyzerStub, Notify

    web.dialog.relevance_handler = Orchestrator(AnalyzerStub("relevant"), web.store, Notify(), 1, [], 1000)
    ids = set()
    for number in range(27):
        state = errored()
        state.id = f"{number + 100000:024x}"
        state.imap = state.imap.model_copy(update={"uid": number + 1})
        state.relevance = state.summary = None
        state.steps.summary_notification = "completed"
        if number == 25:
            state.mail = None
            state.steps.action_detection = "skipped"
        if number == 26:
            state.mail = None
            state.steps = type(state.steps)()
            if already_requested:
                state.processing_operation = "previous-request"
        if not state.retry_requested:
            ids.add(state.id)
        web.store.save("mail-" + state.id, state.model_dump(mode="json"))

    path = "/mails/fehler/alle"
    form = web.form(path + "?aktion=retry", action=path)
    assert len(ids) == 27 - int(already_requested)
    assert set(form["mails"].split(",")) == {ident + ":1" for ident in ids}
    for count in (len(ids), 0):
        answer = web.browser.request("POST", path, form)
        assert answer.headers["Location"].endswith(f"eingereiht={count}&von={len(ids)}")
    for _ in range(30):
        web.run()
        if all(load(web, ident).retry_requested for ident in ids):
            break
    assert all(load(web, ident).analysis_round == 2 and load(web, ident).retry_requested for ident in ids)
    assert web.writer.created == 0


@pytest.mark.parametrize("removed", [False, True])
def test_retry_rebuilds_expired_analysis_from_imap_once(web, removed):
    from types import SimpleNamespace
    ident = put(web)
    state = load(web, ident)
    state.steps.summary_notification = "completed"
    state.relevance = state.summary = None
    if removed:
        state.mail = None
        state.steps.action_detection = "skipped"
    web.store.save("mail-" + ident, state.model_dump(mode="json"))
    web.dialog.relevance_handler = SimpleNamespace(fingerprint_for=lambda _: "b"*64,
                                                 remember_topics=lambda fresh: None)
    path = "/mails/fehler/alle"
    form = web.form(path + "?aktion=retry", action=path)
    assert ident + ":1" in form["mails"]
    assert 'value="retry_mail"' in web.browser.request("GET", "/mail/" + ident).body.decode()
    for _ in range(2):
        assert web.browser.request("POST", path, form).status == 303
    web.run()
    fresh = load(web, ident)
    assert fresh.analysis_round == 2 and fresh.imap == state.imap
    assert fresh.config_fingerprint == "b"*64 and fresh.steps.preparation == "pending"
    assert fresh.steps.summary_notification == "completed" and not fresh.missing_analysis_steps
    assert fresh.retry_requested and not fresh.proposals and web.writer.created == 0
    assert 'value="retry_mail"' not in web.browser.request("GET", "/mail/" + ident).body.decode()


@pytest.mark.parametrize("decision", ["relevant", "unclear"])
def test_retry_after_retention_runs_the_pipeline_once_after_restart(tmp_path, decision):
    from mailhelp.mailbox.imap import FetchedMail
    from mailhelp.persistence.storage import JsonStore
    from mailhelp.processing.orchestrator import Orchestrator, ProcessingOutcome
    from mailhelp.review.commands import ReviewCommand
    from mailhelp.review.errors import StaleCommand
    from mailhelp.review.processing_actions import apply
    from tests.fakes.shared_services import AnalyzerStub, Notify

    mail = FetchedMail("INBOX", 1, 21, b"Subject: Retry\n\nBody")
    notify = Notify()
    with JsonStore(tmp_path) as store:
        worker = Orchestrator(AnalyzerStub("relevant"), store, notify, 1, [], 1000)
        run = worker._begin(mail)
        state = errored()
        state.id, state.imap = run.state.id, run.state.imap
        state.mail = state.relevance = state.summary = None
        state.steps.summary_notification = "completed"
        command = ReviewCommand(kind="retry_mail", source="web", actor="web:test", mail_id=state.id,
                                version=1, idempotency_key="retry-expired")
        store.save(run.name, state.model_dump(mode="json"))
        with pytest.raises(StaleCommand):
            apply(store, command)
        state.steps.proposal_notification = "sending"
        assert not state.can_retry_processing
        state.steps.proposal_notification = "pending"
        apply(store, command, worker)
        apply(store, command, worker)
    with JsonStore(tmp_path) as store:
        worker = Orchestrator(AnalyzerStub(decision), store, notify, 1, [], 1000)
        result = worker.process(mail)
        assert result["analysis_round"] == 2
        if decision == "unclear":
            assert result.outcome == ProcessingOutcome.WAITING and result["awaiting_relevance"]
        else:
            assert result.outcome == ProcessingOutcome.COMPLETED and result["error"] is None
            assert len(result["proposals"]) == 1
        assert len(notify.messages) == 1


@pytest.mark.parametrize('kind',['retry_mail','file_mail'])
def test_processing_controls_are_versioned_durable_and_idempotent(web, kind):
    ident=put(web)
    page=web.browser.request('GET','/status').body.decode()
    assert 'aufgegeben' in page and '5 von 5' in page
    form=web.form('/mail/'+ident, kind=kind)
    assert web.submit(form).status==303
    assert web.submit(form).status==303
    web.run()
    state=load(web,ident)
    assert state.analysis_round==2
    assert state.processing_filed==(kind=='file_mail')
    assert state.processing_operation==form['key']
    assert web.writer.created==0 and web.writer.reconciled==0
    if kind=='retry_mail':
        assert state.processing_retry is None and state.deferred_until is None
    history=web.store.load('history-'+ident)['events']
    assert len(history)==1 and history[0]['actor'].startswith('web:')
    entry=web.commands._entries()[-1]
    assert web.dialog.review.reconcile(entry.command).status==ResultStatus.DONE
    assert len(web.store.load('history-'+ident)['events'])==1
    assert web.submit({**form,'key':'another-key'}).status==409
    if kind=='file_mail':
        assert ReviewViews(web.store,'UTC').system().mails_failed==0
        assert 'bewusst abgelegt' in web.browser.request('GET','/mail/'+ident).body.decode()


@pytest.mark.parametrize('reason',['csrf','revoked','expired','changed'])
def test_processing_control_authorization_is_checked_at_admission_and_execution(web,reason):
    ident=put(web); form=web.form('/mail/'+ident, kind='retry_mail')
    if reason=='csrf':
        assert web.submit({**form,'csrf':'invalid'}).status==403
        return
    if reason=='expired':
        web.auth.revoke_all()
        assert web.submit(form).status in (303,401,403)
    else:
        assert web.submit(form).status==303
        if reason=='revoked':
            web.auth.revoke_all()
        else:
            state=load(web,ident);state.analysis_round+=1
            web.store.save('mail-'+ident,state.model_dump(mode='json'))
        web.run()
        result=web.commands._entries()[-1].result
        assert result.status==(ResultStatus.UNAUTHORIZED if reason=='revoked' else ResultStatus.STALE)
    assert load(web,ident).processing_operation is None


def test_unavailable_retained_data_and_missing_mail_cannot_be_retried(web):
    ident=put(web); form=web.form('/mail/'+ident, kind='retry_mail')
    state=load(web,ident);state.summary=None
    web.store.save('mail-'+ident,state.model_dump(mode='json'))
    html=web.browser.request('GET','/mail/'+ident).body.decode()
    assert 'value="retry_mail"' not in html and 'value="file_mail"' in html
    web.submit(form);web.run()
    assert web.commands._entries()[-1].result.status==ResultStatus.STALE
    from mailhelp.review.errors import StaleCommand
    from mailhelp.review.processing_actions import apply
    command=web.commands._entries()[-1].command
    web.store.save('mail-'+ident,None)
    with pytest.raises(StaleCommand,match='nicht mehr vorhanden'):
        apply(web.store,command)
    assert not web.dialog.review._took_effect(command)
    assert web.site.archive.mail_archive.failure_card(ident,'Betreff','csrf')==''


def test_queued_control_resumes_after_restart_and_checks_authoritative_state(web):
    ident=put(web);form=web.form('/mail/'+ident,kind='retry_mail')
    web.submit(form)
    command=web.commands._entries()[-1].command
    assert not web.dialog.review._took_effect(command)
    assert web.dialog.review.resume_admitted(command).status==ResultStatus.DONE
    assert web.dialog.review._took_effect(command)
    assert web.dialog.review.resume_admitted(command).status==ResultStatus.DONE
    assert load(web,ident).analysis_round==2
    assert CommandKind.RETRY_MAIL==command.kind
