#!/usr/bin/env python3
"""Legacy Live-only wrapper for paishu-ceo-agent/task_queue.py.

The canonical queue engine lives at scripts/task_queue.py. This root-level file
exists only for old command paths that have not yet switched to the canonical
location.
"""

from __future__ import annotations

import runpy
from pathlib import Path


CANONICAL = Path(__file__).resolve().parent / "scripts" / "task_queue.py"


if __name__ == "__main__":
    runpy.run_path(str(CANONICAL), run_name="__main__")
