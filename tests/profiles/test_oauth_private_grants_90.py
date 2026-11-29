"""Private generations cannot overwrite another prepared access or fall back to old live targets."""
import pytest

from mailhelp.external.contracts import ExternalUnavailable
from mailhelp.external.oauth_grants import grant_path, load_grant, save_grant
from mailhelp.external.pending_target import PendingTarget
from mailhelp.mailbox.pending_reader import PendingMailboxReader


def test_private_generation_is_idempotent_bounded_and_has_no_path_escape(tmp_path):
    identity = "a" * 32
    save_grant(tmp_path, identity, {"refresh_token": "synthetic-private"})
    assert load_grant(tmp_path, identity) == {"refresh_token": "synthetic-private"}
    save_grant(tmp_path, identity, {"refresh_token": "synthetic-private"})
    with pytest.raises(ValueError, match="bereits"):
        save_grant(tmp_path, identity, {"refresh_token": "different"})
    with pytest.raises(ValueError, match="Generation|generation"):
        grant_path(tmp_path, "../escape")
    path = grant_path(tmp_path, identity)
    path.write_text("[]")
    with pytest.raises(ValueError, match="speicher"):
        load_grant(tmp_path, identity)
    path.write_text("x" * 32769)
    with pytest.raises(ValueError, match="speicher"):
        load_grant(tmp_path, identity)


def test_pending_target_blocks_every_external_operation():
    writer = PendingTarget("calendar", "", 2)
    for action in (writer.check_access, lambda: writer.reconcile("key"), lambda: writer.prepare(None, "key"),
                   lambda: writer.fetch_events_in_window(None, None), writer.fetch_active_tasks):
        with pytest.raises(ExternalUnavailable, match="Ziel auswählen"):
            action()
    writer.close()
    reader = PendingMailboxReader("synthetic-account")
    for action in (reader.check_access, reader.list_folders, lambda: reader.discover_since(None),
                   lambda: reader.fetch_uid(None)):
        with pytest.raises(ExternalUnavailable, match="auswählen"):
            action()
    reader.close()
