"""Run with python -m tests.scenarios.upgrade_11 from the repository root."""
import tempfile
from pathlib import Path

from tests.scenarios.upgrade_10 import matrix

# Last actual source snapshot of each series. 10.8 and 10.9 share a single commit.
REVISIONS = ("7d5c3b84", "0487ca4d", "80ebc6f2", "7d673433", "feae93d1", "4f3a8d46",
             "58f4bc8f", "3f5183e3", "984ba807", "c883c90c", "6fea0e9c", "4d7b81e7")

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        matrix(Path(work), REVISIONS, (0, 1, -1))
