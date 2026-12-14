"""9.8.0: a briefly held state file on Windows must not fail a sign-in (seen in the local full run)."""
import os

import pytest

from inboxstride_auth import secret_store, state_file
from inboxstride_auth.models import AuthState
from inboxstride_auth.state_file import StateFile


def test_regression_a_briefly_blocked_replace_is_retried(tmp_path, monkeypatch):
    replace, calls = os.replace, []

    def blocked_twice(source, target):
        calls.append(target)
        if len(calls) <= 2:
            raise PermissionError(5, "Zugriff verweigert")
        replace(source, target)

    monkeypatch.setattr(state_file.os, "replace", blocked_twice)
    pauses = []
    monkeypatch.setattr("time.sleep", pauses.append)
    stored = StateFile(tmp_path).write(AuthState(), 0)
    assert stored.revision == 1 and StateFile(tmp_path).read().revision == 1
    assert len(calls) == 3 and pauses == [0.01, 0.02]
    assert [path.name for path in tmp_path.iterdir()] == ["auth-state.json"]


def test_a_persistent_block_is_reported_and_leaves_no_temporary_file(tmp_path, monkeypatch):
    calls = []

    def blocked(source, target):
        calls.append(target)
        raise PermissionError(5, "Zugriff verweigert")

    monkeypatch.setattr(state_file.os, "replace", blocked)
    monkeypatch.setattr("time.sleep", lambda seconds: None)
    with pytest.raises(PermissionError):
        StateFile(tmp_path).write(AuthState(), 0)
    assert len(calls) == 8 and list(tmp_path.iterdir()) == []


def test_regression_the_secret_store_also_retries_a_briefly_blocked_replace(tmp_path, monkeypatch):
    key = tmp_path / "key"
    secret_store.create_key(key)
    replace, calls = os.replace, []

    def blocked_once(source, target):
        calls.append(target)
        if len(calls) == 1:
            raise PermissionError(5, "Zugriff verweigert")
        replace(source, target)

    monkeypatch.setattr("os.replace", blocked_once)
    monkeypatch.setattr("time.sleep", lambda seconds: None)
    secret_store.add_key(key)
    assert len(calls) == 2 and len(key.read_text(encoding="ascii").split()) == 2
    assert [path.name for path in tmp_path.iterdir()] == ["key"]
