#!/usr/bin/env python3
"""Apply the 2026-07-25 bounded Portable/Live memory union.

This is a task-bound repair script. It performs no deletion, no archive, no
Current build, and no unrelated Live sync. Every planned path is prehash-bound.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import stat
import tempfile
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]
PORTABLE_ROOT = PROJECT_ROOT / "portable-runtime/.codex/memories"
LIVE_ROOT = Path("/Users/hinchamtsang/.codex/memories")
RECEIPT = Path(__file__).with_name("host-memory-union-receipt.json")

SECRET_PATTERNS = (
    re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(
        rb"(?i)(?:api[_-]?key|access[_-]?token|refresh[_-]?token|client[_-]?secret)"
        rb"\s*[:=]\s*['\"]?[A-Za-z0-9_./+\-=]{16,}"
    ),
    re.compile(rb"\bsk-[A-Za-z0-9_-]{20,}\b"),
    re.compile(rb"\bgh[opusr]_[A-Za-z0-9]{20,}\b"),
)

PLAN = [
    {
        "rel": "rollout_summaries/2026-07-02T16-41-00-mo5O-human_ai_semantic_translator_skill_create_install_release.md",
        "action": "copy_portable_to_live",
        "portable_sha256": "sha256:c5b6a9a614376a230536075029753424d83e4246562a2eb325d131c8bd29b3c2",
        "live_sha256": None,
    },
    {
        "rel": "rollout_summaries/2026-07-02T16-41-00-mo5O-install_gpt_image_2_ppt_expert_skill_and_sync_portable_route.md",
        "action": "copy_portable_to_live",
        "portable_sha256": "sha256:8ee29c77a4e9403ac24deab644288db2a1e309bd771cde3aaebb2dbcc3066812",
        "live_sha256": None,
    },
    {
        "rel": "rollout_summaries/2026-07-02T16-41-00-mo5O-mvp_slice_builder_installation_and_portable_source_memory.md",
        "action": "copy_portable_to_live",
        "portable_sha256": "sha256:d9a157545ed39996efc6ffc2b6fdda0a67ccaf039f20d2fbcfcc9a7ee1e9a989",
        "live_sha256": None,
    },
    {
        "rel": "rollout_summaries/2026-07-07T13-44-29-d8Dh-output_folder_long_memory_and_global_install_verification.md",
        "action": "copy_portable_to_live",
        "portable_sha256": "sha256:db156f31108c2bbd1d5b0e2b9442a6e877f9b0b3536d3e1206196b72536870d1",
        "live_sha256": None,
    },
    {
        "rel": "rollout_summaries/2026-07-17T04-03-34-DxWT-multimodal_prompt_skill_primary_support_contract.md",
        "action": "copy_portable_to_live",
        "portable_sha256": "sha256:af122a6a187014fa60bf974ca32b933ace4e8e2d4878d95e0da2c5a8c633b11b",
        "live_sha256": None,
    },
    {
        "rel": "rollout_summaries/2026-07-17T06-31-48-tIxx-paishu_global_runtime_audit_remediation_package_closure_2026.md",
        "action": "copy_portable_to_live",
        "portable_sha256": "sha256:305d9273e6a503003d7b993252c1d5e307df35d68bca0ca9b20b962a83f3b1b7",
        "live_sha256": None,
    },
    {
        "rel": "rollout_summaries/2026-07-18T09-12-13-Jrip-build_and_release_paishu_ceo_agent_single_entry_governance.md",
        "action": "copy_portable_to_live",
        "portable_sha256": "sha256:dbdf66a101b40a6bec093a2f8a7a6abbc460f25b0be802889cc7cf96aea2c313",
        "live_sha256": None,
    },
    {
        "rel": "rollout_summaries/2026-07-18T15-25-21-0FRv-pai_zong_nb_selective_skill_intake_release.md",
        "action": "copy_portable_to_live",
        "portable_sha256": "sha256:8797d43719e1c9158def7bfb1785fc7914ec62fb90f7ea8c31a1a6b191af4532",
        "live_sha256": None,
    },
    {
        "rel": "rollout_summaries/2026-07-20T13-39-45-vnln-content_production_upgrade_and_portable_a3_agent_promotion.md",
        "action": "copy_portable_to_live",
        "portable_sha256": "sha256:b61f4e5975d4f6dcd7154a95472f50da5c67efcc40a8d5f221c8877af5c97175",
        "live_sha256": None,
    },
    {
        "rel": "rollout_summaries/2026-07-21T08-01-56-rVrv-znt_token_rank_install_and_sync.md",
        "action": "copy_portable_to_live",
        "portable_sha256": "sha256:992769a3689d74555ebe798c9a5c111e1f73736c05710e7b702127aca9415b6c",
        "live_sha256": None,
    },
    {
        "rel": "rollout_summaries/2026-07-22T05-03-02-vWtu-paishu_business_methodology_knowledge_base_and_skill_linkage.md",
        "action": "copy_portable_to_live",
        "portable_sha256": "sha256:4d5cb2b982bcdecbbb07926516490bd1158df1d7c430e33e94f8ec42ed7d1ef0",
        "live_sha256": None,
    },
    {
        "rel": "rollout_summaries/2026-07-23T01-01-33-5YYU-daily_ecommerce_article_9_html_docx_delivery.md",
        "action": "copy_portable_to_live",
        "portable_sha256": "sha256:4eece09aee8de0c1abb0d5eedf839f9b9ae3b1a0386aff722fac3a5efa7f02ba",
        "live_sha256": None,
    },
    {
        "rel": "rollout_summaries/2026-07-22T05-03-02-vWtu-paishu_____________c.md",
        "action": "copy_live_to_portable",
        "portable_sha256": None,
        "live_sha256": "sha256:96518248edf498ce0ab116be88513b145aa6e2ca68790b4ba0816196f68451ba",
    },
    {
        "rel": "rollout_summaries/2026-07-24T06-59-38-ZI2W-github_colleague_package_upload_and_file_tree_correction.md",
        "action": "copy_live_to_portable",
        "portable_sha256": None,
        "live_sha256": "sha256:4e742b17e1c1e1b1960a1c25782b75e7803f0783b6ad06a43bf1e4fa8a1440da",
    },
    {
        "rel": "rollout_summaries/2026-07-24T08-04-43-uX71-midea_business_model_diagnosis_pdf_report.md",
        "action": "copy_live_to_portable",
        "portable_sha256": None,
        "live_sha256": "sha256:0d1069c6db28250213e29ea0c7b62c3d54981def1b4a81e64f44ad7908304ce1",
    },
    {
        "rel": "MEMORY.md",
        "action": "copy_live_to_portable",
        "portable_sha256": "sha256:9821ef2d28f14dbcce1e908e134c5cfc009d869b29e8302a57bd3a57f18b2209",
        "live_sha256": "sha256:2f5c2069701fea9c7e439e617b5000e1c1b00de6ea03db4d23e33f3d8ae115fb",
    },
    {
        "rel": "memory_summary.md",
        "action": "copy_live_to_portable",
        "portable_sha256": "sha256:6dc35b7852930ad08bff6f72a4bd52545a8c9f1c6b42406a70123ecf5f53a66d",
        "live_sha256": "sha256:1c8a2b82212e1378ce27eb6db6da5483c555e3cc1b0c799c7bc163bc7afe06a0",
    },
    {
        "rel": "raw_memories.md",
        "action": "copy_live_to_portable",
        "portable_sha256": "sha256:86f136a23df1baec0b2e5b4ca682344f8b64eb45254f190f7b635259cf746966",
        "live_sha256": "sha256:7a408368624efcfb9db09f460786ab8758a63c782c7b3312e42238ec22b7b296",
    },
    {
        "rel": "skills/paishu-content-file-design/SKILL.md",
        "action": "copy_live_to_portable",
        "portable_sha256": "sha256:800b014924bf919c1318dbf070170423eaaf64b88abe735e4694a7ce4b64c7fd",
        "live_sha256": "sha256:aa890ecffbd7ca1ec1b42e9639d69b6bfe10e0d321f64343e5cee6c951ebf047",
    },
]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return "sha256:" + digest.hexdigest()


def inventory(root: Path) -> dict[str, str]:
    return {
        path.relative_to(root).as_posix(): sha256(path)
        for path in sorted(root.rglob("*"))
        if path.is_file() and ".git" not in path.relative_to(root).parts
    }


def assert_precondition(root: Path, rel: str, expected: str | None, label: str) -> None:
    path = root / rel
    if expected is None:
        if path.exists():
            raise SystemExit(f"{label} expected absent but exists: {rel}")
        return
    if not path.is_file() or path.is_symlink():
        raise SystemExit(f"{label} expected regular file missing: {rel}")
    actual = sha256(path)
    if actual != expected:
        raise SystemExit(f"{label} hash drift for {rel}: expected {expected}, got {actual}")


def privacy_check(path: Path, rel: str) -> None:
    if path.suffix not in {".json", ".jsonl", ".md", ".toml", ".txt"}:
        raise SystemExit(f"suffix not allowed: {rel}")
    payload = path.read_bytes()
    if len(payload) > 2 * 1024 * 1024:
        raise SystemExit(f"file too large for bounded memory union: {rel}")
    try:
        payload.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise SystemExit(f"not utf-8: {rel}") from exc
    for pattern in SECRET_PATTERNS:
        if pattern.search(payload):
            raise SystemExit(f"possible secret content rejected: {rel}")


def atomic_copy(source: Path, target: Path) -> dict[str, object]:
    if not target.parent.is_dir() or target.parent.is_symlink():
        raise SystemExit(f"target parent invalid: {target}")
    source_mode = stat.S_IMODE(source.stat(follow_symlinks=False).st_mode)
    old_payload = target.read_bytes() if target.exists() else None
    old_mode = stat.S_IMODE(target.stat(follow_symlinks=False).st_mode) if target.exists() else None
    descriptor, raw_temp = tempfile.mkstemp(prefix=".paishu-memory-union.", dir=target.parent)
    temp_path = Path(raw_temp)
    try:
        with source.open("rb") as reader, os.fdopen(descriptor, "wb") as writer:
            shutil.copyfileobj(reader, writer)
            writer.flush()
            os.fsync(writer.fileno())
        os.chmod(temp_path, source_mode)
        os.replace(temp_path, target)
    except Exception:
        if temp_path.exists():
            temp_path.unlink()
        if old_payload is None:
            if target.exists() and target.is_file() and not target.is_symlink():
                target.unlink()
        else:
            descriptor, raw_rollback = tempfile.mkstemp(prefix=".paishu-memory-rollback.", dir=target.parent)
            rollback_path = Path(raw_rollback)
            with os.fdopen(descriptor, "wb") as handle:
                handle.write(old_payload)
                handle.flush()
                os.fsync(handle.fileno())
            os.chmod(rollback_path, int(old_mode))
            os.replace(rollback_path, target)
        raise
    return {
        "source": str(source),
        "target": str(target),
        "sha256": sha256(target),
        "mode": oct(source_mode),
        "bytes": target.stat(follow_symlinks=False).st_size,
    }


def main() -> int:
    if not PORTABLE_ROOT.is_dir() or not LIVE_ROOT.is_dir():
        raise SystemExit("memory roots missing")

    before = {"portable": inventory(PORTABLE_ROOT), "live": inventory(LIVE_ROOT)}
    expected_diffs = {item["rel"] for item in PLAN}
    actual_diffs = {
        rel for rel in set(before["portable"]) | set(before["live"])
        if before["portable"].get(rel) != before["live"].get(rel)
    }
    if actual_diffs != expected_diffs:
        raise SystemExit(
            "current diff set drifted: "
            + json.dumps(
                {
                    "missing_from_plan": sorted(actual_diffs - expected_diffs),
                    "stale_plan_entries": sorted(expected_diffs - actual_diffs),
                },
                ensure_ascii=False,
            )
        )

    for item in PLAN:
        assert_precondition(PORTABLE_ROOT, item["rel"], item["portable_sha256"], "portable")
        assert_precondition(LIVE_ROOT, item["rel"], item["live_sha256"], "live")

    operations = []
    for item in PLAN:
        rel = item["rel"]
        if item["action"] == "copy_live_to_portable":
            source_root, target_root = LIVE_ROOT, PORTABLE_ROOT
        elif item["action"] == "copy_portable_to_live":
            source_root, target_root = PORTABLE_ROOT, LIVE_ROOT
        else:
            raise SystemExit(f"unsupported action: {item['action']}")
        privacy_check(source_root / rel, rel)
        copied = atomic_copy(source_root / rel, target_root / rel)
        copied.update({"relative_path": rel, "action": item["action"]})
        operations.append(copied)

    after = {"portable": inventory(PORTABLE_ROOT), "live": inventory(LIVE_ROOT)}
    missing_in_live = sorted(set(after["portable"]) - set(after["live"]))
    missing_in_portable = sorted(set(after["live"]) - set(after["portable"]))
    content_diffs = sorted(
        rel for rel in set(after["portable"]) & set(after["live"])
        if after["portable"][rel] != after["live"][rel]
    )
    ok = not missing_in_live and not missing_in_portable and not content_diffs
    receipt = {
        "schema_version": "paishu-host/current-memory-union-receipt-v1",
        "operation": "memory-current-union-20260725",
        "mutation_authority": "user_requested_execute_repair_2026-07-25",
        "deletions": 0,
        "current_package_build": False,
        "unrelated_live_sync": False,
        "operation_count": len(operations),
        "operations": operations,
        "portable_file_count": len(after["portable"]),
        "live_file_count": len(after["live"]),
        "missing_in_live": missing_in_live,
        "missing_in_portable": missing_in_portable,
        "content_diffs": content_diffs,
        "ok": ok,
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
