"""9.0.4: landing releases come from committed files only and stale published pages are detected."""
import datetime
import hashlib
import json
import runpy
import subprocess
import sys
import tarfile

import pytest

from devtools import landing_release
from devtools.landing_release import build, compare, live_digests, main

FILES = {"landing/public/datenschutz/index.html": b"<p>openid</p>\n", "landing/lead_service.py": b"print(1)\n"}


def git(arguments):
    """A synthetic repository: two committed landing files at commit abc1234."""
    if arguments[0] == "rev-parse":
        return b"abc1234\n"
    if arguments[0] == "ls-tree":
        assert arguments[-1] == "landing/"
        return "\n".join(FILES).encode()
    return FILES[arguments[1].split(":", 1)[1]]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def test_a_release_is_reproducible_and_matches_its_manifest(tmp_path):
    now = lambda: datetime.datetime(2026, 11, 29, 6, 30, 31, tzinfo=datetime.UTC)  # noqa: E731
    release = build(tmp_path / "a", git=git, now=now)
    again = build(tmp_path / "b", git=git, now=now)
    assert release == again == "20261129T063031Z-abc1234"
    archive = tmp_path / "a" / f"inboxstride-{release}.tar.gz"
    assert archive.read_bytes() == (tmp_path / "b" / f"inboxstride-{release}.tar.gz").read_bytes()
    manifest = json.loads((tmp_path / "a" / f"manifest-{release}.json").read_text(encoding="utf-8"))
    assert manifest["archive_sha256"] == digest(archive.read_bytes()) and manifest["source_commit"] == "abc1234"
    with tarfile.open(archive) as tar:
        assert sorted(tar.getnames()) == ["lead_service.py", "public/datenschutz/index.html"]
        assert all(item.mode == 0o644 and item.mtime == 0 for item in tar.getmembers())
    assert manifest["file_digests"]["public/datenschutz/index.html"] == digest(b"<p>openid</p>\n")


def test_regression_an_unpublished_privacy_page_is_reported(tmp_path, capsys):
    """Regression: the privacy pages changed in 9.0.1 were not published with the deployment."""
    live = tmp_path / "live.txt"
    live.write_text(f"{digest(b'<p>alt</p>')} *./public/datenschutz/index.html\n\n"
                    f"{digest(b'print(1)' + bytes([10]))}  ./lead_service.py\n", encoding="utf-8")
    assert main(["compare", str(live)], git=git) == 1
    out = capsys.readouterr().out.splitlines()
    assert out == ["GEAENDERT public/datenschutz/index.html", "LANDING_VEROEFFENTLICHEN"]
    live.write_text(f"{digest(b'<p>openid</p>' + bytes([10]))}  public/datenschutz/index.html\n"
                    f"{digest(b'print(1)' + bytes([10]))}  lead_service.py\n", encoding="utf-8")
    assert main(["compare", str(live)], git=git) == 0
    assert capsys.readouterr().out.splitlines() == ["LANDING_AKTUELL"]
    assert compare({}, git=git) == ["lead_service.py", "public/datenschutz/index.html"]
    assert live_digests("") == {}


def test_the_command_builds_into_the_given_directory(tmp_path, capsys):
    assert main(["build", str(tmp_path)], git=git) == 0
    release = capsys.readouterr().out.strip()
    assert (tmp_path / f"inboxstride-{release}.tar.gz").exists()


def test_real_git_reads_the_committed_landing_files_of_this_repository(monkeypatch):
    files = landing_release.committed("HEAD")
    assert "build_site.py" in files and "public/datenschutz/index.html" in files
    assert landing_release._git(["rev-parse", "--short=7", "HEAD"]).strip() == subprocess.check_output(
        ["git", "rev-parse", "--short=7", "HEAD"]).strip()


def test_the_module_entry_point_exits_with_the_comparison_result(tmp_path, monkeypatch):
    live = tmp_path / "live.txt"
    live.write_text("", encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["landing_release", "compare", str(live)])
    with pytest.raises(SystemExit) as stopped:
        runpy.run_module("devtools.landing_release", run_name="__main__")
    assert stopped.value.code == 1


def test_gzip_header_is_independent_of_the_build_clock(tmp_path):
    release = build(tmp_path, git=git)
    archive = tmp_path / f"inboxstride-{release}.tar.gz"
    assert int.from_bytes(archive.read_bytes()[4:8], "little") == 0
