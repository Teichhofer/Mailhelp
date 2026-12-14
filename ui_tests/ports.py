"""9.8.4: start a browser test server on a port nobody took between probe and bind.

A probed port is released before the server binds it. Under parallel workers on Windows,
another socket can take it in between: the web server binds exclusively and then fails
with WinError 10048, as one WebKit fixture did in a 9.8 measurement run. Only the port
choice is repeated; a failing test is never run again.
"""
from __future__ import annotations

import errno
import socket
from collections.abc import Callable

ATTEMPTS = 5


def free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def _taken(error: BaseException) -> bool:
    """WebServer wraps the bind error; look through the chain for EADDRINUSE."""
    while error is not None:
        if isinstance(error, OSError) and error.errno == errno.EADDRINUSE:
            return True
        error = error.__cause__
    return False


def start_on_free_port[T](start: Callable[[int], T], attempts: int = ATTEMPTS) -> tuple[int, T]:
    """Call ``start(port)`` with a fresh port until one binds; other errors pass through."""
    for attempt in range(1, attempts + 1):
        port = free_port()
        try:
            return port, start(port)
        except Exception as error:
            if attempt == attempts or not _taken(error):
                raise
    raise ValueError("attempts must be positive")
