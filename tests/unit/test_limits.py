"""All application, auth and devtool functions stay within both limits, without exceptions."""
from __future__ import annotations

import ast
from pathlib import Path

import mailhelp

PACKAGE = Path(mailhelp.__file__).parent
ROOT = Path(__file__).resolve().parents[2]
PACKAGES = (
    ("", PACKAGE),
    ("inboxstride_auth/", ROOT / "src" / "inboxstride_auth"),
    ("devtools/", ROOT / "devtools"),
)
MAX_LINES = 80
MAX_PARAMETERS = 10


def _functions() -> list[tuple[str, str, int, int]]:
    found = []
    for prefix, directory in PACKAGES:
        for path in sorted(directory.rglob("*.py")):
            where = f"{prefix}{path.relative_to(directory).as_posix()}"
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    arguments = node.args
                    parameters = len(arguments.posonlyargs) + len(arguments.args) + len(arguments.kwonlyargs)
                    found.append((where, node.name, int(node.end_lineno or 0) - node.lineno + 1, parameters))
    return found


def test_no_function_is_longer_than_80_lines():
    assert [(where, name, lines) for where, name, lines, _ in _functions() if lines > MAX_LINES] == []


def test_no_function_has_more_than_ten_parameters():
    assert [(where, name, count) for where, name, _, count in _functions() if count > MAX_PARAMETERS] == []
