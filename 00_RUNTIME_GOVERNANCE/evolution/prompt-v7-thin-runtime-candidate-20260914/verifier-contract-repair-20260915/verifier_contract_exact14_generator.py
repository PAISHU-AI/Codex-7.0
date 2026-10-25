#!/usr/bin/env python3
"""Deterministic exact14 adapter for the V7 verifier-contract repair."""

from __future__ import annotations

import importlib.util
from datetime import datetime as RealDateTime
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[4]
OUT = PROJECT / "00_RUNTIME_GOVERNANCE"
CANONICAL = PROJECT / "scripts/generate_runtime_governance_manifests.py"
FROZEN_GENERATED_AT = RealDateTime.fromisoformat("2026-09-15T08:45:00")


class FrozenDateTime:
    @classmethod
    def now(cls) -> RealDateTime:
        return FROZEN_GENERATED_AT


def main() -> None:
    spec = importlib.util.spec_from_file_location(
        "verifier_contract_manifest_generator", CANONICAL
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("canonical manifest generator unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.OUT = OUT
    module.datetime = FrozenDateTime
    module.main()


if __name__ == "__main__":
    main()
