#!/usr/bin/env python3
"""Rebuild only Cangjie candidate-delivery and complete evidence nodes."""

from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import sys


PILOT = Path(__file__).resolve().parents[1]
PROJECT = PILOT.parents[4]
RUN = PILOT / "run"
CANDIDATE_SCRIPT = PILOT.parent / "candidate" / "37-skill-distillation-pro" / "scripts" / "pipeline_state.py"
NORMALIZED_HASH_SCRIPT = PROJECT / "scripts" / "build_pai_zong_nb_live_sync_plan.py"
CQO_REVIEW = PILOT.parent / "independent-review" / "CQO-PROMOTION-REVIEW.md"

EXPECTED_PREHASHES = {
    RUN / ".state-receipts" / "000007-test.json": "6f5c6e8e92d1890379c2585a4fc30b28cfc045e2e6e9fa257f6e4c3a52c6697f",
    RUN / ".state-receipts" / "000008-candidate-delivery.json": "af1153a69aafe812443ec2d4bf99c0021c8e0438bdc3b81ae7465d75a4984e2b",
    RUN / ".state-receipts" / "000009-complete.json": "b5f2790a2ad068fdd3838b96c2b6429b7b0ad1d5656c68e79eb628924f4865b6",
    RUN / "PIPELINE_STATE.json": "668b1a8b53862dec5f7bef214e8bb926bc374402e9796f207fb077ea3dfecf21",
    RUN / "pack-manifest.json": "3b4085804e9f5c7c60087d8446aace255d34eee2d98a42da6ca5097f64aa3d3e",
    RUN / "CQO_REVIEW_BINDING.json": "2826944a475f09cd1280bf7380275cd64b3a563f5e7f6de6630060e135a6a87f",
    CQO_REVIEW: "1572b9eb9f6bb65e78d467c8a7ff5224a7041cd25f7753ac2d26c94413de58ca",
}


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load module: {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


STATE = load_module("cangjie_pipeline_state", CANDIDATE_SCRIPT)
TREE = load_module("paishu_normalized_tree", NORMALIZED_HASH_SCRIPT)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require_prehashes() -> None:
    for path, expected in EXPECTED_PREHASHES.items():
        actual = sha256_file(path)
        if actual != expected:
            raise RuntimeError(f"prehash drift: {path}: expected={expected} actual={actual}")


def verify_frozen_prefix() -> dict[str, object]:
    previous_hash = None
    last_snapshot = None
    for sequence in range(8):
        matches = sorted((RUN / ".state-receipts").glob(f"{sequence:06d}-*.json"))
        if len(matches) != 1:
            raise RuntimeError(f"frozen prefix receipt count mismatch at {sequence}")
        receipt = json.loads(matches[0].read_text(encoding="utf-8"))
        snapshot = receipt["next_state_snapshot"]
        snapshot_hash = STATE.sha256_bytes(STATE.canonical_bytes(snapshot))
        if receipt["sequence"] != sequence or receipt["previous_state_sha256"] != previous_hash:
            raise RuntimeError(f"frozen prefix chain mismatch at {sequence}")
        if receipt["next_state_sha256"] != snapshot_hash:
            raise RuntimeError(f"frozen prefix snapshot mismatch at {sequence}")
        previous_hash = snapshot_hash
        last_snapshot = snapshot
    if previous_hash != "65e7f13abc6ca648575f16f51e00fcb524d368bde3b565259ae05d63af89ef96":
        raise RuntimeError("test-stage anchor hash mismatch")
    if not isinstance(last_snapshot, dict) or last_snapshot.get("current_stage") != "test":
        raise RuntimeError("test-stage anchor unavailable")
    return last_snapshot


def verify_normalized_trees() -> dict[str, str]:
    expected = {
        "whole-source-method-map": "sha256:ca636d91c822648845474ae1c1469527205d0b6c3d08cc487de633e725d3b9c0",
        "triple-verified-method-unit": "sha256:473e99ddf823faabd892165d36b38211ddfe3e3d57586300a684c9c1931c3a37",
        "trigger-bound-skill-construction": "sha256:88c520d69cb2c1ccebb5b14644a23dfb63a1bc6708f915078fafd1d7690cfb01",
    }
    actual = {name: TREE.normalized_tree_hash(RUN / "skills" / name) for name in expected}
    if actual != expected:
        raise RuntimeError(f"normalized tree mismatch: {actual}")
    manifest = json.loads((RUN / "pack-manifest.json").read_text(encoding="utf-8"))
    manifest_hashes = {item["name"]: item["normalized_tree_sha256"] for item in manifest["skills"]}
    if manifest_hashes != expected:
        raise RuntimeError("pack manifest normalized-tree binding mismatch")
    return expected


def record(path: str, stage: str) -> dict[str, str]:
    return {"path": path, "stage": stage, "sha256": sha256_file(RUN / path)}


def rebuild(base: dict[str, object]) -> tuple[dict[str, object], dict[str, object]]:
    old_delivery = json.loads((RUN / ".state-receipts" / "000008-candidate-delivery.json").read_text(encoding="utf-8"))
    old_complete = json.loads((RUN / ".state-receipts" / "000009-complete.json").read_text(encoding="utf-8"))
    artifacts = {item["path"]: item for item in base["completed_artifacts"]}
    for item in (
        record("DIGEST.md", "candidate-delivery"),
        record("pack-manifest.json", "candidate-delivery"),
        record("CQO_REVIEW_BINDING.json", "candidate-delivery"),
    ):
        artifacts[item["path"]] = item

    delivery = dict(base)
    delivery.update({
        "current_stage": "candidate-delivery",
        "stage_status": "complete",
        "completed_artifacts": [artifacts[key] for key in sorted(artifacts)],
        "pending_decisions": [],
        "next_action": "finalize CQO-bound normalized-tree evidence chain",
        "transition_seq": 8,
        "latest_receipt_id": "000008-candidate-delivery",
        "updated_at": old_delivery["next_state_snapshot"]["updated_at"],
    })
    STATE.validate_state_shape(delivery)

    complete = dict(delivery)
    complete.update({
        "current_stage": "complete",
        "stage_status": "complete",
        "next_action": "parent mechanism promotion evidence ready; full-book or noisy-transcript first-real-run remains manual_check",
        "transition_seq": 9,
        "latest_receipt_id": "000009-complete",
        "updated_at": old_complete["next_state_snapshot"]["updated_at"],
    })
    STATE.validate_state_shape(complete)
    return delivery, complete


def main() -> int:
    require_prehashes()
    base = verify_frozen_prefix()
    trees = verify_normalized_trees()
    delivery, complete = rebuild(base)
    receipt8 = STATE.build_receipt(base, delivery)
    receipt9 = STATE.build_receipt(delivery, complete)
    STATE.atomic_write_json(RUN / ".state-receipts" / "000008-candidate-delivery.json", receipt8)
    STATE.atomic_write_json(RUN / ".state-receipts" / "000009-complete.json", receipt9)
    STATE.atomic_write_json(RUN / "PIPELINE_STATE.json", complete)
    verified = STATE.verify(RUN / "PIPELINE_STATE.json")
    print(json.dumps({
        "status": "rebuilt",
        "frozen_prefix_receipts": 8,
        "rebuilt_receipts": [receipt8["receipt_id"], receipt9["receipt_id"]],
        "normalized_trees": trees,
        "pack_manifest_sha256": sha256_file(RUN / "pack-manifest.json"),
        "cqo_binding_sha256": sha256_file(RUN / "CQO_REVIEW_BINDING.json"),
        "receipt8_sha256": sha256_file(RUN / ".state-receipts" / "000008-candidate-delivery.json"),
        "receipt9_sha256": sha256_file(RUN / ".state-receipts" / "000009-complete.json"),
        "final_state": verified,
    }, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
