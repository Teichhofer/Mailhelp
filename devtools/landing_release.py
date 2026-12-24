"""Build a landing page release from one Git commit and compare it with the published release (9.0.4).

Every deployment publishes changed landing pages and subpages as well (AGENTS.md). Usage::

    python -m devtools.landing_release build <out-directory> [--commit HEAD]
    python -m devtools.landing_release compare <live-digests.txt> [--commit HEAD]

``build`` writes ``inboxstride-<release>.tar.gz`` and ``manifest-<release>.json`` for
``devtools/landing_install.py`` from the committed ``landing/`` files only, never from the working tree.
``compare`` reads ``sha256sum`` output of the published release (run in ``/opt/inboxstride/current``)
and lists the files that differ; exit code 1 means a new release must be published.
"""
from __future__ import annotations

import argparse
import datetime
import gzip
import hashlib
import io
import json
import subprocess
import sys
import tarfile
from collections.abc import Callable, Sequence
from pathlib import Path

Git = Callable[[list[str]], bytes]


def _git(arguments: list[str]) -> bytes:
    return subprocess.check_output(["git", *arguments])


def committed(commit: str, git: Git = _git) -> dict[str, bytes]:
    """The landing files of *commit*, by their path inside the release."""
    names = git(["ls-tree", "-r", "--name-only", commit, "landing/"]).decode().split()
    return {name.removeprefix("landing/"): git(["show", f"{commit}:{name}"]) for name in names}


def build(out: Path, commit: str = "HEAD", git: Git = _git,
          now: Callable[[], datetime.datetime] = lambda: datetime.datetime.now(datetime.UTC)) -> str:
    """Write a reproducible archive (fixed mode and time) and its manifest; returns the release id."""
    short = git(["rev-parse", "--short=7", commit]).decode().strip()
    release = now().strftime("%Y%m%dT%H%M%SZ") + "-" + short
    files = committed(commit, git)
    archive = out / f"inboxstride-{release}.tar.gz"
    out.mkdir(parents=True, exist_ok=True)
    with (gzip.GzipFile(archive, mode="wb", mtime=0) as compressed,
          tarfile.open(fileobj=compressed, mode="w") as tar):
        for name, data in sorted(files.items()):
            info = tarfile.TarInfo(name)
            info.size, info.mode, info.mtime = len(data), 0o644, 0
            tar.addfile(info, io.BytesIO(data))
    manifest = {"release_id": release, "source_commit": short,
                "archive_sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
                "file_digests": {name: hashlib.sha256(data).hexdigest() for name, data in sorted(files.items())}}
    (out / f"manifest-{release}.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return release


def live_digests(text: str) -> dict[str, str]:
    """``sha256sum`` lines (also binary-mode ``*`` names) as path → digest."""
    result = {}
    for line in text.splitlines():
        if line.strip():
            digest, name = line.split(maxsplit=1)
            result[name.strip().lstrip("*").removeprefix("./")] = digest
    return result


def compare(live: dict[str, str], commit: str = "HEAD", git: Git = _git) -> list[str]:
    """Committed landing files that are missing or different in the published release."""
    files = committed(commit, git)
    return sorted(name for name, data in files.items() if live.get(name) != hashlib.sha256(data).hexdigest())


def main(argv: Sequence[str] | None = None, git: Git = _git) -> int:
    parser = argparse.ArgumentParser(prog="python -m devtools.landing_release")
    parser.add_argument("action", choices=["build", "compare"])
    parser.add_argument("path", type=Path)
    parser.add_argument("--commit", default="HEAD")
    args = parser.parse_args(argv)
    if args.action == "build":
        print(build(args.path, args.commit, git))
        return 0
    changed = compare(live_digests(args.path.read_text(encoding="utf-8")), args.commit, git)
    for name in changed:
        print("GEAENDERT", name)
    print("LANDING_AKTUELL" if not changed else "LANDING_VEROEFFENTLICHEN")
    return 1 if changed else 0


if __name__ == "__main__":
    sys.exit(main())
