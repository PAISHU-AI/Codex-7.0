#!/usr/bin/env python3
"""Build isolated reviewed Memory candidates; never writes Portable or Live."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[3]
SUPPORT = Path(__file__).resolve().parent
CANDIDATES = SUPPORT / "reviewed-memory-candidates"
PORTABLE = PROJECT / "portable-runtime/.codex/memories"
LIVE = Path("/Users/hinchamtsang/.codex/memories")
GENERATED_AT = "2026-08-22T15:39:46+08:00"
SELECTED_THREAD = "019fef66-ab15-7432-b159-615781fffd64"

ROLLOUTS = [
    (
        "01a022b8-9425-7bc0-b9aa-915746451807",
        "2026-08-21T05-08-37-MGov-global_runtime_memory_root_fix_fusion_and_release_2026_08_22.md",
        "84d2468dcc41924786dbbb0b122024af965600e54dbf67b8d31e896d08954bd4",
    ),
    (
        "01a024bb-a72e-7322-b61d-6d22317b3db1",
        "2026-08-21T14-31-12-bgCl-explain_agent_memory_hub_architecture_value.md",
        "f8b5b634c2e2ab925dfc211b7b0069ea658c320444ac8293cb2bedc66b965ae3",
    ),
    (
        "01a025e8-07b8-7420-aafa-7e40ab64332a",
        "2026-08-21T19-59-18-BbgC-readonly_prompt_slimming_comparison_and_routing_safety_matri.md",
        "162d02a25eab1f1e84cafd24eda0e3c6071b10766b8359c7df15f1167d422e5a",
    ),
]


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_sha(path: Path) -> str:
    return sha(path.read_bytes())


def write(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")


def strip_frontmatter(text: str) -> str:
    if not text.startswith("---\n"):
        return text
    end = text.find("\n---\n", 4)
    if end < 0:
        raise ValueError("candidate frontmatter is unterminated")
    return text[end + 5 :].lstrip()


def parse_blocks(text: str, pattern: str) -> tuple[str, dict[str, str]]:
    matches = list(re.finditer(pattern, text, re.MULTILINE))
    if not matches:
        raise ValueError(f"no blocks for {pattern}")
    prefix = text[: matches[0].start()]
    blocks: dict[str, str] = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        key = match.group(1).strip()
        if key in blocks:
            raise ValueError(f"duplicate block {key}")
        blocks[key] = text[match.start() : end].rstrip() + "\n"
    return prefix, blocks


def build_memory() -> Path:
    portable_path = PORTABLE / "MEMORY.md"
    additions = (CANDIDATES / "MEMORY-UNION-ADDITIONS.md").read_text(encoding="utf-8")
    additions = re.sub(r"\n?<!-- PAISHU_META .*?-->\s*$", "", additions, flags=re.DOTALL)
    portable = portable_path.read_text(encoding="utf-8")
    body = additions.rstrip() + "\n\n" + portable.rstrip()
    body += (
        "\n\n<!-- PAISHU_META updated_at="
        + GENERATED_AT
        + " last_verified_at="
        + GENERATED_AT
        + " authority_scope=portable-candidate source_hash=sha256:"
        + file_sha(portable_path)
        + " freshness_status=intake-candidate supersedes=none -->\n"
    )
    output = CANDIDATES / "MEMORY.candidate.md"
    write(output, body)
    return output


def build_summary() -> Path:
    live_path = LIVE / "memory_summary.md"
    portable_path = PORTABLE / "memory_summary.md"
    live = live_path.read_text(encoding="utf-8").rstrip()
    preservation = """

## Reviewed Portable-unique preservation

The Live aggregate above is selected only as the fresher reviewed expression. Canonical Portable remains the authority, and these Portable-only reusable signals are retained explicitly:

