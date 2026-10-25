#!/usr/bin/env python3
"""Apply the bounded 2026-07-23 Portable/Live codex_memories union."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]
PORTABLE_ROOT = PROJECT_ROOT / "portable-runtime/.codex/memories"
LIVE_ROOT = Path("/Users/hinchamtsang/.codex/memories")
RECEIPT = Path(__file__).with_name("host-memory-union-receipt.json")


PLAN = [
    {
        "rel": "MEMORY.md",
        "action": "copy_portable_to_live",
        "portable_sha256": "7c3b45eb752e1615fa7a8f68302410d99507c8b3b68671037a92bfc99e88250e",
        "live_sha256": "a83ded45873190d488143d9119ec2489a00292be6406db20e4061062675ac694",
    },
    {
        "rel": "memory_summary.md",
        "action": "copy_portable_to_live",
        "portable_sha256": "b91eb0c3115fdd7c897d8f542126e4cd360aea7e1381331d422113117ed3d90e",
        "live_sha256": "7b6336cdd3839d6fd532b6a39a31853a1c095f9287719b3ae6984192f28f7ab1",
    },
    {
        "rel": "extensions/ad_hoc/notes/20260723-clear-he-qiujian-info.md",
        "action": "copy_live_to_portable",
        "portable_sha256": None,
        "live_sha256": "95e65b10e37c60e547d1ecf21891900e7545055b3788bf0cdb87e02241c1acb6",
    },
    {
        "rel": "rollout_summaries/2026-07-02T16-41-00-mo5O-human_ai_semantic_translator_skill_create_install_release.md",
        "action": "copy_portable_to_live",
        "portable_sha256": "c5b6a9a614376a230536075029753424d83e4246562a2eb325d131c8bd29b3c2",
        "live_sha256": None,
    },
    {
        "rel": "rollout_summaries/2026-07-02T16-41-00-mo5O-install_gpt_image_2_ppt_expert_skill_and_sync_portable_route.md",
        "action": "copy_portable_to_live",
        "portable_sha256": "8ee29c77a4e9403ac24deab644288db2a1e309bd771cde3aaebb2dbcc3066812",
        "live_sha256": None,
    },
    {
        "rel": "rollout_summaries/2026-07-02T16-41-00-mo5O-mvp_slice_builder_installation_and_portable_source_memory.md",
        "action": "copy_portable_to_live",
        "portable_sha256": "d9a157545ed39996efc6ffc2b6fdda0a67ccaf039f20d2fbcfcc9a7ee1e9a989",
        "live_sha256": None,
    },
    {
        "rel": "rollout_summaries/2026-07-07T13-44-29-d8Dh-output_folder_long_memory_and_global_install_verification.md",
        "action": "copy_portable_to_live",
        "portable_sha256": "db156f31108c2bbd1d5b0e2b9442a6e877f9b0b3536d3e1206196b72536870d1",
        "live_sha256": None,
    },
    {
        "rel": "rollout_summaries/2026-07-17T04-03-34-DxWT-multimodal_prompt_skill_primary_support_contract.md",
        "action": "copy_portable_to_live",
        "portable_sha256": "af122a6a187014fa60bf974ca32b933ace4e8e2d4878d95e0da2c5a8c633b11b",
        "live_sha256": None,
    },
    {
        "rel": "rollout_summaries/2026-07-17T06-31-48-tIxx-paishu_global_runtime_audit_remediation_package_closure_2026.md",
        "action": "copy_portable_to_live",
        "portable_sha256": "305d9273e6a503003d7b993252c1d5e307df35d68bca0ca9b20b962a83f3b1b7",
        "live_sha256": None,
    },
    {
        "rel": "rollout_summaries/2026-07-18T09-12-13-Jrip-build_and_release_paishu_ceo_agent_single_entry_governance.md",
        "action": "copy_portable_to_live",
        "portable_sha256": "dbdf66a101b40a6bec093a2f8a7a6abbc460f25b0be802889cc7cf96aea2c313",
        "live_sha256": None,
    },
    {
        "rel": "rollout_summaries/2026-07-18T15-25-21-0FRv-pai_zong_nb_selective_skill_intake_release.md",
        "action": "copy_portable_to_live",
        "portable_sha256": "8797d43719e1c9158def7bfb1785fc7914ec62fb90f7ea8c31a1a6b191af4532",
        "live_sha256": None,
    },
    {
        "rel": "rollout_summaries/2026-07-20T13-39-45-vnln-content_production_upgrade_and_portable_a3_agent_promotion.md",
        "action": "copy_portable_to_live",
        "portable_sha256": "b61f4e5975d4f6dcd7154a95472f50da5c67efcc40a8d5f221c8877af5c97175",
        "live_sha256": None,
    },
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def assert_state(root: Path, rel: str, expected: str | None, alternate: str | None, label: str) -> None:
    path = root / rel
    if expected is None:
        if alternate is not None and path.is_file() and sha256(path) == alternate:
            return
        if path.exists():
            raise SystemExit(f"{label} expected missing but exists: {path}")
        return
    if not path.is_file():
        raise SystemExit(f"{label} expected file missing: {path}")
    actual = sha256(path)
    if actual != expected and actual != alternate:
        raise SystemExit(f"{label} hash drift for {rel}: expected {expected}, got {actual}")


def tree_hashes(root: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        if ".git" in path.relative_to(root).parts:
            continue
        rel = path.relative_to(root).as_posix()
        result[rel] = sha256(path)
    return result


def copy_bytes(source_root: Path, target_root: Path, rel: str) -> dict[str, str]:
    source = source_root / rel
    target = target_root / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    data = source.read_bytes()
    target.write_bytes(data)
    return {
        "rel": rel,
        "source": str(source),
        "target": str(target),
        "sha256": hashlib.sha256(data).hexdigest(),
        "bytes": str(len(data)),
    }


def main() -> None:
    for item in PLAN:
        action = item["action"]
        if action == "copy_portable_to_live":
            assert_state(PORTABLE_ROOT, item["rel"], item["portable_sha256"], None, "portable")
            assert_state(LIVE_ROOT, item["rel"], item["live_sha256"], item["portable_sha256"], "live")
        elif action == "copy_live_to_portable":
            assert_state(PORTABLE_ROOT, item["rel"], item["portable_sha256"], item["live_sha256"], "portable")
            assert_state(LIVE_ROOT, item["rel"], item["live_sha256"], None, "live")
        else:
            raise SystemExit(f"unsupported action: {action}")

    operations = []
    for item in PLAN:
        rel = item["rel"]
        if item["action"] == "copy_portable_to_live":
            operations.append(copy_bytes(PORTABLE_ROOT, LIVE_ROOT, rel))
        elif item["action"] == "copy_live_to_portable":
            operations.append(copy_bytes(LIVE_ROOT, PORTABLE_ROOT, rel))
        else:
            raise SystemExit(f"unsupported action: {item['action']}")

    portable_tree = tree_hashes(PORTABLE_ROOT)
    live_tree = tree_hashes(LIVE_ROOT)
    missing_in_live = sorted(set(portable_tree) - set(live_tree))
    missing_in_portable = sorted(set(live_tree) - set(portable_tree))
    content_diffs = sorted(rel for rel in set(portable_tree) & set(live_tree) if portable_tree[rel] != live_tree[rel])
    ok = not missing_in_live and not missing_in_portable and not content_diffs

    receipt = {
        "operation": "high-risk-memory-union-20260723",
        "scope": "codex_memories only",
        "mutation_authority": "bounded A2 user authorization in current task",
        "deletions": 0,
        "current_package_build": False,
        "unrelated_live_sync": False,
        "operations": operations,
        "portable_file_count": len(portable_tree),
        "live_file_count": len(live_tree),
        "missing_in_live": missing_in_live,
        "missing_in_portable": missing_in_portable,
        "content_diffs": content_diffs,
        "ok": ok,
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2, ensure_ascii=False))
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
