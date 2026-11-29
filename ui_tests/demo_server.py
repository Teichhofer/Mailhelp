"""9.2: the real demo server for browser tests, shared by test_ui_demo and test_ui_demo_analytics."""
from __future__ import annotations

import socket
import threading
from types import SimpleNamespace

from mailhelp.app import demo
from mailhelp.config import WebSettings
from mailhelp.persistence.storage import JsonStore


class Log:
    def event(self, *args, **kwargs):
        return None


def serve(tmp_path):
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    settings = WebSettings(enabled=True, host="127.0.0.1", port=port, allowed_hosts=[f"127.0.0.1:{port}"])
    stopped = threading.Event()
    with JsonStore(tmp_path / "data" / "demo") as store:
        server, runtimes = demo.create_demo(tmp_path, store, settings, "s" * 40, Log())
        worker = threading.Thread(target=demo._work, args=(runtimes, stopped), daemon=True)
        server.start()
        worker.start()
        try:
            yield SimpleNamespace(url=f"http://127.0.0.1:{port}", runtimes=runtimes)
        finally:
            stopped.set()
            worker.join(timeout=5)
            server.stop()
            runtimes.close()
