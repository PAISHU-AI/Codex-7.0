#!/usr/bin/env python3
from __future__ import annotations

import difflib
import hashlib
import json
import os
import re
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[3]
MEMORY_ROOT = PROJECT / "portable-runtime/.codex/memories"
TARGET = MEMORY_ROOT / "MEMORY.md"
REVIEW = Path(__file__).resolve().parent / "FROZEN-REVIEW.json"
CANDIDATE = Path(__file__).resolve().parent / "MEMORY.candidate-v2.md"
MANIFEST = Path(__file__).resolve().parent / "CHANGED-BLOCK-MANIFEST-v2.json"
DRIVER = Path(__file__).resolve().parent / "apply_portable_memory_candidate-v2.py"
AUTHORIZATION = Path(__file__).resolve().parent / "PORTABLE-MEMORY-FUSION-AUTHORIZATION-v2.json"
TARGET_PRE_SHA256 = "0b123af1cfbdf6295a0cc3996af8c74cab71f710b0ec09f44ef33e7f3e62c069"
REVIEW_SHA256 = "eae5cbfc80651c6075045d244e4d2c40c5ff30297838d1cd1e85fca973ca3787"


def digest(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def exclusive_write(path: Path, payload: bytes, mode: int = 0o600) -> None:
    descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, mode)
    with os.fdopen(descriptor, "wb") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())


def source_metadata(path: Path) -> dict[str, str]:
    metadata: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines()[:8]:
        if ": " in line:
            key, value = line.split(": ", 1)
            metadata[key] = value
    return metadata


def format_reference(source: dict, marker: str) -> str:
    path = MEMORY_ROOT / source["relative_path"]
    metadata = source_metadata(path)
    return (
        f"- {source['relative_path']} "
        f"(cwd={metadata.get('cwd', '')}, rollout_path={metadata.get('rollout_path', '')}, "
        f"updated_at={metadata.get('updated_at', '')}, thread_id={metadata.get('thread_id', '')}, "
        f"{marker})\n"
    )


target_bytes = TARGET.read_bytes()
if digest(target_bytes) != TARGET_PRE_SHA256:
    raise SystemExit("Portable MEMORY.md prehash drift")
if digest(REVIEW.read_bytes()) != REVIEW_SHA256:
    raise SystemExit("frozen review hash drift")
review = json.loads(REVIEW.read_text(encoding="utf-8"))
for group in review["groups"]:
    for source in group["sources"]:
        path = MEMORY_ROOT / source["relative_path"]
        if digest(path.read_bytes()) != source["sha256"]:
            raise SystemExit(f"source hash drift: {source['relative_path']}")

original = target_bytes.decode("utf-8")
candidate = original
changes: list[dict] = []


def remove_heading_block(start_heading: str, end_heading: str | None, change_id: str) -> None:
    global candidate
    start = candidate.find(start_heading)
    if start < 0 or candidate.find(start_heading, start + 1) >= 0:
        raise SystemExit(f"ambiguous block start: {start_heading}")
    end = len(candidate) if end_heading is None else candidate.find(end_heading, start + len(start_heading))
    if end < 0:
        raise SystemExit(f"missing block end: {end_heading}")
    block = candidate[start:end]
    candidate = candidate[:start].rstrip() + "\n\n" + candidate[end:].lstrip()
    changes.append({"change_id": change_id, "operation": "remove_redundant_aggregate_block", "removed_sha256": digest(block.encode()), "removed_bytes": len(block.encode())})


remove_heading_block(
    "# Task Group: External Token Rank archive-sync diagnosis and durable repair\n",
    "# Task Group: PPT/deck locked-trio routing and helper-skill evaluation\n",
    "remove-older-token-rank-aggregate",
)
remove_heading_block(
    "# Task Group: Staged Live aggregate delta for lossless Portable compilation\n",
    None,
    "remove-consumed-staged-live-delta",
)

