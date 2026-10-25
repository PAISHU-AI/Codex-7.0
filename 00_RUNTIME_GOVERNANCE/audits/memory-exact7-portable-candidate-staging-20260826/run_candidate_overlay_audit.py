#!/usr/bin/env python3
"""Run the canonical Portable runtime audit against an in-memory/temp exact7 overlay."""

from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import os
import shutil
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
PORTABLE = PROJECT / "portable-runtime/.codex/memories"
CANDIDATES = ROOT / "candidate-memory"
AUDITOR = PROJECT / "scripts/audit_portable_runtime.py"
RECEIPT = ROOT / "EXACT7-CANDIDATE-OVERLAY-AUDIT-RECEIPT.json"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_private(path: Path, payload: bytes) -> None:
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "wb") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())


def main() -> None:
    manifest = json.loads((ROOT / "EXACT7-CANDIDATE-MANIFEST.json").read_text())
    with tempfile.TemporaryDirectory(prefix="paishu-exact7-overlay.") as temp:
        overlay = Path(temp) / "memories"
        shutil.copytree(PORTABLE, overlay, symlinks=True)
        for row in manifest["targets"]:
            shutil.copy2(Path(row["candidate_path"]), overlay / row["relative_path"])
        spec = importlib.util.spec_from_file_location("audit_portable_runtime_overlay", AUDITOR)
        module = importlib.util.module_from_spec(spec)
        assert spec and spec.loader
        spec.loader.exec_module(module)
        module.PORTABLE_CODEX_MEMORIES = overlay
        output = io.StringIO()
        rc = 0
        try:
            with contextlib.redirect_stdout(output):
                module.main()
        except SystemExit as exc:
            rc = int(exc.code or 0)
        raw = output.getvalue().encode()
        result = json.loads(output.getvalue())
        memory_diffs = result.get("diffs", {}).get("codex_memories", [])
        receipt = {
            "schema_version": "paishu-memory/exact7-candidate-overlay-audit-receipt-v1",
            "mutation_authority": False,
            "raw_output_emitted": False,
            "auditor_path": str(AUDITOR),
            "auditor_sha256": sha(AUDITOR.read_bytes()),
            "return_code": rc,
            "stdout_sha256": sha(raw),
            "stdout_bytes": len(raw),
            "portable_overlay_memory_count": result.get("portable_counts", {}).get("memory_files"),
            "live_memory_count": result.get("live_counts", {}).get("memory_files"),
            "memory_difference_count_visible": len(memory_diffs),
            "expected_memory_difference_count": 7,
            "memory_difference_gate": len(memory_diffs) == 7,
            "non_memory_runtime_validation_observed": {
                "routing_ok": result.get("routing", {}).get("ok"),
                "custom_agents_ok": result.get("custom_agent_validation", {}).get("ok"),
                "agent_skills_ok": result.get("agent_skill_validation", {}).get("ok"),
            },
        }
        if receipt["portable_overlay_memory_count"] != 324 or receipt["live_memory_count"] != 324 or not receipt["memory_difference_gate"]:
            raise SystemExit("canonical overlay audit did not preserve expected exact7 boundary")
        write_private(RECEIPT, json.dumps(receipt, indent=2, sort_keys=True).encode() + b"\n")
        print(json.dumps({"ok": True, "overlay_memory_count": 324, "live_memory_count": 324, "expected_differences": 7, "auditor_return_code": rc}, sort_keys=True))


if __name__ == "__main__":
    main()
