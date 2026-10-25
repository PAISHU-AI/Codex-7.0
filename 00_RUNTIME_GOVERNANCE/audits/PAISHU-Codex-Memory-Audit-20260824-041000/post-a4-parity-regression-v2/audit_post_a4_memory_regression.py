#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any

PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
PORTABLE = PROJECT / "portable-runtime/.codex/memories"
LIVE = Path("/Users/hinchamtsang/.codex/memories")
BASE = PROJECT / "00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Memory-Audit-20260824-041000"
V3 = BASE / "preservation-review-v3"
OUT = BASE / "post-a4-parity-regression-v2"
PROPOSAL = V3 / "FINAL-MEMORY-RESOLUTION-PROPOSAL-V3.1.json"
A3_RECEIPT = V3 / "MEMORY-A3-PORTABLE-RECEIPT.json"
A4_PROPOSAL = V3 / "MEMORY-A4-LIVE-APPLY-PROPOSAL.json"
A4_RECEIPT = V3 / "MEMORY-A4-LIVE-RECEIPT.json"
BLOCKER = PROJECT / "00_RUNTIME_GOVERNANCE/audits/current-release-canonical-init-wrapper-v2/POST-INDEX-RUNTIME-MEMORY-DRIFT-BLOCKER.json"
QUEUE = PROJECT / "00_RUNTIME_GOVERNANCE/queues/queue-20260824-current-release-final-closure.json"

EXPECTED = {
    "blocker": "9e83ae7029dc54ee8f130b9e7cb7470250e53cd6e88debe25cba201e70abd012",
    "queue": "c6c69f1f5ac2431ef1adb3cd6744588b7572debea69accf43202bd2bf82a5052",
    "a3_receipt": "ec7408313940a0cd69562f1d829909bc8447a6bab7a3beb670975bb3aed6169d",
    "a4_receipt": "ffd101754f708f8da8b4bcc9da749ce5a1bd302563488bfce6dd132cf67b5963",
    "prior_common_digest": "sha256:55485580acb100993791c5bef0434c6e25d9deab4ebffb79f3a676bc3c627b09",
    "current_diff_set": "31fbe273c977ba60c24ea5957e0d73fbf7a1396792af67c2fd44e5921e0203b5",
}

def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def canonical(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()

def write_json(path: Path, value: Any, mode: int = 0o600) -> str:
    path.write_bytes(canonical(value))
    os.chmod(path, mode)
    return sha(path)

def inventory(root: Path) -> dict[str, dict[str, Any]]:
    rows: dict[str, dict[str, Any]] = {}
    for directory, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d != ".git")
        for name in sorted(files):
            path = Path(directory) / name
            rel = path.relative_to(root).as_posix()
            st = path.lstat()
            if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
                rows[rel] = {"path": rel, "sha256": None, "mode": f"{stat.S_IMODE(st.st_mode):04o}", "size": st.st_size, "symlink": stat.S_ISLNK(st.st_mode), "regular": False}
            else:
                rows[rel] = {"path": rel, "sha256": sha(path), "mode": f"{stat.S_IMODE(st.st_mode):04o}", "size": st.st_size, "symlink": False, "regular": True}
    return rows

def inventory_digest(rows: dict[str, dict[str, Any]]) -> str:
    normalized = [{k: row[k] for k in ("path", "sha256", "mode", "size", "symlink", "regular")} for row in rows.values()]
    normalized.sort(key=lambda row: row["path"])
    return "sha256:" + hashlib.sha256(canonical(normalized)).hexdigest()

def receipt_style_inventory_digest(rows: dict[str, dict[str, Any]]) -> str:
    normalized = []
    for rel, row in rows.items():
        normalized.append({
            "path_sha256": "sha256:" + hashlib.sha256(rel.encode()).hexdigest(),
            "content_sha256": "sha256:" + str(row["sha256"]),
            "mode": int(row["mode"], 8),
            "size": row["size"],
        })
    normalized.sort(key=lambda item: item["path_sha256"])
    return "sha256:" + hashlib.sha256(canonical(normalized)).hexdigest()

