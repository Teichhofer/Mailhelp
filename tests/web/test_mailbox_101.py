from contextlib import contextmanager
from types import SimpleNamespace

from mailhelp.app import setup_runtime
from mailhelp.mailbox.imap import FolderNotReadable, ImapLoginRejected
from mailhelp.web import own_checks
from mailhelp.web.connections_site import CHECK, PATH


def test_separate_probes_keep_success_and_discard_a_stale_revision(profiled, monkeypatch):
    web, runtime = profiled.web, profiled.runtime
    errors = {2: ImapLoginRejected("denied")}
    seen = []

    @contextmanager
    def connect(cfg, credentials, box):
        seen.append(box.id)
        if box.id in errors:
            raise errors[box.id]
        yield SimpleNamespace(check_access=lambda folders: seen.append(folders))

    monkeypatch.setattr(setup_runtime, "_reader", connect)
    monkeypatch.setattr(runtime, "credentials", lambda cfg: SimpleNamespace(imap={1: True, 2: True}))
    runtime.update_profile_checks()
    assert own_checks.names(runtime, PATH)[:2] == ["imap:1", "imap:2"]
    assert own_checks.label("imap:1") == "Postfach 1"

    def probe(n):
        form = web.form(PATH, action=CHECK, name=f"imap:{n}")
        assert web.browser.request("POST", CHECK, form).status == 303
        return runtime.diagnostics.state().results[f"imap:{n}"]

    first = probe(1)
    assert first.status == "ready"
    assert probe(2).code == "auth"
    assert seen == [1, ["INBOX"], 2]
    errors[1] = TimeoutError()
    assert probe(1).last_success == first.checked_at
    page = web.browser.request("GET", PATH).body.decode()
    assert "Zeitlimit erreicht" in page and "Zuletzt erfolgreich" in page
    errors[2] = FolderNotReadable("no")
    assert probe(2).code == "permission"
    monkeypatch.setattr(runtime, "credentials", lambda cfg: None)
    assert probe(2).code == "auth"
    monkeypatch.setattr(runtime.setup, "fingerprint", lambda: "a" * 64)
    assert web.site.connection_states().checks["imap:1"].status == "unchecked"
    monkeypatch.setattr(runtime.diagnostics, "revision", runtime.setup.fingerprint)
    assert probe(1).last_success is None
