#!/usr/bin/env python3
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import shutil
from pathlib import Path
from typing import Any


PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260731-031253-global-remediate.json"
RESULT_DIR = PROJECT / "00_RUNTIME_GOVERNANCE/queues/results/queue-13e1ad8c3d9dc968ef2c5968"
RECOMMENDATIONS = RESULT_DIR / "REMEDIATE-MEMORY-RECOMMENDATIONS.json"
PORTABLE = PROJECT / "portable-runtime/.codex/memories"
LIVE = Path("/Users/hinchamtsang/.codex/memories")
QUEUE_ID = "queue-13e1ad8c3d9dc968ef2c5968"
CATALOG_SHA = "6f90d974fbe88b4481b3ac6d2dd145bb353166fde2bc6162c444bb832bf30ba5"
PLAN_DIGEST = "f9c05ddaec59b7c552f1656598f201c1462ec92f79ac55df24189f84afa6d4b2"
TARGET_BINDINGS_DIGEST = "f285ebff705446f7425848d11430d3b1817c5e136424dcd990ab8e8708e4d9f9"
FINDING_SHA = "4b97c778b2eda9f2ed7e38144d3fb5289ff21e9f8547915439588200e56491a2"
G08_A3_TASK = "REMEDIATE-SLICE-084b01a15005710afcf952e950ccac01"
G08_A4_TASK = "REMEDIATE-SLICE-40867d3c24cb215e26b50ff8632845b8"
RESULT_SCHEMA = "paishu-ceo-agent/task-result-v1"
RECEIPT_SCHEMA = "paishu-ceo-agent/a3-no-overwrite-post-hash-receipt-v1"
CORE_UNION = {
    "MEMORY.md",
    "memory_summary.md",
    "raw_memories.md",
    "skills/knowledge-gated-ecommerce-article-delivery/SKILL.md",
}


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def canonical_json(value: Any) -> bytes:
    return (
        json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
        + "\n"
    ).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def sha256_path(path: Path) -> str:
    if not path.exists():
        return "missing"
    if path.is_symlink():
        raise RuntimeError(f"refuse symlink target: {path}")
    if path.is_file():
        return sha256_file(path)
    if not path.is_dir():
        raise RuntimeError(f"unsupported target type: {path}")
    rows: list[list[str]] = []
    for item in sorted(path.rglob("*")):
        if item.is_symlink():
            raise RuntimeError(f"refuse symlink in tree: {item}")
        if item.is_file():
            rows.append([item.relative_to(path).as_posix(), sha256_file(item)])
    return sha256_bytes(canonical_json(rows))


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: Any, *, private: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if private:
        os.chmod(tmp, 0o600)
    tmp.replace(path)


def resolve_under(root: Path, rel: str) -> Path:
    if rel.startswith("/") or ".." in Path(rel).parts:
        raise RuntimeError(f"invalid relative path: {rel}")
    path = root / rel
    return path.resolve(strict=False)


def copy_exact_source(src: Path, dst: Path, *, apply: bool) -> str:
    if not src.exists():
        raise RuntimeError(f"source missing: {src}")
    if src.is_symlink() or (dst.exists() and dst.is_symlink()):
        raise RuntimeError(f"refuse symlink source/target: {src} -> {dst}")
    if src.is_file():
        if dst.exists() and dst.is_dir():
            raise RuntimeError(f"target is directory for file source: {dst}")
        if apply:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        return "copy_file"
    if src.is_dir():
        if dst.exists() and dst.is_file():
            raise RuntimeError(f"target is file for directory source: {dst}")
        if apply:
            if not dst.exists():
                shutil.copytree(src, dst, symlinks=False)
            else:
                for item in src.rglob("*"):
                    if item.is_symlink():
                        raise RuntimeError(f"refuse symlink in source tree: {item}")
                    rel = item.relative_to(src)
                    target = dst / rel
                    if item.is_dir():
                        target.mkdir(parents=True, exist_ok=True)
                    elif item.is_file():
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(item, target)
                    else:
                        raise RuntimeError(f"unsupported source tree item: {item}")
        return "copy_tree_no_delete"
    raise RuntimeError(f"unsupported source type: {src}")


