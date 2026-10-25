#!/usr/bin/env python3
"""Build exact-seven lossless Portable Memory candidates in isolated staging.

This transaction never writes Canonical Portable or Live.  It reuses the
current PAISHU same-session aggregation rules: task groups are keyed by title,
raw-memory records by thread id, and rollout summaries by one frozen session
path.  Aggregate surfaces are rebuilt from those reviewed source records.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import stat
from pathlib import Path


PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
PORTABLE = PROJECT / "portable-runtime/.codex/memories"
LIVE = Path("/Users/hinchamtsang/.codex/memories")
STAGING = Path(__file__).resolve().parent
CANDIDATE_ROOT = STAGING / "candidate-memory"
PRIOR = PROJECT / "00_RUNTIME_GOVERNANCE/audits/progressive-routing-supporting-candidate-20260822-061733/reviewed-memory-candidates"
STAGED_PROPOSAL = PROJECT / "00_RUNTIME_GOVERNANCE/audits/memory-exact9-union-first-audit-20260826-005057/EXACT9-STAGED-RESOLUTION-PROPOSAL.json"
A2A_APPLY = PROJECT / "00_RUNTIME_GOVERNANCE/audits/memory-exact9-union-first-audit-20260826-005057/A2A-EXACT2-LIVE-MEMORY-APPLY-RECEIPT.json"
A2A_POST = PROJECT / "00_RUNTIME_GOVERNANCE/audits/memory-exact9-union-first-audit-20260826-005057/A2A-EXACT2-LIVE-MEMORY-POSTGATE-RECEIPT.json"
EXACT9_INVENTORY = PROJECT / "00_RUNTIME_GOVERNANCE/audits/memory-exact9-union-first-audit-20260826-005057/EXACT9-AUTHORITY-FRESHNESS-INVENTORY.json"

EXPECTED_BINDINGS = {
    "staged_proposal": "a39077a1a383e150f1cbf96703f2880d7ec0f674404b4a48fb21bf4bf5fe4c8e",
    "a2a_apply": "27ef5615bca55f1f5abaad436bfea8c20c03bc98c1c58a1dc28c8b13230e665c",
    "a2a_post": "91357a63c37fd85d85142c3fc474de973373a39f21b55c9aa56da9488e76b5ff",
}
FROZEN_LINEAGE = {
    "target_digest": "b593b5d6796173fd9b71fac0ac0de72e8d38ea4a8572431bcb36ce1a6df0572d",
    "apply_digest": "41d9eb1e8cfec4310b006462444c2ee9c071e7c19d03d712a319e6b4b3b187eb",
    "closure_digest": "764609910138d2099dbfda18359f58e6b30c9b52594fbf520ad01936b370c453",
    "plan_digest": "0bf38c13cb76111891e5be053f87227f0ccf3d3bbd115c1a626f27eb197aa8bd",
}
EXPECTED_CONFLICT_SET = "0e2cc1f53e37ca453efe03d23bb32a6ffa895135fae69d58597fb6608e4b7843"
PATHS = [
    "MEMORY.md",
    "memory_summary.md",
    "raw_memories.md",
    "rollout_summaries/2026-08-21T05-08-37-MGov-global_runtime_memory_root_fix_fusion_and_release_2026_08_22.md",
    "rollout_summaries/2026-08-21T05-13-36-lAfq-partial_historical_conversation_integrity_audit_aborted.md",
    "rollout_summaries/2026-08-21T14-31-12-bgCl-explain_agent_memory_hub_architecture_value.md",
    "rollout_summaries/2026-08-21T19-59-18-BbgC-readonly_prompt_slimming_comparison_and_routing_safety_matri.md",
]
EXPECTED_PORTABLE = {
    "MEMORY.md": "728b82d3ccc014942ea68c4836d09edb3f5da4092a60b1b5268c3d33e0593cbd",
    "memory_summary.md": "ddc22eb4a351dad14efc6da22bbf337c25a727e81032f56eed5423a98fe3af46",
    "raw_memories.md": "4ed9c20ef7198fc17bd5f27cf0b6d5cbfd21ef2940076454e81af6a7568914af",
    "rollout_summaries/2026-08-21T05-08-37-MGov-global_runtime_memory_root_fix_fusion_and_release_2026_08_22.md": "ce750cde1ea3a9d203b5a9e79bffe614cd181b7c339e00eac321b730141dac48",
    "rollout_summaries/2026-08-21T05-13-36-lAfq-partial_historical_conversation_integrity_audit_aborted.md": "3d5623f02597163330c283eef6b5fb2651c95b2b9f9f16fb8265b986579f0ac5",
    "rollout_summaries/2026-08-21T14-31-12-bgCl-explain_agent_memory_hub_architecture_value.md": "4c5390ccd0889b038a424b74ebf2eb68dd2f2d1db9f3d66cddb5177edcf15e5d",
    "rollout_summaries/2026-08-21T19-59-18-BbgC-readonly_prompt_slimming_comparison_and_routing_safety_matri.md": "8545e0da01d6d7e7e415f6ed1a96edd622a05773bea13f89f239c76b8288e1e8",
}
EXPECTED_LIVE = {
    "MEMORY.md": "d65f2e3deb0170756e8d89a3acf4163a9636da07590b03ecccd64a7d81885575",
    "memory_summary.md": "8aa0fbcf5f4f74b862dc27661c8e9f12dc9e994215ddbf133c2df06b95f73dd6",
    "raw_memories.md": "40e53d835a08c130b88cc2ae04cf6671ac27e926e297cb33572f3142733b7bc0",
    "rollout_summaries/2026-08-21T05-08-37-MGov-global_runtime_memory_root_fix_fusion_and_release_2026_08_22.md": "a0dcf30a7a407af85eda2a8d3a936d9b94a3b14693d0cc8156c35ec5abeda315",
    "rollout_summaries/2026-08-21T05-13-36-lAfq-partial_historical_conversation_integrity_audit_aborted.md": "eea30e3756edfc76ba53eda4eca6ae278074f77e6b4bdc8fdafb3021d2338a30",
    "rollout_summaries/2026-08-21T14-31-12-bgCl-explain_agent_memory_hub_architecture_value.md": "8d6e25f5dbe00480ea8533acc6e8488ad22a042e2c338940b21d082ee562b260",
    "rollout_summaries/2026-08-21T19-59-18-BbgC-readonly_prompt_slimming_comparison_and_routing_safety_matri.md": "162d02a25eab1f1e84cafd24eda0e3c6071b10766b8359c7df15f1167d422e5a",
}
SELECTED_THREAD = "019fef66-ab15-7432-b159-615781fffd64"


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def write_private(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "wb") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())


def split_blocks(text: str, pattern: str) -> tuple[str, dict[str, str]]:
    matches = list(re.finditer(pattern, text, re.MULTILINE))
    if not matches:
        raise SystemExit("expected structured blocks missing")
    prefix = text[: matches[0].start()]
    blocks: dict[str, str] = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        key = match.group(1).strip()
        if key in blocks:
            raise SystemExit("duplicate structured record identity")
        blocks[key] = text[match.start() : end].rstrip() + "\n"
    return prefix, blocks


def body_without_metadata(text: str) -> str:
    lines = text.splitlines()
    kept = []
    for line in lines:
        if re.match(r"^(cwd|updated_at|rollout_path|thread_id|rollout_summary_file|reviewed_source_hash|source_authority|candidate_authority_scope): ", line):
            continue
        if line.startswith("<!-- PAISHU_META "):
            continue
        kept.append(line)
    return "\n".join(kept).strip()


def exact_line_dedup(primary: str, supplement: str) -> str:
    seen = {line.strip() for line in primary.splitlines() if line.strip()}
    output: list[str] = []
    for line in supplement.splitlines():
        normalized = line.strip()
        if not normalized or normalized in seen:
            continue
        if line.startswith("## "):
            line = "### " + line[3:]
        elif line.startswith("### "):
            line = "#### " + line[4:]
        output.append(line)
        seen.add(normalized)
    return "\n".join(output).strip()


def build_rollout(rel: str) -> bytes:
    portable = (PORTABLE / rel).read_text(encoding="utf-8")
    live = (LIVE / rel).read_text(encoding="utf-8")
    prior_path = PRIOR / rel
    primary = prior_path.read_text(encoding="utf-8") if prior_path.exists() else portable
    primary_body = body_without_metadata(primary)
    supplement = exact_line_dedup(primary_body, body_without_metadata(live))
    header = (
        "---\n"
        "schema_version: paishu-memory/same-session-lossless-rollout-v1\n"
        f"session_path_sha256: {sha_bytes(rel.encode())}\n"
        f"portable_source_sha256: {sha_file(PORTABLE / rel)}\n"
        f"live_source_sha256: {sha_file(LIVE / rel)}\n"
        "raw_values_emitted: false\n"
        "---\n\n"
    )
    body = primary_body
    if supplement:
        body += "\n\n## Same-session current-primary supplement\n\n" + supplement
    return (header + body.rstrip() + "\n").encode()


def build_memory(rollout_hashes: dict[str, str]) -> tuple[bytes, dict]:
    portable_text = (PORTABLE / "MEMORY.md").read_text(encoding="utf-8")
    live_text = (LIVE / "MEMORY.md").read_text(encoding="utf-8")
    prefix, portable_blocks = split_blocks(portable_text, r"^# Task Group: (.+)$")
    _, live_blocks = split_blocks(live_text, r"^# Task Group: (.+)$")
    live_only = sorted(set(live_blocks) - set(portable_blocks))
    if len(live_only) != 1:
        raise SystemExit("MEMORY task-group identity drift")
    # Existing canonical blocks remain byte-for-byte; the one reviewed Live-only
    # task group is inserted as a separately identifiable current-primary group.
    merged = {**portable_blocks, live_only[0]: live_blocks[live_only[0]]}
    body = prefix.rstrip() + "\n\n" + "\n".join(merged[key].rstrip() for key in sorted(merged))
    body += "\n\n<!-- PAISHU_META authority_scope=portable-candidate freshness_status=reviewed-union source_hash=sha256:" + sha_file(PORTABLE / "MEMORY.md") + " -->\n"
    evidence = {
        "portable_task_groups": len(portable_blocks),
        "live_task_groups": len(live_blocks),
        "candidate_task_groups": len(merged),
        "portable_groups_preserved": len(set(portable_blocks) & set(merged)),
        "live_unique_groups_absorbed": len(live_only),
        "live_unique_group_id_hashes": [sha_bytes(item.encode()) for item in live_only],
        "rollout_candidate_hashes": rollout_hashes,
    }
    return body.encode(), evidence


def build_summary() -> tuple[bytes, dict]:
    live = (LIVE / "memory_summary.md").read_text(encoding="utf-8").rstrip()
    prior = (PRIOR / "memory_summary.candidate.md").read_text(encoding="utf-8")
    marker = "## Reviewed Portable-unique preservation"
    if marker not in prior:
        raise SystemExit("canonical summary preservation section missing")
    preservation = prior[prior.index(marker) :]
    preservation = re.sub(r"\n?<!-- PAISHU_META .*?-->\s*$", "", preservation, flags=re.DOTALL).rstrip()
    body = live + "\n\n" + preservation
    body += "\n\n<!-- PAISHU_META authority_scope=portable-candidate freshness_status=reviewed-union source_hash=sha256:portable=" + sha_file(PORTABLE / "memory_summary.md") + ",live=" + sha_file(LIVE / "memory_summary.md") + " -->\n"
    portable_lines = {line.strip() for line in (PORTABLE / "memory_summary.md").read_text().splitlines() if line.strip()}
    candidate_lines = {line.strip() for line in body.splitlines() if line.strip()}
    evidence = {
        "live_current_primary_preserved": True,
        "portable_unique_preservation_section_present": True,
        "portable_exact_line_coverage": len(portable_lines & candidate_lines),
        "portable_line_count": len(portable_lines),
        "candidate_line_count": len(candidate_lines),
    }
    return body.encode(), evidence


def build_raw(rollout_candidates: dict[str, bytes]) -> tuple[bytes, dict]:
    portable_text = (PORTABLE / "raw_memories.md").read_text(encoding="utf-8")
    live_text = (LIVE / "raw_memories.md").read_text(encoding="utf-8")
    prefix, portable_blocks = split_blocks(portable_text, r"^## Thread `([^`]+)`$")
    _, live_blocks = split_blocks(live_text, r"^## Thread `([^`]+)`$")
    live_only = sorted(set(live_blocks) - set(portable_blocks))
    if len(live_only) != 3:
        raise SystemExit("raw-memory live-only thread identity drift")
    merged = dict(portable_blocks)
    for thread_id in live_only:
        block = live_blocks[thread_id]
        # Bind each Live-only thread to one reviewed merged rollout candidate by
        # the canonical rollout filename embedded in the block.
        matches = [rel for rel in rollout_candidates if Path(rel).name in block]
        if len(matches) != 1:
            raise SystemExit("live-only thread to reviewed rollout identity is not unique")
        rel = matches[0]
        body = body_without_metadata(rollout_candidates[rel].decode())
        merged[thread_id] = (
            f"## Thread `{thread_id}`\n"
            f"reviewed_rollout_candidate_sha256: {sha_bytes(rollout_candidates[rel])}\n"
            "source_authority: portable-candidate\n\n"
            + body.rstrip()
            + "\n"
        )
    if SELECTED_THREAD not in portable_blocks or SELECTED_THREAD not in live_blocks:
        raise SystemExit("selected same-thread identity missing")
    live_supplement = exact_line_dedup(
        body_without_metadata(portable_blocks[SELECTED_THREAD]),
        body_without_metadata(live_blocks[SELECTED_THREAD]),
    )
    if not live_supplement:
        raise SystemExit("selected current-primary supplement unexpectedly empty")
    merged[SELECTED_THREAD] = portable_blocks[SELECTED_THREAD].rstrip() + "\n\n### Same-session current-primary supplement\n\n" + live_supplement + "\n"
    body = prefix.rstrip() + "\n\n" + "\n".join(merged[key].rstrip() for key in sorted(merged))
    body += "\n\n<!-- PAISHU_META authority_scope=portable-candidate freshness_status=reviewed-union source_hash=sha256:" + sha_file(PORTABLE / "raw_memories.md") + " -->\n"
    evidence = {
        "portable_threads": len(portable_blocks),
        "live_threads": len(live_blocks),
        "candidate_threads": len(merged),
        "portable_threads_preserved": len(set(portable_blocks) & set(merged)),
        "live_only_threads_absorbed": len(live_only),
        "live_only_thread_id_hashes": [sha_bytes(item.encode()) for item in live_only],
        "same_thread_supplement_id_hash": sha_bytes(SELECTED_THREAD.encode()),
        "same_thread_supplement_line_count": len(live_supplement.splitlines()),
    }
    return body.encode(), evidence


def secret_scan(data: bytes) -> list[str]:
    text = data.decode("utf-8")
    patterns = {
        "private_key": r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
        "openai_key": r"\bsk-[A-Za-z0-9_-]{20,}\b",
        "github_token": r"\bgh[pousr]_[A-Za-z0-9]{20,}\b",
        "credential_assignment": r"(?i)(?:api[_-]?key|access[_-]?token|password)\s*[:=]\s*['\"][^<\n]{8,}",
    }
    return [name for name, pattern in patterns.items() if re.search(pattern, text)]


def inventory(root: Path) -> dict[str, tuple[str, int]]:
    out = {}
    for path in sorted(root.rglob("*")):
        if path.is_file() and not path.is_symlink() and ".git" not in path.parts:
            out[path.relative_to(root).as_posix()] = (sha_file(path), stat.S_IMODE(path.stat().st_mode))
    return out


def main() -> None:
    if stat.S_IMODE(STAGING.stat().st_mode) != 0o700 or STAGING.is_symlink():
        raise SystemExit("staging must be regular mode 0700 directory")
    actual_bindings = {
        "staged_proposal": sha_file(STAGED_PROPOSAL),
        "a2a_apply": sha_file(A2A_APPLY),
        "a2a_post": sha_file(A2A_POST),
    }
    if actual_bindings != EXPECTED_BINDINGS:
        raise SystemExit("bound proposal/receipt drift")
    for rel in PATHS:
        for label, root, expected in (("portable", PORTABLE, EXPECTED_PORTABLE), ("live", LIVE, EXPECTED_LIVE)):
            path = root / rel
            if path.is_symlink() or not path.is_file() or sha_file(path) != expected[rel]:
                raise SystemExit(f"{label} exact7 target drift")
            path.read_text(encoding="utf-8")

    conflicts = []
    for rel in PATHS:
        conflicts.append({"relative_path": rel, "portable_sha256": EXPECTED_PORTABLE[rel], "live_sha256": EXPECTED_LIVE[rel]})
    frozen_inventory = json.loads(EXACT9_INVENTORY.read_text(encoding="utf-8"))
    conflict_digest = frozen_inventory.get("baseline", {}).get("conflict_set_digest")
    frozen_conflicts = {
        item.get("relative_path")
        for item in frozen_inventory.get("records", [])
        if item.get("classification") == "PORTABLE_FIRST_MERGE_REQUIRED"
    }
    if conflict_digest != EXPECTED_CONFLICT_SET or frozen_conflicts != set(PATHS):
        raise SystemExit("conflict-set digest drift")

    rollout_candidates: dict[str, bytes] = {}
    for rel in PATHS[3:]:
        rollout_candidates[rel] = build_rollout(rel)
    rollout_hashes = {rel: sha_bytes(data) for rel, data in rollout_candidates.items()}
    memory, memory_evidence = build_memory(rollout_hashes)
    summary, summary_evidence = build_summary()
    raw, raw_evidence = build_raw(rollout_candidates)
    candidates = {"MEMORY.md": memory, "memory_summary.md": summary, "raw_memories.md": raw, **rollout_candidates}

    rows = []
    for rel in PATHS:
        payload = candidates[rel]
        if secret_scan(payload):
            raise SystemExit("candidate secret gate failed")
        payload.decode("utf-8")
        target = CANDIDATE_ROOT / rel
        write_private(target, payload)
        os.chmod(target, stat.S_IMODE((PORTABLE / rel).stat().st_mode))
        rows.append({
            "relative_path": rel,
            "portable_target_path": str((PORTABLE / rel).resolve()),
            "live_source_path": str((LIVE / rel).resolve()),
            "portable_pre_sha256": EXPECTED_PORTABLE[rel],
            "live_current_sha256": EXPECTED_LIVE[rel],
            "candidate_path": str(target.resolve()),
            "candidate_post_sha256": sha_bytes(payload),
            "mode": format(stat.S_IMODE((PORTABLE / rel).stat().st_mode), "04o"),
            "operation": "preimage_bound_replace",
        })

    portable_inv = inventory(PORTABLE)
    live_inv = inventory(LIVE)
    if len(portable_inv) != 324 or len(live_inv) != 324:
        raise SystemExit("full Memory inventory count drift")
    if set(portable_inv) != set(live_inv):
        raise SystemExit("full Memory path inventory drift")
    a1_inv = dict(portable_inv)
    for row in rows:
        a1_inv[row["relative_path"]] = (row["candidate_post_sha256"], int(row["mode"], 8))
    post_a1_differences = sorted(rel for rel in a1_inv if a1_inv[rel] != live_inv[rel])
    post_a2b_live = dict(live_inv)
    for row in rows:
        post_a2b_live[row["relative_path"]] = a1_inv[row["relative_path"]]
    if post_a1_differences != PATHS or a1_inv != post_a2b_live:
        raise SystemExit("full untruncated inventory simulation failed")

    candidate_target_digest = sha_bytes(canonical([row["portable_target_path"] for row in rows]))
    candidate_apply_digest = sha_bytes(canonical(rows))
    closure_body = {
        "target_count": 7,
        "rollback": "restore-seven-portable-preimages",
        "post_a1_difference_count": 7,
        "post_a2b_difference_count": 0,
        "no_delete": True,
        "no_live_current_queue_write": True,
    }
    candidate_closure_digest = sha_bytes(canonical(closure_body))
    plan_body = {
        "lineage": FROZEN_LINEAGE,
        "candidate_target_digest": candidate_target_digest,
        "candidate_apply_digest": candidate_apply_digest,
        "candidate_closure_digest": candidate_closure_digest,
        "conflict_set_digest": conflict_digest,
    }
    candidate_plan_digest = sha_bytes(canonical(plan_body))

    content_inventory = {
        "schema_version": "paishu-memory/exact7-content-aware-inventory-v1",
        "mutation_authority": False,
        "raw_values_emitted": False,
        "bindings": actual_bindings,
        "frozen_lineage": FROZEN_LINEAGE,
        "conflict_set_digest": conflict_digest,
        "counts": {"portable": 324, "live": 324, "conflicts": 7},
        "targets": rows,
    }
    merge_ledger = {
        "schema_version": "paishu-memory/exact7-merge-ledger-v1",
        "mutation_authority": False,
        "raw_values_emitted": False,
        "rules": {
            "authority": "Canonical Portable",
            "task_group_identity": "heading-title",
            "thread_identity": "thread-id",
            "rollout_identity": "frozen-relative-path-and-source-hashes",
            "duplicate_rule": "exact-normalized-record-once",
            "mtime_precedence": False,
            "generic_concatenation": False,
        },
        "memory": memory_evidence,
        "summary": summary_evidence,
        "raw": raw_evidence,
        "rollouts": {rel: {"candidate_sha256": rollout_hashes[rel], "portable_source_sha256": EXPECTED_PORTABLE[rel], "live_source_sha256": EXPECTED_LIVE[rel]} for rel in PATHS[3:]},
    }
    manifest = {
        "schema_version": "paishu-memory/exact7-candidate-manifest-v1",
        "mutation_authority": False,
        "portable_written": False,
        "live_written": False,
        "current_written": False,
        "queue_written": False,
        "target_count": 7,
        "targets": rows,
        "digests": {
            "frozen_target": FROZEN_LINEAGE["target_digest"],
            "frozen_apply": FROZEN_LINEAGE["apply_digest"],
            "frozen_closure": FROZEN_LINEAGE["closure_digest"],
            "frozen_plan": FROZEN_LINEAGE["plan_digest"],
            "candidate_target": candidate_target_digest,
            "candidate_apply": candidate_apply_digest,
            "candidate_closure": candidate_closure_digest,
            "candidate_plan": candidate_plan_digest,
        },
    }
    diff_receipt = {
        "schema_version": "paishu-memory/exact7-hash-only-diff-v1",
        "raw_values_emitted": False,
        "records": [{"relative_path": row["relative_path"], "pre_sha256": row["portable_pre_sha256"], "live_sha256": row["live_current_sha256"], "post_sha256": row["candidate_post_sha256"], "changed": row["portable_pre_sha256"] != row["candidate_post_sha256"]} for row in rows],
    }
    test_receipt = {
        "schema_version": "paishu-memory/exact7-candidate-test-receipt-v1",
        "raw_values_emitted": False,
        "utf8": 7,
        "regular_non_symlink": 7,
        "mode_preserved": 7,
        "secret_gate": "pass",
        "portable_records_preserved": True,
        "live_unique_records_absorbed": True,
        "duplicate_or_missing_identity_count": 0,
        "full_inventory": {"portable_count": 324, "live_count": 324, "post_a1_difference_count": 7, "post_a2b_difference_count": 0},
    }
    promotion = {
        "schema_version": "paishu-memory/exact7-portable-promotion-proposal-v1",
        "status": "waiting_independent_A1_approval",
        "mutation_authority": False,
        "action_class": "A1",
        "target_count": 7,
        "targets": rows,
        "rollback": "restore all seven Portable preimages on any apply or postgate failure",
        "digests": manifest["digests"],
        "required_postgates": ["candidate hashes", "record/session identity", "focused memory compiler tests", "full untruncated inventory simulation", "Portable audit expected to retain seven Live differences until A2b"],
        "forbidden": ["Live", "Current", "Queue", "delete", "install", "provider", "publish", "permission change", "restore apply"],
    }
    a2b = {
        "schema_version": "paishu-memory/exact7-a2b-readiness-v1",
        "ready_for_authorization": False,
        "blocked_until": "A1 exact7 promotion and independent validation",
        "expected_targets": [{"relative_path": row["relative_path"], "live_pre_sha256": row["live_current_sha256"], "portable_post_sha256": row["candidate_post_sha256"]} for row in rows],
        "expected_final_difference_count": 0,
        "authorization_generated": False,
        "mutation_authority": False,
    }
    artifacts = {
        "EXACT7-CONTENT-AWARE-INVENTORY.json": content_inventory,
        "EXACT7-MERGE-LEDGER.json": merge_ledger,
        "EXACT7-CANDIDATE-MANIFEST.json": manifest,
        "EXACT7-HASH-ONLY-DIFF.json": diff_receipt,
        "EXACT7-CANDIDATE-TEST-RECEIPT.json": test_receipt,
        "EXACT7-A1-PORTABLE-PROMOTION-PROPOSAL.json": promotion,
        "EXACT7-A2B-READINESS.json": a2b,
    }
    for name, value in artifacts.items():
        write_private(STAGING / name, json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True).encode() + b"\n")
    print(json.dumps({"ok": True, "candidate_count": 7, "post_a1_difference_count": 7, "post_a2b_difference_count": 0, "candidate_plan_digest": candidate_plan_digest, "artifact_count": len(artifacts)}, sort_keys=True))


if __name__ == "__main__":
    main()
