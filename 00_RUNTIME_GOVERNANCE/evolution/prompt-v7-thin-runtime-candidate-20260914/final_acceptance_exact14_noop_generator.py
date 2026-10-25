#!/usr/bin/env python3
"""Reproduce the already-current exact14 payload for no-mutation acceptance."""

from __future__ import annotations

import importlib.util
from datetime import datetime as real_datetime
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[3]
SOURCE = PROJECT / "scripts/generate_runtime_governance_manifests.py"
FIXED_GENERATED_AT = "2026-09-15T04:04:00"
OUT: Path | None = None


class FixedDateTime:
    @classmethod
    def now(cls, tz=None):
        value = real_datetime.fromisoformat(FIXED_GENERATED_AT)
        return value if tz is None else value.replace(tzinfo=tz)


def main() -> None:
    if OUT is None:
        raise RuntimeError("exact14 output root was not provided")
    spec = importlib.util.spec_from_file_location("final_acceptance_manifest_source", SOURCE)
    if spec is None or spec.loader is None:
        raise RuntimeError("canonical manifest generator is unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.OUT = OUT
    module.datetime = FixedDateTime
    module.main()


if __name__ == "__main__":
    raise SystemExit("This generator is callable only through the exact14 transaction wrapper.")