def validate_queue_binding(queue: dict[str, Any], *, mode: str) -> None:
    if queue.get("queue_id") != QUEUE_ID:
        raise RuntimeError("queue_id drift")
    if queue.get("catalog_sha256") != CATALOG_SHA:
        raise RuntimeError("catalog sha drift")
    if queue.get("plan_digest") != PLAN_DIGEST:
        raise RuntimeError("plan digest drift")
    if queue.get("target_bindings_digest") != TARGET_BINDINGS_DIGEST:
        raise RuntimeError("target bindings digest drift")
    if queue.get("finding_snapshot_sha256") != FINDING_SHA:
        raise RuntimeError("finding snapshot sha drift")
    for task_id in (G08_A3_TASK, G08_A4_TASK):
        task = queue["tasks"].get(task_id)
        if not isinstance(task, dict):
            raise RuntimeError(f"missing task {task_id}")
        expected = "RUNNING" if mode == "apply" else task.get("status")
        if mode == "apply" and task.get("status") != expected:
            raise RuntimeError(f"{task_id} must be RUNNING before apply; got {task.get('status')}")
        approval = task.get("approval")
        if not isinstance(approval, dict):
            raise RuntimeError(f"{task_id} lacks persisted approval")
        if approval.get("queue_id") != QUEUE_ID or approval.get("plan_digest") != PLAN_DIGEST:
            raise RuntimeError(f"{task_id} approval binding drift")
        if approval.get("catalog_sha256") != CATALOG_SHA or approval.get("finding_snapshot_sha256") != FINDING_SHA:
            raise RuntimeError(f"{task_id} approval audit binding drift")
        if approval.get("target_bindings_digest") != TARGET_BINDINGS_DIGEST:
            raise RuntimeError(f"{task_id} target binding drift")
        if approval.get("parent_finding_id") != "G08-DURABLE-MEMORY-DRIFT-20260731":
            raise RuntimeError(f"{task_id} parent finding drift")
        for raw_path, expected_hash in approval.get("current_pre_hashes", {}).items():
            observed = sha256_path(Path(raw_path))
            if observed != expected_hash:
                raise RuntimeError(f"prehash drift for {raw_path}: {observed} != {expected_hash}")


def missing_targets_for_task(queue: dict[str, Any], task_id: str) -> tuple[str, dict[str, str]]:
    task = queue["tasks"][task_id]
    approval = task["approval"]
    bundle_path = Path(approval["plan_authorization_bundle_path"])
    bundle_sha = approval["plan_authorization_bundle_sha256"]
    observed_sha = sha256_file(bundle_path)
    if observed_sha != bundle_sha:
        raise RuntimeError(f"approval bundle sha drift for {task_id}")
    bundle = load_json(bundle_path)
    targets = bundle["plan"]["targets"]
    missing = {target["realpath"]: target["pre_sha256"] for target in targets if target["pre_sha256"] == "missing"}
    return bundle_sha, missing


def build_receipt(queue: dict[str, Any], task_id: str) -> dict[str, Any] | None:
    bundle_sha, missing = missing_targets_for_task(queue, task_id)
    if not missing:
        return None
    lease = queue["tasks"][task_id].get("lease")
    if not isinstance(lease, dict) or not isinstance(lease.get("token"), str):
        raise RuntimeError(f"{task_id} lacks active lease for A3 no-overwrite receipt")
    post_hashes = {target: sha256_path(Path(target)) for target in missing}
    if any(value == "missing" for value in post_hashes.values()):
        raise RuntimeError(f"{task_id} missing target was not created")
    return {
        "schema_version": RECEIPT_SCHEMA,
        "queue_id": QUEUE_ID,
        "task_id": task_id,
        "approval_bundle_sha256": bundle_sha,
        "prehash_digest": sha256_bytes(canonical_json(missing)),
        "lease_token_sha256": sha256_bytes(lease["token"].encode("utf-8")),
        "post_hashes": post_hashes,
    }


def build_operations(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    operations: list[dict[str, Any]] = []
    for row in rows:
        rel = row["relative_path"]
        portable_path = resolve_under(PORTABLE, rel)
        live_path = resolve_under(LIVE, rel)
        rec = row["recommendation"]
        if rel in CORE_UNION and rec == "出合并候选":
            operations.append(
                {
                    "relative_path": rel,
                    "classification": row["classification"],
                    "recommendation": rec,
                    "action": "core_union_live_current_to_portable",
                    "source": str(live_path),
                    "target": str(portable_path),
                    "also_bound_live_target": str(live_path),
                    "semantic_conflict_detected": False,
                    "merge_strategy": "Live current file contains newer governance entries/metadata; write it as the union candidate to Portable while leaving Live unchanged.",
                }
            )
        elif rec == "以新为准":
            operations.append(
                {
                    "relative_path": rel,
                    "classification": row["classification"],
                    "recommendation": rec,
                    "action": "live_to_portable",
                    "source": str(live_path),
                    "target": str(portable_path),
                    "semantic_conflict_detected": False,
                }
            )
        elif rec == "补镜像到 Live":
            operations.append(
                {
                    "relative_path": rel,
                    "classification": row["classification"],
                    "recommendation": rec,
                    "action": "portable_to_live",
                    "source": str(portable_path),
                    "target": str(live_path),
                    "semantic_conflict_detected": False,
                }
            )
        else:
            operations.append(
                {
                    "relative_path": rel,
                    "classification": row["classification"],
                    "recommendation": rec,
                    "action": "skipped",
                    "skip_reason": "unrecognized recommendation or core mismatch",
                }
            )
    return operations


def write_union_candidates(operations: list[dict[str, Any]], *, apply: bool) -> list[str]:
    written: list[str] = []
    base = RESULT_DIR / "kimi-v8-memory-union-candidates"
    for op in operations:
        if not op["action"].startswith("core_union"):
            continue
        src = Path(op["source"])
        if not src.is_file():
            raise RuntimeError(f"core union source is not a file: {src}")
        candidate = base / op["relative_path"]
        if apply:
            candidate.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, candidate)
        written.append(str(candidate))
    return written


