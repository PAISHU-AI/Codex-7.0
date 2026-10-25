#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

# The personal pack keeps the complete owner-local portable runtime, while the
# builder still excludes platform-managed `.system` and credential-bearing data.
python3 scripts/build_asset_pack.py --profile personal "$@"