def canonical_diff_records(portable: dict[str, dict[str, Any]], live: dict[str, dict[str, Any]], typed_by_path: dict[str, dict[str, Any]]) -> tuple[list[dict[str, Any]], str]:
    command = ["diff", "-qr"]
    for pattern in (".git", ".system", ".DS_Store", "__pycache__", ".pytest_cache", "*.pyc", "*.pyo", "skill-inventory-snapshot.json"):
        command.extend(["-x", pattern])
    command.extend([str(LIVE), str(PORTABLE)])
    result = subprocess.run(command, text=True, capture_output=True, check=False)
    lines = [line for line in result.stdout.splitlines() if line.strip()]
    lines.extend(line for line in result.stderr.splitlines() if line.strip())
    lines = lines[:50]
    digest = hashlib.sha256(canonical(sorted(lines))).hexdigest()
    records = []
    for line in lines:
        rel = None
        form = None
        match = re.fullmatch(r"Files (.+) and (.+) differ", line)
        if match:
            candidates = [Path(match.group(1)), Path(match.group(2))]
            for candidate in candidates:
                try:
                    rel = candidate.relative_to(LIVE).as_posix()
                    break
                except ValueError:
                    try:
                        rel = candidate.relative_to(PORTABLE).as_posix()
                        break
                    except ValueError:
                        pass
            form = "same_path_difference"
        else:
            match = re.fullmatch(r"Only in (.+): (.+)", line)
            if match:
                directory, name = Path(match.group(1)), match.group(2)
                candidate = directory / name
                try:
                    rel = candidate.relative_to(LIVE).as_posix()
                    form = "live_only"
                except ValueError:
                    try:
                        rel = candidate.relative_to(PORTABLE).as_posix()
                        form = "portable_only"
                    except ValueError:
                        pass
        if rel is None:
            raise SystemExit("unparsed_canonical_diff_line")
        typed = typed_by_path.get(rel)
        records.append({
            "path": rel,
            "diff_form": form,
            "classification": typed["classification"] if typed else ("aggregate_or_unresolved_" + str(form)),
            "portable": portable.get(rel),
            "live": live.get(rel),
            "a3_target": bool(typed and typed["a3_target"]),
            "a4_target": bool(typed and typed["a4_target"]),
            "a3_receipt_sha256": typed["a3_receipt_sha256"] if typed else None,
            "a4_receipt_sha256": typed["a4_receipt_sha256"] if typed else None,
            "raw_diff_line_included": False,
        })
    return records, digest