# Remove two misplaced legacy lines that sit outside the actual J9u1 task group.
j9_heading = "# Task Group: IP Agent web prototype and Guanghe super-agent desktop app delivery\n"
j9_start = candidate.find(j9_heading)
if j9_start < 0:
    raise SystemExit("J9u1 task group missing")
prefix_lines = candidate[:j9_start].splitlines(keepends=True)
nonblank = [index for index, line in enumerate(prefix_lines) if line.strip()]
misplaced_indexes = nonblank[-2:]
if "2026-07-06T03-35-43-J9u1" not in prefix_lines[misplaced_indexes[0]] or not prefix_lines[misplaced_indexes[1]].startswith("- none (legacy consolidated evidence"):
    raise SystemExit("J9u1 misplaced reference shape drift")
removed_misplaced = "".join(prefix_lines[index] for index in misplaced_indexes)
prefix_lines = [line for index, line in enumerate(prefix_lines) if index not in set(misplaced_indexes)]
candidate = "".join(prefix_lines).rstrip() + "\n" + candidate[j9_start:]
changes.append({"change_id": "remove-misplaced-j9u1-lines", "operation": "remove_redundant_aggregate_lines", "removed_sha256": digest(removed_misplaced.encode()), "removed_bytes": len(removed_misplaced.encode())})

# Repair J9u1's false missing-source statements inside its real task group.
j9_end = candidate.find("# Task Group:", candidate.find(j9_heading) + len(j9_heading))
j9_block = candidate[candidate.find(j9_heading):j9_end]
j9_group = next(group for group in review["groups"] if group["group_id"] == "2026-07-06T03-35-43-J9u1")
j9_secondary = next(source for source in j9_group["sources"] if source["relative_path"] != j9_group["candidate"]["primary_source"])
task1_start = j9_block.find("## Task 1:")
task2_start = j9_block.find("## Task 2:")
if min(task1_start, task2_start) < 0:
    raise SystemExit("J9u1 task headings drift")
task1 = j9_block[task1_start:task2_start]
task2 = j9_block[task2_start:]
task1_none = next((line for line in task1.splitlines(keepends=True) if line.startswith("- none (legacy consolidated evidence")), None)
task2_none = next((line for line in task2.splitlines(keepends=True) if line.startswith("- none (legacy consolidated evidence")), None)
if not task1_none or not task2_none:
    raise SystemExit("J9u1 legacy placeholders drift")
task1 = task1.replace(task1_none, "", 1)
task2 = task2.replace(task2_none, format_reference(j9_secondary, "historical secondary; unique UI-debug facts retained; current primary is the later archived summary"), 1)
j9_block_new = j9_block[:task1_start] + task1 + task2
old_reuse = "- Both tasks are legacy consolidated evidence without their original rollout summary on disk; use only as low-confidence routing clues and revalidate browser/build/runtime facts live. [Task 1][Task 2]"
new_reuse = "- The latest archived summary is the same-session current primary for prototype/content-authority facts; the earlier session summary remains immutable historical support for the distinct UI-debug subtask. Revalidate browser/build/runtime state live. [Task 1][Task 2]"
if old_reuse not in j9_block_new:
    raise SystemExit("J9u1 reusable-knowledge sentence drift")
j9_block_new = j9_block_new.replace(old_reuse, new_reuse, 1)
candidate = candidate.replace(j9_block, j9_block_new, 1)
changes.append({"change_id": "repair-j9u1-source-links", "operation": "replace_false_missing_source_placeholders", "before_sha256": digest(j9_block.encode()), "after_sha256": digest(j9_block_new.encode())})

