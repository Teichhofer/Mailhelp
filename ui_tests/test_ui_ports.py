"""9.8.4: the browser test server survives a port taken between probe and bind (no browser)."""
from __future__ import annotations

import errno
import socket

import pytest

from demo_server import Log
from mailhelp.web import WebServer
from mailhelp.web.server import WebServerError
from ports import free_port, start_on_free_port


def handler(request):
    raise AssertionError("never called")


def test_a_port_taken_after_the_probe_is_replaced_by_a_fresh_one(monkeypatch):
    with socket.socket() as other:
        # The same state as in the measurement run: the probed port is bound by another socket.
        other.bind(("127.0.0.1", 0))
        other.listen()
        taken = other.getsockname()[1]
        probes = iter([taken])
        monkeypatch.setattr("ports.free_port", lambda: next(probes, None) or free_port())
        tried = []

        def start(port):
            tried.append(port)
            server = WebServer("127.0.0.1", port, handler, Log())
            server.start()
            return server

        port, server = start_on_free_port(start)
        try:
            assert tried[0] == taken and port == tried[-1] != taken and len(tried) == 2
            assert server.address == ("127.0.0.1", port)
        finally:
            server.stop()


def test_other_errors_and_exhausted_attempts_are_reported(monkeypatch):
    calls = []

    def broken(port):
        calls.append(port)
        raise WebServerError("anderer Fehler") from OSError(13, "Zugriff verweigert")

    with pytest.raises(WebServerError):
        start_on_free_port(broken)
    assert len(calls) == 1

    def always_taken(port):
        calls.append(port)
        raise WebServerError("belegt") from OSError(errno.EADDRINUSE, "belegt")

    calls.clear()
    with pytest.raises(WebServerError):
        start_on_free_port(always_taken, attempts=3)
    assert len(calls) == 3
    with pytest.raises(ValueError):
        start_on_free_port(always_taken, attempts=0)
