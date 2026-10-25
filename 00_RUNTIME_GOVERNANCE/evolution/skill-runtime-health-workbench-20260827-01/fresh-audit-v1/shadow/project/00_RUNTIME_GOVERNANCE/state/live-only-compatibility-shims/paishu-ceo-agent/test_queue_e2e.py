#!/usr/bin/env python3
"""Legacy Live-only wrapper for paishu-ceo-agent/test_queue_e2e.py."""

from __future__ import annotations

import runpy
from pathlib import Path


CANONICAL = Path(__file__).resolve().parent / "tests" / "test_queue_e2e.py"


if __name__ == "__main__":
    runpy.run_path(str(CANONICAL), run_name="__main__")