- Verify-first installation means reading the real source, checking safety and overlap, and validating the discovered runtime before install or promotion.
- A request to rebuild or repackage normally preserves source changes and rebuilds only staging/build/package unless the frozen plan says otherwise.
- Automation planning should explain the operating model before collecting content, time, frequency and timezone.
- Empty project-memory initialization may use `--force` only after explicit authority; the independent project-memory audit, JSON/JSONL/root-range and no-symlink checks govern acceptance.
- Electron DMG acceptance requires staging/link resolution, signed app, prepackaged DMG, `hdiutil verify`, mounted-app/signature/link verification; ad-hoc signing is not notarization.
- External source or Skill intake requires value, license, overlap, route, lifecycle and provider-boundary review. A local clone or Live install is not Canonical Portable authority.
- Formal file release requires real artifact hashes, native/editable carrier evidence, independent review and an explicit partial boundary when rendering or receipt evidence is missing.
""".rstrip()
    meta = (
        "\n\n<!-- PAISHU_META updated_at="
        + GENERATED_AT
        + " last_verified_at="
        + GENERATED_AT
        + " authority_scope=portable-candidate source_hash=sha256:portable="
        + file_sha(portable_path)
        + ",live="
        + file_sha(live_path)
        + " freshness_status=intake-candidate supersedes=none -->\n"
    )
    output = CANDIDATES / "memory_summary.candidate.md"
    write(output, live + preservation + meta)
    return output


def reviewed_thread_block(thread_id: str, name: str, source_sha: str) -> str:
    path = CANDIDATES / "rollout_summaries" / name
    body = strip_frontmatter(path.read_text(encoding="utf-8")).rstrip()
    return (
        f"## Thread `{thread_id}`\n"
        f"updated_at: {GENERATED_AT}\n"
        f"cwd: /Users/hinchamtsang/GPT Codex PAISHU HONE \n"
        f"rollout_summary_file: {name}\n"
        f"reviewed_source_hash: sha256:{source_sha}\n"
        "source_authority: live-intake-not-authority\n"
        "candidate_authority_scope: portable-candidate\n\n"
        + body
        + "\n"
    )


def build_raw() -> Path:
    portable_path = PORTABLE / "raw_memories.md"
    portable_text = portable_path.read_text(encoding="utf-8")
    prefix, blocks = parse_blocks(portable_text, r"^## Thread `([^`]+)`$")
    supplement = (CANDIDATES / "RAW-019FEF66-CURRENT-PRIMARY-SUPPLEMENT.md").read_text(
        encoding="utf-8"
    ).strip()
    blocks[SELECTED_THREAD] = blocks[SELECTED_THREAD].rstrip() + "\n\n" + supplement + "\n"
    for thread_id, name, source_sha in ROLLOUTS:
        if thread_id in blocks:
            raise ValueError(f"reviewed Live-only thread already exists in Portable: {thread_id}")
        blocks[thread_id] = reviewed_thread_block(thread_id, name, source_sha)
    body = prefix.rstrip() + "\n\n" + "\n".join(blocks[key].rstrip() for key in sorted(blocks))
    body += (
        "\n\n<!-- PAISHU_META updated_at="
        + GENERATED_AT
        + " last_verified_at="
        + GENERATED_AT
        + " authority_scope=portable-candidate source_hash=sha256:"
        + file_sha(portable_path)
        + " freshness_status=intake-candidate supersedes=none -->\n"
    )
    output = CANDIDATES / "raw_memories.candidate.md"
    write(output, body)
    return output


def main() -> None:
    CANDIDATES.mkdir(parents=True, exist_ok=True)
    outputs = [build_memory(), build_summary(), build_raw()]
    manifest = {
        "schema_version": "paishu-memory/reviewed-union-candidate-manifest-v1",
        "generated_at": GENERATED_AT,
        "mutation_authority": False,
        "raw_sessions_read": False,
        "portable_written": False,
        "live_written": False,
        "source_files": {
            "portable/MEMORY.md": file_sha(PORTABLE / "MEMORY.md"),
            "live/MEMORY.md": file_sha(LIVE / "MEMORY.md"),
            "portable/memory_summary.md": file_sha(PORTABLE / "memory_summary.md"),
            "live/memory_summary.md": file_sha(LIVE / "memory_summary.md"),
            "portable/raw_memories.md": file_sha(PORTABLE / "raw_memories.md"),
            "live/raw_memories.md": file_sha(LIVE / "raw_memories.md"),
        },
        "candidate_files": [
            {
                "path": str(path.resolve()),
                "sha256": file_sha(path),
                "bytes": path.stat().st_size,
            }
            for path in outputs
        ],
        "candidate_counts": {
            "MEMORY_task_groups": len(re.findall(r"^# Task Group:", outputs[0].read_text(), re.MULTILINE)),
            "raw_memory_threads": len(re.findall(r"^## Thread `", outputs[2].read_text(), re.MULTILINE)),
            "reviewed_live_only_rollouts": 3,
            "same_path_current_primary_supplements": 1,
        },
        "merge_policy": {
            "portable_authority_first": True,
            "preserve_portable_unique": True,
            "review_live_only_before_candidate": True,
            "raw_live_bytes_copied_backward": False,
            "raw_rollout_history_modified": False,
            "same_thread_current_primary": SELECTED_THREAD,
            "same_thread_historical_variant_preserved": True,
        },
    }
    manifest_path = CANDIDATES / "MEMORY-CANDIDATE-MANIFEST.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"ok": True, "manifest": str(manifest_path), "candidate_count": 3}))


if __name__ == "__main__":
    main()
