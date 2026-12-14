"""Measure and compare the two local acceptance commands (plan 9.8, section A).

python -m devtools.timing run LABEL --output FILE      one sequential run of both commands
python -m devtools.timing summary FILE                 median of the complete runs
python -m devtools.timing compare BEFORE AFTER         saving in percent of the median
python -m devtools.timing inventory PATH...            count collected test IDs by area
"""
from __future__ import annotations

import argparse
import importlib.metadata
import json
import os
import platform
import re
import statistics
import subprocess
import sys
import time
from collections import Counter
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
# The acceptance commands from AGENTS.md. They never run at the same time.
PHASES = {
    "python": [sys.executable, "-m", "devtools.check", "full", "--workers", "12"],
    "browser": [sys.executable, "-m", "pytest", "ui_tests", "-n", "6", "--dist", "worksteal", "--no-cov"],
}
PACKAGES = ("pytest", "pytest-xdist", "pytest-cov", "coverage", "playwright", "hatchling")
# Areas that the plan counts separately. Everything else is "other".
AREAS = {
    "abort_matrices": ("tests/services/test_process_safety.py", "tests/external/test_provider_safety_matrix.py",
                       "tests/external/test_verification_matrix.py"),
    "load": ("tests/services/test_load_",),
    "browser": ("ui_tests/",),
}
# Device presets from ui_tests/conftest.py; some tests choose the engine or viewport width instead.
DEVICE = re.compile(r"[\[-](desktop|mobile|narrow|webkit|chromium|390|1366)(?=[\]-])")


def environment() -> dict[str, Any]:
    versions: dict[str, str | None] = {}
    for name in PACKAGES:
        try:
            versions[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            versions[name] = None
    return {"os": platform.platform(), "cpu": os.cpu_count(), "python": platform.python_version(),
            "packages": versions}


def measure(label: str, runner: Callable[..., Any] = subprocess.run,
            clock: Callable[[], float] = time.perf_counter) -> dict[str, Any]:
    """Run both phases one after the other. Real time includes build, setup, evaluation and cleanup."""
    phases = {}
    for name, command in PHASES.items():
        started = clock()
        result = runner(command, cwd=ROOT, check=False)
        phases[name] = {"seconds": round(clock() - started, 2), "returncode": result.returncode}
    return {"label": label, "seconds": round(sum(phase["seconds"] for phase in phases.values()), 2),
            "phases": phases, **environment()}


def _checked(run: object) -> dict[str, Any]:
    if not isinstance(run, dict) or not isinstance(run.get("label"), str):
        raise ValueError("Messlauf ohne Bezeichnung")
    label, phases = run["label"], run.get("phases")
    if not isinstance(phases, dict) or set(phases) != set(PHASES):
        raise ValueError(f"{label}: Python- oder Browserphase fehlt")
    for name, phase in phases.items():
        if not isinstance(phase, dict):
            raise ValueError(f"{label}: {name} ohne Messwerte")
        seconds, code = phase.get("seconds"), phase.get("returncode")
        if isinstance(seconds, bool) or not isinstance(seconds, (int, float)) or seconds <= 0:
            raise ValueError(f"{label}: {name} ohne gültige Dauer")
        if isinstance(code, bool) or not isinstance(code, int):
            raise ValueError(f"{label}: {name} ohne Rückgabewert")
    total = sum(phase["seconds"] for phase in phases.values())
    if not isinstance(run.get("seconds"), (int, float)) or abs(run["seconds"] - total) > 0.05:
        raise ValueError(f"{label}: Summe widerspricht den Phasen")
    return run


def summarize(runs: Iterable[object]) -> dict[str, Any]:
    """A failed run is listed but never counts as evidence. The median needs complete runs."""
    checked = [_checked(run) for run in runs]
    labels = Counter(run["label"] for run in checked)
    if duplicates := sorted(label for label, count in labels.items() if count > 1):
        raise ValueError(f"Doppelte Messläufe: {', '.join(duplicates)}")
    complete = [run for run in checked if all(phase["returncode"] == 0 for phase in run["phases"].values())]
    if not complete:
        raise ValueError("Kein vollständiger Messlauf")
    sums = [run["seconds"] for run in complete]
    return {"complete": [run["label"] for run in complete],
            "failed": [run["label"] for run in checked if run not in complete],
            "median_seconds": round(statistics.median(sums), 2),
            "min_seconds": min(sums), "max_seconds": max(sums),
            "phase_medians": {name: round(statistics.median(run["phases"][name]["seconds"] for run in complete), 2)
                              for name in PHASES}}


def saving(before: dict[str, Any], after: dict[str, Any]) -> float:
    """100 x (1 - median after / median before), as the release report states it."""
    return round(100 * (1 - after["median_seconds"] / before["median_seconds"]), 1)


def inventory(nodeids: Iterable[str]) -> dict[str, Any]:
    """Count collected test IDs. Browser devices are counted as the parameter variants they are."""
    ids = [line.strip() for line in nodeids if "::" in line]
    if len(set(ids)) != len(ids):
        raise ValueError("Doppelte Testkennungen")
    areas: Counter[str] = Counter()
    devices: Counter[str] = Counter()
    for nodeid in ids:
        area = next((name for name, prefixes in AREAS.items() if nodeid.startswith(prefixes)), "other")
        areas[area] += 1
        if area == "browser" and (device := DEVICE.search(nodeid)):
            devices[device.group(1)] += 1
    return {"tests": len(ids), "areas": dict(sorted(areas.items())), "browser_devices": dict(sorted(devices.items()))}


def _load(path: str) -> list[object]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return data["runs"] if isinstance(data, dict) else data


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    tasks = parser.add_subparsers(dest="task", required=True)
    run = tasks.add_parser("run")
    run.add_argument("label")
    run.add_argument("--output", required=True)
    tasks.add_parser("summary").add_argument("file")
    compare = tasks.add_parser("compare")
    compare.add_argument("before")
    compare.add_argument("after")
    tasks.add_parser("inventory").add_argument("paths", nargs="+")
    args = parser.parse_args(argv)
    try:
        if args.task == "run":
            output = Path(args.output)
            runs = _load(args.output) if output.exists() else []
            result = measure(args.label)
            output.write_text(json.dumps([*runs, result], indent=2) + "\n", encoding="utf-8")
            print(json.dumps(result))
            return int(any(phase["returncode"] != 0 for phase in result["phases"].values()))
        if args.task == "summary":
            print(json.dumps(summarize(_load(args.file)), indent=2))
        elif args.task == "compare":
            before, after = summarize(_load(args.before)), summarize(_load(args.after))
            print(f"Median vorher {before['median_seconds']} s, nachher {after['median_seconds']} s, "
                  f"Einsparung {saving(before, after)} %")
        else:
            lines = [line for path in args.paths for line in Path(path).read_text(encoding="utf-8").splitlines()]
            print(json.dumps(inventory(lines), indent=2))
    except ValueError as error:
        print(f"Messung ungültig: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
