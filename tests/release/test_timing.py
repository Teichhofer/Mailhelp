"""The measurement helper rejects missing and contradictory results instead of reporting a median."""
import importlib.metadata
import json
import runpy
import sys
from itertools import count
from pathlib import Path
from types import SimpleNamespace

import pytest

from devtools import timing


def run(label, python=600.0, browser=500.0, codes=(0, 0)):
    return {"label": label, "seconds": round(python + browser, 2),
            "phases": {"python": {"seconds": python, "returncode": codes[0]},
                       "browser": {"seconds": browser, "returncode": codes[1]}}}


def test_measure_runs_both_phases_sequentially_and_adds_real_time(monkeypatch):
    seen, ticks = [], count(step=5)
    monkeypatch.setattr(importlib.metadata, "version", lambda name: "1.0")

    def runner(command, **kwargs):
        seen.append(command)
        assert kwargs == {"cwd": timing.ROOT, "check": False}
        return SimpleNamespace(returncode=len(seen) - 1)

    result = timing.measure("nachher1", runner, lambda: float(next(ticks)))
    assert seen == list(timing.PHASES.values())
    assert result["phases"] == {"python": {"seconds": 5, "returncode": 0}, "browser": {"seconds": 5, "returncode": 1}}
    assert result["seconds"] == 10 and result["label"] == "nachher1"
    assert set(result["packages"]) == set(timing.PACKAGES) and result["cpu"]


def test_missing_package_is_reported_as_absent(monkeypatch):
    def version(name):
        raise importlib.metadata.PackageNotFoundError(name)

    monkeypatch.setattr(importlib.metadata, "version", version)
    assert set(timing.environment()["packages"].values()) == {None}


def test_summary_uses_only_complete_runs_and_lists_failures():
    summary = timing.summarize([run("a", 700), run("b", 730, codes=(0, 1)), run("c", 720), run("d", 760)])
    assert summary["complete"] == ["a", "c", "d"] and summary["failed"] == ["b"]
    assert summary["median_seconds"] == 1220 and (summary["min_seconds"], summary["max_seconds"]) == (1200, 1260)
    assert summary["phase_medians"] == {"python": 720, "browser": 500}


@pytest.mark.parametrize("change,message", [
    (lambda r: r.pop("label"), "Bezeichnung"),
    (lambda r: r["phases"].pop("browser"), "fehlt"),
    (lambda r: r["phases"].update(extra={}), "fehlt"),
    (lambda r: r["phases"].update(python=None), "ohne Messwerte"),
    (lambda r: r["phases"]["python"].update(seconds=0), "Dauer"),
    (lambda r: r["phases"]["python"].update(seconds=True), "Dauer"),
    (lambda r: r["phases"]["python"].update(seconds="600"), "Dauer"),
    (lambda r: r["phases"]["browser"].pop("returncode"), "Rückgabewert"),
    (lambda r: r["phases"]["browser"].update(returncode=False), "Rückgabewert"),
    (lambda r: r.update(seconds=900), "widerspricht"),
    (lambda r: r.pop("seconds"), "widerspricht"),
])
def test_incomplete_or_contradictory_runs_are_rejected(change, message):
    broken = run("x")
    change(broken)
    with pytest.raises(ValueError, match=message):
        timing.summarize([run("a"), broken])


@pytest.mark.parametrize("runs,message", [
    ([], "Kein vollständiger"),
    ([run("a", codes=(1, 0))], "Kein vollständiger"),
    ([run("a"), run("a")], "Doppelte"),
    (["a"], "Bezeichnung"),
])
def test_no_median_without_unique_complete_runs(runs, message):
    with pytest.raises(ValueError, match=message):
        timing.summarize(runs)


def test_saving_follows_the_release_formula():
    assert timing.saving({"median_seconds": 1320}, {"median_seconds": 660}) == 50.0
    assert timing.saving({"median_seconds": 1000}, {"median_seconds": 1100}) == -10.0


def test_inventory_counts_areas_and_browser_devices():
    lines = ["tests/services/test_process_safety.py::test_a[found-A1]",
             "tests/external/test_verification_matrix.py::test_v[V1-caldav_calendar]",
             "tests/services/test_load_store_lock.py::test_lock",
             "ui_tests/test_ui_login.py::test_login[desktop]", "ui_tests/test_ui_login.py::test_login[a-mobile-b]",
             "ui_tests/test_ui_oauth.py::test_consent[desktopish]",
             "ui_tests/test_ui_demo.py::test_plain", "tests/unit/test_core.py::test_x",
             "", "7262 tests collected in 9.00s"]
    assert timing.inventory(lines) == {
        "tests": 8, "areas": {"abort_matrices": 2, "browser": 4, "load": 1, "other": 1},
        "browser_devices": {"desktop": 1, "mobile": 1}}
    with pytest.raises(ValueError, match="Doppelte"):
        timing.inventory(lines[:1] * 2)


def test_command_line(tmp_path, monkeypatch, capsys):
    before, after = tmp_path / "before.json", tmp_path / "after.json"
    before.write_text(json.dumps({"runs": [run("v1", 700), run("v2", 720)]}), encoding="utf-8")
    measured = iter([run("n1", 300, 300), run("n2", 300, 300, codes=(0, 2))])
    monkeypatch.setattr(timing, "measure", lambda label: next(measured) | {"label": label})
    assert timing.main(["run", "n1", "--output", str(after)]) == 0
    assert timing.main(["run", "n2", "--output", str(after)]) == 1
    assert [item["label"] for item in json.loads(after.read_text(encoding="utf-8"))] == ["n1", "n2"]
    capsys.readouterr()
    assert timing.main(["summary", str(before)]) == 0
    assert json.loads(capsys.readouterr().out)["median_seconds"] == 1210
    assert timing.main(["compare", str(before), str(after)]) == 0
    assert "Einsparung 50.4 %" in capsys.readouterr().out
    collected = tmp_path / "ids.txt"
    collected.write_text("ui_tests/test_ui_login.py::test_login[desktop]\n", encoding="utf-8")
    assert timing.main(["inventory", str(collected)]) == 0
    assert json.loads(capsys.readouterr().out)["browser_devices"] == {"desktop": 1}
    after.write_text("[]", encoding="utf-8")
    assert timing.main(["compare", str(before), str(after)]) == 1
    assert "Kein vollständiger" in capsys.readouterr().err


def test_module_entry_point(monkeypatch, tmp_path):
    report = tmp_path / "runs.json"
    report.write_text(json.dumps([run("a")]), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["timing", "summary", str(report)])
    with pytest.raises(SystemExit) as exit_code:
        runpy.run_path(str(Path(timing.__file__)), run_name="__main__")
    assert exit_code.value.code == 0