def main() -> int:
    OUT.mkdir(mode=0o700, parents=False, exist_ok=True)
    os.chmod(OUT, 0o700)
    for path, expected in ((BLOCKER, EXPECTED["blocker"]), (QUEUE, EXPECTED["queue"]), (A3_RECEIPT, EXPECTED["a3_receipt"]), (A4_RECEIPT, EXPECTED["a4_receipt"])):
        if path.is_symlink() or not path.is_file() or sha(path) != expected:
            raise SystemExit("binding_drift:" + path.name)
    queue = json.loads(QUEUE.read_text(encoding="utf-8"))
    if queue.get("revision") != 140 or queue.get("current_stage") != "VERIFY" or queue.get("state") != "RUNNING" or queue.get("lease") is not None:
        raise SystemExit("queue_state_drift")
    proposal = json.loads(PROPOSAL.read_text(encoding="utf-8"))
    a3_receipt = json.loads(A3_RECEIPT.read_text(encoding="utf-8"))
    a4_proposal = json.loads(A4_PROPOSAL.read_text(encoding="utf-8"))
    a4_receipt = json.loads(A4_RECEIPT.read_text(encoding="utf-8"))
    a3_rows = proposal["targets"]["A3"]
    a4_rows = a4_proposal["target_bindings"]
    if len(a3_rows) != 7 or len(a4_rows) != 67 or a3_receipt.get("target_count") != 7 or a4_receipt.get("target_count") != 67:
        raise SystemExit("receipt_scope_drift")

    portable = inventory(PORTABLE)
    live = inventory(LIVE)
    portable_receipt_digest = receipt_style_inventory_digest(portable)
    live_receipt_digest = receipt_style_inventory_digest(live)
    all_paths = sorted(set(portable) | set(live))
    a4_by_rel = {Path(row["target"]).relative_to(LIVE).as_posix(): row for row in a4_rows}
    a3_by_rel = {Path(row["target"]).relative_to(PORTABLE).as_posix(): row for row in a3_rows}
    differences = []
    for rel in all_paths:
        p, l = portable.get(rel), live.get(rel)
        if p == l:
            continue
        binding = a4_by_rel.get(rel)
        if p is None:
            kind = "new_live_after_a4"
        elif l is None:
            kind = "a4_target_missing" if binding else (
                "preexisting_unbound_live_missing_host_side_effect"
                if portable_receipt_digest == EXPECTED["prior_common_digest"]
                else "new_portable_after_a4"
            )
        elif p["sha256"] != l["sha256"]:
            kind = "a4_target_byte_drift" if binding else "same_path_conflict_after_a4"
        elif p["mode"] != l["mode"]:
            kind = "a4_target_mode_drift" if binding else "same_path_mode_conflict_after_a4"
        else:
            kind = "metadata_conflict_after_a4"
        expected_post = binding.get("post_sha256") if binding else None
        differences.append({
            "path": rel,
            "classification": kind,
            "portable": p,
            "live": l,
            "a3_target": rel in a3_by_rel,
            "a4_target": binding is not None,
            "a3_receipt_sha256": EXPECTED["a3_receipt"] if rel in a3_by_rel else None,
            "a4_receipt_sha256": EXPECTED["a4_receipt"] if binding else None,
            "a4_expected_post_sha256": expected_post,
            "portable_matches_a4_post": bool(binding and p and p["sha256"] == expected_post),
            "live_matches_a4_post": bool(binding and l and l["sha256"] == expected_post),
            "freshness": "post-a4-current-read-only-scan",
        })

    # The historical blocker used diff(1) text strings; this audit freezes its own typed set.
    diff_set_digest = hashlib.sha256(canonical(differences)).hexdigest()
    classifications = Counter(row["classification"] for row in differences)
    typed_by_path = {row["path"]: row for row in differences}
    canonical_diffs, canonical_diff_digest = canonical_diff_records(portable, live, typed_by_path)
    if len(canonical_diffs) != 50 or canonical_diff_digest != EXPECTED["current_diff_set"]:
        raise SystemExit("canonical_diff50_binding_drift")
    all_replayable = bool(differences) and all(
        row["classification"] in {"a4_target_missing", "a4_target_byte_drift", "a4_target_mode_drift"}
        and row["portable_matches_a4_post"]
        for row in differences
    )
    a3_checks = []
    for row in a3_rows:
        rel = Path(row["target"]).relative_to(PORTABLE).as_posix()
        current = portable.get(rel)
        a3_checks.append({"path": rel, "expected_sha256": row["post_sha256"], "current": current, "matches": bool(current and current["sha256"] == row["post_sha256"] and current["mode"] == row["mode"]), "receipt_sha256": EXPECTED["a3_receipt"]})
    a4_checks = []
    for row in a4_rows:
        rel = Path(row["target"]).relative_to(LIVE).as_posix()
        current = live.get(rel)
        a4_checks.append({"path": rel, "expected_sha256": row["post_sha256"], "expected_mode": row["post_mode"], "current": current, "matches": bool(current and current["sha256"] == row["post_sha256"] and current["mode"] == row["post_mode"]), "receipt_sha256": EXPECTED["a4_receipt"]})
    parent_rows = []
    for phase, rows in (("A3", proposal["apply"]["required_parent_directories"]["A3"]), ("A4", a4_proposal["parent_directories"])):
        for row in rows:
            path = Path(row["path"])
            parent_rows.append({"phase": phase, "path": str(path), "exists": path.is_dir(), "symlink": path.is_symlink(), "mode": f"{stat.S_IMODE(path.stat().st_mode):04o}" if path.exists() else None})
    category_checks = {
        "raw_sibling": sum("raw_variant_preservation/" in row["path"] for row in a4_checks),
        "union_addenda": sum("union_addenda/" in row["path"] for row in a4_checks),
        "rollout_summaries": sum(row["path"].startswith("rollout_summaries/") for row in a4_checks),
        "excluded_git_directories": True,
        "other_exclusion_rules": [],
    }
    inventory_artifact = {
        "schema_version": "paishu-rule-governor/post-a4-memory-inventory-v2",
        "portable_root": str(PORTABLE), "live_root": str(LIVE),
        "portable_count": len(portable), "live_count": len(live),
        "portable_digest": inventory_digest(portable), "live_digest": inventory_digest(live),
        "portable_receipt_style_digest": portable_receipt_digest,
        "live_receipt_style_digest": live_receipt_digest,
        "difference_count": len(differences), "difference_set_digest": diff_set_digest,
        "canonical_validator_difference_count": len(canonical_diffs),
        "canonical_validator_difference_set_sha256": canonical_diff_digest,
        "portable_entries": [portable[k] for k in sorted(portable)],
        "live_entries": [live[k] for k in sorted(live)],
        "raw_content_included": False,
    }
    inventory_sha = write_json(OUT / "POST-A4-MEMORY-INVENTORY.json", inventory_artifact)
    reconciliation = {
        "schema_version": "paishu-rule-governor/post-a4-memory-reconciliation-v2",
        "a3_receipt_sha256": EXPECTED["a3_receipt"], "a4_receipt_sha256": EXPECTED["a4_receipt"],
        "prior_common_digest": EXPECTED["prior_common_digest"],
        "inventory_artifact_sha256": inventory_sha,
        "difference_count": len(differences), "difference_set_digest": diff_set_digest,
        "canonical_validator_difference_count": len(canonical_diffs),
        "canonical_validator_difference_set_sha256": canonical_diff_digest,
        "canonical_validator_differences": canonical_diffs,
        "classifications": dict(sorted(classifications.items())), "differences": differences,
        "a3_target_checks": a3_checks, "a4_target_checks": a4_checks,
        "parent_checks": parent_rows, "category_checks": category_checks,
        "raw_content_included": False,
    }
    reconciliation_sha = write_json(OUT / "POST-A4-MEMORY-RECONCILIATION.json", reconciliation)
    host = {
        "schema_version": "paishu-rule-governor/post-a4-host-classification-v2",
        "status": "deterministic_a4_replay_eligible" if all_replayable else "manual_boundary",
        "fully_bound_to_prior_a4": all(row["a4_target"] for row in differences),
        "portable_a3_match": all(row["matches"] for row in a3_checks),
        "a4_current_match_count": sum(row["matches"] for row in a4_checks),
        "a4_missing_or_drift_count": sum(not row["matches"] for row in a4_checks),
        "new_live_count": classifications.get("new_live_after_a4", 0),
        "new_portable_unbound_count": classifications.get("new_portable_after_a4", 0),
        "preexisting_unbound_live_missing_host_side_effect_count": classifications.get("preexisting_unbound_live_missing_host_side_effect", 0),
        "same_path_unbound_conflict_count": classifications.get("same_path_conflict_after_a4", 0) + classifications.get("same_path_mode_conflict_after_a4", 0),
        "host_side_effect_observed": len(differences) > 0,
        "host_side_effect_provenance": "unattributed_read_only_observation",
        "reconciliation_sha256": reconciliation_sha,
        "raw_content_included": False,
    }
    host_sha = write_json(OUT / "POST-A4-HOST-CLASSIFICATION.json", host)
    resolution = {
        "schema_version": "paishu-rule-governor/post-a4-memory-resolution-proposal-v2",
        "status": "waiting_exact_a4_replay_authorization" if all_replayable else "manual_check",
        "mutation_authority": False,
        "operation": "deterministic_a4_replay_only" if all_replayable else "none",
        "target_count": len(differences) if all_replayable else 0,
        "targets": [{"path": str(LIVE / row["path"]), "current_sha256": row["live"]["sha256"] if row["live"] else None, "current_mode": row["live"]["mode"] if row["live"] else None, "source": str(PORTABLE / row["path"]), "source_sha256": row["portable"]["sha256"], "post_mode": row["portable"]["mode"], "classification": row["classification"], "a4_receipt_sha256": EXPECTED["a4_receipt"]} for row in differences] if all_replayable else [],
        "manual_items": [row["path"] for row in differences if not row["a4_target"] or row["classification"] in {"new_live_after_a4", "new_portable_after_a4", "preexisting_unbound_live_missing_host_side_effect", "same_path_conflict_after_a4", "same_path_mode_conflict_after_a4"}],
        "no_delete": True, "no_memory_write_performed": True, "no_queue_retry": True,
        "inventory_sha256": inventory_sha, "reconciliation_sha256": reconciliation_sha, "host_classification_sha256": host_sha,
    }
    resolution["target_digest"] = hashlib.sha256(canonical(resolution["targets"])).hexdigest()
    resolution["apply_digest"] = hashlib.sha256(canonical({"operation": resolution["operation"], "target_digest": resolution["target_digest"], "no_delete": True})).hexdigest()
    resolution["closure_digest"] = hashlib.sha256(canonical({"expected_difference_count": 0, "prior_common_digest": EXPECTED["prior_common_digest"], "rollback": "restore exact preimages or remove transaction-created files"})).hexdigest()
    resolution["plan_digest"] = hashlib.sha256(canonical(resolution)).hexdigest()
    resolution_sha = write_json(OUT / "POST-A4-MEMORY-RESOLUTION-PROPOSAL.json", resolution)
    summary = {"ok": True, "portable_count": len(portable), "live_count": len(live), "difference_count": len(differences), "canonical_validator_difference_count": len(canonical_diffs), "canonical_validator_difference_set_sha256": canonical_diff_digest, "classifications": dict(sorted(classifications.items())), "a3_match": all(row["matches"] for row in a3_checks), "a4_match_count": sum(row["matches"] for row in a4_checks), "replay_eligible": all_replayable, "inventory_sha256": inventory_sha, "reconciliation_sha256": reconciliation_sha, "host_sha256": host_sha, "resolution_sha256": resolution_sha, "target_digest": resolution["target_digest"], "apply_digest": resolution["apply_digest"], "closure_digest": resolution["closure_digest"], "plan_digest": resolution["plan_digest"]}
    print(json.dumps(summary, ensure_ascii=False, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
