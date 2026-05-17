"""Pytest configuration to ensure the qsafenet package is importable from the
repository root without requiring an editable install."""
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
