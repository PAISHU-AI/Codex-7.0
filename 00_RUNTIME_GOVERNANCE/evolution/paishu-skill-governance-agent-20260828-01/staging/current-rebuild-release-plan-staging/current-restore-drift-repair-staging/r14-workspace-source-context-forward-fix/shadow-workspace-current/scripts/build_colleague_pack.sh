#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

# The colleague pack is a sanitized derivative. The builder always stages a
# fresh copy and never edits the canonical portable runtime or live runtime.
python3 scripts/build_asset_pack.py --profile colleague "$@"