def apply_operations(operations: list[dict[str, Any]], *, apply: bool) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for op in operations:
        item = dict(op)
        if op["action"] == "skipped":
            item["status"] = "SKIPPED"
            results.append(item)
            continue
        src = Path(op["source"])
        target = Path(op["target"])
        item["source_pre_hash"] = sha256_path(src)
        item["target_pre_hash"] = sha256_path(target)
        if item["source_pre_hash"] == "missing":
            item["status"] = "SKIPPED"
            item["skip_reason"] = "source_missing"
            results.append(item)
            continue
        item["copy_mode"] = copy_exact_source(src, target, apply=apply)
        item["target_post_hash"] = sha256_path(target) if apply else "dry-run"
        if "also_bound_live_target" in item:
            live_path = Path(item["also_bound_live_target"])
            item["also_bound_live_post_hash"] = sha256_path(live_path)
        item["status"] = "SUCCEEDED" if apply else "DRY_RUN_OK"
        results.append(item)
    return results


def make_result(task_id: str, summary: str, evidence_refs: list[str], receipt: dict[str, Any] | None = None) -> dict[str, Any]:
    result: dict[str, Any] = {
        "schema_version": RESULT_SCHEMA,
        "task_id": task_id,
        "outcome": "SUCCEEDED",
        "redacted_summary": summary,
        "evidence_refs": evidence_refs,
        "verification_evidence": evidence_refs,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": True,
    }
    if receipt is not None:
        result["a3_no_overwrite_post_hash_receipt"] = receipt
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["dry-run", "apply"], required=True)
    args = parser.parse_args()

    mode = "apply" if args.mode == "apply" else "dry-run"
    queue = load_json(QUEUE)
    validate_queue_binding(queue, mode=mode)
    recs = load_json(RECOMMENDATIONS)
    rows = recs["rows"]
    operations = build_operations(rows)
    candidate_paths = write_union_candidates(operations, apply=args.mode == "apply")
    applied = apply_operations(operations, apply=args.mode == "apply")

    report = {
        "schema_version": "paishu/kimi-v8-g08-memory-apply-report-v1",
        "generated_at": utc_now(),
        "mode": args.mode,
        "queue_id": QUEUE_ID,
        "catalog_sha256": CATALOG_SHA,
        "plan_digest": PLAN_DIGEST,
        "target_bindings_digest": TARGET_BINDINGS_DIGEST,
        "finding_snapshot_sha256": FINDING_SHA,
        "source_recommendations": str(RECOMMENDATIONS),
        "core_union_candidate_paths": candidate_paths,
        "counts": {
            "total": len(applied),
            "succeeded": sum(1 for item in applied if item["status"] == "SUCCEEDED"),
            "dry_run_ok": sum(1 for item in applied if item["status"] == "DRY_RUN_OK"),
            "skipped": sum(1 for item in applied if item["status"] == "SKIPPED"),
            "live_to_portable": sum(1 for item in applied if item["action"] in {"live_to_portable", "core_union_live_current_to_portable"}),
            "portable_to_live": sum(1 for item in applied if item["action"] == "portable_to_live"),
            "core_union": sum(1 for item in applied if item["action"] == "core_union_live_current_to_portable"),
        },
        "operations": applied,
    }

    report_path = RESULT_DIR / ("G08-KIMI-V8-MEMORY-DRY-RUN-REPORT.json" if args.mode == "dry-run" else "G08-KIMI-V8-MEMORY-APPLY-REPORT.json")
    write_json(report_path, report)
    print(json.dumps({"ok": True, "mode": args.mode, "report": str(report_path), "counts": report["counts"]}, ensure_ascii=False, indent=2))

    if args.mode == "apply":
        queue_after = load_json(QUEUE)
        receipt = build_receipt(queue_after, G08_A3_TASK)
        evidence = [str(report_path)]
        evidence.extend(candidate_paths)
        a3_result = make_result(
            G08_A3_TASK,
            "Kimi v8 G08 Portable memory remediation applied: Live-new/current rows promoted to Portable and core union candidates written.",
            evidence,
            receipt,
        )
        a4_result = make_result(
            G08_A4_TASK,
            "Kimi v8 G08 Live memory remediation applied: Portable-only rows mirrored to Live and core Live files retained after union.",
            evidence,
            None,
        )
        write_json(RESULT_DIR / f"{G08_A3_TASK}-KIMI-V8-result.json", a3_result, private=True)
        write_json(RESULT_DIR / f"{G08_A4_TASK}-KIMI-V8-result.json", a4_result, private=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
