#!/usr/bin/env python3
"""Validate the unique Current/Mac/Win single-version delivery surfaces."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True

from current_package_contract import (
    DELIVERY_SURFACE_EXPECTED_FILES,
    DELIVERY_SURFACE_RETENTION_POLICY,
    validate_delivery_package_brand_residue,
    validate_delivery_surfaces,
)


PROJECT = Path(__file__).resolve().parents[1]


def main() -> int:
    errors = validate_delivery_surfaces(PROJECT)
    errors.extend(validate_delivery_package_brand_residue(PROJECT))
    payload = {
        "ok": not errors,
        "retention_policy": DELIVERY_SURFACE_RETENTION_POLICY,
        "surfaces": {
            relative.as_posix(): list(files)
            for relative, files in DELIVERY_SURFACE_EXPECTED_FILES.items()
        },
        "errors": errors,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