# Add missing immutable source links inside an existing aggregate group, then mark
# current primaries and historical secondaries. Never create a new group.
reference_changes = []
for group in review["groups"]:
    if not group["genuine_overlap"]:
        continue
    group_id = group["group_id"]
    primary_path = group["candidate"]["primary_source"]
    primary_name = Path(primary_path).name
    existing_group_sources = [source for source in group["sources"] if source["relative_path"] in candidate]
    if primary_path not in candidate and existing_group_sources:
        anchor_source = existing_group_sources[0]["relative_path"]
        anchor_pattern = re.compile(rf"^- {re.escape(anchor_source)} .*\n", re.MULTILINE)
        anchor = anchor_pattern.search(candidate)
        if anchor is None:
            raise SystemExit(f"aggregate anchor missing: {group_id}")
        inserted = format_reference(next(source for source in group["sources"] if source["relative_path"] == primary_path), f"same-session current primary {group_id}; raw sources immutable")
        candidate = candidate[:anchor.start()] + inserted + candidate[anchor.start():]
        reference_changes.append({"group_id": group_id, "operation": "insert_missing_primary_link", "source": primary_path})
    if primary_path not in candidate:
        reference_changes.append({"group_id": group_id, "operation": "no_existing_aggregate_group_no_target_change", "source": primary_path})
        continue
    primary_pattern = re.compile(rf"^- {re.escape(primary_path)} .*\n", re.MULTILINE)
    primary_matches = list(primary_pattern.finditer(candidate))
    for source in group["sources"]:
        relative = source["relative_path"]
        if relative == primary_path or relative in candidate:
            continue
        insert_at = primary_matches[0].end()
        inserted = format_reference(source, f"historical secondary; aggregate superseded by {primary_name}; unique facts retained; raw source immutable")
        candidate = candidate[:insert_at] + inserted + candidate[insert_at:]
        reference_changes.append({"group_id": group_id, "operation": "insert_missing_historical_source_link", "source": relative})
    lines = candidate.splitlines(keepends=True)
    updated_lines = []
    for line in lines:
        matched_source = next((source for source in group["sources"] if line.startswith(f"- {source['relative_path']} (")), None)
        if matched_source is None or "[same-session " in line:
            updated_lines.append(line)
            continue
        if matched_source["relative_path"] == primary_path:
            marker = f" [same-session current-primary={group_id}; raw-history=immutable]"
        else:
            marker = f" [same-session historical-secondary; current-primary={primary_name}; unique-facts=retained; raw-history=immutable]"
        updated_lines.append(line.rstrip("\n") + marker + "\n")
    candidate = "".join(updated_lines)

changes.append({"change_id": "same-session-primary-and-source-link-annotations", "operation": "annotate_and_link_inside_existing_aggregate_groups", "items": reference_changes})

# Remove duplicate occurrences of the same in-scope source inside one
# rollout_summary_files section, preferring the line whose rollout_path matches
# the current source metadata. Unrelated pre-existing duplicates are untouched.
scoped_sources = {
    source["relative_path"]: source_metadata(MEMORY_ROOT / source["relative_path"])
    for group in review["groups"] if group["genuine_overlap"]
    for source in group["sources"]
}
lines = candidate.splitlines(keepends=True)
deduped_lines = []
section: list[str] = []
in_section = False
dedupe_items = []

def flush_section() -> None:
    if not section:
        return
    references: dict[str, list[int]] = {}
    for index, line in enumerate(section):
        for relative in scoped_sources:
            if line.startswith(f"- {relative} ("):
                references.setdefault(relative, []).append(index)
                break
    remove_indexes: set[int] = set()
    for relative, indexes in references.items():
        if len(indexes) < 2:
            continue
        rollout_path = scoped_sources[relative].get("rollout_path", "")
        matching = [index for index in indexes if f"rollout_path={rollout_path}," in section[index]]
        if len(matching) != 1:
            raise SystemExit(f"cannot uniquely dedupe aggregate reference: {relative}")
        keep = matching[0]
        removed = [index for index in indexes if index != keep]
        remove_indexes.update(removed)
        dedupe_items.append({"relative_path": relative, "kept_line_sha256": digest(section[keep].encode()), "removed_line_sha256s": [digest(section[index].encode()) for index in removed]})
    deduped_lines.extend(line for index, line in enumerate(section) if index not in remove_indexes)
    section.clear()

