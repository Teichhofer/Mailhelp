"""Isolated converter entry point: only JSON on stdin and PDF bytes on stdout."""
from __future__ import annotations

import sys

from ..i18n import Locale, use_locale
from .models import PdfSnapshot
from .render import render


def main() -> None:
    snapshot = PdfSnapshot.model_validate_json(sys.stdin.buffer.read())
    with use_locale(Locale(sys.argv[2])):
        sys.stdout.buffer.write(render(snapshot, int(sys.argv[1])))
