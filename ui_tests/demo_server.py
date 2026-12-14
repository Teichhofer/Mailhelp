"""9.2: the real demo server for browser tests, shared by test_ui_demo and test_ui_demo_analytics."""
from __future__ import annotations

import threading
from types import SimpleNamespace

from mailhelp.app import demo
from mailhelp.config import WebSettings
from mailhelp.persistence.storage import JsonStore
from ports import start_on_free_port


class Log:
    def event(self, *args, **kwargs):
        return None


def serve(tmp_path):
    stopped = threading.Event()
    with JsonStore(tmp_path / "data" / "demo") as store:
        def start(port):
            # create_demo opens no visitor runtime before first use; a retry starts it like a restart.
            settings = WebSettings(enabled=True, host="127.0.0.1", port=port, allowed_hosts=[f"127.0.0.1:{port}"])
            server, runtimes = demo.create_demo(tmp_path, store, settings, "s" * 40, Log())
            server.start()
            return server, runtimes
        port, (server, runtimes) = start_on_free_port(start)
        worker = threading.Thread(target=demo._work, args=(runtimes, stopped), daemon=True)
        worker.start()
        try:
            yield SimpleNamespace(url=f"http://127.0.0.1:{port}", runtimes=runtimes)
        finally:
            stopped.set()
            worker.join(timeout=5)
            server.stop()
            runtimes.close()