for line in lines:
    if line.startswith("### rollout_summary_files"):
        flush_section()
        in_section = True
        deduped_lines.append(line)
    elif in_section and (line.startswith("### ") or line.startswith("## ") or line.startswith("# ")):
        flush_section()
        in_section = False
        deduped_lines.append(line)
    elif in_section:
        section.append(line)
    else:
        deduped_lines.append(line)
flush_section()
candidate = "".join(deduped_lines)
changes.append({"change_id": "dedupe-identical-in-scope-section-references", "operation": "keep_source_metadata_matching_reference", "items": dedupe_items})

# The two non-fusion groups must have exactly the same referenced lines.
distinct_proofs = []
for group in review["groups"]:
    if group["genuine_overlap"]:
        continue
    prefix = group["group_id"]
    before_lines = [line for line in original.splitlines() if prefix in line]
    after_lines = [line for line in candidate.splitlines() if prefix in line]
    if before_lines != after_lines:
        raise SystemExit(f"distinct group changed: {prefix}")
    distinct_proofs.append({"group_id": prefix, "line_count": len(before_lines), "lines_sha256": digest(("\n".join(before_lines) + "\n").encode())})

if not candidate.startswith("# Task Group:") or "### rollout_summary_files" not in candidate:
    raise SystemExit("candidate MEMORY.md structure invalid")
if candidate.count("# Task Group: External Token Rank archive-sync diagnosis and durable repair") != 0:
    raise SystemExit("older Token Rank aggregate remains")
if candidate.count("# Task Group: Staged Live aggregate delta for lossless Portable compilation") != 0:
    raise SystemExit("consumed staged delta remains")
if candidate.count("# Task Group: External Token Rank archive coverage, scheduler repair, and accuracy boundary") != 1:
    raise SystemExit("current Token Rank primary aggregate missing")

