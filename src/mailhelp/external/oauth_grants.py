"""Generation-specific private grants; preparing a sign-in never overwrites a live grant."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from ..persistence.storage import atomic_replace


def grant_path(directory: Path, identity: str) -> Path:
    if not re.fullmatch(r"[a-f0-9]{32,64}", identity):
        raise ValueError("Ungültige Zugangsgeneration")
    return directory / ".oauth-grants" / (identity + ".json")


def save_grant(directory: Path, identity: str, grant: dict[str, Any]) -> None:
    path = grant_path(directory, identity)
    content = json.dumps(grant, indent=2) + "\n"
    if path.exists():
        if json.loads(path.read_text(encoding="utf-8")) != grant:
            raise ValueError("Zugangsgeneration bereits vorbereitet")
        return
    atomic_replace(path, content)
    path.chmod(0o600)


def load_grant(directory: Path, identity: str) -> dict[str, Any]:
    path = grant_path(directory, identity)
    if path.stat().st_size > 32768:
        raise ValueError("Ungültiger Zugangsspeicher")
    result = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(result, dict):
        raise ValueError("Ungültiger Zugangsspeicher")
    return result
