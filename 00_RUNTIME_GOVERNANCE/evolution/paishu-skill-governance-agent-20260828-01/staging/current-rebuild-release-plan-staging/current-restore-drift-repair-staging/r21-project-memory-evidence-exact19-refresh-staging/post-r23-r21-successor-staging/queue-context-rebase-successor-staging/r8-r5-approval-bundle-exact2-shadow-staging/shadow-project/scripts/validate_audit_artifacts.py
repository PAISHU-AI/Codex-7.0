#!/usr/bin/env python3
"""Project entrypoint for the canonical PAISHU CEO audit artifact gate.

The implementation lives with the personal custom Agent so Portable, Live, and
project release checks execute one byte-identical authority instead of parallel
validators with different acceptance rules.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType


PROJECT = Path(__file__).resolve().parents[1]
CANONICAL = (
    PROJECT
    / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_audit_artifacts.py"
)


def _load_canonical() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        "paishu_ceo_canonical_validate_audit_artifacts", CANONICAL
    )
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load canonical audit validator: {CANONICAL}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_IMPLEMENTATION = _load_canonical()
for _name in dir(_IMPLEMENTATION):
    if not _name.startswith("__"):
        globals()[_name] = getattr(_IMPLEMENTATION, _name)


if __name__ == "__main__":
    raise SystemExit(_IMPLEMENTATION.main())