candidate_bytes = candidate.encode()
candidate_sha256 = digest(candidate_bytes)
source_bindings = sorted((source["relative_path"], source["sha256"], source["updated_at"]) for group in review["groups"] for source in group["sources"])
source_bindings_sha256 = digest(json.dumps(source_bindings, ensure_ascii=False, separators=(",", ":")).encode())
target_binding = {
    "target_realpath": str(TARGET.resolve()),
    "target_pre_sha256": TARGET_PRE_SHA256,
    "candidate_path": str(CANDIDATE.resolve()),
    "candidate_sha256": candidate_sha256,
    "source_bindings_sha256": source_bindings_sha256,
}
target_binding_digest = digest(json.dumps(target_binding, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode())

diff = list(difflib.unified_diff(original.splitlines(), candidate.splitlines(), lineterm=""))
fact_accounting = []
for group in review["groups"]:
    if not group["genuine_overlap"]:
        continue
    primary = group["candidate"]["primary_source"]
    fact_accounting.append({
        "group_id": group["group_id"],
        "primary_source": primary,
        "primary_reference_count": candidate.count(primary),
        "immutable_source_count": len(group["sources"]),
        "source_links_present_in_candidate": sum(source["relative_path"] in candidate for source in group["sources"]),
        "fused_reusable_facts": group["candidate"]["fused_reusable_facts"],
        "fact_disposition": "preserved in unchanged surrounding aggregate facts and immutable raw sources; conflicting status follows current primary",
    })

manifest_body = {
    "schema_version": "paishu/portable-memory-complete-candidate-v1",
    "operation": "PLAN",
    "mutation_authority": False,
    "review_sha256": REVIEW_SHA256,
    "source_count": 43,
    "source_bindings_sha256": source_bindings_sha256,
    "target_binding": target_binding,
    "target_binding_digest": target_binding_digest,
    "changed_blocks": changes,
    "lossless_fact_accounting": fact_accounting,
    "distinct_group_untouched_proofs": distinct_proofs,
    "diff_line_count": len(diff),
    "raw_rollout_mutation": False,
    "portable_mutation_performed": False,
    "live_current_queue_evidence_provider_mutation": False,
    "stop_conditions": ["target prehash drift", "candidate hash drift", "any of 43 source hashes drift", "authorization absent or mismatched", "candidate structure invalid", "either distinct-group proof changes"],
}
manifest_plan_sha = digest(json.dumps(manifest_body, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode())
manifest = {**manifest_body, "plan_sha256": "sha256:" + manifest_plan_sha}
manifest_bytes = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode()

driver_text = f'''#!/usr/bin/env python3
from __future__ import annotations
import hashlib, json, os, stat, sys
from pathlib import Path

TARGET = Path({str(TARGET.resolve())!r})
CANDIDATE = Path({str(CANDIDATE.resolve())!r})
AUTHORIZATION = Path({str(AUTHORIZATION.resolve())!r})
TARGET_PRE_SHA256 = {TARGET_PRE_SHA256!r}
CANDIDATE_SHA256 = {candidate_sha256!r}
TARGET_BINDING_DIGEST = {target_binding_digest!r}

def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def private_json(path: Path) -> dict:
    if not path.exists() or path.is_symlink():
        raise SystemExit("authorization missing or symlink")
    info = path.stat()
    if not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode) != 0o600:
        raise SystemExit("authorization must be regular mode 0600")
    return json.loads(path.read_text())

if TARGET.is_symlink() or not TARGET.is_file() or sha(TARGET) != TARGET_PRE_SHA256:
    raise SystemExit("Portable target prehash/type drift")
if CANDIDATE.is_symlink() or not CANDIDATE.is_file() or sha(CANDIDATE) != CANDIDATE_SHA256:
    raise SystemExit("candidate hash/type drift")
expected = {{
    "schema_version": "paishu/portable-memory-fusion-authorization-v1",
    "approved": True,
    "action_class": "A1",
    "target_realpath": str(TARGET),
    "target_pre_sha256": TARGET_PRE_SHA256,
    "candidate_sha256": CANDIDATE_SHA256,
    "target_binding_digest": TARGET_BINDING_DIGEST,
}}
if private_json(AUTHORIZATION) != expected:
    raise SystemExit("authorization binding drift")
preimage = TARGET.read_bytes()
mode = stat.S_IMODE(TARGET.stat().st_mode)
temporary = TARGET.parent / f".{{TARGET.name}}.paishu-fusion-{{os.getpid()}}.tmp"
descriptor = os.open(temporary, os.O_CREAT | os.O_EXCL | os.O_WRONLY, mode)
try:
    with os.fdopen(descriptor, "wb") as handle:
        handle.write(CANDIDATE.read_bytes())
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, TARGET)
    directory = os.open(TARGET.parent, os.O_RDONLY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)
    if sha(TARGET) != CANDIDATE_SHA256:
        rollback = TARGET.parent / f".{{TARGET.name}}.paishu-rollback-{{os.getpid()}}.tmp"
        fd = os.open(rollback, os.O_CREAT | os.O_EXCL | os.O_WRONLY, mode)
        with os.fdopen(fd, "wb") as handle:
            handle.write(preimage); handle.flush(); os.fsync(handle.fileno())
        os.replace(rollback, TARGET)
        raise SystemExit("posthash failure; preimage restored")
finally:
    if temporary.exists():
        temporary.unlink()
print(json.dumps({{"ok": True, "target": str(TARGET), "post_sha256": CANDIDATE_SHA256, "mutation_count": 1}}, sort_keys=True))
'''
driver_bytes = driver_text.encode()

exclusive_write(CANDIDATE, candidate_bytes)
exclusive_write(MANIFEST, manifest_bytes)
exclusive_write(DRIVER, driver_bytes)
print(json.dumps({
    "candidate_sha256": candidate_sha256,
    "candidate_size": len(candidate_bytes),
    "manifest_sha256": digest(manifest_bytes),
    "plan_sha256": manifest["plan_sha256"],
    "driver_sha256": digest(driver_bytes),
    "source_bindings_sha256": source_bindings_sha256,
    "target_binding_digest": target_binding_digest,
    "diff_line_count": len(diff),
}, sort_keys=True))
