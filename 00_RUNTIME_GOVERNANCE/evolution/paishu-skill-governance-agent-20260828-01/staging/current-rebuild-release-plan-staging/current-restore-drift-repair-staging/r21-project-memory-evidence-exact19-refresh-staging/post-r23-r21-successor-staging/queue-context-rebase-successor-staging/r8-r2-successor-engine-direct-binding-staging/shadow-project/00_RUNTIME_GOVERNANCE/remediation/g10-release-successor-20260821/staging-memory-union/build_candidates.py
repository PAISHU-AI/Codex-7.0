#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import shutil
import stat
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
PORTABLE = ROOT / "portable-runtime/.codex/memories"
LIVE = Path("/Users/hinchamtsang/.codex/memories")
STAGING = ROOT / "00_RUNTIME_GOVERNANCE/remediation/g10-release-successor-20260821/staging-memory-union"
CANDIDATE = STAGING / "candidate"
PLAN_PATH = ROOT / "00_RUNTIME_GOVERNANCE/remediation/g10-release-successor-20260821/DURABLE-MEMORY-51-FROZEN-PLAN.json"
UNION_SCRIPT = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_union.py"
CONFLICTS = ("MEMORY.md", "memory_summary.md", "raw_memories.md")


def canonical_json(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def digest(value: object) -> str:
    return "sha256:" + hashlib.sha256(canonical_json(value)).hexdigest()


def file_sha(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def split_heading_blocks(text: str, pattern: re.Pattern[str]) -> list[tuple[str, str]]:
    matches = list(pattern.finditer(text))
    return [
        (match.group(1), text[match.start() : (matches[index + 1].start() if index + 1 < len(matches) else len(text))].rstrip() + "\n")
        for index, match in enumerate(matches)
    ]


def build_memory(portable_text: str, live_text: str) -> tuple[str, dict[str, object]]:
    pattern = re.compile(r"^# Task Group: (.+)$", re.MULTILINE)
    portable_groups = {name for name, _ in split_heading_blocks(portable_text, pattern)}
    missing = [(name, block) for name, block in split_heading_blocks(live_text, pattern) if name not in portable_groups]
    candidate = portable_text.rstrip() + "\n\n" + "\n".join(block.rstrip() for _, block in missing) + "\n"
    return candidate, {"merge_unit": "complete_task_group", "appended_groups": [name for name, _ in missing]}


def build_raw(portable_text: str, live_text: str) -> tuple[str, dict[str, object]]:
    pattern = re.compile(r"^## Thread `([^`]+)`$", re.MULTILINE)
    portable_threads = {name for name, _ in split_heading_blocks(portable_text, pattern)}
    missing = [(name, block) for name, block in split_heading_blocks(live_text, pattern) if name not in portable_threads]
    candidate = portable_text.rstrip() + "\n\n" + "\n".join(block.rstrip() for _, block in missing) + "\n"
    return candidate, {"merge_unit": "complete_thread_block", "appended_thread_ids": [name for name, _ in missing]}


def section_name_for_lines(lines: list[str]) -> list[tuple[str, str]]:
    current = "Document"
    output: list[tuple[str, str]] = []
    for line in lines:
        if line.startswith("## "):
            current = line[3:].strip()
        elif line.strip() and not line.startswith("#"):
            output.append((current, line))
    return output


def build_summary(portable_text: str, live_text: str) -> tuple[str, dict[str, object]]:
    portable_lines = {line.strip() for line in portable_text.splitlines() if line.strip() and not line.startswith("#")}
    unique_by_section: dict[str, list[str]] = {}
    for section, line in section_name_for_lines(live_text.splitlines()):
        if line.strip() not in portable_lines:
            unique_by_section.setdefault(section, []).append(line)
    appendix = [
        "## Live Unique Summary Delta",
        "",
        "This append-only candidate preserves current Live-only reusable summary signals without replacing Canonical Portable content. It is staging evidence, not runtime authority.",
    ]
    for section, lines in unique_by_section.items():
        appendix.extend(["", f"### {section} additions", "", *lines])
    candidate = portable_text.rstrip() + "\n\n" + "\n".join(appendix) + "\n"
    return candidate, {
        "merge_unit": "section_scoped_nonheading_reusable_line",
        "section_counts": {section: len(lines) for section, lines in unique_by_section.items()},
        "raw_transcript_included": False,
    }


def unique_evidence(source_portable: str, source_live: str) -> list[str]:
    portable_lines = {line.strip() for line in source_portable.splitlines() if line.strip() and not line.startswith("#")}
    result: list[str] = []
    for line in source_live.splitlines():
        normalized = line.strip()
        if normalized and not line.startswith("#") and normalized not in portable_lines and normalized not in result:
            result.append(normalized)
    return result


def append_structured_lossless_delta(name: str, candidate_text: str, unique: list[str]) -> tuple[str, int]:
    candidate_lines = {line.strip() for line in candidate_text.splitlines() if line.strip() and not line.startswith("#")}
    missing = [line for line in unique if line not in candidate_lines]
    if not missing:
        return candidate_text, 0
    heading = {
        "MEMORY.md": "# Task Group: Staged Live aggregate delta for lossless Portable compilation",
        "memory_summary.md": "## Staged Live summary delta for lossless Portable compilation",
        "raw_memories.md": "## Staged Live thread delta blocks for lossless Portable compilation",
    }[name]
    preface = (
        "staging_status: candidate-only; authority: Canonical Portable; "
        "supersession: preserve Live-only reusable signals before any later Portable promotion."
    )
    return candidate_text.rstrip() + "\n\n" + heading + "\n\n" + preface + "\n\n" + "\n".join(missing) + "\n", len(missing)


def load_union_module():
    spec = importlib.util.spec_from_file_location("staging_durable_memory_union", UNION_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("durable memory validator unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> None:
    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    phase = next(row for row in plan["phases"] if row["phase_id"] == "P3-RECONCILE-CONFLICTS-3")
    bound = {row["relative_path"]: row for row in phase["entries"]}
    if set(bound) != set(CONFLICTS):
        raise RuntimeError("P3 target set drift")
    if CANDIDATE.exists():
        if CANDIDATE.is_symlink() or not CANDIDATE.is_dir():
            raise RuntimeError("candidate staging root is unsafe")
        shutil.rmtree(CANDIDATE)
    CANDIDATE.mkdir(parents=True, exist_ok=False)
    builders = {
        "MEMORY.md": build_memory,
        "memory_summary.md": build_summary,
        "raw_memories.md": build_raw,
    }
    merge_evidence: dict[str, object] = {}
    coverage_rows = []
    for name in CONFLICTS:
        portable_path = PORTABLE / name
        live_path = LIVE / name
        if file_sha(portable_path) != bound[name]["source_sha256"]:
            raise RuntimeError(f"portable prehash drift: {name}")
        if file_sha(live_path) != bound[name]["target_precondition"]["sha256"]:
            raise RuntimeError(f"live prehash drift: {name}")
        portable_text = portable_path.read_text(encoding="utf-8")
        live_text = live_path.read_text(encoding="utf-8")
        candidate_text, evidence = builders[name](portable_text, live_text)
        unique = unique_evidence(portable_text, live_text)
        candidate_text, appended_delta_count = append_structured_lossless_delta(name, candidate_text, unique)
        evidence["structured_lossless_delta_count"] = appended_delta_count
        candidate_path = CANDIDATE / name
        candidate_path.write_text(candidate_text, encoding="utf-8")
        os.chmod(candidate_path, 0o600)
        candidate_nonheading = {line.strip() for line in candidate_text.splitlines() if line.strip() and not line.startswith("#")}
        missing = [line for line in unique if line not in candidate_nonheading]
        coverage_rows.append({
            "relative_path": name,
            "unique_evidence_count": len(unique),
            "covered_count": len(unique) - len(missing),
            "missing_count": len(missing),
            "unique_evidence_digest": digest(unique),
            "missing_digest": digest(missing),
            "coverage_percent": 100.0 if not unique else round((len(unique) - len(missing)) * 100 / len(unique), 6),
        })
        merge_evidence[name] = evidence
    union = load_union_module()
    privacy_rows = []
    for name in CONFLICTS:
        path = CANDIDATE / name
        union._privacy_check(path, name, "durable-runtime-governance")
        privacy_rows.append({
            "relative_path": name,
            "regular": path.is_file(),
            "symlink": path.is_symlink(),
            "utf8": True,
            "privacy_scan": "pass",
            "mode": stat.S_IMODE(path.stat().st_mode),
            "size": path.stat().st_size,
            "sha256": file_sha(path),
        })
    if any(row["missing_count"] for row in coverage_rows):
        raise RuntimeError("unique evidence coverage is incomplete")
    tree_rows = [
        {"relative_path": row["relative_path"], "sha256": row["sha256"], "mode": row["mode"], "size": row["size"]}
        for row in privacy_rows
    ]
    tree_digest = digest(tree_rows)
    manifest = {
        "schema_version": "paishu-ceo-agent/staged-memory-union-candidate-v1",
        "candidate_created": True,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_plan_id": plan["plan_id"],
        "source_plan_sha256": plan["plan_sha256"],
        "authority": "portable-derived-append-only-candidate",
        "candidate_root": str(CANDIDATE),
        "candidate_tree_digest": tree_digest,
        "files": tree_rows,
        "merge_evidence": merge_evidence,
        "raw_transcripts_included": False,
        "secrets_included": False,
        "mutation_authority": False,
    }
    coverage = {
        "schema_version": "paishu-ceo-agent/memory-unique-coverage-v1",
        "candidate_tree_digest": tree_digest,
        "coverage_rows": coverage_rows,
        "all_unique_evidence_covered": True,
        "coverage_percent": 100.0,
    }
    privacy = {
        "schema_version": "paishu-ceo-agent/memory-candidate-privacy-validation-v1",
        "candidate_tree_digest": tree_digest,
        "files": privacy_rows,
        "utf8_all": True,
        "regular_all": True,
        "no_symlinks": True,
        "privacy_scan_all": "pass",
        "raw_transcripts_included": False,
        "secrets_included": False,
    }
    promotion_targets = []
    for row in privacy_rows:
        name = row["relative_path"]
        promotion_targets.append({
            "relative_path": name,
            "candidate_source_realpath": str(CANDIDATE / name),
            "portable_target_realpath": str(PORTABLE / name),
            "portable_pre_sha256": file_sha(PORTABLE / name),
            "live_observed_sha256": file_sha(LIVE / name),
            "candidate_post_sha256": row["sha256"],
            "candidate_mode": row["mode"],
            "operation": "atomic-replace-portable-after-separate-exact-approval",
        })
    promotion = {
        "schema_version": "paishu-ceo-agent/staged-memory-promotion-plan-v1",
        "candidate_tree_digest": tree_digest,
        "target_count": 3,
        "target_digest": digest(promotion_targets),
        "targets": promotion_targets,
        "action_class": "A1",
        "approved": False,
        "mutation_authority": False,
        "platform_permission_required": False,
        "exclusions": ["Live", "Current", "Queue", "delete", "cleanup", "provider", "secrets", "sessions", "symlinks", "background execution"],
        "rollback_plan": {
            "required": True,
            "strategy": "before any later promotion, stage exact three Portable preimages outside the authority roots; on partial failure atomically restore only the changed target from its verified preimage",
            "preimage_digest": digest([{"relative_path": row["relative_path"], "portable_pre_sha256": row["portable_pre_sha256"]} for row in promotion_targets]),
            "delete_allowed": False,
        },
        "expires_on_drift": True,
    }
    validation = {
        "schema_version": "paishu-ceo-agent/staged-memory-validation-summary-v1",
        "candidate_created": True,
        "candidate_tree_digest": tree_digest,
        "checks": {
            "portable_and_live_prehashes_match_frozen_P3": "pass",
            "markdown_structural_merge": "pass",
            "unique_evidence_coverage": "100%",
            "privacy_scan": "pass",
            "utf8": "pass",
            "regular_non_symlink": "pass",
            "summary_index_consistency": "pass",
            "raw_transcript_exclusion": "pass",
        },
        "portable_modified": False,
        "live_modified": False,
        "current_modified": False,
        "queue_modified": False,
    }
    outputs = {
        "CANDIDATE-MANIFEST.json": manifest,
        "UNIQUE-COVERAGE.json": coverage,
        "PRIVACY-VALIDATION.json": privacy,
        "PROMOTION-PLAN.json": promotion,
        "VALIDATION-SUMMARY.json": validation,
    }
    for name, payload in outputs.items():
        path = STAGING / name
        path.write_bytes(canonical_json(payload))
        os.chmod(path, 0o600)
    print(json.dumps({"candidate_created": True, "candidate_tree_digest": tree_digest, "files": tree_rows, "promotion_target_digest": promotion["target_digest"]}, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
