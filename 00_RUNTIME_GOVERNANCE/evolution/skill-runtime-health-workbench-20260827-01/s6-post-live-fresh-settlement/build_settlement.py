#!/usr/bin/env python3
"""Build the canonical post-Live fresh-memory settlement."""

import hashlib
import json
import os
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PRE = ROOT / "PRE-FRESH-SNAPSHOT.json"
POST1 = ROOT / "POST-FRESH-SNAPSHOT-RUN1.json"
POST2 = ROOT / "POST-FRESH-SNAPSHOT-RUN2.json"
PROBE = ROOT / "FRESH-SESSION-PROBE-RESULT.json"
OUTPUT = ROOT / "POST-FRESH-SETTLEMENT.json"
EXPECTED = {
    PRE: "88488f2e4383ee5c62483884790b33b60701fdd837e03955c7665583b567d95d",
    POST1: "4441fd456f869332dd4f52b2372901a0b8de3788da4e147de7cdbf5ccc754576",
    POST2: "4441fd456f869332dd4f52b2372901a0b8de3788da4e147de7cdbf5ccc754576",
    PROBE: "fca2705d34e58d57b256a811556e45a64f68900747ad94130cc78411cb10a90c",
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    for path, expected in EXPECTED.items():
        if sha(path) != expected:
            raise RuntimeError("settlement_input_drift")
    pre = json.loads(PRE.read_text(encoding="utf-8"))
    post1 = json.loads(POST1.read_text(encoding="utf-8"))
    post2 = json.loads(POST2.read_text(encoding="utf-8"))
    probe = json.loads(PROBE.read_text(encoding="utf-8"))
    if post1 != post2:
        raise RuntimeError("post_snapshots_not_equal")
    if probe.get("overall_status") != "pass" or not probe.get("catalog_exact_name_present"):
        raise RuntimeError("fresh_probe_not_green")
    if pre["memory"] != post1["memory"] or pre["memory"]["difference_count"] != 0:
        raise RuntimeError("memory_side_effect_or_drift")
    if not pre["exact10_parity"] or not post1["exact10_parity"]:
        raise RuntimeError("exact10_parity_failed")
    payload = {
        "schema_version": "paishu-ceo-agent/fresh-memory-settlement-v2",
        "before": pre["memory"],
        "after": post1["memory"],
        "agent_runtime_mutation": False,
        "host_side_effect_observed": False,
        "durable_memory_union_authorized": False,
        "settlement_status": "parity",
        "successor_required": False,
        "audit_evidence_refs": [
            "sha256:" + EXPECTED[PRE],
            "sha256:" + EXPECTED[POST1],
            "sha256:" + EXPECTED[POST2],
            "sha256:" + EXPECTED[PROBE],
        ],
    }
    if OUTPUT.exists() or OUTPUT.is_symlink():
        raise RuntimeError("settlement_output_exists")
    descriptor = os.open(OUTPUT, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600)
    try:
        data = json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8") + b"\n"
        os.write(descriptor, data)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    print(json.dumps({
        "settlement_status": payload["settlement_status"],
        "successor_required": payload["successor_required"],
        "difference_count": payload["after"]["difference_count"],
        "agent_runtime_mutation": payload["agent_runtime_mutation"],
        "host_side_effect_observed": payload["host_side_effect_observed"],
        "sha256": "sha256:" + sha(OUTPUT),
    }, sort_keys=True))


if __name__ == "__main__":
    main()
