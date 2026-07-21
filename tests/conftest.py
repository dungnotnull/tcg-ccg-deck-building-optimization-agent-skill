"""Pytest configuration + standalone runner shim.

These tests are written so they work both under ``pytest`` and as plain
``python tests/test_<x>.py`` invocations. The :func:`run` helper prints a
human-readable OK/FAIL and returns the exit code so the repo can be validated
without a test runner installed.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def run(name: str, fn) -> None:
    """Execute a single test function and report pass/fail."""
    try:
        fn()
        print(f"[OK] {name}")
    except Exception as ex:  # noqa: BLE001
        print(f"[FAIL] {name}: {ex}")
        raise